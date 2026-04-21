"""Review workflow tests for the public SABM benchmark package."""

from __future__ import annotations

import csv
import json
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
            report_path = output_root / "review_build_report.json"
            self.assertTrue(report_path.exists())
            report_payload = json.loads(report_path.read_text(encoding="utf-8"))
            self.assertFalse(Path(report_payload["bundle_root"]).is_absolute())
            self.assertFalse(Path(report_payload["output_root"]).is_absolute())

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
            extended_table = (
                contract.output_root
                / "outputs"
                / "tables"
                / "extended_data_table_1_family_inventory.csv"
            )
            self.assertTrue(extended_table.exists())
            extended_text = extended_table.read_text(encoding="utf-8")
            self.assertIn(
                "Hormuz weekly transit (Mar. 17-23)",
                extended_text,
            )
            self.assertIn("Hormuz end-March average transit", extended_text)

    def test_review_bundle_panel_spec_uses_relative_artifact_dirs(self) -> None:
        """The bundled panel spec should not contain machine-local artifact paths."""

        panel_spec_path = (
            default_review_bundle_root() / "data" / "panels" / "tier2_panel_spec.csv"
        )
        with panel_spec_path.open("r", encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))

        self.assertTrue(
            any(
                row["event_slug"]
                == "avg-of-ships-transiting-strait-of-hormuz-end-of-march"
                for row in rows
            )
        )
        self.assertTrue(
            any(
                row["event_slug"]
                == "how-many-ships-transit-the-strait-of-hormuz-this-week-mar-17-23"
                for row in rows
            )
        )
        for row in rows:
            artifact_dir = row["artifact_dir"]
            self.assertFalse(artifact_dir.startswith("/"))
            self.assertFalse(Path(artifact_dir).is_absolute())


if __name__ == "__main__":
    unittest.main()
