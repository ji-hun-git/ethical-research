#!/usr/bin/env python3
"""Agreement between the three judges of the benchmark, from the stored votes (standard library only).

The benchmark in `benchmarks/results/*.json` grades every run with a jury of three models from three
vendors (Claude Opus 5.5, GPT-6 Astra, Muse Spark 1.3). Each LLM grader of each run stores the three
votes in jury order. This script reads those votes and reports, with no model calls:

* how many graded items there are, and how many have a missing vote (stored as ERROR);
* the split of the items with three votes: unanimous PASS (3-0), unanimous FAIL (0-3), and 2-1 splits;
* exact pairwise agreement: the share of judge pairs that gave the same vote, over all items;
* Fleiss' kappa for three raters and two categories, over the items with three votes;
* the same by model under test, by arm, by case and by grader, and each judge's PASS rate.

    python benchmarks/judge_agreement.py            # Markdown on stdout
    python benchmarks/judge_agreement.py --json     # the same numbers as JSON
    python benchmarks/judge_agreement.py --check benchmarks/judge-agreement.md
                                                    # exit 1 if that page does not contain the current summary

Definitions. Pairwise agreement for an item with votes v1, v2, v3 is the share of the three pairs
(v1,v2), (v1,v3), (v2,v3) whose votes are equal; for an item with one missing vote it is 1 if the two
remaining votes agree and 0 otherwise. Fleiss' kappa = (P_bar - P_e) / (1 - P_e), where P_bar is the
mean over items of (sum_j n_ij^2 - n) / (n (n - 1)), n = 3 votes, and P_e = sum_j p_j^2 with p_j the
share of all votes in category j.

Limits. Agreement is not correctness: three judges can agree and still be wrong, and there are no
human labels here to compare against. The judges are also models from the same families as some of
the models under test, which this script does not correct for.
"""
from __future__ import annotations

import argparse
import itertools
import json
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "benchmarks" / "results"


