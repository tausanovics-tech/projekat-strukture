"""Eksperimentalno poređenje DFS, BFS i A* na lavirintima različitih veličina."""

from __future__ import annotations

import csv
import statistics
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .algorithms import ALGORITHMS, run
from .maze import generate_maze

SIZES = (21, 41, 81, 121, 161, 201)
SEEDS = range(20)
REPEATS = 3
COLORS = {"DFS": "#4e79a7", "BFS": "#f28e2b", "A*": "#59a14f"}


def benchmark(loop_ratio: float, sizes=SIZES, seeds=SEEDS) -> list[dict]:
    rows = []
    for size in sizes:
        for seed in seeds:
            maze = generate_maze(size, seed=seed, loop_ratio=loop_ratio)
            optimal = None
            for name in ALGORITHMS:
                best = min((run(name, maze) for _ in range(REPEATS)), key=lambda r: r.time_ms)
                if name == "BFS":
                    optimal = best.path_length
                rows.append({
                    "loop_ratio": loop_ratio, "size": size, "seed": seed,
                    "open_cells": maze.open_cells(), "algorithm": name,
                    "time_ms": best.time_ms, "expanded": best.nodes_expanded,
                    "path_length": best.path_length,
                })
            for row in rows[-len(ALGORITHMS):]:
                row["optimal"] = int(row["path_length"] == optimal)
    return rows


def summarize(rows: list[dict]) -> list[dict]:
    out = []
    keys = sorted({(r["loop_ratio"], r["size"], r["algorithm"]) for r in rows},
                  key=lambda k: (k[0], k[1], list(ALGORITHMS).index(k[2])))
    for lr, size, name in keys:
        sel = [r for r in rows if (r["loop_ratio"], r["size"], r["algorithm"]) == (lr, size, name)]
        out.append({
            "loop_ratio": lr, "size": size, "algorithm": name,
            "open_cells": round(statistics.mean(r["open_cells"] for r in sel)),
            "time_ms": round(statistics.mean(r["time_ms"] for r in sel), 3),
            "expanded": round(statistics.mean(r["expanded"] for r in sel), 1),
            "path_length": round(statistics.mean(r["path_length"] for r in sel), 1),
            "optimal_pct": round(100 * statistics.mean(r["optimal"] for r in sel)),
        })
    return out


def write_csv(rows: list[dict], path: Path) -> None:
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def plot_metric(summary: list[dict], loop_ratio: float, metric: str, ylabel: str, path: Path) -> None:
    fig, ax = plt.subplots(figsize=(6.4, 3.8))
    for name in ALGORITHMS:
        sel = [s for s in summary if s["algorithm"] == name and s["loop_ratio"] == loop_ratio]
        ax.plot([s["size"] for s in sel], [s[metric] for s in sel], marker="o",
                color=COLORS[name], label=name, linewidth=2)
    ax.set_xlabel("Dimenzija lavirinta (n x n)")
    ax.set_ylabel(ylabel)
    ax.grid(alpha=0.3)
    ax.legend(frameon=False)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.tight_layout()
    fig.savefig(path, dpi=200)
    plt.close(fig)


def main(out_dir: str = "rezultati") -> None:
    out = Path(out_dir)
    out.mkdir(exist_ok=True)
    rows = benchmark(0.0) + benchmark(0.1)
    summary = summarize(rows)
    write_csv(rows, out / "mjerenja_sva.csv")
    write_csv(summary, out / "mjerenja_prosjek.csv")
    for lr, tag in ((0.0, "savrseni"), (0.1, "petlje")):
        plot_metric(summary, lr, "time_ms", "Prosječno vrijeme (ms)", out / f"vrijeme_{tag}.png")
        plot_metric(summary, lr, "expanded", "Prošireni čvorovi", out / f"prosireno_{tag}.png")
        plot_metric(summary, lr, "path_length", "Dužina puta (koraci)", out / f"duzina_{tag}.png")
    for s in summary:
        print(s)


if __name__ == "__main__":
    main()
