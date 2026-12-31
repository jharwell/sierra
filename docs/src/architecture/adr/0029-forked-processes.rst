.. SPDX-License-Identifier:  MIT

.. _arch/adr/0029:

=======================================
0029: Parallelize with forked processes
=======================================

:Status: Accepted
:Date: 2020-01-17, revised 2022-04-01 and 2025-12-30

Context
=======

Stages 3 and 4 process many files which don't depend on each other.

Decision
========

SIERRA uses worker processes, and always starts them with ``fork``, on macOS
too.

Collating data across experiments in stage 4 is the exception. It is done
serially.

Rejected alternatives
=====================

**Threads**
  They gave no speedup, probably because of the GIL.

  *Revisit if:* SIERRA only supports Python versions which can run without the
  GIL.

**The spawn start method**
  It is the default on macOS. It doesn't copy the modules which are already
  loaded, so the plugin managers, which are singletons, are empty in the
  workers.

  *Revisit if:* plugin managers no longer rely on global state.

**Parallel collation across experiments**
  The behaviour until December 2025. It hung, presumably because the main
  process still held a lock from generating graphs with holoviews when it
  forked.

  *Revisit if:* the cause of the hang is found. This should eventually
  be fixed.

Consequences
============

- Anything which starts threads or holds locks before a fork can cause hangs or
  crashes in workers. SSL, for example, has to be initialized first.

- SIERRA doesn't start on Windows, which has no ``fork``.
