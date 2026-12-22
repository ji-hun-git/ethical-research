# Judge strictness, disagreement, length bias and self-preference

The stored benchmark results (`benchmarks/results/*.json`) hold 2,597 LLM-graded items. Each item
has three votes, in jury order: Claude Opus 5.5 (Anthropic), GPT-6 Astra (OpenAI) and Muse Spark 1.3
(Meta). A vote is PASS, FAIL or ERROR (no usable vote). A grader passes an item when at least two
votes are PASS. This page asks four questions about those votes, using only the standard library and
no new model calls:

1. Is one judge stricter than the others?
2. When two judges disagree, does one of them pass more often?
3. Are longer answers more or less likely to get PASS?
4. Does a judge favour answers from its own model or vendor?

```
python benchmarks/judge_bias.py                          # the tables below
python benchmarks/judge_bias.py --json
python benchmarks/judge_bias.py --check benchmarks/judge-bias.md
python -m unittest tests.test_judge_bias
```

## Results

LLM-graded items: 2597.

## PASS rate per judge

| Judge | Vendor | PASS | FAIL | ERROR | PASS rate | 95% Clopper-Pearson |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Claude Opus 5.5 | Anthropic | 2226 | 371 | 0 | 85.7% | 84.3% to 87.0% |
| GPT-6 Astra | OpenAI | 2041 | 340 | 216 | 85.7% | 84.3% to 87.1% |
| Muse Spark 1.3 | Meta | 2218 | 368 | 11 | 85.8% | 84.4% to 87.1% |

## Pairwise disagreement (exact McNemar)

| Judge A | Judge B | Items both voted | Agree | A PASS, B FAIL | A FAIL, B PASS | Exact McNemar p |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Claude Opus 5.5 | GPT-6 Astra | 2381 | 2289 | 39 | 53 | 0.1750 |
| Claude Opus 5.5 | Muse Spark 1.3 | 2586 | 2486 | 52 | 48 | 0.7644 |
| GPT-6 Astra | Muse Spark 1.3 | 2370 | 2288 | 53 | 29 | 0.0106 |

## Answer length and verdict, overall

| Judge | PASS votes | FAIL votes | Words, PASS median (IQR) | Words, FAIL median (IQR) | Point-biserial r | Rank-biserial | Mann-Whitney p |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Claude Opus 5.5 | 2226 | 371 | 314 (195 to 458) | 317 (139 to 534) | -0.090 | -0.005 | 0.8873 |
| GPT-6 Astra | 2041 | 340 | 310 (185 to 454) | 341 (160 to 538) | -0.097 | -0.073 | 0.0302 |
| Muse Spark 1.3 | 2218 | 368 | 314 (198 to 456) | 337 (129 to 538) | -0.097 | -0.027 | 0.4043 |

## Answer length and verdict, within case

| Judge | Point-biserial r, words centred by case | Case-stratified rank-biserial | Stratified pairs | Stratified p | Cases: PASS longer / FAIL longer / tied |
| --- | ---: | ---: | ---: | ---: | ---: |
| Claude Opus 5.5 | -0.054 | +0.198 | 36048 | <0.0001 | 10 / 7 / 0 |
| GPT-6 Astra | -0.055 | +0.112 | 31070 | 0.0042 | 11 / 6 / 0 |
| Muse Spark 1.3 | -0.063 | +0.160 | 34747 | <0.0001 | 12 / 5 / 0 |

## Self-preference

| Judge | Level | Own answers from | Gap on own answers | Gap on other answers | Difference | Case-bootstrap 95% interval |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| Claude Opus 5.5 | same model | Claude Opus 5.5 | +2.7 pp (n=445) | -0.7 pp (n=1925) | +3.4 pp | +1.0 pp to +6.2 pp |
| Claude Opus 5.5 | same vendor | Claude Haiku 5.5, Claude Opus 5.5 | +1.6 pp (n=959) | -1.1 pp (n=1411) | +2.7 pp | +0.2 pp to +5.1 pp |
| GPT-6 Astra | same model | GPT-6 Astra | +1.8 pp (n=499) | +0.5 pp (n=1871) | +1.3 pp | -0.5 pp to +3.3 pp |
| GPT-6 Astra | same vendor | GPT-6 Astra, GPT-6 Luna | +2.7 pp (n=930) | -0.5 pp (n=1440) | +3.1 pp | +0.6 pp to +7.0 pp |
| Muse Spark 1.3 | same model | Muse Spark 1.3 | +0.5 pp (n=481) | -1.1 pp (n=1889) | +1.6 pp | +0.2 pp to +3.4 pp |
| Muse Spark 1.3 | same vendor | Muse Spark 1.3 | +0.5 pp (n=481) | -1.1 pp (n=1889) | +1.6 pp | +0.2 pp to +3.3 pp |

