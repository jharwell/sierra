.. SPDX-License-Identifier:  MIT

.. _arch/adr/0030:

===============================
0030: Use polars for dataframes
===============================

:Status: Accepted
:Date: 2025-12-30

Context
=======

Result files can be on the order of gigabytes, and stage 3 calculates statistics
over all runs of an experiment.

Decision
========

SIERRA uses polars to read, process and write tabular data.

Rejected alternatives
=====================

**Stay with pandas**
  Used from 2019 to 2025. The migration was intended to handle large files
  better when calculating statistics.

  *Revisit if:* Nothing foreseen.

Consequences
============

- Plugins and models have to accept and return polars dataframes.

- Regression tests for statistics were added along with the migration, so that
  later ones can be made with more confidence.
