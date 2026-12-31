..
   Copyright 2025 John Harwell, All rights reserved.

   SPDX-License-Identifier:  MIT

.. _plugins/proc/imagize:

=========
Imagizing
=========

SIERRA's capabilities for imagizing (translating from :term:`Raw Output Data`
files into images) are detailed in this section. Imagize inputs are treated as
snapshots of data over time, and after being be turned into image files in stage
3 they can be rendered into videos in stage 4 (see :ref:`plugins/prod/render`).

.. IMPORTANT::

   Generating the images for each experiment does not happen automatically as
   part of stage 3, since it can take a LONG time (see :ref:`arch/adr/0027`). You should
   only pass ``--proc proc.imagize`` the first time you run stage 3 after
   running stage 2.


.. _plugins/proc/imagize/req:

Requirements
============

If :term:`Projects <Project>` or :term:`Engines <Engine>` generate files within
the ``main.run.output_leaf`` (see :ref:`tutorials/project/config`) directory
for each experimental run which meet the following criteria, then SIERRA can
turn them into images and render them:

- The files reside in a  subdirectory of ``main.run.output_leaf``.

- The files have a common stem with a unique numeric ID.

- The stem of all files in the subdir of ``main.run.output_leaf`` is the same
  as the subdir name. For example, if the directory name was
  ``foobar/swarm-distribution`` under ``main.run.output_leaf`` then all files
  within that directory must be named according to
  ``foobar/swarm-distribution/swarm-distributionXXXXX.<ext>``, where ``XXXXX``
  is any length numeric prefix (possibly preceded by an underscore or dash).
  ``<ext>`` is any extension supported by the currently selected :ref:`storage
  plugin <plugins/storage>`.

- The name of the subdir of ``main.run.output_leaf`` has a corresponding entry
  in the ``imagize`` section of ``graphs.yaml``. This is to enable selective
  imagizing of graphs, so that you don't get bogged down if you want to capture
  imagizing data en masse, but only render some of it to videos later. See
  :ref:`plugins/prod/graphs` for details.

.. _plugins/proc/imagize/ordering:

Ordering Considerations
=======================

Invokes ``proc.statistics`` internally unless
:ref:`--imagize-no-stats<src/plugins/proc/imagize:sierra---imagize-no-stats>`
is passed. Placing it after an explicit ``proc.statistics`` in the chain without
that flag runs statistics twice.

Usage
=====

This plugin can be selected by adding ``proc.imagize`` to the list passed to
``--proc``. This plugin creates ``<batchroot>/imagize`` when active. All images
generated during stage 3 accrue under this root directory. Each experiment will
get their own subdirectory in this root for their images. E.g.::

  | -- <batchroot>
       |-- imagize
           |-- c1-exp0
           |-- c1-exp1
           |-- c1-exp2
           |-- c1-exp3
           ...


This plugin currently supports two different types of imagizing:

- Imagizing from statistics data -> :func:`sierra.core.graphs.heatmap` at the
  level of :term:`Experiments <Experiment>` from using a :ref:`storage plugin
  <plugins/storage>` which outputs ``pl.DataFrame`` objects. In this form, 1
  graph is generated from e.g. each *averaged* data frame.

- Imagizing from GraphML data -> :func:`sierra.core.graphs.network` at the level
  of :term:`Experimental Runs <Experimental Run>` from using a :ref:`storage
  plugin <plugins/storage>` which outputs ``nx.Graph`` objects. In this form 1
  graph is generated for each ``.grapml`` file output from each experimental
  run, which can be a lot!

Cmdline Interface
=================

.. sphinx_argparse_cli::
   :module: sierra.plugins.proc.imagize.cmdline
   :func: sphinx_cmdline_stage3
   :prog: sierra

Configuration
=============

This plugin is mostly configured via a ``graphs.yaml`` in the :term:`Project`
config root. The file is structured as follows:

.. code-block:: YAML

    imagize:
       - ...
       - ...
       - ...

Note that unlike the configuration for :ref:`the graph generation
plugin<plugins/prod/graphs>`, there are no categories currently supported for
imagizing; this may be changed in the future. See the configuration blocks for
heatmap and network graphs in the graph generation plugin for specifics on YAML
configuration for each graph type.

Examples
========

.. list-table::
   :header-rows: 1
   :widths: 20 50 30

   * - Source file

     - Image

     - Description

   * - :download:`Source <files/imagize-erdos_renyi.graphml>`

     - .. figure:: figures/imagize-erdos_renyi.png

     - Generated GraphML from the :xref:`YAMLSIM sample project <SIERRA_SAMPLE_PROJECT>`.

   * - :download:`Source <files/imagize-floor-state.mean>`

     - .. figure:: figures/imagize-HM-floor-state.png

     - Captured .csv file representing the state of the arena floor,
       cell-by-cell, in the :xref:`ARGoS sample project <SIERRA_SAMPLE_PROJECT>`.
