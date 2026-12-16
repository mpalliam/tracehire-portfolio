import unittest

from demo import DOCUMENTS, LEXICON, extract, run
from tracehire.metrics import counts, micro, bootstrap_ci
from tracehire.provenance import check, find_quote
from tracehire.segment import split_sentences


class DemoTests(unittest.TestCase):
    def test_offsets(self):
        text = "Summary   Built pipelines in Python. Led a team.\n- Used Docker"
        for sent in split_sentences(text):
            self.assertEqual(text[sent.start:sent.end], sent.text)

    def test_quote_boundaries(self):
        self.assertIsNone(find_quote("SQL", "PostgreSQL"))
        self.assertIsNone(find_quote("R", "React apps"))
        self.assertEqual(find_quote("C++", "Wrote C++ code"), (6, 9))

    def test_alias(self):
        self.assertEqual(LEXICON.resolve("AWS"), LEXICON.resolve("Amazon Web Services"))

    def test_rejects_unsupported_and_absent(self):
        items = {r["skill"]: r for r in extract("resume")}
        self.assertEqual(items["Kubernetes"]["reason"], "skill_not_in_quote")
        self.assertEqual(items["SQL"]["reason"], "quote_not_in_sentence")
        self.assertEqual(items["AWS"]["status"], "accepted")

    def test_evidence_offsets(self):
        for doc in DOCUMENTS:
            for r in extract(doc):
                if r["status"] == "accepted":
                    self.assertEqual(DOCUMENTS[doc][r["start"]:r["end"]], r["evidence"])

    def test_corrects_unambiguous_sentence_id(self):
        sents = {s.sent_id: s for s in split_sentences("Python. Docker.")}
        verdict, sentence, _ = check({"sent_id": 8, "skill": "Docker", "quote": "Docker"}, sents, LEXICON)
        self.assertEqual(verdict, "sent_id_corrected")
        self.assertEqual(sentence.sent_id, 1)

    def test_ranking_uses_only_accepted_skills(self):
        jobs = run()["job_matches"]
        self.assertEqual(jobs[0]["coverage"], 0.75)
        self.assertEqual(jobs[0]["missing"], ["kubernetes"])
        self.assertEqual(jobs[1]["coverage"], 0.5)
        self.assertEqual(jobs[1]["missing"], ["sql"])

    def test_metrics(self):
        self.assertEqual(counts({"python", "sql"}, {"python", "docker"}), (1, 1, 1))
        self.assertEqual(micro([(1, 1, 1)]), (0.5, 0.5, 0.5))
        self.assertEqual(bootstrap_ci([(1, 1, 1)], reps=100), [(0.5, 0.5)] * 3)


if __name__ == "__main__":
    unittest.main()
