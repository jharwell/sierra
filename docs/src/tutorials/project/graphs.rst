..
   Copyright 2026 John Harwell, All rights reserved.

   SPDX-License-Identifier:  MIT

.. _tutorials/project/graphs:

========================
Get the Graphs You Want
========================

This tutorial shows how to go from *"I want to see X"* to a graph of it. It uses
the project from :ref:`tutorials/project/first-project`, including the ``ARGS``
variable defined there. :ref:`plugins/prod/graphs` lists all graph types and
options.

Which Kind of Graph Do I Need?
==============================

Start from the question you want to answer:

.. list-table::
   :header-rows: 1
   :widths: 45 25 30

   * - Question
     - Section in ``graphs.yaml``
     - ``type``

   * - What happened over time in one experiment?
     - ``intra-exp``
     - ``stacked_line``

   * - How does something over time change between experiments?
     - ``inter-exp``
     - ``stacked_line``

   * - How does one number depend on my batch criteria?
     - ``inter-exp``
     - ``summary_line``

   * - How does one number depend on *two* batch criteria?
     - ``inter-exp``
     - ``heatmap``

   * - How are values distributed?
     - Either
     - ``histogram``

   * - Are two values related?
     - Either
     - ``scatterplot``

   * - Which classes get mixed up?
     - ``intra-exp``
     - ``confusion_matrix``

   * - Which controller or scenario is better?
     - See :ref:`tutorials/project/comparing`
     - ``comparison_line``

The Two Files You Need To Edit
==============================

``config/graphs.yaml`` defines graphs, grouped into *categories* with any name you
like. ``config/controllers.yaml`` says which categories to generate for each
controller. So adding a graph always means:

#. Add the graph to a category in ``graphs.yaml``.

#. If it is a new category, add its name to ``graphs`` in ``controllers.yaml``.

.. IMPORTANT:: A category which isn't listed for the controller you are running is
               skipped without a warning. If a graph doesn't show up, check this
               first.

Then regenerate the graphs from the existing results. This doesn't run your
simulator again:

.. code-block:: bash

   sierra "${ARGS[@]}" \
     --controller=filter.lowpass \
     --scenario=moving \
     --batch-criteria noise_level.0.8.C5 \
     --pipeline 3 4

Stage 3 is needed because it only processes output files which are used by a graph
in ``graphs.yaml``. If your change doesn't use a new file, ``--pipeline 4`` is
enough.

One Experiment, Over Time
=========================

Is the filter doing its job? Plot three columns of ``tracking.csv`` against each
other. ``src`` is the output file without its extension, and each column becomes a
line:

.. code-block:: yaml
   :caption: config/graphs.yaml

   intra-exp:
     LN_tracking:
       - src: tracking
         dest: tracking
         type: stacked_line
         cols: [truth, measured, estimate]
         legend: [Signal, Sensor, Filter]
         title: Filter output
         xlabel: Datapoint
         ylabel: Value

This makes one graph per experiment, e.g., ``graphs/c1-exp2/SLN-tracking.png``:

.. figure:: figures/graphs-tracking.png
   :width: 50%

   The filter's output is much less noisy than the sensor, but is always a bit
   behind the signal.

Each line is the average over all runs of the experiment.

All Experiments, Over Time
==========================

Move to the ``inter-exp`` section, and each *experiment* becomes a line instead.
Only one column makes sense here:

.. code-block:: yaml
   :caption: config/graphs.yaml

   inter-exp:
     LN_error:
       - src: tracking
         dest: error-over-time
         type: stacked_line
         cols: [rms_error]
         title: RMS error so far
         xlabel: Datapoint
         ylabel: RMS error

.. figure:: figures/graphs-error-over-time.png
   :width: 50%

   ``graphs/inter-exp/SLN-error-over-time.png``

One Number Per Experiment
=========================

Often a single number per experiment says it best. ``summary_line`` takes one row
of a column (by default the last), and puts your batch criteria on the X axis:

