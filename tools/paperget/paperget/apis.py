"""Metadata and open-access location discovery.

Before touching a browser, ask the services that exist precisely so that
machines do not have to scrape: Crossref for metadata, Unpaywall and OpenAlex
for legal full-text locations, Europe PMC for the PubMed Central open-access
subset, arXiv and bioRxiv for preprints.  These answer most requests outright,
politely, and in a form that needs no parsing of a publisher's page.
"""

from __future__ import annotations

import json
import re
import time
import urllib.parse
from dataclasses import dataclass, field, asdict

import httpx

from .policy import Policy, Refused, log

CROSSREF = "https://api.crossref.org/works"
UNPAYWALL = "https://api.unpaywall.org/v2"
OPENALEX = "https://api.openalex.org/works"
EUROPEPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest"
SEMANTIC = "https://api.semanticscholar.org/graph/v1/paper"
ARXIV = "http://export.arxiv.org/api/query"
BIORXIV = "https://api.biorxiv.org/details"

DOI_RE = re.compile(r"\b(10\.\d{4,9}/[-._;()/:a-z0-9]+)\b", re.I)
ARXIV_RE = re.compile(r"\b(?:arxiv[:/ ]?)?(\d{4}\.\d{4,5})(v\d+)?\b", re.I)
PMID_RE = re.compile(r"^(?:pmid[:/ ]?)?(\d{7,8})$", re.I)
PMCID_RE = re.compile(r"\b(PMC\d{6,9})\b", re.I)


@dataclass
class Location:
    """One place the full text might legitimately be had."""
    url: str
    kind: str                 # "pdf" | "xml" | "html"
    source: str               # which service suggested it
    repository: str = ""
    version: str = ""         # "publishedVersion", "acceptedVersion", ...

    def score(self):
        """Prefer machine-friendly, publisher-sanctioned, final versions."""
        s = 0
        s += {"xml": 30, "pdf": 25, "html": 5}.get(self.kind, 0)
        s += {"europepmc": 20, "arxiv": 18, "unpaywall": 12,
              "openalex": 10, "biorxiv": 14, "semanticscholar": 8}.get(self.source, 0)
        if self.version == "publishedVersion":
            s += 8
        host = urllib.parse.urlparse(self.url).netloc.lower()
        # Repositories and preprint servers serve robots without complaint;
        # publisher front doors are the ones that need a real browser.
        if any(h in host for h in ("ebi.ac.uk", "arxiv.org", "biorxiv.org",
                                   "medrxiv.org", "osti.gov", "hal.science",
                                   "zenodo.org", "ssrn.com")):
            s += 15
        # NCBI's web pages now challenge automated clients, so they are a poor
        # first choice even though the content behind them is open. Europe PMC
        # serves the same PMC article as clean XML and is preferred.
        if "ncbi.nlm.nih.gov" in host:
            s -= 12
        if host == "pmc.ncbi.nlm.nih.gov":
            s += 10            # the current host, and it carries the PDF link
        # Crossref advertises these, but they need a subscriber API key and
        # return an empty document without one.
        if "api.elsevier.com" in host or "api.wiley.com" in host:
            s -= 40
        return s


@dataclass
class Paper:
    query: str = ""
    doi: str = ""
    title: str = ""
    authors: list = field(default_factory=list)
    year: str = ""
    journal: str = ""
    pmid: str = ""
    pmcid: str = ""
    arxiv: str = ""
    is_oa: bool = False
    oa_status: str = ""
    landing: str = ""
    locations: list = field(default_factory=list)
    notes: list = field(default_factory=list)

    def ranked(self):
        return sorted(self.locations, key=lambda loc: -loc.score())

    def slug(self):
        who = (self.authors[0].split()[-1].lower() if self.authors else "anon")
        who = re.sub(r"[^a-z0-9]", "", who) or "anon"
        head = re.sub(r"[^a-z0-9]+", "-", (self.title or "untitled").lower())[:60].strip("-")
        return f"{who}{self.year or '0000'}-{head}"

    def to_dict(self):
        d = asdict(self)
        d["locations"] = [asdict(loc) for loc in self.locations]
        return d


