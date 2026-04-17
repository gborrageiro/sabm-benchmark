"""Hormuz manuscript figure builders for the public SABM benchmark."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import plotly.subplots as sp
import pyarrow.parquet as pq

from sabm_benchmark.artifacts import ensure_parent_directory

PLOT_WIDTH = 1000
PLOT_HEIGHT = 620
PLOT_SCALE = 2

BASELINE_COLOURS = {
    "semantic": "#1f77b4",
    "signal_blend": "#ff7f0e",
    "zi": "#7f7f7f",
}

BASELINE_LABELS = {
    "semantic": "Semantic (gpt-5.4-mini)",
    "signal_blend": "Signal-blend baseline",
    "zi": "ZI baseline",
}


def _write_png(figure: go.Figure, destination: Path) -> None:
    """Write one Plotly figure to disk as a PNG image."""

    ensure_parent_directory(destination)
    figure.write_image(
        str(destination),
        width=PLOT_WIDTH,
        height=PLOT_HEIGHT,
        scale=PLOT_SCALE,
    )


def _select_annotation_headlines(
    timeline: pd.DataFrame,
    n: int = 6,
) -> pd.DataFrame:
    """Return representative directional headlines spread across the window."""

    working = timeline.copy()
    working["abs_sentiment"] = working["sentiment"].abs()
    buckets = pd.cut(working["dt"].astype("int64"), bins=n, labels=False)
    return (
        working.assign(bucket=buckets)
        .sort_values("abs_sentiment", ascending=False)
        .groupby("bucket", sort=True)
        .first()
        .reset_index(drop=True)
        .sort_values("dt")
    )


def _build_market_vwap_figure(
    fills: pd.DataFrame,
    timeline: pd.DataFrame,
) -> go.Figure:
    """Return the manuscript VWAP figure for the Hormuz weekly-transit row."""

    working_fills = fills.copy()
    working_fills["date"] = working_fills["dt"].dt.date
    daily = (
        working_fills.groupby("date")
        .agg(vwap=("price", "mean"), count=("price", "count"))
        .reset_index()
    )
    daily["date_dt"] = pd.to_datetime(daily["date"])

    annotations = _select_annotation_headlines(timeline, n=6)

    figure = sp.make_subplots(
        rows=2,
        cols=1,
        shared_xaxes=True,
        row_heights=[0.72, 0.28],
        vertical_spacing=0.04,
    )
    figure.add_trace(
        go.Scatter(
            x=daily["date_dt"],
            y=daily["vwap"],
            mode="lines+markers",
            name="Daily VWAP",
            line={"color": "#1a1a2e", "width": 2.5},
            marker={"size": 6},
        ),
        row=1,
        col=1,
    )
    figure.add_trace(
        go.Bar(
            x=daily["date_dt"],
            y=daily["count"],
            name="Daily fills",
            marker_color="rgba(100,149,237,0.55)",
            showlegend=True,
        ),
        row=2,
        col=1,
    )

    colours = ["#c0392b", "#8e44ad", "#27ae60", "#e67e22", "#2980b9", "#16a085"]
    y_fractions = [0.94, 0.88, 0.94, 0.88, 0.94, 0.88]
    for index, (_, row) in enumerate(annotations.iterrows()):
        annotation_time: pd.Timestamp = row["dt"]
        annotation_date = annotation_time.normalize()
        colour = colours[index]
        label_number = index + 1
        figure.add_vline(
            x=annotation_date.value / 1e6,
            line_dash="dot",
            line_color=colour,
            line_width=1.4,
            opacity=0.75,
            row=1,
            col=1,
        )
        figure.add_annotation(
            x=annotation_date,
            y=y_fractions[index],
            yref="paper",
            text=f"<b>({label_number})</b>",
            showarrow=False,
            font={"size": 9, "color": colour},
            bgcolor="rgba(255,255,255,0.85)",
            bordercolor=colour,
            borderwidth=1,
        )

    figure.update_layout(
        title={
            "text": "Strait of Hormuz weekly-transit contract: price and activity (Mar 2026)",
            "font": {"size": 14},
        },
        template="plotly_white",
        width=PLOT_WIDTH,
        height=PLOT_HEIGHT,
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "x": 0.0},
        margin={"l": 65, "r": 20, "t": 70, "b": 55},
    )
    figure.update_yaxes(
        title_text="Implied probability (VWAP)",
        tickformat=".0%",
        row=1,
        col=1,
    )
    figure.update_yaxes(title_text="Daily fills", row=2, col=1)
    figure.update_xaxes(title_text="Date (UTC)", row=2, col=1)
    return figure


def _build_cumulative_pnl_figure(decisions: pd.DataFrame) -> go.Figure:
    """Return the manuscript cumulative PnL figure for the Hormuz row."""

    figure = go.Figure()
    all_times = sorted(decisions["signal_time"].unique())
    time_range = [
        pd.Timestamp(all_times[0], unit="s", tz="UTC"),
        pd.Timestamp(all_times[-1], unit="s", tz="UTC"),
    ]

    for baseline in ["semantic", "signal_blend", "zi"]:
        subset = decisions[decisions["baseline"] == baseline].copy()
        subset["dt"] = pd.to_datetime(subset["signal_time"], unit="s", utc=True)
        subset = subset.sort_values("dt")
        x_values = [time_range[0], *subset["dt"].tolist(), time_range[1]]
        y_values = subset["cumulative_latency_adjusted_pnl"].tolist()
        series = [0.0, *y_values, y_values[-1] if y_values else 0.0]
        figure.add_trace(
            go.Scatter(
                x=x_values,
                y=series,
                mode="lines",
                name=BASELINE_LABELS[baseline],
                line={
                    "color": BASELINE_COLOURS[baseline],
                    "width": 2.5,
                    "shape": "hv",
                },
            )
        )

    figure.add_hline(y=0.0, line_color="black", line_width=0.8, opacity=0.5)
    figure.update_layout(
        title={
            "text": (
                "Cumulative latency-adjusted PnL on the Hormuz weekly-transit"
                " contract (Mar 10-16 2026)"
            ),
            "font": {"size": 13},
        },
        template="plotly_white",
        width=PLOT_WIDTH,
        height=PLOT_HEIGHT,
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "x": 0.0},
        margin={"l": 70, "r": 20, "t": 80, "b": 60},
    )
    figure.update_xaxes(title_text="Date (UTC)", showgrid=True, zeroline=False)
    figure.update_yaxes(
        title_text="Cumulative PnL (USD, latency-adjusted)",
        tickprefix="$",
        showgrid=True,
        zeroline=False,
    )
    return figure


def build_hormuz_market_vwap_figure(
    source_paths: list[Path],
    destination: Path,
) -> None:
    """Build the Hormuz market VWAP figure from frozen replay artifacts."""

    fills_path, timeline_path, _ = source_paths
    fills = pq.read_table(fills_path).to_pandas()
    fills["dt"] = pd.to_datetime(fills["timestamp"], unit="s", utc=True)
    timeline = pd.read_csv(timeline_path)
    timeline["dt"] = pd.to_datetime(timeline["timestamp"], unit="s", utc=True)
    figure = _build_market_vwap_figure(fills, timeline)
    _write_png(figure, destination)


def build_hormuz_cumulative_pnl_figure(
    source_paths: list[Path],
    destination: Path,
) -> None:
    """Build the Hormuz cumulative PnL figure from frozen replay artifacts."""

    decisions_path = source_paths[-1]
    decisions = pd.read_csv(decisions_path)
    figure = _build_cumulative_pnl_figure(decisions)
    _write_png(figure, destination)
