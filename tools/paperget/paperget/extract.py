"""Turn whatever came back into text worth reading.

JATS XML from PubMed Central is structured and reliable, so it is handled
properly.  PDFs go through PyMuPDF.  HTML is reduced by dropping the furniture
and keeping the element that actually holds the article.
"""

from __future__ import annotations

import io
import re


def sniff(data, content_type=""):
    head = data[:512].lstrip()
    if head[:5] == b"%PDF-":
        return "pdf"
    if head[:5].lower() == b"<?xml" or b"<article" in head[:400].lower():
        return "xml"
    if b"<html" in head.lower() or "html" in (content_type or ""):
        return "html"
    if "pdf" in (content_type or ""):
        return "pdf"
    return "bin"


def pdf_to_text(data):
    try:
        import fitz                                  # PyMuPDF
    except ImportError:
        return "", {"pages": 0, "note": "PyMuPDF not installed"}
    try:
        doc = fitz.open(stream=io.BytesIO(data), filetype="pdf")
    except Exception as exc:
        return "", {"pages": 0, "note": f"unreadable PDF: {exc}"}
    chunks = []
    with doc:
        for i, page in enumerate(doc, 1):
            chunks.append(f"\n\n[page {i}]\n{page.get_text('text')}")
        meta = {"pages": doc.page_count,
                "pdf_title": (doc.metadata or {}).get("title", "")}
    text = _tidy("".join(chunks))
    # A scanned article yields almost nothing per page; say so rather than
    # hand back an empty file that looks like a successful fetch.
    if meta["pages"] and len(text) / meta["pages"] < 120:
        meta["note"] = "very little extractable text - probably a scan, needs OCR"
    return text, meta


def jats_to_text(data):
    """PubMed Central / Europe PMC full-text XML."""
    try:
        from lxml import etree
    except ImportError:
        return "", {"note": "lxml not installed"}
    try:
        root = etree.fromstring(data if isinstance(data, bytes) else data.encode())
    except Exception as exc:
        return "", {"note": f"unreadable XML: {exc}"}

    def flat(node):
        return _tidy(" ".join(node.itertext())) if node is not None else ""

    out, meta = [], {}
    title = root.find(".//article-title")
    if title is not None:
        meta["xml_title"] = flat(title)
        out.append(f"# {meta['xml_title']}\n")
    names = []
    for contrib in root.findall(".//contrib[@contrib-type='author']"):
        given = contrib.findtext(".//given-names", "")
        sur = contrib.findtext(".//surname", "")
        if sur:
            names.append(" ".join(x for x in (given, sur) if x))
    if names:
        meta["xml_authors"] = names
        out.append(", ".join(names) + "\n")
    abstract = root.find(".//abstract")
    if abstract is not None:
        out.append("## Abstract\n" + flat(abstract) + "\n")
    body = root.find(".//body")
    if body is not None:
        for sec in body.iter("sec"):
            head = sec.findtext("title", "")
            paras = [flat(p) for p in sec.findall("p")]
            paras = [p for p in paras if p]
            if head or paras:
                out.append(("## " + head + "\n" if head else "") + "\n\n".join(paras))
        if len(out) <= 3:                              # no <sec> structure
            out.append("\n\n".join(flat(p) for p in body.findall(".//p")))
    for ref_block in root.findall(".//ref-list"):
        refs = [flat(r) for r in ref_block.findall("ref")]
        if refs:
            out.append("## References\n" + "\n".join(f"- {r}" for r in refs if r))
            break
    return _tidy("\n\n".join(x for x in out if x)), meta


def html_to_text(data):
    try:
        from lxml import html as lhtml
    except ImportError:
        return _tidy(re.sub(r"<[^>]+>", " ", _decode(data))), {}
    try:
        tree = lhtml.fromstring(_decode(data))
    except Exception:
        return "", {}
    for bad in tree.xpath("//script|//style|//nav|//footer|//header|//noscript"
                          "|//*[@role='navigation']|//*[contains(@class,'cookie')]"
                          "|//*[contains(@class,'advert')]|//aside"):
        parent = bad.getparent()
        if parent is not None:
            parent.remove(bad)
    meta = {}
    if t := tree.xpath("//meta[@name='citation_title']/@content"):
        meta["html_title"] = t[0]
    elif t := tree.xpath("//title/text()"):
        meta["html_title"] = t[0].strip()
    # The article body, in decreasing order of how often each one is right.
    for xp in ("//*[@id='main-content']", "//article", "//*[@role='main']",
               "//main", "//*[contains(@class,'article-body')]",
               "//*[contains(@class,'fulltext')]", "//body"):
        if node := tree.xpath(xp):
            text = _tidy("\n".join(node[0].itertext()))
            if len(text) > 800 or xp == "//body":
                return text, meta
    return "", meta


def to_text(data, content_type=""):
    kind = sniff(data, content_type)
    if kind == "pdf":
        text, meta = pdf_to_text(data)
    elif kind == "xml":
        text, meta = jats_to_text(data)
    elif kind == "html":
        text, meta = html_to_text(data)
    else:
        return kind, "", {"note": "unrecognised content"}
    return kind, text, meta


def _decode(data):
    if isinstance(data, str):
        return data
    for enc in ("utf-8", "cp1252", "latin-1"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", "replace")


def _tidy(text):
    text = text.replace("\xad", "").replace(" ", " ")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" ?\n ?", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def looks_like_article(text, min_chars=1500):
    """Guard against saving a cookie banner and calling it a paper."""
    if len(text) < min_chars:
        return False, f"only {len(text)} characters of text"
    low = text.lower()
    if sum(w in low for w in ("abstract", "introduction", "method", "result",
                              "discussion", "reference", "conclusion", "fig")) < 2:
        return False, "no article-like structure in the text"
    return True, ""