.. code-block:: yaml
   :caption: config/graphs.yaml

   inter-exp:
     SM_error:
       - src: tracking
         dest: final-error
         type: summary_line
         col: rms_error
         title: RMS error at the end of each run
         ylabel: RMS error

To use a different row, set ``index``. If the number you want isn't a value in
your output, but has to be calculated from it, see
:ref:`tutorials/plugins/proc`.

.. figure:: figures/graphs-final-error.png
   :width: 50%

   ``graphs/inter-exp/SM-final-error.png``. The dashed line is a model, which
   is covered in :ref:`tutorials/project/models`.

Two Batch Criteria
==================

``sample_jsonsim`` has a second batch criteria, for how often the sensor reports a
value which is far off. Pass both to run all combinations:

.. code-block:: bash

   sierra "${ARGS[@]}" \
     --project=projects.sample_jsonsim \
     --controller=filter.lowpass \
     --scenario=moving \
     --batch-criteria noise_level.0.8.C5 outlier_rate.0.10.C3

The line graphs above don't work with two criteria, and are skipped. Use a
``heatmap`` instead, where ``z`` is the column to use for the color:

.. code-block:: yaml
   :caption: config/graphs.yaml

   inter-exp:
     HM_error:
       - src: tracking
         dest: error-surface
         type: heatmap
         z: rms_error
         title: RMS error at the end of each run
         zlabel: RMS error

.. figure:: figures/graphs-error-surface.png
   :width: 50%

   ``graphs/inter-exp/HM-error-surface.png``

Adding Error Bands
==================

By default, graphs only show the average. To show how much the runs differ, pass
:ref:`--spread<src/plugins/proc/statistics:sierra---spread>` in *both* stage 3 and
stage 4. It isn't configured per graph:

- ``--spread=2sd`` draws a band of two standard deviations on either side of the
  mean. If your data is roughly normally distributed, about 95% of runs are inside
  it. Use this to see how much runs differ. The band doesn't get narrower as you
  add runs, but settles at a fixed width.

- ``--spread=conf95`` draws the 95% confidence interval of the mean. Use this to
  see whether means differ (see :ref:`tutorials/project/comparing`). It gets
  narrower as you add runs, and needs at least 2.

- ``--spread=bw`` draws a box and whiskers around each point.

- ``--center=median --spread=iqr`` plots the median, and a band containing the
  middle half of the runs. Use this if a few runs are very different from the
  rest.

Columns From Different Files
============================

If the columns you want are in different files, use ``sources`` instead of ``src``
and ``cols``. ``as`` renames a column, which you need if both have the same name:

.. code-block:: yaml
   :caption: config/graphs.yaml

   intra-exp:
     LN_sensors:
       - sources:
           - file: sensors/primary/readings
             cols:
               - {name: reading, as: primary}
           - file: sensors/backup/readings
             cols:
               - {name: reading, as: backup}
         dest: sensors
         type: stacked_line
         legend: [Primary, Backup]
         title: Sensor readings
         xlabel: Datapoint
         ylabel: Value

Making Graphs for a Paper or a Talk
===================================

- :ref:`--plot-large-text<src/plugins/prod/graphs:sierra---plot-large-text>` makes
  all text bigger, for slides or small figures.

- ``--graphs-backend=bokeh`` generates interactive ``.html`` instead of ``.png``.

- ``--plot-log-yscale`` uses a logarithmic Y axis. For a single graph, set ``logy:
  true`` on it instead.

- To put the numbers in a table, see :ref:`tutorials/plugins/prod`.

My Graph Didn't Show Up
=======================

#. Is its category listed under ``graphs`` for the controller in
   ``controllers.yaml``?

#. Does ``src`` match the output file exactly, including any directories? The path
   is relative to the output directory of the run, without the extension.

#. Did you run stage 3 after adding it?

#. Does the type work with the number of batch criteria you are using?

Run with ``--log-level=DEBUG`` to see which categories were enabled and which
files were found.
