.. SPDX-License-Identifier:  MIT

.. _arch/adr/0026:

=======================================
0026: Don't compare heatmaps in stage 5
=======================================

:Status: Accepted
:Date: 2025-07-14

Context
=======

Stage 5 could combine heatmaps from several controllers into one figure, for
batches with two criteria. It was written mainly to save space in academic
papers.

Decision
========

Stage 5 generates line graphs, for batches with one or two criteria. It doesn't
compare heatmaps.

Rejected alternatives
=====================

**Keep comparing heatmaps**
  A heatmap doesn't show whether a difference is statistically significant. It
  also seemed more trouble than it was worth.

  *Revisit if:* there is a type of graph for two criteria which does show
  significance. That would be a new feature, not a revival of this one.

Consequences
============

To compare batches with two criteria, you choose which one goes on the X axis,
with ``primary_axis`` in ``graphs.yaml``. You get one graph for each value of the
other one.
