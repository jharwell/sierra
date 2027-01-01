#
# Copyright 2025 John Harwell, All rights reserved.
#
# SPDX-License-Identifier: MIT
#
"""
Stage5 plugin to compare graphs across {controllers, scenarios, criterias}.
"""

# Core packages
import logging
import argparse

# 3rd party packages

# Project packages
from sierra.core import types
from sierra.core.graphs import gconfig
from sierra.plugins.compare.graphs import inter_controller as intercc
from sierra.plugins.compare.graphs import inter_scenario as intersc

_logger = logging.getLogger(__name__)


def proc_exps(
    main_config: types.YAMLDict,
    cmdopts: types.Cmdopts,
    cli_args: argparse.Namespace,
) -> None:
    assert (
        cmdopts["bc_cardinality"] <= 2
    ), "This plugin only supports batch criteria with cardinality <=2, have {}".format(
        cmdopts["bc_cardinality"]
    )

    graphs_config = gconfig.load(cmdopts)

    if cmdopts["across"] == "controllers":
        _run_cc(main_config, cmdopts, cli_args, graphs_config)
    elif cmdopts["across"] == "scenarios":
        _run_sc(main_config, cmdopts, cli_args, graphs_config)
    elif cmdopts["across"] == "criterias":
        raise RuntimeError("Inter-criteria comparison not implemented yet!")


def _targets(graphs_config: types.YAMLDict, name: str) -> list[types.YAMLDict]:
    """Fetch one comparison section, treating absence as "nothing to do"."""
    section = gconfig.section(graphs_config, name)

    return list(section) if section is not None else []


def _run_cc(
    main_config: types.YAMLDict,
    cmdopts: types.Cmdopts,
    cli_args: argparse.Namespace,
    graphs_config: types.YAMLDict,
) -> None:
    controllers = cmdopts["things"].split(",")

    _logger.info("Inter-batch controller comparison of %s...", controllers)

    if cmdopts["bc_cardinality"] == 1:
        univar = intercc.UnivarInterControllerComparator(
            controllers,
            cmdopts,
            cli_args,
            main_config,
        )

        univar(target_graphs=_targets(graphs_config, "inter-controller"))
    elif cmdopts["bc_cardinality"] == 2:
        bivar = intercc.BivarInterControllerComparator(
            controllers,
            cmdopts,
            cli_args,
            main_config,
        )
        bivar(target_graphs=_targets(graphs_config, "inter-controller"))

    _logger.info("Inter-batch controller comparison complete")


def _run_sc(
    main_config: types.YAMLDict,
    cmdopts: types.Cmdopts,
    cli_args: argparse.Namespace,
    graphs_config: types.YAMLDict,
) -> None:
    scenarios = cmdopts["things"].split(",")

    # Use nice scenario names on graph legends if configured
    _targets(graphs_config, "inter-scenario")

    controller = cmdopts["controller"]

    _logger.info("Inter-batch comparison of %s across %s...", controller, scenarios)

    assert (
        cmdopts["bc_cardinality"] == 1
    ), "inter-scenario controller comparison only valid for univariate batch criteria"

    comparator = intersc.UnivarInterScenarioComparator(
        controller,
        scenarios,
        cmdopts,
        cli_args,
        main_config,
    )

    comparator(target_graphs=_targets(graphs_config, "inter-scenario"))

    _logger.info(
        "Inter-batch  comparison of %s across %s complete",
        controller,
        scenarios,
    )
