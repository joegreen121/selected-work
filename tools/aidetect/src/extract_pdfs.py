"""Extract prose paragraphs from a folder of PDFs, keeping only pre-cutoff papers.

Usage:
  python extract_pdfs.py <pdf_dir> <out_dir> [--max-year 2019] [--limit N]

Calls pdftotext (poppler) which is on PATH in this environment.
A paper is kept only if a plausible publication year <= max-year is found in
the first 3000 characters. Output: one .txt per paper, prose paragraphs only.
"""
import os
import re
import subprocess
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


PDFTOTEXT = "pdftotext"

# Lines that are not prose: references, figure captions, headers, tables.
JUNK_PAT = re.compile(
    r"^(fig(ure)?\.?\s*\d|table\s*\d|supplementary|references|acknowledg|"
    r"downloaded from|this article|copyright|©|doi:|http|www\.|"
    r"vol\.?\s*\d|issue\s*\d|pp\.?\s*\d|issn|isbn)",
    re.I,
)


def pdf_text(path):
    try:
        res = subprocess.run(
            [PDFTOTEXT, "-q", "-enc", "UTF-8", path, "-"],
            capture_output=True, timeout=180,
        )
        return res.stdout.decode("utf-8", "replace")
    except Exception as exc:  # noqa: BLE001
        sys.stderr.write("fail {}: {}\n".format(path, exc))
        return ""


def find_year(text):
    years = [int(y) for y in re.findall(r"\b(19[89]\d|20[0-2]\d)\b", text[:3000])]
    if not years:
        return None
    return max(years)


def join_wrapped(raw):
    """Re-join hard-wrapped PDF lines into paragraphs."""
    raw = raw.replace("\r", "")
    # de-hyphenate across line breaks
    raw = re.sub(r"(\w)-\n(\w)", r"\1\2", raw)
    blocks = re.split(r"\n\s*\n", raw)
    paras = []
    for block in blocks:
        lines = [ln.strip() for ln in block.split("\n") if ln.strip()]
        if not lines:
            continue
        lines = [ln for ln in lines if not JUNK_PAT.match(ln)]
        if not lines:
            continue
        para = " ".join(lines)
        para = re.sub(r"\s+", " ", para).strip()
        paras.append(para)
    return paras


def prose_only(paras):
    keep = []
    for p in paras:
        if len(p) < 200:
            continue
        letters = sum(ch.isalpha() for ch in p)
        if letters / max(len(p), 1) < 0.72:
            continue
        digits = sum(ch.isdigit() for ch in p)
        if digits / max(len(p), 1) > 0.05:
            continue
        if p.count(";") > 8:  # reference list run together
            continue
        words = p.split()
        if len(words) < 40:
            continue
        # must look like sentences
        if p.count(". ") + p.count(".") < 2:
            continue
        keep.append(p)
    return keep


def main():
    pdf_dir, out_dir = sys.argv[1], sys.argv[2]
    max_year = 2019
    limit = 10 ** 6
    if "--max-year" in sys.argv:
        max_year = int(sys.argv[sys.argv.index("--max-year") + 1])
    if "--limit" in sys.argv:
        limit = int(sys.argv[sys.argv.index("--limit") + 1])
    os.makedirs(out_dir, exist_ok=True)
    kept = 0
    for name in sorted(os.listdir(pdf_dir)):
        if not name.lower().endswith(".pdf"):
            continue
        if kept >= limit:
            break
        path = os.path.join(pdf_dir, name)
        txt = pdf_text(path)
        if len(txt) < 4000:
            print("SKIP (short/no text): {}".format(name))
            continue
        year = find_year(txt)
        if year is None or year > max_year:
            print("SKIP (year={}): {}".format(year, name))
            continue
        paras = prose_only(join_wrapped(txt))
        words = sum(len(p.split()) for p in paras)
        if words < 600:
            print("SKIP (little prose, {} words): {}".format(words, name))
            continue
        slug = re.sub(r"[^A-Za-z0-9]+", "_", os.path.splitext(name)[0])[:60].strip("_")
        out = os.path.join(out_dir, "{}_{}.txt".format(year, slug))
        with open(out, "w", encoding="utf-8") as fh:
            fh.write("\n".join(paras) + "\n")
        kept += 1
        print("KEEP year={} words={} {}".format(year, words, name))
    print("kept {} papers".format(kept))


if __name__ == "__main__":
    main()
