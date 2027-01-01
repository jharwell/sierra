# Copyright 2019 John Harwell, All rights reserved.
#
# SPDX-License-Identifier: MIT

"""Classes for comparing deliverables across controllers.

Batch criteria and scenario are the same across all compared controllers.
"""

# Core packages
import typing as tp
import argparse
import logging
import pathlib

# 3rd party packages

# Project packages
from sierra.core.variables import batch_criteria as bc
from sierra.core import types, utils, config, storage, batchroot, graphs
from sierra.plugins.compare.graphs import namecalc, preprocess, outputroot, comparator


class BaseInterControllerComparator(comparator.BaseComparator):
    def __init__(
        self,
        controllers: list[str],
        stage5_roots: outputroot.PathSet,
        cmdopts: types.Cmdopts,
        cli_args: argparse.Namespace,
        main_config: types.YAMLDict,
    ) -> None:
        super().__init__(controllers, stage5_roots, cmdopts, cli_args, main_config)
        self.logger = logging.getLogger(__name__)

    def exp_select(self) -> list[batchroot.ExpRoot]:
        """Determine if a controller can be included in the comparison for a scenario."""
        # Obtain the raw list of batch experiments to use. We can just take the
        # scenario list of the first THING, because we have already checked that
        # all things were executed in the same context, and if there were any
        # warnings which will cause crashes at this stage, the user will have
        # been warned.
        selected = []
        for controller in self.things:
            for scenario in (self.project_root / self.things[0]).iterdir():
                # A controller can have been run in several scenarios; if the
                # user named one, only compare within that one.
                if self.cmdopts.get("scenario") not in (None, scenario.name):
                    continue

                for candidate in scenario.iterdir():
                    root = batchroot.ExpRoot(
                        sierra_root=self.cmdopts["sierra_root"],
                        project=self.cmdopts["project"],
                        controller=controller,
                        leaf=batchroot.ExpRootLeaf.from_name(candidate.name),
                        scenario=scenario.name,
                    )
                    if root.to_path().exists():
                        selected.append(root)
        return selected


