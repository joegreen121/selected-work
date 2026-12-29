# paperget

> **Note on this public copy.** `config.json`, the browser profile and the
> fetched `library/` are not in the repository. `install.ps1` or `install.sh`
> writes a fresh configuration from `config.example.json`.

Fetches papers you are entitled to read, for the case where an automated
request is turned away even though a person at the same desk, on the same
network, with the same subscriptions, is let in.

That case is common and it is not about paywalls. A great many open-access
papers sit behind Cloudflare, Incapsula or PerimeterX, which answer `requests`
and `curl` with "Just a moment…" or HTTP 403 while serving a browser normally.
The paper is free. The reader is not the problem. The client is.

## What it will not do

These are enforced in the code, not promised in prose:

- **No pirate mirrors.** The hosts listed in `DENY_HOSTS` (Sci-Hub, LibGen,
  Anna's Archive and the rest) are refused before a request is made.
- **No paywall circumvention.** When a page says a subscription or a payment is
  required and the session carries no entitlement, the attempt stops and tells
  you so. It does not then go looking for another way in.
- **No CAPTCHA solving.** A challenge raises the window and asks *you*. A tool
  that answers "are you human" on your behalf is lying on your behalf; one that
  hands it to you is just a slow browser.
- **No bulk harvesting.** One request at a time, a minimum gap per host, and a
  daily ceiling. For volume there are proper bulk sources, and the error message
  names them.

## Install

```
powershell -ExecutionPolicy Bypass -File install.ps1    # Windows
./install.sh                                            # Linux, macOS, Git Bash
```

That installs the dependencies, finds a Chrome to drive, writes `config.json`
from the template, and runs `--selftest` to prove the input model works without
touching the network. Then set `contact_email` in `config.json`.

By hand, if you prefer:

```
pip install -r requirements.txt
cp config.example.json config.json     # then set contact_email
```

The pins in `requirements.txt` are deliberate: greenlet has no cp39 wheel after
3.1.1 and building it needs MSVC, and playwright 1.49.1 is the last line that
pairs with it. On Python 3.10+ you can drop both pins.

It drives an **already installed** Chrome, so `playwright install` is normally
unnecessary — that is what makes the fingerprint genuinely Chrome's. With no
Chrome available, set `browser_channel` to `msedge`, or run
`python -m playwright install chromium` and set it to `chromium`.

## Use

```
paperget 10.1016/j.heliyon.2024.e38638        # DOI
paperget PMC7759461 38405312                  # PMCID, PMID
paperget "Array programming with NumPy"       # title
paperget https://www.nature.com/articles/...  # URL
paperget --dry-run <doi>                      # what would be tried, fetch nothing
paperget --list                               # the local library
paperget --unattended <doi>                   # for scheduled runs: never wait on a person
paperget --demo                               # watch the pointer motion
paperget --selftest                           # measure the pointer motion
```

From Git Bash use `bin/paperget`; from PowerShell or cmd use `paperget.cmd`.
Both work from any directory. Or `python -m paperget` inside this folder.

Each paper lands in `library/<author><year>-<title>/`:

```
paper.pdf | paper.xml | paper.html    what came back
fulltext.txt                          extracted text, ready to read or grep
metadata.json                          DOI, authors, journal, route, sha256
```

`library/index.json` indexes the lot.

## The four routes

Tried in order; the first that works wins.

1. **Metadata services.** Crossref, Unpaywall, OpenAlex, Europe PMC, arXiv,
   bioRxiv, Semantic Scholar. These exist precisely so programs do not have to
   scrape, they are free, and they answer in milliseconds. Every legitimate
   full-text location is collected and ranked, preferring structured XML over
   PDF, repositories over publisher front doors, final over accepted versions.
2. **Direct HTTP.** Repositories and preprint servers hand over a file without
   complaint. Most papers never get past this step — the NumPy paper above
   arrives as 34,000 characters of clean Europe PMC XML in seven seconds, and
   no browser is launched at all.
3. **Browser session.** Only if route 2 is refused. See below.
4. **You.** A real paywall or an unsolved challenge comes back with the next
   step named: `--login`, interlibrary loan, a preprint, or emailing the author.

## Route 3: why a browser gets in where `requests` does not

Three things, in descending order of how much they actually matter.

**It is a real browser.** Not a headless shell but the Chrome installed on this
machine, launched with a persistent profile. The TLS handshake, the HTTP/2
frame ordering, the canvas, WebGL and font fingerprints, and the cookie jar are
all genuinely Chrome's, because they are Chrome's. This alone defeats most
blocking, which is aimed at clients that merely claim to be browsers. Note what
is *not* done: no locale or timezone override, because a forced value that
disagrees with the system clock is itself a signal.

**The profile persists.** A host you have passed once remembers you. If you have
signed in through your institution, that entitlement carries into every later
run. This is the single largest factor in not being challenged twice, and it is
also the legitimate route to subscription content:

```
paperget --login https://www.sciencedirect.com/
```

Sign in through your library in the window that opens, press Enter, and the
session is kept in `browser-profile/`.

**The input looks like input.** `paperget/human.py`. Page telemetry records
pointer and scroll streams and compares them against what people produce. Three
properties separate a person from a script:

| | a person | naive automation | here |
|---|---|---|---|
| path shape | curved, overshoots far targets then corrects | straight line or instant jump | cubic Bézier, random bow and side, 57% overshoot-and-correct past 220 px |
| speed | accelerates and decelerates, peaking mid-flight | constant | minimum-jerk profile, sampled uniformly **in time** so the bell survives |
| timing | right-skewed: mostly quick, occasional long pause | constant, or uniform jitter | log-normal throughout |
| at rest | small constant drift, re-reads, distraction | perfectly still | drift excursions, scroll-backs, dwell from a 180–320 wpm reading model |
| typing | per-character class, typos corrected | fixed delay per key | home-row vs shift vs number-row delays, 1.5% typo-and-backspace |

Movement time comes from Fitts's law, `t = a + b·log₂(1 + d/w)`, so distant or
small targets take proportionally longer, as a hand does. Clicks aim off-centre
with a triangular bias toward the middle, settle, then press with a realistic
down-to-up interval. Samples are emitted at 70–110 Hz.

`paperget --selftest` measures the result rather than asserting it:

```
path length / distance     mean    1.071     curved: > 1.00
peak-speed position        mean    0.397     mid-path: ~0.3-0.7
sample rate (Hz)           mean   83.258     mouse-like: 60-120
key-interval mean/median    1.60             >1.05 = right-skewed like a person
overshoot-and-correct on long moves: 57%
```

Uniform jitter — the usual approach — scores 1.00, 1.00 and a flat velocity
profile on those three lines. The gap between those numbers is the whole point
of the module.

`paperget --demo` shows the same thing instead of measuring it: a window that
draws the pointer trail as the page itself receives it, first from the human
model and then, over the identical targets, from the usual linear
interpolation. Dot spacing is speed, so the acceleration, the bow and the
overshoot are all visible, next to a straight line of evenly spaced dots.

Once a page is open, the PDF is found via `citation_pdf_url`, the tag
publishers maintain for Google Scholar and the most reliable pointer available,
falling back to visible download links. It is then pulled through the browser
session so the cookies and the cleared challenge both apply.

## Configuration

`config.json`:

| key | default | |
|---|---|---|
| `contact_email` | your address | sent to Crossref and Unpaywall, whose polite pools require one. Nothing else receives it; the direct route sends it only as an `X-Contact` header so an administrator can reach you. Change or clear it freely. |
| `host_gap` | 6.0 | minimum seconds between requests to one host, plus 0–45% jitter. Slower than a person clicking, deliberately. |
| `daily_cap` | 120 | fetches per day before the tool stops |
| `headless` | false | a visible window is the honest mode and the only one that can hand you a challenge |
| `skim` | true | glance over pages rather than read them; set false to dwell at full reading speed |
| `max_read_seconds` | 22 | ceiling on any one page pass |
| `read_pages` | true | set false to skip scrolling entirely: faster, less human |

## What happened in testing

Measured on this machine, 30 October 2026, so you know which claims are
demonstrated and which are not.

| target | outcome |
|---|---|
| NumPy paper (Nature, hybrid OA) by PMCID | route 2, 7 s, 34k chars of Europe PMC XML, no browser |
| two mucin papers (Heliyon), one by DOI and one by title | route 2, 22 s for both, 45k and 38k chars |
| Heliyon mucus-diffusion paper, forced down route 3 | **doi.org → cell.com challenged and did not clear**; moved to the Europe PMC copy, then the PDF via NCBI: 2.3 MB, 48k chars, 112 s |
| Cell paper (bronze OA) | Europe PMC XML 500 (not in the OA subset), ScienceDirect and Europe PMC render both challenged route 2 |
| Sci-Hub link | refused the mirror, extracted the DOI, fetched a legitimate copy instead |
| LibGen search link | refused outright, no DOI to redirect to |

Two things that matters most are worth stating plainly. **Cloudflare's managed
challenge on cell.com did not clear for the automated browser**, human-paced
input and all. CDP-driven Chrome is detectable at that level no matter how
realistic the pointer trace, so for hosts like that the honest answer is the
handoff: solve it once yourself in the window, and the clearance cookie lives in
the profile for later runs. The human input model is what keeps a session from
being flagged *after* it is let in, which is a different and more common
problem; it is not a defeat device for a Turnstile.

And **navigating to a PDF beats requesting it.** The same Europe PMC and NCBI
URLs that returned 403 to the session's request API handed the file over to a
real navigation, which is why route 3 tries that first.

## Limits worth knowing

- **Scanned PDFs** come back with almost no text. The metadata says so rather
  than leaving you an empty file; OCR is not wired up.
- **Title lookups** can match the wrong paper. Overlap below 0.75 is flagged in
  the output as `note: title matched loosely`; below 0.45 it refuses to guess.
  Pass a DOI when you have one.
- **Semantic Scholar** throttles anonymous callers, so it is tried once and
  skipped when a PDF is already in hand.
- **A determined host can still say no**, as cell.com did above. The tool
  reports that and moves to the next copy instead of escalating.
- **`--headless` cannot pass a challenge**, by construction: there is no window
  for you to answer in. `--unattended` is the flag for scheduled runs — it skips
  a challenged host rather than waiting on someone who is not there.
- **The daily cap counts papers, not requests**, so a paper that takes four
  attempts still costs one.

## Layout

```
paperget/human.py     pointer, scroll and keyboard model (no browser imports)
paperget/browser.py   Chrome session driven by human.py
paperget/apis.py      metadata services, location discovery and ranking
paperget/direct.py    plain HTTP route
paperget/extract.py   PDF, JATS XML and HTML to text
paperget/policy.py    config, rate limits, refusals, page classification
paperget/store.py     the library and its index
paperget/cli.py       route order and reporting
logs/                 one log per day, plus usage.json for the daily cap
```

`human.py` imports nothing from the rest and has no browser dependency, so it
is reusable and testable on its own — which is what `--selftest` does.
