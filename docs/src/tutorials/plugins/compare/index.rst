..
   Copyright 2026 John Harwell, All rights reserved.

   SPDX-License-Identifier:  MIT

.. _tutorials/plugins/compare:

=========================================
New Product Comparison Plugin (--compare)
=========================================

Write a ``--compare`` plugin if you want to compare results in a way that
:ref:`plugins/compare/graphs` doesn't support. This tutorial writes one which makes a
table with a column for each controller, and says which one is best in each
experiment. The result is ``plugins/compare_table`` in the :xref:`sample project repo
<SIERRA_SAMPLE_PROJECT>`.

Before starting, see :ref:`concepts/dataflow/stage5` for how data flows through stage 5,
and follow step 1 of :ref:`tutorials/project/comparing` to have something to compare.

Step 1: Create the Plugin
=========================

Every plugin is a directory with an empty ``.sierraplugin`` file, and an
``__init__.py`` which says what kind of plugin it is (see
:ref:`tutorials/plugins/devguide/schemas`):

.. code-block:: bash

   mkdir -p $HOME/research/mycode/plugins/compare_table
   cd $HOME/research/mycode/plugins/compare_table
   touch .sierraplugin

.. code-block:: python
   :caption: __init__.py

   def sierra_plugin_type() -> str:
       return "pipeline"

``$HOME/research/mycode`` must be on :envvar:`SIERRA_PLUGIN_PATH`. The name of the
plugin is then ``plugins.compare_table``.

Step 2: Decide What To Compare
==============================

Users can compare *across* controllers or scenarios. ``--across`` and ``--things`` are
defined by ``compare.graphs``, not by SIERRA itself. You can either:

- Use them, and tell users to select ``compare.graphs`` as well. This is what we will
  do.

- Define your own arguments in ``cmdline.py``. They must have different names, or your
  plugin can't be used at the same time as ``compare.graphs``.

Step 3: Compare
===============

Stages 1-4 each work on one :term:`Batch Experiment`, so their plugins are given its
directories and batch criteria. In stage 5 there are several, so your plugin must find
them. SIERRA calls ``proc_exps()`` in ``plugin.py`` once:

.. code-block:: python
   :caption: plugin.py

   """Example ``--compare`` plugin: a table with one column per controller.

   See https://sierra.readthedocs.io/en/master/src/tutorials/plugins/compare/index.html
   """

   import argparse
   import logging
   import pathlib

   import polars as pl

   from sierra.core import batchroot, config, storage, types, utils

   _logger = logging.getLogger(__name__)

   #: The summary_line graph whose data is compared.
   _SRC = "final-error"


   def proc_exps(
       main_config: types.YAMLDict, cmdopts: types.Cmdopts, cli_args: argparse.Namespace
   ) -> None:
       if cmdopts["across"] != "controllers":
           _logger.warning("Only --across=controllers is supported")
           return

       controllers = cmdopts["things"].split(",")
       ext = config.STATS["mean"].spreads["none"].exts["mean"]
       template = pathlib.Path(cmdopts["expdef_template"]).stem.replace("-", "")
       leaf = batchroot.ExpRootLeaf(cli_args.batch_criteria, template)

       table = {}
       for controller in controllers:
           # Everything but the controller is the same in all the batches compared.
           pathset = batchroot.from_exp(
               cmdopts["sierra_root"],
               cmdopts["project"],
               leaf,
               controller,
               cmdopts["scenario"],
           )
           ipath = pathset.stat_interexp_root / f"{_SRC}{ext}"
           if not utils.path_exists(ipath):
               _logger.warning("Leaving out %s: %s not found", controller, ipath)
               continue

           df = storage.df_read(ipath, "storage.csv")
           table["Experiment"] = df.to_series(0).to_list()
           table[controller] = df.to_series(1).to_list()

       if not table:
           return

       result = pl.DataFrame(table)
       compared = [c for c in result.columns if c != "Experiment"]
       best = [min(compared, key=row.__getitem__) for row in result.iter_rows(named=True)]
       result = result.with_columns(pl.Series("Lowest", best))

       oroot = pathlib.Path(cmdopts["sierra_root"]) / cmdopts["project"] / "tables"
       utils.dir_create_checked(oroot, exist_ok=True)
       opath = oroot / f"{'+'.join(controllers)}-{cmdopts['scenario']}-{_SRC}.csv"
       storage.df_write(result, opath, "storage.csv")
       _logger.info("Wrote %s", opath)


   __all__ = ["proc_exps"]

``batchroot.from_exp()`` returns the same :class:`~sierra.core.batchroot.PathSet` which
plugins in stages 3 and 4 get. The directory it is for depends on:

- ``--project``, ``--controller`` and ``--scenario``.

- The *leaf*, which is the name of the template and the batch criteria, e.g.,
  ``template-noise_level.0.8.C5``. Dashes in the name of the template are removed.

Things to get right in any ``--compare`` plugin:

- **Expect missing results.** Not everything in ``--things`` might have been run. Leave
  out what is missing, and say so.

- **Put output next to the controllers**, in ``<sierra_root>/<project>/``. It doesn't
  belong to any one of them.

- **Make sure output for different comparisons has different names**, so that one
  doesn't replace another.

Step 4: Run It
==============

.. code-block:: bash

   sierra "${ARGS[@]}" \
     --project=projects.sample_jsonsim \
     --pipeline 5 \
     --compare compare.graphs plugins.compare_table \
     --across=controllers \
     --things=filter.raw,filter.average,filter.lowpass \
     --scenario=moving \
     --batch-criteria noise_level.0.8.C5 \
     --bc-cardinality=1

The result is
``tables/filter.raw+filter.average+filter.lowpass-moving-final-error.csv``:

.. code-block:: text

   Experiment,filter.raw,filter.average,filter.lowpass,Lowest
   c1-exp0,0.00000000,0.28001500,0.28010227,filter.raw
   c1-exp1,0.19093121,0.29750614,0.28363791,filter.raw
   c1-exp2,0.38709929,0.30831625,0.32363213,filter.average
   c1-exp3,0.62706540,0.32902678,0.33513651,filter.average
   c1-exp4,0.77931633,0.40044666,0.38275790,filter.lowpass

Without filtering, the error is lowest with little noise. With more noise, it is worth
using a filter even though it lags behind the signal.

Next Steps
==========

:class:`~sierra.plugins.compare.graphs.comparator.BaseComparator` checks that things can
be compared before comparing them, which you may want to reuse if your plugin is more
complicated than this.
