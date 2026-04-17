"""CLI tests for the public SABM benchmark package."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from sabm_benchmark.cli import main


class CliTests(unittest.TestCase):
    """Exercise the public command-line entry points."""

    def test_quickcheck_command_runs(self) -> None:
        """Quickcheck should rebuild the bundled smoke-test outputs."""

        with tempfile.TemporaryDirectory() as tmp_dir:
            output_root = Path(tmp_dir) / "build"
            exit_code = main(["quickcheck", "--output-root", str(output_root)])
            self.assertEqual(exit_code, 0)
            self.assertTrue(
                (output_root / "outputs" / "figures" / "hormuz_quickcheck.png").exists()
            )

    def test_review_ready_command_runs(self) -> None:
        """Review-ready should rebuild the bundled manuscript-facing outputs."""

        with tempfile.TemporaryDirectory() as tmp_dir:
            output_root = Path(tmp_dir) / "build"
            exit_code = main(["review-ready", "--output-root", str(output_root)])
            self.assertEqual(exit_code, 0)
            self.assertTrue(
                (
                    output_root
                    / "outputs"
                    / "tables"
                    / "semantic_scored_panel_manuscript_matrix.csv"
                ).exists()
            )
            self.assertTrue(
                (
                    output_root / "outputs" / "figures" / "hormuz_market_vwap.png"
                ).exists()
            )


if __name__ == "__main__":
    unittest.main()
