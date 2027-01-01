.. _plugins/prod/graphs:

================
Graph Generation
================

This plugin generates graphs in stage 4. You describe each graph in ``graphs.yaml``: what
type it is, and what should be on it. SIERRA gets the data out of your runs, averages it,
combines it across experiments, and labels the axes. You don't write any plotting code.

Each graph can be a static image (``matplotlib``), for papers and presentations, or an
interactive widget (``bokeh``), for webpages. The configuration is the same for both. See
:ref:`arch/adr/0024` for why SIERRA has its own way to describe graphs.

.. _plugins/prod/graphs/choosing:

Which Graph Do I Need?
======================

There are two kinds of graphs:

- *Intra-experiment* graphs show what happened in one :term:`Experiment`. You get one for
  each experiment.

- *Inter-experiment* graphs compare all experiments in a batch, so they show the effect of
  your :term:`Batch Criteria`. You get one in total.

.. list-table::
   :header-rows: 1
   :widths: 40 24 18 18
   :align: left

   * - Question
     - Graph type
     - Intra-experiment
     - Inter-experiment

   * - :ref:`How does something change over time? <plugins/prod/graphs/ex-stacked>`
     - ``stacked_line``
     - Yes
     - Yes

   * - :ref:`Which value of a parameter is best? <plugins/prod/graphs/ex-summary>`
     - ``summary_line``
     - No
     - Yes

   * - :ref:`How do two things together affect a third? <plugins/prod/graphs/ex-heatmap>`
     - ``heatmap``
     - Yes
     - With two batch criteria

   * - :ref:`How are two measurements related? <plugins/prod/graphs/ex-scatter>`
     - ``scatterplot``
     - Yes
     - Yes

   * - :ref:`What values are typical, and how rare are others? <plugins/prod/graphs/ex-histogram>`
     - ``histogram``
     - Yes
     - Yes

   * - :ref:`What does a classifier get wrong? <plugins/prod/graphs/ex-confusion>`
     - ``confusion_matrix``
     - Yes
     - No

   * - :ref:`How good is a classifier, whatever threshold you choose?
       <plugins/prod/graphs/ex-roc>`
     - ``roc``
     - Yes
     - No

   * - :ref:`Does a classifier know when it is wrong? <plugins/prod/graphs/ex-roc>`
     - ``risk_coverage``
     - Yes
     - No

   * - :ref:`Are there groups in data with many dimensions? <plugins/prod/graphs/ex-tsne>`
     - ``tsne``
     - Yes
     - No

   * - :ref:`How are things connected? <plugins/prod/graphs/ex-network>`
     - ``network``
     - Yes
     - No

To compare several controllers or scenarios on one graph, see
:ref:`plugins/compare/graphs`. To make videos out of graphs, see :ref:`plugins/proc/imagize`.

.. _plugins/prod/graphs/packages:

OS Packages
===========

.. tab-set::

   .. tab-item:: Ubuntu

      .. code-block:: bash

          apt-get install \
                  cm-super \
                  texlive-fonts-recommended \
                  texlive-latex-extra \
                  dvipng


   .. tab-item:: OSX

      .. code-block:: bash

         brew install --cask mactex-no-gui

Usage
=====

``prod.graphs`` is in ``--prod`` by default. Graphs are written to ``<batchroot>/graphs``,
with a directory for each experiment. E.g.::

  |-- <batchroot>
      |-- graphs
          |-- c1-exp0
          |-- c1-exp1
          |-- c1-exp2
          |-- c1-exp3
          |-- inter-exp

``inter-exp/`` contains graphs which are generated across experiments in the
batch from :term:`Batch Summary Data` files.

This plugin requires one of the following stage 3 plugins to have been run:

- :ref:`plugins/proc/statistics` (linegraphs, histograms). Without this, no
  statistics can be included.

- :ref:`plugins/proc/pseudostats`

.. _plugins/prod/graphs/examples:

Examples
========

Each example starts with a question, and shows the configuration and command which answer
it. All of them are from the :xref:`sample project <SIERRA_SAMPLE_PROJECT>`, and you can run
them yourself. These arguments are the same each time:

.. code-block:: bash

   SAMPLE=$HOME/git/sierra-sample-project
   export SIERRA_PLUGIN_PATH=$SAMPLE

   # A filter which tries to follow a noisy signal
   JSONSIM=(
     --sierra-root=$HOME/exp
     --project=projects.sample_jsonsim
     --engine=plugins.jsonsim
     --jsonsim-path=$SAMPLE/plugins/jsonsim/jsonsim.py
     --expdef=expdef.json
     --expdef-template=$SAMPLE/exp/jsonsim/template.json
   )

   # A classifier which tries to recognize radio signals
   YAMLSIM=(
     --sierra-root=$HOME/exp
     --project=projects.sample_yamlsim
     --engine=plugins.yamlsim
     --yamlsim-path=$SAMPLE/plugins/yamlsim/yamlsim.py
     --expdef=expdef.yaml
     --expdef-template=$SAMPLE/exp/yamlsim/template.yaml
   )

Each example has the graphs from both backends. To get the interactive ones, add
``--graphs-backend=bokeh``.

.. _plugins/prod/graphs/ex-stacked:

Linegraph: How Does Something Change Over Time?
-----------------------------------------------

A sensor measures a signal, but its readings are noisy. A filter tries to recover the signal.
Does it work? Plot all three on one graph, by listing three columns. To see whether it still
works with more noise, plot one column from every experiment:

