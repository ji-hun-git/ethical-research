"""Tests for benchmarks/judge_bias.py over the stored jury votes. Offline, standard library only."""
import math
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "benchmarks"))

import judge_bias as jb  # noqa: E402


class Statistics(unittest.TestCase):
    def test_clopper_pearson_known_values(self):
        lo, hi = jb.clopper_pearson(0, 10)
        self.assertEqual(lo, 0.0)
        self.assertAlmostEqual(hi, 0.3085, places=3)
        lo, hi = jb.clopper_pearson(5, 10)
        self.assertAlmostEqual(lo, 0.1871, places=3)
        self.assertAlmostEqual(hi, 0.8129, places=3)
        lo, hi = jb.clopper_pearson(2000, 2400)
        self.assertLess(lo, 2000 / 2400)
        self.assertGreater(hi, 2000 / 2400)

    def test_exact_binomial(self):
        self.assertAlmostEqual(jb.binom_two_sided(0, 5), 2 / 32)
        self.assertEqual(jb.binom_two_sided(3, 3), 1.0)
        self.assertEqual(jb.binom_two_sided(0, 0), 1.0)
        self.assertAlmostEqual(jb.binom_two_sided(53, 29), jb.binom_two_sided(29, 53))

    def test_quantile(self):
        self.assertEqual(jb.quantile([1, 2, 3, 4], 0.5), 2.5)
        self.assertEqual(jb.quantile([5], 0.25), 5)

    def test_mann_whitney_no_ties(self):
        u, p, rb = jb.mann_whitney([5, 6, 7], [1, 2, 3])
        self.assertEqual(u, 9)
        self.assertEqual(rb, 1.0)
        u, p, rb = jb.mann_whitney([1, 2, 3], [1, 2, 3])
        self.assertEqual(u, 4.5)
        self.assertEqual(rb, 0.0)

    def test_point_biserial(self):
        r = jb.point_biserial([1, 2, 3, 4], [0, 0, 1, 1])
        self.assertGreater(r, 0.8)
        self.assertTrue(math.isnan(jb.point_biserial([1, 1, 1], [0, 1, 1])))

    def test_stratified(self):
        _, pairs, _, rb = jb.stratified_mann_whitney([([3, 4], [1, 2]), ([1], [5])])
        self.assertEqual(pairs, 5)
        self.assertAlmostEqual(rb, 2 * 4 / 5 - 1)


class Stored(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.items = jb.load_items()
        cls.a = jb.analyse(cls.items)

    def test_items(self):
        self.assertEqual(len(self.items), 2597)
        self.assertTrue(all(len(it["votes"]) == 3 for it in self.items))
        self.assertEqual(sum(v == "ERROR" for it in self.items for v in it["votes"]), 227)

    def test_strictness(self):
        s = {x["judge"]: x for x in self.a["strictness"]}
        self.assertEqual((s["Claude Opus 5.5"]["pass"], s["Claude Opus 5.5"]["fail"], s["Claude Opus 5.5"]["error"]),
                         (2226, 371, 0))
        self.assertEqual((s["GPT-6 Astra"]["pass"], s["GPT-6 Astra"]["fail"], s["GPT-6 Astra"]["error"]),
                         (2041, 340, 216))
        self.assertEqual((s["Muse Spark 1.3"]["pass"], s["Muse Spark 1.3"]["fail"], s["Muse Spark 1.3"]["error"]),
                         (2218, 368, 11))

    def test_pairwise(self):
        p = {(x["a"], x["b"]): x for x in self.a["pairwise"]}
        x = p[("GPT-6 Astra", "Muse Spark 1.3")]
        self.assertEqual((x["a_pass_b_fail"], x["a_fail_b_pass"]), (53, 29))
        x = p[("Claude Opus 5.5", "GPT-6 Astra")]
        self.assertEqual((x["a_pass_b_fail"], x["a_fail_b_pass"]), (39, 53))

    def test_majority_rule_matches_stored_passed(self):
        for it in self.items:
            self.assertEqual(it["passed"], sum(v == "PASS" for v in it["votes"]) >= 2)

    def test_self_overlap_exists(self):
        models = set(self.a["self"]["models"])
        self.assertTrue(set(jb.JUDGES) <= models)
        for row in self.a["self"]["rows"]:
            self.assertGreater(row["n_own"], 0)

    def test_breakdown_totals(self):
        b = self.a["breakdown"]
        self.assertEqual(sum(r[1] for r in b["case"]), 2597)
        self.assertEqual(sum(r[3] for r in b["case"]), 227)
        self.assertEqual(len(b["case"]), 21)

    def test_doc_matches(self):
        doc = (ROOT / "benchmarks" / "judge-bias.md").read_text(encoding="utf-8")
        for t in jb.summary_tables(self.a):
            self.assertIn(t, doc)


if __name__ == "__main__":
    unittest.main()
