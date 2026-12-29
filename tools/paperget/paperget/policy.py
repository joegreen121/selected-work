"""Configuration, rate limiting, logging, and the limits this tool keeps.

What the tool is for: fetching papers you are entitled to read — open access,
free-to-read, or licensed to your institution — in cases where an automated
request is turned away even though a person at the same desk, on the same
network, with the same subscription, is let in.

What it will not do, by construction rather than by good intentions:

* No pirate mirrors.  The hosts in DENY_HOSTS are refused outright.
* No paywall circumvention.  When a page says a payment or a subscription is
  required and the browser session has no entitlement, the attempt stops and
  reports that; it does not go looking for another way in.
* No CAPTCHA solving.  A challenge is handed to you, in a visible window, to
  answer yourself.  A tool that answers "are you human" on your behalf is
  lying; a tool that asks you to is just a slow browser.
* No bulk harvesting.  One request at a time, a minimum gap per host, and a
  daily ceiling.  The traffic this generates is slower than a person browsing.
"""

from __future__ import annotations

import json
import os
import random
import sys
import threading
import time
import urllib.parse
from dataclasses import dataclass, field, asdict
from datetime import date

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(ROOT, "config.json")
LOG_DIR = os.path.join(ROOT, "logs")
LIBRARY = os.path.join(ROOT, "library")

# Pirate mirrors.  Out of scope; the tool stops rather than resolve one.
DENY_HOSTS = (
    "sci-hub", "scihub", "libgen", "library.lol", "b-ok", "zlibrary",
    "z-lib", "annas-archive", "booksc", "1lib", "nexusstc",
)

# Phrases that mean "you are not entitled to this", as opposed to
# "we think you are a robot".  The two need opposite responses.
PAYWALL_MARKERS = (
    "purchase this article", "buy this article", "rent this article",
    "add to cart", "subscribe to access", "subscription required",
    "get access to the full version", "purchase pdf", "price includes vat",
    "institutional access required", "sign in to read the full",
    "you are not entitled", "no access to this content",
    "choose an option to locate", "32-day access", "article purchase",
    "/action/showlogin", "usd 0.00", "start your free trial",
)

# Phrases that mean the request was classified as automated.  A real browser
# session, driven at human speed, is the answer to these.
CHALLENGE_MARKERS = (
    "just a moment", "checking your browser", "enable javascript and cookies",
    "verify you are human", "cf-browser-verification", "cf_chl_opt",
    "attention required! | cloudflare", "ddos protection by", "__cf_chl",
    "please complete the security check", "unusual traffic from your",
    "are you a robot", "incapsula incident", "_incapsula_resource",
    "radware", "perimeterx", "px-captcha", "access denied: your ip",
    "request unsuccessful. incapsula", "pardon our interruption",
    "as you were browsing, something about your browser",
    # NCBI interposes this gateway instead of serving the file directly.
    "preparing to download", "preparing your download",
)


