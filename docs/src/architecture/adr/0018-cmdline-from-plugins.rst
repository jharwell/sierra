.. SPDX-License-Identifier:  MIT

.. _arch/adr/0018:

======================================================
0018: Build the command line from the selected plugins
======================================================

:Status: Accepted
:Date: 2025-08-11

Context
=======

Most of SIERRA's options only mean something to one plugin, and plugins can come
from outside SIERRA.

Decision
========

SIERRA first parses the options which select plugins. It then loads those
plugins, and each adds its own options to the parser. See
:ref:`arch/plugin-system`.

Rejected alternatives
=====================

**Define all options in the core**
  Many were, until August 2025. An option which only one plugin needs couldn't
  be marked as required, since that plugin might not be active.

  *Revisit if:* Nothing foreseen.

Consequences
============

- ``--help`` depends on which plugins are selected. An option which is missing
  usually means that its plugin wasn't loaded.

- Options are documented on the page of the plugin which defines them.
