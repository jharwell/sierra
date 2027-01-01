#
# Copyright 2026 John Harwell, All rights reserved.
#
# SPDX-License-Identifier: MIT
#

# Core packages
import pathlib

# Project packages
from sierra.core.vector import Vector3D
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
