.. _tutorials/project/config:

==========================
Project YAML Configuration
==========================

There are three main configuration files that you may define so that SIERRA
knows how to interact with your project. Some are required, some are
optional. The more of them you define, the more SIERRA will be able to do
automatically for you!

.. toctree::

   main
   controllers

See :ref:`plugins/proc/collate` for `config/collate.yaml`.

.. NOTE:: There is not currently a ``scenarios.yaml`` complement to the
          ``controllers.yaml``. This is by design: scenarios usually need more
          complex changes than suit a declarative format. See
          :ref:`arch/adr/0021`.

