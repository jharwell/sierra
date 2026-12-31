.. SPDX-License-Identifier:  MIT

.. _arch/adr/0020:

=================================================
0020: Search for plugins only where the user says
=================================================

:Status: Accepted
:Date: 2025-05-29

Context
=======

Projects and plugins live in repositories outside SIERRA. Each directory on
:envvar:`SIERRA_PLUGIN_PATH` is searched recursively, so why have a path at all?

Decision
========

SIERRA searches its own plugins, and the directories on
:envvar:`SIERRA_PLUGIN_PATH`. How that works is described in
:ref:`tutorials/plugins/external`.

Rejected alternatives
=====================

**Search the whole filesystem**
  - It can take *forever* on some systems, which would make SIERRA mostly
    unusable.

  - What identifies a plugin isn't guaranteed to be unique forever, on every
    system.

  - A path is a good way to exclude plugins. You may have two with the same
    name, or one which is currently broken and which you want out of the way.

  *Revisit if:* Nothing foreseen.

**Search only the top level of each directory**
  The behaviour until May 2025. Recursive searching is much more mature, though
  it needs careful handling of ``sys.path``.

  *Revisit if:* Nothing foreseen.

Consequences
============

The parent of each plugin's directory is added to ``sys.path``, so its name
matters. A package with the same name as a system one is hidden by it. This is
why the ``platform`` plugin type was renamed to ``engine``: Python's own
``platform`` module caused subtle failures.
