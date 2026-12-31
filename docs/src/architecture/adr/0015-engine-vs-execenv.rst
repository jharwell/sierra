.. SPDX-License-Identifier:  MIT

.. _arch/adr/0015:

==================================================
0015: Separate engines from execution environments
==================================================

:Status: Accepted
:Date: 2020-07-08, revised 2021-11-29

Context
=======

SIERRA originally only ran ARGoS, either locally or on one particular cluster.
Support for both was built into the pipeline.

Decision
========

They are two independent plugin types:

- An *engine* is what you build your code against, like an API.

- An *execution environment* is what you want that code to run on.

The core pipeline knows about neither. A project targets one engine, and runs on
any execution environment which that engine supports.

Rejected alternatives
=====================

**Build the environment into the pipeline**
  How it was done until 2020. The pipeline couldn't stay agnostic to where it
  was running.

  *Revisit if:* Nothing foreseen.

**Make projects portable across engines too**
  Not currently supported. A project is built against an engine, so its code and
  its changes to the template are specific to it. Common code can go in ordinary
  Python modules which several projects import.

  *Revisit if:* Nothing foreseen.

Consequences
============

- Moving from a laptop to a cluster means changing ``--execenv``, and nothing in
  the project.

- The same research on two engines needs two project plugins.

- Not all combinations make sense. See :ref:`arch/adr/0017` for what happens
  with those.
