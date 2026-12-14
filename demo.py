"""Show how source evidence can validate proposed skills without an API key."""

import json
import re

DOCUMENTS = {
    "resume": "Built a PostgreSQL reporting service in Python.",
    "job posting": "Experience with Python and SQL is required.",
}
ALIASES = {
    "postgres": {"postgres", "postgresql"},
    "kubernetes": {"kubernetes"},
    "python": {"python"},
    "sql": {"sql"},
}
# Synthetic examples of what an extractor might propose.
PROPOSALS = [
    ("resume", "postgres", "PostgreSQL reporting service"),
    ("resume", "kubernetes", "reporting service"),
    ("job posting", "python", "Experience with Python and SQL"),
    ("job posting", "sql", "SQL certification is required"),
]


def contains_phrase(text, phrase):
    return bool(re.search(rf"(?<!\w){re.escape(phrase)}(?!\w)", text, re.IGNORECASE))


def evaluate(document, skill, quote):
    sentence = DOCUMENTS[document]
    result = {"document": document, "skill": skill, "proposed_quote": quote}
    if not quote.strip() or not contains_phrase(sentence, quote):
        return {**result, "status": "rejected", "reason": "Quote absent from source"}
    if not any(contains_phrase(quote, alias) for alias in ALIASES[skill]):
        return {**result, "status": "rejected", "reason": "Quote does not support skill"}
    return {**result, "status": "accepted", "source_sentence": sentence}


if __name__ == "__main__":
    print(json.dumps([evaluate(*proposal) for proposal in PROPOSALS], indent=2))
