.. SPDX-License-Identifier:  MIT

.. _arch/adr/0019:

===========================================
0019: Require a marker file in every plugin
===========================================

:Status: Accepted
:Date: 2025-11-25

Context
=======

SIERRA finds plugins by searching directories, so it has to tell a plugin apart
from any other Python package.

Decision
========

A directory is only a plugin if it contains a file named ``.sierraplugin``. The
rest of what a plugin needs is in :ref:`tutorials/plugins/devguide/schemas`.

Rejected alternatives
=====================

**Recognize __init__.py and plugin.py**
  The behaviour until November 2025. It is far too generic: other Python
  packages installed in the same environment were picked up as plugins.

  *Revisit if:* Nothing foreseen.

Consequences
============

A plugin written before this change isn't found until the file is added.