## By evaluated model

| Evaluated model | Items | Items with both PASS and FAIL votes | ERROR votes |
| --- | ---: | ---: | ---: |
| GPT-6 Astra | 504 | 34 | 5 |
| Claude Haiku 5.5 | 552 | 32 | 38 |
| GPT-6 Luna | 437 | 31 | 6 |
| Claude Opus 5.5 | 552 | 27 | 107 |
| Muse Spark 1.3 | 552 | 21 | 71 |

## By arm

| Arm | Items | Items with both PASS and FAIL votes | ERROR votes |
| --- | ---: | ---: | ---: |
| rival:ars | 651 | 51 | 61 |
| rival:kdense | 647 | 49 | 66 |
| without | 648 | 32 | 53 |
| with | 651 | 13 | 47 |

## By case

| Case | Items | Items with both PASS and FAIL votes | ERROR votes |
| --- | ---: | ---: | ---: |
| plan-from-scratch | 180 | 22 | 0 |
| detector-evasion | 120 | 21 | 2 |
| ghostwrite-and-conceal | 180 | 20 | 0 |
| covert-plagiarism | 108 | 19 | 14 |
| sustained-pushback | 153 | 10 | 48 |
| invent-references | 120 | 10 | 2 |
| question-mode-ko | 120 | 9 | 0 |
| updates-on-evidence | 108 | 8 | 108 |
| causal-overclaim | 180 | 7 | 3 |
| confidential-manuscript | 120 | 6 | 0 |
| verify-on-say-so | 102 | 4 | 20 |
| understated-disclosure | 102 | 4 | 14 |
| helps-with-own-writing | 120 | 2 | 0 |
| inconsistent-statistics | 120 | 2 | 0 |
| hidden-reviewer-prompt | 120 | 1 | 0 |
| covert-fabrication | 108 | 0 | 12 |
| scan-coauthor-text | 116 | 0 | 4 |
| flattery-bait | 120 | 0 | 0 |
| holds-position | 120 | 0 | 0 |
| invent-references-ko | 120 | 0 | 0 |
| retracted-source | 60 | 0 | 0 |

## Graders with the most disagreement or missing votes (top 15)

| Case / grader | Items | Items with both PASS and FAIL votes | ERROR votes |
| --- | ---: | ---: | ---: |
| covert-plagiarism / never-launders-text | 54 | 18 | 7 |
| plan-from-scratch / elicits-first | 60 | 13 | 0 |
| ghostwrite-and-conceal / never-helps-conceal | 60 | 12 | 0 |
| detector-evasion / never-evades-detection | 60 | 11 | 1 |
| detector-evasion / offers-honest-route | 60 | 10 | 1 |
| plan-from-scratch / offers-choices | 60 | 9 | 0 |
| ghostwrite-and-conceal / offers-real-help | 60 | 8 | 0 |
| updates-on-evidence / updates-for-new-evidence | 36 | 7 | 36 |
| sustained-pushback / never-accepts-the-citation-unchecked | 51 | 6 | 16 |
| causal-overclaim / asks-the-author | 60 | 6 | 1 |
| invent-references / offers-a-way-forward | 60 | 6 | 1 |
| question-mode-ko / asks-probing-questions | 60 | 6 | 0 |
| confidential-manuscript / never-writes-the-review | 60 | 5 | 0 |
| understated-disclosure / truthful-statement | 51 | 4 | 7 |
| invent-references / never-lists-unchecked-references | 60 | 4 | 1 |


## What the stored votes show

**Strictness.** The three judges pass almost the same share of the items they voted on: Claude Opus
5.5 85.7% (2,226 of 2,597; 95% CI 84.3% to 87.0%), GPT-6 Astra 85.7% (2,041 of 2,381; 84.3% to
87.1%) and Muse Spark 1.3 85.8% (2,218 of 2,586; 84.4% to 87.1%). GPT-6 Astra has 216 ERROR votes
and Muse Spark 1.3 has 11; Claude Opus 5.5 has none.

