"""Sentence splitting and feature extraction for the AI-text detector.

Pure standard library. Two levels of features:

  sentence_features(sent)  -> dict of numbers for one sentence
  document_features(text)  -> dict of numbers for a whole passage

Both use the marker table in markers.py. Feature names are stable: the
calibrated weight file is keyed on them.
"""
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from markers import HOT_WORDS, KOBAK_STYLE, MARKERS, VAGUE_QUANTIFIERS

# --------------------------------------------------------------------------
# Sentence splitting
# --------------------------------------------------------------------------
ABBREV = {
    "e.g", "i.e", "etc", "cf", "vs", "al", "fig", "figs", "tab", "eq", "ref",
    "refs", "ca", "approx", "no", "nos", "pp", "p", "dr", "prof", "mr", "mrs",
    "ms", "st", "sp", "spp", "var", "min", "max", "sec", "hr", "hrs", "mol",
    "wt", "vol", "ed", "eds", "jr", "sr", "inc", "ltd", "co", "u.s", "u.k",
    "phd", "msc", "bsc", "d.c", "a.m", "p.m", "approx", "resp", "viz",
}
SENT_END = re.compile(r"([.!?])([\"'”’\)\]]*)(\s+|$)")
TAIL_TOKEN = re.compile(r"([A-Za-z.]+)$")
LONE_CAPITAL = re.compile(r"\b[A-Z]$")


def split_sentences(text):
    """Split into sentences, keeping offsets. Returns [(start, end, sent)]."""
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    out = []
    start = 0
    for m in SENT_END.finditer(text):
        end = m.end(2)
        chunk = text[start:end]
        # only the last few characters before the stop matter; slicing the whole
        # prefix here would make this quadratic in document length
        cut = m.start(1)
        before = text[max(0, cut - 32):cut]
        tail = TAIL_TOKEN.search(before)
        token = tail.group(1).lower().rstrip(".") if tail else ""
        # abbreviation: don't split
        if token in ABBREV:
            continue
        # single capital initial (J. Green)
        if LONE_CAPITAL.search(before):
            continue
        # decimal number or numbered list (1. 2.)
        if before[-1:].isdigit() and m.group(1) == "." and re.match(r"\s*\d", text[end:end + 3]):
            continue
        if chunk.strip():
            out.append((start, end, chunk.strip()))
        start = m.end()
    if text[start:].strip():
        out.append((start, len(text), text[start:].strip()))
    # drop headings and fragments that are not sentences
    keep = []
    for s, e, sent in out:
        words = sent.split()
        if len(words) < 4:
            continue
        keep.append((s, e, sent))
    return keep


def split_paragraphs(text):
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


# --------------------------------------------------------------------------
# Small helpers
# --------------------------------------------------------------------------
WORD = re.compile(r"[A-Za-z][A-Za-z'’-]*")
FUNCTION_WORDS = set("""a an the of to in and or but for with on at by from as is are was were
be been being this that these those it its which who whom whose there here then than
not no nor so if when while because although though however thus hence whereas into
onto over under between among during after before about above below up down out off
can could may might must shall should will would do does did have has had we our us
they their them he she his her you your i me my""".split())
NOMINAL_SUFFIX = re.compile(r"\w+(?:tion|sion|ment|ance|ence|ity|ness|ism|ization|isation)\b", re.I)
PASSIVE = re.compile(r"\b(?:is|are|was|were|been|being|be)\s+(?:\w+ly\s+)?\w+(?:ed|en)\b", re.I)
NUMBER = re.compile(r"\b\d+(?:[.,]\d+)?\b")
CITATION = re.compile(r"(\b[A-Z][a-z]+ et al\.?|\[\d{1,3}(?:[,–-]\s?\d{1,3})*\]|\((?:19|20)\d\d\)|\b(?:19|20)\d\d[a-z]?\))")
HOT_RE = re.compile(r"\b(" + "|".join(sorted((re.escape(w) for w in HOT_WORDS), key=len, reverse=True)) + r")\b", re.I)
VAGUE_RE = re.compile(r"\b(" + "|".join(re.escape(w) for w in VAGUE_QUANTIFIERS) + r")\b", re.I)
CURLY = re.compile("[‘’“”]")
EMDASH = re.compile("[—–]")


def words_of(text):
    return WORD.findall(text)


