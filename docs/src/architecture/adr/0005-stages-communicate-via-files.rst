.. SPDX-License-Identifier:  MIT

.. _arch/adr/0005:

=================================================
0005: Pass data between stages only through files
=================================================

:Status: Accepted
:Date: 2021-10-27

Context
=======

You should be able to change one thing, such as the title of a graph, and re-run
only the stage which it affects, without waiting for all the others to run
again.

Decision
========

Each stage reads its input from files and writes its results to files. Nothing a
later stage needs is kept only in memory.

Rejected alternatives
=====================

**Keep results in memory between stages**
  It makes running arbitrary subsets of the stages more difficult, since a stage
  would depend on the earlier ones having run in the same process.

  *Revisit if:* Nothing foreseen.

Consequences
============

- Any stage can be re-run by itself, provided that the ones before it ran at
  some point.

- Stages have to be idempotent, as they are expected to be run many times. For
  plugins this is only a convention; SIERRA can't check it.

- Researchers can take the data after any stage and use it in their own scripts.

- Arguments which determine the batch's path have to be the same in each
  invocation.
