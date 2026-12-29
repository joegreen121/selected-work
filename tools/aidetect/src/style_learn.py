"""Bot 2's teacher: learn how Joseph actually rewrites a sentence.

It reads the documents he works in, finds places where a sentence changed
between two saved versions (or between a Claude-written draft and the version
that ended up in his thesis), keeps the edits that moved the text away from
AI style, and turns them into rules.

Usage
  python style_learn.py                 scan the default folders
  python style_learn.py --dirs A B      scan these folders instead
  python style_learn.py --max-pairs N   stop after N edit pairs
  python style_learn.py --quiet

Writes
  data/joseph_style.json   profile + mined rules, read by humanize.py
  docs/STYLE_RULES.md      the same rules in plain English, with evidence

Nothing here leaves the machine, and no file is modified.
"""
import difflib
import glob
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from extract_docx import docx_text
from features import sentence_features, split_sentences, words_of
from ml import predict, scale

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "data")
DOCS = os.path.join(ROOT, "docs")

# The folders watched for successive saves of the same document, and the
# one document treated as the live manuscript. Both are yours to set:
#   AIDETECT_WATCH_DIRS  os.pathsep-separated list of folders
#   AIDETECT_LIVE_DOC    full path to the document being revised
DEFAULT_DIRS = [d for d in os.environ.get(
    "AIDETECT_WATCH_DIRS",
    os.pathsep.join([os.path.expanduser("~/Downloads"),
                     os.path.expanduser("~/Desktop")]),
).split(os.pathsep) if d]
LIVE_THESIS = os.environ.get("AIDETECT_LIVE_DOC", "")

# version tokens stripped to group saves of the same document together
VERSION_TOKENS = re.compile(
    r"(\s*\(?\b(?:v|ver|version)\s?\d+\b\)?|\s*\(autosaved\)|\s*\(recovered\)|"
    r"\s*\(\d+\)|\s*\brevised\b|\s*\bready\b|\s*\bfinal\b|\s*\bnew\b|"
    r"\s*\brebuilt\b|\s*\bfixed\b|\s*\(\d+\s*\w+\s*[\d-]+\)|"
    r"\s*\b\d{1,2}[- ]?(?:dec|nov|oct|sep|aug|jul|jun|may|apr|mar|feb|jan)\b[^)]*)",
    re.I)


def base_key(name):
    stem = os.path.splitext(os.path.basename(name))[0]
    stem = VERSION_TOKENS.sub("", stem)
    stem = re.sub(r"[^A-Za-z0-9]+", " ", stem).strip().lower()
    return re.sub(r"\s+", " ", stem)


def paragraphs(text):
    out = []
    for raw in text.split("\n"):
        p = raw.strip()
        if len(p.split()) < 8:
            continue
        if re.match(r"^[\u0590-\u05FF]", p):      # Hebrew front matter
            continue
        out.append(p)
    # the docx extractor repeats headers; keep first occurrence only
    seen = set()
    uniq = []
    for p in out:
        if p in seen:
            continue
        seen.add(p)
        uniq.append(p)
    return uniq


def load_doc(path):
    try:
        if path.lower().endswith(".docx"):
            return paragraphs(docx_text(path))
        with open(path, encoding="utf-8", errors="replace") as fh:
            return paragraphs(fh.read())
    except Exception as exc:  # noqa: BLE001
        sys.stderr.write("could not read {}: {}\n".format(path, exc))
        return []


# --------------------------------------------------------------------------
# Finding before/after pairs
# --------------------------------------------------------------------------
def version_chains(dirs):
    groups = {}
    for d in dirs:
        for f in glob.glob(os.path.join(d, "*.docx")):
            name = os.path.basename(f)
            if name.startswith("~$"):
                continue
            groups.setdefault(base_key(f), []).append(f)
    chains = []
    for key, files in groups.items():
        if len(files) < 2:
            continue
        files.sort(key=lambda p: os.path.getmtime(p))
        chains.append((key, files))
    return sorted(chains)


