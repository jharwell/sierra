..
   Copyright 2026 John Harwell, All rights reserved.

   SPDX-License-Identifier:  MIT

.. _user-guide/product-generation:

==================
Product Generation
==================

Stage 4 turns :term:`Processed Output Data` into something you can look at: graphs, videos,
or anything else a plugin creates. It doesn't change the data, so you can repeat it until
you like the result:

.. code-block:: bash

   sierra ... --pipeline 4

What To Run
===========

``--prod`` is a list of plugins, which are run in order. For what each one does, see
:ref:`plugins/prod`.

.. list-table::
   :header-rows: 1
   :widths: 50 50

   * - I want...
     - Use

   * - Graphs
     - ``prod.graphs`` (default); see :ref:`tutorials/project/graphs`

   * - Interactive graphs
     - ``--graphs-backend=bokeh``

   * - Videos from output files
     - ``proc.imagize`` in stage 3, then ``prod.render --project-rendering``; see
       :ref:`tutorials/project/videos`

   * - Videos recorded by the simulator
     - ``--engine-vc`` in stages 1-2, then ``prod.render``; see
       :ref:`plugins/prod/render/usage/engine`

   * - Tables, or something else
     - A :ref:`plugin of your own <tutorials/plugins/prod>`

   * - Graphs comparing controllers or scenarios
     - Stage 5; see :ref:`tutorials/project/comparing`

.. _user-guide/product-generation/chain:

Running More Than One
=====================

As with ``--proc``, giving ``--prod`` replaces the default:

.. code-block:: bash

   # Graphs, and videos from images generated in stage 3
   sierra ... --prod prod.graphs prod.render --project-rendering

   # Only videos
   sierra ... --prod prod.render --project-rendering

Videos take a long time to render, so it is best to only do it when you need to, instead of
every time you change a graph.

Changing How Graphs Look
========================

Settings for one graph, such as its title and labels, are in ``graphs.yaml``. Settings for
all graphs are cmdline arguments, for example:

.. list-table::
   :header-rows: 1
   :widths: 45 55

   * - Argument
     - Effect

   * - ``--plot-large-text``
     - Bigger text, for slides or small figures

   * - ``--plot-log-yscale``
     - Logarithmic Y axis

   * - ``--spread``, ``--center``
     - Which :ref:`statistics <user-guide/postprocessing>` to draw. Must be the same as in
       stage 3.

   * - ``--graphs-no-LN``, ``--graphs-no-HM``, ...
     - Don't generate one kind of graph

See :ref:`plugins/prod/graphs` for all of them.

Where the Results Are
=====================

In the directory of the :term:`Batch Experiment`::

  graphs/
  ├── c1-exp0/       <- graphs for one experiment
  ├── c1-exp1/
  └── inter-exp/     <- graphs across all experiments
  videos/            <- if prod.render was used

The file name of a graph starts with its type, e.g., ``SLN-tracking.png`` for a
``stacked_line`` graph with ``dest: tracking``.

The data behind each graph in ``graphs/inter-exp/`` is in ``statistics/inter-exp/``, in a
file with the same ``dest``. It is a ``.csv`` file, whatever its extension, in case you want
to use it elsewhere.
