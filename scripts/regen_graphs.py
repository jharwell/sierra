#!/usr/bin/env python3
"""Regenerate every figure in docs/src/plugins/prod/graphs.rst.

Runs the jsonsim and yamlsim sample projects, and collects the figures which the page
uses into a ``figures/graphs/`` tree with the same paths. Takes about 20 minutes, and
needs nothing except SIERRA and the sample project.

WHAT TO RUN
-----------
``BATCHES`` is a list of batches, each with a list of steps. A step is one invocation of
SIERRA on that batch, and names the figures to keep from it. They end up in
``figures/graphs/<step>/``, with the path they have in the ``graphs/`` directory of the
batch.

To add a figure, add it to a step and use it on the page.
tests/unit/graphs_docs_test.py checks that the page and this script have the same
figures, and that there is an example of each type of graph.

WHY ALL AT ONCE
---------------
A page loads BokehJS once, and can only show graphs which were generated with that
version of bokeh. The others silently stay blank. So all .html files have to come from
the same version; see ``--bokeh-version``. Generating the .png files at the same time
means that they show the same data.
"""

import argparse
import dataclasses
import importlib.metadata
import os
import pathlib
import shlex
import shutil
import subprocess
import sys
import typing as tp


# --------------------------------------------------------------------------
# Pretty output
# --------------------------------------------------------------------------
def say(msg: str) -> None:
    print(f"\033[1;34m==>\033[0m {msg}")


def warn(msg: str) -> None:
    print(f"\033[1;33m[warn]\033[0m {msg}", file=sys.stderr)


def die(msg: str) -> tp.NoReturn:
    print(f"\033[1;31m[fatal]\033[0m {msg}", file=sys.stderr)
    raise SystemExit(1)


# --------------------------------------------------------------------------
# What to run -- data, not repeated code.
# --------------------------------------------------------------------------
@dataclasses.dataclass(frozen=True)
class Step:
    """One invocation of SIERRA on a batch, and which figures to keep from it."""

    #: Unique. Figures go in ``figures/graphs/<name>/``.
    name: str
    #: The --pipeline to run.
    stages: tuple[int, ...]
    flags: tuple[str, ...] = ()
    #: Relative to the ``graphs/`` directory, without the extension.
    figures: tuple[str, ...] = ()


@dataclasses.dataclass(frozen=True)
class Batch:
    #: Used for --only. Batches with different names don't share any files.
    name: str
    #: Which simulator: jsonsim or yamlsim.
    sim: str
    scenario: str
    criteria: tuple[str, ...]
    n_runs: int
    #: More than one means that the steps are run for each of them. Stage 5 is only run
    #: once, and compares them.
    controllers: tuple[str, ...]
    steps: tuple[Step, ...]
    flags: tuple[str, ...] = ()


def _spread(name: str, center: str, spread: str, **kwargs) -> Step:
    """Stages 3-4 with some statistics, which don't need stages 1-2 again."""
    return Step(
        name=name,
        stages=(3, 4),
        flags=(f"--center={center}", f"--spread={spread}", *kwargs.pop("flags", ())),
        **kwargs,
    )


#: Don't average anything over runs; there is only one.
_ONE_RUN = ("--proc", "proc.pseudostats")

_FINAL_ERROR = ("inter-exp/SM-final-error",)