@dataclass
class Policy:
    contact_email: str = ""
    # Minimum seconds between requests to one host, before jitter.  Slower
    # than a person clicking, deliberately.
    host_gap: float = 6.0
    api_host_gap: float = 1.1
    jitter: float = 0.45
    api_timeout: float = 30.0
    http_timeout: float = 60.0
    daily_cap: int = 120
    # Browser
    browser_channel: str = "chrome"        # use the real installed Chrome
    headless: bool = False                 # a visible window is the honest mode
    profile_dir: str = ""                  # persistent, so logins survive
    use_own_chrome_profile: bool = False   # see README before enabling
    viewport: list = field(default_factory=lambda: [1440, 900])
    page_timeout: float = 45.0
    challenge_wait: float = 150.0          # how long to let you answer a prompt
    attended: bool = True                  # false: never wait on a person
    # Behaviour
    read_pages: bool = True                # scroll and dwell like a reader
    skim: bool = True                      # glance, as someone after the PDF
    max_read_seconds: float = 22.0         # ceiling on any one page pass
    deny_hosts: list = field(default_factory=lambda: list(DENY_HOSTS))

    _api_hosts = ("api.crossref.org", "api.unpaywall.org", "api.openalex.org",
                  "www.ebi.ac.uk", "api.semanticscholar.org",
                  "export.arxiv.org", "api.biorxiv.org")

    def __post_init__(self):
        self._last = {}
        self._lock = threading.Lock()
        if not self.profile_dir:
            self.profile_dir = os.path.join(ROOT, "browser-profile")

    # ---------------------------------------------------------------- limits
    def check_host(self, url):
        """Raise if the host is one this tool refuses to touch."""
        host = urllib.parse.urlparse(url).netloc.lower()
        for bad in self.deny_hosts:
            if bad in host:
                raise Refused(
                    f"{host} is a pirate mirror; paperget does not use these. "
                    "Try the open-access copy, an author's preprint, your "
                    "library's interlibrary loan, or emailing the author."
                )
        return host

    def wait_for(self, url):
        """Block until this host may be contacted again."""
        host = self.check_host(url)
        gap = self.api_host_gap if host in self._api_hosts else self.host_gap
        gap *= random.uniform(1.0, 1.0 + self.jitter)
        with self._lock:
            last = self._last.get(host, 0.0)
            delay = gap - (time.time() - last)
            if delay > 0:
                time.sleep(delay)
            self._last[host] = time.time()

    def spend(self, n=1):
        """Count a fetch against the daily ceiling; raise when it is reached."""
        path = os.path.join(LOG_DIR, "usage.json")
        today = date.today().isoformat()
        os.makedirs(LOG_DIR, exist_ok=True)
        try:
            with open(path, encoding="utf-8") as fh:
                data = json.load(fh)
        except (OSError, ValueError):
            data = {}
        used = data.get(today, 0)
        if used + n > self.daily_cap:
            raise Refused(
                f"daily cap reached ({used}/{self.daily_cap} fetches today). "
                "Raise daily_cap in config.json if you genuinely need more, "
                "but consider a bulk source instead: the PMC open-access "
                "package, an arXiv or OpenAlex snapshot, or Crossref's "
                "metadata dump are built for volume."
            )
        data[today] = used + n
        for key in list(data):
            if key < today:                      # keep the file small
                data.pop(key)
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=1)
        return used + n

    # ---------------------------------------------------------------- config
    @classmethod
    def load(cls, overrides=None):
        raw = {}
        if os.path.exists(CONFIG_PATH):
            try:
                with open(CONFIG_PATH, encoding="utf-8") as fh:
                    raw = json.load(fh)
            except ValueError as exc:
                log("warn", f"config.json is not valid JSON ({exc}); using defaults")
        raw.update({k: v for k, v in (overrides or {}).items() if v is not None})
        fields = {f for f in cls.__dataclass_fields__}
        return cls(**{k: v for k, v in raw.items() if k in fields})

    def save(self):
        with open(CONFIG_PATH, "w", encoding="utf-8") as fh:
            json.dump(asdict(self), fh, indent=2)


class Refused(Exception):
    """A limit this tool keeps on purpose, not a failure to try hard enough."""


# --------------------------------------------------------------------------- #
#  page classification
# --------------------------------------------------------------------------- #

def classify_page(text, status=200):
    """Return "ok" | "challenge" | "paywall" for a fetched page body.

    Order matters: a challenge page sometimes carries a publisher's boilerplate
    footer mentioning subscriptions, so challenges are tested first.
    """
    low = (text or "")[:60000].lower()
    if status in (403, 429, 503) and not low:
        return "challenge"
    if any(m in low for m in CHALLENGE_MARKERS):
        return "challenge"
    if any(m in low for m in PAYWALL_MARKERS):
        return "paywall"
    if status in (401, 402):
        return "paywall"
    if status in (403, 429, 503):
        return "challenge"
    return "ok"


# --------------------------------------------------------------------------- #
#  logging
# --------------------------------------------------------------------------- #

# ASCII only: the Windows console is cp1252 by default and mangles the rest.
_LEVEL_STYLE = {"info": ".", "warn": "!", "ok": "+", "err": "x", "step": ">"}
_quiet = False


def set_quiet(flag):
    global _quiet
    _quiet = flag


def log(level, message):
    stamp = time.strftime("%H:%M:%S")
    line = f"[{stamp}] {_LEVEL_STYLE.get(level, '.')} {message}"
    if not (_quiet and level in ("info", "step")):
        try:
            print(line, file=sys.stderr, flush=True)
        except UnicodeEncodeError:        # a title with characters cp1252 lacks
            enc = sys.stderr.encoding or "ascii"
            print(line.encode(enc, "replace").decode(enc),
                  file=sys.stderr, flush=True)
    try:
        os.makedirs(LOG_DIR, exist_ok=True)
        with open(os.path.join(LOG_DIR, f"{date.today().isoformat()}.log"),
                  "a", encoding="utf-8") as fh:
            fh.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {level:5} {message}\n")
    except OSError:
        pass
