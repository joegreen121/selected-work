# What it was measured to do

Every number here was produced by `src/calibrate.py` on 9 December 2026 and is
stored in `data/model.json`. The test suite asserts the ones that matter, so
they cannot drift unnoticed.

## Separation

AUC, by split. Splits are by source document; the blind sources were held out of
fitting entirely and contain both classes.

| head | train | test | blind |
|---|---|---|---|
| sentence | 0.939 | 0.923 | 0.847 |
| passage | 0.996 | 0.996 | 0.998 |
| combiner (the verdict) | 0.990 | 0.998 | 0.994 |

At the operating point, on the test split, the combiner gets 443 of 454
passages right: 4 false positives against 244 human passages (1.6%) and 7 misses
against 210 AI passages.

The sentence head is the weakest and that is expected: one sentence out of
context often genuinely is ambiguous. It drives the flagged list, not the
verdict.

## Document-level behaviour

Whole documents, scored window by window, as the share of words in windows that
read as AI.

| | documents | median | highest |
|---|---|---|---|
| human | 47 | 0.0% | 16.1% |
| AI | 70 | 100% | — (lowest 51.4%) |

**No overlap.** The highest-scoring human document in the corpus sits at 16.1%
and the lowest-scoring AI document at 51.4% — a gap of better than three times.
A test asserts this document by document, which is a stronger claim than the
percentile bands.

The measured bands at the three sensitivity settings:

| sensitivity | human ceiling (p95) | AI floor (p05) |
|---|---|---|
| low | 8.5% | 48.8% |
| normal | 13.9% | 68.3% |
| high | 26.3% | 92.5% |

## The documents that matter most

| document | score | verdict |
|---|---|---|
| Joseph's 2020 MSc thesis, whole | 13.6% | reads as human |
| 2012 thesis, another author, blind | 2.1% | reads as human |
| 2022 thesis, another author | 0.0% | reads as human |
| 39 pre-2020 papers | 0.0% median | reads as human |
| Claude Code prose | 100% median | AI-written |
| Claude's Word reports for Joseph | 100% median | AI-written |

**The margin on his own thesis is thin: 13.6% against a ceiling of 13.9%.** It
is on the right side of the line, but only just, and the ceiling is partly set
by his own thesis being in the corpus that defines it. The six parts of the
thesis individually score 0.0, 0.0, 0.0, 0.0, 11.3 and 12.1% — the whole-document
figure is higher because windows fall across part boundaries. This is the single
number most worth rechecking if the corpus changes. The test asserts only that
it is not called AI, which is the claim that matters, and separately that it
stays under 25%.

The human ceiling of 13.9% is set by a 1997 paper on Xenopus integumentary
mucin, not by anything of his.

## Known limitations

**Acknowledgements read as AI.** This is the one kind of human prose the
detector reliably gets wrong. Warm, effusive, first-person, heavy on gratitude,
light on fact — it has every surface property the detector associates with a
model. Joseph's own thesis acknowledgements were excluded from the human corpus
for exactly this reason. Do not run this tool on a personal statement, a
reference letter, or anything else written in that register and expect a
meaningful answer.

**The GPT side is thin.** The GPT reference corpus is 919 words and is an
authored imitation of GPT register, not captured output, because no genuine
ChatGPT output exists on this machine. The detector catches the GPT fixture,
but the fixture and the corpus share an author, so that result is close to
circular. The Claude numbers are real; treat the GPT numbers as provisional
until real output is added.

**Short text is harder.** Under about 400 words the tool scores a single passage
instead of a window map, and a single sentence can go either way — that is what
the sentence-head AUC of 0.92 means in practice. Paste a section, not a line.

**It was calibrated on scientific prose.** Mucin and immunology papers, three
theses, and technical reports. Outside that register the measured bands are not
evidence of anything.

**A human editing AI text lands in the middle.** That is correct behaviour
rather than a failure, but it means the mixed band cannot distinguish "human
draft a model polished" from "model draft a human polished". The passage map and
the sentence list are what to read in that case.

## Style learning

133 edit pairs mined from Joseph's own documents, 67 of which moved a sentence
away from AI style. Five patterns have enough evidence to state a rate:

| pattern | present | removed |
|---|---|---|
| decorative "rather than X, Y" | 4 | 4 (100%) |
| assistant voice ("I'll…", "Let me…") | 2 | 2 (100%) |
| hot word from the excess-vocabulary list | 4 | 3 (75%) |
| word from the Kobak list | 9 | 4 (44%) |
| rhetorical em dash | 4 | 1 (25%) |

Measured shape of his edits: em dashes fall from 0.04 to 0.01 per sentence,
colons from 0.06 to 0.03, while parentheses rise from 0.40 to 0.66 as he spells
out abbreviations and adds numbers. Sentence length barely moves (25.4 to 25.6
words) — he is not shortening sentences, he is replacing decoration with fact.

These counts are small. Each is an honest count of a real edit he made, and the
rules get firmer as he keeps working.

## Tests

24 tests in `tests/test_detector.py`, all passing. They cover the fixture
verdicts on both classes, the recorded AUCs, band separation document by
document, the presence of holdout sources on both sides, the format-confound
guard, the exclusion of the length feature, input hygiene, the linearity of the
sentence splitter (it was quadratic once: 11 seconds and 2.9 GB on one thesis),
and seven properties of the rewriter including that it invents no numbers and
leaves no broken English.