def changed_sentences(old_paras, new_paras, lo=0.45, hi=0.995):
    """Sentence pairs that were edited between two versions of a document."""
    pairs = []
    matcher = difflib.SequenceMatcher(
        None, [p[:160] for p in old_paras], [p[:160] for p in new_paras],
        autojunk=False)
    opcodes = matcher.get_opcodes()
    for tag, i1, i2, j1, j2 in opcodes:
        if tag != "replace":
            continue
        olds = old_paras[i1:i2]
        news = new_paras[j1:j2]
        for op in olds:
            best, best_r = None, 0.0
            for np_ in news:
                r = difflib.SequenceMatcher(None, op, np_, autojunk=False).ratio()
                if r > best_r:
                    best, best_r = np_, r
            if best is None or not (lo <= best_r <= hi):
                continue
            # descend to sentence level inside the paragraph
            os_ = [s for _a, _b, s in split_sentences(op)]
            ns_ = [s for _a, _b, s in split_sentences(best)]
            sm = difflib.SequenceMatcher(None, [s[:120] for s in os_],
                                         [s[:120] for s in ns_], autojunk=False)
            for t2, a1, a2, b1, b2 in sm.get_opcodes():
                if t2 != "replace":
                    continue
                for so in os_[a1:a2]:
                    cand, cr = None, 0.0
                    for sn in ns_[b1:b2]:
                        r = difflib.SequenceMatcher(None, so, sn, autojunk=False).ratio()
                        if r > cr:
                            cand, cr = sn, r
                    if cand and lo <= cr <= hi:
                        pairs.append({"before": so, "after": cand, "ratio": cr})
    return pairs


def draft_to_final_pairs(ai_dir, final_path, lo=0.55, hi=0.995):
    """Claude's draft paragraph next to the version that reached the thesis."""
    if not os.path.exists(final_path):
        return []
    final = load_doc(final_path)
    final_sents = []
    for p in final:
        final_sents.extend(s for _a, _b, s in split_sentences(p))
    index = {}
    for s in final_sents:
        key = tuple(sorted(w.lower() for w in words_of(s))[:6])
        index.setdefault(key, []).append(s)
    pairs = []
    for f in sorted(glob.glob(os.path.join(ai_dir, "*.txt"))):
        with open(f, encoding="utf-8", errors="replace") as fh:
            draft = fh.read()
        for p in paragraphs(draft):
            for so in (s for _a, _b, s in split_sentences(p)):
                ws = sorted(w.lower() for w in words_of(so))
                cands = []
                for k in (tuple(ws[:6]), tuple(ws[1:7]), tuple(ws[2:8])):
                    cands.extend(index.get(k, ()))
                best, br = None, 0.0
                for sn in cands:
                    r = difflib.SequenceMatcher(None, so, sn, autojunk=False).ratio()
                    if r > br:
                        best, br = sn, r
                if best and lo <= br <= hi:
                    pairs.append({"before": so, "after": best, "ratio": br,
                                  "origin": os.path.basename(f)})
    return pairs


# --------------------------------------------------------------------------
# Turning pairs into rules
# --------------------------------------------------------------------------
def ai_score(sent, model):
    head = model["sentence_head"]
    f, _h = sentence_features(sent)
    return predict(scale(f, head["scaler"], head["names"]),
                   head["weights"], head["bias"])[0]


def word_edits(before, after):
    bw = words_of(before)
    aw = words_of(after)
    sm = difflib.SequenceMatcher(None, [w.lower() for w in bw],
                                 [w.lower() for w in aw], autojunk=False)
    dels, ins, subs = [], [], []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "delete":
            dels.append(" ".join(bw[i1:i2]).lower())
        elif tag == "insert":
            ins.append(" ".join(aw[j1:j2]).lower())
        elif tag == "replace":
            if (i2 - i1) <= 6 and (j2 - j1) <= 6:
                subs.append((" ".join(bw[i1:i2]).lower(),
                             " ".join(aw[j1:j2]).lower()))
    return dels, ins, subs