BATCHES = (
    # A filter follows a noisy signal
    Batch(
        name="tracking",
        sim="jsonsim",
        scenario="moving",
        criteria=("noise_level.0.8.C5",),
        n_runs=32,
        controllers=("filter.lowpass", "filter.raw"),
        # The page only has linegraphs from this, and the others take a while
        flags=(
            "--exp-setup=exp_setup.T100.K1",
            "--graphs-no-HM",
            "--graphs-no-HG",
            "--graphs-no-SP",
        ),
        steps=(
            Step(name="tracking-run", stages=(1, 2)),
            _spread(
                "tracking-none",
                "mean",
                "none",
                figures=("c1-exp4/SLN-tracking", "inter-exp/SLN-error-over-time"),
            ),
            _spread("tracking-2sd", "mean", "2sd", figures=("c1-exp4/SLN-tracking",)),
            Step(
                name="compare-2sd",
                stages=(5,),
                flags=("--spread=2sd",),
                figures=("SM-cc-final-error",),
            ),
            _spread(
                "tracking-conf95", "mean", "conf95", figures=("c1-exp4/SLN-tracking",)
            ),
            Step(
                name="compare-conf95",
                stages=(5,),
                flags=("--spread=conf95",),
                figures=("SM-cc-final-error",),
            ),
        ),
    ),
    # How should the filter be tuned? Once with few runs, and once with many.
    Batch(
        name="tuning-4-runs",
        sim="jsonsim",
        scenario="moving",
        criteria=("filter_gain.1.9.C9",),
        n_runs=4,
        controllers=("filter.adjustable",),
        flags=("--exp-setup=exp_setup.T100.K1", "--graphs=inter"),
        steps=(
            Step(name="tuning-4-runs", stages=(1, 2)),
            _spread("4-runs-2sd", "mean", "2sd", figures=_FINAL_ERROR),
            _spread("4-runs-conf95", "mean", "conf95", figures=_FINAL_ERROR),
        ),
    ),
    Batch(
        name="tuning-64-runs",
        sim="jsonsim",
        scenario="moving",
        criteria=("filter_gain.1.9.C9",),
        n_runs=64,
        controllers=("filter.adjustable",),
        flags=("--exp-setup=exp_setup.T100.K1", "--graphs=inter"),
        steps=(
            Step(name="tuning-64-runs", stages=(1, 2)),
            _spread("64-runs-none", "mean", "none", figures=_FINAL_ERROR),
            _spread("64-runs-2sd", "mean", "2sd", figures=_FINAL_ERROR),
            _spread("64-runs-conf95", "mean", "conf95", figures=_FINAL_ERROR),
            _spread("64-runs-bw", "mean", "bw", figures=_FINAL_ERROR),
            _spread("64-runs-median", "median", "none", figures=_FINAL_ERROR),
            _spread("64-runs-iqr", "median", "iqr", figures=_FINAL_ERROR),
        ),
    ),
    # The same, but for each noise level
    Batch(
        name="surface",
        sim="jsonsim",
        scenario="moving",
        criteria=("noise_level.0.8.C9", "filter_gain.1.9.C9"),
        n_runs=4,
        controllers=("filter.adjustable",),
        flags=("--exp-setup=exp_setup.T100.K1", "--graphs=inter"),
        steps=(
            Step(
                name="surface",
                stages=(1, 2, 3, 4),
                figures=("inter-exp/HM-error-surface",),
            ),
        ),
    ),
    # The signal changes faster and faster, until the filter can't follow
    Batch(
        name="lag",
        sim="jsonsim",
        scenario="speeding_up",
        criteria=("filter_gain.1.9.C5",),
        n_runs=1,
        controllers=("filter.adjustable",),
        flags=("--exp-setup=exp_setup.T400.K1", *_ONE_RUN),
        steps=(
            Step(
                name="lag",
                stages=(1, 2, 3, 4),
                figures=(
                    "c1-exp0/SLN-tracking",
                    "c1-exp0/SP-filter-vs-signal",
                    "c1-exp0/HG-error",
                    "c1-exp4/SP-filter-vs-signal",
                    "c1-exp4/SP-sensor-vs-signal",
                    "inter-exp/SP-filter-vs-signal",
                    "inter-exp/HG-error",
                ),
            ),
        ),
    ),
    Batch(
        name="error-map",
        sim="jsonsim",
        scenario="speeding_up",
        criteria=("noise_level.0.8.C5",),
        n_runs=16,
        controllers=("filter.lowpass",),
        flags=("--exp-setup=exp_setup.T400.K1", "--exp-range=2:2", "--graphs=intra"),
        steps=(
            Step(
                name="error-map", stages=(1, 2, 3, 4), figures=("c1-exp2/HM-error-map",)
            ),
        ),
    ),
    # Recognizing radio signals, with more and more noise
    Batch(
        name="classifier",
        sim="yamlsim",
        scenario="clear",
        criteria=("noise_floor.0.12.C5",),
        n_runs=1,
        controllers=("classifier.single",),
        flags=_ONE_RUN,
        steps=(
            # Networks aren't stored as .csv, so they are processed separately
            Step(
                name="classifier-networks",
                stages=(1, 2, 3),
                flags=("--storage=storage.graphml",),
            ),
            Step(
                name="classifier",
                stages=(3, 4),
                figures=(
                    *(
                        f"{exp}/{graph}"
                        for exp in ("c1-exp0", "c1-exp4")
                        for graph in (
                            "CM-confusion",
                            "NW-mesh",
                            "RC-risk-coverage",
                            "ROC-roc",
                            "tSNE-features",
                        )
                    ),
                    "c1-exp0/HG-confidence-overlay",
                    "inter-exp/HG-confidence-overlay",
                    "inter-exp/HG-confidence-steps",
                    "inter-exp/HG-confidence-facet",
                ),
            ),
        ),
    ),
)


