# Copyright 2018 John Harwell, All rights reserved.
#
#  SPDX-License-Identifier: MIT
#
"""
Heatmap graph generation classes for stage{4,5}.
"""

# Core packages
import textwrap
import typing as tp
import logging

# 3rd party packages
import holoviews as hv
import polars as pl

# Project packages
from sierra.core import utils, config, storage
from . import pathset as _pathset, graphutils

_logger = logging.getLogger(__name__)


def generate_confusion(  # noqa: PLR0913,PLR0917
    pathset: _pathset.PathSet,
    input_stem: str,
    output_stem: str,
    medium: str,
    title: str,
    backend: str,
    truthcol: str,
    predcol: str,
    stats_center: str,
    *,
    xlabels_rotate: bool = False,
    large_text: bool = False,
) -> bool:
    """
    Generate a confusion matrix.

    If the necessary input file does not exist, the graph is not generated.
    Dataframe must be constructed with {truth,predicted} columns; e.g.::

        truth,predicted
        a,a
        a,q
        b,b
        c,c
        d,f
        e,e
        ...
    """
    hv.extension(backend, inline=False, logo=False)

    ofile_ext = graphutils.ofile_ext(backend)
    input_fpath = pathset.input_root / (
        input_stem + config.STATS[stats_center].spreads["none"].exts[stats_center]
    )
    output_fpath = pathset.output_root / f"CM-{output_stem}.{ofile_ext}"
    if not utils.path_exists(input_fpath):
        _logger.debug(
            "Not generating <batchroot>/%s: <batchroot>/%s does not exist",
            output_fpath.relative_to(pathset.batchroot.resolve()),
            input_fpath.relative_to(pathset.batchroot.resolve()),
        )
        return False

    title = "\n".join(textwrap.wrap(title, 40))

    text_size = (
        config.GRAPHS["text_size_large"]
        if large_text
        else config.GRAPHS["text_size_small"]
    )

    # Read .csv and get counts of each <truth, predicted> pair.
    df = storage.df_read(input_fpath, medium)
    required_cols = [truthcol, predcol]
    if not all(c in df.columns for c in required_cols):
        _logger.warning(
            (
                "Not generating <batchroot>/%s: not all required columns "
                "present: required=%s,missing=%s"
            ),
            output_fpath.relative_to(pathset.batchroot),
            required_cols,
            set(required_cols) - set(df.columns),
        )
        return False

    # Group by truth and predicted columns and count occurrences
    confusion_df = df.group_by([truthcol, predcol]).agg(pl.len().alias("count"))

    # Get category names. Need union in case the sets aren't the same.
    categories = sorted(
        set(df[truthcol].unique().to_list()) | set(df[predcol].unique().to_list())
    )

    # Create all combinations of categories
    all_combinations = pl.DataFrame(
        {
            truthcol: [t for t in categories for _ in categories],
            predcol: [p for _ in categories for p in categories],
        }
    )

    # Merge with actual data, filling missing combinations with 0
    confusion_df = all_combinations.join(
        confusion_df, on=[truthcol, predcol], how="left"
    )

    # Fill null counts with 0
    confusion_df = confusion_df.with_columns(pl.col("count").fill_null(0))

    # Normalize by row to get fractions rather than counts
    # Calculate sum for each truth value
    row_totals = confusion_df.group_by(truthcol).agg(
        pl.col("count").sum().alias("row_total")
    )

    # Join back and calculate fractions
    confusion_df = confusion_df.join(row_totals, on=truthcol)
    confusion_df = confusion_df.with_columns(
        (pl.col("count") / pl.col("row_total")).alias("fraction")
    )

    # Drop the row_total column
    confusion_df = confusion_df.drop("row_total")

    # Convert to pandas for holoviews
    confusion_pd = confusion_df.to_pandas()
    # Two decimals in each cell, because more aren't readable. The data isn't rounded.
    fraction = hv.Dimension("fraction", value_format=lambda v: f"{v:.2f}")
    dataset = hv.Dataset(confusion_pd, kdims=[predcol, truthcol], vdims=fraction)

    # Finally, plot the data!
    if backend == "matplotlib":
        plot = hv.HeatMap(dataset).opts(show_values=True, alpha=0.65, cmap="RdYlGn")

    elif backend == "bokeh":
        plot = hv.HeatMap(dataset).opts(
            colorbar=True,
            tools=["hover"],
            alpha=0.65,
            cmap="RdYlGn",
        )
    else:
        raise ValueError(f"Bad value for backend: {backend}")

    # Add labels
    plot.opts(xlabel="Predicted Label")
    plot.opts(ylabel="True Label")

    # Set fontsizes
    plot.opts(
        fontsize={
            "title": text_size["title"],
            "labels": text_size["xyz_label"],
            "ticks": text_size["tick_label"],
        }
    )
    if backend == "matplotlib":
        # Add colorbar.
        # 2025-07-08 [JRH]: backend_opts is a mpl-specific Workaround; doing
        # colorbar_opts={"label": ...} doesn't work for unknown reasons.
        plot.opts(colorbar=True, backend_opts={"colorbar.label": ""})

    # Add title
    plot.opts(title=title)
    if xlabels_rotate:
        plot.opts(xrotation=90)

    graphutils.plot_save(plot, output_fpath, backend)

    _logger.debug(
        "Graph written to <batchroot>/%s",
        output_fpath.relative_to(pathset.batchroot),
    )
    return True