.. tab-set::

   .. tab-item:: YAML config

      .. code-block:: YAML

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

         inter-exp:
           LN_error:
             - src: tracking
               dest: error-over-time
               type: stacked_line
               cols: [rms_error]
               title: RMS error so far
               xlabel: Datapoint
               ylabel: RMS error

   .. tab-item:: SIERRA cmd

      .. code-block:: bash

         sierra "${JSONSIM[@]}" \
           --controller=filter.lowpass \
           --scenario=moving \
           --batch-criteria noise_level.0.8.C5 \
           --exp-setup=exp_setup.T100.K1 \
           --n-runs=32

.. tab-set::

   .. tab-item:: matplotlib

      .. list-table::
         :header-rows: 0
         :widths: 50 50

         * - .. figure:: figures/graphs/tracking-none/c1-exp4/SLN-tracking.png

                **One experiment.** The filter is much smoother than the sensor, but
                that has a price: it is always late.

           - .. figure:: figures/graphs/tracking-none/inter-exp/SLN-error-over-time.png

                **All experiments**, from no noise (``c1-exp0``) to a lot
                (``c1-exp4``). Even without noise there is an error, because of the
                delay.

   .. tab-item:: bokeh

      .. raw:: html
         :file: figures/graphs/tracking-none/c1-exp4/SLN-tracking.html

      .. raw:: html
         :file: figures/graphs/tracking-none/inter-exp/SLN-error-over-time.html

The simulator only writes one ``.csv`` file per run. SIERRA ran it 160 times, averaged the 32
runs of each experiment, and collected the ``rms_error`` column from all experiments into one
file. That file is also there for you to use; see :ref:`plugins/prod/graphs/data-shapes`.

These graphs can also show how much the runs differ; see :ref:`plugins/prod/graphs/stats`.

.. _plugins/prod/graphs/ex-summary:

Summary Linegraph: Which Value of a Parameter Is Best?
------------------------------------------------------

The filter has a *gain*. With a low one it is smooth but late, and with a high one it is fast
but noisy. So there has to be a best value in between. Where? A summary linegraph takes one
number from each experiment, by default the last one in a column, and plots it against the
batch criteria:

.. tab-set::

   .. tab-item:: YAML config

      .. code-block:: YAML

         inter-exp:
           SM_error:
             - src: tracking
               dest: final-error
               type: summary_line
               col: rms_error
               title: RMS error at the end of each run
               ylabel: RMS error
               legend: [Simulated]

   .. tab-item:: SIERRA cmd

      .. code-block:: bash

         sierra "${JSONSIM[@]}" \
           --controller=filter.adjustable \
           --scenario=moving \
           --batch-criteria filter_gain.1.9.C9 \
           --exp-setup=exp_setup.T100.K1 \
           --n-runs=64

.. tab-set::

   .. tab-item:: matplotlib

      .. list-table::
         :header-rows: 0
         :widths: 50 50

         * - .. figure:: figures/graphs/64-runs-none/inter-exp/SM-final-error.png

                The best gain is between 0.5 and 0.6. Lower gets bad quickly, and
                higher slowly.

           -

   .. tab-item:: bokeh

      .. raw:: html
         :file: figures/graphs/64-runs-none/inter-exp/SM-final-error.html

The X axis comes from the batch criteria, so there is nothing to configure. To find the best
value for something else, all you need is another batch criteria on the command line.

.. _plugins/prod/graphs/ex-heatmap:

Heatmap: How Do Two Things Together Affect a Third?
---------------------------------------------------

Is that still the best gain if the sensor is better or worse? Use two batch criteria at once,
and plot a heatmap. Within a single experiment, a heatmap shows data which already has
``x``, ``y`` and ``z`` columns. Here, that is how often each size of error occurs while the
signal changes faster and faster:

.. tab-set::

   .. tab-item:: YAML config

      .. code-block:: YAML

         intra-exp:
           HM_error:
             - src: error-map
               dest: error-map
               type: heatmap
               title: Filter error over time
               xlabel: Part of run
               ylabel: Error
               zlabel: Fraction of datapoints

         inter-exp:
           HM_error:
             - src: tracking
               dest: error-surface
               type: heatmap
               z: rms_error
               title: RMS error at the end of each run
               zlabel: RMS error

   .. tab-item:: SIERRA cmd

      .. code-block:: bash

         # All experiments
         sierra "${JSONSIM[@]}" \
           --controller=filter.adjustable \
           --scenario=moving \
           --batch-criteria noise_level.0.8.C9 filter_gain.1.9.C9 \
           --exp-setup=exp_setup.T100.K1 \
           --n-runs=4

         # One experiment
         sierra "${JSONSIM[@]}" \
           --controller=filter.lowpass \
           --scenario=speeding_up \
           --batch-criteria noise_level.0.8.C5 \
           --exp-setup=exp_setup.T400.K1 \
           --n-runs=16

.. tab-set::

   .. tab-item:: matplotlib

      .. list-table::
         :header-rows: 0
         :widths: 50 50

         * - .. figure:: figures/graphs/surface/inter-exp/HM-error-surface.png

                **All experiments.** No: with a perfect sensor the highest gain is
                best, and the more noise there is, the lower the best gain.

           - .. figure:: figures/graphs/error-map/c1-exp2/HM-error-map.png

                **One experiment.** At first the error is small. Then the filter
                swings further and further behind the signal, and ends up almost
                anywhere.

   .. tab-item:: bokeh

      .. raw:: html
         :file: figures/graphs/surface/inter-exp/HM-error-surface.html

      .. raw:: html
         :file: figures/graphs/error-map/c1-exp2/HM-error-map.html

The first one is 81 experiments, each with 4 runs. Compared to the summary
linegraph, all it takes is another ``type``, and one more batch criteria on the command line.