def all_figures() -> list[str]:
    """Every figure this script generates, relative to ``figures/graphs/``."""
    return [f"{s.name}/{f}" for b in BATCHES for s in b.steps for f in s.figures]


def _load_bokehjs_from_cdn(html: str) -> str:
    """Make a graph small enough to commit, from 1.5MB to about 25KB.

    SIERRA puts all of BokehJS in each file, so that they also work offline. The docs
    are online, and have many graphs on the same page.
    """
    from bokeh.resources import CDN, INLINE  # noqa: PLC0415

    n_found = 0
    for script, url in zip(INLINE.js_raw, CDN.js_files):
        i = html.find(script)
        if i != -1:  # Only the parts of BokehJS which are needed are in the file
            n_found += 1
            start = html.rindex("<script", 0, i)
            end = html.index("</script>", i + len(script))
            html = f'{html[:start]}<script src="{url}">{html[end:]}'

    if n_found == 0:
        die("Can't find BokehJS in the graph; did the format change?")
    return html


# --------------------------------------------------------------------------
# Runner
# --------------------------------------------------------------------------
class Regen:
    BACKENDS = {"matplotlib": ".png", "bokeh": ".html"}

    def __init__(self, args: argparse.Namespace) -> None:
        self.args = args
        self.figdir = pathlib.Path(args.fig_staging) / "figures" / "graphs"
        self.failed: list[str] = []
        self.missing: list[str] = []

        # So that SIERRA can find the sample project
        self.env = dict(os.environ)
        plugin_path = [str(args.sample_root), self.env.get("SIERRA_PLUGIN_PATH", "")]
        self.env["SIERRA_PLUGIN_PATH"] = ":".join(p for p in plugin_path if p)

    def check_bokeh(self) -> None:
        want = self.args.bokeh_version
        if not want:
            return
        have = importlib.metadata.version("bokeh")
        if have != want:
            die(f"bokeh mismatch: active={have} required={want}")
        say(f"bokeh version pinned OK: {have}")

    def sierra_root(self, batch: Batch) -> pathlib.Path:
        return self.args.sierra_root / batch.name

    def sierra_cmd(
        self, batch: Batch, step: Step, controller: str, backend: str
    ) -> list[str]:
        ext = batch.sim[: -len("sim")]
        exp = self.args.sample_root / "exp" / batch.sim / f"template.{ext}"
        sim = self.args.sample_root / "plugins" / batch.sim / f"{batch.sim}.py"
        cmd = [
            "sierra",
            f"--sierra-root={self.sierra_root(batch)}",
            f"--project=projects.sample_{batch.sim}",
            f"--engine=plugins.{batch.sim}",
            f"--{batch.sim}-path={sim}",
            f"--expdef=expdef.{ext}",
            f"--expdef-template={exp}",
            f"--scenario={batch.scenario}",
            f"--n-runs={batch.n_runs}",
            f"--graphs-backend={backend}",
            "--exp-overwrite",
            *batch.flags,
            *step.flags,
            "--batch-criteria",
            *batch.criteria,
            "--pipeline",
            *(str(s) for s in step.stages),
        ]
        if 5 in step.stages:
            cmd += [
                "--across=controllers",
                f"--things={','.join(batch.controllers)}",
                f"--bc-cardinality={len(batch.criteria)}",
            ]
        else:
            cmd += [f"--controller={controller}"]
        return cmd

    def run(self, label: str, cmd: list[str]) -> None:
        say(label)
        if self.args.dry_run:
            print("    " + shlex.join(cmd))
            return
        proc = subprocess.run(cmd, env=self.env, stdin=subprocess.DEVNULL)
        if proc.returncode == 0:
            return
        warn(f"{label} FAILED (rc={proc.returncode})")
        self.failed.append(label)
        if not self.args.keep_going:
            die("aborting on failed run (use --keep-going)")

    def graphs_dir(
        self, batch: Batch, step: Step, controller: str
    ) -> pathlib.Path:
        """Find the directory with the graphs from a step."""
        from sierra.core import batchroot  # noqa: PLC0415
        from sierra.plugins.compare.graphs import outputroot  # noqa: PLC0415

        root = batchroot.ExpRoot(
            sierra_root=str(self.sierra_root(batch)),
            project=f"projects.sample_{batch.sim}",
            controller=controller,
            scenario=batch.scenario,
            leaf=batchroot.ExpRootLeaf(list(batch.criteria), "template"),
        )
        if 5 in step.stages:
            things = list(batch.controllers)
            return outputroot.PathSet("controllers", things, root).graph_root
        return batchroot.PathSet.from_root(root).graph_root

    def collect(self, batch: Batch, step: Step, ext: str) -> None:
        """Copy the figures from a step. Only the first controller is shown."""
        src_root = self.graphs_dir(batch, step, batch.controllers[0])
        for figure in step.figures:
            src = src_root / (figure + ext)
            dst = self.figdir / step.name / (figure + ext)
            if self.args.dry_run:
                print(f"    {src} -> {dst}")
            elif src.is_file():
                dst.parent.mkdir(parents=True, exist_ok=True)
                if ext == ".html":
                    dst.write_text(_load_bokehjs_from_cdn(src.read_text("utf-8")), "utf-8")
                else:
                    shutil.copy2(src, dst)
            else:
                self.missing.append(str(src))

    def do_step(self, batch: Batch, step: Step) -> None:
        # Only stages 4 and 5 depend on the backend
        makes_graphs = any(s >= 4 for s in step.stages)
        for i, (backend, ext) in enumerate(self.BACKENDS.items()):
            if i > 0:
                if not makes_graphs:
                    break
                only = tuple(s for s in step.stages if s >= 4)
                step = dataclasses.replace(step, stages=only)

            controllers = batch.controllers[:1] if 5 in step.stages else batch.controllers
            for controller in controllers:
                self.run(
                    f"{step.name}: {controller}, {backend}",
                    self.sierra_cmd(batch, step, controller, backend),
                )
            if self.args.collect:
                self.collect(batch, step, ext)

    def main(self) -> int:
        if not shutil.which("sierra"):
            die("sierra not on PATH -- activate the SIERRA env first")
        self.check_bokeh()
        say(f"sierra-root : {self.args.sierra_root}")
        say(f"sample-root : {self.args.sample_root}")
        say(f"figures out : {self.figdir}")

        for batch in BATCHES:
            if self.args.only in (None, batch.name):
                for step in batch.steps:
                    self.do_step(batch, step)

        if self.missing:
            warn("Figures which were not generated:")
            for m in self.missing:
                print(f"    - {m}", file=sys.stderr)
        if self.failed:
            warn("Runs which failed:")
            for f in self.failed:
                print(f"    - {f}", file=sys.stderr)
        if self.failed or self.missing:
            return 1

        say("Done.")
        if self.args.collect and not self.args.dry_run:
            print(f"\n  cp -r {self.figdir.parent} docs/src/plugins/prod/")
        return 0