class Client:
    """Shared HTTP client for the metadata services.

    Every service here asks to be identified; sending a real contact address is
    the condition for using their fast pools, so the tool does it by default.
    """

    def __init__(self, policy: Policy):
        self.policy = policy
        ua = (f"paperget/1.0 (+local research tool; mailto:{policy.contact_email}) "
              f"httpx/{httpx.__version__}")
        self.http = httpx.Client(
            follow_redirects=True,
            timeout=policy.api_timeout,
            headers={"User-Agent": ua, "Accept": "*/*"},
        )

    def close(self):
        self.http.close()

    def get(self, url, tries=3, **kw):
        self.policy.wait_for(url)
        for attempt in range(tries):
            try:
                r = self.http.get(url, **kw)
            except httpx.HTTPError as exc:
                log("warn", f"{url} -> {exc.__class__.__name__}: {exc}")
                time.sleep(1.5 * (attempt + 1))
                continue
            if r.status_code == 429 or r.status_code >= 500:
                if attempt == tries - 1:
                    log("warn", f"{url} -> HTTP {r.status_code}, giving up")
                    return None
                wait = float(r.headers.get("Retry-After", 2 * (attempt + 1)))
                log("warn", f"{url} -> HTTP {r.status_code}, waiting {wait:.0f}s")
                time.sleep(min(wait, 30))
                continue
            return r
        return None

    def json(self, url, tries=3, **kw):
        r = self.get(url, tries=tries, **kw)
        if r is None or r.status_code >= 400:
            return None
        try:
            return r.json()
        except (json.JSONDecodeError, ValueError):
            return None


# --------------------------------------------------------------------------- #
#  identifier parsing
# --------------------------------------------------------------------------- #

def classify(query):
    """Work out what the user handed us: (kind, value)."""
    q = query.strip().strip("<>").rstrip(".")
    if m := PMCID_RE.search(q):
        return "pmcid", m.group(1).upper()
    if m := DOI_RE.search(urllib.parse.unquote(q)):
        return "doi", m.group(1).rstrip(").,;")
    if m := PMID_RE.match(q):
        return "pmid", m.group(1)
    if "arxiv.org" in q.lower() or re.match(r"^(arxiv[:/ ])", q, re.I):
        if m := ARXIV_RE.search(q):
            return "arxiv", m.group(1)
    if q.lower().startswith(("http://", "https://", "www.")):
        return "url", q if "://" in q else "https://" + q
    return "title", q


# --------------------------------------------------------------------------- #
#  per-service lookups
# --------------------------------------------------------------------------- #

def norm_pmcid(value):
    """Europe PMC and NCBI want "PMC1234567"; the services are inconsistent.

    OpenAlex gives the bare digits, Semantic Scholar sometimes does too, and a
    URL-shaped id has to be reduced to its last path segment first.
    """
    v = str(value or "").rsplit("/", 1)[-1].strip().upper()
    if not v:
        return ""
    if v.startswith("PMC"):
        v = v[3:]
    return f"PMC{v}" if v.isdigit() else ""


def _people(items):
    out = []
    for a in items or []:
        name = " ".join(x for x in (a.get("given"), a.get("family")) if x)
        if name:
            out.append(name)
    return out


def crossref_by_doi(c: Client, doi, paper: Paper):
    data = c.json(f"{CROSSREF}/{urllib.parse.quote(doi, safe='')}")
    if not data or "message" not in data:
        return
    m = data["message"]
    paper.doi = (m.get("DOI") or doi).lower()
    paper.title = (m.get("title") or [paper.title or ""])[0]
    paper.authors = _people(m.get("author")) or paper.authors
    paper.journal = (m.get("container-title") or [""])[0] or paper.journal
    for key in ("published-print", "published-online", "issued", "created"):
        parts = (m.get(key) or {}).get("date-parts") or []
        if parts and parts[0] and parts[0][0]:
            paper.year = str(parts[0][0])
            break
    paper.landing = paper.landing or m.get("URL", "")
    for link in m.get("link") or []:
        url = link.get("URL")
        ctype = (link.get("content-type") or "").lower()
        if url and "pdf" in ctype:
            paper.locations.append(Location(url, "pdf", "crossref",
                                            version="publishedVersion"))
        elif url and "xml" in ctype:
            paper.locations.append(Location(url, "xml", "crossref"))


