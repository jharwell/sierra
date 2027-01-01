.. _concepts/philosophy:

=================
Design Philosophy
=================

The broad principles behind SIERRA, and what they mean for you. The reasons for
specific decisions, and what was rejected, are in :ref:`arch/adr`.

Single Input, Multiple Output
=============================

During stage 1, SIERRA generates multiple experiments from a single template
input file specified on the command line. It does not follow any references or
includes within that file, which keeps experiments reproducible, but some formats
support flattening a tree of files into one. See :ref:`arch/adr/0002`.

Low Floor, No Ceiling
=====================

SIERRA is designed so that things work as much out-of-the-box as possible (low
floor), while not compromising configurability/extensibility for more advanced
users (no ceiling).

For a low floor:

- SIERRA keeps the directory structure of your experimental run outputs, so they
  still work with your existing scripts. See :ref:`arch/adr/0008`.

- SIERRA wraps the commands you would use to run an engine yourself. See
  :ref:`arch/adr/0014`.

For no ceiling:

- SIERRA exposes relevant settings as configuration wherever possible, even if
  most users will never change the defaults. This ensures nothing is hardwired
  that a sufficiently advanced project might need to control.

- When used properly, you should *never* need to copy-paste YAML configuration or
  Python code between projects, engines, or scenarios. The upfront configuration
  investment pays off at scale.

Assert Often, Fail Early
========================

If SIERRA encounters a condition it cannot handle, it aborts instead of
attempting recovery, so that a run which doesn't crash is likely correct. See
:ref:`arch/adr/0017`.

Never Delete Things
===================

Experimental data is hard-won. SIERRA therefore never deletes your data, and
refuses to overwrite the inputs or outputs of an existing batch without explicit
permission. Anything which can be regenerated from the outputs of your
experiments is overwritten freely. See :ref:`arch/adr/0004`.

Swiss Army Pipeline
===================

SIERRA's 5-stage :ref:`pipeline <concepts/pipeline>` is designed to be run in
any subset. You should be able to re-run only stage 4 after tweaking a graph
config, or only stages {3,4} after a fresh post-processing pass, without
friction.

Several decisions make this possible:

- Processing and product generation are separate stages, and each product comes
  from a single file. See :ref:`arch/adr/0007`.

- Statistics are stored in separate files from the data they describe, so each
  product only loads what it needs. See :ref:`arch/adr/0009`.

- Stages pass data to each other only through files. See :ref:`arch/adr/0005`.

- Running a stage again gives the same results. See :ref:`concepts/pipeline/idempotent`.

- Output directories have readable names, so you can inspect, copy, or hand off
  data at any stage. See :ref:`arch/adr/0006`.

Logo Design Rationale
=====================

The logo is actually well-thought out/not something random which "looked cool".

**Core Concept: "Research Compiler"**

SIERRA turns research queries into executable experiments and reproducible
outputs.  The logo represents a structured system that transforms research
inputs into deterministic results. It encodes the transformation pipeline::

   Research Inputs -> SIERRA Compiler   -> Structured Experiments
        (nodes)      (segmented system)      (grid)

Or more simply::

   Research Intent -> Automated Experiments -> Reproducible Results


And communicates (hopefully):

- serious research tooling
- automation infrastructure
- deterministic pipelines
- modular architecture
- reproducibility

**Circular Frame -> Execution Environment**

The outer segmented circle represents the controlled framework environment.

Meaning:

- Encapsulation of the research pipeline
- Deterministic system boundaries
- Reproducible execution

The segmentation hints at:

- pipeline stages
- modular plugin architecture
- execution phases

It suggests ordered computation happening inside a system.


**Arc Segments -> Pipeline Stages**

The curved arcs represent progressive transformation through the pipeline
stages. The arcs imply motion and flow, but within a controlled system rather
than a loose pipeline. This reinforces:

- deterministic automation
- reproducible research workflows

**Grid of Squares -> Structured Outputs**

The central grid represents compiled experimental artifacts.  Interpretations
include:

- parameter sweep results
- experiment matrices
- structured datasets
- reproducible experiment outputs

The squares are uniform, aligned, and deterministic. They contrast with
incoming nodes (inputs). Visually this communicates::

   unstructured ideas -> structured results

**Node Dots -> Research Inputs**

The dots on the left represent incoming research queries or parameters.  They
symbolize:

- experiment parameters
- datasets
- configuration inputs
- plugin modules

Different sizes suggest different input types and expanding parameter sweeps.
The dots converge toward the structured grid.


**Directional Flow -> Compilation**

The overall layout subtly moves left to right::

   inputs -> compilation -> results

Nodes appear on the left and structured outputs appear on the right.

This visually encodes the concept::

   Research idea -> SIERRA compilation -> Reproducible experiments

**Blue Color Palette -> Engineering and Research**

The color scheme reinforces the technical positioning.

Blue suggests:

- scientific rigor
- trust
- infrastructure software
- engineering systems

Gradients subtly suggest transformation and computation.
