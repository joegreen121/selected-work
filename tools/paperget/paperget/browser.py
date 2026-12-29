"""A browser session driven at human speed.

The last resort, used only when a plain HTTP request for a free-to-read paper
is refused.  Three things make this work where `requests` fails, in order of
how much they matter:

1. It is a real browser.  Not a headless shell but the Chrome already
   installed on this machine, with a persistent profile, so the TLS handshake,
   the HTTP/2 frame order, the font and canvas and WebGL fingerprints and the
   cookie jar are all genuinely Chrome's, because they are Chrome's.
2. The profile persists.  A site you have passed once, or signed into through
   your institution, remembers you on the next visit, which is the single
   largest factor in not being challenged again.
3. The input looks like input.  Pointer paths, scroll bursts and dwell times
   come from `human.py`, so the event stream a page's telemetry records has the
   velocity profiles and the right-skewed timing of a person reading.

When a site still asks whether you are human, the window is raised and you
answer it.  The tool does not answer that question for you.
"""

from __future__ import annotations

import os
import random
import re
import sys
import time
import urllib.parse

from . import human
from .policy import Policy, classify_page, log

# Playwright sets this property; real Chrome does not have it.  Everything else
# about the fingerprint is already authentic because the browser is authentic.
_UNMASK = """
Object.defineProperty(Navigator.prototype, 'webdriver', {get: () => undefined});
"""

PDF_META = ("citation_pdf_url", "eprints.document_url", "bepress_citation_pdf_url")


