"""Bot 1 -- the detector. Scores a text and lists the sentences that read as AI.

Usage
  python detect.py --text "..."            score a string
  python detect.py --file path.txt|.docx   score a file
  python detect.py                         read stdin
Options
  --json out.json     machine-readable result
  --html out.html     standalone report to open in a browser
  --sensitivity low|normal|high
  --top N             how many flagged sentences to print (default 25)
  --quiet             print only the verdict line

Reading the output
  Document score   calibrated probability that the passage was LLM-written,
                   from the document head (sentence-length spread, punctuation,
                   vocabulary rates, marker density).
  Sentence score   same idea per sentence; the list is sorted worst first.
  Fingerprint      which writer the firing markers point at. Indicative only.
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from features import marker_hits, words_of
from markers import marker_by_id
from score import document_report, passage_score, sentence_scores

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODEL_PATH = os.path.join(ROOT, "data", "model.json")

SENSITIVITY = {"low": "fpr02", "normal": "fpr05", "high": "fpr10"}


def load_model(path=MODEL_PATH):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def read_input(args):
    raw = _read_raw(args)
    if "--raw" in args:
        return raw
    from textprep import clean_stats, clean_text
    cleaned = clean_text(raw)
    st = clean_stats(raw, cleaned)
    # a pasted document carries a title page, headings and a reference list;
    # scoring those as sentences produces noise, so they are dropped first
    if st["words_in"] and st["fraction_kept"] < 0.9 and "--quiet" not in args:
        sys.stderr.write(
            "input hygiene: kept {} of {} words as prose "
            "(headings, captions, references and title pages dropped; "
            "use --raw to score everything)\n".format(
                st["words_kept"], st["words_in"]))
    return cleaned if cleaned.strip() else raw


def _read_raw(args):
    if "--text" in args:
        return args[args.index("--text") + 1]
    if "--file" in args:
        path = args[args.index("--file") + 1]
        low = path.lower()
        if low.endswith(".docx"):
            from extract_docx import docx_text
            return docx_text(path)
        if low.endswith(".pdf"):
            from extract_pdfs import join_wrapped, pdf_text
            return "\n\n".join(join_wrapped(pdf_text(path)))
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    return sys.stdin.read()


# --------------------------------------------------------------------------
def score_sentences(text, model, precomputed=None):
    head = model["sentence_head"]
    rates = model.get("marker_rates", {})
    byid = marker_by_id()
    out = []
    items = precomputed if precomputed is not None else sentence_scores(text, head)
    for item in items:
        start, end, sent = item["start"], item["end"], item["text"]
        hits = item["hits"]
        p, z = item["score"], item["logit"]
        reasons = []
        for mid, spans in hits.items():
            m = byid.get(mid)
            if m is None:
                continue
            lift = rates.get(mid, {}).get("lift", 1.0)
            w = head["weights"].get("mk_" + mid, 0.0)
            reasons.append({
                "id": mid, "group": m["group"], "affinity": m["affinity"],
                "why": m["why"], "fix": m["fix"], "lift": lift, "weight": w,
                "hits": [{"start": s, "end": e, "text": t} for s, e, t in spans[:4]],
                "count": len(spans),
            })
        # worst offenders first: a marker matters if it is both heavily
        # weighted by the model and rare in the human corpus
        reasons.sort(key=lambda r: -(abs(r["weight"]) * (1.0 + min(r["lift"], 50) / 10.0)))
        out.append({
            "start": start, "end": end, "text": sent,
            "n_words": len(words_of(sent)),
            "score": p, "logit": z, "reasons": reasons,
        })
    return out


def fingerprint(text, model):
    """Which writer do the firing markers point at? Indicative, not proof."""
    rates = model.get("marker_rates", {})
    byid = marker_by_id()
    hits = marker_hits(text)
    tally = {"claude": 0.0, "claude_code": 0.0, "gpt": 0.0, "any": 0.0}
    detail = {"claude": [], "claude_code": [], "gpt": []}
    for mid, spans in hits.items():
        m = byid.get(mid)
        if m is None or m["group"] == "human":
            continue
        lift = min(rates.get(mid, {}).get("lift", 1.0), 40.0)
        weight = len(spans) * (1.0 + lift / 8.0)
        aff = m["affinity"]
        tally[aff] = tally.get(aff, 0.0) + weight
        if aff in detail:
            detail[aff].append(mid)
    specific = {k: v for k, v in tally.items() if k != "any"}
    total = sum(specific.values())
    shares = {k: (v / total if total else 0.0) for k, v in specific.items()}
    best = max(shares, key=lambda k: shares[k]) if total else None
    return {"shares": shares, "generic_weight": tally.get("any", 0.0),
            "leaning": best, "evidence": detail}


def verdict_from_bands(share, bands):
    """Verdict for a whole document, from the share of flagged words.

    The cut-offs are measured, not chosen: the top of the human range and the
    bottom of the AI range in the calibration corpus.
    """
    hi_human = bands.get("human_p95", 0.09)
    lo_ai = bands.get("ai_p05", 0.5)
    if share <= hi_human:
        return ("reads as human", "high" if share <= bands.get("human_median", 0.0) + 0.01
                else "moderate")
    if share >= max(lo_ai, 0.5):
        return "AI-written", "high"
    if share >= (hi_human + lo_ai) / 2:
        return "largely AI-written", "moderate"
    return "mixed: some passages read as AI", "moderate"


def verdict_text(p, thresholds, sens="normal"):
    thr = thresholds[SENSITIVITY[sens]]
    if p >= max(thr, 0.90):
        return "AI-written", "high"
    if p >= thr:
        return "likely AI-written", "moderate"
    if p >= thr * 0.6:
        return "mixed or AI-edited", "low"
    return "reads as human", "moderate" if p < thr * 0.3 else "low"


def analyse(text, model, sens="normal"):
    ps = passage_score(text, model)
    p_doc, z_doc, dfeat = ps["score"], ps["logit"], ps["doc_features"]
    sents = score_sentences(text, model, precomputed=ps["sentences"])
    sthr = model["sentence_head"]["thresholds"][SENSITIVITY[sens]]
    flagged = [s for s in sents if s["score"] >= sthr]
    flagged.sort(key=lambda s: -s["score"])
    thr_src = model.get("combiner_head") or model["document_head"]
    label, conf = verdict_text(p_doc, thr_src["thresholds"], sens)
    # Anything longer than a single passage is scored window by window: the
    # heads were fitted on passages, and the author needs to know which part
    # of a chapter reads as AI, not just that something in it does.
    doc_rep = None
    mode = "passage"
    bands = {}
    if dfeat["_n_words"] >= 400:
        doc_rep = document_report(text, model, SENSITIVITY[sens])
        mode = "document"
        bands = (model.get("document_bands_by_threshold", {}).get(SENSITIVITY[sens])
                 or model.get("document_bands", {}))
        label, conf = verdict_from_bands(doc_rep["share_flagged_words"], bands)
    prof = model.get("human_profile", {})
    deltas = {}
    for key, pk in (("d_burstiness", "burstiness"),
                    ("d_sent_mean", "sent_len_mean"),
                    ("d_emdash_per1k", "emdash_per1k"),
                    ("d_citation_per1k", "citation_per1k"),
                    ("d_number_per1k", "number_per1k"),
                    ("d_hot_per1k", "hot_per1k"),
                    ("d_kobak_per1k", "kobak_per1k"),
                    ("d_vague_per1k", "vague_per1k")):
        if pk in prof:
            deltas[pk] = {"text": dfeat.get(key, 0.0), "human_baseline": prof[pk]}
    return {
        "mode": mode,
        "document_report": doc_rep,
        "bands": (bands if mode == "document" else model.get("document_bands", {})),
        "n_words": int(dfeat["_n_words"]), "n_sentences": int(dfeat["_n_sents"]),
        "document_score": p_doc, "document_logit": z_doc,
        "verdict": label, "confidence": conf,
        "sensitivity": sens,
        "sentence_threshold": sthr,
        "document_threshold": thr_src["thresholds"][SENSITIVITY[sens]],
        "score_parts": ps["parts"],
        "flagged": flagged, "all_sentences": sents,
        "fingerprint": fingerprint(text, model),
        "style_vs_human": deltas,
        "group_counts": group_counts(text, model),
    }


def group_counts(text, model):
    byid = marker_by_id()
    hits = marker_hits(text)
    groups = {}
    for mid, spans in hits.items():
        m = byid.get(mid)
        if m is None:
            continue
        groups[m["group"]] = groups.get(m["group"], 0) + len(spans)
    return dict(sorted(groups.items(), key=lambda kv: -kv[1]))


# --------------------------------------------------------------------------
def print_report(res, top=25, quiet=False):
    bar = lambda p: "#" * int(round(p * 30)) + "." * (30 - int(round(p * 30)))  # noqa: E731
    print("=" * 74)
    print("AI-TEXT SCAN   {} words, {} sentences".format(res["n_words"], res["n_sentences"]))
    print("=" * 74)
    rep = res.get("document_report")
    if rep:
        share = rep["share_flagged_words"]
        print("AI-looking text: {:.0%}  [{}]".format(share, bar(share)))
        print("Verdict        : {}  (confidence: {})".format(
            res["verdict"].upper(), res["confidence"]))
        print("Measured bands : human writing stays under {:.0%}; AI documents "
              "start at {:.0%}".format(
                  res.get("bands", {}).get("human_p95", 0.09),
                  res.get("bands", {}).get("ai_p05", 0.54)))
        print("Passages       : {} of {} windows flagged (window score >= {:.2f})".format(
            sum(1 for w in rep["windows"] if w["flagged"]), rep["n_windows"],
            rep["threshold"]))
    else:
        print("Passage score  : {:.3f}  [{}]".format(
            res["document_score"], bar(res["document_score"])))
        print("Verdict        : {}  (confidence: {})".format(
            res["verdict"].upper(), res["confidence"]))
        print("Threshold used : {:.3f} (sensitivity: {})".format(
            res["document_threshold"], res["sensitivity"]))
    fp = res["fingerprint"]
    if fp["leaning"]:
        shares = ", ".join("{} {:.0f}%".format(k, v * 100)
                           for k, v in sorted(fp["shares"].items(), key=lambda kv: -kv[1]))
        print("Style leaning  : {}  ({})".format(fp["leaning"], shares))
    if quiet:
        return
    if res["group_counts"]:
        print("\nPattern families found:")
        for g, c in res["group_counts"].items():
            print("  {:<12} {:>4}".format(g, c))
    if res["style_vs_human"]:
        print("\nAgainst the human baseline (pre-2020 scientific writing):")
        for k, v in res["style_vs_human"].items():
            print("  {:<16} text {:8.2f}   human {:8.2f}".format(k, v["text"], v["human_baseline"]))
    if res.get("document_report"):
        rep = res["document_report"]
        print("\nPassage map (each line is about 250 words, in order):")
        for w in rep["windows"]:
            mark = "AI " if w["flagged"] else "   "
            blocks = int(round(w["score"] * 20))
            print("  {:>3}. {}{:.2f} |{}{}|".format(
                w["index"], mark, w["score"], "#" * blocks, "." * (20 - blocks)))
        worst = sorted((w for w in rep["windows"] if w["flagged"]),
                       key=lambda x: -x["score"])[:3]
        if worst:
            print("\n  Worst passages begin:")
            for w in worst:
                print("   {:>3}. {}...".format(w["index"], w["text"][:150]))

    print("\n" + "-" * 74)
    print("FLAGGED SENTENCES: {} of {} (score >= {:.3f})".format(
        len(res["flagged"]), res["n_sentences"], res["sentence_threshold"]))
    print("-" * 74)
    for i, s in enumerate(res["flagged"][:top], 1):
        print("\n{:>2}. [{:.3f}] {}".format(i, s["score"], s["text"][:300]))
        for r in s["reasons"][:4]:
            quoted = r["hits"][0]["text"][:60] if r["hits"] else ""
            print("      - {} ({}x{:.0f} vs human): \"{}\"".format(
                r["id"], r["count"], r["lift"], quoted))
            print("        {}".format(r["why"]))
    if len(res["flagged"]) > top:
        print("\n... {} more flagged sentences (use --top to show more)".format(
            len(res["flagged"]) - top))


def html_report(res, path):
    def esc(s):
        return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
    rows = []
    for i, s in enumerate(res["flagged"], 1):
        reasons = "".join(
            '<li><b>{}</b> &mdash; {} <span class="q">"{}"</span></li>'.format(
                esc(r["id"]), esc(r["why"]), esc(r["hits"][0]["text"][:70] if r["hits"] else ""))
            for r in s["reasons"][:5])
        rows.append(
            '<div class="s"><div class="hd"><span class="n">{}</span>'
            '<span class="sc">{:.3f}</span></div><p>{}</p><ul>{}</ul></div>'.format(
                i, s["score"], esc(s["text"]), reasons))
    html = """<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>AI text scan</title>