class UnivarInterControllerComparator(BaseInterControllerComparator):
    """Compares a set of controllers within each of a set of scenarios.

    Graph generation
    is controlled via a config file parsed in
    :class:`~sierra.core.pipeline.stage5.pipeline_stage5.PipelineStage5`.

    Univariate batch criteria only.

    Attributes:
        controllers: List of controller names to compare.

        stage5_roots: Set of directory paths for stage 5 file generation.

        cmdopts: Dictionary of parsed cmdline parameters.

        cli_args: :class:`argparse` object containing the cmdline
                  parameters. Needed for
                  :class:`~sierra.core.variables.batch_criteria.XVarBatchCriteria`
                  generation for each scenario controllers are compared within,
                  as batch criteria is dependent on controller+scenario
                  definition, and needs to be re-generated for each scenario in
                  order to get graph labels/axis ticks to come out right in all
                  cases.

    """

    def __init__(
        self,
        controllers: list[str],
        stage5_roots: outputroot.PathSet,
        cmdopts: types.Cmdopts,
        cli_args: argparse.Namespace,
        main_config: types.YAMLDict,
    ) -> None:
        super().__init__(controllers, stage5_roots, cmdopts, cli_args, main_config)

    def compare(
        self,
        cmdopts: types.Cmdopts,
        graph: types.YAMLDict,
        roots: list[batchroot.ExpRoot],
    ) -> None:

        processed = []  # type: list[str]

        if not graph["legend"]:
            graph["legend"] = self.controllers

        for controller in self.things:
            valid_configurations = sum(r.controller == controller for r in roots)
            if valid_configurations > 1:
                self.logger.warning(
                    "Skipping ambiguous comparison for controller %s: was run on multiple selected batch roots %s",
                    controller,
                    [r.to_str() for r in roots],
                )
                continue

            if valid_configurations == 0:
                self.logger.warning(
                    "Skipping comparison for controller %s: not run on any selected batch roots %s",
                    controller,
                    [r.to_str() for r in roots],
                )
                continue

            # Each controller should have been run on exactly ONE batch
            # experiment that we selected for controller comparison, by
            # definition.
            root = next(r for r in roots if r.controller == controller)
            # We need to generate the root directory paths for each batch
            # experiment (which # lives inside of the scenario dir), because
            # they are all different. We need generate these paths for EACH
            # controller, because the controller is part of the batch root path.
            pathset = batchroot.from_exp(
                sierra_root=self.cli_args.sierra_root,
                project=self.cli_args.project,
                batch_leaf=root.leaf,
                controller=controller,
                scenario=root.scenario,
            )

            # For each scenario, we have to create the batch criteria for it,
            # because they are all different.
            criteria = bc.factory(
                self.main_config,
                cmdopts,
                pathset.input_root,
                self.cli_args,
                root.scenario,
            )

            # We incrementally generate the CSV, adding a new column for each
            # controller as we iterate.
            self._accum_csv(
                batch_leaf=root.leaf,
                criteria=criteria,
                pathset=pathset,
                controller=controller,
                spec=graph,
            )
            processed.append(controller)

        # If no controller could be compared (all ambiguous/missing), there is
        # nothing to graph.
        if not processed:
            self.logger.warning(
                "No controllers could be compared for '%s'; skipping graph",
                graph["dest"],
            )
            return

        # After the CSV has been generated, we can generate the graph. Use the
        # first successfully-processed controller's batch root as the reference
        # (they share batch-criteria structure by definition), rather than
        # whichever loop iteration happened to run last.
        ref_controller = processed[0]
        ref_root = next(r for r in roots if r.controller == ref_controller)
        ref_pathset = batchroot.from_exp(
            sierra_root=self.cli_args.sierra_root,
            project=self.cli_args.project,
            batch_leaf=ref_root.leaf,
            controller=ref_controller,
            scenario=ref_root.scenario,
        )
        ref_criteria = bc.factory(
            self.main_config,
            cmdopts,
            ref_pathset.input_root,
            self.cli_args,
            ref_root.scenario,
        )
        self._gen_graph(
            batch_leaf=ref_root.leaf,
            criteria=ref_criteria,
            cmdopts=cmdopts,
            batch_output_root=ref_pathset.output_root,
            spec=graph,
        )

    def _accum_csv(
        self,
        batch_leaf: batchroot.ExpRootLeaf,
        criteria: bc.XVarBatchCriteria,
        pathset: batchroot.PathSet,
        controller: str,
        spec: dict[str, tp.Any],
    ) -> None:
        """Accumulate info in a CSV file for inter-controller comparison."""
        self.logger.debug(
            "Gathering data for %s from <batchroot>/statistics/inter-exp/%s -> %s",
            controller,
            spec["src"],
            spec["dest"],
        )
        ipath = pathset.stat_interexp_root / (
            spec["src"]
            + config.STATS[self.cmdopts["center"]]
            .spreads["none"]
            .exts[self.cmdopts["center"]]
        )

        # Some experiments might not generate the necessary performance measure
        # .csvs for graph generation, which is OK.
        if not utils.path_exists(ipath):
            self.logger.warning("%s missing for controller %s", ipath, controller)
            return

        preparer = preprocess.IntraExpPreparer(
            ipath_stem=pathset.stat_interexp_root,
            ipath_leaf=spec["src"],
            opath_stem=self.stage5_roots.csv_root,
            criteria=criteria,
            stat_center=self.cmdopts.get("center", "mean"),
            stat_spread=self.cmdopts.get("spread", "none"),
        )
        opath_leaf = namecalc.for_cc(batch_leaf, spec["dest"], None)
        preparer.for_cc(
            controller=controller,
            opath_leaf=opath_leaf,
            index=spec["index"],
            include_exp=spec["include_exp"],
        )

        # Collect performance results models and legends. Append to existing
        # dataframes if they exist, otherwise start new ones. The model file is
        # named after the same leaf as the collated .csv so the graph generator
        # (which reads model_root / (input_stem + .model)) finds it.
        model_ostem = self.stage5_roots.model_root / opath_leaf
        model_opath = model_ostem.with_name(
            model_ostem.name + config.MODELS_EXT["model"]
        )
        legend_opath = model_ostem.with_name(
            model_ostem.name + config.MODELS_EXT["legend"]
        )

        # Per-controller model prediction, produced by stage 4 inter-experiment
        # model running. Only present if models were run for this controller if
        # absent, there is simply nothing to collate here.
        model_ipath = (pathset.model_interexp_root / spec["src"]).with_suffix(
            config.MODELS_EXT["model"]
        )

        model_df = None
        if utils.path_exists(model_ipath):
            self.logger.debug("Inter-exp model file %s exists", model_ipath)
            cum_df = (
                storage.df_read(model_opath, "storage.csv")
                if utils.path_exists(model_opath)
                else None
            )
            src_df = storage.df_read(model_ipath, "storage.csv")
            model_df = preprocess._collate_model_column(
                cum_df,
                src_df,
                spec["include_exp"],
                controller,
                criteria.gen_exp_names(),
            )
        else:
            self.logger.debug("Inter-exp model file %s does not exist", model_ipath)

        if model_df is not None:
            storage.df_write(model_df, model_opath, "storage.csv")

            with utils.utf8open(legend_opath, "a") as f:
                f.write("{} Model Prediction\n".format(controller))

    def _gen_graph(
        self,
        batch_leaf: batchroot.ExpRootLeaf,
        criteria: bc.XVarBatchCriteria,
        cmdopts: types.Cmdopts,
        batch_output_root: pathlib.Path,
        spec: dict,
    ) -> None:
        """Generate a graph comparing the specified controllers within a scenario."""
        opath_leaf = namecalc.for_cc(batch_leaf, spec["dest"], None)

        info = criteria.graph_info(cmdopts, batch_output_root=batch_output_root)

        xtick_labels = utils.exp_include_filter(
            spec["include_exp"], info.xticklabels, criteria.n_exp()
        )
        xticks = utils.exp_include_filter(
            spec["include_exp"], info.xticks, criteria.n_exp()
        )

        paths = graphs.PathSet(
            input_root=self.stage5_roots.csv_root,
            output_root=self.stage5_roots.graph_root,
            batchroot=pathlib.Path(
                self.cmdopts["sierra_root"], self.cmdopts["project"]
            ),
            model_root=self.stage5_roots.model_root,
        )

        graphs.summary_line(
            pathset=paths,
            input_stem=opath_leaf,
            output_stem=opath_leaf,
            stats_center=cmdopts.get("center", "mean"),
            stats_spread=cmdopts.get("spread", "none"),
            medium="storage.csv",
            title=spec["title"],
            xlabel=info.xlabel,
            ylabel=spec["label"],
            backend=spec["backend"],
            xticklabels=xtick_labels,
            xticks=xticks,
            logyscale=cmdopts["plot_log_yscale"],
            large_text=self.cmdopts["plot_large_text"],
            legend=spec["legend"],
        )