class Session:
    """One browser, reused across papers in a run."""

    def __init__(self, policy: Policy):
        self.policy = policy
        self.pw = None
        self.ctx = None
        self.page = None
        self.pointer = (0.0, 0.0)
        # Hosts that challenged us during this run; no point asking twice.
        self.blocked = set()

    # ------------------------------------------------------------ lifecycle
    def start(self):
        from playwright.sync_api import sync_playwright

        profile = self.policy.profile_dir
        os.makedirs(profile, exist_ok=True)
        width, height = self.policy.viewport
        self.pw = sync_playwright().start()
        # "chromium" (or blank) means Playwright's own build, which is
        # selected by passing no channel at all, not by naming it.
        channel = (self.policy.browser_channel or "").strip().lower()
        extra = {} if channel in ("", "chromium") else {"channel": channel}
        log("step", f"launching {channel or 'bundled chromium'} "
                    f"({'headless' if self.policy.headless else 'visible'}), "
                    f"profile {os.path.basename(profile)}")
        self.ctx = self.pw.chromium.launch_persistent_context(
            user_data_dir=profile,
            headless=self.policy.headless,
            viewport={"width": width, "height": height},
            accept_downloads=True,
            # Locale and timezone are deliberately not overridden: the real
            # profile already carries this machine's own, and a forced value
            # that disagrees with the system clock is itself a tell.
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-first-run",
                "--no-default-browser-check",
                "--disable-session-crashed-bubble",
                "--hide-crash-restore-bubble",
            ],
            # Drops the "controlled by automated software" switch, which both
            # shows a banner and flips flags a page can read.
            ignore_default_args=["--enable-automation"],
            **extra,
        )
        self.ctx.add_init_script(_UNMASK)
        self.ctx.set_default_timeout(self.policy.page_timeout * 1000)
        self.page = self.ctx.pages[0] if self.ctx.pages else self.ctx.new_page()
        self.pointer = (width * random.uniform(0.3, 0.7),
                        height * random.uniform(0.3, 0.7))
        self.page.mouse.move(*self.pointer)
        return self

    def close(self):
        for shut in (getattr(self.ctx, "close", None), getattr(self.pw, "stop", None)):
            try:
                if shut:
                    shut()
            except Exception:
                pass

    def __enter__(self):
        return self.start()

    def __exit__(self, *exc):
        self.close()

    # -------------------------------------------------------------- gestures
    def move_to(self, x, y, target_width=40.0):
        """Trace a human pointer path to (x, y)."""
        for px, py, dt in human.path(self.pointer, (x, y), target_width):
            time.sleep(dt)
            try:
                self.page.mouse.move(px, py)
            except Exception:
                return
        self.pointer = (x, y)

    def idle(self, seconds):
        """Spend `seconds` the way a person does: small moves, mostly still."""
        end = time.time() + seconds
        while time.time() < end:
            if human.coin(0.35):
                for px, py, dt in human.drift(self.pointer):
                    if time.time() >= end:
                        break
                    time.sleep(dt)
                    try:
                        self.page.mouse.move(px, py)
                    except Exception:
                        return
                    self.pointer = (px, py)
            time.sleep(min(human.lognorm(0.6, 0.5, cap=2.5), max(end - time.time(), 0)))

    def click(self, locator):
        """Move onto an element along a real path, settle, then press."""
        try:
            box = locator.bounding_box()
        except Exception:
            box = None
        if not box:
            locator.click()
            return
        # Aim off-centre, as a hand does, biased toward the middle.
        tx = box["x"] + box["width"] * random.triangular(0.25, 0.75, 0.5)
        ty = box["y"] + box["height"] * random.triangular(0.25, 0.75, 0.5)
        self.move_to(tx, ty, max(box["width"], 12))
        human.pause(0.12, 0.5)                      # hand settles before pressing
        self.page.mouse.down()
        time.sleep(human.lognorm(0.075, 0.3))       # key-down to key-up
        self.page.mouse.up()

    def type_into(self, locator, text):
        self.click(locator)
        for key, delay in human.keystrokes(text):
            time.sleep(delay)
            if not key:
                continue
            if key == "Backspace":
                self.page.keyboard.press("Backspace")
            else:
                self.page.keyboard.type(key)

    def wait_for_text(self, minimum=2000, timeout=20.0):
        """Wait until the page actually has text in it.

        Several article sites (Europe PMC among them) render client-side, so
        reading the DOM straight after `domcontentloaded` yields a shell with a
        few hundred characters in it.  Waiting for the text to arrive, and then
        to stop growing, is the difference between extracting the paper and
        extracting the navigation bar.
        """
        best, settled, deadline = 0, 0, time.time() + timeout
        while time.time() < deadline:
            try:
                n = self.page.evaluate(
                    "(document.body && document.body.innerText || '').length")
            except Exception:
                return 0
            if n > best:
                best, settled = n, 0
            else:
                settled += 1
            if best >= minimum and settled >= 2:
                break
            self.page.wait_for_timeout(500)
        return best

    def read_page(self, skim=None, budget=None):
        """Scroll through the document the way a person glances over it.

        Bounded by `max_read_seconds`: someone who came for the PDF skims and
        clicks rather than reading 9,000 words in the landing page first, and an
        unbounded pass would stall the fetch for minutes.
        """
        if not self.policy.read_pages:
            human.pause(1.2, 0.5)
            return
        skim = self.policy.skim if skim is None else skim
        try:
            total = self.page.evaluate("document.body.scrollHeight") or 0
            view = self.page.evaluate("window.innerHeight") or self.policy.viewport[1]
        except Exception:
            return
        budget = self.policy.max_read_seconds if budget is None else budget
        deadline = time.time() + budget
        human.pause(1.1, 0.5)                       # look at it before moving
        for delta, dwell in human.scroll_plan(int(total), int(view), skim):
            if time.time() > deadline:
                break
            try:
                if delta:
                    # Wheel notch by notch, not one jump.
                    notches = max(1, abs(delta) // 100)
                    sign = 1 if delta > 0 else -1
                    for _ in range(notches):
                        self.page.mouse.wheel(0, sign * (100 + random.randint(-9, 9)))
                        time.sleep(human.lognorm(0.045, 0.4, cap=0.25))
            except Exception:
                return
            left = max(deadline - time.time(), 0.0)
            if human.coin(0.22):
                self.idle(min(dwell, 4.0, left))
            else:
                time.sleep(min(dwell, 12.0, left))

    # ----------------------------------------------------------------- fetch
    def visit(self, url, referer=None):
        """Open a URL and return (status, classification).

        A challenge is surfaced to you rather than fought.
        """
        self.policy.wait_for(url)
        log("step", f"visiting {url}")
        try:
            resp = self.page.goto(url, referer=referer, wait_until="domcontentloaded")
        except Exception as exc:
            log("warn", f"navigation failed: {exc}")
            return None, "error"
        status = resp.status if resp else 0
        human.pause(0.9, 0.5)
        state = self._settle(status)
        if state == "ok":
            # Wait for the DOM to actually fill before anything downstream
            # looks at it.  Many article pages render client-side, and the PDF
            # link is not in the markup `domcontentloaded` fires on.  Removing
            # an accidental wait elsewhere once broke exactly this, so the wait
            # belongs here, explicitly and bounded.
            self.wait_for_text(minimum=800, timeout=15.0)
        return status, state

    def _settle(self, status):
        """Wait out an interstitial; ask for help if it is a real challenge."""
        for _ in range(3):
            body = self._body()
            state = classify_page(body, status)
            if state != "challenge":
                return state
            # Cloudflare's own interstitial clears itself in a few seconds for a
            # browser that passes; give it that chance before bothering anyone.
            log("info", "interstitial shown, waiting for it to clear")
            self.idle(human.lognorm(5.0, 0.3, cap=9.0))
            try:
                self.page.wait_for_load_state("networkidle", timeout=12000)
            except Exception:
                pass
            if classify_page(self._body(), 200) != "challenge":
                log("ok", "interstitial cleared on its own")
                return classify_page(self._body(), 200)
        return self._ask_human()

    def _ask_human(self):
        """Hand the challenge over.  This is the point of a visible window."""
        if self.policy.headless:
            log("warn", "challenge needs a person, but this run is headless; "
                        "re-run with headless=false in config.json")
            return "challenge"
        try:
            self.page.bring_to_front()
        except Exception:
            pass
        # No console attached means nobody is sitting here to answer, so hold
        # only briefly in case the interstitial clears by itself.
        attended = (self.policy.attended
                    and sys.stdin is not None and sys.stdin.isatty())
        wait = (self.policy.challenge_wait if attended
                else min(self.policy.challenge_wait, 15.0))
        if attended:
            log("warn", "=" * 66)
            log("warn", "This site is asking whether you are human. Please answer")
            log("warn", "it in the Chrome window that just came forward. I will")
            log("warn", f"carry on as soon as the page clears (up to {int(wait)}s).")
            log("warn", "=" * 66)
        else:
            log("warn", f"challenge shown and no console to hand it to; "
                        f"holding {int(wait)}s in case it clears itself")
        deadline = time.time() + wait
        while time.time() < deadline:
            time.sleep(2.0)
            state = classify_page(self._body(), 200)
            if state != "challenge":
                log("ok", "challenge cleared, continuing")
                human.pause(1.0, 0.4)
                return state
        log("warn", "challenge not cleared in time")
        return "challenge"

    def _body(self):
        try:
            return self.page.content()
        except Exception:
            return ""

    def find_pdf_url(self):
        """Locate the PDF for the article currently open.

        Publishers advertise it in `citation_pdf_url` for Google Scholar's
        benefit; that tag is the most reliable pointer there is.  Visible
        download links are the fallback.
        """
        # One evaluate, no waiting.  `get_attribute` auto-waits for its
        # selector, so asking for three meta tags that are not present cost up
        # to three full timeouts - minutes of dead time on every fetch.
        try:
            found = self.page.evaluate(
                """names => names.map(n => {
                     const el = document.querySelector('meta[name="' + n + '"]');
                     return el && el.content || null;
                   }).find(v => v) || null""", list(PDF_META))
        except Exception:
            found = None
        if found:
            return urllib.parse.urljoin(self.page.url, found)
        try:
            hrefs = self.page.eval_on_selector_all(
                "a[href]",
                "els => els.map(e => [e.href, (e.innerText||'') + ' ' + "
                "(e.getAttribute('aria-label')||'') + ' ' + (e.title||'')])")
        except Exception:
            return None
        wanted = re.compile(r"\.pdf($|\?)|/pdf/|/pdf$|type=printable|"
                            r"article/.*/pdf|pdfdirect|getpdf|fulltext\.pdf", re.I)
        labelled = re.compile(r"\b(pdf|full text|download)\b", re.I)
        for href, label in hrefs or []:
            if wanted.search(href or "") or labelled.search(label or ""):
                if "supplement" in (href + label).lower():
                    continue
                return urllib.parse.urljoin(self.page.url, href)
        return None

    def navigate_pdf(self, url, referer=None):
        """Go to a PDF the way a person does, by navigating to it.

        This matters more than it looks.  `ctx.request.get` shares the cookie
        jar but is shaped like an XHR: no document `Sec-Fetch-Mode`, no referer
        chain, no user gesture.  Publishers reject exactly that while serving
        the identical URL to a navigation, so several hosts that answered the
        request API with 403 hand the file over here.

        Chrome then does one of two things: downloads the file, or renders it
        in the built-in viewer.  Both are handled.
        """
        self.policy.wait_for(url)
        human.pause(0.6, 0.5)                   # a pause before clicking through
        log("step", f"opening {url}")
        got = []

        def catch(download):
            got.append(download)

        self.page.on("download", catch)
        resp, aborted = None, False
        try:
            resp = self.page.goto(url, referer=referer or self.page.url,
                                  wait_until="commit")
        except Exception as exc:
            # A navigation that turns into a download aborts; that is success,
            # and it is the only case worth waiting on a download event for.
            aborted = "ERR_ABORTED" in str(exc)
            if not aborted:
                self.page.remove_listener("download", catch)
                return None, f"navigation failed: {exc}"
        try:
            # An inline PDF is already here; only an aborted navigation needs
            # time for the download to register.
            deadline = time.time() + (12 if aborted else 1.5)
            while not got and time.time() < deadline:
                self.page.wait_for_timeout(250)
            if got:
                path = got[0].path()
                data = b""
                if path:
                    with open(path, "rb") as fh:
                        data = fh.read()
                if data[:5] == b"%PDF-":
                    log("ok", f"{len(data) / 1024:.0f} kB PDF downloaded")
                    return data, "application/pdf"
                return None, "the download was not a PDF"
            if resp is None:
                return None, "aborted with no download" if aborted else "no response"
            try:
                data = resp.body()
            except Exception as exc:
                return None, f"could not read the body: {exc}"
            if data[:5] == b"%PDF-":
                log("ok", f"{len(data) / 1024:.0f} kB PDF rendered inline")
                return data, "application/pdf"
            # Say what it actually was.  Reporting the page classification
            # alone produced the baffling log line "-> ok" for a failure.
            state = classify_page(data.decode("utf-8", "replace"), resp.status)
            return None, (f"not a PDF ({state})" if state != "ok"
                          else "not a PDF (the host served a page instead)")
        finally:
            self.page.remove_listener("download", catch)

    def fetch_bytes(self, url, referer=None):
        """Pull a file through the browser session, so cookies and the cleared
        challenge both apply.  Returns (bytes, content_type) or (None, reason).
        """
        self.policy.wait_for(url)
        human.pause(0.5, 0.5)
        try:
            resp = self.ctx.request.get(
                url,
                headers={"Referer": referer or self.page.url,
                         "Accept": "application/pdf,text/html;q=0.9,*/*;q=0.8"},
                timeout=self.policy.http_timeout * 1000,
            )
        except Exception as exc:
            return None, f"request failed: {exc}"
        ctype = (resp.headers.get("content-type") or "").lower()
        if resp.status >= 400:
            return None, f"HTTP {resp.status}"
        data = resp.body()
        if data[:5] == b"%PDF-" or "pdf" in ctype:
            return data, "application/pdf"
        state = classify_page(data.decode("utf-8", "replace"), resp.status)
        if state != "ok":
            return None, state
        return data, ctype or "text/html"

    def html(self):
        return self._body()


def institutional_login(policy: Policy, url=None):
    """Open a window so you can sign in; the profile keeps the session.

    Run this once for a publisher or for your library's proxy.  Afterwards the
    normal fetch path inherits the entitlement your institution pays for, which
    is both the legitimate route to subscription content and, usually, the one
    that stops the bot challenges.
    """
    with Session(policy) as sess:
        target = url or "https://www.google.com/"
        sess.visit(target)
        log("warn", "Sign in in the window that opened. Press Enter here when done.")
        try:
            input()
        except EOFError:
            log("warn", "no console to wait on; holding for 120s instead")
            time.sleep(120)
        log("ok", f"session stored in {policy.profile_dir}")