def mine(pairs, model, quiet=False):
    kept = []
    for p in pairs:
        sb = ai_score(p["before"], model)
        sa = ai_score(p["after"], model)
        p["score_before"], p["score_after"] = sb, sa
        p["improved"] = sa < sb
        kept.append(p)
    improved = [p for p in kept if p["improved"]]
    if not quiet:
        print("  {} edit pairs, {} moved the sentence away from AI style".format(
            len(kept), len(improved)))

    del_counts, ins_counts, sub_counts = {}, {}, {}
    len_before = len_after = 0
    punct = {"emdash": [0, 0], "semicolon": [0, 0], "colon": [0, 0],
             "paren": [0, 0], "comma": [0, 0]}
    for p in improved:
        dels, ins, subs = word_edits(p["before"], p["after"])
        for d in dels:
            if 1 <= len(d.split()) <= 5:
                del_counts[d] = del_counts.get(d, 0) + 1
        for i in ins:
            if 1 <= len(i.split()) <= 5:
                ins_counts[i] = ins_counts.get(i, 0) + 1
        for a, b in subs:
            if a and b and a != b:
                sub_counts[(a, b)] = sub_counts.get((a, b), 0) + 1
        len_before += len(words_of(p["before"]))
        len_after += len(words_of(p["after"]))
        for key, ch in (("emdash", "\u2014"), ("semicolon", ";"),
                        ("colon", ":"), ("paren", "("), ("comma", ",")):
            punct[key][0] += p["before"].count(ch)
            punct[key][1] += p["after"].count(ch)

    # Pattern-level rules generalise where literal phrases do not: for every
    # marker, how often did Joseph remove it when it was there to remove?
    from features import marker_hits
    from markers import marker_by_id
    byid = marker_by_id()
    marker_rules = {}
    for p in improved:
        hb = marker_hits(p["before"])
        ha = marker_hits(p["after"])
        for mid in hb:
            if byid.get(mid, {}).get("group") == "human":
                continue
            rec = marker_rules.setdefault(mid, {"present": 0, "removed": 0,
                                                "reduced": 0, "examples": []})
            rec["present"] += 1
            nb, na = len(hb[mid]), len(ha.get(mid, ()))
            if na == 0:
                rec["removed"] += 1
            elif na < nb:
                rec["reduced"] += 1
            if na < nb and len(rec["examples"]) < 3:
                rec["examples"].append({"before": p["before"][:220],
                                        "after": p["after"][:220]})
        # markers he introduced count against the rule
        for mid in ha:
            if mid not in hb and byid.get(mid, {}).get("group") != "human":
                rec = marker_rules.setdefault(mid, {"present": 0, "removed": 0,
                                                    "reduced": 0, "examples": []})
                rec["added"] = rec.get("added", 0) + 1
    for mid, rec in marker_rules.items():
        # A marker he only ever introduced has no removal rate. Writing 0.0 there
        # would read as "he never removes it", which the edits do not say.
        rec["removal_rate"] = (rec["removed"] / rec["present"]
                               if rec["present"] else None)
        rec["why"] = byid.get(mid, {}).get("why", "")

    n = max(len(improved), 1)
    rules = {
        "marker_rules": marker_rules,
        "n_pairs_total": len(kept),
        "n_pairs_improved": len(improved),
        "mean_len_before": len_before / n,
        "mean_len_after": len_after / n,
        "punctuation_before_after_per_pair": {
            k: [v[0] / n, v[1] / n] for k, v in punct.items()},
        "deletes": sorted(((c, p) for p, c in del_counts.items() if c >= 2),
                          reverse=True)[:60],
        "inserts": sorted(((c, p) for p, c in ins_counts.items() if c >= 2),
                          reverse=True)[:60],
        "substitutions": sorted(((c, a, b) for (a, b), c in sub_counts.items() if c >= 2),
                                reverse=True)[:80],
        "examples": [
            {"before": p["before"][:400], "after": p["after"][:400],
             "score_before": round(p["score_before"], 3),
             "score_after": round(p["score_after"], 3),
             "origin": p.get("origin", "version diff")}
            for p in sorted(improved, key=lambda q: q["score_after"] - q["score_before"])[:40]
        ],
    }
    return rules


def his_lexicon(model):
    """Words and verbs Joseph actually uses, from his 2020 thesis."""
    path = os.path.join(ROOT, "corpus", "human", "msc_thesis.txt")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    counts = {}
    for w in words_of(text):
        lw = w.lower()
        if len(lw) < 4:
            continue
        counts[lw] = counts.get(lw, 0) + 1
    top = sorted(counts.items(), key=lambda kv: -kv[1])[:400]
    return {"top_words": top[:200], "n_words": len(words_of(text))}


