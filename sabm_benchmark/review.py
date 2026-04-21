"""Review-ready build and validation workflow for the public SABM benchmark."""

from __future__ import annotations

import json
import os
from dataclasses import dataclass
from pathlib import Path

from sabm_benchmark.artifacts import copy_file, sha256_file
from sabm_benchmark.contracts import (
    ArtifactSpec,
    OutputSpec,
    ReviewContract,
    ValidationCheck,
)
from sabm_benchmark.figures import build_line_bar_figure
from sabm_benchmark.hormuz import (
    build_hormuz_cumulative_pnl_figure,
    build_hormuz_market_vwap_figure,
)
from sabm_benchmark.manifest import load_artifact_inventory, load_output_map
from sabm_benchmark.tables import (
    write_extended_data_family_inventory,
    write_role_evidence_summary,
    write_semantic_scored_panel_benchmark_summary,
    write_semantic_scored_panel_manuscript_matrix,
)
from sabm_benchmark.tier2 import (
    write_condition_figure,
    write_condition_summary_table,
)


@dataclass(frozen=True)
class BuildSummary:
    """A compact summary of one review-bundle build."""

    contract: ReviewContract
    checks: tuple[ValidationCheck, ...]


def default_sample_bundle_root() -> Path:
    """Return the bundled sample review bundle root."""

    return Path(__file__).resolve().parent / "sample_bundle"


def default_review_bundle_root() -> Path:
    """Return the bundled full review bundle root."""

    return Path(__file__).resolve().parent / "review_bundle"


def build_contract(
    *,
    bundle_root: Path,
    output_root: Path,
    prompt_path: Path,
) -> ReviewContract:
    """Resolve the canonical file locations for one review build."""

    return ReviewContract(
        bundle_root=bundle_root,
        output_root=output_root,
        prompt_path=prompt_path,
        inventory_path=bundle_root / "manifests" / "artifact_inventory.json",
        output_map_path=bundle_root / "manifests" / "paper_output_map.json",
    )


def _artifact_index(artifacts: list[ArtifactSpec]) -> dict[str, ArtifactSpec]:
    return {artifact.name: artifact for artifact in artifacts}


def _source_artifact_names(output: OutputSpec) -> tuple[str, ...]:
    if output.source_artifacts:
        return output.source_artifacts
    return (output.source_artifact,)


def _resolve_source_paths(
    contract: ReviewContract,
    output: OutputSpec,
    inventory: dict[str, ArtifactSpec],
) -> list[Path]:
    source_paths: list[Path] = []
    for artifact_name in _source_artifact_names(output):
        if artifact_name not in inventory:
            raise KeyError(
                f"Output {output.name} refers to unknown artifact {artifact_name}."
            )
        source_spec = inventory[artifact_name]
        source_paths.append(contract.bundle_root / source_spec.relative_path)
    return source_paths


def _validate_checksum(path: Path, expected_sha256: str | None) -> ValidationCheck:
    if expected_sha256 is None:
        return ValidationCheck(path.name, "ok", "No expected checksum declared.")
    actual = sha256_file(path)
    if actual != expected_sha256:
        return ValidationCheck(
            path.name,
            "mismatch",
            f"Expected {expected_sha256}, found {actual}.",
        )
    return ValidationCheck(path.name, "ok", f"Checksum {actual} matches.")


def _validate_relative_bundle_path(name: str, path_text: str) -> ValidationCheck:
    candidate = Path(path_text)
    if candidate.is_absolute():
        return ValidationCheck(
            name,
            "mismatch",
            f"Bundle path must be relative, found absolute path {path_text}.",
        )
    return ValidationCheck(name, "ok", f"Bundle path {path_text} is relative.")


def _validate_embedded_metadata_paths(source_path: Path) -> list[ValidationCheck]:
    if source_path.name != "run_metadata.json":
        return []

    payload = json.loads(source_path.read_text(encoding="utf-8"))
    artifact_paths = payload.get("artifact_paths")
    if not isinstance(artifact_paths, dict):
        return []

    checks: list[ValidationCheck] = []
    for artifact_name, artifact_path in artifact_paths.items():
        checks.append(
            _validate_relative_bundle_path(
                f"{source_path.parent.name}_{artifact_name}_metadata_path",
                str(artifact_path),
            )
        )
    return checks


def _portable_report_path(path: Path) -> str:
    repo_root = Path(__file__).resolve().parents[1]
    return Path(os.path.relpath(path.resolve(), repo_root)).as_posix()


