#
# Copyright 2027 John Harwell, All rights reserved.
#
# SPDX-License-Identifier: MIT
#
"""Tests for the graph info of ARGoS batch criteria."""

# 3rd party packages
import pytest

# Project packages
from sierra.plugins.engine.argos.variables.population_constant_density import (
    PopulationConstantDensity,
)


@pytest.mark.parametrize(
    "log,enumerated,expected",
    [(False, False, [4.0, 16.0]), (True, False, [2, 4]), (False, True, [0, 1])],
)
def test_constant_density_ticks(monkeypatch, log, enumerated, expected):
    criteria = object.__new__(PopulationConstantDensity)
    monkeypatch.setattr(criteria, "populations", lambda *_: [4, 16], raising=False)
    monkeypatch.setattr(
        criteria, "gen_exp_names", lambda: ["c1-exp0", "c1-exp1"], raising=False
    )
    cmdopts = {"plot_log_xscale": log, "plot_enumerated_xscale": enumerated}

    # SIERRA passes legend by keyword
    info = criteria.graph_info(cmdopts, legend=None, batch_output_root=None)
    assert info.xticks == expected
    assert info.xticklabels == ["4", "16"]
