#
# Copyright 2026 John Harwell, All rights reserved.
#
# SPDX-License-Identifier: MIT
#

# Core packages
import logging
import pathlib
import re

# 3rd party packages
import pytest

# Project packages
from sierra.core import utils
from sierra.core.vector import Vector3D
from sierra.plugins.engine.ros1gazebo.variables import population_size
from sierra.plugins.engine.ros1gazebo.variables.population_size import PopulationSize


def test_n_agents_is_population_size():
    robot = {"prefix": "tb3_", "model": "turtlebot3"}
    sizes = [1, 2, 4, 8]
    criteria = PopulationSize(
        "population_size.Log8",
        {"ros": {"robots": {"turtlebot3": robot}}},
        pathlib.Path("/tmp"),
        "turtlebot3",
        sizes,
        [Vector3D(i, 0, 0) for i in range(8)],
    )
    criteria.gen_element_addlist()
    assert [criteria.n_agents(i) for i in range(len(sizes))] == sizes


@pytest.fixture
def starts(monkeypatch):
    """Generate the commands which spawn robots in their starting positions."""

    def _starts(
        bc="population_size.Log8", scenario="s1", arena=(1000, 1000, 1000), **cmdopts
    ):
        monkeypatch.setattr(
            utils,
            "gen_scenario_spec",
            lambda *_, **__: dict(zip(("arena_x", "arena_y", "arena_z"), arena)),
        )
        cmdopts = {
            "robot": "turtlebot3",
            "robot_positions": [],
            "scenario": scenario,
            "preserve_seeds": True,
            **cmdopts,
        }
        robot = {"prefix": "tb3_", "model": "turtlebot3"}
        criteria = population_size.factory(
            bc, {"ros": {"robots": {"turtlebot3": robot}}}, cmdopts, pathlib.Path("/tmp")
        )
        return [
            add.attr["args"]
            for exp in criteria.gen_element_addlist()
            for add in exp
            if "args" in add.attr
        ]

    return _starts


def test_robots_start_in_same_positions_each_time(starts):
    assert len(starts()) == 1 + 2 + 4 + 8
    assert starts() == starts()
    assert starts(controller="c1") == starts(controller="c2")


def test_robots_start_in_different_positions_for_different_batches(starts):
    assert starts() != starts(scenario="s2")
    assert starts() != starts(bc="population_size.Linear8.C4")


def test_robots_start_in_new_positions_without_preserve_seeds(starts):
    assert starts(preserve_seeds=False) != starts(preserve_seeds=False)


def test_choice_from_robot_positions_is_same_each_time(starts):
    positions = [f"{i},{i},0" for i in range(1000)]
    assert starts(robot_positions=positions) == starts(robot_positions=positions)


def _xy(starts):
    return [re.search(r"-x (\S+) -y (\S+)", s).groups() for s in starts]


@pytest.mark.parametrize("scenario", [f"s{i}" for i in range(20)])
def test_no_two_robots_start_in_same_place(starts, scenario):
    # Exactly enough space for the 8 robots in the largest experiment
    cmds = starts(bc="population_size.Linear8.C1", scenario=scenario, arena=(4, 2, 2))
    assert len(cmds) == 8
    assert len(set(_xy(cmds))) == 8


def test_warn_if_robots_do_not_fit(starts, caplog):
    with caplog.at_level(logging.WARNING):
        cmds = starts(bc="population_size.Linear8.C1", arena=(2, 2, 2))
    assert len(cmds) == 8
    assert len(set(_xy(cmds))) == 4
    assert "# possible positions < # robots: 4 < 8" in caplog.text