.. NOTE:: A heatmap can't show whether the difference between two cells is real or just
          chance. Compare them with a line of the same data, and :ref:`statistics
          <plugins/prod/graphs/stats>`.

.. _plugins/prod/graphs/ex-scatter:

Scatterplot: How Are Two Measurements Related?
----------------------------------------------

An average error doesn't say *how* a filter fails. Plot its output against the signal
instead: if it were perfect, all points would be on a diagonal line. The signal changes
faster and faster here, to make it fail:

.. tab-set::

   .. tab-item:: YAML config

      .. code-block:: YAML

         intra-exp:
           SP_sensors:
             - src: tracking
               dest: sensor-vs-signal
               type: scatterplot
               xcol: truth
               ycol: measured
               title: Sensor vs. signal
               xlabel: Signal
               ylabel: Sensor
               show_best_fit: true

           SP_filter:
             - src: tracking
               dest: filter-vs-signal
               type: scatterplot
               xcol: truth
               ycol: estimate
               title: Filter vs. signal
               xlabel: Signal
               ylabel: Filter

         inter-exp:
           SP_filter:
             - src: tracking
               dest: filter-vs-signal
               type: scatterplot
               xcol: truth
               ycol: estimate
               title: Filter vs. signal
               xlabel: Signal
               ylabel: Filter

   .. tab-item:: SIERRA cmd

      .. code-block:: bash

         sierra "${JSONSIM[@]}" \
           --controller=filter.adjustable \
           --scenario=speeding_up \
           --batch-criteria filter_gain.1.9.C5 \
           --exp-setup=exp_setup.T400.K1 \
           --n-runs=1 \
           --proc proc.pseudostats

.. tab-set::

   .. tab-item:: matplotlib

      .. list-table::
         :header-rows: 0
         :widths: 50 50

         * - .. figure:: figures/graphs/lag/c1-exp4/SP-sensor-vs-signal.png

                **The sensor.** ``show_best_fit`` adds a line, and its equation. The
                slope is 1 and the offset is 0, so the sensor is noisy, but not
                biased.

           - .. figure:: figures/graphs/lag/c1-exp4/SP-filter-vs-signal.png

                **The filter, with a high gain.** About the same as the sensor: it
                keeps up, but doesn't remove much noise.

         * - .. figure:: figures/graphs/lag/c1-exp0/SP-filter-vs-signal.png

                **The filter, with a low gain.** Loops mean that it is late: for the
                same signal, its output depends on whether the signal is rising or
                falling. They also get flatter, because it can't keep up.

           - .. figure:: figures/graphs/lag/c1-exp0/SLN-tracking.png

                **The same data over time.** The faster the signal changes, the later
                the filter is, and the less of the signal is left.

         * - .. figure:: figures/graphs/lag/inter-exp/SP-filter-vs-signal.png

                **All experiments**, from low gain (``c1-exp0``) to high
                (``c1-exp4``).

           -

   .. tab-item:: bokeh

      .. raw:: html
         :file: figures/graphs/lag/c1-exp4/SP-sensor-vs-signal.html

      .. raw:: html
         :file: figures/graphs/lag/c1-exp4/SP-filter-vs-signal.html

      .. raw:: html
         :file: figures/graphs/lag/c1-exp0/SP-filter-vs-signal.html

      .. raw:: html
         :file: figures/graphs/lag/c1-exp0/SLN-tracking.html

      .. raw:: html
         :file: figures/graphs/lag/inter-exp/SP-filter-vs-signal.html

There is only one run of each experiment, processed with :ref:`plugins/proc/pseudostats`.
Averaging 32 runs would remove most of the noise, and that is part of what these graphs are
meant to show. The same is true for most graphs below.

.. _plugins/prod/graphs/ex-histogram:

Histogram: What Values Are Typical?
-----------------------------------

These show the same runs as the scatterplots. Within an experiment, each *column* is a
histogram. Across experiments, each *experiment* is, so you have to choose one column:

.. tab-set::

   .. tab-item:: YAML config

      .. code-block:: YAML

         intra-exp:
           HG_error:
             - src: tracking
               dest: error
               type: histogram
               cols: [error]
               bins: 20
               title: Filter error
               xlabel: Error

         inter-exp:
           HG_error:
             - src: tracking
               dest: error
               type: histogram
               cols: [error]
               kind: steps
               title: Filter error
               xlabel: Error

   .. tab-item:: SIERRA cmd

      .. code-block:: bash

         sierra "${JSONSIM[@]}" \
           --controller=filter.adjustable \
           --scenario=speeding_up \
           --batch-criteria filter_gain.1.9.C5 \
           --exp-setup=exp_setup.T400.K1 \
           --n-runs=1 \
           --proc proc.pseudostats

.. tab-set::

   .. tab-item:: matplotlib

      .. list-table::
         :header-rows: 0
         :widths: 50 50

         * - .. figure:: figures/graphs/lag/c1-exp0/HG-error.png

                **One experiment**, with a low gain. The error isn't usually close to
                0, as you might expect, but can be almost anything.

           - .. figure:: figures/graphs/lag/inter-exp/HG-error.png

                **All experiments.** With a higher gain, the error becomes a narrow
                bell curve, because only the noise is left.

   .. tab-item:: bokeh

      .. raw:: html
         :file: figures/graphs/lag/c1-exp0/HG-error.html

      .. raw:: html
         :file: figures/graphs/lag/inter-exp/HG-error.html

``kind`` selects how to draw several histograms on one graph. Here it is used for how
confident a classifier is, with more and more noise:

