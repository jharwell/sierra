.. SPDX-License-Identifier:  MIT

.. _arch/adr/0036:

=================================================================
0036: Separate how much runs differ from how precise the mean is
=================================================================

:Status: Accepted
:Date: 2026-12-31

Context
=======

``--spread=conf95`` drew two standard deviations to either side of the mean, although its
name and documentation said that it was a confidence interval. The two answer different
questions. With a standard deviation of :math:`s` over :math:`n` runs:

.. list-table::
   :header-rows: 1

   * - Band
     - Contains
     - With more runs

   * - :math:`2s`
     - About 95% of *runs*, if they are normally distributed
     - Settles at a fixed width

   * - :math:`t s / \sqrt{n}`
     - The true *mean*, with 95% confidence
     - Gets narrower

The main use of the bands is to say whether controllers are different, by checking whether
their bands overlap. That is a question about means. The bands of two controllers which
really are different might never separate with :math:`2s`, however many runs there are.

Decision
========

Have both. ``--spread=2sd`` draws two standard deviations, and ``--spread=conf95`` draws the
95% confidence interval of the mean.

The interval uses Student's t-distribution. For a single run it is undefined, so no band is
drawn.

Rejected alternatives
=====================

**Only rename** ``conf95`` **to** ``2sd``
  Makes the name correct, but leaves no way to check whether means differ.

  *Revisit if:* Nothing foreseen.

**Draw** :math:`2s / \sqrt{n}`
  Simpler, but only about right with many runs. With 4, it is an 86% confidence interval; the
  correct multiplier is 3.18 instead of 2.

  *Revisit if:* Nothing foreseen.

**Only draw the confidence interval**
  How much runs differ is also useful to know, and existing graphs couldn't be reproduced.

  *Revisit if:* nobody uses ``2sd``.

Consequences
============

- ``--spread=conf95`` graphs look different from ones made before 1.5.17. Use ``2sd`` to get
  the same ones.

- Bands which don't overlap mean that there is a difference, but bands which do don't mean
  that there isn't one. See :ref:`tutorials/project/comparing`.
