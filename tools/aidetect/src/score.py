"""Shared scoring: the three heads, and the combiner that produces the verdict.

Both calibrate.py (fitting) and detect.py (using) call combiner_features, so
the numbers at fit time and at run time are produced by the same code.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from features import (document_features, marker_hits, sentence_features,
                      split_sentences)
from markers import marker_by_id
from ml import predict, scale

# c_log_words is computed for the report but deliberately NOT a model feature:
# it was fitted on 90-320 word windows, so on a whole thesis it extrapolates and
# turns length alone into evidence of AI. Long inputs are windowed instead.
COMBINER_NAMES = ["c_doc_p", "c_sent_mean", "c_sent_top3", "c_frac_flagged",
                  "c_marker_evidence", "c_burstiness"]

WINDOW_WORDS = 250


def sentence_scores(text, sent_head):
    out = []
    for start, end, sent in split_sentences(text):
        f, hits = sentence_features(sent)
        p, z = predict(scale(f, sent_head["scaler"], sent_head["names"]),
                       sent_head["weights"], sent_head["bias"])
        out.append({"start": start, "end": end, "text": sent, "score": p,
                    "logit": z, "hits": hits})
    return out


def marker_evidence(text, sent_head, marker_lift):
    """Signed marker evidence: AI markers add, human markers subtract.

    Each hit is weighted by how much the sentence model relies on it and by how
    much rarer it is in human writing than in AI writing.
    """
    byid = marker_by_id()
    total = 0.0
    for mid, spans in marker_hits(text).items():
        m = byid.get(mid)
        if m is None:
            continue
        lift = marker_lift.get(mid, {}).get("lift", 1.0)
        w = sent_head["weights"].get("mk_" + mid, 0.0)
        sign = -1.0 if m["group"] == "human" else 1.0
        total += sign * len(spans) * abs(w) * min(lift, 30.0) / 10.0
    return total


def combiner_features(text, doc_head, sent_head, marker_lift, sthr,
                      precomputed_sentences=None):
    """Six numbers summarising a passage, robust to its length and layout."""
    dfeat = document_features(text)
    dp = predict(scale(dfeat, doc_head["scaler"], doc_head["names"]),
                 doc_head["weights"], doc_head["bias"])[0]
    sents = (precomputed_sentences if precomputed_sentences is not None
             else sentence_scores(text, sent_head))
    scores = sorted((s["score"] for s in sents), reverse=True)
    n = len(scores) or 1
    top3 = scores[:max(1, min(3, n))]
    nwords = max(dfeat["_n_words"], 1.0)
    return {
        "c_doc_p": dp,
        "c_sent_mean": sum(scores) / n if scores else 0.0,
        "c_sent_top3": sum(top3) / len(top3) if scores else 0.0,
        "c_frac_flagged": (sum(1 for s in scores if s >= sthr) / n) if scores else 0.0,
        "c_marker_evidence": marker_evidence(text, sent_head, marker_lift) / nwords * 100.0,
        "c_log_words": math.log(nwords),
        "c_burstiness": dfeat["d_burstiness"],
    }, dfeat, sents


def split_windows(text, target_words=WINDOW_WORDS):
    """Cut a long text into passage-sized windows at sentence boundaries.

    The heads were fitted on passages, so a whole document is scored window by
    window and the results are aggregated. This also shows which parts of a
    chapter read as AI, which is what an author actually needs.
    """
    from features import words_of
    sents = split_sentences(text)
    if not sents:
        return [(0, len(text), text)]
    windows = []
    cur, cw, start = [], 0, sents[0][0]
    for s, e, sent in sents:
        cur.append((s, e, sent))
        cw += len(words_of(sent))
        if cw >= target_words:
            windows.append((start, cur[-1][1], " ".join(x[2] for x in cur)))
            cur, cw = [], 0
            start = e
    if cur:
        tail = " ".join(x[2] for x in cur)
        if len(words_of(tail)) >= 60 or not windows:
            windows.append((start, cur[-1][1], tail))
        else:                      # fold a short tail into the last window
            ls, le, lt = windows[-1]
            windows[-1] = (ls, cur[-1][1], lt + " " + tail)
    return windows


def document_report(text, model, sens_key="fpr02"):
    """Score a whole document by windows, then aggregate.

    headline: the share of the document's words that sit in windows the model
    calls AI. It is a proportion, not a probability, and it is what the report
    shows for anything longer than one passage.
    """
    from features import words_of
    comb = model.get("combiner_head") or model["document_head"]
    thr = comb["thresholds"][sens_key]
    windows = split_windows(text)
    rows = []
    for i, (s, e, wt) in enumerate(windows, 1):
        ps = passage_score(wt, model)
        nw = len(words_of(wt))
        rows.append({"index": i, "start": s, "end": e, "n_words": nw,
                     "score": ps["score"], "parts": ps["parts"],
                     "text": wt, "flagged": ps["score"] >= thr})
    total_words = sum(r["n_words"] for r in rows) or 1
    flagged_words = sum(r["n_words"] for r in rows if r["flagged"])
    scores = [r["score"] for r in rows]
    return {
        "n_windows": len(rows),
        "windows": rows,
        "threshold": thr,
        "share_flagged_words": flagged_words / total_words,
        "share_flagged_windows": sum(1 for r in rows if r["flagged"]) / max(len(rows), 1),
        "mean_window_score": sum(scores) / max(len(scores), 1),
        "max_window_score": max(scores) if scores else 0.0,
        "median_window_score": sorted(scores)[len(scores) // 2] if scores else 0.0,
    }


def passage_score(text, model, precomputed_sentences=None):
    """The number the user sees, plus the parts it was built from."""
    sent_head = model["sentence_head"]
    doc_head = model["document_head"]
    comb = model.get("combiner_head")
    lift = model.get("marker_rates", {})
    sthr = (comb or {}).get("sentence_threshold_used",
                            sent_head["thresholds"]["fpr05"])
    cf, dfeat, sents = combiner_features(text, doc_head, sent_head, lift, sthr,
                                         precomputed_sentences)
    if comb:
        p, z = predict(scale(cf, comb["scaler"], comb["names"]),
                       comb["weights"], comb["bias"])
    else:                      # fall back to the document head alone
        p, z = cf["c_doc_p"], 0.0
    return {"score": p, "logit": z, "parts": cf, "doc_features": dfeat,
            "sentences": sents}
