.. _roadmap:

===================
Development Roadmap
===================

This page outlines big-picture improvements under consideration for SIERRA.
Items are separated into known limitations to fix (SIERRA 2.0) and aspirational
new capabilities (beyond 2.0). For smaller, concrete tasks see the issue
tracker.


Documentation
=============

- **User guide** — Expand the pages on post-processing and product generation,
  which are thin compared to the rest. Defining experiments and choosing a batch
  criteria are only covered in :ref:`concepts`, and need a page from the point of
  view of someone doing it.

- **Project tutorials** — Organize the tutorials on generators and hooks around
  what you want to achieve, instead of the features they describe.

SIERRA 2.0
==========

These are known limitations of the current design that need addressing before
a 2.0 release can be cut.

High-Dimension Batch Criteria Support
-------------------------------------

You can combine any number of batch criteria to generate experiments, but
stages {4,5} only support one or two. Being able to e.g., slice a 3D batch
criteria along 2 dimensions to generate heatmaps would be an awesome upgrade.
This will require changes to some of the stage 3 statistics code too.

Stage 5 can already slice 2D batch criteria to 1D, but in a brittle way which
needs to be reworked and tested.

Stage {4,5}: New Tutorials
--------------------------

The question *"How do I use SIERRA to generate what I actually care about?"* is
not fully answered in the docs. What is missing:

- Complete tutorials for writing ``--prod`` and ``--compare`` plugins, and hooks
  for stages {4,5}. The current ones only show the skeleton.

- A tutorial on configuring graphs as an end user. :ref:`plugins/prod/graphs`
  describes all the options, but doesn't walk you through using them.

- Worked examples showing the output for common research needs (paper figures,
  comparison tables, videos).

Beyond SIERRA 2.0
=================

Once the 2.0 release is complete, the foundation will be in place for the
following. These are aspirational and not yet scheduled.

New Engine Plugins
------------------

**ROS2** — Would require a new engine plugin for each simulator SIERRA currently
supports under ROS1, plus a new ROS2 real-robot plugin. Since ROS2 retains XML
support, this should be relatively self-contained.

**WeBots** — Would require a single new engine plugin. Self-contained.

**NetLogo** — Would require a single new engine plugin. NetLogo may accept XML
input, which would simplify integration. One non-trivial aspect: NetLogo
handles parallel runs internally, unlike any engine currently supported by
SIERRA, so some additional configuration may be needed. Adding NetLogo support
would also broaden SIERRA's appeal beyond robotics to agent-based modelling
more generally.

Expanded Computational Workflows
---------------------------------

It would be useful to evaluate user code computationally alongside its
scientific outputs. Concrete ideas:

- **Execution timing** — Stage 2 already records how long experiments take to
  run in ``statistics/exec``. Treat that as first-class data; average and graph
  how long each algorithm/controller takes to run.

- **Performance profiling** — Wrap engine invocations with a profiling tool
  (e.g., vtune, gprof, kcachegrind), average the profiles in stage 3, and
  generate reports in stage 4.

- **Principal component analysis** — For N-dimensional batch criteria,
  decompose the contribution of each dimension to observed performance.

- **Regression testing** — Given a set of CLI arguments and a pointer to
  blessed reference data from a previous experiment, generate a pass/fail
  report. Because the blessed data lives in SIERRA's directory structure,
  this should be straightforward to implement.

Stage 1 Rewrite in Rust
------------------------

Stage 1 (experiment generation) is a good candidate for a Rust rewrite: it
does not depend on any "exotic" third-party libraries like polars or holoviews,
and a Rust implementation would substantially speed up generating large
experiment batches. Other stages are less clear-cut candidates, since they do
rely on such libraries.
