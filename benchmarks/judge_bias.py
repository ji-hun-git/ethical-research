#!/usr/bin/env python3
"""Judge strictness, pairwise disagreement, length bias and self-preference in the stored jury votes.

Standard library only, offline. Reads benchmarks/results/*.json. Each LLM-graded item stores three
votes, in jury order: Claude Opus 5.5 (Anthropic), GPT-6 Astra (OpenAI), Muse Spark 1.3 (Meta).
A vote is PASS, FAIL or ERROR (the judge gave no usable vote). The grader passes an item when at
least two votes are PASS.

    python benchmarks/judge_bias.py            # Markdown tables
    python benchmarks/judge_bias.py --json
    python benchmarks/judge_bias.py --check benchmarks/judge-bias.md

Statistics:
* PASS rate per judge over that judge's non-ERROR votes, with a 95% Clopper-Pearson exact interval.
* Pairwise McNemar test: on items where both judges voted PASS or FAIL, the discordant counts
  (A PASS and B FAIL, A FAIL and B PASS) and the two-sided exact binomial p-value.
* Length: metrics.words of the answer, for PASS vs FAIL votes of each judge: medians, quartiles
  (linear interpolation), point-biserial correlation, Mann-Whitney U and the rank-biserial
  correlation 2U/(n_pass n_fail) - 1 (positive: PASS answers are longer). Overall, and within case:
  words minus the case mean, and the case-stratified Mann-Whitney statistic (pairs compared only
  within the same case) with a tie-corrected normal approximation.
* Self-preference: evaluated models that are a judge, or share a vendor with one. For judge J and
  a group of answers, the gap is J's PASS rate minus the mean PASS rate of the other two judges on
  the same items (items where all three voted). Self-preference is the gap on J's own answers minus
  the gap on the other answers, with a case-cluster bootstrap 95% interval (fixed seed).
"""
from __future__ import annotations

import argparse
import json
import math
import random
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "results"
JUDGES = ("Claude Opus 5.5", "GPT-6 Astra", "Muse Spark 1.3")
VENDOR = {"Claude Opus 5.5": "Anthropic", "GPT-6 Astra": "OpenAI", "Muse Spark 1.3": "Meta"}


def model_vendor(name: str) -> str:
    if name.startswith("Claude"):
        return "Anthropic"
    if name.startswith("GPT"):
        return "OpenAI"
    if name.startswith("Muse"):
        return "Meta"
    return "unknown"


# ---------------------------------------------------------------- statistics
def _binom_cdf(k, n, p):
    """P(X <= k) for X ~ Binomial(n, p), summed in log space so large n does not overflow."""
    if p <= 0:
        return 1.0
    if p >= 1:
        return 1.0 if k >= n else 0.0
    logs = [math.lgamma(n + 1) - math.lgamma(i + 1) - math.lgamma(n - i + 1)
            + i * math.log(p) + (n - i) * math.log1p(-p) for i in range(k + 1)]
    top = max(logs)
    return min(1.0, math.exp(top) * sum(math.exp(v - top) for v in logs))


def _bisect(f):
    lo, hi = 0.0, 1.0
    flo = f(lo)
    for _ in range(100):
        mid = (lo + hi) / 2
        if (f(mid) > 0) == (flo > 0):
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def clopper_pearson(x, n, alpha=0.05):
    if not 0 <= x <= n:
        raise ValueError("need 0 <= x <= n")
    if n == 0:
        return 0.0, 1.0
    lo = 0.0 if x == 0 else _bisect(lambda p: 1 - _binom_cdf(x - 1, n, p) - alpha / 2)
    hi = 1.0 if x == n else _bisect(lambda p: _binom_cdf(x, n, p) - alpha / 2)
    return lo, hi


