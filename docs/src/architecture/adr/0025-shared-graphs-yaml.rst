.. SPDX-License-Identifier:  MIT

.. _arch/adr/0025:

===========================================
0025: Share one graphs.yaml between plugins
===========================================

:Status: Accepted
:Date: 2025-05-09, revised 2026-07-22, reaffirmed 2026-12-30

Context
=======

Several plugins, in stages 3 to 5, need to be told about graphs. Originally each
kind of graph had its own configuration file.

Decision
========

All of them read ``graphs.yaml``. Each plugin registers the top-level sections
which it owns, with a schema for each. The core then validates the whole file
when it is loaded:

- All problems are reported together, before any graph is written.

- A section which belongs to a known plugin that isn't installed is skipped.
  Running stage 4 must not need the plugin for stage 5.

- A section which nobody owns is an error.

- Defaults come only from the schemas.

Rejected alternatives
=====================

**One file for each kind of graph, or each stage**
  How it was done until 2025. Fewer configuration files is a good thing, and
  there was already some overlap between them. One file is still fine for now.

  *Revisit if:* deliverable configuration is reworked for 2.0. :ref:`roadmap`
  lists one file per plugin as the target, which would supersede this record.

**List all sections in one plugin**
  That plugin would have to import the others, and be updated for each new one,
  including those from outside SIERRA.

  *Revisit if:* Nothing foreseen.

**Ignore sections which nobody owns**
  A misspelled section would be accepted, and never read.

  *Revisit if:* Nothing foreseen.

**Validate each graph as it is generated**
  An error would only show up after generating everything before it in the file.
  Each plugin also checked different things, and some checked nothing.

  *Revisit if:* Nothing foreseen.

Consequences
============

A plugin which adds a section has to register it, even if it is developed
outside SIERRA.
