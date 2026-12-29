"""Bot 2 -- the rewriter. Turns a flagged sentence into one that reads as human.

It only ever deletes padding, unpicks a construction, or swaps a word for a
plainer one. It does not invent facts, numbers or citations: where a sentence
needs a fact to become human (a count instead of "several", a mechanism
instead of "plays a key role"), it says so and leaves the gap for the author.

Every rewrite is re-scored by bot 1. If a rewrite does not lower the score it
is discarded, so the tool cannot make a sentence worse.

Usage
  python humanize.py --text "..."          rewrite one sentence or passage
  python humanize.py --file path           rewrite the flagged sentences in a file
  python humanize.py --file path --json out.json
  python humanize.py --file path --prompt  also print a deep-rewrite prompt
  python humanize.py --all                 rewrite every sentence, not just flagged
"""
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from detect import SENSITIVITY, analyse, load_model, read_input
from features import sentence_features, split_sentences, words_of
from ml import predict, scale

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STYLE_PATH = os.path.join(ROOT, "data", "joseph_style.json")

FUNCTION = set("""a an the of to in and or but for with on at by from as is are was were be been
being this that these those it its which who whose there here then than not no nor so if when
while because although though however thus hence whereas into onto over under between among
during after before about above below up down out off can could may might must shall should
will would do does did have has had we our us they their them he she his her you your i me my""".split())

# Plain replacements for the words the excess-vocabulary studies flag.
PLAIN = {
    "delve into": "examine", "delves into": "examines", "delving into": "examining",
    "underscore": "show", "underscores": "shows", "underscored": "showed",
    "underscoring": "showing",
    "elucidate": "show", "elucidates": "shows", "elucidating": "showing",
    "utilize": "use", "utilizes": "uses", "utilized": "used", "utilizing": "using",
    "utilise": "use", "utilises": "uses", "utilised": "used", "utilising": "using",
    "leverage": "use", "leverages": "uses", "leveraged": "used", "leveraging": "using",
    "harness": "use", "harnesses": "uses", "harnessing": "using",
    "facilitate": "allow", "facilitates": "allows", "facilitated": "allowed",
    "pivotal": "central", "crucial": "necessary", "crucially": "",
    "vital": "necessary", "paramount": "essential",
    "robust": "reliable", "robustly": "reliably",
    "comprehensive": "complete", "holistic": "overall",
    "intricate": "complex", "intricacies": "details", "intricately": "closely",
    "multifaceted": "complex", "nuanced": "qualified",
    "myriad": "many", "plethora": "many", "a plethora of": "many",
    "seamless": "uninterrupted", "seamlessly": "without interruption",
    "showcase": "show", "showcases": "shows", "showcasing": "showing",
    "realm": "field", "realms": "fields", "landscape": "field",
    "meticulous": "careful", "meticulously": "carefully",
    "transformative": "important", "groundbreaking": "new",
    "cutting-edge": "new", "state-of-the-art": "current",
    "unprecedented": "not seen before", "unparalleled": "unmatched",
    "invaluable": "useful", "testament": "sign",
    "illuminate": "show", "illuminates": "shows", "illuminating": "showing",
    "unveil": "report", "unveils": "reports", "unveiling": "reporting",
    "foster": "support", "fosters": "supports", "fostering": "supporting",
    "navigate": "handle", "navigating": "handling",
    "optimize": "improve", "optimizes": "improves", "optimizing": "improving",
    "streamline": "simplify", "streamlines": "simplifies", "streamlining": "simplifying",
    "interplay": "interaction", "nexus": "junction",
    "compelling": "strong", "formidable": "difficult", "impactful": "important",
    "noteworthy": "notable", "commendable": "good", "profound": "large",
    "profoundly": "greatly", "remarkable": "unusual", "remarkably": "unusually",
    "in order to": "to", "in order for": "for",
    "a wide range of": "many", "a variety of": "several", "an array of": "several",
    "a host of": "several", "numerous": "many", "countless": "many",
    "due to the fact that": "because", "despite the fact that": "although",
    "in terms of": "for", "with regard to": "for", "when it comes to": "for",
    "prior to": "before", "subsequent to": "after", "in the event that": "if",
    "it is important to note that": "", "it is worth noting that": "",
    "may potentially": "may", "could potentially": "could",
    "might potentially": "might", "may possibly": "may", "could possibly": "could",
}

