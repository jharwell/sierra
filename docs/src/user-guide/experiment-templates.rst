.. SPDX-License-Identifier: MIT

.. _user-guide/experiment-templates:

====================
Experiment Templates
====================

The experiment template---passed via
:ref:`--expdef-template<src/reference/cli:sierra---expdef-template>`---is
the starting point for all experiment generation. Stage 1 reads it once, applies
modifications from your batch criteria and controller configuration, and writes
one input file per experimental run into the batch input tree. This page
explains the contract a valid template must satisfy and what stage 1 does with
it. For token syntax and format-specific restrictions, see
:ref:`plugins/expdef` for your chosen input file format.

.. _user-guide/experiment-templates/what-stage1-does:

What Stage 1 Does With Your Template
=====================================

For each experiment in the batch, stage 1 applies modifications from batch
criteria and ``controllers.yaml`` to the template, substitutes tokens, then
writes one copy per experimental run with a unique random seed injected. Each
copy is named ``<template-stem>_run<N>`` and placed in the experiment's input
directory under :ref:`--sierra-root
<src/reference/cli:sierra---sierra-root>`. Stage 1 also writes a GNU
parallel command file for stage 2 to consume. See :ref:`concepts/run-time-tree`
for the full directory layout.

See :ref:`stage1 deep dive<arch/deep-dive/stage1>` for the details of this
process.

.. _user-guide/experiment-templates/random-seeds:

Random Seeds
============

SIERRA injects a unique random seed into each run's copy of the
template. The seed is written to the location specified by your engine
plugin's random seed configuration — you do not need to add a token or
placeholder for it. If your engine doesn't do this, your project has to; see
:ref:`tutorials/project/generators/exp`.

SIERRA generates new seeds for each new batch. If you generate an existing batch again
with :ref:`--exp-overwrite<src/reference/cli:sierra---exp-overwrite>`, it uses the same
seeds, so that results are reproducible. Pass ``--no-preserve-seeds`` to get new ones.

The ``random_seed`` attribute in the template file for the :xref:`ARGoS sample
project <SIERRA_SAMPLE_PROJECT>` (``framework/experiment/@random_seed``) is an
example. The value ``123`` in the template is overwritten by stage 1 for every
run---it is only there to make the template a valid standalone file.

.. _user-guide/experiment-templates/output-dir:

Output Directory Naming
=======================

SIERRA derives per-run input filenames from the template filename stem.  A
template named ``template.argos`` produces per-run input files named
``template_run0``, ``template_run1``, etc. Choose a descriptive stem---it
appears throughout the batch input tree and in log output. Where SIERRA looks
for run outputs is configured separately in ``main.yaml`` via
``output_leaf``; see :ref:`tutorials/project/config`.


.. _user-guide/experiment-templates/format-notes:

Format Notes
============

See :ref:`plugins/expdef` for per-format token syntax and restrictions. One
thing worth knowing when writing batch criteria: for JSON and YAML templates,
SIERRA treats keys mapping to scalars and keys mapping to nested objects
differently ---you can only target scalar-valued keys from
``gen_attr_changelist()``. If you target a subtree key, SIERRA logs a warning and
doesn't make the change (see :ref:`arch/adr/0023`).  XPath
expressions in XML templates use standard Python :mod:`xml.etree.ElementTree`
syntax.

.. _user-guide/experiment-templates/examples:

Template Examples
=================

The :xref:`sample project<SIERRA_SAMPLE_PROJECT>` provides one template per
supported engine under ``exp/``. These serve as minimal valid starting points
