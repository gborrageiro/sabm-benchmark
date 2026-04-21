"""Manuscript-table builders for the public SABM benchmark."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from sabm_benchmark.artifacts import ensure_parent_directory

SUMMARY_SUFFIX = "_gpt-5-4-mini_replay_summary.csv"
SEMANTIC_MODEL_LABEL = "gpt-5.4-mini"
SEMANTIC_PROVIDER = "openai"
SEMANTIC_MODEL = "gpt-5.4-mini"


@dataclass(frozen=True)
class CaseMetadata:
    """Static manuscript metadata for one scored family."""

    event_id: int
    event_title: str
    inventory_label: str
    matched_cached_articles: int
    text_substrate: str
    role: str


CASE_METADATA = {
    "how-many-ships-transit-the-strait-of-hormuz-this-week-mar-10-16": CaseMetadata(
        event_id=256927,
        event_title="How many ships transit the Strait of Hormuz this week? (Mar 10-16)",
        inventory_label="Hormuz weekly transit",
        matched_cached_articles=24593,
        text_substrate=(
            "24,593 matched articles; 76 retained directional disclosures; 73 eligible "
            "forecast windows"
        ),
        role="Direct semantic-win core row",
    ),
    "avg-of-ships-transiting-strait-of-hormuz-end-of-march": CaseMetadata(
        event_id=257025,
        event_title="Avg. # of ships transiting Strait of Hormuz end of March?",
        inventory_label="Hormuz end-March average transit",
        matched_cached_articles=24593,
        text_substrate=(
            "24,593 matched articles; 86 retained directional disclosures; 83 eligible "
            "forecast windows"
        ),
        role="Direct semantic-win extension row",
    ),
    "how-many-ships-transit-the-strait-of-hormuz-this-week-mar-17-23": CaseMetadata(
        event_id=277885,
        event_title="How many ships transit the Strait of Hormuz this week? (Mar 17-23)",
        inventory_label="Hormuz weekly transit (Mar. 17-23)",
        matched_cached_articles=24593,
        text_substrate=(
            "24,593 matched articles; 45 retained directional disclosures; 19 eligible "
            "forecast windows"
        ),
        role="Direct semantic-win extension row",
    ),
    "military-action-against-iran-ends-on": CaseMetadata(
        event_id=258891,
        event_title="Military action against Iran ends on...?",
        inventory_label="Military action duration",
        matched_cached_articles=24593,
        text_substrate="24,593 matched articles; 180 retained directional headlines",
        role="Direct high-activity near-parity row",
    ),
    "what-will-crude-oil-cl-settle-at-in-march": CaseMetadata(
        event_id=242350,
        event_title="What will Crude Oil (CL) settle at in March?",
        inventory_label="March crude oil settlement",
        matched_cached_articles=24593,
        text_substrate="24,593 matched articles; 214 retained directional headlines",
        role="Spillover parity row with semantic Brier edge",
    ),
    "vietnam-communist-party-general-secretary-election": CaseMetadata(
        event_id=160345,
        event_title="Vietnam Communist Party General Secretary Election",
        inventory_label="Vietnam general secretary",
        matched_cached_articles=502,
        text_substrate="502 matched articles; 12 directional headlines",
        role="External parity row",
    ),
    "texas-house-special-election-winner": CaseMetadata(
        event_id=41298,
        event_title="Texas House Special Election Winner",
        inventory_label="Texas House special election",
        matched_cached_articles=164,
        text_substrate="164 matched articles; 9 directional headlines",
        role="Small supplementary parity row",
    ),
    "fed-decision-in-december": CaseMetadata(
        event_id=35090,
        event_title="Fed decision in December?",
        inventory_label="Fed Dec. 2025 decision",
        matched_cached_articles=1479,
        text_substrate="1,479 cached articles; 25 directional windows",
        role="Macro-policy parity boundary row",
    ),
    "fed-decision-in-january": CaseMetadata(
        event_id=45883,
        event_title="Fed decision in January?",
        inventory_label="Fed Jan. 2026 decision",
        matched_cached_articles=1660,
        text_substrate="1,660 cached articles; 18 directional windows",
        role="Macro-policy stress-parity row",
    ),
    "portugal-presidential-election": CaseMetadata(
        event_id=34587,
        event_title="Portugal Presidential Election",
        inventory_label="Portugal presidential election",
        matched_cached_articles=356,
        text_substrate="356 matched articles; 2 late directional headlines",
        role="Late-information no-trade boundary",
    ),
    "what-day-will-trump-announce-fed-chair-nominee": CaseMetadata(
        event_id=139379,
        event_title="What day will Trump announce Fed Chair nominee?",
        inventory_label="Fed Chair nominee date",
        matched_cached_articles=8685,
        text_substrate="8,685 matched articles; 1 retained directional disclosure",
        role="Single-headline abstention boundary",
    ),
    "portugal-presidential-election-1st-round-winner": CaseMetadata(
        event_id=96539,
        event_title="Portugal Presidential Election: 1st Round Winner",
        inventory_label="Portugal 1st-round winner",
        matched_cached_articles=363,
        text_substrate="363 matched articles; 2 retained directional headlines",
        role="First-round abstention boundary",
    ),
    "which-party-holds-the-most-seats-after-argentina-deputies-election": CaseMetadata(
        event_id=17819,
        event_title="Which party holds the most seats after Argentina Deputies Election?",
        inventory_label="Argentina deputies most seats",
        matched_cached_articles=60,
        text_substrate="60 matched articles; 2 retained directional headlines",
        role="Election abstention boundary",
    ),
    "portugal-presidential-election-1st-round-2nd-place": CaseMetadata(
        event_id=96544,
        event_title="Portugal Presidential Election: 1st Round 2nd Place",
        inventory_label="Portugal 1st-round 2nd place",
        matched_cached_articles=399,
        text_substrate="399 matched articles; 2 retained directional headlines",
        role="First-round abstention boundary",
    ),
    "how-many-dissent-at-the-next-fed-meeting-265": CaseMetadata(
        event_id=67950,
        event_title="How many dissent at the next Fed meeting?",
        inventory_label="Fed dissent count",
        matched_cached_articles=8504,
        text_substrate="8,504 cached articles; 39 directional windows",
        role="Direct support parity row",
    ),
}

INVENTORY_ORDER = [
    "how-many-ships-transit-the-strait-of-hormuz-this-week-mar-10-16",
    "how-many-ships-transit-the-strait-of-hormuz-this-week-mar-17-23",
    "avg-of-ships-transiting-strait-of-hormuz-end-of-march",
    "military-action-against-iran-ends-on",
    "what-will-crude-oil-cl-settle-at-in-march",
    "vietnam-communist-party-general-secretary-election",
    "texas-house-special-election-winner",
    "fed-decision-in-december",
    "fed-decision-in-january",
    "portugal-presidential-election",
]


def _format_brier(value: float) -> str:
    """Return one manuscript-style Brier string."""

    if value < 0.01:
        return f"{value:.6f}"
    return f"{value:.4f}"


def _format_currency(value: float) -> str:
    """Return one manuscript-style currency string without grouping separators."""

    return f"{value:.2f}"


def _format_metric_triplet(
    label: str,
    trades: int,
    pnl: float,
    brier: float,
    *,
    include_dollar: bool,
) -> str:
    """Return one compact manuscript metric triplet."""

    pnl_text = _format_currency(pnl)
    if include_dollar:
        pnl_text = f"${pnl_text}"
    return f"{label} {trades} / {pnl_text} / {_format_brier(brier)}"


def _slug_from_summary_path(path: Path) -> str:
    """Return the event slug encoded in one family summary filename."""

    if not path.name.endswith(SUMMARY_SUFFIX):
        raise ValueError(f"Unexpected summary filename: {path.name}")
    return path.name.removesuffix(SUMMARY_SUFFIX)


def _load_summary_lookup(paths: list[Path]) -> dict[str, pd.DataFrame]:
    """Return one summary-frame lookup indexed by event slug."""

    lookup: dict[str, pd.DataFrame] = {}
    for path in paths:
        slug = _slug_from_summary_path(path)
        lookup[slug] = pd.read_csv(path)
    return lookup


def _baseline_row(summary_frame: pd.DataFrame, baseline: str) -> pd.Series:
    """Return the summary row for one baseline."""

    matches = summary_frame[summary_frame["baseline"] == baseline]
    if matches.empty:
        raise KeyError(f"Missing baseline {baseline}.")
    return matches.iloc[0]


def _metric_triplet_from_lookup(
    summary_lookup: dict[str, pd.DataFrame],
    slug: str,
    baseline: str,
    label: str,
    *,
    include_dollar: bool,
) -> str:
    """Return one formatted metric triplet from the summary lookup."""

    baseline_row = _baseline_row(summary_lookup[slug], baseline)
    return _format_metric_triplet(
        label,
        int(baseline_row["n_trades"]),
        float(baseline_row["latency_adjusted_pnl"]),
        float(baseline_row["brier_score"]),
        include_dollar=include_dollar,
    )


def _build_semantic_scored_panel_rows(
    source_paths: list[Path],
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return the wide manuscript matrix and long benchmark summary rows."""

    panel_spec_path = source_paths[0]
    summary_lookup = _load_summary_lookup(source_paths[1:])
    panel_spec = pd.read_csv(panel_spec_path)

    wide_rows: list[dict[str, object]] = []
    long_rows: list[dict[str, object]] = []

    for panel_order, (_, spec_row) in enumerate(panel_spec.iterrows(), start=1):
        slug = str(spec_row["event_slug"])
        metadata = CASE_METADATA[slug]
        summary_frame = summary_lookup[slug]
        semantic = _baseline_row(summary_frame, "semantic")
        signal_blend = _baseline_row(summary_frame, "signal_blend")
        zi = _baseline_row(summary_frame, "zi")

        wide_rows.append(
            {
                "event_id": metadata.event_id,
                "event_slug": slug,
                "event_title": metadata.event_title,
                "matched_cached_articles": metadata.matched_cached_articles,
                "outcome_label": str(spec_row["outcome_label"]),
                "spillover_structure": str(spec_row["spillover_structure"]),
                "semantic_model_label": SEMANTIC_MODEL_LABEL,
                "semantic_provider": SEMANTIC_PROVIDER,
                "semantic_model": SEMANTIC_MODEL,
                "semantic_brier_score": float(semantic["brier_score"]),
                "signal_blend_brier_score": float(signal_blend["brier_score"]),
                "zi_brier_score": float(zi["brier_score"]),
                "semantic_gross_pnl": float(semantic["gross_pnl"]),
                "signal_blend_gross_pnl": float(signal_blend["gross_pnl"]),
                "zi_gross_pnl": float(zi["gross_pnl"]),
                "semantic_latency_adjusted_pnl": float(
                    semantic["latency_adjusted_pnl"]
                ),
                "signal_blend_latency_adjusted_pnl": float(
                    signal_blend["latency_adjusted_pnl"]
                ),
                "zi_latency_adjusted_pnl": float(zi["latency_adjusted_pnl"]),
                "semantic_max_drawdown": float(semantic["max_drawdown"]),
                "signal_blend_max_drawdown": float(signal_blend["max_drawdown"]),
                "zi_max_drawdown": float(zi["max_drawdown"]),
                "semantic_mean_execution_latency_seconds": float(
                    semantic["mean_execution_latency_seconds"]
                ),
                "signal_blend_mean_execution_latency_seconds": float(
                    signal_blend["mean_execution_latency_seconds"]
                ),
                "zi_mean_execution_latency_seconds": float(
                    zi["mean_execution_latency_seconds"]
                ),
                "semantic_n_forecasts": int(semantic["n_forecasts"]),
                "signal_blend_n_forecasts": int(signal_blend["n_forecasts"]),
                "zi_n_forecasts": int(zi["n_forecasts"]),
                "semantic_n_trades": int(semantic["n_trades"]),
                "signal_blend_n_trades": int(signal_blend["n_trades"]),
                "zi_n_trades": int(zi["n_trades"]),
                "panel_order": panel_order,
            }
        )

        for baseline_name, baseline_row in [
            ("semantic", semantic),
            ("signal_blend", signal_blend),
            ("zi", zi),
        ]:
            long_rows.append(
                {
                    "event_id": metadata.event_id,
                    "event_slug": slug,
                    "event_title": metadata.event_title,
                    "matched_cached_articles": metadata.matched_cached_articles,
                    "outcome_label": str(spec_row["outcome_label"]),
                    "spillover_structure": str(spec_row["spillover_structure"]),
                    "baseline": baseline_name,
                    "n_forecasts": int(baseline_row["n_forecasts"]),
                    "brier_score": float(baseline_row["brier_score"]),
                    "n_trades": int(baseline_row["n_trades"]),
                    "gross_pnl": float(baseline_row["gross_pnl"]),
                    "latency_adjusted_pnl": float(baseline_row["latency_adjusted_pnl"]),
                    "mean_execution_latency_seconds": float(
                        baseline_row["mean_execution_latency_seconds"]
                    ),
                    "max_drawdown": float(baseline_row["max_drawdown"]),
                }
            )

    wide_frame = pd.DataFrame(wide_rows)
    long_frame = pd.DataFrame(long_rows)
    return wide_frame, long_frame