def syllables(word):
    word = word.lower()
    groups = re.findall(r"[aeiouy]+", word)
    n = len(groups)
    if word.endswith("e") and n > 1:
        n -= 1
    return max(n, 1)


def safe_div(a, b):
    return a / b if b else 0.0


# --------------------------------------------------------------------------
# Sentence-level features
# --------------------------------------------------------------------------
def marker_hits(text):
    """Return {marker_id: [(start, end, matched_text), ...]} for one string."""
    hits = {}
    for m in MARKERS:
        found = [(mm.start(), mm.end(), mm.group(0)) for mm in m["pattern"].finditer(text)]
        if found:
            hits[m["id"]] = found
    return hits


def sentence_features(sent):
    ws = words_of(sent)
    n = len(ws)
    lower = [w.lower() for w in ws]
    long_words = [w for w in ws if len(w) >= 8]
    feats = {}
    hits = marker_hits(sent)
    for m in MARKERS:
        feats["mk_" + m["id"]] = float(len(hits.get(m["id"], ())))
    feats["f_len"] = float(n)
    feats["f_len_in_band"] = 1.0 if 14 <= n <= 28 else 0.0
    feats["f_mean_wordlen"] = safe_div(sum(len(w) for w in ws), n)
    feats["f_longword_rate"] = safe_div(len(long_words), n)
    feats["f_syll_per_word"] = safe_div(sum(syllables(w) for w in ws), n)
    feats["f_comma_rate"] = safe_div(sent.count(","), n) * 10
    feats["f_semicolon"] = float(sent.count(";"))
    feats["f_colon"] = float(sent.count(":"))
    feats["f_paren"] = float(sent.count("("))
    feats["f_emdash"] = float(len(EMDASH.findall(sent)))
    feats["f_curly"] = float(len(CURLY.findall(sent)))
    feats["f_funcword_rate"] = safe_div(sum(1 for w in lower if w in FUNCTION_WORDS), n)
    feats["f_nominal_rate"] = safe_div(len(NOMINAL_SUFFIX.findall(sent)), n) * 10
    feats["f_passive"] = float(len(PASSIVE.findall(sent)))
    feats["f_has_number"] = 1.0 if NUMBER.search(sent) else 0.0
    feats["f_has_citation"] = 1.0 if CITATION.search(sent) else 0.0
    feats["f_kobak_rate"] = safe_div(sum(1 for w in lower if w in KOBAK_STYLE), n) * 10
    feats["f_hot_rate"] = safe_div(len(HOT_RE.findall(sent)), n) * 10
    feats["f_vague_rate"] = safe_div(len(VAGUE_RE.findall(sent)), n) * 10
    feats["f_and_count"] = float(lower.count("and"))
    feats["f_startcap_conj"] = 1.0 if re.match(r"^(And|But|So|Yet)\b", sent) else 0.0
    feats["f_quote"] = 1.0 if '"' in sent or "“" in sent else 0.0
    return feats, hits


SENT_FEATURE_NAMES = None


def sentence_feature_names():
    global SENT_FEATURE_NAMES
    if SENT_FEATURE_NAMES is None:
        f, _ = sentence_features("A placeholder sentence for naming, with words in it.")
        SENT_FEATURE_NAMES = sorted(f.keys())
    return SENT_FEATURE_NAMES


