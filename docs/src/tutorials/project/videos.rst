..
   Copyright 2026 John Harwell, All rights reserved.

   SPDX-License-Identifier:  MIT

.. _tutorials/project/videos:

============
Make a Video
============

If your simulator writes a series of files which show how something changes, SIERRA
can turn each file into an image, and the images into a video. This tutorial uses
``sample_yamlsim`` in the :xref:`sample project <SIERRA_SAMPLE_PROJECT>`, where radio
receivers join a network one at a time.

If your :term:`Engine` can record images itself, such as ARGoS or Gazebo, you don't
need this. See :ref:`plugins/prod/render` instead.

Step 1: Write the Files
=======================

The simulator must put each series in its own directory, and name the files after
the directory with a number at the end. ``yamlsim.py`` writes::

  output/
  └── networks/
      ├── network_000.graphml
      ├── network_001.graphml
      └── ...

Two kinds of files are supported:

- ``.graphml`` files, which are drawn as networks. You get one video per run.

- ``.csv`` files with ``x``, ``y`` and ``z`` columns, which are drawn as
  heatmaps. These are averaged over all runs, so you get one video per experiment.

See :ref:`plugins/proc/imagize/req` for the exact requirements.

Step 2: Say What To Draw
========================

Add the directory to the ``imagize`` section. The options are the same as for the
graph type in :ref:`plugins/prod/graphs`:

.. code-block:: yaml
   :caption: config/graphs.yaml

   imagize:
     - src: output/networks
       type: network
       title: Receiver network

Step 3: Run It
==============

.. code-block:: bash

   SAMPLE=$HOME/research/sierra-sample-project

   sierra \
     --sierra-root=$HOME/research/exp \
     --project=projects.sample_yamlsim \
     --engine=plugins.yamlsim \
     --yamlsim-path=$SAMPLE/plugins/yamlsim/yamlsim.py \
     --expdef=expdef.yaml \
     --expdef-template=$SAMPLE/exp/yamlsim/template.yaml \
     --n-runs=1 \
     --controller=classifier.single \
     --scenario=clear \
     --batch-criteria noise_floor.0.8.C2 \
     --storage storage.graphml \
     --proc proc.imagize \
     --imagize-no-stats \
     --prod prod.render \
     --project-rendering

- ``--storage`` selects how to read the files. For ``.csv`` files leave it out, and
  also leave out ``--imagize-no-stats``, because heatmaps are made from averages.

- ``proc.imagize`` makes the images in stage 3, and ``prod.render`` makes the videos
  in stage 4.

- ``--project-rendering`` says to use the images from ``proc.imagize``, instead of
  ones recorded by the engine.

The images are in ``imagize/``, and the videos in ``videos/``:

.. video:: figures/network.mp4
   :autoplay:
   :loop:
   :nocontrols:
   :width: 50%

Keeping It Fast
===============

Drawing images takes much longer than any other part of stages 3 and 4 (see
:ref:`arch/adr/0027`), so:

- Use :ref:`--exp-range<src/reference/cli:sierra---exp-range>` to only process some
  experiments.

- Process everything else first with the default ``--proc`` and ``--prod``, and then
  run ``--pipeline 3 4`` again for the videos.
