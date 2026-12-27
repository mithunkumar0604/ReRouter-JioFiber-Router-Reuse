"""Regression checks for the public USB-01 report claims.

Run from the repository root:
    python -B -m unittest discover -s experiments/usb-01 -p 'test_*.py'
"""
import re
import unittest
from pathlib import Path

REPORT = (Path(__file__).resolve().parent / "report.md").read_text(encoding="utf-8")


class ReportClaimsTests(unittest.TestCase):
    def test_issue_link_is_full_public_url(self):
        self.assertIn("](https://github.com/mithunkumar0604/ReRouter-JioFiber-Router-Reuse/issues/2)", REPORT)
        self.assertNotIn("](../../issues/2)", REPORT)

    def test_retrieval_is_separate_from_graphical_playback(self):
        self.assertIn("| Image retrieval and decode |", REPORT)
        self.assertIn("| Graphical media-player playback |", REPORT)
        self.assertNotIn("| Actual image playback |", REPORT)
        self.assertIn("retrieval/decode result, not a graphical media-player playback test", REPORT)

    def test_still_pending_controls_are_not_reported_as_tested(self):
        self.assertIn("| Safe removal and reinsertion after serving | **Pending** |", REPORT)
        self.assertIn("**Pending / not tested:**", REPORT)
        self.assertNotIn("Safe removal and reinsertion after serving | **Yes", REPORT)

    def test_visible_rendering_check_is_documented_without_publishing_a_screenshot(self):
        self.assertIn("### Visible-rendering check — direct from DMS (27 December)", REPORT)
        self.assertIn("four expected full-colour quadrant fills", REPORT)
        self.assertIn("directly confirms visible rendering from the router’s DLNA resource", REPORT)
        self.assertIn("screenshot is a local check and is not published", REPORT)

    def test_report_contains_no_network_identifiers_or_local_paths(self):
        self.assertIsNone(re.search(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", REPORT))
        self.assertIsNone(re.search(r"(?:[0-9a-f]{2}:){5}[0-9a-f]{2}", REPORT, re.I))
        self.assertNotIn("C:\\Users", REPORT)
        self.assertNotIn("192.168", REPORT)


if __name__ == "__main__":
    unittest.main()
