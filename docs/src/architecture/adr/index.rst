.. SPDX-License-Identifier:  MIT

.. _arch/adr:

=============================
Architecture Decision Records
=============================

Each record captures one decision: why it was made and, more importantly, what
was *not* done and why. Read the relevant ones before changing behaviour, so
that old ideas aren't tried again without new information.

These records are the single source of truth for *why*. Other pages say *what*
SIERRA does now, with at most a sentence on the reasons and a link here. Principles which
shape all of SIERRA are in :ref:`concepts/philosophy`.

.. toctree::
   :maxdepth: 1
   :glob:

   [0-9]*

When to write one
=================

Write a record when any of these is true:

- A reasonable person would later ask "why not just do X?"
- Something was built, or seriously considered, and then dropped.
- A decision reverses an earlier one.

Don't write one for a bug fix, a style rule, or anything obvious from the code.
If a comment next to the code is enough, write the comment.

How to write one
================

#. Copy ``template.txt`` to ``NNNN-<slug>.rst``, using the next free number. If
   two branches take the same number, the one merged second renumbers.

#. Make the title state the decision, e.g. "Don't compare heatmaps in stage
   5". The list above is then readable without opening anything.

#. Fill in **Rejected alternatives**. This is the reason the record exists. For
   each one, say why it lost and what would have to change to reconsider it.

#. Give the argument in full. Keep the examples, tables and answers to likely
   objections which make it convincing, since a bare conclusion invites the same
   debate again. Leave out how the feature works; link to its docs for that.

#. Link from those docs to the record. If they already explain the reasons, move the
   whole argument here, and leave a sentence with the gist next to the link.

#. Never guess at a reason. If nobody knows, write "Reason not recorded."

Status is one of:

- **Proposed**: up for discussion. Agents use this unless the maintainer has
  already made the decision.
- **Accepted**: in effect.
- **Superseded by NNNN**: no longer in effect.

Don't rewrite an accepted record when a decision changes. Add a new one, and
update the old one's status to point to it. Fixing errors and adding a newly
rejected alternative are fine.

Template
========

.. literalinclude:: template.txt
   :language: rst