def validate_bundle(contract: ReviewContract) -> list[ValidationCheck]:
    """Validate the review-bundle inputs and any already-built outputs."""

    checks: list[ValidationCheck] = []

    if contract.prompt_path.exists():
        checks.append(
            ValidationCheck(
                "prompt",
                "ok",
                f"Prompt contract found at {contract.prompt_path}.",
            )
        )
    else:
        checks.append(
            ValidationCheck(
                "prompt",
                "missing",
                f"Prompt contract missing at {contract.prompt_path}.",
            )
        )

    if not contract.inventory_path.exists():
        checks.append(
            ValidationCheck(
                "artifact_inventory",
                "missing",
                f"Inventory missing at {contract.inventory_path}.",
            )
        )
        return checks

    if not contract.output_map_path.exists():
        checks.append(
            ValidationCheck(
                "paper_output_map",
                "missing",
                f"Output map missing at {contract.output_map_path}.",
            )
        )
        return checks

    inventory = _artifact_index(load_artifact_inventory(contract.inventory_path))
    for artifact in inventory.values():
        path_check = _validate_relative_bundle_path(
            f"{artifact.name}_path",
            artifact.relative_path,
        )
        checks.append(path_check)
        source_path = contract.bundle_root / artifact.relative_path
        if not source_path.exists():
            checks.append(
                ValidationCheck(
                    artifact.name,
                    "missing",
                    f"Artifact missing at {source_path}.",
                )
            )
            continue
        checksum_check = _validate_checksum(source_path, artifact.expected_sha256)
        checks.append(
            ValidationCheck(
                artifact.name,
                checksum_check.status,
                f"{artifact.classification}: {checksum_check.message}",
            )
        )
        checks.extend(_validate_embedded_metadata_paths(source_path))

    for output in load_output_map(contract.output_map_path):
        path_check = _validate_relative_bundle_path(
            f"{output.name}_path",
            output.output_path,
        )
        checks.append(path_check)
        destination = contract.output_root / output.output_path
        if not destination.exists():
            checks.append(
                ValidationCheck(
                    output.name,
                    "missing",
                    f"Output not yet built at {destination}.",
                )
            )
            continue
        checksum_check = _validate_checksum(destination, output.expected_sha256)
        checks.append(
            ValidationCheck(
                output.name,
                checksum_check.status,
                f"Built output present at {destination}. {checksum_check.message}",
            )
        )

    return checks


def _build_output(
    contract: ReviewContract,
    output: OutputSpec,
    inventory: dict[str, ArtifactSpec],
) -> ValidationCheck:
    source_paths = _resolve_source_paths(contract, output, inventory)
    destination = contract.output_root / output.output_path

    if output.kind == "copy":
        if len(source_paths) != 1:
            raise ValueError(f"Copy output {output.name} requires exactly one source.")
        copy_file(source_paths[0], destination)
    else:
        if output.kind == "figure":
            figure_builders = {
                "line_bar": lambda: build_line_bar_figure(
                    source_paths[0], destination, output
                ),
                "tier2_condition_figure": lambda: write_condition_figure(
                    source_paths[0], destination
                ),
                "hormuz_market_vwap": lambda: build_hormuz_market_vwap_figure(
                    source_paths, destination
                ),
                "hormuz_cumulative_pnl": lambda: build_hormuz_cumulative_pnl_figure(
                    source_paths, destination
                ),
            }
            builder = figure_builders.get(output.builder)
            if builder is None:
                raise ValueError(
                    f"Unsupported figure builder '{output.builder}' for {output.name}."
                )
            builder()
        elif output.kind == "table":
            table_builders = {
                "tier2_condition_table": lambda: write_condition_summary_table(
                    source_paths[0], destination
                ),
                "semantic_scored_panel_benchmark_summary": (
                    lambda: write_semantic_scored_panel_benchmark_summary(
                        source_paths, destination
                    )
                ),
                "semantic_scored_panel_manuscript_matrix": (
                    lambda: write_semantic_scored_panel_manuscript_matrix(
                        source_paths, destination
                    )
                ),
                "extended_data_family_inventory": (
                    lambda: write_extended_data_family_inventory(
                        source_paths, destination
                    )
                ),
                "role_evidence_summary": lambda: write_role_evidence_summary(
                    source_paths, destination
                ),
            }
            builder = table_builders.get(output.builder)
            if builder is None:
                raise ValueError(
                    f"Unsupported table builder '{output.builder}' for {output.name}."
                )
            builder()
        else:
            raise ValueError(
                f"Unsupported output kind '{output.kind}' for {output.name}."
            )

    checksum = sha256_file(destination)
    return ValidationCheck(output.name, "ok", f"Built {destination} ({checksum}).")


def rebuild_outputs(contract: ReviewContract) -> list[ValidationCheck]:
    """Rebuild all manuscript-facing outputs declared by the bundle."""

    if not contract.inventory_path.exists():
        raise FileNotFoundError(
            f"Missing artifact inventory: {contract.inventory_path}"
        )
    if not contract.output_map_path.exists():
        raise FileNotFoundError(f"Missing output map: {contract.output_map_path}")

    inventory = _artifact_index(load_artifact_inventory(contract.inventory_path))
    outputs = load_output_map(contract.output_map_path)
    contract.output_root.mkdir(parents=True, exist_ok=True)

    checks: list[ValidationCheck] = []
    for output in outputs:
        checks.append(_build_output(contract, output, inventory))

    build_report = {
        "bundle_root": _portable_report_path(contract.bundle_root),
        "output_root": _portable_report_path(contract.output_root),
        "outputs": [
            {
                "name": output.name,
                "source_artifact": output.source_artifact,
                "output_path": output.output_path,
                "kind": output.kind,
                "builder": output.builder,
            }
            for output in outputs
        ],
    }
    (contract.output_root / "review_build_report.json").write_text(
        json.dumps(build_report, indent=2, sort_keys=True),
        encoding="utf-8",
    )
    return checks


def quickcheck_contract(contract: ReviewContract) -> list[ValidationCheck]:
    """Run a compact build-and-validate pass for the bundled sample bundle."""

    rebuild_checks = rebuild_outputs(contract)
    validate_checks = validate_bundle(contract)
    return [*rebuild_checks, *validate_checks]
