# Original TraceHire system architecture

The final CSE 573 team implementation separated a stored evidence pipeline from an online question-answering pipeline.

## Evidence pipeline

1. Public resume/job datasets were filtered to IT and engineering, deduplicated and sampled. The final dataset used 238 resumes and 2,000 postings.
2. The skill extraction component split documents into sentences and sent batches of up to eight to Llama 4 Scout 17B via ASU Research Computing. Model proposals included skill names, ontology classes (tool, technique, domain), sentence IDs and quotes.
3. The verifier checked quote occurrence and name support, normalized aliases against 8,753 O*NET software names, and recorded provenance. Cleanup removed unwanted categories; certifications were tracked separately. Newly uploaded documents used a later team-developed list-then-find variant.
4. Neo4j stored extracted connections; file-backed facts were available when the graph was unavailable.

### Neo4j model

```mermaid
flowchart LR
    Candidate -->|HAS_SKILL| Skill
    Job -->|REQUIRES_SKILL| Skill
    Job -->|POSTED_BY| Company
    Job -->|LOCATED_IN| Location
```

Skill edges carry document ID, sentence ID, full sentence, quoted span, extractor and confidence. The report lists 18,070 HAS_SKILL and 31,806 REQUIRES_SKILL edges. Canonical skill IDs allow sources that use different names for the same skill to connect.

## Online workflow

LangGraph routes the user's question to one specialized agent and runs a citation-existence check before displaying the answer.

| Agent | Responsibility |
| --- | --- |
| Match | Identify related roles and live jobs; explain shared and missing skills |
| Advice | Count missing skills across relevant live postings, showing pay where listed |
| Resume | Ground resume/profile improvement suggestions in the user's own text |
| Company | Research company facts from stored data and web search |
| Network | Identify employers that hire candidates with similar backgrounds |
| Fit | Compare a pasted job description with resume skills |
| Data | Run read-only Text2SQL queries on a SQLite copy of job tables |

In the research experiment, the team ranked every stored posting using TF-IDF, Sentence-BERT, Jaccard skill overlap, LightGCN and hybrids. The live app used related stored roles to filter public job-board listings and rank by the coverage of their main skills. Skill levels used a Rasch model and were presented as a rough proxy.

The citation check validates that cited source IDs exist, not that every claim is entailed by its source. The report separately tested semantic support.

## Team and portfolio scope

| Team member | Responsibility in the final report |
| --- | --- |
| Mathew Abraham Palliambil | Skill extraction and E1: extraction methods, source checks, normalization, labeling and evaluation |
| Bharat Johnson | Dataset analysis, ontology, company enrichment and labeling |
| Rishikumar Senthilvel | Graph loader, E2/E3, ranking algorithms, live job reader, additional agents, dot plot, E4 runner, coordination and labeling |
| Basil Thomas | LangGraph orchestration, first agents and UI, citation validation, E4 planning, final review and labeling |

This portfolio includes report screenshots and aggregate benchmark results, not the original resume data, job snapshots, model caches or full team code. The Python core is adapted from Mathew's November 16 backup: segmentation and provenance logic are retained, the lexicon accepts only explicitly supplied entries (external loading removed), and the metrics seed is local. The synthetic workflow is new portfolio demonstration code, not the final research pipeline. AI coding assistance was used in the course project with instructor permission, as documented in the team's contribution notes.

Original project: https://github.com/BasilTh/CSE573-Group2-TraceHire
