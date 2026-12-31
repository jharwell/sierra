.. SPDX-License-Identifier:  MIT

.. _arch/adr/0021:

=========================================================
0021: Define controllers in YAML, but scenarios in Python
=========================================================

:Status: Accepted
:Date: 2019-09-16, reaffirmed 2025-09-25

Context
=======

``--controller`` and ``--scenario`` both select changes to make to the template,
and SIERRA treats them as equally as it can. It looks inconsistent that
controllers have ``controllers.yaml``, and there is no ``scenarios.yaml``.

Decision
========

Controllers are configured declaratively, in ``controllers.yaml``. Scenarios are
Python code, in ``generators/scenario.py``.

Rejected alternatives
=====================

**Add a scenarios.yaml**
  A scenario more often than not makes a detailed and complex set of changes,
  which doesn't suit a declarative format. A controller usually makes a few
  simple ones.

  *Revisit if:* projects turn out to have mostly simple scenarios.

**Define controllers in Python too**
  How it was done until September 2019. Their configuration was easy to pull out
  of the code, unlike that of scenarios.

  *Revisit if:* Nothing foreseen.

Consequences
============

A project with only simple scenarios still has to write some Python.
