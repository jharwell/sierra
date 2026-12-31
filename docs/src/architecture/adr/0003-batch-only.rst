.. SPDX-License-Identifier:  MIT

.. _arch/adr/0003:

================================
0003: Only run batch experiments
================================

:Status: Accepted
:Date: 2019-09-24

Context
=======

SIERRA could originally run either a single experiment, or a batch of
experiments defined by a batch criteria. Each pipeline stage had to handle both
cases.

Decision
========

Every invocation defines a batch, so ``--batch-criteria`` is always needed to
generate experiments. A batch with one experiment in it covers the single
experiment case.

Rejected alternatives
=====================

**Keep a separate mode for single experiments**
  It isn't uniform. With only batches, there is one way to define and run
  experiments, and each stage has one case to handle.

  *Revisit if:* something needs a single experiment which a batch of one can't
  express.

Consequences
============

Running one experiment without varying anything needs a criteria which changes
nothing. Since 2025 that is built in, as ``builtin.MonteCarlo.C1``. See
:ref:`concepts/batch-criteria/montecarlo`.