def crossref_by_title(c: Client, title, paper: Paper):
    data = c.json(CROSSREF, params={"query.bibliographic": title, "rows": 5,
                                    "select": "DOI,title,author,issued,container-title,URL"})
    items = ((data or {}).get("message") or {}).get("items") or []
    if not items:
        return
    want = re.sub(r"\W+", " ", title.lower()).strip()
    best, best_overlap = None, 0.0
    for it in items:
        got = re.sub(r"\W+", " ", (it.get("title") or [""])[0].lower()).strip()
        if not got:
            continue
        a, b = set(want.split()), set(got.split())
        overlap = len(a & b) / max(len(a | b), 1)
        if overlap > best_overlap:
            best, best_overlap = it, overlap
    if best is None or best_overlap < 0.45:
        paper.notes.append(f"no confident title match (best overlap {best_overlap:.2f})")
        return
    if best_overlap < 0.75:
        paper.notes.append(f"title matched loosely (overlap {best_overlap:.2f}) - verify")
    crossref_by_doi(c, best["DOI"], paper)


def unpaywall(c: Client, paper: Paper):
    if not paper.doi:
        return
    data = c.json(f"{UNPAYWALL}/{urllib.parse.quote(paper.doi, safe='')}",
                  params={"email": c.policy.contact_email})
    if not data:
        return
    paper.is_oa = bool(data.get("is_oa")) or paper.is_oa
    paper.oa_status = data.get("oa_status") or paper.oa_status
    paper.title = paper.title or data.get("title") or ""
    paper.journal = paper.journal or data.get("journal_name") or ""
    for loc in data.get("oa_locations") or []:
        ver = loc.get("version") or ""
        repo = loc.get("repository_institution") or ""
        if loc.get("url_for_pdf"):
            paper.locations.append(Location(loc["url_for_pdf"], "pdf", "unpaywall", repo, ver))
        if loc.get("url_for_landing_page"):
            paper.locations.append(Location(loc["url_for_landing_page"], "html",
                                            "unpaywall", repo, ver))


def openalex(c: Client, paper: Paper):
    url = (f"{OPENALEX}/doi:{urllib.parse.quote(paper.doi, safe='')}" if paper.doi
           else None)
    if url is None:
        return
    data = c.json(url, params={"mailto": c.policy.contact_email})
    if not data:
        return
    paper.is_oa = bool((data.get("open_access") or {}).get("is_oa")) or paper.is_oa
    paper.oa_status = paper.oa_status or (data.get("open_access") or {}).get("oa_status", "")
    for ident, val in (data.get("ids") or {}).items():
        if ident == "pmid" and val:
            paper.pmid = paper.pmid or str(val).rsplit("/", 1)[-1]
        if ident == "pmcid" and val:
            paper.pmcid = paper.pmcid or norm_pmcid(val)
    for loc in data.get("locations") or []:
        if loc.get("pdf_url"):
            paper.locations.append(Location(loc["pdf_url"], "pdf", "openalex",
                                            (loc.get("source") or {}).get("display_name", ""),
                                            loc.get("version") or ""))
        landing = loc.get("landing_page_url")
        if landing and loc.get("is_oa"):
            paper.locations.append(Location(landing, "html", "openalex"))


