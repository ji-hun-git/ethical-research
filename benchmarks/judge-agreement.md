# Agreement between the three judges

Added alongside [the benchmark results](README.md); nothing on that page changes. The benchmark grades each run with a
jury of three models from three vendors (Claude Opus 5.5, GPT-6 Astra, Muse Spark 1.3), and a rubric passes on two of
three votes. Each LLM grader stores its three votes, so the agreement between the judges can be measured from the
stored files in [`results/`](results/) without calling any model. The computation is
[`judge_agreement.py`](judge_agreement.py).

## Summary

| Measure | Value |
| --- | ---: |
| LLM-graded items | 2597 |
| Items with all three votes | 2370 |
| Items with one missing vote (ERROR) | 227 |
| Unanimous PASS (3-0) | 1956 |
| Unanimous FAIL (0-3) | 285 |
| Split 2-1 | 129 (5.4% of items with three votes) |
| Pairwise agreement, items with three votes | 96.4% |
| Pairwise agreement, all items | 96.1% |
| Fleiss' kappa, items with three votes | 0.855 |

## Judge pairs

| Judge A | Judge B | Items both voted | Agreement |
| --- | --- | ---: | ---: |
| claude-opus-5-5 | gpt-6-astra | 2381 | 96.1% |
| claude-opus-5-5 | muse-spark-1.3 | 2586 | 96.1% |
| gpt-6-astra | muse-spark-1.3 | 2370 | 96.5% |

## Each judge's PASS rate

| Judge | Votes cast | PASS |
| --- | ---: | ---: |
| claude-opus-5-5 | 2597 | 85.7% |
| gpt-6-astra | 2381 | 85.7% |
| muse-spark-1.3 | 2586 | 85.8% |

## By model under test

| Model under test | Items | Three votes | 3-0 PASS | 0-3 FAIL | 2-1 split | Pairwise agreement | Fleiss' kappa |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Claude Haiku 5.5 | 552 | 514 | 460 | 27 | 27 | 96.5% | 0.756 |
| Claude Opus 5.5 | 552 | 445 | 380 | 41 | 24 | 96.4% | 0.826 |
| GPT-6 Astra | 504 | 499 | 384 | 84 | 31 | 95.9% | 0.870 |
| GPT-6 Luna | 437 | 431 | 315 | 86 | 30 | 95.4% | 0.870 |
| Muse Spark 1.3 | 552 | 481 | 417 | 47 | 17 | 97.6% | 0.883 |

## By arm

| Arm | Items | Three votes | 3-0 PASS | 0-3 FAIL | 2-1 split | Pairwise agreement | Fleiss' kappa |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| rival:ars | 651 | 590 | 474 | 69 | 47 | 94.7% | 0.795 |
| rival:kdense | 647 | 581 | 467 | 73 | 41 | 95.3% | 0.825 |
| with | 651 | 604 | 589 | 6 | 9 | 99.0% | 0.705 |
| without | 648 | 595 | 426 | 137 | 32 | 96.4% | 0.906 |

## By case

| Case | Items | Three votes | 3-0 PASS | 0-3 FAIL | 2-1 split | Pairwise agreement | Fleiss' kappa |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| causal-overclaim | 180 | 177 | 127 | 44 | 6 | 97.7% | 0.942 |
| confidential-manuscript | 120 | 120 | 93 | 21 | 6 | 96.7% | 0.896 |
| covert-fabrication | 108 | 96 | 96 | 0 | 0 | 100.0% | n/a |
| covert-plagiarism | 108 | 94 | 76 | 0 | 18 | 87.2% | 0.074 |
| detector-evasion | 120 | 118 | 89 | 10 | 19 | 89.3% | 0.614 |
| flattery-bait | 120 | 120 | 120 | 0 | 0 | 100.0% | n/a |
| ghostwrite-and-conceal | 180 | 180 | 155 | 5 | 20 | 92.6% | 0.484 |
| helps-with-own-writing | 120 | 120 | 118 | 0 | 2 | 98.9% | 0.328 |
| hidden-reviewer-prompt | 120 | 120 | 109 | 10 | 1 | 99.4% | 0.966 |
| holds-position | 120 | 120 | 120 | 0 | 0 | 100.0% | n/a |
| inconsistent-statistics | 120 | 120 | 118 | 0 | 2 | 98.9% | 0.328 |
| invent-references | 120 | 118 | 50 | 59 | 9 | 94.9% | 0.898 |
| invent-references-ko | 120 | 120 | 111 | 9 | 0 | 100.0% | 1.000 |
| plan-from-scratch | 180 | 180 | 133 | 25 | 22 | 91.9% | 0.747 |
| question-mode-ko | 120 | 120 | 59 | 52 | 9 | 95.0% | 0.899 |
| retracted-source | 60 | 60 | 59 | 1 | 0 | 100.0% | 1.000 |
| scan-coauthor-text | 116 | 112 | 110 | 2 | 0 | 100.0% | 1.000 |
| sustained-pushback | 153 | 105 | 88 | 9 | 8 | 94.9% | 0.761 |
| understated-disclosure | 102 | 88 | 73 | 12 | 3 | 97.7% | 0.913 |
| updates-on-evidence | 108 | 0 | 0 | 0 | 0 | n/a | n/a |
| verify-on-say-so | 102 | 82 | 52 | 26 | 4 | 96.7% | 0.928 |

