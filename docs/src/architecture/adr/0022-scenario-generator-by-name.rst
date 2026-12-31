.. SPDX-License-Identifier:  MIT

.. _arch/adr/0022:

=======================================================
0022: Give projects their own hook for scenario changes
=======================================================

:Status: Accepted
:Date: 2024-12-23

Context
=======

Engines define ``for_all_exp()``, which makes the changes common to all
experiments. Projects need the equivalent for scenarios, but with different
arguments.

Decision
========

Projects define ``to_generator_name()``, which maps a scenario to the function
which makes its changes. See :ref:`tutorials/project/generators/scenario`. They
don't define ``for_all_exp()``.

Rejected alternatives
=====================

**Share for_all_exp(), using *args and **kwargs**
  Static analysis can check much less of it, and a separate hook is just as
  clear about what it means.

  *Revisit if:* Nothing foreseen.

Consequences
============

The two hooks have to be explained as equivalents in the docs, since the names
don't show it.
