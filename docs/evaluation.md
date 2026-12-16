# Evaluation — original team project

Results transcribed from the final December 2026 CSE 573 report, not rerun by this portfolio. E1 is my individual area of ownership; E2–E4 are team results.

## E1 — Skill extraction

50 hand-labeled documents (25 resumes, 25 postings; 3,201 sentences); Llama 4 Scout 17B; exact canonical skill-ID matching.

| Extractor | Precision | Recall | F1 |
| --- | ---: | ---: | ---: |
| O*NET word-list baseline | 0.90 | 0.10 | 0.18 |
| Plain LLM | 0.47 | 0.65 | 0.55 |
| LLM + quote check | 0.65 | 0.57 | 0.60 |
| LLM + quote check + cleanup | 0.65 | 0.57 | 0.61 |
| Checked pipeline + learned rules | 0.51 | 0.61 | 0.56 |
| List-then-find (tuned on these documents) | 0.66 | 0.62 | 0.64 |

The pre-specified comparison found a precision gain of 0.18 (95% paired bootstrap interval 0.14–0.21), an F1 gain of 0.06 (0.02–0.09), and a recall loss of 0.08. Of 146 dropped items, 82 were not gold skills. Learned rules hurt precision, and the later list-then-find variant needs independent testing. Precision remained below the 0.90 target; agreement was κ=0.37 on 900 doubly labeled decisions. In a separate LLM-judged sample of 100 retained skills, 86% were supported by their quotes (95% interval 79%–92%), below the 95% target. A quote's existence does not itself prove its meaning.

## E2 — Job matching

20 held-out resumes ranked against 2,000 stored jobs; 767 pooled resume/job pairs labeled by an LLM judge. A team member checked 50 pairs and agreed on 45 (90%).

| Method | Precision@5 (95% CI) | nDCG@10 |
| --- | ---: | ---: |
| TF-IDF | 0.65 (0.53–0.76) | 0.64 |
| Sentence-BERT | 0.56 (0.41–0.70) | 0.56 |
| Jaccard overlap | 0.43 (0.28–0.57) | 0.44 |
| SBERT + overlap | 0.49 (0.36–0.62) | 0.51 |
| LightGCN | 0.31 (0.19–0.45) | 0.32 |
| SBERT + LightGCN | 0.58 (0.44–0.72) | 0.57 |

TF-IDF was best on the observed metrics. Its interval overlaps the best hybrid's; the small sample cannot establish a significant difference.

## E3 — Skill-gap recommendations

Hide a real skill and measure top-ten recovery. This table uses the 2,700 trials with O*NET skills, not all 13,797 trials across 237 resumes.

| Method | Recovery (95% CI) |
| --- | ---: |
| Popularity baseline | 0.12 (0.10–0.14) |
| Closest-postings advisor | 0.27 (0.24–0.29) |
| Personalized PageRank | 0.26 (0.24–0.29) |
| LightGCN | 0.29 (0.27–0.32) |

Personalized methods improved over popularity on this subset, but all fell short of the 0.70 target. Recovery across all skills was 0.04–0.09; many hidden skills did not appear in other documents.

## E4 — Assistant vs direct LLM

35 questions, 5 test resumes plus 10 data questions. Ties counted as half.

| Question type | Questions | TraceHire preferred |
| --- | ---: | ---: |
| Job data / Text2SQL | 10 | 1.00 |
| Company research | 5 | 0.80 |
| Resume tips | 5 | 0.80 |
| Skill advice | 5 | 0.60 |
| Job matching | 5 | 0.60 |
| Pasted-posting fit | 5 | 0.20 |
| Overall | 35 | 0.71 (95% CI 0.57–0.86) |

All 35 questions reached the intended agent, all 179 retained citations referred to existing sources, and Text2SQL matched gold-query answers on 8/10 questions. Median latency was 3.3s for TraceHire and 6.6s for a direct LLM.

Cautions: judges were primarily LLMs, answers differed greatly in length, and one judge was used as a coding tool during development. The comparison run on Dec 8 preceded final job-ranking/filter updates. These findings are not production performance guarantees.

## Reproducibility and next steps

The historical study depends on the original processed datasets, gold labels, stored predictions, LLM service and research environment. See the [team repository](https://github.com/BasilTh/CSE573-Group2-TraceHire) for the full study artifacts. The standalone demo uses synthetic fixtures and tests mechanics only; it cannot reproduce these scores.

Future work: more independently labeled held-out documents, improved normalization and residual extraction rounds, additional human assessment for matching and answer quality, and better skill-difficulty estimation. The final project also used fewer documents than planned, O*NET in place of Lightcast, and SQLite in place of PostgreSQL.
