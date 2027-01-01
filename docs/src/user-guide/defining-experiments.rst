..
   Copyright 2026 John Harwell, All rights reserved.

   SPDX-License-Identifier:  MIT

.. _user-guide/defining-experiments:

====================
Defining Experiments
====================

This page is about going from a question to a SIERRA command. For what the terms mean,
see :ref:`concepts/exp-design` and :ref:`concepts/batch-criteria`.

Start With the Question
=======================

Say what you want to know in one sentence, and it usually maps directly to cmdline
arguments:

    How does the *error* of a *low-pass filter* depend on *sensor noise* if the *signal is
    moving*?

.. list-table::
   :header-rows: 1
   :widths: 40 30 30

   * - Part of the question
     - Here
     - Argument

   * - What are you testing?
     - Low-pass filter
     - ``--controller``

   * - Under what conditions?
     - Moving signal
     - ``--scenario``

   * - What do you want to vary?
     - Sensor noise
     - ``--batch-criteria``

   * - What do you want to measure?
     - Error
     - ``graphs.yaml``; see :ref:`tutorials/project/graphs`

   * - What stays the same?
     - Everything else
     - ``--expdef-template``, or
       :ref:`variables <user-guide/vars>`

Batch Criteria, Controller, or Scenario?
========================================

You can often express something in more than one way. What matters is what you want to do
with the results:

- Make it a **batch criteria** if you want to see a *trend*. It becomes the X axis of
  graphs, so it should be a number, or at least have an order.

- Make it a **controller** if it is one of several *alternatives* you want to compare,
  such as different algorithms, or different versions of one.

- Make it a **scenario** if you want to know whether your conclusions *still hold* under
  different conditions.

Controllers and scenarios are each run separately, and compared in :ref:`stage 5
<tutorials/project/comparing>`.

Choosing a Batch Criteria
=========================

#. Look for an existing one. Your project's are in its ``variables/`` directory, and some
   engines come with their own, such as ``population_size`` for :ref:`ARGoS
   <plugins/engine/argos>`.

#. If there isn't one, :ref:`write one <tutorials/project/new-bc>`. For a value in your
   input file this is about 50 lines of code.

#. If you don't want to vary anything, use ``builtin.MonteCarlo.C1``. This is one
   experiment with ``--n-runs`` runs, which only differ in their random seed.

Choosing the Range
==================

Start with a few experiments over a wide range. When you know where the interesting part
is, look at it in more detail:

.. code-block:: bash

   # Noise from 0.0 to 0.8 in 3 steps
   sierra ... --batch-criteria noise_level.0.8.C3

   # The filter starts to pay off somewhere below 0.4
   sierra ... --batch-criteria noise_level.0.4.C9

These are different batch criteria to SIERRA, so the results are stored in different
directories, and the first ones aren't overwritten.

Include the simplest case, such as no noise, if you know what the result should be. It is
an easy way to notice mistakes.

Varying More Than One Thing
===========================

.. code-block:: bash

   sierra ... --batch-criteria noise_level.0.8.C5 outlier_rate.0.10.C3

This runs all combinations, so 5 x 3 = 15 experiments. Before doing this, consider:

- Whether you expect the two to *interact*. If not, two batches with one criteria each are
  cheaper, and easier to read.

- The number of simulations, which is the product of all sizes, times ``--n-runs``.

- What to do with the results. Graphs of two batch criteria are heatmaps, which don't show
  how much runs differ. For three or more, SIERRA can't generate graphs across experiments,
  so you need your own :ref:`--prod plugin <tutorials/plugins/prod>`.

Choosing the Number of Runs
===========================

If your simulator is random, one run doesn't tell you much. Do a quick batch with a few
runs and ``--spread=conf95``:

- If the bands of the things you want to tell apart don't overlap, you have enough (see
  :ref:`tutorials/project/comparing`).

- Otherwise, use more runs. The width of the bands is roughly proportional to one over the
  square root of the number of runs, so to halve it, you need four times as many.

If the band has no width at all, all of your runs are the same. This usually means that
your project doesn't pass on the random seed (see :ref:`tutorials/project/generators/exp`).

If your simulator isn't random, use ``--n-runs=1``.

Check Before Running
====================

Before starting something which takes hours, only generate the inputs, and look at a few of
them:

.. code-block:: bash

   sierra ... --pipeline 1

- Compare the first and last experiment. Do they only differ in what you wanted to vary?

- Compare two runs in one experiment. They should only differ in the random seed and
  output paths.

- Look for warnings in SIERRA's output. If a change can't be applied, e.g., because of a
  typo in a path, SIERRA warns and continues (see :ref:`arch/adr/0023`).

Then try one experiment, with
:ref:`--exp-range=0:0<src/reference/cli:sierra---exp-range>`, before running all of them
as described in :ref:`user-guide/running-experiments`.
