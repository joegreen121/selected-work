"""Tests for the AI text checker.

Run it with

    python tests/test_detector.py

Nothing here needs the internet, and nothing is modified: the tests read the
fitted model in data/model.json, score the fixtures in tests/fixtures, and
check both bots still behave the way they were measured to behave.

Every number asserted below was measured first and then written down. Where a
margin is thin the test says so in a comment, so a future failure can be read
as "this moved" rather than "this broke".
"""
import json
import os
import sys
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "src"))
try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:                                           # noqa: BLE001
    pass

import humanize as HM                                       # noqa: E402
from detect import analyse, load_model                      # noqa: E402
from features import split_sentences                        # noqa: E402
from score import COMBINER_NAMES                            # noqa: E402
from textprep import clean_text                             # noqa: E402

FIX = os.path.join(ROOT, "tests", "fixtures")
MODEL = load_model()
STYLE = HM.load_style()


def _read_or_skip(path, what):
    """Read a file, or skip the test if it is not in this copy of the repo.

    The public repository ships the fitted model but not the training corpus
    or the two human fixtures: one is a published paper still in copyright,
    the other is the author's own thesis prose. See tests/fixtures/README.md
    for how to supply your own. Every test that needs withheld text skips
    here rather than failing, so a fresh clone runs green on what it can
    actually check.
    """
    if not os.path.exists(path):
        raise unittest.SkipTest("%s is not shipped in the public repo: %s"
                                % (what, os.path.basename(path)))
    with open(path, encoding="utf-8", errors="replace") as fh:
        return clean_text(fh.read())


def fixture(name):
    return _read_or_skip(os.path.join(FIX, name), "this fixture")


def corpus_file(*parts):
    return _read_or_skip(os.path.join(ROOT, "corpus", *parts),
                         "the training corpus")


def share_or_score(res):
    """The number the verdict was taken from, whichever mode it ran in."""
    rep = res.get("document_report")
    return rep["share_flagged_words"] if rep else res["document_score"]


class AIText(unittest.TestCase):
    """Bot 1 must catch AI prose."""

    def test_claude_sample_is_called_ai(self):
        res = analyse(fixture("ai_claude_sample.txt"), MODEL)
        self.assertIn("AI", res["verdict"], res["verdict"])
        self.assertGreater(share_or_score(res), 0.8)

    def test_gpt_sample_is_called_ai(self):
        res = analyse(fixture("gpt_sample.txt"), MODEL)
        self.assertIn("AI", res["verdict"], res["verdict"])

    def test_ai_text_produces_a_sentence_list(self):
        """The list is the point of bot 1, not the headline number."""
        res = analyse(fixture("ai_claude_sample.txt"), MODEL)
        self.assertGreaterEqual(len(res["flagged"]), 3)
        for s in res["flagged"]:
            self.assertTrue(s["reasons"], "a flagged sentence with no reason given")
            for r in s["reasons"]:
                self.assertTrue(r["why"].strip())
                self.assertTrue(r["hits"], "a reason with no span to highlight")


class HumanText(unittest.TestCase):
    """Bot 1 must leave real human writing alone. This is the costly error."""

    def test_his_own_prose_reads_as_human(self):
        res = analyse(fixture("human_jg_sample.txt"), MODEL)
        self.assertEqual(res["verdict"], "reads as human")

    def test_published_paper_reads_as_human(self):
        res = analyse(fixture("human_paper_sample.txt"), MODEL)
        self.assertEqual(res["verdict"], "reads as human")

    def test_whole_msc_thesis_reads_as_human(self):
        """His 2020 MSc thesis, end to end.

        It measured 0.136 against a human ceiling of 0.139, so the margin is
        thin and the assertion is the one that matters: it is not called AI.
        """
        res = analyse(corpus_file("human", "msc_thesis.txt"), MODEL)
        self.assertNotIn("AI", res["verdict"], res["verdict"])
        self.assertLess(share_or_score(res), 0.25)

    def test_blind_thesis_reads_as_human(self):
        """A 2012 thesis by someone else, held out of fitting entirely."""
        res = analyse(corpus_file("human", "theses", "2012_Assaf_Thesis_final_a.txt"),
                      MODEL)
        self.assertEqual(res["verdict"], "reads as human")
        self.assertLess(share_or_score(res), 0.10)


