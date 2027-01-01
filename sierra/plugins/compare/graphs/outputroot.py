#
# Copyright 2024 John Harwell, All rights reserved.
#
# SPDX-License-Identifier: MIT
#
"""
Utility module for functionality for managing all the paths used in stage5.
"""
# Core packages
import typing as tp

# 3rd party packages

# Project packages
from sierra.core import batchroot


class PathSet:
    """
    The set of filesystem paths used for one comparison graph during stage 5.

    As with batch experiments, each argument which selects *what* is compared is
    in the path, so that comparisons with different arguments don't overwrite
    each other::

      <sierra_root>/<project>/<controllers>-cc/<scenario>/<template>-<criteria>/
      <sierra_root>/<project>/<scenarios>-sc/<controller>/<template>-<criteria>/

    With two batch criteria there is another level below that for the primary
    axis.

    Attributes:
        root: The path which the other ones are in.

        graph_root: The path where all graphs will be created.

        csv_root: The path where all collated CSVs will be stored.

        model_root: The path where all CSVs resulting from model execution will
                    be stored.
    """

    def __init__(
        self,
        across: str,
        things: list[str],
        batch: batchroot.ExpRoot,
        primary_axis: tp.Optional[int] = None,
    ) -> None:
        """Calculate paths.

        Args:
            across: The value of ``--across``.

            things: The things which are compared.

            batch: Any of the compared batch experiments.

            primary_axis: Index of the batch criteria on the X axis. `None` if
                          there is only one.
        """
        # What is compared, and what is the same for all of them
        if across == "controllers":
            compared, context = "+".join(things) + "-cc", batch.scenario
        else:
            compared, context = "+".join(things) + "-sc", batch.controller

        self.root = (
            batch.sierra_root / batch.project / compared / context
        ) / batch.leaf.to_path()

        if primary_axis is not None:
            self.root /= f"primary-axis-{primary_axis}"

        self.graph_root = self.root / "graphs"
        self.csv_root = self.root / "csvs"
        self.model_root = self.root / "models"


__all__ = ["PathSet"]