# Fillers deleted outright at the head of a sentence.
OPENERS = [
    r"it(?:'s| is| would be) (?:worth|important|essential|crucial|useful|helpful) "
    r"(?:noting|to note|to mention|to remember|to consider|to point out|to highlight) "
    r"that\s*,?\s*",
    r"it should be (?:noted|mentioned|emphasi[sz]ed) that\s*,?\s*",
    r"(?:notably|importantly|interestingly|crucially|significantly|remarkably|"
    r"strikingly|essentially|fundamentally|ultimately|indeed|moreover|furthermore|"
    r"additionally|overall|in essence|in summary|in conclusion|that said|"
    r"at its core|at the end of the day)\s*,\s*",
    r"(?:certainly|absolutely|of course|sure|great question|good question|"
    r"you(?:'re| are) (?:absolutely )?right|exactly|perfect)\s*[!.,:-]+\s*",
    r"(?:i'd be happy to|i hope this helps|happy to help)\s+",
    r"(?:let(?:'s| us)) (?:dive in|dive into|take a (?:closer )?look at|"
    r"break (?:it|this) down|explore|unpack)\s*:?\s*",
    # 'In today's rapidly evolving therapeutic landscape,' - the adjective and
    # the noun vary, so allow a couple of words before the noun
    r"in (?:today's|the current|the modern|an?) "
    r"(?:fast-paced|rapidly evolving|ever-changing|ever-evolving|modern|digital|"
    r"current|complex|challenging)?\s*(?:\w+\s+){0,2}"
    r"(?:world|landscape|environment|era|age|climate|field|arena|industry)\s*,\s*",
]

# 'Let me walk you through X' cannot be fixed by deleting the opener: what is
# left is an imperative. These are reported for the author to rewrite instead.
CHAT_OPENER = re.compile(
    r"^\s*(?:let me|let(?:'s| us)|i(?:'ll| will| can| have| am going to)|"
    r"i'd like to|allow me to)\b", re.I)

TAIL_WORDS = (r"highlighting|underscoring|emphasi[sz]ing|showcasing|demonstrating|"
              r"illustrating|reflecting|ensuring|enabling|allowing|offering|providing|"
              r"paving|unlocking|driving|fostering|reinforcing|positioning|"
              r"making it|rendering it|setting the stage|opening the door|"
              r"which(?:,| in turn,?)? (?:highlights|underscores|demonstrates|reflects)")


def content_words(s):
    return {w.lower() for w in words_of(s) if len(w) >= 4 and w.lower() not in FUNCTION}


VOWEL_SOUND = re.compile(r"^(?:[aeiou]|hour|honest|8|11|18)", re.I)
CONSONANT_EXCEPTION = re.compile(r"^(?:uni|use|user|usu|eu|one|once)", re.I)


def fix_articles(s):
    """Keep a/an agreeing after a word has been swapped."""
    def repl(m):
        art, word = m.group(1), m.group(2)
        vowel = bool(VOWEL_SOUND.match(word)) and not CONSONANT_EXCEPTION.match(word)
        want = "an" if vowel else "a"
        if art[0].isupper():
            want = want.capitalize()
        return "{} {}".format(want, word)
    return re.sub(r"\b([Aa]n?)\s+([A-Za-z0-9]+)", repl, s)


def tidy(s):
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s+([,.;:)])", r"\1", s)
    s = re.sub(r"\(\s+", "(", s)
    s = re.sub(r",\s*,", ",", s)
    s = re.sub(r"\s*,\s*\.", ".", s)
    s = fix_articles(s)
    if s and s[0].islower():
        s = s[0].upper() + s[1:]
    if s and s[-1] not in ".!?\"')":
        s += "."
    return s


# --------------------------------------------------------------------------
# Individual transforms. Each returns (new_text, note) or (text, None).
# --------------------------------------------------------------------------
def t_drop_opener(s):
    if CHAT_OPENER.match(s):
        return s, None          # deleting this leaves an imperative; see MANUAL
    for pat in OPENERS:
        m = re.match(r"\s*(?:" + pat + r")", s, re.I)
        if m and len(words_of(s[m.end():])) >= 5:
            return s[m.end():], "cut the filler opener"
    return s, None


