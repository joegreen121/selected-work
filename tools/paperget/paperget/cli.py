"""paperget - fetch papers you are entitled to read.

Four routes, tried in this order, because the cheapest and most courteous one
usually works:

  1. metadata services   Crossref, Unpaywall, OpenAlex, Europe PMC, arXiv.
                          No scraping; these exist for programs.
  2. direct HTTP          repositories and preprint servers hand over a file.
  3. browser session      real Chrome, your profile, human-paced input - for
                          free-to-read papers that refuse automated requests.
  4. you                  a challenge or a genuine paywall comes back to you,
                          with the next step spelled out.
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
import time
import urllib.parse
from dataclasses import dataclass, field

from . import apis, direct, extract, human, store
from .policy import LIBRARY, Policy, Refused, log, set_quiet


def accept(data, ctype):
    """Decide whether a response is really the paper.

    Returns (ok, kind, text, meta, why_not).  A PDF is taken on trust because
    the file itself is the artifact even when it is a scan with no text layer.
    Anything else has to look like an article, which rejects the download
    gateways, cookie walls and "preparing your download" stubs that otherwise
    sail through as a successful fetch.
    """
    kind, text, meta = extract.to_text(data, ctype)
    if kind == "pdf":
        return True, kind, text, meta, ""
    good, why = extract.looks_like_article(text)
    return good, kind, text, meta, why


@dataclass
class Result:
    query: str
    ok: bool = False
    route: str = ""
    folder: str = ""
    reason: str = ""
    paper: object = None
    attempts: list = field(default_factory=list)


# --------------------------------------------------------------------------- #
#  one paper
# --------------------------------------------------------------------------- #

def fetch_one(query, client, policy, session_box, args):
    res = Result(query=query)
    paper = apis.resolve(client, query)
    res.paper = paper

    if not (paper.doi or paper.locations or paper.landing):
        res.reason = "could not identify this paper from the given text"
        return res

    if args.dry_run:
        res.ok = True
        res.route = "dry-run"
        return res

    cached = None if args.force else store.existing(paper)
    if cached:
        res.ok, res.route, res.folder = True, "cache", cached
        res.reason = "already in the library (use --force to re-fetch)"
        log("ok", f"cached: library/{os.path.basename(cached)}")
        return res

    ranked = paper.ranked()
    policy.spend()        # one paper, one unit, however many URLs it takes

    # -------------------------------------------------- route 2: direct HTTP
    if not args.browser_only:
        for loc in ranked[:6]:
            if loc.kind == "html" and len(ranked) > 1:
                continue                      # landing pages are route 3's job
            data, ctype, state = direct.fetch(policy, loc.url, referer=paper.landing)
            res.attempts.append({"url": loc.url, "route": "direct",
                                 "source": loc.source, "state": state})
            if state != "ok" or not data:
                continue
            good, kind, text, meta, why = accept(data, ctype)
            if meta.get("note"):
                log("warn", meta["note"])
            if not good:
                log("warn", f"{loc.url} returned something, but {why}")
                res.attempts[-1]["state"] = f"not an article: {why}"
                continue
            res.folder = store.save(paper, data, kind, text, meta, loc.url,
                                    f"direct/{loc.source}")
            res.ok, res.route = True, f"direct/{loc.source}"
            return res

    if args.no_browser:
        res.reason = _why_stuck(res.attempts, paper)
        return res

    # ---------------------------------------------- route 3: human browser
    landings = _landings(ranked, paper)
    if not landings:
        res.reason = _why_stuck(res.attempts, paper)
        return res

    sess = session_box.get()
    seen_pdf, last_state, thin, saw_paywall = set(), "", False, False

    # Each landing is a complete attempt: open it, try the PDFs it points at,
    # then fall back to its own text.  Earlier this broke out of the loop on
    # the first page that merely *loaded*, so when every PDF there returned 403
    # and the page itself was a shell, the paper was abandoned with other
    # perfectly good copies still on the list.
    for landing in landings:
        status, state = sess.visit(landing)
        res.attempts.append({"url": landing, "route": "browser", "state": state})
        last_state = state
        saw_paywall = saw_paywall or state == "paywall"
        if state != "ok":
            log("warn", f"{landing} -> {state}, trying the next copy")
            if state == "challenge":
                sess.blocked.add(urllib.parse.urlparse(landing).netloc.lower())
            continue

        here = sess.page.url
        # The page's own link first - it is the most likely to work from here -
        # then any PDF the metadata services named.
        pdf_url = sess.find_pdf_url()
        candidates = ([pdf_url] if pdf_url else []) + [
            loc.url for loc in ranked if loc.kind == "pdf"]

        used = 0
        for url in candidates:
            # Lower-cased, because the services return the same PDF with the
            # PMC id in different cases and each one costs a round trip.
            key = url.lower()
            if key in seen_pdf or used >= 3:
                continue
            seen_pdf.add(key)
            policy.check_host(url)
            if urllib.parse.urlparse(url).netloc.lower() in sess.blocked:
                log("info", f"skipping {url} - that host already refused")
                continue
            used += 1
            # Navigation first; the request API is the fallback, since some
            # hosts serve a navigation and refuse an XHR for the same file.
            data, note = sess.navigate_pdf(url, referer=here)
            if not data:
                log("warn", f"{url} -> {note}; retrying through the session")
                data, note = sess.fetch_bytes(url, referer=here)
            res.attempts.append({"url": url, "route": "browser-pdf",
                                 "state": "ok" if data else note})
            if not data:
                log("warn", f"{url} -> {note}")
                continue
            good, kind, text, meta, why = accept(data, note)
            if meta.get("note"):
                log("warn", meta["note"])
            if not good:
                # Typically a download gateway or a sign-in wall, not the paper.
                log("warn", f"{url} gave {kind}, but {why}")
                res.attempts[-1]["state"] = f"not an article: {why}"
                continue
            res.folder = store.save(paper, data, kind, text, meta, url,
                                    "browser/pdf")
            res.ok, res.route = True, "browser/pdf"
            return res

        # No PDF from this copy: read the article page itself.  The attempts
        # above navigated away from it, so go back first.
        if sess.page.url != here:
            status, state = sess.visit(here)
            if state != "ok":
                log("warn", f"{here} -> {state} on return, trying the next copy")
                continue
        got = sess.wait_for_text()
        log("info", f"page holds {got} characters of text")
        sess.read_page()
        page_html = sess.html().encode("utf-8", "replace")
        good, kind, text, meta, why = accept(page_html, "text/html")
        if good:
            res.folder = store.save(paper, page_html, "html", text, meta,
                                    sess.page.url, "browser/html")
            res.ok, res.route = True, "browser/html"
            return res
        thin = True
        res.attempts.append({"url": here, "route": "browser-html",
                             "state": f"not an article: {why}"})
        log("warn", f"{here} had no full text ({why}), trying the next copy")

    if saw_paywall:
        # The most actionable diagnosis wins: a paywall tells you to use
        # --login or interlibrary loan, whereas a later host's challenge would
        # send you chasing the wrong problem.
        res.reason = ("every copy reached wants a subscription or a payment, "
                      "and this browser profile has no entitlement")
        res.route = "paywall"
        return res
    res.reason = ("reached a copy but found no full text in any of them"
                  if thin else
                  f"no host would let the session through ({last_state})")
    return res


def _landings(ranked, paper, limit=4):
    """Pages worth opening in the browser, best first, one per host.

    The publisher's own article page goes first: that is where a real browser
    has the advantage, and where `citation_pdf_url` is most likely to be.

    Deduplicating by host is what matters here.  The services return the same
    repository several times over - differing only in scheme or in the case of
    the PMC id - and taking them at face value spends every attempt on one host
    that has already refused, never reaching a copy somewhere else.
    """
    urls = []
    if paper.landing:
        urls.append(paper.landing)
    urls += [loc.url for loc in ranked if loc.kind == "html"]
    urls += [loc.url for loc in ranked if loc.kind == "pdf"]
    out, hosts = [], set()
    for u in urls:
        host = urllib.parse.urlparse(u).netloc.lower().lstrip("www.")
        if host in hosts:
            continue
        hosts.add(host)
        out.append(u)
    return out[:limit]


def _why_stuck(attempts, paper=None):
    """The most useful true explanation, not just the first one.

    Whether the paper is open access at all outranks how the hosts behaved: a
    subscription-only paper would fail the same way with a perfect browser, and
    saying "hosts refused the automated request" would send you chasing the
    wrong problem.
    """
    states = [a["state"] for a in attempts]
    if paper is not None and not paper.is_oa:
        return ("this paper is subscription-only - no open-access copy exists "
                f"to fetch{' (Unpaywall: ' + paper.oa_status + ')' if paper.oa_status else ''}")
    if any(s == "paywall" for s in states):
        return "every copy found is behind a paywall"
    if any(s == "challenge" for s in states):
        return "hosts refused the automated request (try without --no-browser)"
    if states:
        return f"no copy yielded an article ({states[0]})"
    return "no open-access copy found"


# --------------------------------------------------------------------------- #
#  lazy browser holder
# --------------------------------------------------------------------------- #

class SessionBox:
    """Starts Chrome at most once, and only if a route needs it."""

    def __init__(self, policy):
        self.policy = policy
        self._sess = None

    def get(self):
        if self._sess is None:
            from .browser import Session
            self._sess = Session(self.policy).start()
        return self._sess

    def close(self):
        if self._sess is not None:
            self._sess.close()
            self._sess = None


# --------------------------------------------------------------------------- #
#  subcommands
# --------------------------------------------------------------------------- #

def do_list(args):
    path = os.path.join(LIBRARY, "index.json")
    try:
        with open(path, encoding="utf-8") as fh:
            index = json.load(fh)
    except (OSError, ValueError):
        index = []
    if len(index) < _count_folders():
        # The folders are the real library; the index is a convenience, so
        # rebuild it rather than under-report what is on disk.
        index = _rebuild_index()
    if not index:
        print("library is empty")
        return 0
    if args.json:
        print(json.dumps(index, indent=2, ensure_ascii=False))
        return 0
    print(f"{len(index)} paper(s) in {LIBRARY}\n")
    for e in index:
        print(f"  {e.get('year', '----'):>4}  {e.get('title', '')[:68]}")
        print(f"        {e.get('journal', '')[:40]:<40} via {e.get('route', '')}"
              f"  {e.get('text_chars', 0):>7} chars  {e.get('folder', '')}")
    return 0


def _count_folders():
    try:
        return sum(os.path.exists(os.path.join(LIBRARY, d, "metadata.json"))
                   for d in os.listdir(LIBRARY))
    except OSError:
        return 0


def _rebuild_index():
    rows = []
    for name in sorted(os.listdir(LIBRARY) if os.path.isdir(LIBRARY) else []):
        meta = os.path.join(LIBRARY, name, "metadata.json")
        try:
            with open(meta, encoding="utf-8") as fh:
                m = json.load(fh)
        except (OSError, ValueError):
            continue
        rows.append({"folder": name, "doi": m.get("doi", ""),
                     "title": m.get("title", ""), "year": m.get("year", ""),
                     "journal": m.get("journal", ""), "route": m.get("route", ""),
                     "fetched": m.get("fetched", ""),
                     "text_chars": m.get("text_chars", 0)})
    rows.sort(key=lambda e: e["fetched"], reverse=True)
    try:
        with open(os.path.join(LIBRARY, "index.json"), "w", encoding="utf-8") as fh:
            json.dump(rows, fh, indent=2, ensure_ascii=False)
    except OSError:
        pass
    return rows


def do_selftest(args):
    """Check that the human model produces human-shaped numbers.

    Three claims are testable without a browser: pointer paths are curved, the
    velocity profile peaks in the middle rather than being flat, and the timing
    distributions are right-skewed instead of uniform.
    """
    import math
    print("human input model - distribution check\n" + "-" * 52)

    straightness, peaks, overshoots, rates = [], [], 0, []
    for _ in range(300):
        a = (100.0, 100.0)
        b = (100.0 + 700.0, 100.0 + 400.0)
        pts = human.path(a, b)
        # Curvature: path length over straight-line distance.
        length = sum(math.dist(pts[i][:2], pts[i - 1][:2]) for i in range(1, len(pts)))
        straightness.append(length / math.dist(a, b))
        # Velocity profile: where the fastest sample falls along the path.
        speeds = [math.dist(pts[i][:2], pts[i - 1][:2]) / max(pts[i][2], 1e-4)
                  for i in range(1, len(pts))]
        peaks.append(speeds.index(max(speeds)) / len(speeds))
        if math.dist(pts[-1][:2], b) < 3 and any(
                math.dist(p[:2], a) > math.dist(b, a) * 1.01 for p in pts):
            overshoots += 1
        rates.append(len(pts) / sum(p[2] for p in pts))

    keys = [d for _, d in human.keystrokes("Human-paced typing, with pauses.")
            for _ in (0,)]
    dwell = [d for _, d in human.scroll_plan(8000, 900)]

    def row(name, values, want):
        mean = statistics.mean(values)
        print(f"  {name:<26} mean {mean:8.3f}   p10 {_q(values, .1):7.3f}   "
              f"p90 {_q(values, .9):7.3f}   {want}")

    row("path length / distance", straightness, "curved: > 1.00")
    row("peak-speed position", peaks, "mid-path: ~0.3-0.7")
    row("sample rate (Hz)", rates, "mouse-like: 60-120")
    row("inter-key interval (s)", keys, "skewed, multi-modal")
    row("scroll dwell (s)", dwell, "reading-paced")
    print(f"\n  overshoot-and-correct on long moves: {overshoots / 3:.0f}% of paths")
    skew = statistics.mean(keys) / statistics.median(keys)
    print(f"  key-interval mean/median: {skew:.2f}  (1.00 = symmetric, "
          f">1.05 = right-skewed like a person)")
    print("\n  Uniform jitter would give: ratio 1.00, straightness 1.00, "
          "flat velocity.")
    return 0


def _q(values, q):
    s = sorted(values)
    return s[min(len(s) - 1, int(q * len(s)))]


def do_login(args):
    from .browser import institutional_login
    policy = _policy_from(args)
    policy.headless = False
    institutional_login(policy, args.login or None)
    return 0


# --------------------------------------------------------------------------- #
#  entry point
# --------------------------------------------------------------------------- #

def _policy_from(args):
    return Policy.load({
        "contact_email": args.email,
        "headless": True if args.headless else None,
        "skim": False if args.full_read else None,
        "read_pages": False if args.no_read else None,
        "host_gap": args.host_gap,
        "daily_cap": args.cap,
        # Nobody is watching a cron job, so hold only long enough for an
        # interstitial to clear itself, then try the next copy.
        "challenge_wait": 8.0 if args.unattended else None,
        "attended": False if args.unattended else None,
    })


def build_parser():
    p = argparse.ArgumentParser(
        prog="paperget",
        description="Fetch papers you are entitled to read: DOI, PMID, PMCID, "
                    "arXiv id, URL or title.",
        epilog="Open access and free-to-read only. It will not touch pirate "
               "mirrors, will not work around a paywall, and will not answer a "
               "CAPTCHA for you - it hands those to you instead.")
    p.add_argument("query", nargs="*", help="one or more papers to fetch")
    p.add_argument("--list", action="store_true", help="show the local library")
    p.add_argument("--selftest", action="store_true",
                   help="check the human input model's statistics")
    p.add_argument("--demo", action="store_true",
                   help="open a window and draw the pointer motion next to the "
                        "naive kind, so you can see the difference")
    p.add_argument("--login", nargs="?", const="", metavar="URL",
                   help="open a window to sign in (institution, publisher); "
                        "the profile keeps the session for later runs")
    p.add_argument("--dry-run", action="store_true",
                   help="resolve and list candidate locations, fetch nothing")
    p.add_argument("--no-browser", action="store_true",
                   help="metadata services and direct HTTP only")
    p.add_argument("--browser-only", action="store_true",
                   help="skip direct HTTP and go straight to the browser")
    p.add_argument("--headless", action="store_true",
                   help="no visible window (cannot hand challenges to you)")
    p.add_argument("--unattended", action="store_true",
                   help="never wait on a person: skip a challenged host and "
                        "move to the next copy (for scheduled runs)")
    p.add_argument("--full-read", action="store_true",
                   help="dwell at genuine reading speed rather than skimming "
                        "(slower, and only worth it if a host is strict)")
    p.add_argument("--no-read", action="store_true",
                   help="do not scroll through pages at all (faster, less human)")
    p.add_argument("--force", action="store_true", help="re-fetch cached papers")
    p.add_argument("--email", default=None,
                   help="contact address sent to Crossref/Unpaywall (their "
                        "polite pools require one)")
    p.add_argument("--host-gap", type=float, default=None,
                   help="minimum seconds between requests to one host")
    p.add_argument("--cap", type=int, default=None, help="daily fetch ceiling")
    p.add_argument("--json", action="store_true", help="machine-readable output")
    p.add_argument("--quiet", action="store_true", help="less chatter")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    set_quiet(args.quiet)

    if args.selftest:
        return do_selftest(args)
    if args.demo:
        from . import demo
        return demo.run(_policy_from(args))
    if args.list:
        return do_list(args)
    if args.login is not None:
        return do_login(args)
    if not args.query:
        build_parser().print_help()
        return 2

    policy = _policy_from(args)
    if not policy.contact_email:
        log("warn", "no contact_email set: Crossref and Unpaywall want one. "
                    "Put it in config.json or pass --email.")
    client = apis.Client(policy)
    box = SessionBox(policy)
    results = []
    started = time.time()

    try:
        for i, query in enumerate(args.query, 1):
            if len(args.query) > 1:
                log("step", f"[{i}/{len(args.query)}] {query}")
            try:
                results.append(fetch_one(query, client, policy, box, args))
            except Refused as exc:
                log("err", str(exc))
                results.append(Result(query=query, reason=str(exc)))
                if "daily cap" in str(exc):
                    break
            except KeyboardInterrupt:
                raise
            except Exception as exc:
                log("err", f"{query}: {exc.__class__.__name__}: {exc}")
                results.append(Result(query=query, reason=f"{exc}"))
            if i < len(args.query):
                human.pause(3.5, 0.5)         # a person does not queue requests
    except KeyboardInterrupt:
        log("warn", "interrupted")
    finally:
        box.close()
        client.close()

    return _report(results, args, time.time() - started)


def _report(results, args, elapsed):
    if args.json:
        print(json.dumps([{
            "query": r.query, "ok": r.ok, "route": r.route, "folder": r.folder,
            "reason": r.reason, "attempts": r.attempts,
            "paper": r.paper.to_dict() if r.paper else None,
        } for r in results], indent=2, ensure_ascii=False))
        return 0 if all(r.ok for r in results) else 1

    print()
    for r in results:
        p = r.paper
        head = (p.title[:72] if p and p.title else r.query[:72])
        if args.dry_run and p:
            print(f"  {head}")
            print(f"    doi {p.doi or '-'}   oa={p.is_oa} {p.oa_status}")
            for loc in p.ranked():
                print(f"    [{loc.score():>3}] {loc.kind:<4} {loc.source:<16} {loc.url}")
            for note in p.notes:
                print(f"    note: {note}")
            continue
        mark = "ok " if r.ok else "-- "
        print(f"  {mark}{head}")
        if r.ok:
            print(f"      via {r.route} -> library/{os.path.basename(r.folder)}")
        else:
            print(f"      {r.reason}")
            print(f"      {_advice(r)}")
    done = sum(1 for r in results if r.ok)
    print(f"\n  {done}/{len(results)} in {elapsed:.0f}s")
    return 0 if done == len(results) else 1


def _advice(result):
    """What a person should actually do next."""
    if result.route == "paywall":
        return ("next: `paperget --login <publisher url>` if your institution "
                "subscribes, else interlibrary loan, or email the author")
    reason = result.reason.lower()
    if "subscription-only" in reason:
        return ("next: `paperget --login <publisher url>` if Weizmann "
                "subscribes, else interlibrary loan, or email the author - "
                "most will send a copy")
    if "challenge" in reason or "refused" in reason:
        return ("next: run again without --headless and answer the prompt, or "
                "`paperget --login` once for this host to settle the profile")
    if "could not identify" in reason:
        return "next: pass the DOI or the PMID rather than the title"
    if "no open-access copy" in reason:
        return ("next: check for a preprint (bioRxiv, arXiv), the author's page, "
                "or ask your library")
    return "next: --dry-run to see what locations were found"


if __name__ == "__main__":
    sys.exit(main())
