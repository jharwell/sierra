#
# Copyright 2025 John Harwell, All rights reserved.
#
# SPDX-License-Identifier: MIT
#
"""Glue for bridging SIERRA <-> prefect for executing local builds."""


# Core packages
import pathlib
import subprocess


# 3rd party packages
import prefect

# Project packages
from sierra.core import utils


@prefect.task(tags=["sierra-exec-jobs-per-node"])
def exec_exp_run(
    cmd: list[str],
    scratch_path: pathlib.Path,
) -> None:
    """Execute the given command.

    Arguments:
        cmd: Command to execute a single :term:`Experimental Run`.

        scratch_path: Where to write stdout/stderr to.
    """
    flow_run_id = prefect.runtime.task_run.id

    with (
        utils.utf8open(str(scratch_path) + f"_{flow_run_id}_stdout", "w") as stdout,
        utils.utf8open(str(scratch_path) + f"_{flow_run_id}_stderr", "w") as stderr,
    ):
        subprocess.run(
            cmd,
            stdout=stdout,
            stderr=stderr,
            shell=True,
            check=True,
        )


@prefect.flow
def sierra(
    cmdfile: pathlib.Path,
    scratch_root: pathlib.Path,
) -> None:
    """Generate commands, execute the simulation, and package the data.

    Arguments:
        cmdfile: Path to the file containing the commands to run, one per line.
                 Blank lines are skipped.

        scratch_root: Path to the scratch directory for the :term:`Experiment`.
    """
    commands = []
    scratch_stdouts = []
    with utils.utf8open(cmdfile) as f:
        for i, line in enumerate(f):
            if cmd := line.strip():
                commands.append(cmd)
                scratch_stdouts.append(scratch_root / f"_run{i}")

    sim_results = exec_exp_run.map(commands, scratch_stdouts)
    sim_results.wait()
