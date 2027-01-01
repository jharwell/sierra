#
# Copyright 2025 John Harwell, All rights reserved.
#
# SPDX-License-Identifier: MIT
#
"""Declarative description of stage-5 comparison outputs.

Stage 5 does not fit the per-experiment ``StageManifest`` model: its outputs are
not named ``c1-exp{i}`` but by what is being compared, in roots like
``{a}+{b}-cc/{scenario}/{leaf}/{csvs,graphs,models}`` (inter-controller) or
``{a}+{b}-sc/{controller}/{leaf}/...`` (inter-scenario). So comparisons get their own small spec here,
consumed by ``verify.verify_comparison``.

Adding a comparison (or a new engine's comparison) is a ``ComparisonSpec`` entry
here, not a new checker branch.
"""

# Core packages
import dataclasses
import typing as tp


@dataclasses.dataclass(frozen=True)
class ComparisonSpec:
    """One stage-5 comparison's expected outputs.

    A comparison collates a per-measure artifact across the ``things`` being
    compared (controllers for ``kind="cc"``, scenarios for ``kind="sc"``). Every
    collated CSV/model has one data column per compared thing, plus an index
    column. Row counts vary per measure because ``include_exp`` can filter the
    experiments a given measure draws from.
    """

    #: "cc" (inter-controller) or "sc" (inter-scenario). Selects the root-name
    #: infix and the error wording only; the checks are identical.
    kind: str

    #: The two things being compared, in the order SIERRA names the root
    #: (``{left}+{right}-{kind}``). Controllers for cc, scenarios for
    #: sc. ``len`` gives the expected data-column count (+1 for the index).
    things: tp.Tuple[str, ...]

    #: What is the same for all things: the scenario for cc, controller for sc.
    context: str

    #: Name of the batch root directory of the things being compared.
    leaf: str

    #: Batch criteria on the X axis. Only for bivariate comparisons.
    primary_axis: tp.Optional[int] = None

    #: The project subdir under SIERRA_ROOT that holds the comparison roots.
    project: str = "projects.sample_argos"

    #: Expected number of files in the ``graphs`` root.
    n_graphs: tp.Optional[int] = None

    #: Maps a filename fragment (e.g. "cc-food-counts") onto the number of data
    #: rows that measure's collated CSV/model must have, reflecting its
    #: ``include_exp`` filtering. Fragments not listed are only shape-checked
    #: (column count), not row-checked.
    measure_rows: tp.Mapping[str, int] = dataclasses.field(default_factory=dict)

    # ---- model expectations -------------------------------------------------
    #: Maps a model filename fragment onto its expected data-row count. When set,
    #: the ``models`` root is checked: exactly len(model_rows) ``.model``
    #: files, each with a matching ``.legend`` and the right row/column shape.
    #: None skips the models root.
    model_rows: tp.Optional[tp.Mapping[str, int]] = None

    def root(self, artifact: str) -> str:
        """Relative path (under SIERRA_ROOT) of a comparison output root.

        ``artifact`` is one of ``csvs`` / ``graphs`` / ``models``.
        """
        pair = "+".join(self.things)
        axis = "" if self.primary_axis is None else f"primary-axis-{self.primary_axis}/"
        return (
            f"{self.project}/{pair}-{self.kind}/{self.context}/{self.leaf}/"
            f"{axis}{artifact}"
        )

    def n_things(self) -> int:
        return len(self.things)


# --- The lightweight (jsonsim) comparison registry -------------------------

_JS_PROJECT = "projects.sample_jsonsim"
JS_RAW = "filter.raw"
JS_AVERAGE = "filter.average"
JS_LOWPASS = "filter.lowpass"
JS_STEADY = "steady"
JS_MOVING = "moving"
_JS_UNIVAR_LEAF = "template-noise_level.0.8.C5"
_JS_BIVAR_LEAF = "template-noise_level.0.8.C2+outlier_rate.0.10.C3"

#: Collated output of each kind of comparison -> # rows (one per experiment).
_JS_ROWS_CC = {"cc-final-error": 5}
_JS_ROWS_SC = {"sc-final-error": 5}

#: Inter-controller univariate, one scenario.
JS_CC_UNIVAR = ComparisonSpec(
    kind="cc",
    things=(JS_RAW, JS_LOWPASS),
    context=JS_STEADY,
    leaf=_JS_UNIVAR_LEAF,
    project=_JS_PROJECT,
    n_graphs=len(_JS_ROWS_CC),
    measure_rows=_JS_ROWS_CC,
)

#: Inter-scenario univariate, one controller.
JS_SC_UNIVAR = ComparisonSpec(
    kind="sc",
    things=(JS_STEADY, JS_MOVING),
    context=JS_LOWPASS,
    leaf=_JS_UNIVAR_LEAF,
    project=_JS_PROJECT,
    n_graphs=len(_JS_ROWS_SC),
    measure_rows=_JS_ROWS_SC,
)

#: Inter-controller model collation (needs the modelrunner in stage 3).
JS_CC_MODELS = ComparisonSpec(
    kind="cc",
    things=(JS_RAW, JS_LOWPASS),
    context=JS_STEADY,
    leaf=_JS_UNIVAR_LEAF,
    project=_JS_PROJECT,
    model_rows=_JS_ROWS_CC,
)

#: Inter-scenario model collation.
JS_SC_MODELS = ComparisonSpec(
    kind="sc",
    things=(JS_STEADY, JS_MOVING),
    context=JS_LOWPASS,
    leaf=_JS_UNIVAR_LEAF,
    project=_JS_PROJECT,
    model_rows=_JS_ROWS_SC,
)

#: Inter-controller BIVARIATE, by primary axis: the grid is 2x3, so there is one
#: graph for each value of the criteria which is not on the X axis.
JS_CC_BIVAR = {
    axis: ComparisonSpec(
        kind="cc",
        things=(JS_AVERAGE, JS_LOWPASS),
        context=JS_STEADY,
        leaf=_JS_BIVAR_LEAF,
        primary_axis=axis,
        project=_JS_PROJECT,
        n_graphs=n_graphs,
        measure_rows={"cc-final-error": n_rows},
    )
    for axis, n_graphs, n_rows in ((0, 3, 2), (1, 2, 3))
}
