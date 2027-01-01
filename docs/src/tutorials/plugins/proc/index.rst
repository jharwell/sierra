..
   Copyright 2026 John Harwell, All rights reserved.

   SPDX-License-Identifier:  MIT

.. _tutorials/plugins/proc:

=================================================
New Experiment Results Processing Plugin (--proc)
=================================================

Write a ``--proc`` plugin if you want to calculate something from your output files
in stage 3 which SIERRA doesn't. This tutorial writes one which finds the *largest*
error in each run of the project from :ref:`tutorials/project/first-project`, and
graphs it. The result is ``plugins/peak_error`` in the :xref:`sample project repo
<SIERRA_SAMPLE_PROJECT>`.

This can't be done with ``proc.statistics``. It averages all runs together first, and
the largest value of the average isn't the average of the largest values (see
:ref:`arch/adr/0011`).

Before starting, see :ref:`concepts/dataflow/stage3` for how data flows through stage
3.

Step 1: Create the Plugin
=========================

Every plugin is a directory with an empty ``.sierraplugin`` file, and an
``__init__.py`` which says what kind of plugin it is (see
:ref:`tutorials/plugins/devguide/schemas`):

.. code-block:: bash

   mkdir -p $HOME/research/mycode/plugins/peak_error
   cd $HOME/research/mycode/plugins/peak_error
   touch .sierraplugin

.. code-block:: python
   :caption: __init__.py

   def sierra_plugin_type() -> str:
       return "pipeline"

``$HOME/research/mycode`` must be on :envvar:`SIERRA_PLUGIN_PATH`. The name of the
plugin is then ``plugins.peak_error``.

Step 2: Process the Results
===========================

SIERRA calls ``proc_batch_exp()`` in ``plugin.py`` once:

.. code-block:: python
   :caption: plugin.py

   """Example ``--proc`` plugin: the largest error in each run.

   See https://sierra.readthedocs.io/en/master/src/tutorials/plugins/proc/index.html
   """

   import pathlib

   import polars as pl

   import sierra.core.variables.batch_criteria as bc
   from sierra.core import batchroot, config, storage, types, utils


   def proc_batch_exp(
       main_config: types.YAMLDict,
       cmdopts: types.Cmdopts,
       pathset: batchroot.PathSet,
       criteria: bc.XVarBatchCriteria,
   ) -> None:
       # Only process what --exp-range selects
       exps = utils.exp_range_calc(
           cmdopts["exp_range"], pathset.output_root, criteria.gen_exp_names()
       )
       leaf = main_config["sierra"]["run"]["output_leaf"]
       for exp in exps:
           _process_exp(exp, pathset.stat_root / exp.name, leaf, cmdopts["storage"])


   def _process_exp(
       exp_output_root: pathlib.Path, exp_stat_root: pathlib.Path, leaf: str, medium: str
   ) -> None:
       # Compute the value for each run first, and only then average across runs.
       peaks = []
       for run in sorted(exp_output_root.iterdir()):
           df = storage.df_read(run / leaf / "tracking.csv", medium)
           peaks.append(df["error"].abs().max())

       result = pl.Series("peak_error", peaks)
       utils.dir_create_checked(exp_stat_root, exist_ok=True)

       # Using the same file extensions as proc.statistics means that prod.graphs
       # can plot the result, including error bands.
       mean = config.STATS["mean"].spreads["none"].exts["mean"]
       stddev = config.STATS["mean"].spreads["2sd"].exts["stddev"]
       for ext, value in ((mean, result.mean()), (stddev, result.std())):
           storage.df_write(
               pl.DataFrame({"peak_error": [value]}),
               exp_stat_root / f"peak-error{ext}",
               "storage.csv",
           )


   __all__ = ["proc_batch_exp"]

The arguments are:

- ``main_config``: The contents of the project's ``main.yaml``. Here, it says where
  each run put its output.

- ``cmdopts``: All cmdline arguments, as a dictionary.

- ``pathset``: All directories for this :term:`Batch Experiment`. See
  :class:`~sierra.core.batchroot.PathSet`.

- ``criteria``: The batch criteria. ``gen_exp_names()`` returns the name of each
  experiment, which is also the name of its directory.

Things to get right in any ``--proc`` plugin:

- **Respect** ``--exp-range``, with ``exp_range_calc()``.

- **Read files with** ``storage.df_read()``, so that the plugin works with any
  ``--storage`` plugin.

- **Write to** ``pathset.stat_root / <experiment>``, if you want to graph the
  result. ``prod.graphs`` looks for ``.mean`` files there, and ``.stddev`` files
  for the error bands with ``--spread=2sd``. For ``--spread=conf95``, it looks for ``.ci95``
  files, with the distance from the mean to either end of the interval.

.. WARNING:: Be careful with ``multiprocessing``. SIERRA creates processes with
             ``fork()``, and Polars can deadlock in a forked process if it was
             already used in the parent, e.g., by a plugin which ran before
             yours. If your plugin is fast enough, process experiments one after
             the other, as above. If not, use
             ``multiprocessing.get_context("spawn")``, and respect
             ``--processing-parallelism``.

Step 3: Graph It
================

To ``prod.graphs``, this looks like any other result. ``src`` is the name of the file
the plugin wrote:

.. code-block:: yaml
   :caption: config/graphs.yaml

   inter-exp:
     SM_peak_error:
       - src: peak-error
         dest: peak-error
         type: summary_line
         col: peak_error
         title: Largest error in each run
         ylabel: Error

Add ``SM_peak_error`` to ``graphs`` for each controller in ``controllers.yaml`` as
well.

Step 4: Run It
==============

Plugins run in the order they are given. This replaces the default list, so include
the built-in ones you still want:

.. code-block:: bash

   sierra "${ARGS[@]}" \
     --controller=filter.lowpass \
     --scenario=moving \
     --batch-criteria noise_level.0.8.C5 \
     --proc proc.statistics proc.collate plugins.peak_error \
     --pipeline 3 4

.. figure:: figures/peak-error.png
   :width: 50%

   ``graphs/inter-exp/SM-peak-error.png``

Next Steps
==========

- If your plugin needs cmdline arguments, see
  :ref:`tutorials/plugins/devguide/cmdline`.

- If it only makes sense after or before another plugin, say so in its
  documentation. SIERRA doesn't check the order.
