..
   Copyright 2026 John Harwell, All rights reserved.

   SPDX-License-Identifier:  MIT

.. _user-guide/postprocessing:

=======================
Post-Processing Results
=======================

Stage 3 turns the :term:`Raw Output Data` of each run into :term:`Processed Output Data` for
stage 4. It never changes the raw output (unless you tell it to compress it), so you can
repeat it as often as you like:

.. code-block:: bash

   sierra ... --pipeline 3 4

What To Run
===========

``--proc`` is a list of plugins, which are run in order. For what each one does, see
:ref:`plugins/proc`.

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - I want to...
     - Use

   * - Get averages and error bands for graphs
     - ``proc.statistics`` (default)

   * - Have the values of a column from all runs in one file
     - ``proc.collate`` (default)

   * - Calculate something from each run
     - A :ref:`plugin of your own <tutorials/plugins/proc>`

   * - Compare results against an equation
     - ``proc.modelrunner``; see :ref:`tutorials/project/models`

   * - Make images for a video
     - ``proc.imagize``; see :ref:`tutorials/project/videos`

   * - Use one run instead of averages
     - ``proc.pseudostats``

   * - Save disk space
     - ``proc.compress``, and ``proc.decompress`` to undo it

.. IMPORTANT:: ``--proc`` replaces the default, ``proc.statistics proc.collate``. If you add
               a plugin, list these as well, or you won't have the data for most graphs.

.. _user-guide/postprocessing/chain:

Order Matters
=============

Plugins often use what an earlier one created:

.. code-block:: bash

   # Models can use collated data
   sierra ... --proc proc.statistics proc.collate proc.modelrunner

   # Compress last, after everything has been read
   sierra ... --proc proc.statistics proc.collate proc.compress

   # Process compressed results again
   sierra ... --proc proc.decompress proc.statistics proc.collate proc.compress

The constraints for each plugin are documented on its page:

- :ref:`plugins/proc/statistics/ordering`
- :ref:`plugins/proc/collate/ordering`
- :ref:`plugins/proc/compress/ordering`
- :ref:`plugins/proc/decompress/ordering`
- :ref:`plugins/proc/imagize/ordering`
- :ref:`plugins/proc/modelrunner/ordering`
- :ref:`plugins/proc/pseudostats/ordering`

Which Files Are Processed
=========================

``proc.statistics`` only processes output files which are the ``src`` of a graph in
``graphs.yaml``. So if you add a graph which uses a new file, run stage 3 again before stage
4.

Choosing Statistics
===================

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - Arguments
     - Result

   * - (default)
     - Mean of all runs, without error bands

   * - ``--spread=2sd``
     - Mean, and a band of two standard deviations to either side. Shows how much runs
       differ.

   * - ``--spread=conf95``
     - Mean, and its 95% confidence interval. Shows whether means differ.

   * - ``--spread=bw``
     - Mean, and a box and whiskers

   * - ``--center=median --spread=iqr``
     - Median, and a band containing the middle half of the runs

Pass the same values to stages 3 and 4, because stage 3 calculates the statistics, and stage
4 draws them.

.. NOTE:: ``--center=median`` leaves out columns with text, so it can't be used for graphs
          which need them, such as confusion matrices.

Where the Results Are
=====================

In the directory of the :term:`Batch Experiment`::

  statistics/
  ├── c1-exp0/              <- one file per output file, averaged over runs
  │   ├── tracking.mean
  │   └── tracking.stddev
  ├── c1-exp1/
  │   └── ...
  └── inter-exp/
      └── c1-exp0/          <- from proc.collate: one column per run
          └── tracking-rms_error.csv

All of them are ``.csv`` files, whatever their extension, so you can also open them with
other tools. See :ref:`concepts/run-time-tree` for everything else.

If It Is Slow or Runs Out of Memory
===================================

- :ref:`--processing-parallelism<src/reference/cli:sierra---processing-parallelism>` is how
  many processes to use. More is faster, but needs more memory.

- ``--processing-mem-limit`` limits how much memory to use, in percent.

- :ref:`--exp-range<src/reference/cli:sierra---exp-range>` only processes some
  experiments, which is useful for trying things out.