.. tab-set::

   .. tab-item:: YAML config

      .. code-block:: YAML

         intra-exp:
           HG_confidence:
             - src: bursts
               dest: confidence-overlay
               type: histogram
               cols: [confidence]
               kind: overlay
               title: Classifier confidence
               xlabel: Confidence

         inter-exp:
           HG_confidence:
             - src: bursts
               dest: confidence-overlay
               type: histogram
               cols: [confidence]
               kind: overlay
               title: Classifier confidence
               xlabel: Confidence

             - src: bursts
               dest: confidence-steps
               type: histogram
               cols: [confidence]
               kind: steps
               title: Classifier confidence
               xlabel: Confidence

             - src: bursts
               dest: confidence-facet
               type: histogram
               cols: [confidence]
               kind: facet
               title: Classifier confidence
               xlabel: Confidence

   .. tab-item:: SIERRA cmd

      .. code-block:: bash

         sierra "${YAMLSIM[@]}" \
           --controller=classifier.single \
           --scenario=clear \
           --batch-criteria noise_floor.0.12.C5 \
           --n-runs=1 \
           --proc proc.pseudostats

.. tab-set::

   .. tab-item:: matplotlib

      .. list-table::
         :header-rows: 0
         :widths: 50 50

         * - .. figure:: figures/graphs/classifier/c1-exp0/HG-confidence-overlay.png

                **One experiment**, without noise. The classifier is either sure, or
                has little idea.

           - .. figure:: figures/graphs/classifier/inter-exp/HG-confidence-overlay.png

                ``kind: overlay``. With more noise, the peak on the right disappears.

         * - .. figure:: figures/graphs/classifier/inter-exp/HG-confidence-steps.png

                ``kind: steps``. The same, but easier to read with many experiments.

           - .. figure:: figures/graphs/classifier/inter-exp/HG-confidence-facet.png

                ``kind: facet``. One graph for each, if they overlap too much.

   .. tab-item:: bokeh

      .. raw:: html
         :file: figures/graphs/classifier/c1-exp0/HG-confidence-overlay.html

      .. raw:: html
         :file: figures/graphs/classifier/inter-exp/HG-confidence-overlay.html

      .. raw:: html
         :file: figures/graphs/classifier/inter-exp/HG-confidence-steps.html

      .. raw:: html
         :file: figures/graphs/classifier/inter-exp/HG-confidence-facet.html

.. _plugins/prod/graphs/ex-confusion:

Confusion Matrix: What Does a Classifier Get Wrong?
---------------------------------------------------

The classifier has to recognize how radio signals were modulated. Accuracy only says how often
it is wrong. A confusion matrix says *what* it mistakes for what:

.. tab-set::

   .. tab-item:: YAML config

      .. code-block:: YAML

         intra-exp:
           CM_modulation:
             - src: bursts
               dest: confusion
               type: confusion_matrix
               truthcol: modulation
               predcol: predicted
               title: True vs. predicted modulation
               xlabels_rotate: true

   .. tab-item:: SIERRA cmd

      .. code-block:: bash

         sierra "${YAMLSIM[@]}" \
           --controller=classifier.single \
           --scenario=clear \
           --batch-criteria noise_floor.0.12.C5 \
           --n-runs=1 \
           --proc proc.pseudostats

.. tab-set::

   .. tab-item:: matplotlib

      .. list-table::
         :header-rows: 0
         :widths: 50 50

         * - .. figure:: figures/graphs/classifier/c1-exp0/CM-confusion.png

                **Without noise.** Each row adds up to 1, and a perfect classifier
                would only have values on the diagonal. Most mistakes are within two
                pairs which look alike: ``16QAM`` and ``64QAM``, and ``QPSK`` and
                ``8PSK``.

           - .. figure:: figures/graphs/classifier/c1-exp4/CM-confusion.png

                **With a lot of noise.** Now mistakes are spread out over everything.

   .. tab-item:: bokeh

      .. raw:: html
         :file: figures/graphs/classifier/c1-exp0/CM-confusion.html

      .. raw:: html
         :file: figures/graphs/classifier/c1-exp4/CM-confusion.html

The simulator only writes the true and the predicted modulation of each signal. SIERRA does
the counting.

.. _plugins/prod/graphs/ex-roc:

ROC and Risk-Coverage: Can I Trust a Classifier?
------------------------------------------------

If your classifier also says how confident it is, there are two more questions you can ask:

- *How well can it tell each class from all others?* A ROC curve shows this for every possible
  threshold at once. The closer to the top left corner, the better. The dashed line is
  guessing.

- *Does it know when it is wrong?* A risk-coverage curve shows how many mistakes are left if
  you only accept its most confident answers. The closer to the oracle, which knows exactly
  which answers are wrong, the better.

.. tab-set::

   .. tab-item:: YAML config

      .. code-block:: YAML

         intra-exp:
           ROC_modulation:
             - src: bursts
               dest: roc
               type: roc
               truthcol: modulation
               scorecols:
                 BPSK: score_0
                 QPSK: score_1
                 8PSK: score_2
                 16QAM: score_3
                 64QAM: score_4
                 GFSK: score_5
                 FM: score_6
                 AM-DSB: score_7
               show_diagonal: true

           RC_modulation:
             - src: bursts
               dest: risk-coverage
               type: risk_coverage
               truthcol: modulation
               predcol: predicted
               confcol: confidence
               show_oracle: true
               show_baseline: true

   .. tab-item:: SIERRA cmd

      .. code-block:: bash

         sierra "${YAMLSIM[@]}" \
           --controller=classifier.single \
           --scenario=clear \
           --batch-criteria noise_floor.0.12.C5 \
           --n-runs=1 \
           --proc proc.pseudostats