<style>
body{{font:15px/1.6 -apple-system,Segoe UI,Roboto,sans-serif;max-width:900px;margin:40px auto;padding:0 20px;color:#1a1a1a}}
h1{{font-size:22px;margin:0 0 4px}} .sub{{color:#666;font-size:13px;margin-bottom:24px}}
.score{{font-size:40px;font-weight:600}} .verdict{{font-size:18px;margin:4px 0 20px}}
.s{{border-left:3px solid #c62828;background:#fafafa;padding:10px 14px;margin:14px 0;border-radius:3px}}
.hd{{display:flex;justify-content:space-between;font-size:12px;color:#777}}
.sc{{font-variant-numeric:tabular-nums}} .s p{{margin:6px 0}}
.s ul{{margin:6px 0 0 18px;padding:0;font-size:13px;color:#444}}
.q{{color:#c62828;font-family:ui-monospace,Menlo,monospace;font-size:12px}}
table{{border-collapse:collapse;font-size:13px;margin:10px 0}}
td,th{{border-bottom:1px solid #eee;padding:4px 12px 4px 0;text-align:left}}
</style></head><body>
<h1>AI text scan</h1>
<div class="sub">{words} words &middot; {sents} sentences &middot; threshold {thr:.3f} ({sens} sensitivity)</div>
<div class="score">{score:.2f}</div>
<div class="verdict">{verdict} &nbsp;<span style="color:#888;font-size:14px">confidence: {conf}</span></div>
<h2 style="font-size:16px">Flagged sentences ({nflag})</h2>
{rows}
</body></html>""".format(
        words=res["n_words"], sents=res["n_sentences"], thr=res["sentence_threshold"],
        sens=res["sensitivity"], score=res["document_score"],
        verdict=esc(res["verdict"]), conf=res["confidence"],
        nflag=len(res["flagged"]), rows="\n".join(rows))
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(html)


def main():
    args = sys.argv[1:]
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    model = load_model()
    text = read_input(args)
    if not text.strip():
        print("no input text")
        return 1
    sens = "normal"
    if "--sensitivity" in args:
        sens = args[args.index("--sensitivity") + 1]
    res = analyse(text, model, sens)
    top = int(args[args.index("--top") + 1]) if "--top" in args else 25
    print_report(res, top=top, quiet="--quiet" in args)
    if "--json" in args:
        out = args[args.index("--json") + 1]
        slim = dict(res)
        slim.pop("all_sentences", None)
        with open(out, "w", encoding="utf-8") as fh:
            json.dump(slim, fh, indent=1)
        print("\njson -> {}".format(out))
    if "--html" in args:
        out = args[args.index("--html") + 1]
        html_report(res, out)
        print("html -> {}".format(out))
    return 0


if __name__ == "__main__":
    sys.exit(main())
