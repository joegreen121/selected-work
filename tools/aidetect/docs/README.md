# AI text checker — how to use it

Two tools in one window. The first reads a piece of text and tells you which
sentences read as written by a model. The second offers a plainer rewrite of
each sentence it flagged.

## Opening it

Double-click **AI text checker** on your Desktop.

A black window appears and your browser opens on the tool. Leave the black
window where it is while you work; closing it stops the tool. Double-clicking
the icon again while it is already open just brings the page back up.

## Checking a piece of text

1. Paste the text into the big box. A paragraph, a section, or a whole chapter
   all work.
2. Press **Check text**.

You get back, in order:

**The verdict and the number.** The number is the share of words sitting in
passages that read as AI. Under 14% is the human range, measured on real human
writing; over 68% is the AI range. In between is called mixed, which usually
means a human draft that a model has been through, or the reverse.

**The passage map.** One row per 250 words, in the order you pasted them. This
is the part to look at on a long document: it shows *where* the problem is
rather than only that there is one. A dark row is a passage worth rereading.

**The flagged sentences.** The useful part. Each one names the pattern, says
why it reads as a model, and highlights the exact words. Each card carries a
suggested rewrite with a **copy** button.

**Measured against human writing.** Your text's sentence rhythm, em dashes,
citations and numbers beside the human baseline. Red means that feature sits on
the AI side of the baseline.

### The sensitivity setting

Leave it on **normal**. On **low** it only flags what it is confident about and
will miss some. On **high** it catches more and will flag some of your own
writing. Low and high are there for when you want to argue with its answer.

## What the rewriter will and will not do

It cuts padding, unpicks a construction, and swaps a showy word for a plain
one. That is all.

It will never add a fact, a number, or a citation. When a sentence needs one,
it says so as an instruction instead of inventing it — "give the number or name
the items instead of 'several'". Those instructions are yours to act on.

For sentences no mechanical edit can fix, **copy deep-rewrite prompt** gives you
a prompt carrying your own measured habits, ready to paste into Claude.

## Reading the answer honestly

A high score is evidence, not proof. Three things to keep in mind:

- The sentence list is more trustworthy than the headline number. If you
  disagree with the verdict, read the list — the reasons are specific enough to
  argue with.
- Effusive first-person writing is the one kind of human prose that trips it.
  Acknowledgements read as AI to this tool. That is a known blind spot, written
  up in `EVAL.md`.
- It was calibrated on scientific prose. On an email or a grant cover letter it
  is working outside what it was measured on.

## The part that runs on its own

Every time a Claude Code session starts, the tool quietly looks at the documents
you have been editing, works out how you changed each sentence, and updates its
picture of your style. It reads only; it never changes a document, and nothing
leaves this computer.

What it has learned is in `docs/STYLE_RULES.md`, in plain English, with your own
before-and-after examples. It currently rests on 133 edits found in your own
files. The rewriter uses those rules, so it gets closer to your voice the more
you edit.

To stop it, open `/hooks` in Claude Code and remove the session-start entry.

## Where things are

| | |
|---|---|
| The tool | the folder this file came in |
| What it learned about your style | `docs/STYLE_RULES.md` |
| How it works, and what it cannot do | `docs/METHOD.md` |
| The measured numbers | `docs/EVAL.md` |

Nothing here uses the internet. Your text is scored on this machine and is
never sent anywhere.