def parse_args(argv: tp.Optional[list[str]] = None) -> argparse.Namespace:
    ap = argparse.ArgumentParser(
        description="Regenerate the figures in graphs.rst from the sample projects.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    ap.add_argument(
        "--dry-run",
        action="store_true",
        help="print sierra invocations, don't run or collect",
    )
    ap.add_argument(
        "--only",
        choices=[b.name for b in BATCHES],
        help="run only one batch",
    )
    ap.add_argument(
        "--keep-going", action="store_true", help="don't stop on the first failing run"
    )
    ap.add_argument(
        "--no-collect",
        dest="collect",
        action="store_false",
        help="run sierra but don't collect the figures",
    )
    ap.add_argument(
        "--sierra-root",
        type=pathlib.Path,
        default=os.environ.get("SIERRA_ROOT", os.path.expanduser("~/test")),
        help="each batch gets its own --sierra-root in here",
    )
    ap.add_argument(
        "--sample-root",
        type=pathlib.Path,
        default=os.environ.get(
            "SAMPLE_ROOT", os.path.expanduser("~/git/thesis/sierra-sample-project")
        ),
        help="sierra-sample-project checkout",
    )
    ap.add_argument(
        "--fig-staging",
        default=os.environ.get("FIG_STAGING", "/tmp/staging"),
        help="where the figures/ tree is assembled",
    )
    ap.add_argument(
        "--bokeh-version",
        default=os.environ.get("BOKEH_VERSION", ""),
        help="if set, refuse to run unless active bokeh matches",
    )
    return ap.parse_args(argv)


if __name__ == "__main__":
    raise SystemExit(Regen(parse_args()).main())
