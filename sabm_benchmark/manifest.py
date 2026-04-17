"""Manifest loading for the public SABM review bundle."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from sabm_benchmark.contracts import ArtifactSpec, OutputSpec


def load_json_document(path: Path) -> dict[str, Any]:
    """Return one validated JSON object from disk."""

    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict):
        raise ValueError(f"Expected an object at {path}.")
    return payload


def _coerce_artifact_spec(item: dict[str, Any]) -> ArtifactSpec:
    return ArtifactSpec(
        name=str(item["name"]).strip(),
        relative_path=str(item["relative_path"]).strip(),
        classification=str(item.get("classification", "git")).strip(),
        description=str(item.get("description", "")).strip(),
        expected_sha256=(
            None
            if item.get("expected_sha256") in (None, "")
            else str(item["expected_sha256"]).strip()
        ),
    )


def _coerce_output_spec(item: dict[str, Any]) -> OutputSpec:
    source_artifact = str(item.get("source_artifact", "")).strip()
    source_artifacts = tuple(
        str(value).strip()
        for value in item.get("source_artifacts", [])
        if str(value).strip()
    )
    return OutputSpec(
        name=str(item["name"]).strip(),
        source_artifact=source_artifact,
        output_path=str(item["output_path"]).strip(),
        kind=str(item.get("kind", "copy")).strip(),
        source_artifacts=source_artifacts,
        builder=str(item.get("builder", "copy")).strip(),
        description=str(item.get("description", "")).strip(),
        x_column=str(item.get("x_column", "")).strip(),
        line_column=str(item.get("line_column", "")).strip(),
        bar_column=str(item.get("bar_column", "")).strip(),
        title=str(item.get("title", "")).strip(),
        expected_sha256=(
            None
            if item.get("expected_sha256") in (None, "")
            else str(item["expected_sha256"]).strip()
        ),
    )


def load_artifact_inventory(path: Path) -> list[ArtifactSpec]:
    """Return the frozen artifact inventory declared by the bundle."""

    payload = load_json_document(path)
    artifacts = payload.get("artifacts", [])
    if not isinstance(artifacts, list):
        raise ValueError(f"Expected an artifacts list in {path}.")
    return [_coerce_artifact_spec(item) for item in artifacts if isinstance(item, dict)]


def load_output_map(path: Path) -> list[OutputSpec]:
    """Return the manuscript-facing output map declared by the bundle."""

    payload = load_json_document(path)
    outputs = payload.get("outputs", [])
    if not isinstance(outputs, list):
        raise ValueError(f"Expected an outputs list in {path}.")
    return [_coerce_output_spec(item) for item in outputs if isinstance(item, dict)]
