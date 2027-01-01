#
# Copyright 2026 John Harwell, All rights reserved.
#
# SPDX-License-Identifier: MIT
#
"""Tests for selecting and labeling what stage 5 compares."""

# Core packages
import argparse
import types

# 3rd party packages
import pytest

# Project packages
from sierra.plugins.compare.graphs import inter_controller, schema
from sierra.plugins.compare.graphs.inter_controller import (
    BaseInterControllerComparator,
)
from sierra.plugins.compare.graphs.inter_scenario import (
    UnivarInterScenarioComparator,
)

_CONTROLLERS = ["filter.raw", "filter.lowpass"]
_SCENARIOS = ["steady", "moving"]
_BC = ["noise_level.0.8.C5"]
_LEAF = "template-noise_level.0.8.C5"
_OTHER_BC = ["noise_level.0.8.C5", "outlier_rate.0.10.C3"]
_OTHER_LEAF = "template-noise_level.0.8.C5+outlier_rate.0.10.C3"


@pytest.fixture
def select(tmp_path):
    """Run everything with two batch criteria, then select what to compare."""
    for controller in _CONTROLLERS:
        for scenario in _SCENARIOS:
            for leaf in (_LEAF, _OTHER_LEAF):
                (tmp_path / "proj" / controller / scenario / leaf).mkdir(parents=True)

    def _select(scenario, bc=_BC, across="controllers", things=None):
        if across == "controllers":
            comparator = object.__new__(BaseInterControllerComparator)
            comparator.things = things or _CONTROLLERS
        else:
            comparator = object.__new__(UnivarInterScenarioComparator)
            comparator.controller = _CONTROLLERS[0]
            comparator.things = things or _SCENARIOS
        comparator.cli_args = argparse.Namespace(batch_criteria=bc)
        comparator.project_root = tmp_path / "proj"
        comparator.cmdopts = {
            "sierra_root": str(tmp_path),
            "project": "proj",
            "scenario": scenario,
        }
        return tmp_path, comparator.exp_select()

    return _select


def test_each_controller_uses_its_own_data(select):
    root, selected = select("steady")
    assert [r.to_path() for r in selected] == [
        root / "proj" / c / "steady" / _LEAF for c in _CONTROLLERS
    ]


def test_all_scenarios_selected_without_scenario(select):
    _, selected = select(None)
    assert len(selected) == 4


def test_only_batch_criteria_from_cmdline_is_selected(select):
    root, selected = select("steady", bc=_OTHER_BC)
    assert [r.to_path() for r in selected] == [
        root / "proj" / c / "steady" / _OTHER_LEAF for c in _CONTROLLERS
    ]

    # The order matters, as it does for the path of a batch
    assert select("steady", bc=_OTHER_BC[::-1])[1] == []


def test_scenario_comparison_uses_batch_criteria_from_cmdline(select):
    root, selected = select(None, across="scenarios")
    assert [r.to_path() for r in selected] == [
        root / "proj" / _CONTROLLERS[0] / s / _LEAF for s in _SCENARIOS
    ]


@pytest.mark.parametrize("across", ["controllers", "scenarios"])
def test_things_without_results_are_not_selected(select, across):
    assert select(None, across=across, things=["missing"])[1] == []


def test_default_legend_has_one_entry_per_thing():
    cmdopts = argparse.Namespace(graphs_backend="bokeh", things="filter.raw,filter.lowpass")
    assert schema.resolve({}, vars(cmdopts))["legend"] == _CONTROLLERS


@pytest.mark.parametrize(
    "axis,expected",
    [
        (0, [["c1-exp0+c2-exp0", "c1-exp1+c2-exp0"], ["c1-exp0+c2-exp1", "c1-exp1+c2-exp1"]]),
        (1, [["c1-exp0+c2-exp0", "c1-exp0+c2-exp1"], ["c1-exp1+c2-exp0", "c1-exp1+c2-exp1"]]),
    ],
)
def test_2d_batches_are_sliced_along_primary_axis(axis, expected):
    criteria = types.SimpleNamespace(
        criterias=[types.SimpleNamespace(n_exp=lambda: 2)] * 2
    )
    assert inter_controller._slices(criteria, axis) == expected
