.. _plugins/engine/ros1gazebo:

==================
ROS1+Gazebo Engine
==================

`ROS1 <https://ros.org>`_ + `Gazebo <https://github.com/gazebosim/gz-sim>`_.

This engine can be selected via ``--engine=engine.ros1gazebo``.

This is the engine on which SIERRA will run experiments using the
:term:`Gazebo` simulator and :term:`ROS1`. It cannot be used to run
experiments on real robots. To use this engine, you must setup the
:ref:`SIERRA ROSBridge <packages/rosbridge>`.

Worlds within ROS1+Gazebo are infinite from the perspective of physics engines,
even though a finite area shows up in rendering. So, to place robots randomly in
the arena at the start of simulation across :term:`Experimental Runs
<Experimental Run>` (if you want to do that) "dimensions" for a given world must
be specified as part of the ``--scenario`` argument. If you don't specify
dimensions as part of the ``--scenario`` argument, then you need to supply a
list of valid robot positions via
:ref:`--robot-positions<src/plugins/engine/ros1gazebo/index:sierra---robot-positions>`
which SIERRA will choose from randomly for each robot.

Requirements
============

See :ref:`plugins/engine/ros1`.

.. _plugins/engine/ros1gazebo/packages:

OS Packages
===========

None for the moment, beyond whatever ROS1+Gazebo packages you install.

.. _plugins/engine/ros1gazebo/usage:

Usage
=====

Batch Criteria
--------------

The following batch criteria are defined which can be used with any
ROS1+Gazebo-based :term:`Project`.

.. toctree::
   :maxdepth: 1

   bc/population-size.rst

Cmdline Interface
-----------------

.. sphinx_argparse_cli::
   :module: sierra.plugins.engine.ros1gazebo.cmdline
   :func: sphinx_cmdline_stage1
   :prog: sierra


Environment Variables
=====================

This engine ignores :envvar:`SIERRA_ARCH`.

This engine sets :envvar:`PYTHONPATH` so that ``roscore`` can run properly in
HPC environments.

Execution Environments
======================

This engine supports:

- :ref:`plugins/execenv/hpc/local`
- :ref:`plugins/execenv/hpc/adhoc`
- :ref:`plugins/execenv/hpc/slurm`
- :ref:`plugins/execenv/hpc/pbs`

Others may work but are untested.


Random Seeding For Reproducibility
==================================

ROS1+Gazebo do not provide a random number generator manager, but SIERRA
provides random seeds to each :term:`Experimental Run` which :term:`Project`
code should use to manage random number generation, if needed, to maximize
reproducability.  By default SIERRA does not overwrite its generated random
seeds for each experiment once generated; you can override with
:ref:`--no-preserve-seeds<src/reference/cli:sierra---preserve-seeds>`.

The ``population_size`` batch criteria places robots randomly, but always in the same
positions for the same ``--scenario`` and ``--batch-criteria``. So they don't change if
you run stage 1 again, and are the same for all controllers. All runs in an experiment
start from the same positions. Pass ``--no-preserve-seeds`` to get different ones.

No two robots start at the same X,Y, unless there are more robots than positions in the
arena, which are 1 apart. SIERRA warns about that. If you pass ``--robot-positions``, make
sure that it has at least as many as there are robots.
