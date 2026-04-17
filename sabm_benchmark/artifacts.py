"""File and checksum helpers for the public SABM benchmark."""

from __future__ import annotations

import hashlib
import shutil
from pathlib import Path


def sha256_file(path: Path) -> str:
    """Return the SHA-256 digest for one file."""

    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def ensure_parent_directory(path: Path) -> None:
    """Create the parent directory for one output path if needed."""

    path.parent.mkdir(parents=True, exist_ok=True)


def copy_file(source: Path, destination: Path) -> None:
    """Copy one frozen artifact to a build destination."""

    ensure_parent_directory(destination)
    shutil.copy2(source, destination)
