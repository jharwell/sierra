.. SPDX-License-Identifier:  MIT

.. _arch/adr/0024:

=================================================
0024: Put a declarative layer on top of holoviews
=================================================

:Status: Accepted
:Date: 2025-05-09, revised 2025-08-08

Context
=======

holoviews already wraps matplotlib, bokeh and others. A wrapper around a wrapper
seems gratuitous.

Decision
========

Graphs are described in YAML: which type, from what data, with which labels.
SIERRA turns that into holoviews calls for the selected backend. You focus on
what graph you want, and not on how it is made.

Rejected alternatives
=====================

**Have projects call holoviews directly**
  Changing backend would mean changing Python code. You would also have to deal
  with the subtle differences between backends which holoviews hasn't ironed out
  yet.

  *Revisit if:* holoviews makes its backends fully interchangeable.

**Use matplotlib directly**
  How it was done until May 2025. It can't generate interactive graphs, which
  holoviews can through bokeh. SIERRA also had to configure everything itself,
  where holoviews already configures matplotlib well. The graphs look better as a
  result.

  *Revisit if:* Nothing foreseen.

Consequences
============

- A graph type or option has to be added to SIERRA before a project can use it.

- Graph types with no real use were removed in the migration, instead of being
  ported.
