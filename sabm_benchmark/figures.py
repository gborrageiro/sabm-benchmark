"""Minimal figure builders for the public SABM benchmark."""

from __future__ import annotations

import csv
from pathlib import Path

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

from sabm_benchmark.artifacts import ensure_parent_directory
from sabm_benchmark.contracts import OutputSpec


def build_line_bar_figure(
    source_csv: Path, destination: Path, spec: OutputSpec
) -> None:
    """Build one compact line-plus-bar figure from a CSV source file."""

    x_values: list[str] = []
    line_values: list[float] = []
    bar_values: list[float] = []

    with source_csv.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            x_values.append(str(row[spec.x_column]))
            line_values.append(float(row[spec.line_column]))
            bar_values.append(float(row[spec.bar_column]))

    ensure_parent_directory(destination)
    fig = Figure(figsize=(8.4, 4.8))
    FigureCanvasAgg(fig)
    ax_line = fig.add_subplot(111)
    ax_bar = ax_line.twinx()

    ax_line.plot(x_values, line_values, marker="o", color="#1f77b4", linewidth=2.0)
    ax_bar.bar(x_values, bar_values, color="#9ecae1", alpha=0.65)

    ax_line.set_title(spec.title or spec.name)
    ax_line.set_xlabel(spec.x_column)
    ax_line.set_ylabel(spec.line_column)
    ax_bar.set_ylabel(spec.bar_column)
    ax_line.tick_params(axis="x", rotation=45)
    fig.tight_layout()
    fig.savefig(destination, dpi=200)
