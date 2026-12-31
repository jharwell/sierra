.. SPDX-License-Identifier:  MIT

.. _arch/adr/0034:

===================================================
0034: Test graphs against current plotting packages
===================================================

:Status: Accepted
:Date: 2026-09-03

Context
=======

Regression tests compare generated graphs to reference images. New versions of
matplotlib and holoviews can change how graphs look, without anything being
wrong in SIERRA.

Decision
========

Don't pin plotting packages for the sake of these tests. Reference images are
generated in the same container which CI uses.

A version can still be excluded if SIERRA doesn't work with it.
``pyproject.toml`` does this for matplotlib, because of an incompatibility with
holoviews.

Rejected alternatives
=====================

**Pin the versions used to generate the images**
  Changes would pile up into a huge lump of failures later on, instead of
  showing up one at a time. It would also stop SIERRA from staying up to date.

  *Revisit if:* Nothing foreseen.

Consequences
============

- The tests can fail because of an update to a package. Someone then has to look
  at the images, and regenerate them.

- Images generated outside of the container can't be used as references.