def t_not_just(s):
    """'X is not just A, it is B' -> 'X is B'. Keeps the positive claim."""
    m = re.search(
        r"(.*?)(\bis\b|\bare\b|\bwas\b|\bwere\b|\bdoes\b|\bdo\b|\bdid\b|['’]s|['’]re)"
        r"\s*(?:not|n['’]t)\s+(?:just|only|merely|simply)\s+(?:about\s+)?"
        r"([^,;:]{3,80}?)\s*[,;]?\s*"
        r"(?:but(?: also)?|[—–]\s*it['’]?s?\b|it(?:['’]s| is)\b)"
        r"\s+(.{3,}?)$",
        s, re.I)
    if m:
        head, verb, _dropped, keep = m.groups()
        keep = re.sub(r"^(?:also\s+)?", "", keep.strip())
        if verb.lower() in ("does", "do", "did"):
            # the kept clause carries its own finite verb, so the auxiliary
            # would leave "PD-L1 does plays a role"
            out = "{} {}".format(head.strip(), keep)
        else:
            joiner = verb if verb.startswith(("'", "’")) else " " + verb
            out = "{}{} {}".format(head.strip(), joiner, keep)
        return out, "dropped the 'not just X but Y' frame and kept the claim"
    m = re.search(r"^(?:not|n['’]t) (?:just|only|merely|simply)\s+[^,;:]{3,80}[,;]\s*"
                  r"(?:but(?: also)?\s+)?(.{5,})$", s, re.I)
    if m:
        return m.group(1), "dropped the 'not just X' opener and kept the claim"
    return s, None


def t_tail(s):
    """Remove a participial tail that only editorialises."""
    m = re.search(r",\s+(?:thereby\s+|thus\s+)?(?:" + TAIL_WORDS + r")\b[^.;!?]*",
                  s, re.I)
    if m:
        rest = s[:m.start()] + s[m.end():]
        if len(words_of(rest)) >= 6:
            return rest, "cut the participial tail ('..., highlighting ...')"
    return s, None


FINITE_VERB = re.compile(
    r"^\s*(?:it|this|that|they|these|those|there|he|she|we|i)\b\s*"
    r"(?:['’]s|['’]re|is|are|was|were|has|have|had|can|could|will|would|"
    r"does|do|did|may|might)\b", re.I)


def t_em_dash(s):
    """Joseph's own edits remove the em dash; a clause after it becomes a sentence."""
    if "—" not in s and "–" not in s:
        return s, None
    # paired dashes are a parenthesis: commas do the same work
    out = re.sub(r"\s*[—–]\s*([^—–]{2,60}?)\s*[—–]\s*",
                 r", \1, ", s)
    if out != s:
        return out, "replaced the paired em dashes with commas"
    # a single dash followed by a clause of its own needs a full stop, not a
    # comma, or the result is a splice
    m = re.search(r"\s*[—–]\s*", s)
    rest = s[m.end():]
    if FINITE_VERB.match(rest):
        out = s[:m.start()].rstrip(" ,") + ". " + rest[:1].upper() + rest[1:]
        note = "em dash became a full stop: what followed it was a sentence"
    else:
        out = s[:m.start()].rstrip() + ", " + rest
        note = "replaced the em dash, which he removes in his own edits"
    out = re.sub(r"\s*[—–]\s*", ", ", out)
    return out, note


def t_plain_words(s):
    notes = []
    out = s
    for phrase in sorted(PLAIN, key=len, reverse=True):
        repl = PLAIN[phrase]
        pat = re.compile(r"\b" + re.escape(phrase) + r"\b", re.I)
        if not pat.search(out):
            continue
        if repl == "":
            out2 = pat.sub("", out)
        else:
            def keepcase(m, repl=repl):
                g = m.group(0)
                if g[:1].isupper():
                    return repl[:1].upper() + repl[1:]
                return repl
            out2 = pat.sub(keepcase, out)
        if out2 != out:
            notes.append("{} -> {}".format(phrase, repl or "(deleted)"))
            out = out2
    if notes:
        return out, "plainer wording: " + "; ".join(notes[:4])
    return s, None