.. tab-set::

   .. tab-item:: matplotlib

      .. list-table::
         :header-rows: 0
         :widths: 50 50

         * - .. figure:: figures/graphs/classifier/c1-exp0/ROC-roc.png

                **Without noise**, all classes can be told apart well.

           - .. figure:: figures/graphs/classifier/c1-exp4/ROC-roc.png

                **With a lot of noise**, the curves get closer to guessing.

         * - .. figure:: figures/graphs/classifier/c1-exp0/RC-risk-coverage.png

                **Without noise.** It makes almost no mistakes in the third of its
                answers which it is most confident about, so you can rely on those.

           - .. figure:: figures/graphs/classifier/c1-exp4/RC-risk-coverage.png

                **With a lot of noise**, that is only true for a few percent.

   .. tab-item:: bokeh

      .. raw:: html
         :file: figures/graphs/classifier/c1-exp0/ROC-roc.html

      .. raw:: html
         :file: figures/graphs/classifier/c1-exp4/ROC-roc.html

      .. raw:: html
         :file: figures/graphs/classifier/c1-exp0/RC-risk-coverage.html

      .. raw:: html
         :file: figures/graphs/classifier/c1-exp4/RC-risk-coverage.html

.. _plugins/prod/graphs/ex-tsne:

t-SNE: Are There Groups in Data With Many Dimensions?
-----------------------------------------------------

*Why* does the classifier get worse? What it sees of each signal is 8 numbers, which is too
many to plot. t-SNE places each signal in two dimensions, so that similar ones are close
together:

.. tab-set::

   .. tab-item:: YAML config

      .. code-block:: YAML

         intra-exp:
           TSNE_modulation:
             - src: features
               dest: features
               type: tsne
               vcols: [feature0, feature1, feature2, feature3, feature4, feature5, feature6, feature7]
               labelcol: modulation
               title: Received bursts

   .. tab-item:: SIERRA cmd

      .. code-block:: bash

         sierra "${YAMLSIM[@]}" \
           --controller=classifier.single \
           --scenario=clear \
           --batch-criteria noise_floor.0.12.C5 \
           --n-runs=1 \
           --proc proc.pseudostats

.. tab-set::

   .. tab-item:: matplotlib

      .. list-table::
         :header-rows: 0
         :widths: 50 50

         * - .. figure:: figures/graphs/classifier/c1-exp0/tSNE-features.png

                **Without noise**, signals with the same modulation form groups. The
                pairs from the confusion matrix are next to each other.

           - .. figure:: figures/graphs/classifier/c1-exp4/tSNE-features.png

                **With a lot of noise**, the groups are gone. No classifier could do
                well here.

   .. tab-item:: bokeh

      .. raw:: html
         :file: figures/graphs/classifier/c1-exp0/tSNE-features.html

      .. raw:: html
         :file: figures/graphs/classifier/c1-exp4/tSNE-features.html

.. IMPORTANT:: Only which points are close together means something. The axes, the distances
               between groups, and their sizes don't.

.. _plugins/prod/graphs/ex-network:

Network: How Are Things Connected?
----------------------------------

Noise doesn't only make signals harder to recognize, but also makes them reach less far.
What happens to a network of sensors? If your engine writes a `GraphML
<http://graphml.graphdrawing.org/>`_ file, SIERRA can draw it. Nodes and edges can be
colored and sized by any attribute in the file:

.. tab-set::

   .. tab-item:: YAML config

      .. code-block:: YAML

         intra-exp:
           NW_mesh:
             - src: mesh
               dest: mesh
               type: network
               layout: spring
               title: Sensor network
               node_color_attr: unreachable
               node_size_attr: size
               edge_weight_attr: strength

   .. tab-item:: SIERRA cmd

      .. code-block:: bash

         sierra "${YAMLSIM[@]}" \
           --controller=classifier.single \
           --scenario=clear \
           --batch-criteria noise_floor.0.12.C5 \
           --n-runs=1 \
           --proc proc.pseudostats \
           --pipeline 1 2 3 4

         # Networks are .graphml files, so process them separately, and then draw them
         sierra "${YAMLSIM[@]}" \
           --controller=classifier.single \
           --scenario=clear \
           --batch-criteria noise_floor.0.12.C5 \
           --n-runs=1 \
           --proc proc.pseudostats \
           --storage=storage.graphml \
           --pipeline 3

         sierra "${YAMLSIM[@]}" \
           --controller=classifier.single \
           --scenario=clear \
           --batch-criteria noise_floor.0.12.C5 \
           --n-runs=1 \
           --proc proc.pseudostats \
           --pipeline 4

.. tab-set::

   .. tab-item:: matplotlib

      .. list-table::
         :header-rows: 0
         :widths: 50 50

         * - .. figure:: figures/graphs/classifier/c1-exp0/NW-mesh.png

                **Without noise**, every sensor can reach all others.

           - .. figure:: figures/graphs/classifier/c1-exp4/NW-mesh.png

                **With a lot of noise**, the network has fallen apart. The lighter a
                sensor, the fewer others it can still reach.

   .. tab-item:: bokeh

      .. raw:: html
         :file: figures/graphs/classifier/c1-exp0/NW-mesh.html

      .. raw:: html
         :file: figures/graphs/classifier/c1-exp4/NW-mesh.html

.. IMPORTANT:: Networks can't be averaged, so process them with
               :ref:`plugins/proc/pseudostats`, and use ``--n-runs=1``.

.. _plugins/prod/graphs/stats:

Statistics
==========

If you have more than one run per experiment, SIERRA averages them, and can also show how
much they differ. There are two arguments for this, which are the same for all graphs:

- :ref:`--center<src/plugins/proc/statistics:sierra---center>` is the average to use.

