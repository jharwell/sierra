.. SPDX-License-Identifier: MIT

.. _user-guide/running-experiments:

====================
Running Experiments
====================

This page covers common invocation patterns and workflows. For the full
description of every option, see :ref:`reference/cli`. For a conceptual
overview of what each pipeline stage does, see :ref:`concepts/pipeline`.

.. _user-guide/running-experiments/invocation:

Basic Invocation
================

A minimal ``sierra`` invocation looks like this:

.. code-block:: bash

   sierra                                        \
     --project        myproject                      \
     --engine         engine.argos                   \
     --expdef-template exp/template.argos            \
     --batch-criteria  population_size.1.16.C4       \
     --scenario        myScenario.10x10x1            \
     --controller      myCategory.myController

The bootstrap options (:ref:`--engine <src/reference/cli:sierra---engine>`,
:ref:`--execenv <src/reference/cli:sierra---execenv>`, :ref:`--expdef
<src/reference/cli:sierra---expdef>`, ``--storage``, :ref:`--proc
<src/reference/cli:sierra---proc>`, ``--prod``) all have defaults and only
need to be specified when overriding them. The four options that change most
often between runs are :ref:`--batch-criteria
<src/reference/cli:sierra---batch-criteria>`, ``--scenario``,
``--controller``, and :ref:`--expdef-template
<src/reference/cli:sierra---expdef-template>` — together they determine both
the shape of the batch and where outputs are stored under
:ref:`--sierra-root<src/reference/cli:sierra---sierra-root>`. See
:ref:`concepts/run-time-tree` for the resulting directory layout.

.. _user-guide/running-experiments/batch-criteria:

Specifying Batch Criteria
=========================

:ref:`--batch-criteria <src/reference/cli:sierra---batch-criteria>` accepts N
space-separated strings, each of the form ``<category>.<definition>``:

.. code-block:: bash

   # Univariate: one parameter swept across 5 experiments
   sierra ... --batch-criteria population_size.Linear16.C5

   # Bivariate: two parameters producing a 5x4 grid of 20 experiments
   sierra ... --batch-criteria population_size.Linear16.C5 max_speed.1.4.C4

   # Trivariate: 3 parameters producing a 2x4x6 grid of 48 experiments
   sierra ... --batch-criteria comm_distance.1.2.C2 population_size.Linear8.C4 max_speed.1.6.C6

   # Built-in: 8 Monte Carlo replicates with no parameter variation
   sierra ... --batch-criteria builtin.MonteCarlo.C8

``<category>`` is a Python module name from your project's
``variables/`` directory, or ``sierra.core.variables`` for built-ins.
``<definition>`` is a string whose format is defined by that module and
parsed by its ``factory()`` function.

N criteria produce an N-dimensional Cartesian product of experiments.
Stage 4 generates line graphs for univariate batches and heatmaps for
bivariate; graph generation beyond 2 dimensions is not yet supported.
See :ref:`concepts/batch-criteria` for how experiments are named and
structured on disk, and :ref:`tutorials/project/new-bc` to create a new
criteria.

.. _user-guide/running-experiments/pipeline:

Running a Subset of Stages
==========================

A handy flowchart to help you determine which pipeline stages to run for some
common workflows:

.. plantuml::
   :caption:

   @startuml
   !theme cerulean
   skinparam backgroundColor transparent
   skinparam defaultFontSize 16
   skinparam ArrowFontColor #black
   skinparam stateFontStyle bold
   skinparam defaultFontName sans-serif
   skinparam defaultFontStyle bold
   skinparam ArrowThickness 3
   skinparam ActivityBorderThickness 3
   skinparam ActivityDiamondBorderThickness 3

   start

   :Need to regenerate inputs?;
   if (yes) then
     :Run **--pipeline 1**\n(requires --exp-overwrite\nif batch already exists)]
   else (no)
   endif

   :Need to (re-)run experiments?;
   if (yes) then
     if (Partial failure / resuming?) then (yes)
       :Run **--pipeline 2 ~--exec-resume**]
     else (no / fresh run)
      :Run **--pipeline 2**\n(requires --exp-overwrite\nif outputs already exist)]
     endif
   else (no, outputs already exist)
   endif

   :Need to (re-)process data?;
   if (yes) then
     :Run **--pipeline 3**]
   else (no)
   endif

   :Need to regenerate graphs/videos?;
   if (yes) then
      :Run **--pipeline 4**]
   else (no)
   endif

   :Need cross-batch comparison?;
   if (yes) then
     :Run **--pipeline 5**]
   else (no)
   endif

   stop
   @enduml

