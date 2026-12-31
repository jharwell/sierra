.. SPDX-License-Identifier:  MIT

.. _arch/adr/0008:

=====================================================
0008: Preserve the directory structure of run outputs
=====================================================

:Status: Accepted
:Date: 2025-06-02

Context
=======

Each experimental run writes its outputs in whatever structure the project or
engine likes. It can be flat or deeply nested.

Decision
========

Stages 3 and 4 keep that structure in what they generate. This is what people
expect, and makes it easy to use SIERRA's outputs in existing scripts with few
changes.

Rejected alternatives
=====================

**Flatten the paths, with - in place of /**
  How collation worked until June 2025. It isn't what people would expect.

  *Revisit if:* Nothing foreseen.

Consequences
============

Files with the same name can exist in different directories, so configuration
has to refer to a file by its path. See :ref:`arch/adr/0013`.
