..
   Copyright 2026 John Harwell, All rights reserved.

   SPDX-License-Identifier:  MIT

.. _tutorials/project/hooks:

=========================
Change How SIERRA Works
=========================

Most things a :term:`Project` needs can be done with its configuration files. This
page is for when they can't.

First, check whether you need a hook at all:

.. list-table::
   :header-rows: 1
   :widths: 55 45

   * - I want to...
     - Do this

   * - Calculate something SIERRA doesn't from my output
     - Write a :ref:`--proc plugin <tutorials/plugins/proc>`

   * - Generate something other than graphs, such as tables
     - Write a :ref:`--prod plugin <tutorials/plugins/prod>`

   * - Compare results in a different way
     - Write a :ref:`--compare plugin <tutorials/plugins/compare>`

   * - Use a different kind of graph
     - Write a :ref:`--prod plugin <tutorials/plugins/prod>`

   * - Run a different version of a built-in plugin
     - Copy it, give it a new name, and select it on the cmdline

   * - Share graph definitions between projects
     - `Share Configuration Between Projects`_

   * - Generate or change configuration with code
     - `Share Configuration Between Projects`_

   * - Add something to all my batch criteria
     - `Extend All Batch Criteria`_

A *hook* is a file in your project which SIERRA uses instead of one of its own. It
applies whenever the project is used, without any cmdline arguments.

.. WARNING:: Only the hooks on this page are supported. Replacing other parts of
             SIERRA in the same way might work, but can break in any release.

.. _tutorials/project/hooks/yaml:

Share Configuration Between Projects
====================================

SIERRA uses the ``load_config()`` function to find out which graphs to generate. If
your project has a ``pipeline/yaml.py``, the version in there is used instead. This
one adds the graphs in ``projects/shared/graphs.yaml`` to the project's own:

.. code-block:: python
   :caption: pipeline/yaml.py

   import pathlib
   import typing as tp

   from sierra.core import config, types
   from sierra.core.pipeline import yaml

   SHARED = pathlib.Path(__file__).parents[2] / "shared"


   def load_config(cmdopts: types.Cmdopts, name: str) -> tp.Optional[types.YAMLDict]:
       loaded = yaml.load_config(cmdopts, name)

       if name == config.PROJECT_YAML.graphs:
           shared = yaml.load_config({**cmdopts, "project_config_root": str(SHARED)}, name)
           for section, categories in (shared or {}).items():
               loaded[section] = {**categories, **loaded.get(section, {})}

       return loaded

For example, with this file, every project with the hook can use the ``HG_error``
category in its ``controllers.yaml``:

.. code-block:: yaml
   :caption: ../shared/graphs.yaml

   intra-exp:
     HG_error:
       - src: tracking
         dest: error-dist
         type: histogram
         cols: [error]

- Call SIERRA's version first, and change what it returns. If you don't, your
  project's own files are ignored.

- The function is called for each file, so check ``name``.

- If a category is defined in both places, this uses the one from the project.

- ``inter-controller`` and ``inter-scenario`` are lists of graphs without
  categories, so combining those needs ``shared + own`` instead.

- The result is checked in the same way as a normal ``graphs.yaml``, so mistakes are
  still reported.

Only stages 3-5 use this hook, and only for ``graphs.yaml``, and for the lists of
graphs in ``controllers.yaml``. The changes to the template in
``controllers.yaml``, the ``imagize`` section of ``graphs.yaml``, and the other files
are always read directly.

.. _tutorials/project/hooks/bc:

Extend All Batch Criteria
=========================

To add methods or attributes to all :term:`Batch Criteria` in your project, make them
inherit from a class of your own, which inherits from
:class:`~sierra.core.variables.batch_criteria.UnivarBatchCriteria`. This doesn't need
a hook.

However, SIERRA itself always works with a single
:class:`~sierra.core.variables.batch_criteria.XVarBatchCriteria`, which contains all
of the criteria on the cmdline, even if there is only one. This is what plugins and
models get as ``criteria``. To change it, create ``variables/batch_criteria.py``:

.. code-block:: python
   :caption: variables/batch_criteria.py

   from sierra.core.variables import batch_criteria
   from sierra.core.variables.batch_criteria import factory


   class XVarBatchCriteria(batch_criteria.XVarBatchCriteria):
       def n_runs_total(self, n_runs: int) -> int:
           return self.n_exp() * n_runs

The class must have this name, and ``factory`` must be imported, because SIERRA uses
both from this file instead of its own. If you replace existing methods, call the
original with ``super()``.

Checking That a Hook Is Used
============================

Run with ``--log-level=TRACE``, and look for messages about the module you are
replacing. They say where SIERRA looked for it, and which one it used.
