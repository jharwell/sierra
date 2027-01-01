#
# Copyright 2027 John Harwell, All rights reserved.
#
# SPDX-License-Identifier: MIT
#
"""Tests for the output paths of stage 5 comparisons."""

# Core packages
import itertools
import logging

# 3rd party packages

# Project packages
from sierra.core import batchroot
from sierra.plugins.compare.graphs import comparator, outputroot


def _batch(root, controller="c1", scenario="s1", bc=("a.C2", "b.C3"), template="t"):
    leaf = batchroot.ExpRootLeaf(list(bc), template)
    return batchroot.ExpRoot(str(root), "proj", controller, scenario, leaf)


def test_controller_comparison_layout(tmp_path):
    paths = outputroot.PathSet("controllers", ["c1", "c2"], _batch(tmp_path), 1)
    root = tmp_path.resolve() / "proj/c1+c2-cc/s1/t-a.C2+b.C3/primary-axis-1"

    assert paths.root == root
    assert paths.graph_root == root / "graphs"
    assert paths.csv_root == root / "csvs"
    assert paths.model_root == root / "models"


def test_scenario_comparison_layout(tmp_path):
    batch = _batch(tmp_path, bc=["a.C2"])
    paths = outputroot.PathSet("scenarios", ["s1", "s2"], batch)
    assert paths.root == tmp_path.resolve() / "proj/s1+s2-sc/c1/t-a.C2"


def test_different_comparisons_have_different_paths(tmp_path):
    cc, sc = ["c1", "c2"], ["s1", "s2"]
    paths = [
        outputroot.PathSet("controllers", cc, _batch(tmp_path)),
        outputroot.PathSet("controllers", [*cc, "c3"], _batch(tmp_path)),
        outputroot.PathSet("controllers", cc, _batch(tmp_path, scenario="s2")),
        outputroot.PathSet("controllers", cc, _batch(tmp_path, bc=["a.C2"])),
        outputroot.PathSet("controllers", cc, _batch(tmp_path, template="u")),
        outputroot.PathSet("controllers", cc, _batch(tmp_path), 0),
        outputroot.PathSet("controllers", cc, _batch(tmp_path), 1),
        outputroot.PathSet("scenarios", sc, _batch(tmp_path)),
        outputroot.PathSet("scenarios", sc, _batch(tmp_path, controller="c2")),
    ]
    for p, q in itertools.combinations(paths, 2):
        assert p.graph_root != q.graph_root


def _comparator():
    """What each invocation of stage 5 starts with."""
    c = object.__new__(comparator.BaseComparator)
    c.cmdopts = {"across": "controllers"}
    c.things = ["c1", "c2"]
    c.logger = logging.getLogger(__name__)
    c._started = set()
    return c


def test_data_from_earlier_invocation_is_removed(tmp_path):
    batch = _batch(tmp_path, bc=["a.C2"])
    first = _comparator()
    paths = first.output_roots(batch, "err")
    ours = [paths.csv_root / "err.mean", paths.model_root / "err.legend"]
    other = paths.csv_root / "err_1.mean"  # Graph with a similar name
    for f in [*ours, other]:
        f.touch()

    # The second controller in the same invocation adds to the files
    first.output_roots(batch, "err")
    assert all(f.exists() for f in ours)

    _comparator().output_roots(batch, "err")
    assert not any(f.exists() for f in ours)
    assert other.exists()


def test_data_from_earlier_invocation_is_removed_with_two_criteria(tmp_path):
    paths = _comparator().output_roots(_batch(tmp_path), "err", 0)
    (paths.csv_root / "err_0.mean").touch()
    (paths.csv_root / "err_rate_0.mean").touch()

    _comparator().output_roots(_batch(tmp_path), "err", 0)
    assert [f.name for f in paths.csv_root.iterdir()] == ["err_rate_0.mean"]