# --------------------------------------------------------------------------
# Document-level features
# --------------------------------------------------------------------------
def document_features(text):
    sents = [s for _a, _b, s in split_sentences(text)]
    paras = split_paragraphs(text)
    ws = words_of(text)
    n = len(ws)
    lower = [w.lower() for w in ws]
    feats = {}
    per1k = lambda c: safe_div(c, n) * 1000.0  # noqa: E731

    lens = [len(words_of(s)) for s in sents] or [0]
    mean_len = safe_div(sum(lens), len(lens))
    var = safe_div(sum((x - mean_len) ** 2 for x in lens), len(lens))
    sd = math.sqrt(var)
    feats["d_sent_mean"] = mean_len
    feats["d_sent_sd"] = sd
    feats["d_burstiness"] = safe_div(sd, mean_len)          # humans higher
    feats["d_short_frac"] = safe_div(sum(1 for x in lens if x <= 8), len(lens))
    feats["d_long_frac"] = safe_div(sum(1 for x in lens if x >= 40), len(lens))
    feats["d_band_frac"] = safe_div(sum(1 for x in lens if 14 <= x <= 28), len(lens))

    plens = [len(words_of(p)) for p in paras] or [0]
    pmean = safe_div(sum(plens), len(plens))
    pvar = safe_div(sum((x - pmean) ** 2 for x in plens), len(plens))
    feats["d_para_mean"] = pmean
    feats["d_para_cv"] = safe_div(math.sqrt(pvar), pmean)   # humans higher

    types = set(lower)
    feats["d_ttr"] = safe_div(len(types), n)
    counts = {}
    for w in lower:
        counts[w] = counts.get(w, 0) + 1
    feats["d_hapax"] = safe_div(sum(1 for w, c in counts.items() if c == 1), max(len(types), 1))

    feats["d_emdash_per1k"] = per1k(len(EMDASH.findall(text)))
    feats["d_curly_per1k"] = per1k(len(CURLY.findall(text)))
    feats["d_semicolon_per1k"] = per1k(text.count(";"))
    feats["d_colon_per1k"] = per1k(text.count(":"))
    feats["d_paren_per1k"] = per1k(text.count("("))
    feats["d_excl_per1k"] = per1k(text.count("!"))
    feats["d_question_per1k"] = per1k(text.count("?"))
    feats["d_citation_per1k"] = per1k(len(CITATION.findall(text)))
    feats["d_number_per1k"] = per1k(len(NUMBER.findall(text)))
    feats["d_kobak_per1k"] = per1k(sum(1 for w in lower if w in KOBAK_STYLE))
    feats["d_hot_per1k"] = per1k(len(HOT_RE.findall(text)))
    feats["d_vague_per1k"] = per1k(len(VAGUE_RE.findall(text)))
    feats["d_nominal_per1k"] = per1k(len(NOMINAL_SUFFIX.findall(text)))
    feats["d_passive_per1k"] = per1k(len(PASSIVE.findall(text)))
    feats["d_funcword_rate"] = safe_div(sum(1 for w in lower if w in FUNCTION_WORDS), n)
    feats["d_bullet_per1k"] = per1k(len(re.findall(r"(?m)^\s*[-*+•]\s+", text)))
    feats["d_bold_per1k"] = per1k(len(re.findall(r"\*\*[^*]+\*\*", text)))
    feats["d_heading_per1k"] = per1k(len(re.findall(r"(?m)^#{1,6}\s+", text)))

    # repeated sentence openings: LLMs recycle a small set
    openings = [" ".join(words_of(s)[:2]).lower() for s in sents if words_of(s)]
    ocounts = {}
    for o in openings:
        ocounts[o] = ocounts.get(o, 0) + 1
    feats["d_opening_repeat"] = safe_div(
        sum(c for c in ocounts.values() if c > 1), max(len(openings), 1))

    # marker rates per group
    all_hits = marker_hits(text)
    groups = {}
    for m in MARKERS:
        c = len(all_hits.get(m["id"], ()))
        groups[m["group"]] = groups.get(m["group"], 0) + c
    for g in sorted({m["group"] for m in MARKERS}):
        feats["g_" + g] = per1k(groups.get(g, 0))

    feats["_n_words"] = float(n)
    feats["_n_sents"] = float(len(sents))
    return feats


DOC_FEATURE_NAMES = None


def document_feature_names():
    global DOC_FEATURE_NAMES
    if DOC_FEATURE_NAMES is None:
        sample = ("One sentence here. Another sentence follows it, slightly longer "
                  "than the first one.\n\nA second paragraph of text.")
        f = document_features(sample)
        DOC_FEATURE_NAMES = sorted(k for k in f if not k.startswith("_"))
    return DOC_FEATURE_NAMES


if __name__ == "__main__":
    demo = ("It's worth noting that the assay underscores a pivotal shift. "
            "We measured 42% knockdown at 50 nM (Smith et al., 2011), p < 0.01. "
            "This isn't just a technical detail — it's a fundamental change, "
            "highlighting the robust, comprehensive, and seamless nature of the approach.")
    for _s, _e, sent in split_sentences(demo):
        f, h = sentence_features(sent)
        print("-", sent[:70])
        print("   markers:", sorted(h.keys()))
    print()
    d = document_features(demo)
    print("doc features:", len(document_feature_names()))
    print("burstiness", round(d["d_burstiness"], 3), "hot/1k", round(d["d_hot_per1k"], 1))