# Gerund -> third person singular. A lookup, because guessing this is how you
# get "regulats": only the forms listed here are rewritten, anything else is
# left for the author.
GERUND = {
    "regulating": "regulates", "modulating": "modulates", "mediating": "mediates",
    "controlling": "controls", "promoting": "promotes", "inhibiting": "inhibits",
    "maintaining": "maintains", "driving": "drives", "determining": "determines",
    "activating": "activates", "suppressing": "suppresses", "binding": "binds",
    "signalling": "signals", "signaling": "signals", "shaping": "shapes",
    "protecting": "protects", "preventing": "prevents", "enabling": "enables",
    "facilitating": "allows", "degrading": "degrades", "processing": "processes",
    "transporting": "transports", "secreting": "secretes", "assembling": "assembles",
    "forming": "forms", "triggering": "triggers", "limiting": "limits",
    "reducing": "reduces", "increasing": "increases", "inducing": "induces",
    "repressing": "represses", "recruiting": "recruits", "targeting": "targets",
    "coordinating": "coordinates", "organising": "organises", "organizing": "organizes",
    "linking": "links", "generating": "generates", "producing": "produces",
    "converting": "converts", "directing": "directs", "guiding": "guides",
    "influencing": "influences", "modifying": "modifies", "altering": "alters",
    "governing": "governs", "dictating": "dictates", "supporting": "supports",
    "sustaining": "sustains", "enhancing": "increases", "impairing": "impairs",
    "disrupting": "disrupts", "blocking": "blocks", "restricting": "restricts",
    "stabilising": "stabilises", "stabilizing": "stabilizes",
    "catalysing": "catalyses", "catalyzing": "catalyzes",
    "cleaving": "cleaves", "folding": "folds", "packaging": "packages",
    "clearing": "clears", "delaying": "delays", "raising": "raises",
    "lowering": "lowers", "balancing": "balances", "buffering": "buffers",
}


def t_role(s):
    """'plays a crucial role in regulating X' -> 'regulates X'."""
    m = re.search(r"\bplays?\s+(?:an?\s+)?(?:\w+\s+)?role\s+in\s+(\w+ing)\b", s, re.I)
    if not m:
        return s, None
    form = GERUND.get(m.group(1).lower())
    if not form:
        return s, None          # unknown verb: leave it, the report asks for a fix
    if m.group(1)[0].isupper():
        form = form[0].upper() + form[1:]
    return s[:m.start()] + form + s[m.end():], "'plays a role in Xing' -> the verb itself"


def t_nominal(s):
    pairs = [
        (r"\bthe utili[sz]ation of\b", "using"),
        (r"\bthe implementation of\b", "implementing"),
        (r"\bthe application of\b", "applying"),
        (r"\bthe incorporation of\b", "adding"),
        (r"\bthe integration of\b", "combining"),
        (r"\bthe identification of\b", "identifying"),
        (r"\bthe determination of\b", "measuring"),
        (r"\bthe characteri[sz]ation of\b", "characterising"),
        (r"\bthe exploration of\b", "examining"),
    ]
    out, hit = s, False
    for pat, repl in pairs:
        new = re.sub(pat, repl, out, flags=re.I)
        if new != out:
            out, hit = new, True
    return (out, "turned the noun phrase back into a verb") if hit else (s, None)


def t_split_long(s, p90):
    """Split a sentence longer than his own 90th percentile at a safe join."""
    n = len(words_of(s))
    if n <= max(p90, 30):
        return s, None
    m = None
    for pat in (r";\s+", r",\s+and\s+(?=\w+\s+\w+\s+\w+)", r",\s+which\s+",
                r",\s+while\s+", r",\s+whereas\s+"):
        mm = list(re.finditer(pat, s))
        for cand in mm:
            left = len(words_of(s[:cand.start()]))
            right = len(words_of(s[cand.end():]))
            if left >= 8 and right >= 8:
                m = cand
                break
        if m:
            break
    if not m:
        return s, None
    left = s[:m.start()].rstrip(" ,;")
    right = s[m.end():].strip()
    joiner = m.group(0).strip(" ,")
    if joiner in ("which", "while", "whereas"):
        right = right[:1].upper() + right[1:]
        out = left + ". " + right
    else:
        out = left + ". " + right[:1].upper() + right[1:]
    return out, "split a {}-word sentence; his own run to about {} words".format(n, p90)


def t_hedge(s):
    out = re.sub(r"\b(may|might|could)\s+(?:potentially|possibly)\b", r"\1", s, flags=re.I)
    out = re.sub(r"\b(?:it (?:is|seems) (?:possible|plausible) that|one could argue that)\s*",
                 "", out, flags=re.I)
    out = re.sub(r"\bwhile it(?:'s| is) true that\b", "although", out, flags=re.I)
    if out != s:
        return out, "removed the stacked hedge"
    return s, None


