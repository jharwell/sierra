#
# Copyright 2025 John Harwell, All rights reserved.
#
# SPDX-License-Identifier: MIT
#
"""
Base class functionality for comparing products/deliverables in stage 5.
"""
# Core packages
import typing as tp
import re
import logging
import pathlib
import argparse

# 3rd party packages

# Project packages
from sierra.core import types, batchroot, utils
from sierra.plugins.compare.graphs import outputroot, schema


class BaseComparator:
    """Compares a set of SOMETHING within SOME context.

    Graph generation
    is controlled via a config file parsed in
    :class:`~sierra.core.pipeline.stage5.pipeline_stage5.PipelineStage5`.

    Attributes:
        things: List of names of things to compare.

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
        things: list[str],
        cmdopts: types.Cmdopts,
        cli_args: argparse.Namespace,
        main_config: types.YAMLDict,
    ) -> None:
        self.things = things

        self.cmdopts = cmdopts
        self.cli_args = cli_args
        self.main_config = main_config
        self.project_root = pathlib.Path(
            self.cmdopts["sierra_root"], self.cmdopts["project"]
        )
        self.logger = logging.getLogger(__name__)

        # Comparisons which this invocation has already started to write
        self._started: set[tuple[pathlib.Path, str]] = set()

    def output_roots(
        self,
        batch: batchroot.ExpRoot,
        dest: str,
        primary_axis: tp.Optional[int] = None,
    ) -> outputroot.PathSet:
        """Get the output paths for a comparison, creating them if needed.

        Each thing which is compared is added to the same files. So the first
        time this is called for a comparison, data from an earlier invocation is
        removed, to not add to that. Otherwise stage 5 wouldn't be idempotent.

        See :class:`~sierra.plugins.compare.graphs.outputroot.PathSet` for the
        arguments. ``dest`` is the name of the comparison graph.
        """
        roots = outputroot.PathSet(
            self.cmdopts["across"], self.things, batch, primary_axis
        )
        self.logger.debug("Comparison output root=%s", roots.root)

        for path in (roots.graph_root, roots.csv_root, roots.model_root):
            utils.dir_create_checked(path, exist_ok=True)

        if (roots.root, dest) not in self._started:
            self._started.add((roots.root, dest))

            # With two batch criteria there is a number after the name
            index = "" if primary_axis is None else r"_\d+"
            ours = re.compile(rf"{re.escape(dest)}{index}\.\w+")
            for root in (roots.csv_root, roots.model_root):
                for path in root.iterdir():
                    if ours.fullmatch(path.name):
                        path.unlink()

        return roots

    def batches_in(self, path: pathlib.Path) -> list[batchroot.ExpRootLeaf]:
        """Get the batches in a scenario directory with ``--batch-criteria``."""
        leaves = [batchroot.ExpRootLeaf.from_name(d.name) for d in path.glob("*")]
        return [leaf for leaf in leaves if leaf.bc == self.cli_args.batch_criteria]

    def exp_select(self) -> list[batchroot.ExpRoot]:
        """Select the batch experiments to compare.

        All of them must have been run with ``--batch-criteria``.
        """
        raise NotImplementedError

    def compare(
        self,
        cmdopts: types.Cmdopts,
        graph: types.YAMLDict,
        roots: list[batchroot.ExpRoot],
    ) -> None:
        raise NotImplementedError

    def __call__(
        self,
        target_graphs: list[types.YAMLDict],
    ) -> None:
        selected = self.exp_select()
        if not selected:
            self.logger.warning(
                "No batch experiments to compare %s for criteria %s",
                self.things,
                self.cli_args.batch_criteria,
            )
            return

        self.logger.debug(
            "Comparing %s: selected=%s",
            self.things,
            [r.to_str() for r in selected],
        )

        # For each comparison graph we are interested in, generate it using data
        # from all matching batch roots.
        #
        # 2026-07-24 [JRH]: Config arrives already validated by
        # sierra.core.graphs.gconfig, so there is nothing to check here. The
        # inter-controller and inter-scenario sections use the same schema --
        # they differ in *what* is compared, not in how a comparison graph is
        # configured -- so there is no per-'across' branch either.
        #
        # schema.resolve() fills in the keys whose default is a cmdline value
        # rather than a constant. After it, every key the schema declares is
        # present, so subclasses can index rather than .get().
        for graph in target_graphs:
            self.compare(
                cmdopts=self.cmdopts,
                graph=schema.resolve(graph, self.cmdopts),
                roots=selected,
            )


__all__ = ["BaseComparator"]