def items(results: Path = RESULTS) -> tuple[list[dict], list[str]]:
    out: list[dict] = []
    jury: list[str] = []
    for path in sorted(results.glob("*.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        if not jury:
            jury = list(data["jury"])
        elif list(data["jury"]) != jury:
            raise SystemExit(f"{path.name}: jury differs from the other files")
        for row in data["rows"]:
            for g in row.get("graders", []):
                if g.get("type") != "llm":
                    continue
                out.append({"model": data["name"], "case": row["case"], "arm": row["arm"],
                            "trial": row["trial"], "grader": g["name"], "votes": list(g["votes"])})
    return out, jury


def pairwise(votes: list[str]) -> float | None:
    valid = [v for v in votes if v != "ERROR"]
    pairs = list(itertools.combinations(valid, 2))
    if not pairs:
        return None
    return sum(a == b for a, b in pairs) / len(pairs)


def fleiss_kappa(vote_lists: list[list[str]]) -> float | None:
    rows = [v for v in vote_lists if len(v) == 3 and "ERROR" not in v]
    if not rows:
        return None
    n = 3
    cats = ("PASS", "FAIL")
    p_bar = sum((sum(v.count(c) ** 2 for c in cats) - n) / (n * (n - 1)) for v in rows) / len(rows)
    total = n * len(rows)
    p_e = sum((sum(v.count(c) for v in rows) / total) ** 2 for c in cats)
    if p_e == 1:
        return None
    return (p_bar - p_e) / (1 - p_e)


def summarize(rows: list[dict]) -> dict:
    full = [r for r in rows if "ERROR" not in r["votes"]]
    missing = len(rows) - len(full)
    unanimous_pass = sum(r["votes"].count("PASS") == 3 for r in full)
    unanimous_fail = sum(r["votes"].count("FAIL") == 3 for r in full)
    split = len(full) - unanimous_pass - unanimous_fail
    pair_all = [p for p in (pairwise(r["votes"]) for r in rows) if p is not None]
    pair_full = [pairwise(r["votes"]) for r in full]
    return {
        "items": len(rows),
        "three_votes": len(full),
        "missing_vote": missing,
        "unanimous_pass": unanimous_pass,
        "unanimous_fail": unanimous_fail,
        "split_2_1": split,
        "split_share": split / len(full) if full else None,
        "pairwise_three_votes": sum(pair_full) / len(pair_full) if pair_full else None,
        "pairwise_all_items": sum(pair_all) / len(pair_all) if pair_all else None,
        "fleiss_kappa": fleiss_kappa([r["votes"] for r in rows]),
    }


def grouped(rows: list[dict], key: str) -> list[tuple[str, dict]]:
    groups: dict[str, list[dict]] = defaultdict(list)
    for r in rows:
        groups[r[key]].append(r)
    return sorted(groups.items())


def judge_pairs(rows: list[dict], jury: list[str]) -> list[tuple[str, str, int, float]]:
    out = []
    for i, j in itertools.combinations(range(len(jury)), 2):
        both = [(r["votes"][i], r["votes"][j]) for r in rows if "ERROR" not in (r["votes"][i], r["votes"][j])]
        agree = sum(a == b for a, b in both) / len(both) if both else float("nan")
        out.append((jury[i], jury[j], len(both), agree))
    return out


def judge_pass_rates(rows: list[dict], jury: list[str]) -> list[tuple[str, int, float]]:
    out = []
    for i, name in enumerate(jury):
        votes = [r["votes"][i] for r in rows if r["votes"][i] != "ERROR"]
        out.append((name, len(votes), sum(v == "PASS" for v in votes) / len(votes) if votes else float("nan")))
    return out


def short(spec: str) -> str:
    return spec.split(":", 1)[-1].split("@", 1)[0]


def kappa(v: float | None) -> str:
    return "n/a" if v is None else f"{v:.3f}"


def pc(v: float | None) -> str:
    return "n/a" if v is None else f"{100 * v:.1f}%"


def summary_table(s: dict) -> str:
    lines = [
        "| Measure | Value |",
        "| --- | ---: |",
        f"| LLM-graded items | {s['items']} |",
        f"| Items with all three votes | {s['three_votes']} |",
        f"| Items with one missing vote (ERROR) | {s['missing_vote']} |",
        f"| Unanimous PASS (3-0) | {s['unanimous_pass']} |",
        f"| Unanimous FAIL (0-3) | {s['unanimous_fail']} |",
        f"| Split 2-1 | {s['split_2_1']} ({pc(s['split_share'])} of items with three votes) |",
        f"| Pairwise agreement, items with three votes | {pc(s['pairwise_three_votes'])} |",
        f"| Pairwise agreement, all items | {pc(s['pairwise_all_items'])} |",
        f"| Fleiss' kappa, items with three votes | {kappa(s['fleiss_kappa'])} |",
    ]
    return "\n".join(lines)


def group_table(rows: list[dict], key: str, label: str) -> str:
    lines = [f"| {label} | Items | Three votes | 3-0 PASS | 0-3 FAIL | 2-1 split | Pairwise agreement | Fleiss' kappa |",
             "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for name, grp in grouped(rows, key):
        s = summarize(grp)
        k = kappa(s["fleiss_kappa"])
        lines.append(f"| {name} | {s['items']} | {s['three_votes']} | {s['unanimous_pass']} | {s['unanimous_fail']} "
                     f"| {s['split_2_1']} | {pc(s['pairwise_three_votes'])} | {k} |")
    return "\n".join(lines)


def markdown(rows: list[dict], jury: list[str]) -> str:
    parts = ["## Summary", "", summary_table(summarize(rows)), ""]
    parts += ["## Judge pairs", "", "| Judge A | Judge B | Items both voted | Agreement |", "| --- | --- | ---: | ---: |"]
    for a, b, n, agree in judge_pairs(rows, jury):
        parts.append(f"| {short(a)} | {short(b)} | {n} | {pc(agree)} |")
    parts += ["", "## Each judge's PASS rate", "", "| Judge | Votes cast | PASS |", "| --- | ---: | ---: |"]
    for name, n, rate in judge_pass_rates(rows, jury):
        parts.append(f"| {short(name)} | {n} | {pc(rate)} |")
    for key, label in (("model", "Model under test"), ("arm", "Arm"), ("case", "Case"), ("grader", "Grader")):
        parts += ["", f"## By {label.lower()}", "", group_table(rows, key, label)]
    return "\n".join(parts)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--results", type=Path, default=RESULTS)
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--check", type=Path, help="exit 1 unless this page contains the current summary table")
    args = ap.parse_args(argv)
    rows, jury = items(args.results)
    if not rows:
        raise SystemExit(f"no graded items in {args.results}")
    if args.check:
        if summary_table(summarize(rows)) not in args.check.read_text(encoding="utf-8"):
            print(f"{args.check} does not contain the summary the stored votes give", file=sys.stderr)
            return 1
        print(f"{args.check} matches the stored votes")
        return 0
    if args.json:
        print(json.dumps({"jury": jury, "summary": summarize(rows),
                          "judge_pairs": judge_pairs(rows, jury),
                          "judge_pass_rates": judge_pass_rates(rows, jury),
                          **{f"by_{k}": dict(grouped_summary(rows, k)) for k in ("model", "arm", "case", "grader")}},
                         indent=1))
    else:
        print(markdown(rows, jury))
    return 0


def grouped_summary(rows: list[dict], key: str) -> list[tuple[str, dict]]:
    return [(name, summarize(grp)) for name, grp in grouped(rows, key)]


if __name__ == "__main__":
    sys.exit(main())
