#
# Copyright 2026 John Harwell, All rights reserved.
#
# SPDX-License-Identifier: MIT
#
"""Tests that the graph configuration shown in the docs is actually accepted."""

# Core packages
import pathlib

# 3rd party packages
import pytest
import yaml

# Project packages
from sierra.core.graphs import gconfig, schema

# Importing these registers their sections with gconfig
import sierra.plugins.prod.graphs  # noqa: F401
import sierra.plugins.compare.graphs  # noqa: F401

_DOCS = pathlib.Path(__file__).parents[2] / "docs/src/plugins"

# The only graph types which can't be used for intra-experiment graphs.
_INTER_ONLY = ["summary_line"]


@pytest.mark.parametrize("graph_type", sorted(schema.BY_TYPE))
def test_prod_graph_example_is_valid(graph_type):
    config = yaml.safe_load((_DOCS / f"prod/{graph_type}.yaml").read_text())
    section = "inter-exp" if graph_type in _INTER_ONLY else "intra-exp"
    validated = gconfig.validate({section: config})

    graphs = [g for graphs in validated[section].values() for g in graphs]
    assert [g["type"] for g in graphs] == [graph_type]


def test_compare_graph_example_is_valid():
    config = yaml.safe_load((_DOCS / "compare/cc_and_sc.yaml").read_text())
    gconfig.validate(config)
    gconfig.validate({"inter-scenario": config["inter-controller"]})
