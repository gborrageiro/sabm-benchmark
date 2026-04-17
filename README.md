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
uv run sabm-benchmark validate
uv run sabm-benchmark review-ready --bundle-root /path/to/review-bundle --output-root build/review
```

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
- [sabm_benchmark/](sabm_benchmark/) contains the public CLI, manifest loaders, file helpers, and figure builder.
- [sabm_benchmark/sample_bundle/](sabm_benchmark/sample_bundle/) contains the bundled smoke-test bundle.
- [prompts/semantic_macro_trader_prompt.md](prompts/semantic_macro_trader_prompt.md) is the prompt-transparency surface.

## Quick start

1. Install Python 3.13 with `uv`.
2. Sync the development environment with `uv sync --dev`.
3. Run `uv run sabm-benchmark quickcheck` to rebuild the bundled smoke-test outputs.
4. Run `uv run sabm-benchmark review-ready --bundle-root <review-bundle> --output-root build/review` to rebuild the manuscript-facing outputs from a frozen review bundle.
5. Run `uv run sabm-benchmark validate --bundle-root <review-bundle> --output-root build/review` to check the rebuilt outputs against the manifest.

## Public artifact policy

- GitHub holds code, manifests, checksums, small summary CSV or JSON files,
	lightweight figures, tests, and the reviewer quick-start.
- Zenodo or release assets hold the larger frozen review dataset.
- The repository is kept below GitHub's recommended repository-size and object-size
	limits, and large generated outputs are not committed directly to git.

## Status

This repo is being built out as the review-ready public reference implementation.
The current implementation provides the canonical CLI, sample bundle, validation
path, and the public packaging contract. The full manuscript review bundle will be
added through the artifact pipeline described in the NMI plan.
