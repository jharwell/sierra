.. SPDX-License-Identifier:  MIT

.. _arch/adr/0028:

=========================================
0028: Don't verify run outputs by default
=========================================

:Status: Accepted
:Date: 2025-06-05

Context
=======

Statistics assume that a given file has the same columns and number of rows in
every run. SIERRA can check this in stage 3.

Decision
========

The check only runs with ``--df-verify``.

Rejected alternatives
=====================

**Verify by default**
  The behaviour until June 2025. It takes a long time with many runs, and
  doesn't provide a lot of value. It is wrong for data which can legitimately
  have a different length in each run.

  *Revisit if:* Nothing foreseen.

**Remove it**
  It can still be useful sometimes, such as when stage 3 or 4 hangs.

  *Revisit if:* Nothing foreseen.

Consequences
============

Inconsistent outputs can make stage 3 or 4 hang, or give wrong results, without
a clear message. :ref:`user-guide/debugging-and-logging` says when to turn the
check on.
