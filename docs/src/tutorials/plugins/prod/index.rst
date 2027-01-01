..
   Copyright 2026 John Harwell, All rights reserved.

   SPDX-License-Identifier:  MIT

.. _tutorials/plugins/prod:

======================================
New Product Generation Plugin (--prod)
======================================

Write a ``--prod`` plugin if you want something out of stage 4 other than graphs and
videos. This tutorial writes one which generates a LaTeX table from the same data as a
graph, for the project from :ref:`tutorials/project/first-project`. The result is
``plugins/results_table`` in the :xref:`sample project repo
<SIERRA_SAMPLE_PROJECT>`.

Before starting, see :ref:`concepts/dataflow/stage4` for how data flows through stage
4.

Step 1: Create the Plugin
=========================

Every plugin is a directory with an empty ``.sierraplugin`` file, and an
``__init__.py`` which says what kind of plugin it is (see
:ref:`tutorials/plugins/devguide/schemas`):

.. code-block:: bash

   mkdir -p $HOME/research/mycode/plugins/results_table
   cd $HOME/research/mycode/plugins/results_table
   touch .sierraplugin

.. code-block:: python
   :caption: __init__.py

   def sierra_plugin_type() -> str:
       return "pipeline"

``$HOME/research/mycode`` must be on :envvar:`SIERRA_PLUGIN_PATH`. The name of the
plugin is then ``plugins.results_table``.

Step 2: Add a Cmdline Argument
==============================

The plugin needs to know which data to put in a table, so define an argument for
it. This file is optional:

.. code-block:: python
   :caption: cmdline.py

   """Cmdline arguments for the results table plugin."""

   import argparse

   from sierra.core import types
   from sierra.plugins import PluginCmdline


   def build(parents: list[argparse.ArgumentParser], stages: list[int]) -> PluginCmdline:
       cmdline = PluginCmdline(parents, stages)
       cmdline.stage4.add_argument(
           "--table-src",
           nargs="+",
           default=[],
           help="The 'dest' of each summary_line graph to also write as a table."
           + cmdline.stage_usage_doc([4]),
       )
       return cmdline


   def to_cmdopts(args: argparse.Namespace) -> types.Cmdopts:
       return {"table_src": args.table_src}


   def sphinx_cmdline_stage4() -> argparse.ArgumentParser:
       return build([], [4]).parser

Use names which are unlikely to be used by other plugins, because all selected plugins
share one cmdline. See :ref:`tutorials/plugins/devguide/cmdline` for more.

Step 3: Generate the Table
==========================

SIERRA calls ``proc_batch_exp()`` in ``plugin.py`` once. The arguments are the same as
for :ref:`--proc plugins <tutorials/plugins/proc>`:

.. code-block:: python
   :caption: plugin.py

   """Example ``--prod`` plugin: a LaTeX table of the data behind a graph.

   See https://sierra.readthedocs.io/en/master/src/tutorials/plugins/prod/index.html
   """

   import logging

   import sierra.core.variables.batch_criteria as bc
   from sierra.core import batchroot, config, storage, types, utils

   _logger = logging.getLogger(__name__)


   def proc_batch_exp(
       main_config: types.YAMLDict,
       cmdopts: types.Cmdopts,
       pathset: batchroot.PathSet,
       criteria: bc.XVarBatchCriteria,
   ) -> None:
       # The same labels as on the graphs' X axis
       info = criteria.graph_info(cmdopts, batch_output_root=pathset.output_root)
       mean = config.STATS["mean"].spreads["none"].exts["mean"]
       stddev = config.STATS["mean"].spreads["2sd"].exts["stddev"]

       for src in cmdopts["table_src"]:
           mean_path = pathset.stat_interexp_root / f"{src}{mean}"
           stddev_path = pathset.stat_interexp_root / f"{src}{stddev}"

           if not utils.path_exists(mean_path):
               _logger.warning("No data for table '%s': %s not found", src, mean_path)
               continue

           # One row per experiment. Column 0 is the experiment name.
           means = storage.df_read(mean_path, "storage.csv").to_series(1).to_list()
           cells = [f"{m:.3f}" for m in means]

           # Only exists with --spread=2sd
           if utils.path_exists(stddev_path):
               stddevs = storage.df_read(stddev_path, "storage.csv").to_series(1)
               cells = [rf"{c} $\pm$ {s:.3f}" for c, s in zip(cells, stddevs)]

           rows = [rf"{x} & {c} \\" for x, c in zip(info.xticklabels, cells)]
           table = [
               r"\begin{tabular}{rr}",
               rf"{info.xlabel} & {cmdopts['controller']} \\",
               r"\hline",
               *rows,
               r"\end{tabular}",
           ]
           utils.dir_create_checked(pathset.graph_interexp_root, exist_ok=True)
           opath = pathset.graph_interexp_root / f"TB-{src}.tex"
           opath.write_text("\n".join(table) + "\n", encoding="utf-8")
           _logger.info("Wrote %s", opath)


   __all__ = ["proc_batch_exp"]

This uses the :term:`Batch Summary Data` which ``prod.graphs`` creates when it generates
a ``summary_line`` graph:

- ``statistics/inter-exp/<dest>.mean`` has one row per experiment. The columns are the
  name of the experiment, and the value.

- ``statistics/inter-exp/<dest>.stddev`` is the same, for the standard deviation. It only
  exists with ``--spread=2sd``.

``criteria.graph_info()`` returns the same labels as are used for graphs, so you don't
have to work them out from the batch criteria yourself.

Things to get right in any ``--prod`` plugin:

- **Handle missing data.** The user might have run stage 4 without stage 3, or not have
  selected the plugin which creates it. Warn and continue, so that other products are
  still generated.

- **Don't read raw outputs.** Do calculations in stage 3, so that stage 4 stays fast to
  repeat.

Step 4: Run It
==============

``prod.graphs`` must come first, because it creates the data:

.. code-block:: bash

   sierra "${ARGS[@]}" \
     --controller=filter.lowpass \
     --scenario=moving \
     --batch-criteria noise_level.0.8.C5 \
     --prod prod.graphs plugins.results_table \
     --table-src final-error \
     --pipeline 4

The result is ``graphs/inter-exp/TB-final-error.tex``:

.. code-block:: latex

   \begin{tabular}{rr}
   Sensor noise (std. deviation) & filter.lowpass \\
   \hline
   0.0 & 0.280 $\pm$ 0.000 \\
   0.2 & 0.284 $\pm$ 0.030 \\
   0.4 & 0.324 $\pm$ 0.038 \\
   0.6 & 0.335 $\pm$ 0.074 \\
   0.8 & 0.383 $\pm$ 0.056 \\
   \end{tabular}
