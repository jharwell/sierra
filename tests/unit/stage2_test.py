#
# Copyright 2026 John Harwell, All rights reserved.
#
# SPDX-License-Identifier: MIT
#
"""Tests for how stage 2 selects what to run, and what it refuses to."""

# Core packages
import shutil
import subprocess
import types

# 3rd party packages
import pytest

# Project packages
from sierra.core.pipeline.stage2 import runner
from sierra.plugins.execenv.hpc import partial

EXPS = ["c1-exp0", "c1-exp1"]


@pytest.fixture
def check(tmp_path):
    """Return a function which runs the check for the given experiments."""
    pathset = types.SimpleNamespace(
        input_root=tmp_path / "exp-inputs",
        output_root=tmp_path / "exp-outputs",
        stat_exec_root=tmp_path / "statistics/exec",
        scratch_root=tmp_path / "scratch",
    )

    def _check(exps, overwrite=False, resume=False):
        cmdopts = {
            "exp_range": None,
            "exp_overwrite": overwrite,
            "exec_resume": resume,
        }
        batch = runner.BatchExpRunner(cmdopts, pathset, None)
        batch._check_overwrite([pathset.input_root / e for e in exps])

    return _check


@pytest.fixture
def outputs(tmp_path):
    """Create an output file for the first experiment only."""
    run = tmp_path / "exp-outputs" / EXPS[0] / "template_run0_output" / "output"
    run.mkdir(parents=True)
    (run / "data.csv").write_text("a,b\n")


def test_no_outputs(check):
    check(EXPS)


def test_empty_dirs_are_not_outputs(check, tmp_path):
    # ARGoS creates these in stage 1 if visual capture is enabled.
    (tmp_path / "exp-outputs" / EXPS[0] / "template_run0_output/frames").mkdir(
        parents=True
    )
    check(EXPS)


def test_existing_outputs(check, outputs):
    with pytest.raises(FileExistsError, match=EXPS[0]):
        check(EXPS)


def test_only_checks_what_will_run(check, outputs):
    check([EXPS[1]])


@pytest.mark.parametrize("flag", ["overwrite", "resume"])
def test_explicit_permission(check, outputs, flag):
    check(EXPS, **{flag: True})


# --- selecting experiments for per-batch parallelism ------------------------
@pytest.fixture
def cmdfile(tmp_path):
    """Write a cmdfile for 3 experiments with 2 runs each."""
    exps = [tmp_path / "exp-inputs" / f"c1-exp{i}" for i in range(3)]
    (tmp_path / "commands.txt").write_text(
        "".join(f"cmd-exp{i}-run{j}\n" for i in range(3) for j in range(2))
    )
    pathset = types.SimpleNamespace(root=tmp_path)
    return exps, runner.ParallelRunner(pathset, {}, None, exps, None)


def test_batch_cmdfile_all(cmdfile, tmp_path):
    exps, batch = cmdfile
    assert batch._calc_cmdfile(exps) == tmp_path / "commands"


def test_batch_cmdfile_range_keeps_line_numbers(cmdfile):
    exps, batch = cmdfile
    path = batch._calc_cmdfile(exps[1:2]).with_suffix(".txt")
    assert path.read_text().split("\n") == [
        "",
        "",
        "cmd-exp1-run0",
        "cmd-exp1-run1",
        "",
        "",
        "",
    ]


def test_batch_cmdfile_mismatch(cmdfile, tmp_path):
    exps, batch = cmdfile
    (tmp_path / "commands.txt").write_text("cmd\n" * 4)
    with pytest.raises(RuntimeError, match="4 commands"):
        batch._calc_cmdfile(exps[:1])


@pytest.mark.skipif(shutil.which("parallel") is None, reason="needs GNU parallel")
@pytest.mark.parametrize("cmd, status", [("true", 0), ("false", 1), ("kill -9 $$", 1)])
def test_partial_exit_status(tmp_path, cmd, status):
    """Skipped commands don't count as failed, but failed ones do."""
    (tmp_path / "commands.txt").write_text(f"\n\ntrue\n{cmd}\n\n")
    log = tmp_path / "parallel.log"
    full = partial.with_exit_status(
        f'parallel --joblog {log} {partial.SKIP_BLANK} < "{tmp_path}/commands.txt"', log
    )
    assert subprocess.run(full, shell=True, check=False).returncode == status
