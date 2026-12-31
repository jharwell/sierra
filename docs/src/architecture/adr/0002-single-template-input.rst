.. SPDX-License-Identifier:  MIT

.. _arch/adr/0002:

======================================================
0002: Generate experiments from a single template file
======================================================

:Status: Accepted
:Date: 2021-10-27

Context
=======

Stage 1 generates every experiment in a batch by modifying a template. Many
engines let an input file pull in others, such as ``<include>`` in ROS launch
files.

Decision
========

SIERRA reads exactly one template, given with ``--expdef-template``, and doesn't
follow references to other files in it.

For formats where nested configuration is common, an ``--expdef`` plugin can
support flattening a tree of files into one. The engine plugin decides whether
to do so, since whether it is needed depends on the engine. See
:ref:`plugins/expdef` for which formats support it.

Rejected alternatives
=====================

**Follow includes while generating**
  It makes generation much more complicated, and hurts reproducibility. A ROS
  ``<include>`` can resolve to a different file on another system, because the
  installed package versions differ. The resulting errors are subtle and
  cryptic.

  *Revisit if:* Nothing foreseen.

**Flatten in the SIERRA core, for every engine**
  Not all engines need it.

  *Revisit if:* Nothing foreseen.

Consequences
============

Everything you want SIERRA to modify has to be in the template itself, or in
files which are flattened into it. Parameters SIERRA doesn't touch can stay in
included files.
