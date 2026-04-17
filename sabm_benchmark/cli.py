"""Command-line entry point for the public SABM benchmark package."""

from __future__ import annotations

import argparse
from pathlib import Path

from sabm_benchmark.contracts import ValidationCheck
from sabm_benchmark.review import (
    build_contract,
    default_review_bundle_root,
    default_sample_bundle_root,
    quickcheck_contract,
    rebuild_outputs,
    validate_bundle,
)


def _add_common_arguments(
    parser: argparse.ArgumentParser,
    *,
    default_bundle_root: Path,
) -> None:
    parser.add_argument(
        "--bundle-root",
        type=Path,
        default=default_bundle_root,
        help="Root directory containing manifests, data, and prompt files.",
    )
    parser.add_argument(
        "--output-root",
        type=Path,
        default=Path("build") / "review",
        help="Destination directory for rebuilt manuscript-facing outputs.",
    )
    parser.add_argument(
        "--prompt-path",
        type=Path,
        default=Path("prompts") / "semantic_macro_trader_prompt.md",
        help="Path to the frozen semantic prompt contract.",
    )


def _format_checks(checks: list[ValidationCheck]) -> str:
    lines = []
    for check in checks:
        marker = {"ok": "[ok]", "missing": "[missing]", "mismatch": "[mismatch]"}.get(
            check.status,
            "[info]",
        )
        lines.append(f"{marker} {check.name}: {check.message}")
    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    """Return the top-level parser for the public CLI."""

    parser = argparse.ArgumentParser(prog="sabm-benchmark")
    subparsers = parser.add_subparsers(dest="command", required=True)

    quickcheck_parser = subparsers.add_parser(
        "quickcheck",
        help="Run the bundled smoke test against the sample review bundle.",
    )
    _add_common_arguments(
        quickcheck_parser,
        default_bundle_root=default_sample_bundle_root(),
    )

    validate_parser = subparsers.add_parser(
        "validate",
        help="Validate the review bundle and any existing rebuilt outputs.",
    )
    _add_common_arguments(
        validate_parser,
        default_bundle_root=default_review_bundle_root(),
    )

    review_ready_parser = subparsers.add_parser(
        "review-ready",
        help="Rebuild all manuscript-facing outputs from frozen artifacts.",
    )
    _add_common_arguments(
        review_ready_parser,
        default_bundle_root=default_review_bundle_root(),
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    """Run the SABM benchmark CLI."""

    parser = build_parser()
    args = parser.parse_args(argv)
    contract = build_contract(
        bundle_root=args.bundle_root,
        output_root=args.output_root,
        prompt_path=args.prompt_path,
    )

    if args.command == "quickcheck":
        checks = quickcheck_contract(contract)
        print(_format_checks(checks))
        return (
            0
            if not any(check.status in {"missing", "mismatch"} for check in checks)
            else 1
        )

    if args.command == "validate":
        checks = validate_bundle(contract)
        print(_format_checks(checks))
        statuses = {check.status for check in checks}
        if "missing" in statuses or "mismatch" in statuses:
            return 1
        return 0

    if args.command == "review-ready":
        build_checks = rebuild_outputs(contract)
        validate_checks = validate_bundle(contract)
        checks = [*build_checks, *validate_checks]
        print(_format_checks(checks))
        return 0 if all(check.status in {"ok", "skipped"} for check in checks) else 1

    raise ValueError(f"Unknown command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())
