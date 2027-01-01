..
   Copyright 2026 John Harwell, All rights reserved.

.. SPDX-License-Identifier: MIT

.. _user-guide/comparator-usage:

=================
Comparing Results
=================

Stage 5 overlays results from multiple batch experiments onto shared graphs.
It requires stage 4 to have completed successfully for every batch experiment
being compared. For available options and example invocations, see
:ref:`reference/cli` and :ref:`user-guide/examples`.

.. _user-guide/comparator-usage/prerequisites:

Prerequisites
=============

Stage 5 reads the inter-experiment collated CSV files produced by stage 4.
Every batch experiment in the comparison must have a populated
``stat_interexp`` directory; SIERRA warns and skips any that do not, but does
not abort. If stage 5 produces fewer graphs than expected, missing
``stat_interexp`` directories are the most common cause.

Stage 5 only compares batches which were run with exactly the ``--batch-criteria``
you pass, in the same order. Batches with other criteria under the same
``--sierra-root`` are ignored. If one of the things to compare has no batch with
those criteria, SIERRA warns and leaves it out.

.. _user-guide/comparator-usage/outputs:

Output Location
===============

Each comparison has its own directory in ``<sierra-root>/<project>/``, named after
what is compared:

- Controller comparisons:
  ``<c1>+<c2>+...-cc/<scenario>/<template>-<criteria>/``

- Scenario comparisons:
  ``<s1>+<s2>+...-sc/<controller>/<template>-<criteria>/``

With two batch criteria there is one more level for the one on the X axis:
``primary-axis-0/`` or ``primary-axis-1/``. Inside are:

- ``graphs/`` - The comparison graphs.

- ``csvs/`` - The data in the graphs.

- ``models/`` - Model predictions, if there are any.

So comparing something else doesn't overwrite earlier comparisons. Changing only
how it is shown does; e.g., with ``--spread`` or ``--plot-log-yscale``. See
:ref:`arch/adr/0006` for why.

Running the same comparison again gives the same results (see
:ref:`concepts/pipeline/idempotent`).