def write_semantic_scored_panel_manuscript_matrix(
    source_paths: list[Path],
    destination: Path,
) -> None:
    """Write the wide semantic scored-panel manuscript matrix to disk."""

    wide_frame, _ = _build_semantic_scored_panel_rows(source_paths)
    ensure_parent_directory(destination)
    wide_frame.to_csv(destination, index=False)


def write_semantic_scored_panel_benchmark_summary(
    source_paths: list[Path],
    destination: Path,
) -> None:
    """Write the long semantic scored-panel benchmark summary to disk."""

    _, long_frame = _build_semantic_scored_panel_rows(source_paths)
    ensure_parent_directory(destination)
    long_frame.to_csv(destination, index=False)


def write_extended_data_family_inventory(
    source_paths: list[Path],
    destination: Path,
) -> None:
    """Write the manuscript Extended Data Table 1 CSV."""

    summary_lookup = _load_summary_lookup(source_paths)
    rows: list[dict[str, str]] = []
    for slug in INVENTORY_ORDER:
        metadata = CASE_METADATA[slug]
        summary_frame = summary_lookup[slug]
        semantic = _baseline_row(summary_frame, "semantic")
        signal_blend = _baseline_row(summary_frame, "signal_blend")
        zi = _baseline_row(summary_frame, "zi")
        replay_outcome = "; ".join(
            [
                _format_metric_triplet(
                    "Sem.",
                    int(semantic["n_trades"]),
                    float(semantic["latency_adjusted_pnl"]),
                    float(semantic["brier_score"]),
                    include_dollar=False,
                ),
                _format_metric_triplet(
                    "SB",
                    int(signal_blend["n_trades"]),
                    float(signal_blend["latency_adjusted_pnl"]),
                    float(signal_blend["brier_score"]),
                    include_dollar=False,
                ),
                _format_metric_triplet(
                    "ZI",
                    int(zi["n_trades"]),
                    float(zi["latency_adjusted_pnl"]),
                    float(zi["brier_score"]),
                    include_dollar=False,
                ),
            ]
        )
        rows.append(
            {
                "case_label": metadata.inventory_label,
                "text_substrate": metadata.text_substrate,
                "replay_outcome": replay_outcome,
                "role": metadata.role,
            }
        )
    frame = pd.DataFrame(rows)
    ensure_parent_directory(destination)
    frame.to_csv(destination, index=False)