def write_markdown(rules, profile, lex, path):
    L = []
    A = L.append
    A("# How Joseph edits a sentence")
    A("")
    A("Generated by `src/style_learn.py` on {}. Evidence: {} edit pairs found in "
      "his own documents, {} of which moved the sentence away from AI style by the "
      "detector's own measure. Nothing here was written by hand.".format(
          time.strftime("%d %B %Y"), rules["n_pairs_total"], rules["n_pairs_improved"]))
    A("")
    A("## Shape of his edits")
    A("")
    A("| | before his edit | after his edit |")
    A("|---|---|---|")
    A("| sentence length (words) | {:.1f} | {:.1f} |".format(
        rules["mean_len_before"], rules["mean_len_after"]))
    for k, v in rules["punctuation_before_after_per_pair"].items():
        A("| {} per sentence | {:.2f} | {:.2f} |".format(k, v[0], v[1]))
    A("")
    if profile:
        A("His own baseline, measured on the 2020 MSc thesis: sentences average "
          "{:.1f} words (10th-90th percentile {:.0f}-{:.0f}), burstiness {:.2f}, "
          "em dash {:.1f} per 1000 words, citations {:.1f} per 1000 words.".format(
              profile.get("sent_len_mean", 0), profile.get("sent_len_p10", 0),
              profile.get("sent_len_p90", 0), profile.get("burstiness", 0),
              profile.get("emdash_per1k", 0), profile.get("citation_per1k", 0)))
        A("")
    A("## Patterns he removes when he finds them")
    A("")
    mr = rules.get("marker_rules", {})
    strong = sorted(((v["present"], v["removal_rate"], k) for k, v in mr.items()
                     if v["present"] >= 2), key=lambda t: (-t[1], -t[0]))
    if strong:
        A("| pattern | times present | removed outright | reduced |")
        A("|---|---|---|---|")
        for present, rate, mid in strong[:18]:
            v = mr[mid]
            A("| `{}` | {} | {} ({:.0f}%) | {} |".format(
                mid, present, v["removed"], 100 * rate, v["reduced"]))
        A("")
        for present, rate, mid in strong[:6]:
            v = mr[mid]
            if not v["examples"]:
                continue
            A("**{}** - {}".format(mid, v["why"]))
            A("")
            ex = v["examples"][0]
            A("- he had: {}".format(ex["before"]))
            A("- he left: {}".format(ex["after"]))
            A("")
    else:
        A("Not enough evidence yet.")
    A("")
    A("## What he cuts")
    A("")
    if rules["deletes"]:
        for c, p in rules["deletes"][:30]:
            A("- `{}` - removed {} times".format(p, c))
    else:
        A("No phrase was cut often enough yet to count as a rule. "
          "The learner needs more edited versions of the same document.")
    A("")
    A("## What he puts in")
    A("")
    if rules["inserts"]:
        for c, p in rules["inserts"][:30]:
            A("- `{}` - added {} times".format(p, c))
    else:
        A("Nothing yet.")
    A("")
    A("## What he swaps")
    A("")
    if rules["substitutions"]:
        for c, a, b in rules["substitutions"][:40]:
            A("- `{}` -> `{}` ({} times)".format(a, b, c))
    else:
        A("Nothing yet.")
    A("")
    A("## Edits with the largest drop in AI score")
    A("")
    for ex in rules["examples"][:12]:
        A("**{:.3f} -> {:.3f}** ({})".format(ex["score_before"], ex["score_after"],
                                             ex["origin"]))
        A("")
        A("- before: {}".format(ex["before"]))
        A("- after: {}".format(ex["after"]))
        A("")
    if lex.get("top_words"):
        A("## His working vocabulary")
        A("")
        A("Most frequent content words in his own thesis, for the rewriter to "
          "prefer: " + ", ".join(w for w, _c in lex["top_words"][:60]) + ".")
        A("")
    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(L) + "\n")


def main():
    args = sys.argv[1:]
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    quiet = "--quiet" in args
    dirs = DEFAULT_DIRS
    if "--dirs" in args:
        i = args.index("--dirs") + 1
        dirs = [a for a in args[i:] if not a.startswith("--")]
    max_pairs = int(args[args.index("--max-pairs") + 1]) if "--max-pairs" in args else 4000

    with open(os.path.join(DATA, "model.json"), encoding="utf-8") as fh:
        model = json.load(fh)

    pairs = []
    if not quiet:
        print("looking for versions of the same document ...")
    for key, files in version_chains(dirs):
        if len(files) < 2:
            continue
        for a, b in zip(files, files[1:]):
            if os.path.getsize(a) > 60 * 1024 * 1024 or os.path.getsize(b) > 60 * 1024 * 1024:
                continue
            pa, pb = load_doc(a), load_doc(b)
            if not pa or not pb:
                continue
            found = changed_sentences(pa, pb)
            if found and not quiet:
                print("  {:>4} edits  {}  ->  {}".format(
                    len(found), os.path.basename(a)[:40], os.path.basename(b)[:40]))
            for f in found:
                f["origin"] = "{} -> {}".format(os.path.basename(a), os.path.basename(b))
            pairs.extend(found)
            if len(pairs) >= max_pairs:
                break
        if len(pairs) >= max_pairs:
            break

    if not quiet:
        print("looking for Claude drafts that reached the thesis ...")
    d2f = draft_to_final_pairs(os.path.join(ROOT, "corpus", "ai", "claude_docs"),
                               LIVE_THESIS)
    if not quiet:
        print("  {} draft-to-thesis pairs".format(len(d2f)))
    pairs.extend(d2f)

    if not quiet:
        print("mining rules ...")
    rules = mine(pairs, model, quiet=quiet)
    profile = model.get("human_profile", {})
    lex = his_lexicon(model)

    os.makedirs(DATA, exist_ok=True)
    os.makedirs(DOCS, exist_ok=True)
    out = {"built": time.strftime("%Y-%m-%d %H:%M"), "dirs": dirs,
           "profile": profile, "lexicon": lex, "rules": rules}
    with open(os.path.join(DATA, "joseph_style.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1)
    write_markdown(rules, profile, lex, os.path.join(DOCS, "STYLE_RULES.md"))
    if not quiet:
        print("wrote data/joseph_style.json and docs/STYLE_RULES.md")
    return 0


if __name__ == "__main__":
    sys.exit(main())
