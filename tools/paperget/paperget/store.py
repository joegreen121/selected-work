"""The local library: one directory per paper, plus a searchable index."""

from __future__ import annotations

import hashlib
import json
import os
import re
import time

from .policy import LIBRARY, log

EXT = {"pdf": "pdf", "xml": "xml", "html": "html"}


def _safe(name):
    return re.sub(r"[^A-Za-z0-9._-]", "-", name)[:110].strip("-") or "paper"


def folder_for(paper):
    return os.path.join(LIBRARY, _safe(paper.slug()))


def existing(paper):
    """Return the directory already holding this paper, if any.

    Keyed on the DOI recorded in metadata rather than the folder name, so a
    second request by title or PMID finds the copy fetched by DOI.
    """
    want = (paper.doi or "").lower()
    direct = folder_for(paper)
    if os.path.isdir(direct) and os.path.exists(os.path.join(direct, "metadata.json")):
        return direct
    if not want or not os.path.isdir(LIBRARY):
        return None
    for name in os.listdir(LIBRARY):
        meta_path = os.path.join(LIBRARY, name, "metadata.json")
        try:
            with open(meta_path, encoding="utf-8") as fh:
                if (json.load(fh).get("doi") or "").lower() == want:
                    return os.path.dirname(meta_path)
        except (OSError, ValueError):
            continue
    return None


def save(paper, data, kind, text, text_meta, source_url, route):
    """Write the document, its text and its metadata; return the directory."""
    out = folder_for(paper)
    os.makedirs(out, exist_ok=True)
    record = paper.to_dict()
    record.update({
        "fetched": time.strftime("%Y-%m-%d %H:%M:%S"),
        "source_url": source_url,
        "route": route,
        "content_kind": kind,
        "bytes": len(data) if data else 0,
        "sha256": hashlib.sha256(data).hexdigest() if data else "",
        "text_chars": len(text or ""),
    })
    record.update(text_meta or {})

    if data:
        doc = os.path.join(out, f"paper.{EXT.get(kind, 'bin')}")
        with open(doc, "wb") as fh:
            fh.write(data)
        record["document"] = os.path.basename(doc)
    if text:
        with open(os.path.join(out, "fulltext.txt"), "w", encoding="utf-8") as fh:
            fh.write(text)
        record["text"] = "fulltext.txt"
    with open(os.path.join(out, "metadata.json"), "w", encoding="utf-8") as fh:
        json.dump(record, fh, indent=2, ensure_ascii=False)

    _index(record, out)
    log("ok", f"saved to library/{os.path.basename(out)}  "
              f"({record['bytes'] / 1024:.0f} kB, {record['text_chars']} chars of text)")
    return out


def _index(record, out):
    path = os.path.join(LIBRARY, "index.json")
    try:
        with open(path, encoding="utf-8") as fh:
            index = json.load(fh)
    except (OSError, ValueError):
        index = []
    entry = {
        "folder": os.path.basename(out),
        "doi": record.get("doi", ""),
        "title": record.get("title", ""),
        "year": record.get("year", ""),
        "journal": record.get("journal", ""),
        "route": record.get("route", ""),
        "fetched": record.get("fetched", ""),
        "text_chars": record.get("text_chars", 0),
    }
    index = [e for e in index if e.get("folder") != entry["folder"]]
    index.append(entry)
    index.sort(key=lambda e: e.get("fetched", ""), reverse=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(index, fh, indent=2, ensure_ascii=False)
