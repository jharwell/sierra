..
   Copyright 2026 John Harwell, All rights reserved.

   SPDX-License-Identifier:  MIT

.. _tutorials/project/generators:

===============================
Change the Input File With Code
===============================

SIERRA creates the input file of each run by changing the
:ref:`--expdef-template<src/reference/cli:sierra---expdef-template>`. There are several
places to define changes. Which one to use depends on what the change depends on:

.. list-table::
   :header-rows: 1
   :widths: 40 60

   * - The change depends on...
     - Define it in

   * - ``--controller``, and only sets fixed values
     - ``config/controllers.yaml``; see :ref:`tutorials/project/config/controllers`

   * - ``--batch-criteria``
     - ``variables/``; see :ref:`tutorials/project/new-bc`

   * - ``--scenario``
     - ``generators/scenario.py``; see `Change Something For Each Scenario`_

   * - The run, such as a random seed or output path
     - ``generators/experiment.py``; see `Change Something For Each Run`_

   * - Nothing, i.e., it is always the same
     - The template itself

In code, changes are made by calling methods of the experiment definition: ``attr_change()``,
``attr_add()``, ``element_change()``, ``element_add()``, and ``element_remove()``. See
:class:`~sierra.core.experiment.definition.BaseExpDef` for all of them. How to write paths
depends on the format of the template; see :ref:`plugins/expdef`.

.. _tutorials/project/generators/scenario:

Change Something For Each Scenario
==================================

All projects need a ``generators/scenario.py`` which defines what ``--scenario`` means. This
one is for scenarios which include the size of the arena, such as ``LowBlockCount.10x10x2``:

.. code-block:: python
   :caption: generators/scenario.py

   import pathlib
   import typing as tp

   from sierra.core import types
   from sierra.core.experiment import definition
   from sierra.core.experiment import spec as expspec
   from plugins.myengine.generators import engine


   def to_dict(scenario: str) -> dict[str, tp.Any]:
       name, dims = scenario.split(".")
       x, y, z = dims.split("x")
       return {
           "arena_x": int(x),
           "arena_y": int(y),
           "arena_z": int(z),
           "scenario_tag": name,
       }


   def to_generator_name(scenario: str) -> str:
       return {"LowBlockCount": "low_block_count"}[scenario.split(".")[0]]


   def low_block_count(
       spec: expspec.ExperimentSpec,
       controller: str,
       cmdopts: types.Cmdopts,
       expdef_template_fpath: pathlib.Path,
   ) -> definition.BaseExpDef:
       exp_def = engine.for_all_exp(spec, controller, cmdopts, expdef_template_fpath)
       exp_def.attr_change("$.blocks", "count", 10)
       exp_def.attr_change("$.arena", "x", spec.arena_dim.xsize())
       return exp_def

- ``to_dict()`` splits ``--scenario`` into its parts. If your scenarios don't have an arena,
  return 0 for the sizes. If the size comes from the batch criteria instead, see
  :ref:`tutorials/project/new-bc/arena-size`.

- ``to_generator_name()`` returns the name of the function in this file to call.

- The generator function makes the changes, and returns the result. It must call the engine's
  ``for_all_exp()`` first, which reads the template. The parameters must have exactly these
  names, because SIERRA passes some of them by keyword.

The generator is called once for each *experiment*, not for each run. ``spec`` says which one
it is; see :class:`~sierra.core.experiment.spec.ExperimentSpec`.

.. IMPORTANT:: This is the equivalent of the ``experiment.for_all_exp()`` for
               :term:`Engines<Engine>`; :term:`Projects<Project>` don't define that hook
               directly (at least not that SIERRA uses). See :ref:`arch/adr/0022` for why.

.. _tutorials/project/generators/exp:

Change Something For Each Run
=============================

The most common reason to do this is the random seed. If your engine doesn't put it into the
input file, and your project doesn't either, then all runs of an experiment are identical:

.. code-block:: python
   :caption: generators/experiment.py

   import pathlib

   from sierra.core import types
   from sierra.core.experiment import definition
   from plugins.myengine.generators import engine


   def for_single_exp_run(
       exp_def: definition.BaseExpDef,
       run_num: int,
       run_output_path: pathlib.Path,
       launch_stem_path: pathlib.Path,
       random_seed: int,
       cmdopts: types.Cmdopts,
   ) -> definition.BaseExpDef:
       exp_def = engine.for_single_exp_run(
           exp_def, run_num, run_output_path, launch_stem_path, random_seed, cmdopts
       )
       exp_def.attr_change("$", "seed", random_seed)
       return exp_def

The arguments are:

- ``exp_def``: The experiment definition, with all other changes already made.

- ``run_num``: The number of the run in the experiment, starting at 0.

- ``run_output_path``: The directory for the output of this run.

- ``launch_stem_path``: The path of the input file for this run, without its extension.

- ``random_seed``: A different value for each run.

- ``cmdopts``: All cmdline arguments, as a dictionary.

You *must* call the engine's ``for_single_exp_run()``, or none of its changes will be
made. This file is optional; without it, only the engine's version is used.
