.. SPDX-License-Identifier:  MIT

.. _arch/adr/0017:

========================================
0017: Abort instead of trying to recover
========================================

:Status: Accepted
:Date: 2021-10-27, revised 2025-12-30

Context
=======

Many things can go wrong in a run of the pipeline: bad configuration, missing
files, plugins which don't support what they are asked to do. Users need to know
whether they can trust the results.

Decision
========

If SIERRA meets a condition which it can't handle, it aborts, with an uncaught
exception or an ``assert()``. If it *doesn't* crash, then the results are
probably right.

The same goes for plugins. An execution environment which doesn't implement the
interface that an engine needs is an error, so plugin authors have to stub it
out explicitly.

Rejected alternatives
=====================

**Raise exceptions and recover at a higher level**
  It would weaken the guarantee that a run which didn't crash is probably
  correct. A ``try`` block should handle errors in the function which contains
  it, and never rely on something further up.

  *Revisit if:* Nothing foreseen.

**Skip what a plugin doesn't support, and log it**
  The behaviour for execution environments until December 2025. It amounted to
  saying "it *might* work, give it a try".

  *Revisit if:* Nothing foreseen.

Consequences
============

- Users see tracebacks. The handler for uncaught exceptions explains how to
  report a bug.

- There are deliberate exceptions: missing data (:ref:`arch/adr/0012`), and
  changes to a template which don't apply to it (:ref:`arch/adr/0023`).
