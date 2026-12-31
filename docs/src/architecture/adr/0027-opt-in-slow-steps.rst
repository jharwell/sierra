.. SPDX-License-Identifier:  MIT

.. _arch/adr/0027:

========================================
0027: Make slow, repeatable steps opt-in
========================================

:Status: Accepted
:Date: 2021-06-01

Context
=======

Turning raw outputs into images (:ref:`plugins/proc/imagize`), and those into
videos (:ref:`plugins/prod/render`), can take a very long time. Doing it again
on the same data gives the same result.

Decision
========

Neither happens unless you ask for it. You ask once after running stage 2, and
leave it out when re-running stages 3 and 4 after that.

Rejected alternatives
=====================

**Always do it if it is configured**
  Each tweak to an unrelated graph would mean waiting for images which haven't
  changed.

  *Revisit if:* Nothing foreseen.

Consequences
============

If you re-run stage 2 and forget to ask, the images and videos are out of date.
