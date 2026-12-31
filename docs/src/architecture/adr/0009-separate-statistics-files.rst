.. SPDX-License-Identifier:  MIT

.. _arch/adr/0009:

======================================================
0009: Store statistics in separate files from the data
======================================================

:Status: Accepted
:Date: 2025-05-09

Context
=======

Stage 3 calculates measures of center and spread. Some storage formats could
hold these in the same file as the data they describe.

Decision
========

Each statistic goes in its own file, next to the others for the same data, even
if the selected ``--storage`` or ``--prod`` plugin supports a single file.

Rejected alternatives
=====================

**Put everything in one file**
  - It is harder to read for 2D data. For 1D data there is little difference,
    and in 3D and beyond the raw numbers are hard to read either way.

  - It wastes memory. A heatmap ignores any standard deviation in its source
    file, but would still have to load it, and these files can be large.

  *Revisit if:* Nothing foreseen.

Consequences
============

One raw output file becomes several processed files, told apart by extension.
