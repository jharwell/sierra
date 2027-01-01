..
   Copyright 2026 John Harwell, All rights reserved.

   SPDX-License-Identifier:  MIT

.. _tutorials/project/first-project:

========================
Build Your First Project
========================

In this tutorial you will build a small :term:`Project` from nothing, run it, and
get a graph out of it. The simulator takes a ``.json`` file, and runs in under a
second.

What you will build is part of ``projects/sample_jsonsim`` in the :xref:`sample
project repo <SIERRA_SAMPLE_PROJECT>`, so you can look there if you get
stuck. :ref:`tutorials/project/project` describes everything which can go in a
project; this page only uses the minimum.

What We Are Simulating
======================

A sensor measures a signal, but its readings are noisy. A *filter* tries to
recover the signal from the readings. We want to know: **how much error does a
filter have, as the sensor gets noisier?**

In SIERRA's terms (see :ref:`concepts/exp-design`):

.. list-table::
   :header-rows: 1
   :widths: 25 35 40

   * - SIERRA
     - What it is
     - Here

   * - ``--controller``
     - The thing you are testing
     - The filter: ``filter.raw`` (no filtering), ``filter.average``, or
       ``filter.lowpass``

   * - ``--scenario``
     - The conditions you are testing it in
     - The signal: ``steady`` (constant) or ``moving`` (a sine wave)

   * - ``--batch-criteria``
     - What changes between experiments
     - How noisy the sensor is

   * - ``--expdef-template``
     - The input file SIERRA starts from
     - ``exp/jsonsim/template.json``

Setup
=====

#. Install SIERRA by following :ref:`getting-started/installation`, and the OS
   packages needed for :ref:`plugins/prod/graphs`.

#. Clone the sample project repo, for its simulator and :term:`Engine` plugin:

   .. code-block:: bash

      mkdir -p $HOME/research && cd $HOME/research
      git clone https://github.com/jharwell/sierra-sample-project.git

#. Create a directory for your project, and tell SIERRA where to look for
   plugins:

   .. code-block:: bash

      mkdir -p $HOME/research/mycode/projects/filters
      cd $HOME/research/mycode/projects/filters
      mkdir config generators variables

      export SIERRA_PLUGIN_PATH=$HOME/research/mycode:$HOME/research/sierra-sample-project

   All files you create below are relative to ``projects/filters``.

The input file is what ties everything together, so take a look at it before
starting. Everything your project does in stage 1 is changing values in this
file:

.. code-block:: json
   :caption: exp/jsonsim/template.json

   {
       "exp_setup": {
           "length": -1,
           "n_datapoints": -1
       },
       "signal": {
           "freq": 0.0
       },
       "sensors": {
           "noise": 0.2,
           "outlier_rate": 0.0,
           "outlier_size": 3.0
       },
       "filter": {
           "type": "raw",
           "window": 1,
           "gain": 1.0
       },
       "seed": -1,
       "output_root": "set by SIERRA"
   }

Step 1: Make It a Plugin
========================

SIERRA only recognizes a directory as a project if it has an empty marker file,
and an ``__init__.py`` which says what kind of plugin it is:

.. code-block:: bash

   touch .sierraplugin

.. code-block:: python
   :caption: __init__.py

   def sierra_plugin_type() -> str:
       return "project"

Step 2: Say Where the Output Goes
=================================

The simulator writes its output to a directory called ``output`` for each
run. SIERRA needs to know that:

.. code-block:: yaml
   :caption: config/main.yaml

   sierra:
     run:
       output_leaf: 'output'

See :ref:`tutorials/project/config/main` for everything else which can go in this
file.

Step 3: Define the Cmdline
==========================

All projects must define ``--controller`` and ``--scenario``, because only the
project knows what values are valid:

.. code-block:: python
   :caption: cmdline.py

   """Cmdline arguments every project must define."""

   import argparse

   from sierra.core import types
   from sierra.plugins import PluginCmdline


   def build(parents: list[argparse.ArgumentParser], stages: list[int]) -> PluginCmdline:
       cmdline = PluginCmdline(parents, stages)
       cmdline.multistage.add_argument(
           "--scenario",
           choices=["steady", "moving"],
           help="Whether the signal being measured is constant or changes over time."
           + cmdline.stage_usage_doc([1, 2, 3, 4, 5]),
       )
       cmdline.multistage.add_argument(
           "--controller",
           choices=["filter.raw", "filter.average", "filter.lowpass"],
           help="The filter to run." + cmdline.stage_usage_doc([1, 2, 3, 4, 5]),
       )
       return cmdline


   def to_cmdopts(args: argparse.Namespace) -> types.Cmdopts:
       return {"scenario": args.scenario, "controller": args.controller}

