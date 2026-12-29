# Method

How the detector decides, what it was fitted on, and the decisions that could
reasonably have gone another way.

## The problem this had to solve first

The obvious way to build this is to collect human writing and AI writing and
train a classifier to tell them apart. Done naively it does not measure
authorship at all.

The human writing available here is typeset scientific papers and a thesis. The
AI writing available here is markdown reports. A classifier handed both learns
to recognise markdown: bullet lists, bold run-in labels, heading density, curly
quotes. The first document-level model scored an AUC of 1.000, and it had
learned nothing about how models write.

Three decisions follow from that, and they shape everything else:

1. **Format features are excluded from the model.** Bullet rate, heading rate,
   bold rate, curly-quote rate, paragraph-length variance and colon density are
   computed and shown in the report, but they are on an exclusion list
   (`FORMAT_FEATURES` in `src/calibrate.py`) and never reach a weight.
2. **Markup is stripped from both sides before fitting.** `strip_format()` runs
   on human and AI text alike, so neither side can be identified by its file
   format.
3. **The hardest AI class was added on purpose.** Twenty Word and PDF reports
   that Claude wrote for Joseph, in paper register, under his standing
   plain-language instruction. These are AI text with the markdown tells removed
   and the register deliberately matched to his own. They are the class that
   makes the measurement mean something.

A test guards decision 1 and 2: `test_markdown_does_not_make_human_text_ai`
wraps a human paper in bullets and bold labels and asserts the verdict does not
move.

## Corpus

**Human, 194,180 words across 48 sources.**

- Joseph's 2020 MSc thesis on PD-L1, 9,599 words, split into six parts.
- 39 scientific papers, all published before 2020, on mucins, mucus and
  glycoproteins — the literature he actually works in.
- Two further theses: one from 2012 and one from 2022, by other authors.

Pre-2020 matters: it is the cut-off that guarantees no large language model was
involved in the writing.

**AI, 256,652 words in three registers.**

- `claude_code` — 265,637 words of Claude Code prose from this machine's own
  session history.
- `claude_doc` — 20 Word and PDF reports Claude wrote for Joseph, 39,563 words.
  The hard class described above.
- `gpt` — a 919-word reference of GPT register.

**The GPT corpus is the weakest part of this build, and it is small.** No
genuine captured GPT output exists on this machine, so that file is an authored
imitation of GPT's register, built from the patterns documented in the
literature below. Every GPT-specific marker (`gpt_style`, eight of them) is
drawn from published descriptions rather than from measured output. The detector
catches the GPT fixture, but that fixture and that corpus share an author, so
the result is weaker evidence than the Claude numbers. Dropping real ChatGPT
output into `corpus/ai/` and re-running calibration would fix this properly.

**Acknowledgements were removed from the human corpus.** Joseph's thesis
acknowledgements read as LLM prose to this detector and to any other: warm,
effusive, first-person, heavy on gratitude and light on fact. Leaving them in
pulled the human baseline toward AI style and cost accuracy everywhere else.
Taking them out is a defensible choice for a tool meant for scientific prose and
an outright blind spot for anything else. It is recorded in `EVAL.md` as a
limitation rather than hidden in the corpus.

## Features

Three kinds, computed in `src/features.py`.

**Marker hits.** 54 regular-expression markers in 14 groups: filler openers,
rhetorical frames, participle tails, triads, padding, vague quantifiers,
punctuation habits, assistant voice, GPT-specific tics, hedge stacks, sourceless
claims, format artefacts, and two lexical markers. Each carries an affinity tag
(`claude`, `claude_code`, `gpt`, `any`), a hand-written reason, a suggested fix,
and a prior. Each gets a measured lift: its rate per 1,000 AI words divided by
its rate per 1,000 human words.

**Human anti-markers.** Seven markers in a `human` group with negative priors:
citations, measurements with units, statistics with n and p, bench detail
(catalogue numbers, suppliers, "data not shown", "kindly provided by"), gene and
protein notation, and limitations the author owns rather than hedges. These are
evidence *for* human authorship. They matter more than the AI markers do: a
model writing science leaves out the specifics that someone who did the work
puts in without thinking.

**Distributional features.** Sentence-length mean and variation, burstiness,
type-token ratio, and per-1,000-word rates for em dashes, citations, numbers,
hot words and vague quantifiers.

### The two lexical markers

`lex_hot_word` fires on a 116-word hand-built list. `lex_kobak_word` fires on
the 900-word excess-vocabulary list from Kobak et al., minus words too common in
normal scientific English to be informative.

## The three heads