def europepmc(c: Client, paper: Paper):
    """Resolve a PMCID and, if the paper is in the OA subset, its full-text XML.

    The OA subset is explicitly licensed for reuse and served as clean JATS
    XML, which is the single best outcome for any of this.
    """
    if paper.doi:
        q = f'DOI:"{paper.doi}"'
    elif paper.pmid:
        q = f"EXT_ID:{paper.pmid} AND SRC:MED"
    elif paper.pmcid:
        q = f"PMCID:{paper.pmcid}"
    elif paper.title:
        q = f'TITLE:"{paper.title[:120]}"'
    else:
        return
    data = c.json(f"{EUROPEPMC}/search", params={"query": q, "format": "json",
                                                 "resultType": "core", "pageSize": 1})
    hits = ((data or {}).get("resultList") or {}).get("result") or []
    if not hits:
        return
    r = hits[0]
    paper.pmid = paper.pmid or r.get("pmid", "")
    paper.pmcid = paper.pmcid or norm_pmcid(r.get("pmcid", ""))
    paper.doi = paper.doi or (r.get("doi") or "").lower()
    paper.title = paper.title or (r.get("title") or "").strip().rstrip(".")
    if not paper.authors:
        # authorList when resultType=core, authorString otherwise
        people = [" ".join(x for x in (a.get("firstName"), a.get("lastName")) if x)
                  or a.get("fullName", "")
                  for a in ((r.get("authorList") or {}).get("author") or [])]
        paper.authors = [x for x in people if x]
        if not paper.authors and r.get("authorString"):
            paper.authors = [a.strip() for a in
                             r["authorString"].rstrip(".").split(",") if a.strip()]
    paper.journal = paper.journal or (r.get("journalInfo") or {}).get("journal", {}).get("title", "")
    paper.year = paper.year or str(r.get("pubYear") or "")
    if r.get("isOpenAccess") == "Y":
        paper.is_oa = True
    # inEPMC only means the full text is readable on their site.  The XML
    # endpoint serves the open-access subset and answers 500 for anything
    # else, so both flags have to be set before it is worth offering.
    if paper.pmcid and r.get("inEPMC") == "Y" and r.get("isOpenAccess") == "Y":
        paper.locations.append(Location(
            f"{EUROPEPMC}/{paper.pmcid}/fullTextXML", "xml", "europepmc", "Europe PMC"))
    if paper.pmcid and r.get("isOpenAccess") == "Y":
        paper.locations.append(Location(
            f"https://www.ncbi.nlm.nih.gov/pmc/articles/{paper.pmcid}/pdf/",
            "pdf", "europepmc", "PubMed Central", "publishedVersion"))
    for ft in ((r.get("fullTextUrlList") or {}).get("fullTextUrl") or []):
        url, style = ft.get("url"), (ft.get("documentStyle") or "").lower()
        if url and ft.get("availability") in ("Open access", "Free"):
            paper.locations.append(Location(url, "pdf" if style == "pdf" else "html",
                                            "europepmc", ft.get("site", "")))


def semanticscholar(c: Client, paper: Paper):
    key = (f"DOI:{paper.doi}" if paper.doi else
           f"PMID:{paper.pmid}" if paper.pmid else
           f"arXiv:{paper.arxiv}" if paper.arxiv else None)
    if not key:
        return
    data = c.json(f"{SEMANTIC}/{urllib.parse.quote(key, safe=':')}", tries=1,
                  params={"fields": "title,year,openAccessPdf,externalIds,venue"})
    if not data:
        return
    pdf = (data.get("openAccessPdf") or {}).get("url")
    if pdf:
        paper.locations.append(Location(pdf, "pdf", "semanticscholar"))
    ext = data.get("externalIds") or {}
    paper.arxiv = paper.arxiv or str(ext.get("ArXiv") or "")
    paper.pmcid = paper.pmcid or norm_pmcid(ext.get("PubMedCentral"))


def arxiv(c: Client, paper: Paper):
    if not paper.arxiv:
        return
    r = c.get(ARXIV, params={"id_list": paper.arxiv, "max_results": 1})
    if r is None or r.status_code >= 400:
        return
    body = r.text
    if m := re.search(r"<title>(.*?)</title>", body, re.S):
        paper.title = paper.title or " ".join(m.group(1).split())
    if m := re.search(r"<published>(\d{4})", body):
        paper.year = paper.year or m.group(1)
    paper.authors = paper.authors or [" ".join(n.split()) for n in
                                      re.findall(r"<name>(.*?)</name>", body, re.S)]
    paper.is_oa = True
    paper.journal = paper.journal or "arXiv"
    paper.locations.append(Location(f"https://arxiv.org/pdf/{paper.arxiv}", "pdf",
                                    "arxiv", "arXiv"))


def preprint_server(c: Client, paper: Paper):
    """bioRxiv / medRxiv, where a good deal of current biology lives."""
    if not paper.doi:
        return
    for server in ("biorxiv", "medrxiv"):
        data = c.json(f"{BIORXIV}/{server}/{paper.doi}")
        coll = (data or {}).get("collection") or []
        if not coll:
            continue
        rec = coll[-1]
        paper.title = paper.title or rec.get("title", "")
        paper.year = paper.year or str(rec.get("date", ""))[:4]
        paper.journal = paper.journal or server
        paper.is_oa = True
        paper.locations.append(Location(
            f"https://www.{server}.org/content/{paper.doi}v{rec.get('version', '1')}.full.pdf",
            "pdf", "biorxiv", server))
        return


