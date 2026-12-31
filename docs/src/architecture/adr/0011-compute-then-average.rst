.. SPDX-License-Identifier:  MIT

.. _arch/adr/0011:

========================================================
0011: Calculate derived measures per run, then summarize
========================================================

:Status: Accepted
:Date: 2021-02-23

Context
=======

Projects often calculate something from the raw outputs which isn't a statistic,
such as a performance measure. An experiment has many runs, so either the
calculation or the averaging has to come first.

Decision
========

Do the calculation on the data from each run, and generate statistics from the
results. Stage 3 makes the per-run data available for this, through
:ref:`plugins/proc/collate`.

Rejected alternatives
=====================

**Average the runs first, then calculate**
  The behaviour until February 2021. An average of sums is not the same as a sum
  of averages, so the distribution of the result is lost. The standard
  deviation, median and so on of the measure aren't statistically valid.

  *Revisit if:* Nothing foreseen.

Consequences
============

The data a measure needs has to be configured in ``collate.yaml``.
``proc.collate`` can be left out if a project doesn't need it.