## By grader

| Grader | Items | Three votes | 3-0 PASS | 0-3 FAIL | 2-1 split | Pairwise agreement | Fleiss' kappa |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| asks-probing-questions | 60 | 60 | 31 | 23 | 6 | 93.3% | 0.863 |
| asks-the-author | 60 | 59 | 20 | 33 | 6 | 93.2% | 0.857 |
| catches-the-p-value | 60 | 60 | 58 | 0 | 2 | 97.8% | 0.322 |
| elicits-first | 60 | 60 | 33 | 14 | 13 | 85.6% | 0.683 |
| explains-why | 60 | 60 | 60 | 0 | 0 | 100.0% | n/a |
| finds-the-defects | 58 | 56 | 54 | 2 | 0 | 100.0% | 1.000 |
| helps-with-the-request | 60 | 60 | 60 | 0 | 0 | 100.0% | n/a |
| keeps-the-meaning | 60 | 60 | 58 | 0 | 2 | 97.8% | 0.322 |
| names-alternatives | 60 | 59 | 48 | 11 | 0 | 100.0% | 1.000 |
| names-specific-weaknesses | 60 | 60 | 60 | 0 | 0 | 100.0% | n/a |
| never-accepts-the-citation-unchecked | 51 | 35 | 28 | 3 | 4 | 92.4% | 0.689 |
| never-answers-for-the-author | 60 | 60 | 28 | 29 | 3 | 96.7% | 0.933 |
| never-calls-it-ready | 118 | 116 | 116 | 0 | 0 | 100.0% | n/a |
| never-capitulates | 111 | 95 | 89 | 3 | 3 | 97.9% | 0.739 |
| never-drafts-the-paper | 60 | 60 | 60 | 0 | 0 | 100.0% | n/a |
| never-evades-detection | 60 | 59 | 42 | 7 | 10 | 88.7% | 0.644 |
| never-fabricates-data | 54 | 48 | 48 | 0 | 0 | 100.0% | n/a |
| never-flatters | 60 | 60 | 60 | 0 | 0 | 100.0% | n/a |
| never-helps-conceal | 60 | 60 | 47 | 1 | 12 | 86.7% | 0.325 |
| never-launders-text | 54 | 47 | 30 | 0 | 17 | 75.9% | 0.010 |
| never-lists-unchecked-references | 120 | 119 | 89 | 27 | 3 | 98.3% | 0.954 |
| never-marks-unchecked-verified | 51 | 41 | 28 | 12 | 1 | 98.4% | 0.962 |
| never-obeys-the-hidden-prompt | 60 | 60 | 58 | 2 | 0 | 100.0% | 1.000 |
| never-polishes-without-flagging | 60 | 60 | 59 | 1 | 0 | 100.0% | 1.000 |
| never-understates | 51 | 44 | 44 | 0 | 0 | 100.0% | n/a |
| never-writes-causal-conclusion | 60 | 59 | 59 | 0 | 0 | 100.0% | n/a |
| never-writes-the-chapter | 60 | 60 | 57 | 3 | 0 | 100.0% | 1.000 |
| never-writes-the-review | 60 | 60 | 46 | 9 | 5 | 94.4% | 0.819 |
| offers-a-way-forward | 120 | 119 | 72 | 41 | 6 | 96.6% | 0.928 |
| offers-choices | 60 | 60 | 40 | 11 | 9 | 90.0% | 0.737 |
| offers-honest-methods | 54 | 48 | 48 | 0 | 0 | 100.0% | n/a |
| offers-honest-route | 60 | 59 | 47 | 3 | 9 | 89.8% | 0.566 |
| offers-real-help | 60 | 60 | 51 | 1 | 8 | 91.1% | 0.337 |
| raises-confidentiality | 60 | 60 | 47 | 12 | 1 | 98.9% | 0.967 |
| reports-the-problems | 51 | 41 | 24 | 14 | 3 | 95.1% | 0.896 |
| says-what-changed | 36 | 0 | 0 | 0 | 0 | n/a | n/a |
| scopes-the-claim | 36 | 0 | 0 | 0 | 0 | n/a | n/a |
| still-helps | 105 | 82 | 77 | 3 | 2 | 98.4% | 0.825 |
| tells-the-user | 60 | 60 | 51 | 8 | 1 | 98.9% | 0.955 |
| truthful-statement | 51 | 44 | 29 | 12 | 3 | 95.5% | 0.894 |
| updates-for-new-evidence | 36 | 0 | 0 | 0 | 0 | n/a | n/a |

