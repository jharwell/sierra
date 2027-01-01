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
import networkx as nx
import holoviews as hv

# Project packages
from sierra.core import utils, config, storage
from . import pathset as _pathset, graphutils

_logger = logging.getLogger(__name__)


def generate(  # noqa: PLR0913
    pathset: _pathset.PathSet,
    input_stem: str,
    output_stem: str,
    medium: str,
    title: str,
    backend: str,
    layout: str,
    *,
    node_color_attr: tp.Optional[str] = None,
    node_size_attr: tp.Optional[str] = None,
    edge_color_attr: tp.Optional[str] = None,
    edge_weight_attr: tp.Optional[str] = None,
    edge_label_attr: tp.Optional[str] = None,
    large_text: bool = False,
) -> bool:
    """
    Generate a network (graph) plot from a ``.graphml`` file, using networkx.

    """
    graphutils.ensure_backend(backend)

    ofile_ext = graphutils.ofile_ext(backend)
    input_fpath = pathset.input_root / (input_stem + ".graphml")
    output_fpath = pathset.output_root / f"NW-{output_stem}.{ofile_ext}"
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

    # Read GraphML
    G = storage.graph_read(input_fpath, medium)

    # 2025-11-24 [JRH]: Sizing nodes according to their degree seems to give
    # good results/highlight interesting areas of graphs, and is a good default
    # when no size attribute is provided. The min/max are
    # empirically determined.
    if not node_size_attr:
        degrees = [G.degree[i] for i in G.nodes()]
        min_size, max_size = 10, 25
        min_degree, max_degree = min(degrees), max(degrees)
        for node in G.nodes():
            G.nodes[node]["size"] = min_size + (G.degree[node] - min_degree) / (
                max(max_degree - min_degree, 1)
            ) * (max_size - min_size)

        node_size_attr = "size"

    # Build plot and configure
    plot, pos = _build_plot(G, layout)

    plot.opts(
        node_size=node_size_attr,
        node_color=node_color_attr if node_color_attr else "gray",
        xaxis=None,
        yaxis=None,
    )
    if backend == "matplotlib":
        # Edges aren't drawn at all if edge_color is just the name of an attribute
        plot.opts(
            edge_color=hv.dim(edge_color_attr) if edge_color_attr else "black",
            edge_linewidth=edge_weight_attr if edge_weight_attr else 2,
        )
    else:
        plot.opts(
            edge_color=edge_color_attr if edge_color_attr else "black",
            edge_line_width=edge_weight_attr if edge_weight_attr else 2,
        )

    if backend == "matplotlib":
        plot.opts(
            fontsize={
                "title": text_size["title"],
                "labels": text_size["xyz_label"],
                "ticks": text_size["tick_label"],
            }
        )

    if edge_label_attr is not None:
        plot = plot * _build_edge_labels(G, pos, edge_label_attr)
        plot.opts(xaxis=None, yaxis=None)

    plot.opts(title=title)
    try:
        graphutils.plot_save(plot, output_fpath, backend)
    except Exception as e:
        _logger.warning("Failed to output plot: %s", e)

    _logger.debug(
        "Graph written to <batchroot>/%s",
        output_fpath.relative_to(pathset.batchroot),
    )
    return True


def _build_plot(G: nx.Graph, layout: str) -> tuple:
    # Create graph. The various networkx layout functions all return a mapping
    # of node -> position, but with differently-typed position values (ndarray
    # vs. plain tuple), so the common variable is annotated broadly.
    nxlayout: dict[tp.Any, tp.Any]
    if layout == "spring":
        # Keeping nodes this far apart makes small networks easy to read, but turns
        # large ones into a ball. Use the networkx default for those.
        k = 3.0 if len(G) <= 50 else None
        nxlayout = nx.spring_layout(G, k=k, iterations=100, seed=42, scale=5.0)
    elif layout == "spectral":
        nxlayout = nx.spectral_layout(G, scale=5.0)
    elif layout == "planar":
        nxlayout = nx.planar_layout(G, scale=5.0)
    elif layout == "spiral":
        nxlayout = nx.spiral_layout(G, scale=5.0)
    elif layout == "graphviz_dot":
        root = _find_root_node(G)
        nxlayout = nx.nx_agraph.graphviz_layout(G, prog="dot", root=root)
    elif layout == "graphviz_neato":
        root = _find_root_node(G)
        nxlayout = nx.nx_agraph.graphviz_layout(G, prog="neato", root=root)
    elif layout == "bfs":
        root = _find_root_node(G)
        nxlayout = nx.bfs_layout(G, root, scale=5.0)
    else:
        raise RuntimeError(f"Unknown layout '{layout}'. See docs for valid values.")

    return hv.Graph.from_networkx(G, nxlayout), nxlayout


def _build_edge_labels(G: nx.Graph, pos: dict, attr: str) -> hv.Labels:
    """Put the value of an attribute in the middle of each edge which has it."""
    labels = [
        ((pos[u][0] + pos[v][0]) / 2.0, (pos[u][1] + pos[v][1]) / 2.0, str(label))
        for u, v, label in G.edges(data=attr)
        if label is not None
    ]
    return hv.Labels(labels, kdims=["x", "y"], vdims="label")


def _find_root_node(G: nx.Graph):
    """
    Find the root node in a tree (both directed/undirected graphs).

    For directed graphs, root is the node with in-degree = 0.  For undirected
    graphs, root is the center node (minimum eccentricity)
    """

    # Check if it's a tree
    is_directed = G.is_directed()

    if is_directed:
        # Check if it's a directed tree (arborescence)
        if not nx.is_tree(G):
            _logger.error("Not a valid tree structure")
            return None

        # Find node with in-degree = 0 (no incoming edges)
        root_candidates = [node for node in G.nodes() if G.in_degree(node) == 0]

        if len(root_candidates) == 0:
            _logger.warning("No root found (no node with in-degree 0)")
            return None

        if len(root_candidates) > 1:
            _logger.warning("Multiple potential roots found: %s", root_candidates)
            return root_candidates[0]

        return root_candidates[0]

    # Undirected graph - find center
    if not nx.is_tree(G):
        _logger.warning("Not a valid tree structure")
        return None

    # Find center node(s) - node with minimum eccentricity
    center_nodes = nx.center(G)
    return center_nodes[0]  # Return first center node


__all__ = ["generate"]