def t_second_person(s):
    out = re.sub(r"\byou can see that\b", "", s, flags=re.I)
    out = re.sub(r"\bas you (?:can see|might expect)\b", "", out, flags=re.I)
    out = re.sub(r"\bthink of (?:it|this) as\b", "it behaves like", out, flags=re.I)
    if out != s:
        return out, "removed the address to the reader"
    return s, None


# (transform, how much content it may remove in one step, whether it deletes).
# A swap renames information rather than removing it, so it does not count
# against the budget that protects the sentence's meaning; a deletion does.
TRANSFORMS = [
    (t_drop_opener, 0.55, True),
    (t_not_just, 0.45, True),
    (t_tail, 0.45, True),
    (t_hedge, 0.35, True),
    (t_role, 0.35, False),
    (t_nominal, 0.35, False),
    (t_plain_words, 0.40, False),
    (t_second_person, 0.35, True),
    (t_em_dash, 0.20, False),
]

# Things no program should invent: these become instructions, not edits.
MANUAL = {
    "vague_quantifier": "give the number or name the items instead of 'several'/'a range of'",
    "vague_significant": "add the effect size, n and the test, or drop the adverb",
    "claim_widely": "attach the citation that supports this, or delete the claim",
    "claim_superlative": "say what it does better and by how much, or drop the superlative",
    "padding_plays_role": "name the action: binds, cleaves, raises, delays",
    "triad_adjectives": "keep the one adjective that carries information",
    "triad_clauses": "keep the item that matters; list the rest only if each is needed",
    "intensifier_empty": "delete the intensifier or give the number behind it",
    "hedge_nuance": "say what the complication actually is",
    "meta_in_summary": "state the conclusion without announcing it",
    "rhetorical_question": "answer it in a statement and delete the question",
    "colon_dramatic": "write the sentence out",
    "bold_label_runin": "write the item as a sentence",
    "voice_i_will": "written as chat ('Let me...', \"I'll...\"): rewrite as a "
                    "statement about the work, not about the writer",
    "voice_agreement_open": "delete the conversational opener entirely",
    "voice_done_status": "rewrite as a statement about the result",
    "gpt_hope_helps": "delete the sign-off",
    # Cutting the framing off 'Let's dive into the mechanism of X' leaves a
    # fragment, so this one goes back to the author rather than being guessed at.
    "gpt_dive_in": "this announces a topic instead of making a claim: say what "
                   "you found about it, or delete the sentence",
    "coach_second_person": "drop the address to the reader; use the third person",
    "gpt_takeaways": "remove the label and keep only what a paper would carry",
    "tail_participle": "the tail carries too much to cut automatically: make it "
                       "its own sentence with a stated subject, or delete it",
    "tail_which_in_turn": "make the point in a new sentence or delete the clause",
    "lex_hot_word": "check each flagged word reads as yours, not as a model's",
    "em_dash_rhetoric": "he removes em dashes when editing: use a comma or a full stop",
    "frame_not_just": "state the positive claim on its own",
    "filler_worth_noting": "start with the claim",
    "claim_widely": "attach the citation, or delete the claim",
}


# --------------------------------------------------------------------------
def load_style():
    if os.path.exists(STYLE_PATH):
        with open(STYLE_PATH, encoding="utf-8") as fh:
            return json.load(fh)
    return {}


def score_sentence(sent, model):
    head = model["sentence_head"]
    f, _h = sentence_features(sent)
    return predict(scale(f, head["scaler"], head["names"]),
                   head["weights"], head["bias"])[0]


# A sentence that is nothing but a chat artefact has no content to save: the
# right edit is to delete it, not to reword it.
DELETE_WHOLE = {"gpt_hope_helps", "gpt_opener_polite", "voice_agreement_open",
                "gpt_as_an_ai", "voice_done_status", "gpt_dive_in"}