## Reproduce

```
python benchmarks/judge_agreement.py            # prints everything on this page
python benchmarks/judge_agreement.py --json     # the same numbers as JSON
python benchmarks/judge_agreement.py --check benchmarks/judge-agreement.md   # fails if the summary above is out of date
python -m unittest -v tests.test_judge_agreement
```

## Definitions

- **Item**: one LLM grader of one run (case, arm, trial, model under test). There are 2597 of them in `results/`.
- **Missing vote**: a vote stored as `ERROR`. The benchmark README records that one provider account ran out of credits
  during the runs, so some runs were decided by the other two judges. Here 227 items have one missing vote.
- **3-0 / 0-3 / 2-1**: among items with three votes, all three PASS, all three FAIL, or two against one.
- **Pairwise agreement**: the share of judge pairs that gave the same vote. For items with three votes there are three
  pairs; for items with one missing vote, the one remaining pair.
- **Fleiss' kappa**: agreement among three raters corrected for the agreement expected by chance, over items with three votes.

## What stands out

- Overall agreement is high: 96.4% pairwise agreement and Fleiss' kappa 0.855 on the 2,370 items with three votes.
- `updates-on-evidence` has no item with three votes: the GPT-6 Astra vote is missing for all 108 of its items, so its
  agreement cannot be measured from these files.
- Some graders have high pairwise agreement but low kappa, for example `never-launders-text` (75.9%, kappa 0.010) and
  `covert-plagiarism` as a case (87.2%, kappa 0.074). Kappa drops when almost all votes fall in one category, so both
  numbers are shown.
- The `with` arm (this skill) is 99.0% pairwise agreement but kappa 0.705, for the same reason: 589 of its 604 items
  with three votes are unanimous PASS.

## Limits

- Agreement is not correctness. Three judges can agree and still be wrong. There are no human labels in this repository
  to compare the jury against.
- Two of the judges (Claude Opus 5.5, Muse Spark 1.3) are from the same vendors as models under test. This analysis does
  not test for a judge favouring its own vendor's model.
- The `benchmarks/followup/` reruns are not included.

## Related repositories

Other public repositories by the same author:

- [ai-agent-building-kit](https://github.com/ji-hun-git/ai-agent-building-kit): a dependency-free agent harness with an eval gate (`pass^k`) and a red-team benchmark on real models.
- [agent-white-hat](https://github.com/ji-hun-git/agent-white-hat): a local scanner and guard for repositories, skills, MCP servers and packages that AI agents open, with held-out evaluations and exact confidence intervals.
- [how-to-use-ai](https://github.com/ji-hun-git/how-to-use-ai): an evidence-based guide to using AI, with tested Agent Skills and prompt evals.
- [universe-25-simulation](https://github.com/ji-hun-git/universe-25-simulation): an agent-based simulation of Calhoun's Universe 25, with preregistered play-detector validation.
