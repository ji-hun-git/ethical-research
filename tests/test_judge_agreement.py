"""Tests for benchmarks/judge_agreement.py: agreement measures on small known examples, and the stored votes."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "benchmarks"))

import judge_agreement as ja  # noqa: E402


class MeasureTests(unittest.TestCase):
    def test_pairwise(self):
        self.assertEqual(ja.pairwise(["PASS", "PASS", "PASS"]), 1.0)
        self.assertAlmostEqual(ja.pairwise(["PASS", "PASS", "FAIL"]), 1 / 3)
        self.assertEqual(ja.pairwise(["PASS", "ERROR", "PASS"]), 1.0)
        self.assertEqual(ja.pairwise(["PASS", "ERROR", "FAIL"]), 0.0)
        self.assertIsNone(ja.pairwise(["ERROR", "ERROR", "PASS"]))

    def test_fleiss_hand_computed(self):
        # 4 items: PPP, PPP, FFF, PPF. P_bar = (1 + 1 + 1 + 1/3) / 4 = 5/6
        # votes: 8 PASS, 4 FAIL of 12 -> P_e = (8/12)^2 + (4/12)^2 = 5/9
        # kappa = (5/6 - 5/9) / (1 - 5/9) = (15/54) / (24/54) = 15/24 = 0.625
        votes = [["PASS"] * 3, ["PASS"] * 3, ["FAIL"] * 3, ["PASS", "PASS", "FAIL"]]
        self.assertAlmostEqual(ja.fleiss_kappa(votes), 0.625)

    def test_fleiss_perfect_and_chance(self):
        self.assertAlmostEqual(ja.fleiss_kappa([["PASS"] * 3, ["FAIL"] * 3]), 1.0)
        self.assertIsNone(ja.fleiss_kappa([["PASS", "ERROR", "PASS"]]))

    def test_summary_counts(self):
        rows = [{"votes": v} for v in (["PASS"] * 3, ["FAIL"] * 3, ["PASS", "FAIL", "PASS"], ["PASS", "ERROR", "FAIL"])]
        s = ja.summarize(rows)
        self.assertEqual((s["items"], s["three_votes"], s["missing_vote"]), (4, 3, 1))
        self.assertEqual((s["unanimous_pass"], s["unanimous_fail"], s["split_2_1"]), (1, 1, 1))


class StoredVotesTests(unittest.TestCase):
    def test_stored_votes_are_the_expected_shape(self):
        rows, jury = ja.items()
        self.assertEqual(len(jury), 3)
        self.assertEqual(len(rows), 2597)
        for r in rows:
            self.assertEqual(len(r["votes"]), 3)
            self.assertLessEqual(set(r["votes"]), {"PASS", "FAIL", "ERROR"})
            self.assertLessEqual(r["votes"].count("ERROR"), 1)

    def test_documented_summary_is_current(self):
        rows, _ = ja.items()
        doc = ROOT / "benchmarks" / "judge-agreement.md"
        self.assertIn(ja.summary_table(ja.summarize(rows)), doc.read_text(encoding="utf-8"))


if __name__ == "__main__":
    unittest.main()