Sparse logistic regression, AdaGrad, standardised features. Written from scratch
in `src/ml.py` because this machine's Python has no numpy or scikit-learn, which
also means the whole thing is auditable in a few hundred lines.

1. **Sentence head** — scores one sentence. This is what produces the flagged
   list. One sentence out of context is genuinely ambiguous and this head is the
   weakest of the three, by design.
2. **Document head** — scores a passage of 90 to 320 words.
3. **Combiner head** — takes six summaries of the first two (document
   probability, mean and top-three sentence scores, share of flagged sentences,
   marker evidence, burstiness) and produces the verdict. This is the number the
   user sees.

Splits are by source file, never by sentence, so no part of a document can
appear in both training and test. Separate blind holdout sources are reserved on
both classes.

### Why there is no length feature

The combiner originally had `c_log_words`. It was fitted on windows of 90 to 320
words, and on a whole 9,600-word thesis it extrapolated far outside that range
and dragged the score to 0.833 — "likely AI-written" for a document that is
demonstrably human. It was removed, and a test asserts it stays out.

Long documents are instead scored window by window, in 250-word windows, and the
verdict comes from the share of words in flagged windows. This also answers a
better question: not "is this document AI" but "which parts of it are".

### Why the thresholds are measured, not chosen

The bands come from scoring the whole calibration corpus and reading off the top
of the human range and the bottom of the AI range. At the operating point, that
is 13.9% and 68.3%. Nobody picked those numbers; moving the corpus moves them.
Bands are computed at three operating points and the one matching the chosen
sensitivity is used — an early version mismatched these and read Joseph's own
thesis as "mixed".

## Input hygiene

`src/textprep.py` drops what is not prose before anything is scored: title
pages, headings, figure and table captions, table-of-contents rows,
bibliography entries, and non-Latin front matter. Without it, a reference list
scores as a run of short unattributed sentences and a title page scores as
nothing at all. The report tells the user how many words were dropped.

## The rewriter

Deterministic, guarded transforms — not a language model. Ten of them: drop
filler opener, unpick "not just X but Y", cut a participle tail, unstack hedges,
replace "plays a role in" with the verb, de-nominalise, plain the vocabulary,
remove second-person address, replace rhetorical em dashes, split an
over-long sentence.

Three rules make it trustworthy:

- **Each transform has a content budget.** It may not drop more than its share
  of content words, and whole-sentence deletion is gated: it fires only when
  two or fewer content words survive once the framing is stripped, so "Let's
  dive into the mechanism of exon skipping" keeps its subject.
- **The honest metric is patterns removed, not score.** An earlier version used
  the detector's own score as a veto, which suppressed correct edits that happened
  not to move the score. The headline is now how many flagged patterns the edit
  removed; the score is kept only as a sanity check against an edit making
  things clearly worse.
- **Anything needing a fact goes back to the author.** Numbers, effect sizes and
  citations are never invented. The marker's entry in `MANUAL` becomes a named
  instruction instead.

## Learning his style without being asked

`src/style_learn.py` finds successive saved versions of the same document, and
Claude's drafts beside the live thesis, diffs them at paragraph then sentence
level, and keeps the pairs where the edit moved the sentence away from AI style.
From those it mines two kinds of rule: word-level substitutions he actually
makes, and marker-level removal rates — how often he removed each pattern when
it was there to remove. The second generalises; the first does not.

`src/watch_style.py` runs this incrementally from a session-start hook. It is
locked against concurrent runs, keeps a state file so it never re-reads
unchanged work, caps itself at twelve new documents per run, and is silent
unless something changed. A run with nothing to do takes 0.24 seconds. It opens
documents read-only and sends nothing anywhere.

A marker he was only ever seen to *introduce* is recorded as such, with no
removal rate, rather than being written down as a pattern he never removes.

## Sources

- Kobak D, González-Márquez R, Horvát E-Á, Lause J. Delving into LLM-assisted
  writing in biomedical publications through excess vocabulary.
  *Science Advances* 11, eadt3813 (2025). The 900-word excess-vocabulary list is
  taken from this paper and is in `data/kobak_excess_words.csv`.
- Juzek TS, Ward ZB. Why does ChatGPT "delve" so much? Exploring the sources of
  lexical overrepresentation in large language models. *Proceedings of COLING
  2025*. Source of the focal-word set.

Both describe measured lexical overrepresentation in published text, which is
why they are used here for the lexical markers and not for anything structural.

## What this is not

It is not a plagiarism checker, it does not detect watermarks, and it cannot
prove authorship. It measures how closely a piece of text resembles the writing
of the specific models in its corpus, against the writing of the specific humans
in its corpus. Outside scientific prose, and outside those models, it is
extrapolating.
