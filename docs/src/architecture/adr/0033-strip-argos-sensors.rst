.. SPDX-License-Identifier:  MIT

.. _arch/adr/0033:

=============================================================
0033: Remove expensive ARGoS sensors and actuators by default
=============================================================

:Status: Accepted
:Date: 2018-12-14

Context
=======

Robot LEDs, range-and-bearing and batteries slow ARGoS down a lot. SIERRA is
used for large simulations, and templates can contain them without the
controller using them.

Decision
========

The ARGoS engine removes them from the template, unless you pass
``--with-robot-leds``, ``--with-robot-rab`` or ``--with-robot-battery``.

Rejected alternatives
=====================

**Leave the template alone**
  The behaviour until December 2018. Including them unnecessarily REALLY slows
  things down.

  *Revisit if:* Nothing foreseen.

Consequences
============

A controller which does use one of them fails until you pass the matching
option. The FAQ and the getting started guide both have to explain this.