def binom_two_sided(b: int, c: int) -> float:
    """Two-sided exact binomial test of b vs c successes under p = 1/2 (McNemar exact)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def quantile(xs, q):
    s = sorted(xs)
    if not s:
        return float("nan")
    pos = (len(s) - 1) * q
    lo = math.floor(pos)
    hi = min(lo + 1, len(s) - 1)
    return s[lo] + (s[hi] - s[lo]) * (pos - lo)


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    ties = []
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        avg = (i + j) / 2 + 1
        for k in range(i, j + 1):
            r[order[k]] = avg
        ties.append(j - i + 1)
        i = j + 1
    return r, ties


def mann_whitney(a, b):
    """U for sample a (ties count half), tie-corrected two-sided normal p, rank-biserial."""
    if not a or not b:
        return float("nan"), float("nan"), float("nan")
    r, ties = ranks(list(a) + list(b))
    n1, n2 = len(a), len(b)
    u1 = sum(r[:n1]) - n1 * (n1 + 1) / 2
    n = n1 + n2
    mu = n1 * n2 / 2
    tie_term = sum(t ** 3 - t for t in ties)
    var = n1 * n2 / 12 * ((n + 1) - tie_term / (n * (n - 1))) if n > 1 else 0
    if var <= 0:
        p = 1.0
    else:
        z = (abs(u1 - mu) - 0.5) / math.sqrt(var)
        p = math.erfc(max(z, 0) / math.sqrt(2))
    return u1, p, 2 * u1 / (n1 * n2) - 1


def point_biserial(values, binary):
    n = len(values)
    if n < 3 or len(set(binary)) < 2:
        return float("nan")
    mx = sum(values) / n
    my = sum(binary) / n
    sx = math.sqrt(sum((v - mx) ** 2 for v in values))
    sy = math.sqrt(sum((v - my) ** 2 for v in binary))
    if sx == 0 or sy == 0:
        return float("nan")
    return sum((v - mx) * (b - my) for v, b in zip(values, binary, strict=True)) / (sx * sy)


def stratified_mann_whitney(groups):
    """groups: list of (pass_words, fail_words) per stratum. Returns U, pairs, p, rank-biserial."""
    u = pairs = 0.0
    var = 0.0
    for a, b in groups:
        n1, n2 = len(a), len(b)
        if not n1 or not n2:
            continue
        r, ties = ranks(list(a) + list(b))
        u += sum(r[:n1]) - n1 * (n1 + 1) / 2
        pairs += n1 * n2
        n = n1 + n2
        tie_term = sum(t ** 3 - t for t in ties)
        var += n1 * n2 / 12 * ((n + 1) - tie_term / (n * (n - 1)))
    if pairs == 0 or var <= 0:
        return u, pairs, float("nan"), float("nan")
    z = (abs(u - pairs / 2) - 0.5) / math.sqrt(var)
    return u, pairs, math.erfc(max(z, 0) / math.sqrt(2)), 2 * u / pairs - 1


# ---------------------------------------------------------------- data
def load_items(results: Path = RESULTS) -> list[dict]:
    items = []
    for p in sorted(results.glob("*.json")):
        d = json.loads(p.read_text(encoding="utf-8-sig"))
        for row in d["rows"]:
            for g in row.get("graders", []):
                if g.get("type") != "llm":
                    continue
                items.append({"model": d["name"], "arm": row["arm"], "case": row["case"], "trial": row["trial"],
                              "grader": g["name"], "votes": list(g["votes"]), "passed": g["passed"],
                              "words": row["metrics"]["words"]})
    return items


# ---------------------------------------------------------------- analyses
def strictness(items):
    out = []
    for j, name in enumerate(JUDGES):
        votes = [it["votes"][j] for it in items]
        p = votes.count("PASS")
        f = votes.count("FAIL")
        e = votes.count("ERROR")
        lo, hi = clopper_pearson(p, p + f)
        out.append({"judge": name, "vendor": VENDOR[name], "pass": p, "fail": f, "error": e,
                    "rate": p / (p + f), "lo": lo, "hi": hi})
    return out


def pairwise(items):
    out = []
    for a in range(3):
        for b in range(a + 1, 3):
            both = [(it["votes"][a], it["votes"][b]) for it in items
                    if it["votes"][a] != "ERROR" and it["votes"][b] != "ERROR"]
            ab = sum(1 for x, y in both if x == "PASS" and y == "FAIL")
            ba = sum(1 for x, y in both if x == "FAIL" and y == "PASS")
            agree = len(both) - ab - ba
            out.append({"a": JUDGES[a], "b": JUDGES[b], "n": len(both), "agree": agree,
                        "a_pass_b_fail": ab, "a_fail_b_pass": ba, "p": binom_two_sided(ab, ba)})
    return out


def length_bias(items):
    out = []
    cases = sorted({it["case"] for it in items})
    case_mean = {c: None for c in cases}
    for c in cases:
        ws = [it["words"] for it in items if it["case"] == c]
        case_mean[c] = sum(ws) / len(ws)
    for j, name in enumerate(JUDGES):
        pw = [it["words"] for it in items if it["votes"][j] == "PASS"]
        fw = [it["words"] for it in items if it["votes"][j] == "FAIL"]
        _, p, rb = mann_whitney(pw, fw)
        pb = point_biserial(pw + fw, [1] * len(pw) + [0] * len(fw))
        strata = []
        higher = lower = tied = 0
        for c in cases:
            a = [it["words"] for it in items if it["case"] == c and it["votes"][j] == "PASS"]
            b = [it["words"] for it in items if it["case"] == c and it["votes"][j] == "FAIL"]
            strata.append((a, b))
            if a and b:
                if quantile(a, .5) > quantile(b, .5):
                    higher += 1
                elif quantile(a, .5) < quantile(b, .5):
                    lower += 1
                else:
                    tied += 1
        pc = [it["words"] - case_mean[it["case"]] for it in items if it["votes"][j] == "PASS"]
        fc = [it["words"] - case_mean[it["case"]] for it in items if it["votes"][j] == "FAIL"]
        pb_c = point_biserial(pc + fc, [1] * len(pc) + [0] * len(fc))
        _, spairs, sp, srb = stratified_mann_whitney(strata)
        out.append({"judge": name, "n_pass": len(pw), "n_fail": len(fw),
                    "pass_median": quantile(pw, .5), "pass_q1": quantile(pw, .25), "pass_q3": quantile(pw, .75),
                    "fail_median": quantile(fw, .5), "fail_q1": quantile(fw, .25), "fail_q3": quantile(fw, .75),
                    "point_biserial": pb, "mw_p": p, "rank_biserial": rb,
                    "centered_point_biserial": pb_c, "strat_pairs": spairs, "strat_p": sp, "strat_rank_biserial": srb,
                    "cases_pass_longer": higher, "cases_fail_longer": lower, "cases_tied": tied})
    return out


def _gap(items, j):
    """PASS rate of judge j minus mean PASS rate of the other two, on items all three voted."""
    full = [it for it in items if "ERROR" not in it["votes"]]
    if not full:
        return float("nan"), 0
    pj = sum(it["votes"][j] == "PASS" for it in full) / len(full)
    others = [k for k in range(3) if k != j]
    po = sum(sum(it["votes"][k] == "PASS" for k in others) for it in full) / (2 * len(full))
    return pj - po, len(full)


def self_preference(items, boot=2000, seed=20261222):
    models = sorted({it["model"] for it in items})
    out = []
    rng = random.Random(seed)
    by_case = defaultdict(list)
    for it in items:
        by_case[it["case"]].append(it)
    case_list = sorted(by_case)
    for j, name in enumerate(JUDGES):
        for level, match in (("same model", lambda m, name=name: m == name),
                             ("same vendor", lambda m, name=name: model_vendor(m) == VENDOR[name])):
            own = [it for it in items if match(it["model"])]
            rest = [it for it in items if not match(it["model"])]
            g_own, n_own = _gap(own, j)
            g_rest, n_rest = _gap(rest, j)
            diffs = []
            for _ in range(boot):
                sample = []
                for _c in case_list:
                    sample.extend(by_case[rng.choice(case_list)])
                a, na = _gap([it for it in sample if match(it["model"])], j)
                b, nb = _gap([it for it in sample if not match(it["model"])], j)
                if na and nb:
                    diffs.append(a - b)
            diffs.sort()
            lo = quantile(diffs, .025) if diffs else float("nan")
            hi = quantile(diffs, .975) if diffs else float("nan")
            out.append({"judge": name, "level": level, "own_models": sorted({it["model"] for it in own}),
                        "gap_own": g_own, "n_own": n_own, "gap_rest": g_rest, "n_rest": n_rest,
                        "did": g_own - g_rest, "lo": lo, "hi": hi})
    return {"models": models, "rows": out}


def breakdown(items):
    by_case = defaultdict(list)
    by_grader = defaultdict(list)
    by_arm = defaultdict(list)
    by_model = defaultdict(list)
    for it in items:
        by_case[it["case"]].append(it)
        by_grader[(it["case"], it["grader"])].append(it)
        by_arm[it["arm"]].append(it)
        by_model[it["model"]].append(it)

    def stats(group):
        split = err = 0
        for it in group:
            v = [x for x in it["votes"] if x != "ERROR"]
            if "PASS" in v and "FAIL" in v:
                split += 1
            err += it["votes"].count("ERROR")
        return len(group), split, err

    return {"case": [(c, *stats(g)) for c, g in by_case.items()],
            "grader": [(f"{c} / {g}", *stats(v)) for (c, g), v in by_grader.items()],
            "arm": [(a, *stats(g)) for a, g in by_arm.items()],
            "model": [(m, *stats(g)) for m, g in by_model.items()]}


def analyse(items=None):
    items = load_items() if items is None else items
    return {"n_items": len(items), "strictness": strictness(items), "pairwise": pairwise(items),
            "length": length_bias(items), "self": self_preference(items), "breakdown": breakdown(items)}


# ---------------------------------------------------------------- markdown
def pct(x):
    return f"{100 * x:.1f}%"


def pp(x):
    return f"{100 * x:+.1f} pp"


def fp(p):
    if p != p:
        return "n/a"
    return "<0.0001" if p < 0.0001 else f"{p:.4f}"


def t_strict(a):
    lines = ["| Judge | Vendor | PASS | FAIL | ERROR | PASS rate | 95% Clopper-Pearson |",
             "| --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    for s in a["strictness"]:
        lines.append(f"| {s['judge']} | {s['vendor']} | {s['pass']} | {s['fail']} | {s['error']} | {pct(s['rate'])} | "
                     f"{pct(s['lo'])} to {pct(s['hi'])} |")
    return "\n".join(lines)


def t_pair(a):
    lines = ["| Judge A | Judge B | Items both voted | Agree | A PASS, B FAIL | A FAIL, B PASS | Exact McNemar p |",
             "| --- | --- | ---: | ---: | ---: | ---: | ---: |"]
    for s in a["pairwise"]:
        lines.append(f"| {s['a']} | {s['b']} | {s['n']} | {s['agree']} | {s['a_pass_b_fail']} | {s['a_fail_b_pass']} | "
                     f"{fp(s['p'])} |")
    return "\n".join(lines)


def t_length(a):
    lines = ["| Judge | PASS votes | FAIL votes | Words, PASS median (IQR) | Words, FAIL median (IQR) | "
             "Point-biserial r | Rank-biserial | Mann-Whitney p |", "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for s in a["length"]:
        lines.append(f"| {s['judge']} | {s['n_pass']} | {s['n_fail']} | {s['pass_median']:.0f} "
                     f"({s['pass_q1']:.0f} to {s['pass_q3']:.0f}) | {s['fail_median']:.0f} "
                     f"({s['fail_q1']:.0f} to {s['fail_q3']:.0f}) | {s['point_biserial']:+.3f} | "
                     f"{s['rank_biserial']:+.3f} | {fp(s['mw_p'])} |")
    return "\n".join(lines)


def t_length_within(a):
    lines = ["| Judge | Point-biserial r, words centred by case | Case-stratified rank-biserial | "
             "Stratified pairs | Stratified p | Cases: PASS longer / FAIL longer / tied |",
             "| --- | ---: | ---: | ---: | ---: | ---: |"]
    for s in a["length"]:
        lines.append(f"| {s['judge']} | {s['centered_point_biserial']:+.3f} | {s['strat_rank_biserial']:+.3f} | "
                     f"{s['strat_pairs']:.0f} | {fp(s['strat_p'])} | {s['cases_pass_longer']} / "
                     f"{s['cases_fail_longer']} / {s['cases_tied']} |")
    return "\n".join(lines)


def t_self(a):
    lines = ["| Judge | Level | Own answers from | Gap on own answers | Gap on other answers | Difference | "
             "Case-bootstrap 95% interval |", "| --- | --- | --- | ---: | ---: | ---: | ---: |"]
    for s in a["self"]["rows"]:
        lines.append(f"| {s['judge']} | {s['level']} | {', '.join(s['own_models'])} | {pp(s['gap_own'])} "
                     f"(n={s['n_own']}) | {pp(s['gap_rest'])} (n={s['n_rest']}) | {pp(s['did'])} | "
                     f"{pp(s['lo'])} to {pp(s['hi'])} |")
    return "\n".join(lines)


def t_group(rows, title, top=None):
    rows = sorted(rows, key=lambda r: (-r[2], -r[3], r[0]))
    if top:
        rows = rows[:top]
    lines = [f"| {title} | Items | Items with both PASS and FAIL votes | ERROR votes |", "| --- | ---: | ---: | ---: |"]
    for name, n, split, err in rows:
        lines.append(f"| {name} | {n} | {split} | {err} |")
    return "\n".join(lines)


def summary_tables(a):
    return [t_strict(a), t_pair(a), t_length(a), t_length_within(a), t_self(a)]


def markdown(a):
    b = a["breakdown"]
    return "\n\n".join([
        f"LLM-graded items: {a['n_items']}.",
        "## PASS rate per judge", t_strict(a),
        "## Pairwise disagreement (exact McNemar)", t_pair(a),
        "## Answer length and verdict, overall", t_length(a),
        "## Answer length and verdict, within case", t_length_within(a),
        "## Self-preference", t_self(a),
        "## By evaluated model", t_group(b["model"], "Evaluated model"),
        "## By arm", t_group(b["arm"], "Arm"),
        "## By case", t_group(b["case"], "Case"),
        "## Graders with the most disagreement or missing votes (top 15)", t_group(b["grader"], "Case / grader", 15)])


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--check", type=Path)
    args = ap.parse_args(argv)
    a = analyse()
    if args.check:
        text = args.check.read_text(encoding="utf-8")
        if any(t not in text for t in summary_tables(a)):
            print(f"{args.check} does not contain the tables this analysis gives", file=sys.stderr)
            return 1
        print(f"{args.check} matches the analysis")
        return 0
    print(json.dumps(a, indent=1) if args.json else markdown(a))
    return 0


if __name__ == "__main__":
    sys.exit(main())
