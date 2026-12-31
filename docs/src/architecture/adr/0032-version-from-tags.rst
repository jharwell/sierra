.. SPDX-License-Identifier:  MIT

.. _arch/adr/0032:

======================================
0032: Record versions only in git tags
======================================

:Status: Accepted
:Date: 2026-09-03

Context
=======

SIERRA is published on PyPI. Development versions are published to TestPyPI from
``devel``.

Decision
========

The version is computed from git tags when the package is built. A tag on
``master`` is a release. Commits after it on ``devel`` are ``X.Y.(Z+1).devN``,
where ``N`` is the number of commits since the tag.

Rejected alternatives
=====================

**Record the version in pyproject.toml**
  The behaviour until September 2026. It is a second copy of what the tag says,
  and needed a script to bump it.

  *Revisit if:* Nothing foreseen.

**Include the commit hash in development versions**
  PyPI and TestPyPI reject uploads whose version has a local segment such as
  ``+g1234abc``.

  *Revisit if:* that restriction is lifted.

Consequences
============

- Building needs git history and tags, so CI and Read the Docs can't use a
  shallow clone.

- Old tags for theses and papers have to be excluded when computing the version.