def write_role_evidence_summary(
    source_paths: list[Path],
    destination: Path,
) -> None:
    """Write the manuscript role-evidence summary table to disk."""

    summary_lookup = _load_summary_lookup(source_paths)

    direct_semantic_win = "; ".join(
        [
            _metric_triplet_from_lookup(
                summary_lookup,
                "how-many-ships-transit-the-strait-of-hormuz-this-week-mar-10-16",
                "semantic",
                "Semantic",
                include_dollar=True,
            ),
            _metric_triplet_from_lookup(
                summary_lookup,
                "how-many-ships-transit-the-strait-of-hormuz-this-week-mar-10-16",
                "signal_blend",
                "signal-blend",
                include_dollar=True,
            ),
            _metric_triplet_from_lookup(
                summary_lookup,
                "how-many-ships-transit-the-strait-of-hormuz-this-week-mar-10-16",
                "zi",
                "ZI",
                include_dollar=True,
            ),
        ]
    )

    military_action = "; ".join(
        [
            _metric_triplet_from_lookup(
                summary_lookup,
                "military-action-against-iran-ends-on",
                "semantic",
                "Sem.",
                include_dollar=True,
            ),
            _metric_triplet_from_lookup(
                summary_lookup,
                "military-action-against-iran-ends-on",
                "signal_blend",
                "SB",
                include_dollar=True,
            ),
            _metric_triplet_from_lookup(
                summary_lookup,
                "military-action-against-iran-ends-on",
                "zi",
                "ZI",
                include_dollar=True,
            ),
        ]
    )
    crude_settlement = "; ".join(
        [
            _metric_triplet_from_lookup(
                summary_lookup,
                "what-will-crude-oil-cl-settle-at-in-march",
                "semantic",
                "Sem.",
                include_dollar=True,
            ),
            _metric_triplet_from_lookup(
                summary_lookup,
                "what-will-crude-oil-cl-settle-at-in-march",
                "signal_blend",
                "SB",
                include_dollar=True,
            ),
            _metric_triplet_from_lookup(
                summary_lookup,
                "what-will-crude-oil-cl-settle-at-in-march",
                "zi",
                "ZI",
                include_dollar=True,
            ),
        ]
    )

    parity_cluster = (
        "Representative cases---"
        + "; ".join(
            [
                _metric_triplet_from_lookup(
                    summary_lookup,
                    "vietnam-communist-party-general-secretary-election",
                    "semantic",
                    "Vietnam: Sem.",
                    include_dollar=True,
                ),
                _metric_triplet_from_lookup(
                    summary_lookup,
                    "vietnam-communist-party-general-secretary-election",
                    "signal_blend",
                    "SB",
                    include_dollar=True,
                ),
                _metric_triplet_from_lookup(
                    summary_lookup,
                    "vietnam-communist-party-general-secretary-election",
                    "zi",
                    "ZI",
                    include_dollar=True,
                ),
                _metric_triplet_from_lookup(
                    summary_lookup,
                    "fed-decision-in-december",
                    "semantic",
                    "Fed December: Sem.",
                    include_dollar=True,
                ),
                _metric_triplet_from_lookup(
                    summary_lookup,
                    "fed-decision-in-december",
                    "signal_blend",
                    "SB",
                    include_dollar=True,
                ),
                _metric_triplet_from_lookup(
                    summary_lookup,
                    "fed-decision-in-december",
                    "zi",
                    "ZI",
                    include_dollar=True,
                ),
            ]
        )
        + (
            ". Texas and Fed January follow the same semantic--signal-blend "
            "parity pattern; see Extended Data Table 1."
        )
    )

    portugal_value = _metric_triplet_from_lookup(
        summary_lookup,
        "portugal-presidential-election",
        "semantic",
        "Portugal yields",
        include_dollar=True,
    ).replace("Portugal yields ", "")

    frame = pd.DataFrame(
        [
            {
                "role": "Direct semantic-positive cluster",
                "comparator_pattern": (
                    "Representative Mar. 10-16 row: "
                    f"{direct_semantic_win}. Additional direct wins: Mar. 17-23 and "
                    "end-of-March average transit; see Extended Data Table 1."
                ),
                "interpretation": (
                    "Three direct Hormuz shipping rows clear the joint PnL+Brier "
                    "criterion, so the positive evidence is now a small within-domain "
                    "cluster rather than a single anecdote."
                ),
            },
            {
                "role": "High-activity Iran support rows",
                "comparator_pattern": (
                    f"Military action: {military_action}. March crude: {crude_settlement}."
                ),
                "interpretation": (
                    "Richer event translation improves calibration, but not every "
                    "well-covered row becomes a large incremental PnL win once the "
                    "shared scaffold already captures much of the move."
                ),
            },
            {
                "role": "Parity cluster",
                "comparator_pattern": parity_cluster,
                "interpretation": (
                    "The fair comparator contract produces informative ties rather "
                    "than forcing every admissible case into a semantic-win or "
                    "semantic-loss story."
                ),
            },
            {
                "role": "Boundary and exclusion rows",
                "comparator_pattern": (
                    f"Portugal yields {portugal_value} for all baselines; Thailand "
                    "is screened out due to an insufficient text substrate; NJ-11 "
                    "fails the directional-disclosure gate; and Japan 2nd place is "
                    "excluded because its retained timeline is contaminated by "
                    "off-topic Vietnam headlines."
                ),
                "interpretation": (
                    "The admissibility gate and the no-trade label prevent "
                    "data-poor or mis-specified rows from being misread as model "
                    "failure."
                ),
            },
        ]
    )
    ensure_parent_directory(destination)
    frame.to_csv(destination, index=False)