- :ref:`--spread<src/plugins/proc/statistics:sierra---spread>` is what to show around it.

.. _plugins/prod/graphs/stats/support:

What Each Graph Shows
---------------------

.. list-table::
   :header-rows: 1
   :stub-columns: 1
   :widths: 40 20 40
   :align: left

   * - Graph type
     - ``--center``
     - ``--spread``

   * - ``stacked_line``
     - Yes
     - Yes

   * - ``summary_line``
     - Yes
     - Yes

   * - ``comparison_line`` (:ref:`stage 5 <plugins/compare/graphs>`)
     - Yes
     - Yes

   * - ``heatmap``
     - Yes
     - No

   * - ``scatterplot``
     - Yes
     - No

   * - ``histogram``
     - Yes
     - No

   * - ``confusion_matrix``
     - Yes
     - No

   * - ``roc``
     - Yes
     - No

   * - ``risk_coverage``
     - Yes
     - No

   * - ``tsne``
     - Yes
     - No

   * - ``network``
     - No
     - No

Graphs which can't show the spread ignore it, so you can use the same arguments for all your
graphs.

.. WARNING:: For graphs of *individual* values, averaging over runs first can be misleading. A
             histogram of averages is much narrower than one of the values themselves, and a
             classifier's answers can't be averaged. Use ``--n-runs=1`` and
             :ref:`plugins/proc/pseudostats` for those, or combine the runs yourself with
             :ref:`plugins/proc/collate`.

What Each Spread Looks Like
---------------------------

All of these show the same 64 runs of the :ref:`tuning example
<plugins/prod/graphs/ex-summary>`:

.. list-table::
   :header-rows: 0
   :widths: 50 50

   * - .. figure:: figures/graphs/64-runs-none/inter-exp/SM-final-error.png

          ``--spread=none``. Only the mean.

     - .. figure:: figures/graphs/64-runs-2sd/inter-exp/SM-final-error.png

          ``--spread=2sd``. Two standard deviations to either side of the mean. About 95% of
          *runs* are in the band, if they are roughly normally distributed.

   * - .. figure:: figures/graphs/64-runs-conf95/inter-exp/SM-final-error.png

          ``--spread=conf95``. The 95% confidence interval: where the true *mean* is likely to
          be.

     - .. figure:: figures/graphs/64-runs-bw/inter-exp/SM-final-error.png

          ``--spread=bw``. Box and whisker plots. Shows the most detail, including whether
          runs are lopsided.

   * - .. figure:: figures/graphs/64-runs-median/inter-exp/SM-final-error.png

          ``--center=median --spread=none``. Only the median, which a few extreme runs can't
          change.

     - .. figure:: figures/graphs/64-runs-iqr/inter-exp/SM-final-error.png

          ``--center=median --spread=iqr``. The middle half of all runs.

.. _plugins/prod/graphs/stats/2sd-vs-conf95:

2sd or conf95?
--------------

They look alike, but answer different questions:

- ``2sd``: *If I run this once more, what could happen?*

- ``conf95``: *How well do I know the average?*

With few runs, you can hardly see a difference. With many, you can't miss it:

.. list-table::
   :header-rows: 1
   :stub-columns: 1
   :widths: 10 45 45

   * -
     - ``--spread=2sd``
     - ``--spread=conf95``

   * - 4 runs
     - .. figure:: figures/graphs/4-runs-2sd/inter-exp/SM-final-error.png
     - .. figure:: figures/graphs/4-runs-conf95/inter-exp/SM-final-error.png

   * - 64 runs
     - .. figure:: figures/graphs/64-runs-2sd/inter-exp/SM-final-error.png
     - .. figure:: figures/graphs/64-runs-conf95/inter-exp/SM-final-error.png

More runs don't make the filter more consistent, so ``2sd`` stays about as wide. But they do
tell you more about its average, so ``conf95`` gets narrower. To halve it, you need four times
as many runs.

This matters most when you :ref:`compare controllers <plugins/compare/graphs>`. Is it worth
filtering at all? Here are 32 runs of each:

.. list-table::
   :header-rows: 0
   :widths: 50 50

   * - .. figure:: figures/graphs/compare-2sd/SM-cc-final-error.png

          ``--spread=2sd``. With a noise level of 0.4, the bands overlap: a single run without a
          filter can be better than one with.

     - .. figure:: figures/graphs/compare-conf95/SM-cc-final-error.png

          ``--spread=conf95``. At 0.4 and above, filtering is clearly better on average. Below that, the
          delay costs more than the noise.

Both are right. If you only get one try, such as with a real robot, ``2sd`` tells you that you
could be unlucky. To find out which filter is better on average, use ``conf95``. See
:ref:`tutorials/project/comparing` for how to draw conclusions from it, and :ref:`arch/adr/0036`
for why SIERRA has both.

Within an experiment, it is the same:

.. list-table::
   :header-rows: 0
   :widths: 50 50

   * - .. figure:: figures/graphs/tracking-2sd/c1-exp4/SLN-tracking.png

          ``--spread=2sd``. A single reading from the sensor can be far off. The filter's
          output can't.

     - .. figure:: figures/graphs/tracking-conf95/c1-exp4/SLN-tracking.png

          ``--spread=conf95``. On average, the sensor is right. The filter isn't, because it is
          late: the signal is often outside its band.

.. _plugins/prod/graphs/options:

Options for All Graphs
======================

These arguments change how graphs look. Each one only affects some types:

.. list-table::
   :header-rows: 1
   :widths: 35 65
   :align: left

   * - Argument
     - Graph types

   * - :ref:`--plot-large-text<src/plugins/prod/graphs:sierra---plot-large-text>`
     - All

   * - :ref:`--plot-log-yscale<src/plugins/prod/graphs:sierra---plot-log-yscale>`
     - ``stacked_line``, ``summary_line``, ``comparison_line``. Use ``logy`` in
       ``graphs.yaml`` to change it for a single graph.

   * - :ref:`--plot-log-xscale<src/plugins/prod/graphs:sierra---plot-log-xscale>`,
       :ref:`--plot-enumerated-xscale<src/plugins/prod/graphs:sierra---plot-enumerated-xscale>`
     - ``summary_line``, ``comparison_line``. Only if the batch criteria supports it, which
       those for population size do.

   * - :ref:`--plot-transpose-graphs<src/plugins/prod/graphs:sierra---plot-transpose-graphs>`
     - ``heatmap``

   * - :ref:`--plot-primary-axis<src/plugins/prod/graphs:sierra---plot-primary-axis>`
     - ``comparison_line``, with two batch criteria

Cmdline Interface
=================

.. sphinx_argparse_cli::
   :module: sierra.plugins.prod.graphs.cmdline
   :func: sphinx_cmdline_multistage
   :prog: sierra

Configuration
=============

This plugin is mostly configured via a ``graphs.yaml`` in the :term:`Project`
config root. This section is a reference; for how to use it, see
:ref:`tutorials/project/graphs`. The file is structured as follows:

.. versionchanged:: 1.5.12
               The ``src_stem`` and ``dest_stem`` keys were renamed to ``src``
               and ``dest`` (a value may be a path into a subdirectory, so
               "stem" was misleading). This is a breaking change: existing
               ``graphs.yaml`` files must be updated, since unknown keys are
               rejected at load time.

.. code-block:: YAML

    intra-exp:
       mycategory1:
         - ...
         - ...
         - ...
    inter-exp:
       mycategory2:
         - ...
         - ...
         - ...


.. IMPORTANT:: When using the ``matplotlib`` backend, SIERRA tells matplotlib to
               use LaTeX internally to generate graph labels, titles, etc., so
               the standard LaTeX character restrictions within strings apply to
               all fields (e.g., '#' is illegal but '\\#' is OK). This does not
               apply to the ``bokeh`` backend, which does not use LaTeX.

Intra-experiment graphs and inter-experiment graphs are configured in their
corresponding sections as shown. Within each intra-/inter- experiment graph
section is a set of categories, and within each category is list of graphs to
generate, specified in a declarative way. Categories can be named anything, and
serve two purposes:

- A nice way to logically cluster your graphs into related semantic groups.

- Act as a filtering mechanism in conjunction with the ``controllers.yaml`` file
  to tell SIERRA what graphs to generate for what controllers; it is often the
  case that you don't want to generate *all* graphs for *all* controllers, or
  that some graphs will crash because of missing data if you try to generate
  them with a specific controller.

Common Keys
-----------

The following keys are accepted by *every* graph type, and docs are not repeated
in the per-type configuration below.

.. list-table::
   :header-rows: 1
   :widths: 15 15 70
   :align: left

   * - Key
     - Required?
     - Meaning

   * - ``src``
     - Yes
     - The path of the source data file, relative to the output directory for an
       :term:`Experimental Run` and without the file extension. It is a path, not
       a bare stem: it may name a file in a subdirectory. It is matched
       *exactly*, not as a substring: a bare name (``output1D``) resolves at the
       output root, and a file in a subdirectory must be named by its path
       (``subdir1/subdir2/output1D``). A value matching more than one file is an
       error.

   * - ``dest``
     - No
     - The path of the graph to be generated (relative to the graph output
       directory, without the extension -- the extension/image type is
       determined by the backend). This allows multiple graphs to be generated
       from the same data file by plotting different combinations of columns. If
       omitted, defaults to ``src``.

   * - ``type``
     - Yes
     - Which kind of graph to generate. Must be one of ``stacked_line``,
       ``summary_line``, ``heatmap``, ``confusion_matrix``, ``histogram``,
       ``scatterplot``, ``network``, ``tsne``, ``roc``, or ``risk_coverage``, and
       selects which of the per-type key sets below applies.

   * - ``title``
     - No
     - The title the graph should have. Defaults to ``''``.

   * - ``backend``
     - No
     - The backend used to render this particular graph. Defaults to
       :ref:`--graphs-backend<src/plugins/prod/graphs:sierra---graphs-backend>`,
       so individual graphs can opt out of the global choice.

.. NOTE:: Configuration is validated against these key sets when it is loaded,
          before any graph is generated. An error anywhere in ``graphs.yaml``
          is therefore reported up front, and all problems found are reported
          together rather than one run at a time.

Intra-Experiment Graphs
-----------------------

Configuration for each type of intra-experiment graph currently supported by
this plugin is below. Unless stated otherwise, all keys are required.

.. tab-set::

   .. tab-item:: Stacked Linegraph

      The "stacked" here comes from multiple lines potentially being present
      (e.g., plotting all columns in a dataframe).

      .. literalinclude:: stacked_line.yaml

   .. tab-item:: Heatmap

      .. literalinclude:: heatmap.yaml

   .. tab-item:: Network

      .. literalinclude:: network.yaml


   .. tab-item:: Confusion Matrix

      .. literalinclude:: confusion_matrix.yaml

   .. tab-item:: Histogram

      .. literalinclude:: histogram.yaml

   .. tab-item:: Scatterplot

      A scatterplot of ``ycol`` versus ``xcol``, drawn from two columns of the
      source file. Optionally overlays a curve of best fit via ``show_best_fit``
      and ``best_fit_kind``.

      .. literalinclude:: scatterplot.yaml

      .. NOTE:: R\ :sup:`2` is reported for every ``best_fit_kind``, but it is a
         meaningful goodness-of-fit measure only for the polynomial kinds
         (``linear``\/``quadratic``\/``cubic``). For ``log`` and ``exp`` --
         which are fit in a transformed space -- treat R\ :sup:`2` as a rough
         indicator only. A very low R\ :sup:`2` on a ``linear`` fit usually
         means the relationship is not linear, not that the data is meaningless.

   .. tab-item:: ROC

      .. literalinclude:: roc.yaml

   .. tab-item:: Risk-Coverage

      .. literalinclude:: risk_coverage.yaml

   .. tab-item:: t-SNE

      .. literalinclude:: tsne.yaml