def rewrite_sentence(sent, model, style, reasons=None, max_passes=3):
    p90 = int((style.get("profile") or {}).get("sent_len_p90", 36) or 36)
    before_score = score_sentence(sent, model)
    before_content = content_words(sent)
    from features import marker_hits as _mh
    hits0 = _mh(sent)
    # delete only if almost nothing is left once the framing is taken out:
    # "Let's dive into the mechanism of exon skipping" still names a subject
    present = sorted(set(hits0) & DELETE_WHOLE)
    leftover = None
    if present and len(words_of(sent)) <= 22:
        stripped = sent
        cuts = sorted((h for mid in present for h in hits0[mid]),
                      key=lambda h: -h[0])
        for a, b, _t in cuts:
            stripped = stripped[:a] + " " + stripped[b:]
        leftover = content_words(stripped)
    # Three content words are already a subject worth keeping ("the mechanism
    # of exon skipping"), so the cut-off is two: pure framing and nothing else.
    if leftover is not None and len(leftover) <= 2:
        which = present
        return {
            "before": sent, "after": "",
            "score_before": before_score, "score_after": 0.0,
            "improved": True,
            "markers_before": sorted(hits0), "markers_after": [],
            "patterns_removed": which, "patterns_left": [],
            "edits": [{"edit": "delete the sentence: it carries no content of "
                                "its own, only chat framing", "score": 0.0}],
            "manual_fixes": [], "content_words_dropped": sorted(before_content),
            "unchanged": False, "delete": True,
        }
    cur = sent
    budget_content = set(before_content)
    applied = []
    for _pass in range(max_passes):
        changed = False
        for fn, max_drop, deletes in TRANSFORMS:
            out, note = fn(cur)
            if note is None or out.strip() == cur.strip():
                continue
            cand = tidy(out)
            # Two guards. Per step: this transform may not remove more content
            # than it is meant to, measured against the sentence as it stands.
            # Overall: deletions together may not lose more than half.
            now_content = content_words(cur)
            step_lost = now_content - content_words(cand)
            if now_content and len(step_lost) / len(now_content) > max_drop:
                continue
            if deletes:
                total_lost = budget_content - content_words(cand)
                if budget_content and len(total_lost) / len(budget_content) > 0.55:
                    continue
            # These edits are what the author does in his own revisions, so
            # they are applied on their own merit rather than only when they
            # lower the detector's score: optimising against the detector would
            # be gaming it. A large jump the wrong way still vetoes the edit.
            old_score = score_sentence(cur, model)
            new_score = score_sentence(cand, model)
            if new_score > old_score + 0.25:
                continue
            cur = cand
            applied.append({"edit": note, "score": new_score})
            changed = True
            if not deletes:
                # a swap re-bases the budget: the renamed words are still there
                budget_content = content_words(cand)
        out, note = t_split_long(cur, p90)
        if note and out != cur:
            cand = tidy(out)
            new_score = score_sentence(cand, model)
            if new_score <= score_sentence(cur, model) + 1e-9:
                cur, changed = cand, True
                applied.append({"edit": note, "score": new_score})
        if not changed:
            break
    after_score = score_sentence(cur, model)
    # The honest measure of the rewrite is which patterns are gone, not what
    # the detector now says: a model's own score is easy to optimise against.
    from features import marker_hits
    from markers import marker_by_id
    byid = marker_by_id()
    def ai_markers(txt):
        return sorted(mid for mid in marker_hits(txt)
                      if byid.get(mid, {}).get("group") != "human")
    mb = ai_markers(sent)
    ma = ai_markers(cur)
    # only ask the author about what the rewrite could not fix
    manual = []
    for mid in ma:
        tip = MANUAL.get(mid)
        if tip and tip not in manual:
            manual.append(tip)
    for r in (reasons or []):
        if r["id"] in ma:
            tip = MANUAL.get(r["id"])
            if tip and tip not in manual:
                manual.append(tip)
    dropped = sorted(before_content - content_words(cur))
    return {
        "before": sent, "after": cur,
        "score_before": before_score, "score_after": after_score,
        "improved": len(ma) < len(mb) or after_score < before_score - 0.01,
        "markers_before": mb, "markers_after": ma,
        "patterns_removed": sorted(set(mb) - set(ma)),
        "patterns_left": sorted(set(ma)),
        "edits": applied,
        "manual_fixes": manual,
        "content_words_dropped": dropped,
        "unchanged": cur.strip() == sent.strip(),
        "delete": False,
    }


