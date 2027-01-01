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

_CONTROLLERS = ["filter.raw", "filter.lowpass"]
_LEAF = "template-noise_level.0.8.C5"


@pytest.fixture
def select(tmp_path):
    """Run both controllers in both scenarios, then select what to compare."""
    for controller in _CONTROLLERS:
        for scenario in ("steady", "moving"):
            (tmp_path / "proj" / controller / scenario / _LEAF).mkdir(parents=True)

    def _select(scenario):
        comparator = object.__new__(BaseInterControllerComparator)
        comparator.things = _CONTROLLERS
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
