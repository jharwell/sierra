#
# Copyright 2026 John Harwell, All rights reserved.
#
# SPDX-License-Identifier: MIT
#
"""Support for running part of a cmdfile with GNU parallel.

When ``--exp-range`` is used with ``per-batch`` parallelism, the lines of the
cmdfile for all other experiments are blank.
"""

# Core packages
import pathlib

# 3rd party packages

# Project packages

SKIP_BLANK = """'{= uq(); $_ eq "" and skip() =}'"""
"""Command for GNU parallel which runs each line as-is, but skips blank ones.

Unlike with ``--no-run-if-empty``, blank lines still count for job numbering.
Unlike with no command at all, they aren't recorded in the joblog as having
succeeded. ``--exec-resume`` needs both.
"""


def with_exit_status(parallel: str, joblog: pathlib.Path) -> str:
    """Make a command which uses :data:`SKIP_BLANK` fail iff a job failed.

    GNU parallel counts skipped jobs as failed in its own exit status, but
    records them in the joblog with an exit value of -2. Exit statuses above 101
    aren't about jobs, and are passed through.
    """
    check = (
        "NR > 1 { failed[$1] = ($7 != 0 && $7 != -2) || $8 != 0 } "
        "END { for (i in failed) { n += failed[i] } exit (n > 0) }"
    )
    return (
        f"{parallel}; rc=$?; "
        "if [ $rc -gt 0 ] && [ $rc -le 101 ]; "
        f"then awk -F '\\t' '{check}' \"{joblog}\"; "
        "else exit $rc; fi"
    )


__all__ = ["SKIP_BLANK", "with_exit_status"]
