.. SPDX-License-Identifier:  MIT

.. _arch/adr/0012:

====================================================
0012: Record missing data as null, never as a number
====================================================

:Status: Accepted
:Date: 2026-07-07

Context
=======

An experiment in a batch can run, but not produce some output. For example, one
of the values you are sweeping might cause the simulator not to create a given
file. Graphs across the whole batch still need something for that experiment.

Decision
========

Missing data is always null or absent in collated files. In a CSV it is an empty
field, which can be told apart from a real measurement of zero.

Data where experiments share an index, such as time series, has one column per
experiment, and shorter ones are padded with nulls. Points which don't share an
index have one row each, so nothing needs to be padded.

Rejected alternatives
=====================

**Fill the gap with 0 or -1**
  Any statistic calculated from the collated data would be silently wrong.

  *Revisit if:* Nothing foreseen.

**Abort if anything is missing**
  One experiment without a given output is legitimate, and shouldn't stop graphs
  for all the others. SIERRA leaves a visible gap instead.

  *Revisit if:* Nothing foreseen.

**Use one shape for all collated data**
  The shape follows from the kind of data. One column per experiment is what
  research code already emits for time series, so projects don't have to reshape
  anything. It doesn't suit points, where each experiment has its own number of
  them.

  *Revisit if:* Nothing foreseen.

Consequences
============

Padding assumes that all experiments in a batch start at the same index. Series
which start at different points would be silently misaligned. If that is ever
needed, collation has to join on the index instead.