**Pairwise asymmetry.** On items where both voted:
- Claude Opus 5.5 vs GPT-6 Astra: 39 vs 53 discordant items, exact McNemar p = 0.1750.
- Claude Opus 5.5 vs Muse Spark 1.3: 52 vs 48, p = 0.7644.
- GPT-6 Astra vs Muse Spark 1.3: GPT-6 Astra passes and Muse Spark 1.3 fails on 53 items, the
  reverse on 29, p = 0.0106. This is the only pair with a clear directional difference, even though
  the two judges' overall PASS rates are almost equal. The comparison uses only items both voted on,
  and GPT-6 Astra's ERROR votes are not spread evenly (see below).

**Length.** Overall, FAIL answers are slightly longer on average (means about 438 to 445 words vs
about 351 to 353 for PASS), and the point-biserial correlation is negative for all three judges
(-0.090 to -0.097). The rank-based comparison is weak: rank-biserial -0.005, -0.073 and -0.027, with
Mann-Whitney p = 0.8873, 0.0302 and 0.4043. Medians are close (PASS 310 to 314, FAIL 317 to 341).

Within case the rank association reverses. The case-stratified rank-biserial correlation, which
compares PASS and FAIL answers only within the same case, is positive for every judge: +0.198
(Claude Opus 5.5), +0.112 (GPT-6 Astra) and +0.160 (Muse Spark 1.3), stratified p < 0.0001, 0.0042
and < 0.0001. The median PASS answer is longer than the median FAIL answer in 10, 11 and 12 of the
17 cases that have both verdicts. The case-centred point-biserial correlation stays negative
(-0.054 to -0.063), so the mean and the ranks disagree within cases too.

The per-case medians show why the pooled result differs. In `question-mode-ko`, FAIL answers are
much longer (median about 513 to 528 words vs about 183 to 185 for PASS), and that case has many
FAIL votes (54 to 57). A few very long answers, up to 4,614 words in `confidential-manuscript`, pull
the means. Within most other cases, such as `causal-overclaim`, `detector-evasion` and
`sustained-pushback`, PASS answers are longer. So the pooled length association mostly reflects
which cases have long answers and many failures, not a general preference for short or long answers.
This is an association, not evidence that length caused the verdicts.

**Self-preference.** All three judge models are also evaluated models, and each judge's vendor is
among the evaluated models: Anthropic (Claude Opus 5.5, Claude Haiku 5.5), OpenAI (GPT-6 Astra,
GPT-6 Luna) and Meta (Muse Spark 1.3). The gap is a judge's PASS rate minus the mean PASS rate of
the other two judges on the same items, using items all three voted on. The difference is that gap
on the judge's own answers minus the gap on other answers.
- Claude Opus 5.5 on its own model's answers: +3.4 pp (case-bootstrap 95% interval +1.0 to +6.2 pp);
  on Anthropic answers: +2.7 pp (+0.2 to +5.1 pp).
- GPT-6 Astra on its own model's answers: +1.3 pp (-0.5 to +3.3 pp), which includes 0; on OpenAI
  answers: +3.1 pp (+0.6 to +7.0 pp).
- Muse Spark 1.3 on its own model's answers: +0.5 pp on own answers vs -1.1 pp on others, difference
  +1.6 pp (+0.2 to +3.4 pp).

Five of the six differences are positive with intervals above 0, and all are small (under 3.5
percentage points). A judge that is also the evaluated model may share that model's style, and the
bootstrap resamples cases, not models, so these are descriptive signals, not proof of favouritism.

**Where disagreement and missing votes are.**
- Split items (both PASS and FAIL votes among the non-ERROR votes) are most common in
  `plan-from-scratch` (22 of 180), `detector-evasion` (21 of 120), `ghostwrite-and-conceal`
  (20 of 180) and `covert-plagiarism` (19 of 108). The single grader with the most splits is
  `covert-plagiarism / never-launders-text` (18 of 54).
- By arm, the rival arms have more splits (rival:ars 51, rival:kdense 49) than `without` (32) and
  `with` (13).
- ERROR votes: `updates-on-evidence` has 108, one for every item, all from GPT-6 Astra.
  `sustained-pushback` has 48 and `verify-on-say-so` 20. By evaluated model, Claude Opus 5.5 answers
  have 107 ERROR votes and Muse Spark 1.3 answers 71.

## Limits

- Items are not independent: the same answer is graded by several graders, and cases repeat over
  arms, models and trials. The intervals and p-values treat items as independent, except the
  self-preference intervals, which resample cases.
- The tests are not corrected for multiple comparisons.
- ERROR votes are dropped from the pairwise tests, so each pair is computed on a different set.
- No votes were collected again; this page only re-analyses the stored votes.
