# sabm-benchmark

Public reference implementation of the Semantic Agent-Based Modelling (SABM)
benchmark for evaluating language-conditioned decision agents under real-world
execution constraints.

## Review Contract

This repository is the reviewer-facing implementation of the manuscript workflow.
It is designed so that a reviewer can clone the repo, install Python via `uv`, and
reproduce the manuscript-facing outputs from frozen artifacts without an API key or
private data.

The canonical commands are:

```bash
uv python install 3.13
uv sync --dev
uv run sabm-benchmark quickcheck
uv run sabm-benchmark review-ready
uv run sabm-benchmark validate
```

`quickcheck` uses the bundled smoke bundle. `review-ready` and `validate` default
to the full frozen review bundle shipped with the public package.

## What ships here

- Replay and validation code for the public SABM contract.
- A prompt transparency surface at [prompts/semantic_macro_trader_prompt.md](prompts/semantic_macro_trader_prompt.md).
- A bundled minimal review bundle that powers `quickcheck`.
- Explicit checksums and visible validation for the bundled table and figure outputs.
- A MIT license in the repository root.

## What does not ship here

- Live trading code.
- Raw BigQuery or GDELT ingestion tooling.
- Internal execution optimizers or production trading infrastructure.

## Repository layout

- [pyproject.toml](pyproject.toml) defines the `uv` and packaging contract.
- [sabm_benchmark/](sabm_benchmark/) contains the public CLI, manifest loaders, review workflow, and manuscript builders.
- [sabm_benchmark/sample_bundle/](sabm_benchmark/sample_bundle/) contains the bundled smoke-test bundle.
- [sabm_benchmark/review_bundle/](sabm_benchmark/review_bundle/) contains the frozen manuscript review bundle and provenance manifest.
- [prompts/semantic_macro_trader_prompt.md](prompts/semantic_macro_trader_prompt.md) is the prompt-transparency surface.

## Quick start

1. Install Python 3.13 with `uv`.
2. Sync the development environment with `uv sync --dev`.
3. Run `uv run sabm-benchmark quickcheck` to rebuild the bundled smoke-test outputs.
4. Run `uv run sabm-benchmark review-ready` to rebuild the manuscript-facing outputs from the bundled frozen review bundle.
5. Run `uv run sabm-benchmark validate` to check the rebuilt outputs against the manifest.

## Manuscript output map

- Main-text role summary table: `outputs/tables/role_evidence_summary.csv`
- Extended Data Table 1: `outputs/tables/extended_data_table_1_family_inventory.csv`
- Tier 2 summary table: `outputs/tables/tier2_condition_summary.csv`
- Tier 2 figure: `outputs/figures/tier2_condition_summary.png`
- Hormuz market figure: `outputs/figures/hormuz_market_vwap.png`
- Hormuz cumulative PnL figure: `outputs/figures/hormuz_cumulative_pnl.png`
- Unified semantic scored-panel matrix: `outputs/tables/semantic_scored_panel_manuscript_matrix.csv`
- Unified semantic scored-panel benchmark summary: `outputs/tables/semantic_scored_panel_benchmark_summary.csv`
- Unified heuristic panel matrix: `outputs/tables/heuristic_panel_manuscript_matrix.csv`
- Unified heuristic benchmark summary: `outputs/tables/heuristic_panel_benchmark_summary.csv`
- Scored-panel spec and admissibility files: `outputs/supporting/`
- Bundle provenance manifest: `outputs/manifests/bundle_provenance.csv`

## Public artifact policy

- GitHub holds code, manifests, checksums, small summary CSV or JSON files,
	lightweight figures, tests, and the reviewer quick-start.
- Zenodo or release assets hold the larger frozen review dataset.
- The repository is kept below GitHub's recommended repository-size and object-size
	limits, and large generated outputs are not committed directly to git.

## Status

This repo is being built out as the review-ready public reference implementation.
The current implementation provides the canonical CLI, the smoke-test bundle, the
full frozen manuscript review bundle, checksum-backed validation, and the public
packaging contract.