class MeasuredSeparation(unittest.TestCase):
    """The numbers recorded at calibration, asserted so they cannot quietly rot."""

    def test_head_aucs(self):
        ev = {h: MODEL[h]["eval"] for h in
              ("sentence_head", "document_head", "combiner_head")}
        self.assertGreaterEqual(ev["combiner_head"]["test"]["auc"], 0.99)
        self.assertGreaterEqual(ev["combiner_head"]["blind"]["auc"], 0.95)
        self.assertGreaterEqual(ev["document_head"]["test"]["auc"], 0.95)
        self.assertGreaterEqual(ev["document_head"]["blind"]["auc"], 0.95)
        # One sentence in isolation is genuinely ambiguous; this head is the
        # weakest on purpose, and the combiner is what the verdict rests on.
        self.assertGreaterEqual(ev["sentence_head"]["test"]["auc"], 0.85)
        self.assertGreaterEqual(ev["sentence_head"]["blind"]["auc"], 0.75)

    def test_bands_do_not_overlap(self):
        for key, bands in MODEL["document_bands_by_threshold"].items():
            self.assertLess(bands["human_p95"], bands["ai_p05"],
                            "human and AI ranges overlap at " + key)

    def test_no_single_document_overlaps(self):
        """Stronger than the percentiles: no human document scores as high as
        any AI document in the whole calibration set."""
        rows = MODEL["document_bands_per_source"]
        human = [r["share"] for r in rows if r["label"] == "human"]
        ai = [r["share"] for r in rows if r["label"] == "ai"]
        self.assertGreaterEqual(len(human), 40)
        self.assertGreaterEqual(len(ai), 40)
        self.assertLess(max(human), min(ai),
                        "highest human %.3f vs lowest AI %.3f" % (max(human), min(ai)))

    def test_holdout_sources_on_both_sides(self):
        """A blind set with only one class would make the blind AUC meaningless,
        which is a mistake this project already made once."""
        rows = MODEL["document_bands_per_source"]
        held = {r["label"] for r in rows if r.get("holdout")}
        self.assertEqual(held, {"human", "ai"})

    def test_corpus_is_both_large_and_mixed(self):
        c = MODEL["corpus"]
        self.assertGreater(c["human_words"], 150000)
        self.assertGreater(c["ai_words"], 150000)
        self.assertIn("claude_code", c["ai_source_registers"])
        self.assertIn("claude_doc", c["ai_source_registers"])
        self.assertIn("gpt", c["ai_source_registers"])


class GenreAndFormat(unittest.TestCase):
    """Authorship, not file format. The first version of this detector scored a
    perfect AUC by reading markdown bullets, which is why these exist."""

    def test_markdown_does_not_make_human_text_ai(self):
        human = fixture("human_paper_sample.txt")
        plain = analyse(human, MODEL)
        dressed = analyse(self.as_markdown(human), MODEL)
        self.assertEqual(plain["verdict"], dressed["verdict"])

    @staticmethod
    def as_markdown(text):
        out = ["## Results", ""]
        for i, para in enumerate(p for p in text.split("\n\n") if p.strip()):
            out.append(("- **Point %d.** " % (i + 1)) + para.strip())
        return "\n\n".join(out)

    def test_combiner_has_no_length_feature(self):
        """c_log_words was fitted on 90-320 word windows and extrapolated
        absurdly on a whole thesis. It must stay out of the model."""
        self.assertNotIn("c_log_words", COMBINER_NAMES)
        self.assertEqual(COMBINER_NAMES, MODEL["combiner_names"])

    def test_apparatus_is_dropped_before_scoring(self):
        raw = "\n".join([
            "THE ROLE OF PD-L1 IN TUMOUR IMMUNE EVASION",
            "A thesis submitted for the degree of Master of Science",
            "Table of Contents",
            "1. Introduction ....................................... 1",
            "2. Materials and Methods ............................. 14",
            "Figure 3. Western blot of PD-L1 expression in treated cells.",
            "Smith J, Jones A, Brown K. Nature. 2015;521(7551):232-236.",
            "PD-L1 expression rose after interferon treatment, and the effect "
            "was lost when the receptor was blocked.",
        ])
        kept = clean_text(raw)
        self.assertIn("PD-L1 expression rose after interferon", kept)
        for junk in ("Table of Contents", "Nature. 2015", "Figure 3.",
                     "submitted for the degree"):
            self.assertNotIn(junk, kept, junk + " survived the clean-up")


class Performance(unittest.TestCase):
    def test_sentence_splitting_stays_linear(self):
        """It was quadratic once: 11 s and 2.9 GB on one thesis."""
        unit = ("PD-L1 expression was measured in triplicate (n = 3, p < 0.01). "
                "The signal fell after treatment, as described previously. ")
        small, big = unit * 200, unit * 1600
        t0 = time.time()
        split_sentences(small)
        t_small = time.time() - t0
        t0 = time.time()
        split_sentences(big)
        t_big = time.time() - t0
        self.assertLess(t_big, 3.0, "%.2f s to split %d characters" %
                        (t_big, len(big)))
        # 8x the text should cost about 8x, not 64x.
        self.assertLess(t_big, max(t_small, 0.005) * 30)


