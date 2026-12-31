.. SPDX-License-Identifier:  MIT

.. _arch/adr/0010:

=====================================
0010: Write intermediate files as CSV
=====================================

:Status: Accepted
:Date: 2025-06-05

Context
=======

The ``--storage`` plugin determines which formats SIERRA can read from
experimental runs. Stages 3 and 4 also write files of their own, for later
stages to read.

Decision
========

Those files are always CSV, whichever ``--storage`` plugin is selected. It is
currently SIERRA's native format.

Rejected alternatives
=====================

**Write them in the format of the --storage plugin**
  CSV is the simplest format which also lets you look at the collected data
  yourself. Other formats don't necessarily. Nothing else prevents this.

  *Revisit if:* reading or writing CSV becomes a bottleneck.

Consequences
============

Using a faster format such as Arrow for raw outputs doesn't speed up the later
stages.
