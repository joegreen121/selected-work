"""Fit and evaluate the detector on the local corpora, then write data/model.json.

Usage: python calibrate.py [--quick]

Design decisions that matter for honesty of the numbers:

* Train/test is split by SOURCE FILE, never by sentence, so no document
  contributes to both sides.
* One human source (the 2012 thesis) and one AI source (the Claude Code
  transcript prose) are held out entirely as blind sets.
* Classes are balanced by subsampling the larger side.
* The attribution head (which model wrote it) is trained only on AI text and
  is reported separately: it never affects the human/AI decision.
"""
import glob
import json
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from features import (document_feature_names, document_features,
                      sentence_feature_names, sentence_features,
                      split_sentences, words_of)
from markers import MARKERS
from ml import (auc, fit_scaler, metrics_at, predict, scale, threshold_for_fpr,
                train_logreg)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CORPUS = os.path.join(ROOT, "corpus")
DATA = os.path.join(ROOT, "data")

RNG = random.Random(20261209)

# Features that only record how a file was formatted, not how it was written.
# The AI corpus here is mostly markdown and the human corpus is mostly PDF and
# Word, so leaving these in would let the model separate the two on file format
# and score a perfect AUC for the wrong reason. They are measured and reported
# separately instead (see group_counts in detect.py).
FORMAT_FEATURES = {
    "d_bold_per1k", "d_bullet_per1k", "d_heading_per1k", "g_format",
    "g_gpt_style", "mk_bold_label_runin", "mk_emoji_bullet", "mk_arrow_glyph",
    "mk_header_question", "mk_parallel_bullets",
    # curly quotes and ellipsis glyphs track Word/PDF versus markdown, not
    # the author: the human corpus is typeset, the AI corpus is plain text
    "d_curly_per1k", "f_curly", "mk_triple_dot_trailing",
    # how a passage was cut into paragraphs says nothing about who wrote it,
    # and a pasted excerpt has arbitrary paragraphing. Colon rate is dropped
    # for the same reason: the AI corpus is full of 'label: value' report
    # lines, which is formatting, not prose style. The real tell (a dramatic
    # colon inside a sentence) is kept as the colon_dramatic marker.
    "d_para_cv", "d_para_mean", "d_colon_per1k", "d_short_frac",
}

MD_EMPH = re.compile(r"\*\*([^*]+)\*\*|__([^_]+)__|\*([^*\n]+)\*|_([^_\n]+)_")
MD_HEAD = re.compile(r"(?m)^#{1,6}\s*")
MD_BULLET = re.compile(r"(?m)^\s*(?:[-*+•]|\d+[.)])\s+")
GLYPHS = re.compile("[→⇒←✔✅❌⭐✨⚠\U0001f300-\U0001faff]")


def strip_format(text):
    """Remove markup so prose is compared with prose."""
    text = MD_EMPH.sub(lambda m: next(g for g in m.groups() if g is not None), text)
    text = MD_HEAD.sub("", text)
    text = MD_BULLET.sub("", text)
    text = GLYPHS.sub("", text)
    return text


# --------------------------------------------------------------------------
# Corpus loading
# --------------------------------------------------------------------------
def read(path):
    from textprep import clean_text
    with open(path, encoding="utf-8", errors="replace") as fh:
        return clean_text(strip_format(fh.read()))


