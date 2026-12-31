.. SPDX-License-Identifier:  MIT

.. _arch/adr/0031:

===========================
0031: Avoid metaprogramming
===========================

:Status: Accepted
:Date: 2025-09-21

Context
=======

From 2018, SIERRA created classes at run time, to combine a controller generator
with a scenario generator, and to define variables and batch criteria. This
avoided having to copy the same definitions for each combination.

Decision
========

Use ordinary classes and functions.

Rejected alternatives
=====================

**Create classes dynamically**
  It wasn't needed anymore, if it ever was. Simple and straightforward beats
  complex and complicated, even if the complicated way uses some cool Python
  features.

  *Revisit if:* Nothing foreseen.

Consequences
============

Some definitions are longer than they would otherwise be.