class Rewriter(unittest.TestCase):
    """Bot 2. It may cut padding and plain a word down. It may not invent
    content, and it may not leave broken English behind."""

    def rewrite(self, sent):
        res = analyse(sent, MODEL)
        reasons = res["flagged"][0]["reasons"] if res["flagged"] else []
        return HM.rewrite_sentence(sent, MODEL, STYLE, reasons)

    def test_removes_the_patterns_it_names(self):
        out = self.rewrite(
            "It's not just about the receptor itself, but rather about how it "
            "fundamentally reshapes the broader immune landscape.")
        self.assertTrue(out["patterns_removed"], out)
        self.assertLess(len(out["patterns_left"]), len(out["markers_before"]))

    def test_invents_no_numbers(self):
        before = ("Importantly, this finding underscores the critical role that "
                  "PD-L1 plays in tumour immune evasion.")
        out = self.rewrite(before)
        new_digits = [c for c in out["after"] if c.isdigit()]
        self.assertEqual(new_digits, [c for c in before if c.isdigit()])

    def test_keeps_the_content_words(self):
        """Rewriting is editing, not summarising."""
        before = ("Moreover, it is important to note that PD-L1 expression was "
                  "significantly elevated following interferon treatment.")
        out = self.rewrite(before)
        for word in ("PD-L1", "interferon"):
            self.assertIn(word, out["after"], word + " was lost in the rewrite")

    def test_leaves_no_broken_english(self):
        cases = [
            "Furthermore, PD-L1 plays a crucial role in regulating T cell activity.",
            "Let me walk you through the mechanism of exon skipping.",
            "This is not just a technical detail, it's a fundamental shift.",
            "Delving into the data, we can see that expression levels varied.",
            "It's worth noting that the assay was performed in triplicate.",
        ]
        for before in cases:
            out = self.rewrite(before)
            after = out["after"].strip()
            if not after:
                continue                        # a whole-sentence deletion is a
                                                # legitimate answer for chat framing
            with self.subTest(sentence=before):
                self.assertRegex(after, r"[.!?]$")
                self.assertEqual(after[0], after[0].upper())
                for broken in (" a important", " a elevated", " an role",
                               "regulats", "  ", " ,", " .", "does plays"):
                    self.assertNotIn(broken, after, repr(broken) + " in " + after)

    def test_a_sentence_with_content_is_not_deleted(self):
        """The delete-whole rule over-fired on this one: the framing is chatty
        but 'the mechanism of exon skipping' is the author's own point."""
        out = self.rewrite("Let's dive into the mechanism of exon skipping.")
        self.assertIn("exon skipping", out["after"])

    def test_facts_are_handed_back_to_the_author(self):
        """Anything needing a number or a citation is an instruction, never a
        guess."""
        out = self.rewrite(
            "Studies have shown that PD-L1 blockade dramatically improves "
            "survival in a significant number of patients.")
        hints = " ".join(out["manual_fixes"]) + " ".join(
            e["edit"] for e in out["edits"])
        self.assertTrue(out["manual_fixes"] or out["patterns_left"],
                        "an unsourced claim passed with no note to the author")
        self.assertNotRegex(out["after"], r"\b\d+(\.\d+)?\s*%")


class StyleLearning(unittest.TestCase):
    """The unprompted scanner: rules mined from how he actually edited."""

    def test_rules_exist_and_are_evidenced(self):
        path = os.path.join(ROOT, "data", "joseph_style.json")
        if not os.path.exists(path):
            # Withheld from the public repo: it is mined from the author's own
            # sentences. Run src/watch_style.py on your own edits to rebuild it.
            raise unittest.SkipTest("the learned style file is not shipped")
        with open(path, encoding="utf-8") as fh:
            style = json.load(fh)
        self.assertGreater(style["learned_from_pairs"], 20)
        rules = style["rules"]["marker_rules"]
        self.assertTrue(rules)
        evidenced = 0
        for mid, r in rules.items():
            with self.subTest(marker=mid):
                self.assertTrue(r["why"].strip())
                if r["present"] == 0:
                    # A marker he only ever introduced. It must say so rather
                    # than claim a removal rate of zero.
                    self.assertGreater(r.get("added", 0), 0,
                                       "a rule with no evidence either way")
                    self.assertIsNone(r["removal_rate"])
                    continue
                evidenced += 1
                self.assertLessEqual(r["removed"], r["present"])
                self.assertAlmostEqual(r["removal_rate"],
                                       r["removed"] / r["present"], places=6)
                self.assertTrue(r["examples"], "a rule with no example edit")
        self.assertGreaterEqual(evidenced, 4, "too few rules carry real evidence")

    def test_written_rules_are_readable(self):
        path = os.path.join(ROOT, "docs", "STYLE_RULES.md")
        self.assertTrue(os.path.exists(path))
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
        self.assertIn("#", text)
        self.assertGreater(len(text), 500)


if __name__ == "__main__":
    unittest.main(verbosity=2)
