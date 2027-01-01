#
# Copyright 2027 John Harwell, All rights reserved.
#
# SPDX-License-Identifier: MIT
#
"""Tests that the docs for graphs match the code, and the script which makes the figures."""

# Core packages
import importlib.util
import pathlib
import re
import sys
import textwrap

# 3rd party packages
import pytest
import strictyaml
import yaml

# Project packages
from sierra.core.graphs import schema
from sierra.plugins.prod.graphs import collate, intra

_ROOT = pathlib.Path(__file__).parents[2]
_SAMPLE = _ROOT / "sierra-sample-project"
_PAGE = (_ROOT / "docs/src/plugins/prod/graphs.rst").read_text(encoding="utf-8")

#: Types which have intra-experiment graphs, and those which have inter-experiment ones
_TYPES = {
    "intra-exp": set(intra.KINDS),
    "inter-exp": set(collate.GraphCollator._COLLATORS),
}


def _regen_script():
    spec = importlib.util.spec_from_file_location(
        "regen_graphs", _ROOT / "scripts/regen_graphs.py"
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # Needed for dataclasses
    spec.loader.exec_module(module)
    return module


def _indented(text: str, indent: str = "") -> str:
    """Get the lines at the start of some text which are indented more, or empty."""
    lines = []
    for line in text.splitlines():
        if line and not line.startswith(indent + " "):
            break
        lines.append(line)
    return "\n".join(lines)


def _table(after: str) -> dict[str, list[str]]:
    """Parse the first table after some text which has a graph type in each row."""
    table = _PAGE[_PAGE.index(after) :].split(".. list-table::\n", 1)[1]
    rows = {}
    for row in re.split(r"\n   \* - ", _indented(table))[1:]:
        cells = [c.strip() for c in re.split(r"\n     - ", row)]
        name = next((m[1] for c in cells if (m := re.match(r"``(\w+)``", c))), None)
        if name:
            rows[name] = cells
    return rows


def _examples() -> list[tuple[str, dict]]:
    """Get (section, graph) for each example configuration on the page."""
    graphs = []
    for m in re.finditer(r"^( *)\.\. code-block:: YAML\n", _PAGE, flags=re.MULTILINE):
        block = textwrap.dedent(_indented(_PAGE[m.end() :], indent=m[1]))
        block = block.replace("- ...", "- {}")  # Placeholders
        for section, categories in yaml.safe_load(block).items():
            for category in categories.values():
                graphs += [(section, graph) for graph in category if graph]
    return graphs


def test_figures_are_the_ones_from_the_script():
    figures = set(re.findall(r"figures/graphs/(.*)\.png", _PAGE))
    generated = _regen_script().all_figures()
    assert len(generated) == len(set(generated))
    assert figures == set(generated)


def test_interactive_figures_are_from_the_script():
    figures = set(re.findall(r"figures/graphs/(.*)\.html", _PAGE))
    assert figures <= set(_regen_script().all_figures())


@pytest.mark.parametrize("ext", ["png", "html"])
def test_figures_exist(ext):
    root = _ROOT / "docs/src/plugins/prod"
    figures = re.findall(rf"(figures/graphs/.*\.{ext})", _PAGE)
    assert [f for f in figures if not (root / f).is_file()] == []


@pytest.mark.parametrize("section", list(_TYPES))
def test_every_type_has_an_example(section):
    assert {g["type"] for s, g in _examples() if s == section} == _TYPES[section]


def test_examples_are_valid():
    for _, graph in _examples():
        validator = schema.BY_TYPE[graph["type"]]
        strictyaml.load(yaml.safe_dump(graph, sort_keys=False), validator)


def test_table_of_types_matches_code():
    rows = _table("Which Graph Do I Need?")
    assert set(rows) == set(schema.BY_TYPE)
    for name, (_, _, is_intra, is_inter) in rows.items():
        assert (is_intra != "No") == (name in _TYPES["intra-exp"]), name
        assert (is_inter != "No") == (name in _TYPES["inter-exp"]), name


def test_table_of_statistics_matches_code():
    rows = _table("What Each Graph Shows")
    assert set(rows) == {*schema.BY_TYPE, "comparison_line"}

    for name, (_, center, spread) in rows.items():
        code = _ROOT / "sierra/core/graphs"
        # What draws the graph takes an argument for each
        source = {"comparison_line": "summary_line", "confusion_matrix": "heatmap"}
        source.update({"roc": "occ", "risk_coverage": "occ"})
        text = (code / f"{source.get(name, name)}.py").read_text(encoding="utf-8")
        assert (center == "Yes") == ("stats_center" in text), name
        assert (spread == "Yes") == ("stats_spread" in text), name


@pytest.mark.skipif(not _SAMPLE.is_dir(), reason="Needs the sample project")
@pytest.mark.parametrize("section", list(_TYPES))
def test_sample_project_has_every_type(section):
    """The smoke tests generate all graphs in the sample project."""
    types = set()
    for sim in ("jsonsim", "yamlsim"):
        path = _SAMPLE / f"projects/sample_{sim}/config/graphs.yaml"
        config = yaml.safe_load(path.read_text(encoding="utf-8"))
        types |= {g["type"] for c in config[section].values() for g in c}
    assert types == _TYPES[section]
