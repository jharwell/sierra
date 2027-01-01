#
# Copyright 2025 John Harwell, All rights reserved.
#
# SPDX-License-Identifier: MIT
#
"""
Bridge/glue interfaces/bindings for :term:`Batch Criteria` which can be graphed.
"""

# Core packages
import pathlib
import typing as tp
import dataclasses

# 3rd party packages

# Project packages
from sierra.core import types


@dataclasses.dataclass
class GraphInfo:
    """Container of info for generating graphs from batch criteria.

    Attributes:
        cmdopts: Dictionary of parsed command line options. Most batch
                 criteria will not need this to compute things, BUT it is
                 available.

        batch_output_root: Root directory for all experimental output in the
                           batch. Needed in calculating graphs for batch
                           criteria when ``--exp-range`` is used.

        legend: The names of experiments as they should appear on graph
                legends, instead of c1-exp{i}.

        xticklabels: Labels for the xticks.

        xticks: The x-axis ticks. Must have one tick per value of the batch
                criteria on the axis, NOT one per experiment in the batch. The
                two are only the same for univariate batch criteria. This also
                applies to ``xticklabels``, ``yticks`` and ``yticklabels``.

        yticklabels: Labels for the yticks.

        yticks: The y-axis ticks.

    """

    cmdopts: types.Cmdopts
    batch_output_root: tp.Optional[pathlib.Path] = None
    legend: tp.Optional[list[str]] = None
    xticklabels: list[str] = dataclasses.field(default_factory=list)
    xticks: list[float] = dataclasses.field(default_factory=list)
    xlabel: str = ""
    yticklabels: list[str] = dataclasses.field(default_factory=list)
    yticks: list[float] = dataclasses.field(default_factory=list)
    ylabel: str = ""


class IGraphable:
    """
    Interface for batch criteria for usage with :ref:`plugins/prod/graphs`.
    """

    def graph_info(
        self,
        cmdopts: types.Cmdopts,
        batch_output_root: tp.Optional[pathlib.Path] = None,
        legend: tp.Optional[list[str]] = None,
    ) -> GraphInfo:
        """
        Generate graph info for generating graphs from :term:`Batch Criteria`.

        Arguments:

           legend: Names of the experiments to generate ticks for, one per value
                   of this criteria. If not `None`, use it instead of this
                   criteria's own ``gen_exp_names()``, which don't exist as
                   directories for bivariate batch criteria. This matters if you
                   need to read the experiment inputs to calculate ticks; e.g.,
                   with ``populations()``.
        """
        raise NotImplementedError


__all__ = ["GraphInfo", "IGraphable"]
