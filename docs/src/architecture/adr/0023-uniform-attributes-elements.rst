.. SPDX-License-Identifier:  MIT

.. _arch/adr/0023:

================================================================
0023: Treat attributes and elements the same way in every format
================================================================

:Status: Accepted
:Date: 2026-07-07

Context
=======

XML distinguishes between attributes and elements. JSON and YAML don't: a key
can map to a value or to a sub-tree. Engines, projects and batch criteria
describe their changes in terms of attributes and elements, for any format.

Decision
========

SIERRA makes the distinction for all formats. A key which maps to a sub-tree, or
to a list containing sub-trees, is an element. Anything else is an attribute,
including a flat list of values. An attribute change aimed at an element is
refused: it logs a warning, and modifies nothing. The precise rules are in
:ref:`plugins/expdef`.

Rejected alternatives
=====================

**Follow the rules of each format**
  The same change would then mean different things depending on ``--expdef``. In
  JSON and YAML, it could silently replace a whole sub-tree with a single value.

  *Revisit if:* Nothing foreseen.

**Stop with an error when a change is refused**
  Some configuration doesn't apply to every scenario. People would have to comment
  it out for some scenarios just to get SIERRA to run.

  *Revisit if:* Nothing foreseen.

Consequences
============

- Some changes which are valid in JSON or YAML can't be made as attribute
  changes.

- A refused change is only visible in the log. This is a deliberate exception to
  :ref:`arch/adr/0017`.
