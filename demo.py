"""Offline demonstration using the adapted historical extraction core.

All documents and model proposals here are synthetic. This is not a live LLM,
Neo4j integration, or a reproduction of the team's benchmark.
"""
import argparse
import json

from tracehire.lexicon import Lexicon
from tracehire.provenance import check
from tracehire.segment import split_sentences

LEXICON = Lexicon([
    ("python", "Python"), ("postgresql", "PostgreSQL"), ("sql", "SQL"),
    ("docker", "Docker"), ("kubernetes", "Kubernetes"), ("aws", "Amazon Web Services AWS"),
], "synthetic")
DOCUMENTS = {
    "resume": "Skills\nBuilt a PostgreSQL reporting service in Python. Deployed it with Docker on AWS.",
    "backend": "Develop Python APIs with PostgreSQL and Docker. Kubernetes experience is preferred.",
    "data": "Build data pipelines with Python and SQL.",
}
PROPOSALS = {
    "resume": [(0, "PostgreSQL", "PostgreSQL"), (0, "Python", "Python"),
               (1, "Docker", "Docker"), (1, "AWS", "AWS"),
               (0, "Kubernetes", "reporting service"), (0, "SQL", "SQL certification")],
    "backend": [(0, "Python", "Python"), (0, "PostgreSQL", "PostgreSQL"),
                (0, "Docker", "Docker"), (1, "Kubernetes", "Kubernetes")],
    "data": [(0, "Python", "Python"), (0, "SQL", "SQL")],
}
TITLES = {"backend": "Backend Engineer (synthetic)", "data": "Data Engineer (synthetic)"}


def extract(doc_id):
    text = DOCUMENTS[doc_id]
    sentences = {s.sent_id: s for s in split_sentences(text)}
    rows = []
    for sent_id, skill, quote in PROPOSALS[doc_id]:
        verdict, sentence, span = check(
            {"sent_id": sent_id, "skill": skill, "quote": quote}, sentences, LEXICON
        )
        accepted = verdict in {"ok", "sent_id_corrected"}
        row = {"document": doc_id, "skill": skill, "quote": quote,
               "status": "accepted" if accepted else "rejected", "reason": verdict}
        if accepted:
            start, end = sentence.start + span[0], sentence.start + span[1]
            row.update(canonical_id=LEXICON.resolve(skill), sent_id=sentence.sent_id,
                       source_sentence=sentence.text, start=start, end=end,
                       evidence=text[start:end])
        rows.append(row)
    return rows


def run():
    resume = extract("resume")
    known = {r["canonical_id"]: r for r in resume if r["status"] == "accepted"}
    jobs = []
    for job_id, title in TITLES.items():
        required = {r["canonical_id"]: r for r in extract(job_id) if r["status"] == "accepted"}
        shared = sorted(known.keys() & required.keys())
        missing = sorted(required.keys() - known.keys())
        jobs.append({
            "title": title, "coverage": len(shared) / len(required) if required else 0,
            "shared": [{"skill": k, "resume_evidence": known[k]["evidence"],
                        "resume_sentence": known[k]["source_sentence"]} for k in shared],
            "missing": missing,
        })
    jobs.sort(key=lambda j: (-j["coverage"], j["title"]))
    return {"resume": DOCUMENTS["resume"], "extraction": resume, "job_matches": jobs}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Print machine-readable results")
    args = parser.parse_args()
    result = run()
    if args.json:
        print(json.dumps(result, indent=2))
        return
    print("TRACEHIRE | Offline evidence-first demo (synthetic data)\n")
    print(result["resume"], "\n")
    for row in result["extraction"]:
        print(f'{row["status"].upper():8} {row["skill"]:12} {row["quote"]!r} ({row["reason"]})')
    print("\nRanked example jobs (simple skill coverage; not TF-IDF or LightGCN):")
    for job in result["job_matches"]:
        print(f'\n{job["title"]}: {job["coverage"]:.0%} coverage')
        print("  Missing:", ", ".join(job["missing"]) or "None")
        for item in job["shared"]:
            print(f'  {item["skill"]}: {item["resume_sentence"]}')
    print("\nThe demo validates fixed proposals; it does not call an LLM or retrieve live jobs.")


if __name__ == "__main__":
    main()
