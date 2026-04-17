"""Review workflow tests for the public SABM benchmark package."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sabm_benchmark.review import (
    build_contract,
    default_review_bundle_root,
    rebuild_outputs,
    validate_bundle,
)


class ReviewWorkflowTests(unittest.TestCase):
    """Exercise the review-bundle build and validation workflow."""

    def test_review_ready_builds_outputs_from_sample_bundle(self) -> None:
        """Rebuilding from the bundled sample bundle should create outputs."""

        with tempfile.TemporaryDirectory() as tmp_dir:
            output_root = Path(tmp_dir) / "review"
            contract = build_contract(
                bundle_root=(
                    Path(__file__).resolve().parents[1]
                    / "sabm_benchmark"
                    / "sample_bundle"
                ),
                output_root=output_root,
                prompt_path=(
                    Path(__file__).resolve().parents[1]
                    / "prompts"
                    / "semantic_macro_trader_prompt.md"
                ),
            )

            build_checks = rebuild_outputs(contract)
            self.assertEqual(len(build_checks), 2)
            self.assertTrue(
                (output_root / "outputs" / "tables" / "role_summary.csv").exists()
            )
            self.assertTrue(
                (output_root / "outputs" / "figures" / "hormuz_quickcheck.png").exists()
            )

    def test_validate_bundle_reports_inventory_and_prompt(self) -> None:
        """Validation should report the prompt and sample artifacts as present."""

        with tempfile.TemporaryDirectory() as tmp_dir:
            contract = build_contract(
                bundle_root=(
                    Path(__file__).resolve().parents[1]
                    / "sabm_benchmark"
                    / "sample_bundle"
                ),
                output_root=Path(tmp_dir) / "review",
                prompt_path=(
                    Path(__file__).resolve().parents[1]
                    / "prompts"
                    / "semantic_macro_trader_prompt.md"
                ),
            )

            rebuild_outputs(contract)
            checks = validate_bundle(contract)

            self.assertGreaterEqual(len(checks), 4)
            self.assertTrue(
                any(check.name == "prompt" and check.status == "ok" for check in checks)
            )
            self.assertTrue(
                any(
                    check.name == "role_summary_input" and check.status == "ok"
                    for check in checks
                )
            )
            self.assertTrue(
                any(
                    check.name == "hormuz_quickcheck_figure"
                    and check.status == "ok"
                    and "Checksum" in check.message
                    for check in checks
                )
            )

    def test_review_bundle_builds_manuscript_facing_outputs(self) -> None:
        """The full review bundle should rebuild the manuscript-facing outputs."""

        with tempfile.TemporaryDirectory() as tmp_dir:
            contract = build_contract(
                bundle_root=default_review_bundle_root(),
                output_root=Path(tmp_dir) / "review",
                prompt_path=(
                    Path(__file__).resolve().parents[1]
                    / "prompts"
                    / "semantic_macro_trader_prompt.md"
                ),
            )

            checks = rebuild_outputs(contract)
            self.assertGreaterEqual(len(checks), 10)
            self.assertTrue(
                (
                    contract.output_root
                    / "outputs"
                    / "tables"
                    / "semantic_scored_panel_manuscript_matrix.csv"
                ).exists()
            )
            self.assertTrue(
                (
                    contract.output_root
                    / "outputs"
                    / "tables"
                    / "role_evidence_summary.csv"
                ).exists()
            )
            self.assertTrue(
                (
                    contract.output_root
                    / "outputs"
                    / "figures"
                    / "hormuz_cumulative_pnl.png"
                ).exists()
            )


if __name__ == "__main__":
    unittest.main()