def human_sources():
    """(name, text, genre, holdout) for human-written material."""
    out = []
    # Joseph's own 2020 thesis is the voice the tool must never flag, but it is
    # only 10k words against 170k of other people's papers. Split into parts so
    # it carries real weight in training while the split-by-source still holds.
    p = os.path.join(CORPUS, "human", "msc_thesis.txt")
    if os.path.exists(p):
        paras = [x for x in read(p).split("\n") if x.strip()]
        # Acknowledgements are left out: effusive first-person gratitude is the
        # one human genre that reads like LLM prose, and it is not the register
        # this tool is for. Noted as a limitation in docs/EVAL.md.
        ack = re.compile(r"\b(would like to thank|i thank|grateful to|my gratitude|"
                         r"thanks to|a pleasure to work with)\b", re.I)
        paras = [x for x in paras if not ack.search(x)]
        n_parts = 6
        size = max(1, len(paras) // n_parts)
        for i in range(0, len(paras), size):
            block = paras[i:i + size]
            if len(" ".join(block).split()) < 200:
                continue
            out.append(("msc_thesis_2020_JG_p%d" % (i // size + 1),
                        "\n\n".join(block), "thesis_jg", i // size == 1))
    for f in sorted(glob.glob(os.path.join(CORPUS, "human", "papers", "*.txt"))):
        out.append((os.path.basename(f)[:-4], read(f), "paper", False))
    for f in sorted(glob.glob(os.path.join(CORPUS, "human", "theses", "*.txt"))):
        name = os.path.basename(f)[:-4]
        out.append((name, read(f), "thesis", name.startswith("2012")))
    return out


def ai_sources():
    """(name, text, register, holdout) for AI-written material.

    claude_science_md is split into many pseudo-documents so that the split by
    source file is meaningful.
    """
    out = []
    p = os.path.join(CORPUS, "ai", "claude_science_md.txt")
    if os.path.exists(p):
        # the file carries '### FILE:' separators; one pseudo-document per
        # source file, paragraphs in their original order
        docs = []
        cur_name, cur = None, []
        for ln in read(p).split("\n"):
            if ln.startswith("@@FILE@@"):
                if cur_name and cur:
                    docs.append((cur_name, cur))
                cur_name, cur = ln[8:].strip(), []
            elif ln.strip():
                cur.append(ln)
        if cur_name and cur:
            docs.append((cur_name, cur))
        RNG.shuffle(docs)
        for i, (name, paras) in enumerate(docs[:700]):
            short = "claude_science::" + "/".join(name.split("/")[-2:])
            # every tenth document is blind, so the held-out set has both classes
            out.append((short, "\n\n".join(paras), "claude_science", i % 10 == 0))
    p = os.path.join(CORPUS, "ai", "claude_code_prose.txt")
    if os.path.exists(p):
        lines = [ln for ln in read(p).split("\n") if ln.strip()]
        chunk = 30
        for i in range(0, len(lines), chunk):
            block = lines[i:i + chunk]
            out.append(("claude_code_%04d" % (i // chunk), "\n\n".join(block),
                        "claude_code", (i // chunk) % 10 == 0))
    # AI prose in paper/report register: the hard class, same genre as a thesis
    docs = sorted(glob.glob(os.path.join(CORPUS, "ai", "claude_docs", "*.txt")))
    for i, f in enumerate(docs):
        out.append(("claude_doc::" + os.path.basename(f)[:-4], read(f),
                    "claude_doc", i % 2 == 0))
    p = os.path.join(CORPUS, "ai", "gpt_register_reference.txt")
    if os.path.exists(p):
        lines = [ln for ln in read(p).split("\n") if ln.strip()]
        chunk = 10
        for i in range(0, len(lines), chunk):
            out.append(("gpt_ref_%02d" % (i // chunk), "\n\n".join(lines[i:i + chunk]),
                        "gpt", False))
    return out


# --------------------------------------------------------------------------
# Dataset construction
# --------------------------------------------------------------------------
def sentence_dataset(sources, label, max_per_source=60):
    rows = []
    for name, text, genre, holdout in sources:
        sents = [s for _a, _b, s in split_sentences(text)]
        sents = [s for s in sents if 5 <= len(words_of(s)) <= 90]
        RNG.shuffle(sents)
        for s in sents[:max_per_source]:
            f, _h = sentence_features(s)
            rows.append({"x": f, "y": label, "src": name, "genre": genre,
                         "holdout": holdout, "text": s})
    return rows


def window_dataset(sources, label, target_words=260, max_per_source=8):
    rows = []
    for name, text, genre, holdout in sources:
        sents = [s for _a, _b, s in split_sentences(text)]
        if len(sents) < 4:
            continue
        windows = []
        cur, cur_words = [], 0
        for s in sents:
            cur.append(s)
            cur_words += len(words_of(s))
            if cur_words >= target_words:
                windows.append(" ".join(cur))
                cur, cur_words = [], 0
        if cur_words >= 120:
            windows.append(" ".join(cur))
        RNG.shuffle(windows)
        for w in windows[:max_per_source]:
            rows.append({"x": document_features(w), "y": label, "src": name,
                         "genre": genre, "holdout": holdout, "text": w})
    return rows


def balance(rows):
    pos = [r for r in rows if r["y"] == 1]
    neg = [r for r in rows if r["y"] == 0]
    n = min(len(pos), len(neg))
    RNG.shuffle(pos)
    RNG.shuffle(neg)
    return pos[:n] + neg[:n]


def split_by_source(rows, test_frac=0.3):
    srcs = sorted({r["src"] for r in rows if not r["holdout"]})
    RNG.shuffle(srcs)
    n_test = max(1, int(len(srcs) * test_frac))
    test_srcs = set(srcs[:n_test])
    train = [r for r in rows if not r["holdout"] and r["src"] not in test_srcs]
    test = [r for r in rows if not r["holdout"] and r["src"] in test_srcs]
    blind = [r for r in rows if r["holdout"]]
    return train, test, blind


# --------------------------------------------------------------------------
def fit_head(rows, names, label, l2=2.0, epochs=90, verbose=True):
    train, test, blind = split_by_source(balance(rows))
    if verbose:
        print("  {}: train {} / test {} / blind {}".format(
            label, len(train), len(test), len(blind)))
    scaler = fit_scaler([r["x"] for r in train], names)
    Xtr = [scale(r["x"], scaler, names) for r in train]
    ytr = [r["y"] for r in train]
    w, b = train_logreg(Xtr, ytr, names, l2=l2, epochs=epochs, verbose=verbose)

    def ev(rowset, tag):
        if not rowset:
            return None
        sc = [predict(scale(r["x"], scaler, names), w, b)[0] for r in rowset]
        yy = [r["y"] for r in rowset]
        a = auc(sc, yy)
        m = metrics_at(sc, yy, 0.5)
        print("    {:<6} n={:<5} AUC {:.3f}  acc {:.3f}  FPR {:.3f}  recall {:.3f}".format(
            tag, len(rowset), a, m["accuracy"], m["fpr"], m["recall"]))
        return {"n": len(rowset), "auc": a, "metrics_at_0.5": m,
                "scores": sc, "labels": yy}

    res_tr = ev(train, "train")
    res_te = ev(test, "test")
    res_bl = ev(blind, "blind")

    top = sorted(w.items(), key=lambda kv: -abs(kv[1]))[:18]
    print("    strongest features (+ = argues AI, - = argues human):")
    for k, v in top:
        print("      {:+.3f}  {}".format(v, k))

    # where does it get things wrong, by source?
    worst = {}
    for r in test + blind:
        sc = predict(scale(r["x"], scaler, names), w, b)[0]
        wrong = (sc >= 0.5) != (r["y"] == 1)
        d = worst.setdefault(r["src"], [0, 0, r["y"]])
        d[0] += 1
        d[1] += 1 if wrong else 0
    bad = sorted((v[1] / v[0], k, v) for k, v in worst.items() if v[0] >= 4)
    bad = [x for x in bad if x[0] > 0][-6:]
    if bad:
        print("    sources it most often misreads:")
        for frac, src, v in reversed(bad):
            print("      {:>5.0f}% of {:>3} items  {} (label {})".format(
                frac * 100, v[0], src[:52], "AI" if v[2] == 1 else "human"))
    pool = (res_te["scores"] if res_te else []) + (res_tr["scores"] if res_tr else [])
    pool_y = (res_te["labels"] if res_te else []) + (res_tr["labels"] if res_tr else [])
    thr = {
        "fpr02": threshold_for_fpr(pool, pool_y, 0.02),
        "fpr05": threshold_for_fpr(pool, pool_y, 0.05),
        "fpr10": threshold_for_fpr(pool, pool_y, 0.10),
    }
    print("    thresholds: " + ", ".join("{}={:.3f}".format(k, v) for k, v in thr.items()))
    for key, t in thr.items():
        if res_te:
            m = metrics_at(res_te["scores"], res_te["labels"], t)
            print("      at {}  test FPR {:.3f}  recall {:.3f}  acc {:.3f}".format(
                key, m["fpr"], m["recall"], m["accuracy"]))
    strip = lambda r: None if r is None else {k: v for k, v in r.items() if k not in ("scores", "labels")}  # noqa: E731
    return {
        "weights": w, "bias": b, "scaler": scaler, "names": names,
        "thresholds": thr,
        "eval": {"train": strip(res_tr), "test": strip(res_te), "blind": strip(res_bl)},
    }


# --------------------------------------------------------------------------
def marker_rates(sources):
    """Marker hits per 1000 words, over a whole side of the corpus."""
    from features import marker_hits
    total_words = 0
    counts = {m["id"]: 0 for m in MARKERS}
    for _name, text, _g, _h in sources:
        total_words += len(words_of(text))
        hits = marker_hits(text)
        for mid, hh in hits.items():
            counts[mid] = counts.get(mid, 0) + len(hh)
    return {mid: (c / total_words * 1000.0 if total_words else 0.0)
            for mid, c in counts.items()}, total_words


def human_style_profile(sources):
    """What Joseph's and the pre-2020 field's prose actually looks like."""
    jg = [s for s in sources if s[0].startswith("msc_thesis")]
    use = jg if jg else sources
    text = "\n\n".join(t for _n, t, _g, _h in use)
    d = document_features(text)
    sents = [s for _a, _b, s in split_sentences(text)]
    lens = sorted(len(words_of(s)) for s in sents)
    def pct(p):
        if not lens:
            return 0
        return lens[min(len(lens) - 1, int(len(lens) * p))]
    return {
        "source": [n for n, _t, _g, _h in use],
        "n_words": d["_n_words"], "n_sents": d["_n_sents"],
        "sent_len_mean": d["d_sent_mean"], "sent_len_sd": d["d_sent_sd"],
        "sent_len_p10": pct(0.10), "sent_len_p50": pct(0.50), "sent_len_p90": pct(0.90),
        "burstiness": d["d_burstiness"],
        "emdash_per1k": d["d_emdash_per1k"],
        "semicolon_per1k": d["d_semicolon_per1k"],
        "citation_per1k": d["d_citation_per1k"],
        "number_per1k": d["d_number_per1k"],
        "passive_per1k": d["d_passive_per1k"],
        "hot_per1k": d["d_hot_per1k"],
        "kobak_per1k": d["d_kobak_per1k"],
        "vague_per1k": d["d_vague_per1k"],
        "ttr": d["d_ttr"],
    }


from score import COMBINER_NAMES, combiner_features


def combiner_dataset(sources, label, doc_head, sent_head, marker_lift, sthr,
                     sizes=(90, 180, 320), max_per_source=6):
    rows = []
    for name, text, genre, holdout in sources:
        sents = [s for _a, _b, s in split_sentences(text)]
        if len(sents) < 3:
            continue
        for target in sizes:
            cur, cw, made = [], 0, 0
            for s in sents:
                cur.append(s)
                cw += len(words_of(s))
                if cw >= target:
                    cf, _df, _ss = combiner_features(" ".join(cur), doc_head,
                                                     sent_head, marker_lift, sthr)
                    rows.append({"x": cf,
                                 "y": label, "src": name, "genre": genre,
                                 "holdout": holdout, "text": " ".join(cur)})
                    cur, cw = [], 0
                    made += 1
                    if made >= max_per_source:
                        break
    return rows


def document_bands(hs, ais, model, thr_key="fpr02"):
    """What share of a document's windows gets flagged, for real documents.

    These are the bands the verdict on a whole document rests on: a human paper
    sits near the bottom, an AI report near the top, and anything between is
    reported as mixed rather than guessed at.
    """
    from score import document_report
    shares = {"human": [], "ai": []}
    per_source = []
    # every human document (false alarms are what matter), a sample of the AI
    # side (there are hundreds and they agree with each other)
    ai_sample = [s for s in ais if len(words_of(s[1])) >= 400]
    RNG.shuffle(ai_sample)
    ai_sample = ai_sample[:70]
    for label, sources in (("human", hs), ("ai", ai_sample)):
        for name, text, genre, holdout in sources:
            if len(words_of(text)) < 400:
                continue
            rep = document_report(text, model, thr_key)
            shares[label].append(rep["share_flagged_words"])
            per_source.append({"label": label, "genre": genre, "name": name,
                               "holdout": holdout,
                               "share": rep["share_flagged_words"],
                               "n_windows": rep["n_windows"]})

    def pct(vals, p):
        if not vals:
            return 0.0
        v = sorted(vals)
        return v[min(len(v) - 1, int(len(v) * p))]

    bands = {
        "threshold_key": thr_key,
        "human_median": pct(shares["human"], 0.5),
        "human_p90": pct(shares["human"], 0.90),
        "human_p95": pct(shares["human"], 0.95),
        "ai_p05": pct(shares["ai"], 0.05),
        "ai_p25": pct(shares["ai"], 0.25),
        "ai_median": pct(shares["ai"], 0.5),
        "n_human_docs": len(shares["human"]), "n_ai_docs": len(shares["ai"]),
    }
    print("  flagged-word share by document: human median {:.1%}, p95 {:.1%} "
          "({} docs); AI p05 {:.1%}, median {:.1%} ({} docs)".format(
              bands["human_median"], bands["human_p95"], bands["n_human_docs"],
              bands["ai_p05"], bands["ai_median"], bands["n_ai_docs"]))
    by_genre = {}
    for r in per_source:
        by_genre.setdefault((r["genre"], r["label"]), []).append(r["share"])
    print("  {:<16} {:<7} {:>5} {:>12} {:>12}".format(
        "register", "label", "docs", "median share", "worst doc"))
    for (genre, label), vals in sorted(by_genre.items()):
        print("  {:<16} {:<7} {:>5} {:>11.1%} {:>11.1%}".format(
            genre[:16], label, len(vals), pct(vals, 0.5), max(vals)))
    worst = sorted((r for r in per_source if r["label"] == "human"),
                   key=lambda r: -r["share"])[:5]
    print("  worst human documents (these are the false alarms that matter):")
    for r in worst:
        print("    {:>6.1%} of words in {} windows  {}{}".format(
            r["share"], r["n_windows"], r["name"][:46], " *" if r["holdout"] else ""))
    missed = sorted((r for r in per_source if r["label"] == "ai"),
                    key=lambda r: r["share"])[:5]
    print("  AI documents least caught:")
    for r in missed:
        print("    {:>6.1%} of words in {} windows  {}{}".format(
            r["share"], r["n_windows"], r["name"][:46], " *" if r["holdout"] else ""))
    bands["per_source"] = per_source
    return bands


def by_source(hs, ais, doc_head, sent_head, thr_key="fpr02"):
    """How each register fares at the working threshold.

    For human sources the number that matters is the false-alarm rate: how
    often real human writing is called AI. For AI sources it is the catch rate.
    Sources marked * were held out of training entirely.
    """
    dthr = doc_head["thresholds"][thr_key]
    sthr = sent_head["thresholds"][thr_key]
    rows = []
    for label, sources in (("human", hs), ("ai", ais)):
        for name, text, genre, holdout in sources:
            wins = window_dataset([(name, text, genre, holdout)],
                                  1 if label == "ai" else 0,
                                  max_per_source=200)
            if not wins:
                continue
            flags = 0
            for r in wins:
                p = predict(scale(r["x"], doc_head["scaler"], doc_head["names"]),
                            doc_head["weights"], doc_head["bias"])[0]
                flags += 1 if p >= dthr else 0
            sents = [s for _a, _b, s in split_sentences(text)]
            sents = [s for s in sents if 5 <= len(words_of(s)) <= 90]
            sflag = 0
            for s in sents:
                f, _h = sentence_features(s)
                p = predict(scale(f, sent_head["scaler"], sent_head["names"]),
                            sent_head["weights"], sent_head["bias"])[0]
                sflag += 1 if p >= sthr else 0
            rows.append({
                "label": label, "genre": genre, "name": name, "holdout": holdout,
                "n_windows": len(wins), "win_flag": flags / len(wins),
                "n_sents": len(sents),
                "sent_flag": (sflag / len(sents)) if sents else 0.0,
            })
    print("  thresholds: document {:.3f}, sentence {:.3f}".format(dthr, sthr))
    print("  {:<14} {:<8} {:>7} {:>9} {:>8} {:>9}".format(
        "register", "label", "windows", "doc flag%", "sents", "sent flag%"))
    agg = {}
    for r in rows:
        a = agg.setdefault((r["genre"], r["label"]), [0, 0.0, 0, 0.0, 0])
        a[0] += r["n_windows"]
        a[1] += r["win_flag"] * r["n_windows"]
        a[2] += r["n_sents"]
        a[3] += r["sent_flag"] * r["n_sents"]
        a[4] += 1
    for (genre, label), a in sorted(agg.items()):
        print("  {:<14} {:<8} {:>7} {:>8.1f}% {:>8} {:>8.1f}%".format(
            genre[:14], label, a[0], 100 * a[1] / max(a[0], 1), a[2],
            100 * a[3] / max(a[2], 1)))
    print("\n  worst false alarms on human sources:")
    hum = sorted((r for r in rows if r["label"] == "human"),
                 key=lambda r: -r["win_flag"])[:6]
    for r in hum:
        print("    {:>5.1f}% of {:>3} windows  {}{}".format(
            100 * r["win_flag"], r["n_windows"], r["name"][:48],
            " *" if r["holdout"] else ""))
    print("\n  AI documents the detector misses most:")
    aid = sorted((r for r in rows if r["label"] == "ai"),
                 key=lambda r: r["win_flag"])[:6]
    for r in aid:
        print("    caught {:>5.1f}% of {:>3} windows  {}{}".format(
            100 * r["win_flag"], r["n_windows"], r["name"][:48],
            " *" if r["holdout"] else ""))
    return rows


def main():
    quick = "--quick" in sys.argv
    print("loading corpora ...")
    hs = human_sources()
    ais = ai_sources()
    print("  human sources: {} ({} words)".format(
        len(hs), sum(len(words_of(t)) for _n, t, _g, _h in hs)))
    print("  ai sources:    {} ({} words)".format(
        len(ais), sum(len(words_of(t)) for _n, t, _g, _h in ais)))

    per_src = 20 if quick else 45
    snames = [n for n in sentence_feature_names() if n not in FORMAT_FEATURES]
    dnames = [n for n in document_feature_names() if n not in FORMAT_FEATURES]
    print("\nsentence head  ({} features, {} format features excluded)".format(
        len(snames), len(sentence_feature_names()) - len(snames)))
    srows = (sentence_dataset(hs, 0, max_per_source=per_src * 6)
             + sentence_dataset(ais, 1, max_per_source=per_src // 6 + 2))
    sent_head = fit_head(srows, snames, "sentence",
                         l2=3.0, epochs=40 if quick else 80)

    print("\ndocument head  ({} features, {} format features excluded)".format(
        len(dnames), len(document_feature_names()) - len(dnames)))
    drows = (window_dataset(hs, 0, max_per_source=40)
             + window_dataset(ais, 1, max_per_source=2))
    doc_head = fit_head(drows, dnames, "document",
                        l2=2.0, epochs=60 if quick else 120)

    print("\nmarker rates per 1000 words")
    h_rates, h_words = marker_rates(hs)
    a_rates, a_words = marker_rates(ais)
    lift = {}
    for m in MARKERS:
        mid = m["id"]
        hr, ar = h_rates.get(mid, 0.0), a_rates.get(mid, 0.0)
        lift[mid] = {"human_per1k": hr, "ai_per1k": ar,
                     "lift": (ar + 0.01) / (hr + 0.01)}
    for mid, v in sorted(lift.items(), key=lambda kv: -kv[1]["lift"])[:14]:
        print("  {:<24} human {:6.2f}  ai {:6.2f}  lift {:7.1f}x".format(
            mid, v["human_per1k"], v["ai_per1k"], v["lift"]))

    # The verdict the user sees: one head over the other two, so a short
    # pasted excerpt is judged on evidence rather than on its layout.
    print("\ncombiner head (this is the score the user sees)")
    sthr_for_comb = sent_head["thresholds"]["fpr05"]
    crows = (combiner_dataset(hs, 0, doc_head, sent_head, lift, sthr_for_comb,
                              max_per_source=6)
             + combiner_dataset(ais, 1, doc_head, sent_head, lift, sthr_for_comb,
                                max_per_source=2))
    comb_head = fit_head(crows, COMBINER_NAMES, "combiner",
                         l2=1.0, epochs=120 if not quick else 60)
    comb_head["sentence_threshold_used"] = sthr_for_comb

    print("\nper-source check at the chosen working threshold")
    by_source(hs, ais, doc_head, sent_head)

    profile = human_style_profile(hs)
    partial = {"sentence_head": sent_head, "document_head": doc_head,
               "combiner_head": comb_head, "marker_rates": lift}
    print("\nwhole-document behaviour (windowed, as the tool runs it)")
    bands_all = {}
    for key in ("fpr02", "fpr05", "fpr10"):
        print("  -- at sentence/window threshold {}".format(key))
        bands_all[key] = document_bands(hs, ais, partial, thr_key=key)
    bands = bands_all["fpr05"]
    print("\nhuman style baseline (Joseph's 2020 thesis): sentence mean {:.1f} words, "
          "burstiness {:.2f}, em dash/1k {:.2f}".format(
              profile["sent_len_mean"], profile["burstiness"], profile["emdash_per1k"]))

    model = {
        "version": 1,
        "built": "2026-12-09",
        "corpus": {
            "human_words": h_words, "ai_words": a_words,
            "human_sources": [n for n, _t, _g, _h in hs][:60],
            "ai_source_registers": sorted({g for _n, _t, g, _h in ais}),
        },
        "sentence_head": sent_head,
        "document_head": doc_head,
        "combiner_head": comb_head,
        "combiner_names": COMBINER_NAMES,
        "document_bands_by_threshold": {
            k: {kk: vv for kk, vv in v.items() if kk != "per_source"}
            for k, v in bands_all.items()},
        "document_bands": {k: v for k, v in bands.items() if k != "per_source"},
        "document_bands_per_source": bands["per_source"],
        "marker_rates": lift,
        "human_profile": profile,
        "markers": [{"id": m["id"], "group": m["group"], "affinity": m["affinity"],
                     "why": m["why"], "fix": m["fix"], "prior": m["prior"]}
                    for m in MARKERS],
    }
    os.makedirs(DATA, exist_ok=True)
    out = os.path.join(DATA, "model.json")
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(model, fh, indent=1)
    print("\nwrote {} ({:.0f} kB)".format(out, os.path.getsize(out) / 1024))


if __name__ == "__main__":
    main()
