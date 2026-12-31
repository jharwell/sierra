.. SPDX-License-Identifier:  MIT

.. _arch/adr/0014:

==================================================================
0014: Wrap the command lines of engines and execution environments
==================================================================

:Status: Accepted
:Date: 2025-12-30

Context
=======

SIERRA has to launch simulators, robots and cluster jobs, each of which has its
own way of being run.

Decision
========

Plugins generate the shell commands which a user would have typed, and SIERRA
runs them in stage 2.

This follows the Principle of Least Surprise. It is easy to translate commands
which already work into a plugin, and to see what SIERRA ran.

Rejected alternatives
=====================

**Use the Python bindings of each tool**
  Everything has a command line, but not necessarily a Python API. The command
  line is the lowest common denominator.

  *Revisit if:* an engine worth supporting has no command line.

Consequences
============

A plugin can still call Python code in stage 2, by generating a command which
runs it. The Prefect plugins do this.
