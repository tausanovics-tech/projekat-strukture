"""Crtanje lavirinta, posjećenih ćelija i pronađenog puta (matplotlib)."""

from __future__ import annotations

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

from .algorithms import SearchResult
from .maze import Maze

COLORS = ["#ffffff", "#1f2a36", "#b9d7f0", "#f28e2b", "#2ca02c", "#d62728"]
CMAP = ListedColormap(COLORS)


def to_array(maze: Maze, result: SearchResult | None = None) -> np.ndarray:
    grid = np.array(maze.walls, dtype=np.uint8)
    if result is not None:
        for r, c in result.visited_order:
            grid[r, c] = 2
        for r, c in result.path:
            grid[r, c] = 3
    grid[maze.start] = 4
    grid[maze.goal] = 5
    return grid


def draw(ax, maze: Maze, result: SearchResult | None = None, title: str = "") -> None:
    ax.imshow(to_array(maze, result), cmap=CMAP, vmin=0, vmax=5, interpolation="nearest")
    ax.set_xticks([])
    ax.set_yticks([])
    if result is not None and not title:
        title = (f"{result.algorithm}: put {result.path_length} koraka, "
                 f"prošireno {result.nodes_expanded} ćelija")
    ax.set_title(title, fontsize=11, pad=6)


def legend_handles() -> list[Patch]:
    labels = ["Prolaz", "Zid", "Posjećeno", "Pronađeni put", "Start", "Cilj"]
    return [Patch(facecolor=c, edgecolor="#888", label=l) for c, l in zip(COLORS, labels)]


def save_maze(maze: Maze, path: str) -> None:
    fig, ax = plt.subplots(figsize=(5, 5))
    draw(ax, maze, title=f"Lavirint {maze.height} x {maze.width}")
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def save_comparison(maze: Maze, results: list[SearchResult], path: str) -> None:
    """Crta rezultate više algoritama jedan pored drugog na istom lavirintu."""
    fig, axes = plt.subplots(1, len(results), figsize=(4.2 * len(results), 4.8))
    for ax, res in zip(np.atleast_1d(axes), results):
        draw(ax, maze, res, title=f"{res.algorithm} | put: {res.path_length} | "
                                  f"prošireno: {res.nodes_expanded}")
    fig.legend(handles=legend_handles(), loc="lower center", ncol=6, fontsize=9, frameon=False)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(path, dpi=200)
    plt.close(fig)
