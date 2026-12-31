.. SPDX-License-Identifier:  MIT

.. _arch/adr/0016:

====================================================
0016: Let the engine declare the unit of parallelism
====================================================

:Status: Accepted
:Date: 2025-07-25

Context
=======

How much can run at once depends on what is being run. Single-threaded
simulations can all run together. Physical robots can only take part in one run
at a time. On a cluster allocation, it is often best to give one experiment all
the cores.

Decision
========

There are three paradigms: ``per-batch``, ``per-exp`` and ``per-run``. The
engine plugin declares which one it uses, and that determines how commands are
grouped into files. The execution environment decides only how many of those
commands run at once. ``--exec-parallelism-paradigm`` overrides the engine's
choice.

See :ref:`arch/execution-model` for what each one means, and when to use it.

Rejected alternatives
=====================

**Leave it implicit in each engine and execution environment**
  The behaviour until July 2025. It coupled how work is divided to the specifics
  of particular plugins. Running a whole batch in parallel was added in the same
  change.

  *Revisit if:* Nothing foreseen.

Consequences
============

An execution environment has to implement the interface for the paradigm which
the engine declares, or the combination can't be used.
