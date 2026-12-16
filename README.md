# TraceHire — Evidence-grounded career assistant

**ASU · CSE 573 Semantic Web Mining · Fall 2026 · Team project**

TraceHire helps job seekers understand which roles match their resumes, which skills to learn, and why recommendations were made. Unlike a generic career-advice chatbot, the system links extracted skills to the sentences that support them and makes that evidence visible in the interface.

**My role:** Mathew Abraham Palliambil — skill extraction, evidence validation, and experimental evaluation (E1).

[Run the offline demo](#run-the-offline-demo) · [Evaluation report](docs/evaluation.md) · [Architecture](#system-architecture) · [My contributions](#my-contributions) · [Original team repository](https://github.com/BasilTh/CSE573-Group2-TraceHire)

![Original TraceHire interface: upload or paste a resume or use a sample](assets/opening.png)

## What we built

- **Grounded resume parsing:** LLM-extracted skills with canonical O*NET names, source sentences and quoted spans.
- **Job matching:** related role types, live postings, filters for job type and experience, and explainable skill coverage.
- **Skill-gap recommendations:** missing skills ranked using relevant postings; frequency and available pay information.
- **A seven-agent assistant:** matching, advice, resume optimization, company research, network expansion, job fit and read-only Text2SQL.
- **Interactive explanations:** resume evidence highlights, job cards, a clickable skill-match matrix and a side-by-side comparison with a direct LLM.

## Results at a glance

| Extraction precision (E1) | Job ranking (E2) | Answer preference (E4) |
| --- | --- | --- |
| **47% → 65%** with quote validation | **0.65 P@5** for TF-IDF; best hybrid 0.58 | **71%** preferred TraceHire in an LLM-judged comparison |
| 50 hand-labeled documents; recall declined from 65% to 57% | 20 resumes × 2,000 postings; overlapping confidence intervals | 35 questions; ties counted as half |

**Scale of the final team system:** 238 resumes, 2,000 stored job postings, 18,660 graph Skill nodes, 49,876 skill edges, and 53 public company job boards (12,769 live US postings on Dec 8, 2026). These are historical report figures, not data bundled with this repo.

[See all four experiments, baselines, confidence intervals and limitations →](docs/evaluation.md)

## Product walkthrough

The following screenshots come from the original team project report (December 2026). They show the team's completed application, not the offline portfolio demo or currently live job listings.

### 1. Verify the extracted skills

The skill panel pairs each extracted skill with the original sentence and highlights the supporting words. My extraction pipeline enabled this provenance display; the team built the UI.

![Skill names and highlighted source evidence](assets/skills.png)

### 2. Get personalized job recommendations

The assistant asks for job type and experience, identifies suitable roles and presents postings with the skills the candidate has and lacks.

![Chat and job recommendation card](assets/chat_crop.png)

### 3. Understand why jobs match

The original application's interactive dot plot compares job requirements with the resume's skills. Clicking a matched skill exposes the corresponding resume sentence.

![Job match matrix showing present, related, missing and not-required skills](assets/dotplot.png)

### 4. Compare grounded advice against a plain LLM

The interface can present the same question to a plain LLM and TraceHire, displaying sources and job posting counts alongside recommendations.

![Side-by-side baseline and TraceHire skill advice](assets/compare.png)

## System architecture

```mermaid
flowchart TD
    A["238 resumes + 2,000 stored postings"] --> B["Sentence segmentation"]
    subgraph Extraction["Extraction and validation — my contribution"]
      B --> C["Llama 4 Scout · ontology slots"]
      C --> D["Quote + skill-support check"]
      D --> E["Canonical skill IDs · O*NET"]
      D --> R["Rejected proposals + reasons"]
    end
    E --> F["Neo4j knowledge graph · provenance on edges"]
    F --> G["Candidate role discovery"]
    G --> H["Live postings · 53 company boards"]
    I["User resume + question"] --> J["LangGraph routing"]
    J --> K["Seven specialized agents"]
    F --> K
    H --> K
    K --> L["Source citation validation"]
    L --> M["Chat · job cards · evidence matrix"]
    classDef contribution fill:#d1e7df,stroke:#236c58,color:#16392e;
    class B,C,D,E,R contribution;
```

**Original stack:** Python, Llama 4 Scout 17B, Neo4j, LangGraph, SQLite, Streamlit, Altair, scikit-learn, Sentence-BERT and PyTorch/LightGCN. See [architecture details](docs/architecture.md) for graph schema, ranking and agents.

## My contributions

I owned the extraction pipeline and **Experiment E1**, which supplied structured skills and provenance to the team's graph, matching models and assistant.

| Area | My work |
| --- | --- |
| Extraction | Sentence segmentation, ontology-directed LLM extraction, word-list and plain-LLM baselines, learned rules and cleanup |
| Grounding | Validated quoted spans against source sentences and checked skill-name support; logged rejected proposals |
| Normalization | Built O*NET vocabulary/alias mapping; fixed reported naming collisions and added regression checks |
| Reliability | Split batches on truncated model responses and prevented incomplete replies from being cached |
| Data pipeline | Generated stored skill records consumed by the knowledge graph and downstream agents |
| Evaluation | Set up 50 gold documents, labeling tools and guide; labeled 12 documents and 3 second-label documents; implemented scoring, bootstrap intervals and paired comparisons |

The original contribution record includes commits `c27da5b` (extraction and evaluation setup), `7f52c86` (batch splitting), `e7a1f38` (skill-name matching and regression coverage), and `99984f9` (50-document evaluation and paired bootstrap analysis).

The other team members owned data/ontology (Bharat Johnson), graph/recommendation/live-data integration (Rishikumar Senthilvel), and agent orchestration/interface (Basil Thomas). The full product and all experiments are team outcomes. See [project scope and credits](docs/architecture.md#team-and-portfolio-scope).

## Run the offline demo

This portfolio contains a small runnable adaptation of my November 2026 extraction core and synthetic fixtures. It is intentionally self-contained: **no API key, downloads, account, database or third-party package is required**. It demonstrates the evidence check and a simple downstream matching example; it does not reproduce the deployed team app or its benchmark.

Requires Python 3.8+.

```bash
git clone https://github.com/mpalliam/tracehire-portfolio.git
cd tracehire-portfolio
python3 demo.py
python3 demo.py --json
python3 -m unittest discover -s tests -v
```

Example:

```text
ACCEPTED PostgreSQL   'PostgreSQL' (ok)
ACCEPTED Python       'Python' (ok)
ACCEPTED Docker       'Docker' (ok)
ACCEPTED AWS          'AWS' (ok)
REJECTED Kubernetes   'reporting service' (skill_not_in_quote)
REJECTED SQL          'SQL certification' (quote_not_in_sentence)

Backend Engineer (synthetic): 75% coverage
Data Engineer (synthetic): 50% coverage
```

Evidence includes sentence IDs, character offsets and canonical skill IDs in the JSON output. The demo uses fixed proposals to illustrate validation, rather than querying a model or claiming real-world accuracy.

| Path | Purpose |
| --- | --- |
| [demo.py](demo.py) | Synthetic document fixtures, validation and illustrative matching |
| [tracehire/](tracehire/) | Adapted historical segmentation, lexicon, provenance and metric functions |
| [tests/](tests/) | Regression coverage for evidence, aliases, offsets, ranking and metrics |
| [docs/evaluation.md](docs/evaluation.md) | Original team benchmark results and qualifications |
| [docs/architecture.md](docs/architecture.md) | Original architecture, agent responsibilities and project scope |
| [assets/](assets/) | Original team report interface screenshots |

For the complete team implementation, data setup, and research workflow, see the [original team repository](https://github.com/BasilTh/CSE573-Group2-TraceHire). Access and model credentials may be required.

## Limitations and next steps

- The quote check improves precision, but does not guarantee semantic correctness; recall fell by eight points.
- We missed the 0.90 extraction-precision target. Labeler agreement was only fair (κ = 0.37).
- TF-IDF outperformed the advanced ranking methods in our small evaluation; further human-labeled testing is needed.
- Skill difficulty estimates largely correlated with frequency; missing-skill recovery was below target.
- Answer-quality judgments relied substantially on LLM judges; existing citations alone do not prove that every claim is correct.
- Future work: stronger disambiguation and residual extraction rounds, held-out gold data, broader occupation coverage, improved skill ordering and recruiter outreach drafting.

**Source:** TraceHire final CSE 573 team report, December 2026. The benchmark numbers describe the original project, separate from this synthetic demo.