Step 4: Define the Controllers
==============================

Each filter needs a different ``filter`` section in the input file. For simple
changes like this you don't need any code:

.. code-block:: yaml
   :caption: config/controllers.yaml

   filter:
     controllers:
       - name: raw
         json:
           attr_change:
             - ["$.filter", "type", "raw"]
         graphs: &all_graphs
           - SM_error

       - name: average
         json:
           attr_change:
             - ["$.filter", "type", "average"]
             - ["$.filter", "window", "8"]
         graphs: *all_graphs

       - name: lowpass
         json:
           attr_change:
             - ["$.filter", "type", "lowpass"]
             - ["$.filter", "gain", "0.2"]
         graphs: *all_graphs

``--controller=filter.lowpass`` selects the ``lowpass`` entry under
``filter``. Each change is ``[path, name, value]``, where the path is JSONPath
because the input file is ``.json``. We will define the ``SM_error`` graph in
step 8. See :ref:`tutorials/project/config/controllers` for more.

Step 5: Define the Scenarios
============================

Scenarios often need more complicated changes, so they are defined in code (see
:ref:`arch/adr/0021`). ``to_generator_name()`` returns the name of the function
in this file to call for a scenario; here, the two have the same name.

.. code-block:: python
   :caption: generators/scenario.py

   """Changes to the experiment template which depend on ``--scenario``.

   SIERRA passes ``spec`` and ``controller`` by keyword, so those parameter names
   matter.
   """

   import pathlib
   import typing as tp

   from sierra.core import types
   from sierra.core.experiment import definition
   from sierra.core.experiment import spec as expspec
   from plugins.jsonsim.generators import engine


   def to_dict(scenario: str) -> dict[str, tp.Any]:
       # The sizes are 0 because this simulator has no arena.
       return {"arena_x": 0, "arena_y": 0, "arena_z": 0, "scenario_tag": scenario}


   def to_generator_name(scenario: str) -> str:
       return scenario


   def steady(
       spec: expspec.ExperimentSpec,
       controller: str,
       cmdopts: types.Cmdopts,
       expdef_template_fpath: pathlib.Path,
   ) -> definition.BaseExpDef:
       exp_def = engine.for_all_exp(spec, controller, cmdopts, expdef_template_fpath)
       exp_def.attr_change("$.signal", "freq", 0.0)
       return exp_def


   def moving(
       spec: expspec.ExperimentSpec,
       controller: str,
       cmdopts: types.Cmdopts,
       expdef_template_fpath: pathlib.Path,
   ) -> definition.BaseExpDef:
       exp_def = engine.for_all_exp(spec, controller, cmdopts, expdef_template_fpath)
       exp_def.attr_change("$.signal", "freq", 0.02)
       return exp_def

Always call the engine's ``for_all_exp()`` first, because it reads the template
and applies the changes which the engine needs.

Step 6: Give Each Run Its Own Seed
==================================

SIERRA runs each experiment several times, and gives each run a different random
seed. Only you know where the seed goes in your input file:

.. code-block:: python
   :caption: generators/experiment.py

   import pathlib

   from sierra.core import types
   from sierra.core.experiment import definition
   from plugins.jsonsim.generators import engine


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

.. IMPORTANT:: If you forget this, nothing fails, but all runs are identical. If
               your graphs have no error bars, or they have zero width, check
               this first. The ARGoS and ROS1 engines set the seed for you.

Step 7: Define What Changes Between Experiments
===============================================

This is the :term:`Batch Criteria`. ``--batch-criteria noise_level.0.8.C5``
means: use ``variables/noise_level.py``, and pass it the whole string. We will
make ours create 5 experiments with noise from 0.0 to 0.8:

.. code-block:: python
   :caption: variables/noise_level.py

   """Batch criteria which varies how noisy the sensor is.

   ``noise_level.0.8.C5`` gives 5 experiments with noise from 0.0 to 0.8.
   """

   import pathlib
   import typing as tp

   import sierra.core.variables.batch_criteria as bc
   from sierra.core import types
   from sierra.core.experiment import definition
   from sierra.core.graphs import bcbridge
   from sierra.core.variables import builtin


   class NoiseLevel(bc.UnivarBatchCriteria, bcbridge.IGraphable):
       def __init__(
           self,
           cli_arg: str,
           main_config: types.YAMLDict,
           batch_input_root: pathlib.Path,
           levels: list[float],
       ) -> None:
           super().__init__(cli_arg, main_config, batch_input_root)
           self.levels = levels

       def gen_attr_changelist(self) -> list[definition.AttrChangeSet]:
           # One set of changes per experiment
           return [
               definition.AttrChangeSet(definition.AttrChange("$.sensors", "noise", level))
               for level in self.levels
           ]

       def graph_info(
           self,
           cmdopts: types.Cmdopts,
           batch_output_root: tp.Optional[pathlib.Path] = None,
           legend: tp.Optional[list[str]] = None,
       ) -> bcbridge.GraphInfo:
           info = bcbridge.GraphInfo(
               cmdopts, batch_output_root, legend if legend else self.gen_exp_names()
           )
           info.xticks = self.levels
           info.xticklabels = [f"{level:.1f}" for level in self.levels]
           info.xlabel = "Sensor noise (std. deviation)"
           return info


   def factory(
       cli_arg: str,
       main_config: types.YAMLDict,
       cmdopts: types.Cmdopts,
       batch_input_root: pathlib.Path,
       **kwargs,
   ) -> NoiseLevel:
       # 'noise_level.0.8.C5' -> '0.8.C5'. SIERRA separates the parts of a criteria
       # with '.', so the range is given in tenths.
       spec = cli_arg.split(".", maxsplit=1)[1]
       levels = [round(float(v), 3) for v in builtin.linspace_parse(spec, 0.1)]
       return NoiseLevel(cli_arg, main_config, batch_input_root, levels)

- ``gen_attr_changelist()`` returns one set of changes per experiment.

- ``graph_info()`` says how to label the X axis of graphs.

- ``factory()`` creates the object from the cmdline string.

See :ref:`tutorials/project/new-bc` for more.

Step 8: Define a Graph
======================

The simulator writes one file per run, ``tracking.csv``. Its ``rms_error`` column
is the error so far, so the last row is the error for the whole run. This plots
that value for each experiment:

.. code-block:: yaml
   :caption: config/graphs.yaml

   inter-exp:
     SM_error:
       - src: tracking
         dest: final-error
         type: summary_line
         col: rms_error
         title: RMS error at the end of each run
         ylabel: RMS error

Step 9: Run It
==============

You should now have::

  filters/
  ├── .sierraplugin
  ├── __init__.py
  ├── cmdline.py
  ├── config/
  │   ├── controllers.yaml
  │   ├── graphs.yaml
  │   └── main.yaml
  ├── generators/
  │   ├── experiment.py
  │   └── scenario.py
  └── variables/
      └── noise_level.py

Most arguments stay the same from now on, so put them in a variable:

.. code-block:: bash

   SAMPLE=$HOME/research/sierra-sample-project
   ARGS=(
     --sierra-root=$HOME/research/exp
     --project=projects.filters
     --engine=plugins.jsonsim
     --jsonsim-path=$SAMPLE/plugins/jsonsim/jsonsim.py
     --expdef=expdef.json
     --expdef-template=$SAMPLE/exp/jsonsim/template.json
     --exp-setup=exp_setup.T50
     --n-runs=8
     --spread=2sd
   )

First, only generate the inputs, and check that they are what you expect:

.. code-block:: bash

   sierra "${ARGS[@]}" \
     --controller=filter.lowpass \
     --scenario=steady \
     --batch-criteria noise_level.0.8.C5 \
     --pipeline 1

   cd $HOME/research/exp/projects.filters/filter.lowpass/steady/template-noise_level.0.8.C5
   cat exp-inputs/c1-exp1/template_run0.json

``c1-exp1`` is the second experiment, so ``noise`` should be 0.2, ``type`` should
be ``lowpass``, and ``seed`` should be different in ``template_run1.json``. Then
run the rest of the pipeline: run the experiments, process the results, and
generate graphs.

.. code-block:: bash

   sierra "${ARGS[@]}" \
     --controller=filter.lowpass \
     --scenario=steady \
     --batch-criteria noise_level.0.8.C5 \
     --pipeline 2 3 4

The result is ``graphs/inter-exp/SM-final-error.png``:

.. figure:: figures/first-final-error.png
   :width: 50%

   The error of the low-pass filter grows with the noise, but stays well below
   the noise itself.

.. TIP:: Stages 1 and 2 refuse to overwrite existing experiments. If you change
         your project and want to start again, pass
         :ref:`--exp-overwrite<src/reference/cli:sierra---exp-overwrite>`. If you
         only changed ``graphs.yaml``, run ``--pipeline 3 4``, which is always
         safe to repeat.

Next Steps
==========

- :ref:`tutorials/project/graphs`

- :ref:`tutorials/project/comparing`, to see whether the low-pass filter is
  better than the others.

- :ref:`tutorials/plugins/engine`, to use your own simulator.