Inter-Experiment Graphs
-----------------------

Configuration for each type of inter-experiment graph currently supported by
this plugin is below. Unless stated otherwise, all keys are required.

.. NOTE:: Inter-experiment graphs collate a single ``src`` across
   experiments. There is deliberately no way to draw a graph's data from
   *multiple* source files here: by stage 4, any multi-file joining has already
   happened upstream in stage 3 (see :ref:`plugins/proc/collate`, which supports
   joining columns from several files into one collated output). A graph that
   needs data originally spread across files should point ``src`` at the
   stage-3 output that already joined them. See :ref:`arch/adr/0007` for why.
   For how this collation reshapes the data, see
   :ref:`concepts/dataflow/stage4` and the data-shape note below.

.. _plugins/prod/graphs/data-shapes:

Collated Data Shapes
^^^^^^^^^^^^^^^^^^^^^^

During :term:`Data Collation`, SIERRA reshapes the per-experiment source data
into one of two dataframe shapes in the collated output file. Which shape is
used is a property of the *kind of data*, not something you configure -- but
knowing which shape a graph type uses helps when inspecting collated CSVs or
debugging missing data.

.. list-table::
   :header-rows: 1
   :widths: 20 25 55
   :align: left

   * - Shape
     - Graph Types
     - Description

   * - Wide (columnar)
     - ``stacked_line``, ``summary_line``, ``histogram``
     - One column per experiment; the column name is the experiment name. This
       is the natural shape for aligned time-series data that projects already
       emit, so no reshaping of research output is required. Because every
       column in a single file must share a height, experiments with shorter
       series have their columns padded with *trailing nulls*.

   * - Long (rowwise)
     - ``heatmap``, ``scatterplot``
     - One row per datapoint, carrying the experiment identity in a column
       (``exp`` for scatterplots; ``x``/``y`` experiment-space indices for
       heatmaps). This is the natural shape for point sets, where each
       experiment contributes an independent number of points. No padding is
       needed: experiments simply contribute different numbers of rows.

.. IMPORTANT:: Missing data (an experiment that ran but produced an empty or
   unusable source for a graph) is always recorded as **null/absent**, never as
   a synthesized ``0`` or ``-1``. A null appears in the collated CSV as an empty
   field (``,,``), so it can't be mistaken for a real measurement of zero. See
   :ref:`arch/adr/0012`.

.. IMPORTANT:: The wide (time-series) collation path assumes that all
   experiments in a batch share the same *starting* index/timepoint, so that
   padding a shorter series with trailing nulls aligns it correctly against the
   others. Series that start at different x-values would be silently misaligned
   by this bottom-padding. This assumption holds for the currently supported
   batch criteria.

.. tab-set::

   .. tab-item:: Stacked Linegraph

      The "stacked" here comes from multiple lines potentially being present
      (e.g., plotting the same column from the same file across all experiments
      in the batch).

      "Nice" X-axis labels are not currently implement for inter-experiment
      stacked line graphs.

      .. literalinclude:: stacked_line.yaml

   .. tab-item:: Summary Linegraph

      The "summary" here comes from the selection of a single point from a time
      series of interest for each experiment in the batch. For example, if you
      took the *last* point of some measure of interest, that might summarize
      steady-state behavior.

      .. literalinclude:: summary_line.yaml

   .. tab-item:: Heatmap

      A 2D heatmap of data, drawn from a specified per-experiment time series
      (e.g., if you took the *last* point of some measure of interest, that
      might summarize steady-state behavior).

      The ``xlabel`` and ``ylabel`` fields are drawn from the current bivariate
      batch criteria, along with the x/y ticks.

      .. literalinclude:: heatmap.yaml

   .. tab-item:: Histogram

      A set of histograms with various rendering options. Can render numerical
      or categorical data.

      .. IMPORTANT:: For inter-experiment histograms ``cols`` must name
                     *exactly one* column. That column is extracted from every
                     experiment in the batch during :term:`Data Collation`, so
                     the collated file has one column *per experiment*; all of
                     those columns are then plotted together. Naming more than
                     one column is an error.

                     For intra-experiment histograms ``cols`` may name any
                     number of columns, all of which are plotted.

      .. literalinclude:: histogram.yaml

   .. tab-item:: Scatterplot

      For inter-experiment scatterplots, the ``xcol`` and ``ycol`` columns are
      extracted from *every* experiment in the batch during :term:`Data
      Collation` and pooled into a single long-format frame (see
      :ref:`plugins/prod/graphs/data-shapes`). Each experiment contributes its
      own set of (x, y) points; experiments with different numbers of points are
      handled without padding. All pooled points are then plotted together, so a
      single scatterplot shows the (x, y) relationship across the whole batch.

      .. literalinclude:: scatterplot.yaml


.. NOTE:: If the batch criteria has dimension > 1, inter-experiment linegraphs
          and histograms are disabled/ignored currently. This will hopefully be
          fixed in a future version of SIERRA. (SIERRA#357).
