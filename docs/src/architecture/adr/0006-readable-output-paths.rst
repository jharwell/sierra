.. SPDX-License-Identifier:  MIT

.. _arch/adr/0006:

===================================================
0006: Name output directories after their arguments
===================================================

:Status: Accepted
:Date: 2021-10-27, revised 2025-10-01

Context
=======

Outputs from many projects, controllers, scenarios and batch criteria share one
``--sierra-root``. Each batch needs its own path, and later stages have to be
able to find it again.

Decision
========

The path of a batch is computed from the command line, and is readable. Project,
controller and scenario each get their own directory level, followed by one for
the template and batch criteria. The full layout is in
:ref:`concepts/run-time-tree`.

``+`` separates criteria in a directory name, so it can't appear in the value of
``--controller``, ``--scenario`` or ``--batch-criteria``.

Rejected alternatives
=====================

**Hash the arguments**
  As e.g. Conan does. Nobody could then look through, copy, or hand off the
  results at any stage without needing SIERRA to interpret the paths.

  *Revisit if:* Nothing foreseen.

**Put everything in one flattened directory name**
  ``+`` is already taken, so it would need another reserved character. That
  would further limit the syntax people can use for their own arguments. The
  names would also be longer.

  *Revisit if:* Nothing foreseen.

Consequences
============

- The same arguments always give the same path, even if you change the contents
  of the template. :ref:`arch/adr/0004` is what keeps this safe.

- Arguments which aren't in the path, such as ``--n-runs``, don't distinguish
  two batches.
