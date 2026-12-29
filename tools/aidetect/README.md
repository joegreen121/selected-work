# aidetect

A detector for AI-written prose, and a rewriter for the sentences it marks.
Full documentation is in [`docs/README.md`](docs/README.md); the method and its
limits are in [`docs/METHOD.md`](docs/METHOD.md) and the measured numbers in
[`docs/EVAL.md`](docs/EVAL.md).

> **Note on this public copy.** The fitted model (`data/model.json`) ships; the
> text it was fitted on does not. The training corpus is a mixture of papers
> still in copyright and my own writing, and `data/joseph_style.json` is mined
> from my own sentences. Tests that need the withheld text raise `SkipTest`
> rather than fail, so a fresh clone runs green on what it can genuinely check:
> 24 tests, 6 skipped. The helper `collect_claude_docs.py`, which named private
> documents on my machine, has been removed from this copy.

## What it does

Fifty-four markers in fourteen groups, seven of which count as evidence
*against* an AI verdict, feed three stacked models: one over sentences, one over
passages, and a combiner that issues the verdict. Long documents are scored in
250-word windows and mapped, so the answer names which passages read as
machine-written rather than only that something does.

The rewriter applies ten guarded transforms with content budgets. It will not
invent a number, and where a flagged sentence rests on an unsourced claim it
hands the claim back to the author instead of smoothing it over.

## What it cannot do

It measures register, not authorship. Formatting is the confound: bullet points,
section headings and tidy parallel clauses read as machine-written whoever typed
them. The combiner therefore carries no length feature and document apparatus is
stripped before scoring, and both are asserted in the test suite so a later
change cannot quietly reintroduce them.

## Running it

```
python src/app.py            # opens the browser interface
python tests/test_detector.py
```
