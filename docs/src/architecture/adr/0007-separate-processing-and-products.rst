.. SPDX-License-Identifier:  MIT

.. _arch/adr/0007:

===============================================================
0007: Keep processing and product generation in separate stages
===============================================================

:Status: Accepted
:Date: 2021-10-27, revised 2026-07-31

Context
=======

Processing raw outputs is slow. Generating graphs from the results is much
quicker, and gets repeated often while adjusting titles, axes and so on.

Decision
========

Stage 3 processes raw outputs, and stage 4 turns the results into products. Each
product comes from a *single* file.

If a product needs columns from several raw files, stage 3 joins them into one
first. See :ref:`plugins/proc/collate`.

Rejected alternatives
=====================

**Process and generate products in one stage**
  Every change to a graph would mean processing all the raw data again.

  *Revisit if:* Nothing foreseen.

**Let a product read several files in stage 4**
  It would move part of the processing into stage 4. With one file per product,
  there is a 1:1 mapping between them, and the code to generate a product can be
  reused across projects. Joining files belongs upstream.

  *Revisit if:* Nothing foreseen.

Consequences
============

A graph of data from several files needs an entry in ``collate.yaml`` as well as
in ``graphs.yaml``.