By default SIERRA runs stages 1–4. The most common reason to run a
subset is to regenerate graphs after adjusting graph configuration,
without re-running experiments:

.. code-block:: bash

   sierra ... --pipeline 3 4

Or to re-run stage 2 only, after fixing a crashed experiment:

.. code-block:: bash

   sierra ... --pipeline 2 --exp-overwrite

Stage N generally requires stage N-1 to have completed successfully — running
stage 4 against missing stage 3 outputs will crash or produce empty
graphs.

All stages are idempotent, so you can run any of them again (see
:ref:`concepts/pipeline/idempotent`). Stages 3-5 freely overwrite their own outputs.
Stages 1 and 2 abort if they would overwrite anything, unless you pass
``--exp-overwrite``. See :ref:`--pipeline <src/reference/cli:sierra---pipeline>` for the full
option reference.

.. _user-guide/running-experiments/partial:

Re-Running Part of a Batch
===========================

To process only a contiguous slice of experiments from a batch, use
:ref:`--exp-range <src/reference/cli:sierra---exp-range>`. This is useful after a partial HPC
failure, or when iterating on a single experiment without waiting for the
full batch:

.. code-block:: bash

   # Re-run only experiments 2 and 3 (0-based) from a batch of 5
   sierra ... --pipeline 2 --exp-range 2:3 --exp-overwrite

``--exp-overwrite`` isn't needed if those experiments have no outputs yet.

The same range applies to stages 3 and 4 if passed there — only the
specified experiments will be processed or graphed.

.. _user-guide/running-experiments/resume:

Resuming After a Crash
=======================

If stage 2 is killed partway through (e.g. by an HPC time limit), pass
:ref:`--exec-resume<src/plugins/execenv/index:sierra---exec-resume>`
with the same arguments on the next invocation:

.. code-block:: bash

   sierra ... --pipeline 2 --exec-resume

SIERRA skips any experimental run whose output directory already exists and runs
only those that did not complete. Without ``--exec-resume``, stage 2
aborts if any of the experiments already have outputs.

.. _user-guide/running-experiments/overwrite:

Starting a Batch Over
=====================

To regenerate and re-run an existing batch experiment entirely, pass
:ref:`--exp-overwrite <src/reference/cli:sierra---exp-overwrite>`:

.. code-block:: bash

   sierra ... --exp-overwrite

.. warning::

   This overwrites stage 1 inputs. Any existing stage 2 outputs will no longer
   correspond to the inputs that produced them. Nothing is deleted first, so
   files which aren't generated again are left in place. Use only when you intend to re-run the full batch. See
   :ref:`arch/adr/0004` for why SIERRA requires explicit permission for
   this.

.. _user-guide/running-experiments/rcfile:

Factoring Out Common Options
============================

Invocations grow long quickly when options are shared across many runs.  Put
stable options in an rcfile rather than repeating them:

.. code-block:: text

   # ~/.sierrarc
   --project=myproject
   --engine=engine.argos
   --execenv=hpc.local
   --expdef=expdef.xml
   --sierra-root=/data/experiments

.. code-block:: bash

   # Invocation now only needs the per-run arguments
   sierra                                        \
     --batch-criteria population_size.1.16.C4        \
     --scenario       myScenario.10x10x1             \
     --controller     myCategory.myController        \
     --expdef-template exp/template.argos

Command line arguments override rcfile arguments. See :ref:`--rcfile
<src/reference/cli:sierra---rcfile>` and :envvar:`SIERRA_RCFILE` for the full priority order
and non-default rcfile path options.

.. note::

   Shortform aliases (:ref:`-p<src/reference/cli:sierra--p>`,
   :ref:`-e<src/reference/cli:sierra--e>`,
   :ref:`-x<src/reference/cli:sierra--x>`,
   :ref:`-s<src/reference/cli:sierra--s>`) cannot be used inside an
   rcfile. Only longform ``--option=value>`` syntax is supported.

.. _user-guide/running-experiments/parallelism:

Tuning Resource Usage
=====================

On machines with many cores or limited memory, two options control how
aggressively SIERRA uses resources during stages 3 and 4:

- :ref:`--processing-parallelism<src/reference/cli:sierra---processing-parallelism>` — number
  of worker processes for results processing and graph generation. On I/O-bound
  systems, increasing this above the CPU count can improve throughput.

- :ref:`--processing-mem-limit<src/reference/cli:sierra---processing-mem-limit>` — caps
  memory usage as a percentage of total available memory. Useful on shared
  machines.

For stage 2, parallelism is determined by the ``--execenv`` plugin.  See
:ref:`plugins/execenv` for per-environment details.
