#
# Copyright 2025 John Harwell, All rights reserved.
#
# SPDX-License-Identifier: MIT
#
"""Smoke tests for the ``prod.graphs`` plugin.

Generates every type of graph with both backends, as an intra-experiment graph and, for
types which support it, as an inter-experiment graph:

- ``graphs_backend`` covers all types which work with a normal batch. Which graphs to
  expect comes from the engine's stage-4 manifest via ``verify.graph_paths``, so that
  names are not duplicated here. No single batch has all of them: heatmaps across
  experiments need two batch criteria, and all others need one.

- ``graphs_network`` covers networks, which are processed differently in stage 3.

``tests/unit/graphs_docs_test.py`` checks that the sample project has all types.
"""

# 3rd party packages
import nox

# Project packages
from sierra.core import batchroot
from tests._framework import engines, verify
from tests._framework import env as fwenv
from tests._framework.command import SierraCommand


_BACKENDS = {"matplotlib": ".png", "bokeh": ".html"}


def _batch_root(session, spec, bc):
    leaf = batchroot.ExpRootLeaf(bc=list(bc), template_stem=spec.template_stem)
    return batchroot.ExpRoot(
        sierra_root=f"{session.env['SIERRA_ROOT']}",
        project=spec.project,
        controller=spec.controller,
        leaf=leaf,
        scenario=spec.scenario,
    ).to_path()


def _base(session, spec, bc):
    return (
        SierraCommand.from_base(session.env[spec.base_cmd_env].split())
        .set("--controller", spec.controller)
        .set_multi("--batch-criteria", list(bc))
    )


def _check_backends(session, base, batch_root, graphs):
    """Run stage 4 with each backend, and check that all graphs were generated.

    ``graphs`` are paths relative to the batch root, without the extension.
    """
    for backend, ext in _BACKENDS.items():
        cmd = base.copy().pipeline(4).set("--graphs-backend", backend)
        session.run(*cmd.render(), silent=True)

        missing = [g + ext for g in graphs if not (batch_root / (g + ext)).is_file()]
        assert not missing, f"Missing from {batch_root} with {backend}: {missing}"


@nox.session(python=fwenv.VERSIONS, tags=["graphs", "presence", "smoke"])
@fwenv.session_setup
@fwenv.session_teardown
def graphs_backend(session):
    """All types of graphs except networks, with both backends."""
    for name in ("yamlsim", "jsonsim"):
        spec = engines.BY_NAME[name]
        bc = [spec.batch_criteria]
        base = _base(session, spec, bc)
        session.run(*base.copy().pipeline(1, 2, 3).render(), silent=True)
        graphs = [g[: -len(".png")] for g in verify.graph_paths(spec, 4)]
        _check_backends(session, base, _batch_root(session, spec, bc), graphs)

    # Heatmaps across experiments
    spec = engines.BY_NAME["jsonsim"]
    bc, n_exp1, n_exp2 = spec.bivar.stage23
    base = _base(session, spec, bc)
    session.run(*base.copy().pipeline(1, 2, 3).render(), silent=True)
    exps = [f"c1-exp{i}+c2-exp{j}" for i in range(n_exp1) for j in range(n_exp2)]
    graphs = [f"graphs/{exp}/HM-error-map" for exp in exps]
    graphs.append("graphs/inter-exp/HM-error-surface")
    _check_backends(session, base, _batch_root(session, spec, bc), graphs)


@nox.session(python=fwenv.VERSIONS, tags=["graphs", "presence", "smoke"])
@fwenv.session_setup
@fwenv.session_teardown
def graphs_network(session):
    """Networks, with both backends."""
    spec = engines.BY_NAME["yamlsim"]
    bc = [spec.batch_criteria]
    base = _base(session, spec, bc).set("--n-runs", "1")
    cmd = (
        base.copy()
        .pipeline(1, 2, 3)
        .set_multi("--proc", ["proc.pseudostats"])
        .set("--storage", "storage.graphml")
    )
    session.run(*cmd.render(), silent=True)
    graphs = [f"graphs/c1-exp{i}/NW-mesh" for i in range(spec.cardinality)]
    _check_backends(session, base, _batch_root(session, spec, bc), graphs)
