"""Reproducible, dependency-free timing experiment and SVG chart generator."""
from __future__ import annotations

import csv
import random
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
from courier_planner.algorithms import knapsack, nearest_neighbor_route, sort_parcels  # noqa: E402


def timed(callable_, repeats: int = 5) -> float:
    samples = []
    for _ in range(repeats):
        start = time.perf_counter()
        callable_()
        samples.append((time.perf_counter() - start) * 1000)
    return sorted(samples)[len(samples) // 2]


def make_graph(size: int):
    # A connected ring with a few deterministic shortcuts; distances are km.
    graph = {f"L{i}": [] for i in range(size)}
    edges = set()
    for i in range(size):
        edges.add(tuple(sorted((i, (i + 1) % size))))
    for i in range(0, size, 4):
        edges.add(tuple(sorted((i, (i + size // 2) % size))))
    for a, b in edges:
        distance = float(1 + ((a * 7 + b * 3) % 11))
        graph[f"L{a}"].append((f"L{b}", distance))
        graph[f"L{b}"].append((f"L{a}", distance))
    return graph


def write_chart(rows, target: Path):
    width, height, left, top = 780, 430, 75, 50
    plot_w, plot_h = 650, 290
    keys = [("sorting_ms", "Sorting"), ("knapsack_ms", "Knapsack DP"), ("route_ms", "Route planning")]
    max_y = max(max(r[k] for r in rows) for k, _ in keys) or 1
    colors = ["#3b82f6", "#f59e0b", "#10b981"]
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
             '<rect width="100%" height="100%" fill="#fffdf8"/>',
             '<style>text{font-family:Arial,sans-serif;fill:#263238}.small{font-size:12px}.title{font-size:20px;font-weight:bold}</style>',
             '<text x="75" y="28" class="title">Median runtime by workload size</text>']
    for tick in range(5):
        y = top + plot_h - tick * plot_h / 4
        val = max_y * tick / 4
        parts += [f'<line x1="{left}" y1="{y:.1f}" x2="{left+plot_w}" y2="{y:.1f}" stroke="#e8e4dc"/>',
                  f'<text x="{left-10}" y="{y+4:.1f}" text-anchor="end" class="small">{val:.2f}</text>']
    x_step = plot_w / max(1, len(rows) - 1)
    for i, row in enumerate(rows):
        x = left + i * x_step
        parts += [f'<text x="{x:.1f}" y="{top+plot_h+22}" text-anchor="middle" class="small">{row["items"]}</text>']
    for (key, label), color in zip(keys, colors):
        points = []
        for i, row in enumerate(rows):
            x = left + i * x_step
            y = top + plot_h - (row[key] / max_y * plot_h)
            points.append(f"{x:.1f},{y:.1f}")
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{color}"/>')
        parts.append(f'<polyline points="{" ".join(points)}" fill="none" stroke="{color}" stroke-width="2.5"/>')
    parts.append('<text x="400" y="415" text-anchor="middle" class="small">Workload size (number of parcels / graph locations)</text>')
    for i, ((_, label), color) in enumerate(zip(keys, colors)):
        x = 245 + i * 145
        parts += [f'<line x1="{x}" y1="385" x2="{x+22}" y2="385" stroke="{color}" stroke-width="3"/>',
                  f'<text x="{x+28}" y="389" class="small">{label}</text>']
    parts.append('</svg>')
    target.write_text("\n".join(parts), encoding="utf-8")


def main():
    rng = random.Random(17)
    rows = []
    # Keep the largest DP table intentionally moderate for a laptop demo.
    for size in (10, 30, 60, 100):
        parcels = [{"id": f"P{i}", "deadline": f"{8+i%10:02d}:{i%60:02d}",
                    "weight": rng.randint(1, 12), "value": rng.randint(1, 20)} for i in range(size)]
        graph = make_graph(size)
        rows.append({
            "items": size,
            "sorting_ms": timed(lambda: sort_parcels(parcels)),
            "knapsack_ms": timed(lambda: knapsack(parcels, size * 2)),
            "route_ms": timed(lambda: nearest_neighbor_route(graph, "L0", list(graph)[1:])),
        })
    output = ROOT / "results"
    output.mkdir(exist_ok=True)
    with (output / "benchmark.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows({k: (f"{v:.4f}" if isinstance(v, float) else v) for k, v in row.items()} for row in rows)
    write_chart(rows, output / "runtime_chart.svg")
    print("Saved results/benchmark.csv and results/runtime_chart.svg")
    print("Median runtime (ms):")
    for row in rows:
        print(f"  n={row['items']:>3}: sort {row['sorting_ms']:.4f} | DP {row['knapsack_ms']:.4f} | route {row['route_ms']:.4f}")


if __name__ == "__main__":
    main()
