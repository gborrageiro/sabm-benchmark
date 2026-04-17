"""Core dataclasses for the public SABM reference implementation."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ArtifactSpec:
    """One frozen input artifact used by the public review bundle."""

    name: str
    relative_path: str
    classification: str
    description: str = ""
    expected_sha256: str | None = None


@dataclass(frozen=True)
class OutputSpec:
    """One manuscript-facing output derived from frozen artifacts."""

    name: str
    source_artifact: str
    output_path: str
    kind: str
    source_artifacts: tuple[str, ...] = ()
    builder: str = "copy"
    description: str = ""
    x_column: str = ""
    line_column: str = ""
    bar_column: str = ""
    title: str = ""
    expected_sha256: str | None = None


@dataclass(frozen=True)
class ReviewContract:
    """Resolved repository paths for one review-bundle build."""

    bundle_root: Path
    output_root: Path
    prompt_path: Path
    inventory_path: Path
    output_map_path: Path


@dataclass(frozen=True)
class ValidationCheck:
    """A single visible validation result."""

    name: str
    status: str
    message: str