# --------------------------------------------------------------------------- #
#  orchestration
# --------------------------------------------------------------------------- #

def resolve(c: Client, query):
    """Identify a paper and collect every legitimate full-text location."""
    kind, value = classify(query)
    paper = Paper(query=query)

    # A link to a pirate mirror still usually contains the DOI.  Rather than
    # just refusing, say plainly that the mirror is not used and go and find a
    # copy that is actually licensed for you to read.  The raw query is tested,
    # not `value`: a mirror URL containing a DOI classifies as "doi", so the
    # host never reaches the branch below otherwise.
    raw = urllib.parse.unquote(query.strip())
    host = urllib.parse.urlparse(raw if "://" in raw else "//" + raw).netloc.lower()
    if any(bad in host for bad in c.policy.deny_hosts):
        found = DOI_RE.search(raw)
        if not found:
            raise Refused(
                f"{host} is a pirate mirror and paperget does not use these, "
                "and there is no DOI in that link to look up instead. Pass the "
                "DOI, the PMID or the title.")
        log("warn", f"{host} is a pirate mirror; paperget does not use these.")
        log("warn", f"Looking for a legitimate copy of {found.group(1)} instead.")
        kind, value = "doi", found.group(1).rstrip(").,;")
        paper.notes.append(f"query named {host}; fetched a legitimate copy instead")

    log("info", f"resolving {kind}: {value}")

    if kind == "doi":
        paper.doi = value.lower()
    elif kind == "pmid":
        paper.pmid = value
    elif kind == "pmcid":
        paper.pmcid = norm_pmcid(value)
    elif kind == "arxiv":
        paper.arxiv = value
    elif kind == "url":
        paper.landing = value
        if m := DOI_RE.search(urllib.parse.unquote(value)):
            paper.doi = m.group(1).rstrip(").,;").lower()
        elif m := PMCID_RE.search(value):
            paper.pmcid = norm_pmcid(m.group(1))
        elif "arxiv.org" in value and (m := ARXIV_RE.search(value)):
            paper.arxiv = m.group(1)
    elif kind == "title":
        crossref_by_title(c, value, paper)

    # Europe PMC first: it can turn a PMID or a title into a DOI for the rest.
    if not paper.doi and (paper.pmid or paper.pmcid):
        europepmc(c, paper)
    if paper.doi and not (paper.title and paper.authors):
        crossref_by_doi(c, paper.doi, paper)
    if paper.arxiv:
        arxiv(c, paper)

    for step in (unpaywall, openalex, europepmc, semanticscholar, preprint_server):
        # Semantic Scholar throttles anonymous callers hard; it is a useful
        # backstop but not worth waiting on once a PDF is already in hand.
        if step is semanticscholar and any(l.kind in ("pdf", "xml")
                                           for l in paper.locations):
            continue
        try:
            step(c, paper)
        except Exception as exc:                      # one dead service must not
            log("warn", f"{step.__name__} failed: {exc}")   # sink the lookup

    if paper.pmcid:
        # The current canonical host. Unpaywall still advertises the legacy
        # www.ncbi.nlm.nih.gov path with the PMC prefix stripped, which ranks
        # last and sometimes 404s, yet this page is readable and is where the
        # PDF link lives for articles outside the OA subset.
        paper.locations.append(Location(
            f"https://pmc.ncbi.nlm.nih.gov/articles/{paper.pmcid}/",
            "html", "europepmc", "PubMed Central"))

    if paper.doi and not paper.landing:
        paper.landing = f"https://doi.org/{paper.doi}"

    # De-duplicate, keeping the best-scoring entry per URL.
    seen = {}
    for loc in paper.locations:
        u = loc.url.strip()
        if not u.lower().startswith("http"):
            continue
        if u not in seen or loc.score() > seen[u].score():
            seen[u] = loc
    paper.locations = list(seen.values())

    log("info", f"{paper.title[:70] or '(untitled)'} - "
                f"{len(paper.locations)} candidate location(s), oa={paper.is_oa}")
    return paper
