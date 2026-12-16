"""Skill lexicon: canonical skill IDs, aliases, and dictionary matching.

Portable excerpt of the November 2026 extraction core. Accepts explicitly
provided vocabulary entries; the original project loaded O*NET software names.
"""
import re
from functools import lru_cache
from pathlib import Path


VENDORS = {
    "microsoft", "adobe", "oracle", "apple", "google", "amazon", "ibm", "sap",
    "atlassian", "autodesk", "apache", "salesforce", "intuit", "cisco", "the",
    "amazon web services", "aws", "red hat", "vmware", "dassault systemes",
}

_TOKEN = re.compile(r"\.?[A-Za-z0-9][A-Za-z0-9+#.\-]*[A-Za-z0-9+#]|\.?[A-Za-z0-9][+#]*")
_MAX_NGRAM = 6


def skill_key(text):
    """Normalized comparison key: lowercase, punctuation-light, single spaces."""
    s = text.lower().replace("&", " and ")
    s = re.sub(r"[^a-z0-9+#.\- ]", " ", s)
    s = re.sub(r"(?<![a-z0-9])[.\-]|[.\-](?![a-z0-9+#])", " ", s)
    return re.sub(r"\s+", " ", s).strip()


@lru_cache(maxsize=1)
def _english_words():
    p = Path("/usr/share/dict/words")
    if not p.exists():
        return frozenset()
    return frozenset(w.strip().lower() for w in p.read_text().splitlines() if w.strip())


# Vendor-stripped names that are everyday words ("Microsoft Project" -> "Project")
# would fire on ordinary text, so they are not used as aliases.
AMBIGUOUS = {"project", "word", "access", "director", "office", "teams", "publisher",
             "paint", "forms", "flow", "lens", "photos", "mail", "maps", "sheets"}


def _aliases(name):
    out = {name}
    base = re.sub(r"\s+software$", "", name, flags=re.I)
    if base != name and base:
        out.add(base)
    tokens = base.split()
    low = base.lower()
    for v in sorted(VENDORS, key=len, reverse=True):
        if low.startswith(v + " ") and len(base) > len(v) + 1:
            stripped = base[len(v) + 1:]
            if stripped.lower() not in AMBIGUOUS:
                out.add(stripped)
            break
    # Trailing acronym that spells the words before it: "Amazon Web Services AWS".
    if len(tokens) >= 3 and tokens[-1].isupper() and 2 <= len(tokens[-1]) <= 6:
        acro = tokens[-1].lower()
        initials = "".join(t[0].lower() for t in tokens[:-1])
        if initials.endswith(acro):
            out.add(tokens[-1])
            out.add(" ".join(tokens[:-1]))
    return out


class Lexicon:
    def __init__(self, entries, source):
        """entries: iterable of (canonical_id, preferred_name)."""
        self.source = source
        self.names = {}
        self.alias_to_id = {}
        self.case_sensitive = {}
        explicit, derived = [], []
        for cid, name in entries:
            self.names[cid] = name
            explicit.append((cid, name))
            derived.extend((cid, a) for a in _aliases(name) if a != name)
        words = _english_words()
        for cid, alias in explicit + derived:
            key = skill_key(alias)
            if not key or key in self.alias_to_id:
                continue
            self.alias_to_id[key] = cid
            if len(key) <= 3 or alias.isupper() or (" " not in key and key in words):
                self.case_sensitive[key] = alias

    def resolve(self, name):
        """Map any skill string to a canonical ID ('raw:<key>' when unknown)."""
        key = skill_key(name)
        return self.alias_to_id.get(key, f"raw:{key}")

    def label(self, cid):
        return self.names.get(cid, cid.split(":", 1)[-1])

    def find(self, text):
        """Greedy longest-match dictionary lookup. Yields (start, end, surface, canonical_id)."""
        toks = [(m.start(), m.end()) for m in _TOKEN.finditer(text)]
        i = 0
        while i < len(toks):
            hit = None
            for n in range(min(_MAX_NGRAM, len(toks) - i), 0, -1):
                s, e = toks[i][0], toks[i + n - 1][1]
                surface = text[s:e]
                key = skill_key(surface)
                cid = self.alias_to_id.get(key)
                if cid is None:
                    continue
                exact = self.case_sensitive.get(key)
                if exact is not None and surface != exact:
                    continue
                hit = (s, e, surface, cid, n)
                break
            if hit:
                yield hit[:4]
                i += hit[4]
            else:
                i += 1
