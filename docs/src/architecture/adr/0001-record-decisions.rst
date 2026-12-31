.. SPDX-License-Identifier:  MIT

.. _arch/adr/0001:

===================================================
0001: Record decisions, including what was rejected
===================================================

:Status: Accepted
:Date: 2026-12-30

Context
=======

The reasons behind SIERRA's design were spread over commit messages, code
comments, the philosophy page and notes in the plugin docs and tutorials.
Commits record what changed, but rarely what was considered and dropped.

Decision
========

Keep short, numbered records in ``docs/src/architecture/adr/``, with a mandatory
section for rejected alternatives. A record is the single source of truth for
*why*. Other docs say *what* SIERRA does, and link to the record. See
:ref:`arch/adr` for the process.

Rejected alternatives
=====================

**Explain each decision in the docs page it affects**
  This is how it was done. The same reasoning ended up on several pages, which
  can drift apart, and there was no one place to look for what had been
  rejected.

  *Revisit if:* Nothing foreseen.

**Extend the philosophy page**
  One growing page can't show that a decision was superseded, and is harder to
  search for a single topic. It keeps only the broad principles.

  *Revisit if:* Nothing foreseen.

Consequences
============

A change which makes or reverses a decision has to include a record.

Records 0002 to 0035 were backfilled from commit history, code comments and
existing docs. If the date of a decision is unknown, the date is when it was
first documented.
