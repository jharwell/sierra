.. SPDX-License-Identifier:  MIT

.. _arch/adr/0035:

====================================================
0035: Run most smoke tests only on the latest Python
====================================================

:Status: Accepted
:Date: 2026-09-02

Context
=======

SIERRA supports several Python versions, and running every smoke test on several
of them adds a lot to the time CI takes.

Decision
========

Smoke tests run on the latest supported version. Regression tests run on the
oldest and the latest, except for comparing graph images, which only works
consistently on the latest. Tests for ROS 1 run only on the oldest, because there
is no build of ROS 1 for the latest.

Rejected alternatives
=====================

**Run all smoke tests on the oldest and latest versions**
  The approach from August 2024, on the basis that if those work, then so does
  everything in between. It adds marginal value here, since regression tests
  should show any differences between versions.

  *Revisit if:* a bug gets through which only a smoke test on the oldest version
  would have caught.

Consequences
============

A feature which only smoke tests cover isn't tested on the oldest version.
