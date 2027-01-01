..
   Copyright 2026 John Harwell, All rights reserved.

   SPDX-License-Identifier:  MIT

.. _tutorials/project/comparing:

=================================
Compare Controllers or Scenarios
=================================

Stages 1-4 look at one controller in one scenario. Stage 5 puts the results of
several on the same graph. This tutorial uses ``sample_jsonsim`` to answer two
questions:

- Which filter has the least error?

- How much harder is it for a filter if the signal moves?

It uses the ``ARGS`` variable from :ref:`tutorials/project/first-project`. For all
options, see :ref:`plugins/compare/graphs`.

Step 1: Run Everything You Want To Compare
==========================================

Stage 5 only collects results which already exist. Use the same
``--sierra-root``, batch criteria, template and ``--n-runs`` for all of them:

.. code-block:: bash

   for scenario in steady moving; do
     for controller in filter.raw filter.average filter.lowpass; do
       sierra "${ARGS[@]}" \
         --project=projects.sample_jsonsim \
         --spread=conf95 \
         --controller=$controller \
         --scenario=$scenario \
         --batch-criteria noise_level.0.8.C5
     done
   done

This replaces the ``--spread=2sd`` in ``ARGS``. ``conf95`` shows how precisely the averages
are known, which is what matters when comparing them.

Step 2: Define the Comparison Graphs
====================================

.. code-block:: yaml
   :caption: config/graphs.yaml

   inter-controller:
     - src: error-over-time
       dest: cc-final-error
       type: comparison_line
       title: RMS error by filter
       label: RMS error

   inter-scenario:
     - src: error-over-time
       dest: sc-final-error
       type: comparison_line
       title: RMS error by scenario
       label: RMS error

``src`` is the ``dest`` of a graph from stage 4, which **must** be a
``stacked_line`` graph from the ``inter-exp`` section. Here it is the
``error-over-time`` graph from :ref:`tutorials/project/graphs`. From it, stage 5
takes the last point of each line; set ``index`` to use another one.

Unlike the graphs for stage 4, these are not in a category, and don't need to be
listed in ``controllers.yaml``.

Step 3: Compare Controllers
===========================

.. code-block:: bash

   sierra "${ARGS[@]}" \
     --project=projects.sample_jsonsim \
     --spread=conf95 \
     --pipeline 5 \
     --across=controllers \
     --things=filter.raw,filter.average,filter.lowpass \
     --scenario=moving \
     --batch-criteria noise_level.0.8.C5 \
     --bc-cardinality=1

- ``--across`` is what kind of thing to compare, and ``--things`` is which ones.

- ``--scenario`` is which scenario to compare them in. You can only leave it out if
  all of them have been run in just one.

- ``--bc-cardinality`` is the number of batch criteria.

The result is in
``filter.raw+filter.average+filter.lowpass-cc/moving/template-noise_level.0.8.C5/graphs/``,
next to the directories for each controller. Do the same with ``--scenario=steady``, and
the answer depends on the scenario:

.. list-table::
   :widths: 50 50

   * - .. figure:: figures/compare-steady.png

          ``--scenario=steady``. Both filters are much better than nothing.

     - .. figure:: figures/compare-moving.png

          ``--scenario=moving``. With little noise, *not* filtering is best,
          because filters lag behind the signal.

Each scenario has its own directory, so you can look at both. See
:ref:`user-guide/comparator-usage/outputs` for the full layout.

Step 4: Compare Scenarios
=========================

This time there is one controller, and ``--things`` are scenarios:

.. code-block:: bash

   sierra "${ARGS[@]}" \
     --project=projects.sample_jsonsim \
     --spread=conf95 \
     --pipeline 5 \
     --across=scenarios \
     --things=steady,moving \
     --controller=filter.lowpass \
     --batch-criteria noise_level.0.8.C5 \
     --bc-cardinality=1

.. figure:: figures/compare-scenarios.png
   :width: 50%

   Most of the filter's error when the signal moves is from lag, not from noise.

Is the Difference Real?
=======================

With ``--spread=conf95``, each line has a band which is the 95% confidence interval of its
average:

- **The bands don't overlap:** The averages are different at that point, with at least 95%
  confidence. Above, ``filter.raw`` is clearly worse than both filters with a steady signal
  as soon as there is any noise.

- **The bands overlap:** You can't tell yet. This does *not* mean that the controllers are
  the same, but that any difference is too small to see with this many runs. If it matters,
  use more runs, which makes the bands narrower.

To conclude that two controllers are *practically* the same, use enough runs that the bands
are much narrower than the smallest difference you would care about, and check that they
still overlap.

Two things to be careful about:

- A real difference can still be too small to matter.

- Every point on the X axis is a separate comparison. With many of them, one can be separate
  by chance, so look for a difference over a range.

If the bands only overlap a little, a statistical test on the values of each run, such as
Welch's t-test, can find a difference which the graph doesn't show. :ref:`plugins/proc/collate`
puts the values in one file.

Don't use ``--spread=2sd`` for this. Its bands show how much *runs* differ, so they don't get
narrower with more runs, even if the averages are clearly different (see
:ref:`arch/adr/0036`).

With Two Batch Criteria
=======================

Pass ``--bc-cardinality=2`` to compare controllers which were run with two batch
criteria. The first is on the X axis, and there is one graph for each value of the
second. Set ``primary_axis: 1`` on the graph to swap them. Scenarios can only be
compared with one.

If Something Is Missing
=======================

Stage 5 skips anything it can't compare, and warns about it:

- *"run on multiple selected batch roots"*: A controller has been run with more than
  one scenario under this ``--sierra-root``. Pass ``--scenario``. If it was run with
  more than one ``--expdef-template``, use a separate ``--sierra-root`` for each.

- *"not run on any selected batch roots"*: There are no results for a controller with
  these batch criteria. Check its spelling in ``--things``, and that
  ``--batch-criteria`` is the same as in stages 1-4.

- *"No batch experiments to compare"*: The same, but for all of them.

To compare in a way that these graphs don't support, such as in a table, see
:ref:`tutorials/plugins/compare`.