def generate_numeric(  # noqa: PLR0913,PLR0917
    pathset: _pathset.PathSet,
    input_stem: str,
    output_stem: str,
    medium: str,
    title: str,
    backend: str,
    stats_center: str,
    xcol: str,
    ycol: str,
    zcol: str,
    *,
    xlabel: tp.Optional[str] = None,
    ylabel: tp.Optional[str] = None,
    zlabel: tp.Optional[str] = None,
    large_text: bool = False,
    xticklabels: tp.Optional[list[str]] = None,
    yticklabels: tp.Optional[list[str]] = None,
    xticks: tp.Optional[list[float]] = None,
    yticks: tp.Optional[list[float]] = None,
    transpose: bool = False,
) -> bool:
    """
    Generate a X vs. Y vs. Z heatmap plot.

    If the necessary input file does not exist, the graph is not generated.
    Dataframe must be constructed with {x,y,z} columns; e.g.::

       x,y,z
       0,0,4
       0,1,5
       0,2,6
       0,3,4
       1,0,4
       0,1,4
       ...

    The ``x``, ``y`` columns are the indices, and the ``z`` column is the value
    in that cell. The names of these columns are configurable.

    """
    hv.extension(backend, inline=False, logo=False)

    ofile_ext = graphutils.ofile_ext(backend)
    input_fpath = pathset.input_root / (
        input_stem + config.STATS[stats_center].spreads["none"].exts[stats_center]
    )
    output_fpath = pathset.output_root / f"HM-{output_stem}.{ofile_ext}"
    if not utils.path_exists(input_fpath):
        _logger.debug(
            "Not generating <batchroot>/%s: <batchroot>/%s does not exist",
            output_fpath.relative_to(pathset.batchroot.resolve()),
            input_fpath.relative_to(pathset.batchroot.resolve()),
        )
        return False

    title = "\n".join(textwrap.wrap(title, 40))

    text_size = (
        config.GRAPHS["text_size_large"]
        if large_text
        else config.GRAPHS["text_size_small"]
    )

    # Read .csv and create raw heatmap from default configuration
    df = storage.df_read(input_fpath, medium)
    if not all(c in df.columns for c in [xcol, ycol, zcol]):
        _logger.warning(
            (
                "Not generating <batchroot>/%s: not all required columns "
                "present: required=%s,missing=%s"
            ),
            output_fpath.relative_to(pathset.batchroot),
            [xcol, ycol, zcol],
            set({xcol, ycol, zcol}) - set(df.columns),
        )
        return False

        # Transpose if requested: swap everything tied to each axis
    if transpose:
        xcol, ycol = ycol, xcol
        xlabel, ylabel = ylabel, xlabel
        xticks, yticks = yticks, xticks
        xticklabels, yticklabels = yticklabels, xticklabels

    def _relabel(frame, col, values, labels):
        # Map each unique value in col to a display string. Values without an
        # explicit label are shown as they are, but without unneeded decimals:
        # averaging turns e.g. 1 into 1.0.
        cats = sorted(frame[col].unique().to_list())
        mapping = {c: f"{c:.10g}" for c in cats}

        if labels is not None:
            in_data = values is not None and all(
                any(abs(c - v) < 1e-9 for c in cats) for v in values
            )
            if in_data:
                # Tick values are actual column values: match by value
                for v, label in zip(values, labels):
                    c = min(cats, key=lambda k: abs(k - v))
                    mapping[c] = label
            elif len(labels) == len(cats):
                # Column holds indices (or values the ticks don't match):
                # assign labels to cells in sorted order
                mapping = dict(zip(cats, labels))
            else:
                _logger.warning(
                    "%s: %d tick labels for %d cells, and tick values don't "
                    "match column values; using raw values",
                    col,
                    len(labels),
                    len(cats),
                )

        if len(set(mapping.values())) != len(mapping):
            _logger.warning(
                "%s: duplicate tick labels; cells with the same label will merge",
                col,
            )
        return frame.with_columns(
            pl.col(col).replace_strict(mapping, return_dtype=pl.String)
        )

    # Sort numerically BEFORE converting to strings: HoloViews keeps
    # first-appearance order for string categories.
    df = df.sort([xcol, ycol])
    df = _relabel(df, xcol, xticks, xticklabels)
    df = _relabel(df, ycol, yticks, yticklabels)

    # Plot heatmap, without showing the Z-value in each cell, which generally
    # obscures things more than it helps. Plus, statistical significance isn't
    # observable from a heatmap, so numerical values are kind of moot.
    plot = hv.HeatMap(df.to_pandas(), kdims=[xcol, ycol], vdims=[zcol])
    if backend == "matplotlib":
        plot.opts(show_values=False)

    # Add labels
    plot.opts(xlabel=xlabel)
    plot.opts(ylabel=ylabel)

    # Set fontsizes
    plot.opts(
        fontsize={
            "title": text_size["title"],
            "labels": text_size["xyz_label"],
            "ticks": text_size["tick_label"],
        }
    )

    # Add title
    plot.opts(title=title)

    if backend == "matplotlib":
        # Add colorbar.
        # 2025-07-08 [JRH]: backend_opts is a mpl-specific Workaround; doing
        # colorbar_opts={"label": ...} doesn't work for unknown reasons.
        plot.opts(colorbar=True, backend_opts={"colorbar.label": zlabel})

    graphutils.plot_save(plot, output_fpath, backend)

    _logger.debug(
        "Graph written to <batchroot>/%s",
        output_fpath.relative_to(pathset.batchroot),
    )
    return True


__all__ = ["generate_confusion", "generate_numeric"]
