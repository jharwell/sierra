.. SPDX-License-Identifier:  MIT

.. _arch/adr/0006:

===================================================
0006: Name output directories after their arguments
===================================================

:Status: Accepted
:Date: 2021-10-27, revised 2027-01-01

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

Comparisons in stage 5 follow the same rule. What is compared, the controller or
scenario it is compared in, and the template and batch criteria each get a level.
With two batch criteria there is one more for the primary axis. The full layout is
in :ref:`user-guide/comparator-usage/outputs`.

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

**Only put what is compared in the path of a comparison**
  The behaviour until January 2027. Comparing the same controllers in a second
  scenario, or along the other axis, replaced the graphs of the first comparison.

  *Revisit if:* Nothing foreseen.

Consequences
============

- The same arguments always give the same path, even if you change the contents
  of the template. :ref:`arch/adr/0004` is what keeps this safe.

- Arguments which aren't in the path, such as ``--n-runs``, don't distinguish
  two batches. Likewise, arguments for *how* to show a comparison, such as
  ``--spread``, don't distinguish two comparisons.