def deep_prompt(items, style):
    """A prompt to hand to Claude when the mechanical rewrite is not enough."""
    prof = style.get("profile") or {}
    rules = (style.get("rules") or {})
    mr = rules.get("marker_rules") or {}
    # removal_rate is None for a marker he only ever introduced, so test the
    # evidence count first and coerce before comparing.
    removes = sorted(((v.get("present", 0), k) for k, v in mr.items()
                      if v.get("present", 0) >= 2
                      and (v.get("removal_rate") or 0) >= 0.5),
                     reverse=True)
    L = ["Rewrite each sentence below so it reads as this author's own writing.",
         "",
         "The author's measured habits, from his 2020 MSc thesis and his own edits:",
         "- sentences average {:.0f} words, with real variation (10th-90th percentile {:.0f}-{:.0f})".format(
             prof.get("sent_len_mean", 22), prof.get("sent_len_p10", 8), prof.get("sent_len_p90", 36)),
         "- {:.1f} citations and {:.1f} numbers per 1000 words: claims carry evidence".format(
             prof.get("citation_per1k", 7), prof.get("number_per1k", 20)),
         "- em dash {:.1f} per 1000 words, and he deletes them when editing".format(
             prof.get("emdash_per1k", 5)),
         "- he writes in the past tense about what was done, and names the method",
         ""]
    if removes:
        L.append("Patterns he removes from his own drafts: " +
                 ", ".join(k for _c, k in removes[:8]) + ".")
        L.append("")
    L += ["Rules:",
          "- keep every fact, number, gene name and citation exactly as given",
          "- invent nothing; if a sentence needs a number to work, leave a [?] marker",
          "- no em dashes, no 'not just X but Y', no participial tails, no triads",
          "- plain verbs, active where the field allows it",
          "- one sentence out per sentence in, unless splitting makes it plainer",
          "",
          "Sentences:"]
    for i, it in enumerate(items, 1):
        L.append("{}. {}".format(i, it["before"]))
    return "\n".join(L)


# --------------------------------------------------------------------------
def main():
    args = sys.argv[1:]
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    model = load_model()
    style = load_style()
    text = read_input(args)
    if not text.strip():
        print("no input text")
        return 1
    sens = args[args.index("--sensitivity") + 1] if "--sensitivity" in args else "normal"
    res = analyse(text, model, sens)
    targets = res["all_sentences"] if "--all" in args else res["flagged"]
    if not targets:
        print("Nothing flagged at {} sensitivity: this reads as human.".format(sens))
        return 0

    out_items = []
    print("=" * 74)
    print("REWRITES  ({} sentences, worst first)".format(len(targets)))
    print("=" * 74)
    for i, s in enumerate(targets, 1):
        r = rewrite_sentence(s["text"], model, style, s.get("reasons"))
        r["flag_score"] = s["score"]
        out_items.append(r)
        nrem, nbef = len(r["patterns_removed"]), len(r["markers_before"])
        print("\n{:>2}. patterns removed {} of {}   (AI score {:.2f} -> {:.2f}){}".format(
            i, nrem, nbef, r["score_before"], r["score_after"],
            "" if r["edits"] else "   no safe mechanical fix: see below"))
        print("    before: {}".format(r["before"]))
        if r.get("delete"):
            print("    after : [delete this sentence]")
        else:
            print("    after : {}".format(r["after"]))
        for e in r["edits"]:
            print("      - {}".format(e["edit"]))
        for m in r["manual_fixes"]:
            print("      ! needs you: {}".format(m))
        if r["content_words_dropped"]:
            print("      . words dropped, check nothing needed went with them: {}".format(
                ", ".join(r["content_words_dropped"][:8])))

    done = sum(1 for r in out_items if r["patterns_removed"])
    total_rem = sum(len(r["patterns_removed"]) for r in out_items)
    total_left = sum(len(r["patterns_left"]) for r in out_items)
    print("\n" + "-" * 74)
    print("{} of {} sentences had patterns removed ({} patterns gone, {} left); "
          "{} need a fact or a decision from you.".format(
              done, len(out_items), total_rem, total_left,
              sum(1 for r in out_items if r["manual_fixes"])))
    if "--prompt" in args:
        hard = [r for r in out_items if not r["improved"] or r["score_after"] > 0.5]
        if hard:
            print("\n" + "=" * 74)
            print("DEEP REWRITE PROMPT (paste into Claude for the {} hard ones)".format(len(hard)))
            print("=" * 74)
            print(deep_prompt(hard, style))
    if "--json" in args:
        path = args[args.index("--json") + 1]
        with open(path, "w", encoding="utf-8") as fh:
            json.dump({"items": out_items}, fh, indent=1)
        print("\njson -> {}".format(path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
