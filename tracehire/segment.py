"""Split resumes and job postings into numbered sentences with character offsets.

The Kaggle resumes are flattened PDFs: layout survives only as runs of spaces,
so a run of 3+ spaces is treated as a break, like a newline or a bullet.
Offsets always point into the original document text, so a span can be shown
to the user exactly as it was written.
"""
import re
from dataclasses import dataclass, asdict

SECTION_HEADERS = {
    "summary", "professional summary", "executive summary", "profile", "objective",
    "career overview", "highlights", "skills", "skill highlights", "technical skills",
    "core qualifications", "qualifications", "core competencies", "experience",
    "work experience", "professional experience", "work history", "employment history",
    "education", "education and training", "certifications", "certificates",
    "accomplishments", "achievements", "awards", "languages", "interests",
    "additional information", "activities", "activities and honors", "affiliations",
    "projects", "publications", "presentations", "volunteer experience",
    "responsibilities", "requirements", "qualifications and requirements",
    "about the role", "about us", "what you'll do", "what you will do",
    "what we're looking for", "preferred qualifications", "minimum qualifications",
    "required qualifications", "benefits", "job description", "job summary",
}

_BREAK = re.compile(r"\s{3,}|\n+|[•·▪●◦■]|(?<=[.!?])\s+(?=[A-Z(])")
_LEAD = re.compile(r"^[\s\-–—*>:;,]+")
_TRAIL = re.compile(r"[\s:;,]+$")


@dataclass
class Sentence:
    sent_id: int
    start: int
    end: int
    text: str
    section: str

    def to_dict(self):
        return asdict(self)


def _is_header(piece):
    key = re.sub(r"[^a-z' ]", "", piece.lower()).strip()
    return key in SECTION_HEADERS


def split_sentences(text):
    """Return a list of Sentence objects for one document."""
    pieces, pos = [], 0
    for m in _BREAK.finditer(text):
        pieces.append((pos, m.start()))
        pos = m.end()
    pieces.append((pos, len(text)))

    sentences, section = [], "other"
    for start, end in pieces:
        chunk = text[start:end]
        lead = _LEAD.match(chunk)
        if lead:
            start += lead.end()
        trail = _TRAIL.search(text[start:end])
        if trail:
            end = start + trail.start()
        piece = text[start:end]
        if sum(ch.isalnum() for ch in piece) < 2:
            continue
        if _is_header(piece):
            section = re.sub(r"[^a-z' ]", "", piece.lower()).strip()
            continue
        sentences.append(Sentence(len(sentences), start, end, piece, section))
    return sentences
