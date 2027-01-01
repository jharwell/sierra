.. _concepts/pipeline:

========
Pipeline
========

This page provides a more detailed overview of its pipeline, expanding on the
architectural diagram, as well as deep-dives for what happens in each stage. For
reference, here is the high-level view of the pipeline:

.. figure:: /figures/architecture.png

   SIERRA architecture, organized by pipeline stage, left to right. High-level
   inputs/outputs and active plugins and shown for each stage. “...”  indicates
   areas of further extensibility and customization via new plugins. “Host
   machine” indicates the machine SIERRA was invoked on.

.. _concepts/pipeline/idempotent:

Running Stages Again
====================

Every stage is idempotent: running it again with the same arguments and inputs gives
the same results. So you can run any part of the pipeline as often as you like.
Stages 1 and 2 refuse to do so without ``--exp-overwrite``, to protect your data (see
:ref:`arch/adr/0004`).

This is only true if the plugins you use are well-behaved (see
:ref:`tutorials/plugins/devguide/idempotent`), and:

- Stage 1 uses the same random seeds again. It doesn't if you pass
  ``--no-preserve-seeds`` or change ``--n-runs``.

- Stage 2 runs something which always gives the same outputs for the same random seed.
  Real robots don't.

Logs and execution times are different each time.



Stage 1: Experiment Generation
==============================

Detailed Overview
-----------------

Experiments using the scientific method have an independent variable whose
impact on results are measured through a series of trials. SIERRA allows you to
express this as a research query on the command line, and then parses your query
to make changes to a template input file to generate launch commands and
experimental inputs to operationalize it. Switching from targeting engine A
(e.g., ARGoS) to engine B (e.g., ROS1+Gazebo) is as easy as changing a single
command line argument. SIERRA handles the "backend" aspects of defining
experimental inputs allowing you to focus on their *content*, rather than the
mechanics of how to turn the content into something that can be executed.

The following plugins are active in this stage:

.. list-table::
   :header-rows: 1

   * - Plugin

     - Used for


   * - :ref:`Engine <plugins/engine>`

     - Handling cmdline arguments needed by the selected engine, assisting
       with experimental input generation.

   * - :ref:`Experiment definition <plugins/expdef>`

     - Generating inputs for the selected :term:`Engine` which can be executed
       in stage 2 from the
       :ref:`--expdef-template<src/reference/cli:sierra---expdef-template>` experiment
       template file.

   * - :ref:`Execution environment <plugins/execenv>`

     - Assisting with experimental input generation so experiments can be
       executed during stage 2.

See also:

- :ref:`reference/cli`

Part of default pipeline. For a deep dive into design and functionality, see
the :ref:`deep dive <arch/deep-dive/stage1>`.

Stage 2: Experiment Execution
=============================

SIERRA runs a previously generated :term:`Batch Experiment`. Exactly which batch
experiment SIERRA runs is determined by:

- ``--controller``
- ``--scenario``
- :ref:`--sierra-root<src/reference/cli:sierra---sierra-root>`
- :ref:`--expdef-template<src/reference/cli:sierra---expdef-template>`
- :ref:`--batch-criteria<src/reference/cli:sierra---batch-criteria>`

Thus, these arguments must be the same between stage{1,2} if you want to execute
the experiments you generated.

SIERRA currently supports two types of execution environments: simulators and
real robots, which are handled seamlessly. For simulators, SIERRA will run
multiple experimental runs from each experiment in parallel if possible. Similar
to stage 1, switching between execution environments is as easy as changing a
single command line argument.

The following plugins are active in this stage:

.. list-table::
   :header-rows: 1

   * - Plugin

     - Used for

   * - :ref:`Engine <plugins/engine>`

     - Performing validation of execution environment before running experiments
       in stage 2.

   * - :ref:`Execution environment <plugins/execenv>`

     - Executing shell commands to run the experiments generated during stage 2.

Part of default pipeline.

Stage 3: Experiment Post-Processing
===================================

SIERRA supports a number of data formats which simulations/real robot
experiments can output their data. SIERRA post-processes experimental results
after running the :term:`Batch Experiment` according to the set of active
processing plugins.

The following plugins are active in this stage:

.. list-table::
   :header-rows: 1

   * - Plugin

     - Used for


   * - :ref:`Engine <plugins/engine>`

     - Extracting any information needed from the engine in order to assist
       with processing experimental outputs.

   * - :ref:`Storage <plugins/storage>`

     - Reading/writing raw experimental outputs to/from the filesystem during
       processing.

   * - :ref:`Processors <plugins/proc>`

     - Processing raw experimental outputs into a form suitable for generating
       products in stage 4.

Some parts of this stage are done in parallel by default. Part of default
pipeline.

Stage 4: Product Generation
===========================

SIERRA can generate many products from the processed experimental results
automatically (independent of the engine/execution environment!), thus greatly
simplifying reproduction of previous results if you need to tweak a given graph
(for example).

The following plugins are active in this stage:

.. list-table::
   :header-rows: 1

   * - Plugin

     - Used for

   * - :ref:`Engine <plugins/engine>`

     - Extracting any information needed from the engine in order to assist
       with generating products, such as the # agents for a given
       :term:`Experimental Run`.

   * - :ref:`Product Generators <plugins/proc>`

     -

        - Camera-ready linegraphs, heatmaps, 3D surfaces, and scatterplots
          directly from processed experimental data using `matplotlib
          <https://matplotlib.org>`_ and/or `bokeh <https://bokeh.org>`_.

        - Videos built from frames captured during simulation or real robot
          operation.

        - Videos built from captured experimental output .csv files.

        - Processing experimental outputs further into a form suitable for
          generating products in stage 5.

For some examples, see the "Generating Products" section of
:xref:`2022-aamas-demo`. See :ref:`plugins/prod/render` for details about
rendering capabilities.

Part of default pipeline.

Stage 5: Product Comparison
===========================

SIERRA can perform additional product generation *AFTER* graph generation for
batch experiments has been run. This is extremely useful for generating things
which can be dropped immediately into academic papers/customer reports without
modification.

The following plugins are active in this stage:

.. list-table::
   :header-rows: 1

   * - Plugin

     - Used for

   * - :ref:`Engine <plugins/engine>`

     - Extracting any information needed from the engine in order to assist
       with generating comparative products, such as the # agents for a
       given :term:`Experimental Run`.

   * - :ref:`Comparative Generators <plugins/compare>`

     -
        - Different agent control algorithms which have all been run in the same
          ``--scenario``. See :ref:`plugins/compare/graphs/inter-controller` for
          details.

        - A single ``--controller`` across multiple
          scenarios. See :ref:`plugins/compare/graphs/inter-scenario` for
          details.

Not part of default pipeline.
