.. SPDX-License-Identifier:  MIT

.. _arch/adr/0013:

==========================================
0013: Match configured files by exact path
==========================================

:Status: Accepted
:Date: 2026-07-31

Context
=======

``graphs.yaml`` and ``collate.yaml`` name the raw output files to use. Run
outputs can be nested, and the same file name can appear in several directories.

Decision
========

A configured name has to equal the path of the file, relative to the root of the
run's outputs, with or without its extension. A name which matches more than one
file is an error.

Rejected alternatives
=====================

**Match any path which contains the name**
  The behaviour until July 2026. It dates from before SIERRA supported nested
  outputs. What an entry referred to depended on what else was in the output
  tree, and files were generated which nobody had asked for.

  *Revisit if:* Nothing foreseen.

**Use every file which matches**
  An entry which matches several files is ambiguous. Silently fanning out hides
  the mistake.

  *Revisit if:* Nothing foreseen.

Consequences
============

- A file in a subdirectory has to be configured with its path.

- A typo matches nothing. SIERRA then skips the graph, which is only visible at
  ``--log-level=TRACE``.
