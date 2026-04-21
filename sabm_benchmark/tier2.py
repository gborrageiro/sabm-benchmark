"""Tier 2 condition-artifact builders for the public SABM benchmark."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
import plotly.graph_objects as go

from sabm_benchmark.artifacts import ensure_parent_directory

PLOT_WIDTH = 1100
PLOT_HEIGHT = 620
PLOT_SCALE = 2

DISPLAY_LABELS = {
    "how-many-ships-transit-the-strait-of-hormuz-this-week-mar-10-16": (
        "Hormuz weekly transit"
    ),
    "how-many-ships-transit-the-strait-of-hormuz-this-week-mar-17-23": (
        "Hormuz weekly transit (Mar. 17-23)"
    ),
    "avg-of-ships-transiting-strait-of-hormuz-end-of-march": (
        "Hormuz end-March average transit"
    ),
    "military-action-against-iran-ends-on": "Iran military duration",
    "what-will-crude-oil-cl-settle-at-in-march": "March crude settlement",
    "vietnam-communist-party-general-secretary-election": "Vietnam party secretary",
    "fed-decision-in-december": "Fed December decision",
    "fed-decision-in-january": "Fed January decision",
    "what-day-will-trump-announce-fed-chair-nominee": "Fed Chair nominee date",
    "how-many-dissent-at-the-next-fed-meeting-265": "Fed dissent count",
    "texas-house-special-election-winner": "Texas special election",
    "portugal-presidential-election": "Portugal presidential election",
    "portugal-presidential-election-1st-round-winner": "Portugal 1st-round winner",
    "portugal-presidential-election-1st-round-2nd-place": (
        "Portugal 1st-round 2nd place"
    ),
    "which-party-holds-the-most-seats-after-argentina-deputies-election": (
        "Argentina deputies most seats"
    ),
}

OUTCOME_ORDER = {
    "semantic-positive": 0,
    "parity": 1,
    "no-trade": 2,
}

OUTCOME_COLOURS = {
    "semantic-positive": "#1f77b4",
    "parity": "#b8742a",
    "no-trade": "#7f7f7f",
}

TRADE_COLUMNS = (
    "semantic_n_trades",
    "signal_blend_n_trades",
    "zi_n_trades",
)


def _family_display_label(event_slug: str) -> str:
    """Return one short manuscript label for a scored family."""

    return DISPLAY_LABELS.get(event_slug, event_slug.replace("-", " ").title())


def _fallback_window_total(row: pd.Series) -> int:
    """Return the total count of pre-event and post-headline proxy windows."""

    return int(row["retained_directional_disclosures"]) + 1


def _fallback_window_label(
    fallback_count: int,
    possible_windows: int,
) -> str:
    """Return one compact fallback-window label for manuscript tables."""

    return f"{fallback_count}/{possible_windows}"


def _build_condition_summary_table(family_frame: pd.DataFrame) -> pd.DataFrame:
    """Return the compact manuscript Tier 2 condition summary table."""

    ordered = family_frame.assign(
        outcome_order=family_frame["outcome_label"].map(OUTCOME_ORDER).fillna(99),
        family_label=family_frame["event_slug"].map(_family_display_label),
    ).sort_values(
        ["outcome_order", "trade_activity_weighted_incorporation_ratio", "event_slug"],
        kind="stable",
    )
    summary_rows: list[dict[str, object]] = []
    for _, row in ordered.iterrows():
        fallback_total = _fallback_window_total(row)
        fallback_count = int(row["low_liquidity_fallback_count"])
        summary_rows.append(
            {
                "family_label": str(row["family_label"]),
                "outcome_label": str(row["outcome_label"]),
                "spillover_structure": str(row["spillover_structure"]),
                "retained_directional_disclosures": int(
                    row["retained_directional_disclosures"]
                ),
                "continuous_directness_score": round(
                    float(row["continuous_directness_score"]),
                    3,
                ),
                "first_headline_incorporation_ratio": round(
                    float(row["first_headline_incorporation_ratio"]),
                    3,
                ),
                "trade_activity_weighted_incorporation_ratio": round(
                    float(row["trade_activity_weighted_incorporation_ratio"]),
                    3,
                ),
                "high_incorporation_fraction": round(
                    float(row["high_incorporation_fraction"]),
                    3,
                ),
                "low_liquidity_fallback_count": fallback_count,
                "fallback_windows": _fallback_window_label(
                    fallback_count,
                    fallback_total,
                ),
                "headline_post_window_trade_count_mean": round(
                    float(row["headline_post_window_trade_count_mean"]),
                    3,
                ),
            }
        )
    return pd.DataFrame(summary_rows)


def _build_trade_active_condition_frame(family_frame: pd.DataFrame) -> pd.DataFrame:
    """Return only trade-active scored families from the Tier 2 matrix."""

    trade_columns = [
        column for column in TRADE_COLUMNS if column in family_frame.columns
    ]
    if not trade_columns:
        return family_frame.iloc[0:0].copy()
    trade_active = family_frame[trade_columns].fillna(0).max(axis=1).gt(0)
    return family_frame.loc[trade_active].reset_index(drop=True)


def _build_condition_figure(family_frame: pd.DataFrame) -> go.Figure:
    """Return the manuscript-ready Tier 2 condition figure."""

    trade_active_frame = _build_trade_active_condition_frame(family_frame)
    plot_frame = _build_condition_summary_table(trade_active_frame).assign(
        y_position=lambda frame: range(len(frame)),
    )
    if plot_frame.empty:
        raise ValueError("Condition figure requires at least one trade-active family.")
    category_labels = plot_frame["family_label"].tolist()

    segment_x: list[float | None] = []
    segment_y: list[int | None] = []
    annotation_text: list[str] = []
    for _, row in plot_frame.iterrows():
        segment_x.extend(
            [
                float(row["first_headline_incorporation_ratio"]),
                float(row["trade_activity_weighted_incorporation_ratio"]),
                None,
            ]
        )
        segment_y.extend([int(row["y_position"]), int(row["y_position"]), None])
        annotation_text.append(
            "dir "
            f"{float(row['continuous_directness_score']):.2f}"
            " | fb "
            f"{row['fallback_windows']}"
        )

    figure = go.Figure()
    figure.add_trace(
        go.Scatter(
            x=segment_x,
            y=segment_y,
            mode="lines",
            line={"color": "rgba(120,120,120,0.55)", "width": 2},
            hoverinfo="skip",
            name="Within-family span",
            showlegend=False,
        )
    )
    figure.add_trace(
        go.Scatter(
            x=plot_frame["first_headline_incorporation_ratio"],
            y=plot_frame["y_position"],
            mode="markers",
            marker={
                "size": 11,
                "color": "white",
                "line": {"color": "#1a1a1a", "width": 1.5},
                "symbol": "circle-open",
            },
            name="First retained headline",
            hovertemplate="%{y}: %{x:.2f}<extra></extra>",
        )
    )
    for outcome_label, colour in OUTCOME_COLOURS.items():
        outcome_frame = plot_frame[plot_frame["outcome_label"] == outcome_label]
        if outcome_frame.empty:
            continue
        figure.add_trace(
            go.Scatter(
                x=outcome_frame["trade_activity_weighted_incorporation_ratio"],
                y=outcome_frame["y_position"],
                mode="markers",
                marker={
                    "size": 12,
                    "color": colour,
                    "line": {"color": colour, "width": 1.2},
                    "symbol": "circle",
                },
                name=outcome_label,
                hovertemplate="%{y}: %{x:.2f}<extra></extra>",
            )
        )

    for _, row in plot_frame.iterrows():
        figure.add_annotation(
            x=1.07,
            y=int(row["y_position"]),
            xref="x",
            yref="y",
            text=annotation_text[int(row["y_position"])],
            showarrow=False,
            xanchor="left",
            font={"size": 11, "color": "#4d4d4d"},
        )

    figure.add_vline(x=0.2, line_dash="dot", line_color="rgba(70,70,70,0.45)")
    figure.add_vline(x=0.8, line_dash="dot", line_color="rgba(70,70,70,0.45)")
    figure.update_layout(
        title={
            "text": "Tier 2 condition analysis across trade-active scored families",
            "font": {"size": 15},
        },
        template="plotly_white",
        width=PLOT_WIDTH,
        height=PLOT_HEIGHT,
        margin={"l": 210, "r": 170, "t": 70, "b": 60},
        legend={"orientation": "h", "yanchor": "bottom", "y": 1.02, "x": 0.0},
    )
    figure.update_xaxes(
        title_text="Signed incorporation ratio (0 = room before pricing; 1 = mostly priced)",
        range=[0.0, 1.16],
        tickformat=".1f",
    )
    figure.update_yaxes(
        title_text="",
        tickvals=plot_frame["y_position"],
        ticktext=category_labels,
        autorange="reversed",
    )
    return figure


def write_condition_summary_table(source_path: Path, destination: Path) -> None:
    """Write the manuscript-ready Tier 2 summary table from the frozen matrix."""

    family_frame = pd.read_csv(source_path)
    summary_table = _build_condition_summary_table(family_frame)
    ensure_parent_directory(destination)
    summary_table.to_csv(destination, index=False)


def write_condition_figure(source_path: Path, destination: Path) -> None:
    """Write the manuscript-ready Tier 2 figure from the frozen family matrix."""

    family_frame = pd.read_csv(source_path)
    figure = _build_condition_figure(family_frame)
    ensure_parent_directory(destination)
    figure.write_image(
        str(destination),
        width=PLOT_WIDTH,
        height=PLOT_HEIGHT,
        scale=PLOT_SCALE,
    )
