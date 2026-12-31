.. SPDX-License-Identifier:  MIT

.. _arch/adr/0004:

================================================
0004: Don't overwrite a batch without permission
================================================

:Status: Accepted
:Date: 2020-06-29, revised 2026-12-30

Context
=======

Experimental data is hard-won. The path of a batch is computed from the command
line (:ref:`arch/adr/0006`), so forgetting to change one argument points SIERRA at
the results of an earlier batch.

Decision
========

- Stage 1 aborts if the input directory of the batch already exists.

- Stage 2 aborts if any experiment it is about to run already has output files.

``--exp-overwrite`` gives explicit permission to continue. Stage 2 also continues
with ``--exec-resume``, which finishes an interrupted batch.

Stages 3 to 5 overwrite their outputs freely. Those are derived from the outputs
of stages 1 and 2, so they can always be regenerated.

Rejected alternatives
=====================

**Overwrite by default**
  The behaviour until June 2020. Losing the outputs of an earlier batch is
  irreversible, and nothing tells you that it happened.

  *Revisit if:* Nothing foreseen.

**Only check in stage 1**
  The behaviour until December 2026. Running stage 2 by itself on an existing
  batch overwrote its outputs without asking.

  *Revisit if:* Nothing foreseen.

**Abort in stage 2 if an output directory exists, even without files in it**
  Some engines create empty directories for outputs in stage 1. ARGoS does if
  visual capture is enabled, so stage 2 would never run.

  *Revisit if:* Nothing foreseen.

**Ask for permission in every stage**
  Re-running later stages after a configuration tweak is the normal workflow.
  Nothing which can't be regenerated is at risk there.

  *Revisit if:* Nothing foreseen.

Consequences
============

- Regenerating or re-running a batch on purpose needs an extra argument, also
  after a crash which left partial outputs.

- With ``--exp-overwrite``, nothing is deleted first. Files from the earlier batch
  which aren't written again stay where they are.