class BivarInterControllerComparator(BaseInterControllerComparator):
    """Compares a set of controllers within each of a set of scenarios.

    Graph generation is controlled via a config file
    parsed in
    :class:`~sierra.core.pipeline.stage5.pipeline_stage5.PipelineStage5`.

    Bivariate batch criteria only.

    Attributes:
        controllers: List of controller names to compare.

        cmdopts: Dictionary of parsed cmdline parameters.

        cli_args: :class:`argparse` object containing the cmdline
                  parameters. Needed for
                  :class:`~sierra.core.variables.batch_criteria.XVarBatchCriteria`
                  generation for each scenario controllers are compared within,
                  as batch criteria is dependent on controller+scenario
                  definition, and needs to be re-generated for each scenario in
                  order to get graph labels/axis ticks to come out right in all
                  cases.
    """

    def __init__(
        self,
        controllers: list[str],
        stage5_roots: outputroot.PathSet,
        cmdopts: types.Cmdopts,
        cli_args: argparse.Namespace,
        main_config: types.YAMLDict,
    ) -> None:
        super().__init__(controllers, stage5_roots, cmdopts, cli_args, main_config)

    def compare(
        self,
        cmdopts: types.Cmdopts,
        graph: types.YAMLDict,
        roots: list[batchroot.ExpRoot],
    ) -> None:

        processed = []  # type: list[str]

        if not graph["legend"]:
            graph["legend"] = self.controllers

        if cmdopts["plot_primary_axis"] is not None:
            graph["primary_axis"] = cmdopts["plot_primary_axis"]

        for controller in self.things:
            valid_configurations = sum(r.controller == controller for r in roots)
            if valid_configurations > 1:
                self.logger.warning(
                    "Skipping ambiguous comparison for controller %s: was run on multiple selected batch roots %s",
                    controller,
                    [r.to_str() for r in roots],
                )
                continue

            if valid_configurations == 0:
                self.logger.warning(
                    "Skipping comparison for controller %s: not run on any selected batch roots %s",
                    controller,
                    [r.to_str() for r in roots],
                )
                continue

            # Each controller should have been run on exactly ONE batch
            # experiment that we selected for controller comparison, by
            # definition.
            root = next(r for r in roots if r.controller == controller)

            # We need to generate the root directory paths for each batch
            # experiment (which # lives inside of the scenario dir), because
            # they are all different. We need generate these paths for EACH
            # controller, because the controller is part of the batch root path.
            pathset = batchroot.from_exp(
                sierra_root=self.cli_args.sierra_root,
                project=self.cli_args.project,
                batch_leaf=root.leaf,
                controller=controller,
                scenario=root.scenario,
            )

            # For each scenario, we have to create the batch criteria for it,
            # because they are all different.
            criteria = bc.factory(
                self.main_config,
                cmdopts,
                pathset.input_root,
                self.cli_args,
                root.scenario,
            )

            if graph["type"] == "comparison_line":
                self._gen_csvs_1d(
                    cmdopts=cmdopts,
                    criteria=criteria,
                    pathset=pathset,
                    controller=controller,
                    batch_leaf=root.leaf,
                    spec=graph,
                )
                processed.append(controller)
            else:
                raise RuntimeError(
                    "Bad stage5 graph type {} selected".format(graph["type"])
                )

        if not processed:
            self.logger.warning(
                "No controllers could be compared for '%s'; skipping graph",
                graph["dest"],
            )
            return

        if graph["type"] == "comparison_line":
            # Use the first successfully-processed controller as the reference,
            # rather than whichever loop iteration ran last.
            ref_controller = processed[0]
            ref_root = next(r for r in roots if r.controller == ref_controller)
            ref_pathset = batchroot.from_exp(
                sierra_root=self.cli_args.sierra_root,
                project=self.cli_args.project,
                batch_leaf=ref_root.leaf,
                controller=ref_controller,
                scenario=ref_root.scenario,
            )
            ref_criteria = bc.factory(
                self.main_config,
                cmdopts,
                ref_pathset.input_root,
                self.cli_args,
                ref_root.scenario,
            )
            self._gen_graphs_1d(
                batch_leaf=ref_root.leaf,
                criteria=ref_criteria,
                cmdopts=cmdopts,
                pathset=ref_pathset,
                spec=graph,
            )
        else:
            raise RuntimeError(
                "Bad stage5 graph type {} selected".format(graph["type"])
            )

    def _gen_csvs_1d(
        self,
        cmdopts: types.Cmdopts,
        pathset: batchroot.PathSet,
        criteria: bc.XVarBatchCriteria,
        batch_leaf: batchroot.ExpRootLeaf,
        controller: str,
        spec: dict[str, tp.Any],
    ) -> None:
        """Generate a set of CSV files for use in intra-scenario graph generation.

        Because we are targeting linegraphs, we draw the the i-th row/col (as
        configured) from the performance results of each controller .csv, and
        concatenate them into a new .csv file which can be given to
        :func:`~sierra.core.graphs.summary_line`.

        One set of files is generated for each value of the criteria which is not
        on the X axis.
        """
        self.logger.debug(
            "Gathering data for '%s' from %s -> %s",
            controller,
            spec["src"],
            spec["dest"],
        )

        csv_ipath = pathset.stat_interexp_root / (
            spec["src"]
            + config.STATS[self.cmdopts["center"]]
            .spreads["none"]
            .exts[self.cmdopts["center"]]
        )

        # Some experiments might not generate the necessary performance measure
        # .csvs for graph generation, which is OK.
        if not utils.path_exists(csv_ipath):
            self.logger.warning("%s missing for controller '%s'", csv_ipath, controller)
            return

        preparer = preprocess.IntraExpPreparer(
            ipath_stem=pathset.stat_interexp_root,
            ipath_leaf=spec["src"],
            opath_stem=self.stage5_roots.csv_root,
            criteria=criteria,
            stat_center=self.cmdopts.get("center", "mean"),
            stat_spread=self.cmdopts.get("spread", "none"),
        )
        for i, exp_names in enumerate(_slices(criteria, spec["primary_axis"])):
            preparer.for_cc(
                controller,
                opath_leaf=namecalc.for_cc(batch_leaf, spec["dest"], [i]),
                index=spec["index"],
                include_exp=spec["include_exp"],
                exp_names=exp_names,
            )

    def _gen_graphs_1d(
        self,
        batch_leaf: batchroot.ExpRootLeaf,
        criteria: bc.XVarBatchCriteria,
        pathset: batchroot.PathSet,
        cmdopts: types.Cmdopts,
        spec: dict,
    ) -> None:
        info = criteria.graph_info(cmdopts, batch_output_root=pathset.output_root)
        x_axis = (info.xticks, info.xticklabels, info.xlabel)
        y_axis = (info.yticks, info.yticklabels, info.ylabel)

        if spec["primary_axis"] == 0:
            (xticks, xticklabels, xlabel), (_, fixed_labels, fixed_name) = x_axis, y_axis
        else:
            (xticks, xticklabels, xlabel), (_, fixed_labels, fixed_name) = y_axis, x_axis

        # No model overlay for the bivariate path: model collation is only done
        # for the univariate comparators, so there is no collated .model file
        # for these graphs to read.
        paths = graphs.PathSet(
            input_root=self.stage5_roots.csv_root,
            output_root=self.stage5_roots.graph_root,
            batchroot=pathlib.Path(
                self.cmdopts["sierra_root"], self.cmdopts["project"]
            ),
            model_root=None,
        )

        all_names = criteria.gen_exp_names()
        slices = _slices(criteria, spec["primary_axis"])

        for i, exp_names in enumerate(slices):
            # This graph only has the experiments in one slice, e.g., 2 of the 6
            # in a 2x3 batch. Some batch criteria return one tick per value (2),
            # which can be used directly. Others return one per experiment in the
            # whole batch (6), so pick out those for the experiments in the slice.
            ticks, labels, fixed = list(xticks), list(xticklabels), list(fixed_labels)
            in_slice = [all_names.index(name) for name in exp_names]
            if len(ticks) == len(all_names) != len(exp_names):
                ticks = [ticks[j] for j in in_slice]
            if len(labels) == len(all_names) != len(exp_names):
                labels = [labels[j] for j in in_slice]
            fixed_value = (
                fixed[in_slice[0]]
                if len(fixed) == len(all_names) != len(slices)
                else fixed[i]
            )

            opath_leaf = namecalc.for_cc(batch_leaf, spec["dest"], [i])
            graphs.summary_line(
                pathset=paths,
                input_stem=opath_leaf,
                output_stem=opath_leaf,
                medium="storage.csv",
                stats_center=self.cmdopts.get("center", "mean"),
                stats_spread=self.cmdopts.get("spread", "none"),
                title=f"{spec['title']} ({fixed_name}: {fixed_value})".strip(),
                xlabel=xlabel,
                ylabel=spec["label"],
                backend=cmdopts["graphs_backend"],
                xticks=utils.exp_include_filter(
                    spec["include_exp"], ticks, len(exp_names)
                ),
                xticklabels=utils.exp_include_filter(
                    spec["include_exp"], labels, len(exp_names)
                ),
                legend=spec["legend"],
                logyscale=cmdopts["plot_log_yscale"],
                large_text=cmdopts["plot_large_text"],
            )


def _slices(criteria: bc.XVarBatchCriteria, primary_axis: int) -> list[list[str]]:
    """Split a 2D batch into 1D slices along the primary axis.

    Returns:
        A list of experiment names for each value of the *other* criteria.
    """
    n0, n1 = (c.n_exp() for c in criteria.criterias)
    grid = [[f"c1-exp{i}+c2-exp{j}" for j in range(n1)] for i in range(n0)]

    if primary_axis == 0:
        return [list(column) for column in zip(*grid)]
    return grid


__all__ = ["BivarInterControllerComparator", "UnivarInterControllerComparator"]
