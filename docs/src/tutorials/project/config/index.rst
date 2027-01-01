.. _tutorials/project/config:

==========================
Project YAML Configuration
==========================

These files, in the ``config/`` directory of your project, tell SIERRA how to work
with it. Only ``main.yaml`` is required. The more of them you define, the more SIERRA
can do for you.

.. toctree::

   main
   controllers

The other files belong to plugins, and are documented there:

- ``graphs.yaml``: :ref:`plugins/prod/graphs`, :ref:`plugins/compare/graphs`, and
  :ref:`plugins/proc/imagize`.

- ``collate.yaml``: :ref:`plugins/proc/collate`.

- ``models.yaml``: :ref:`plugins/proc/modelrunner`.

.. NOTE:: There is not currently a ``scenarios.yaml`` complement to the
          ``controllers.yaml``. This is by design: scenarios usually need more
          complex changes than suit a declarative format. See
          :ref:`arch/adr/0021`.

