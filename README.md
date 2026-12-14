# TraceHire

TraceHire was an ASU team project that matched resumes with job postings and showed the evidence behind its career recommendations. The team built a knowledge graph connecting candidates, skills, jobs, companies, and locations. The assistant used those connections to explain job matches and recommend skills to learn.

**My contribution — Mathew Abraham Palliambil.** I built and evaluated the skill extraction pipeline. The pipeline normalized extracted skills against O*NET and checked that the quoted text appeared in the source and supported the proposed skill. I also added batch splitting for truncated model responses and regression tests for skill-name matching.

## Run the evidence-check demo

Requires Python 3.8 or later and uses only the standard library.

```bash
python3 demo.py
```

The walkthrough uses a synthetic resume, job posting, and fixed model proposals. It accepts PostgreSQL and Python with their source sentences, rejects Kubernetes when the quote fails to support it, and rejects SQL when the proposed quote is absent from the posting. The demo uses a small alias dictionary to illustrate normalization. The original pipeline used O*NET and an LLM.

## Evaluation

The original team evaluation used Llama 4 Scout and 50 human-labeled documents (25 resumes and 25 job postings).

| Method | Precision | Recall | F1 |
| --- | ---: | ---: | ---: |
| Plain LLM extraction | 47% | 65% | 55% |
| LLM extraction with source-quote checks | 65% | 57% | 60% |

Checking source quotes improved precision by 18 percentage points and reduced recall by 8 points. I implemented the paired bootstrap comparison across documents. The estimated precision improvement had a 95% interval of 14 to 21 percentage points. These figures come from the original evaluation. The synthetic demo illustrates the validation behavior.

## Contribution history

The original team history records my work in the following commits.

| Commit | Change |
| --- | --- |
| `c27da5b` | Skill extraction, source-quote verification, and initial evaluation setup |
| `7f52c86` | Split batches after truncated model responses |
| `e7a1f38` | Corrected skill-name matching and added regression coverage |
| `99984f9` | Evaluated all 50 labeled documents and added paired bootstrap analysis |

[TraceHire team repository](https://github.com/BasilTh/CSE573-Group2-TraceHire)
