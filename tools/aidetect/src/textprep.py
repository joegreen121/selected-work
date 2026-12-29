"""Input hygiene: keep running prose, drop the furniture.

Title pages, author lists, headings, figure captions, reference lists and
table rows are not sentences. Scoring them produces noise flags and, worse,
pollutes the training corpus. Everything that reads text into this tool goes
through clean_text first.
"""
import re

NON_LATIN = re.compile(r"[֐-ࣿЀ-ӿ一-鿿]")
URLISH = re.compile(r"(https?://|www\.|@[\w.]+\.\w+|doi:)", re.I)
REF_LINE = re.compile(
    r"^\s*(\[\d{1,3}\]|\d{1,3}\.\s+[A-Z][a-z]+,?\s+[A-Z]\.)|"
    r"\b(?:et al\.?,?\s*(?:19|20)\d\d).*?[.;]\s*[A-Z][a-z]+\s+(?:J|Journal|Nature|Science|Cell)\b",
    re.I)
CAPTION = re.compile(r"^\s*(fig(?:ure)?\.?\s*\d|table\s*\d|scheme\s*\d|panel\s*[a-z]\b)", re.I)
HEADING_WORDS = re.compile(
    r"^\s*(abstract|introduction|results|discussion|methods|materials and methods|"
    r"conclusions?|references|bibliography|acknowledge?ments?|appendix|supplementary|"
    r"table of contents|list of (?:figures|tables|abbreviations)|declaration|"
    r"advisor|advisors|supervisor|by|submitted to|thesis for the degree|"
    r"master of science|doctor of philosophy|keywords?|funding|author contributions|"
    r"conflict of interest|data availability)\s*:?\s*$", re.I)
PAGE_NUM = re.compile(r"^\s*(?:page\s*)?[ivxlcdm\d]{1,6}\s*$", re.I)


def is_prose_line(line, min_words=6):
    s = line.strip()
    if not s:
        return False
    words = s.split()
    if len(words) < min_words:
        return False
    if PAGE_NUM.match(s) or CAPTION.match(s) or HEADING_WORDS.match(s):
        return False
    if URLISH.search(s):
        return False
    if REF_LINE.match(s):
        return False
    # bibliography entry: a year in brackets plus author initials or a leading
    # reference number, often with a volume/page range
    if re.search(r"\(\s*(?:19|20)\d\d[a-z]?\s*\)", s):
        initials = len(re.findall(r"\b[A-Z]\.", s))
        numbered = bool(re.match(r"^\s*\d{1,3}\s*[.)]", s))
        pages = bool(re.search(r"\b\d{1,4},\s?\d{1,4}\s?[–-]\s?\d{1,4}\b", s))
        if initials >= 2 or numbered or pages:
            return False
    if re.search(r"\bet al\.", s) and re.search(r"\b\d{1,4}\s?[–-]\s?\d{1,4}\b", s) \
            and len(words) < 40:
        return False
    # scripts other than Latin: title pages, Hebrew front matter
    non_latin = len(NON_LATIN.findall(s))
    if non_latin > 0.15 * len(s):
        return False
    letters = sum(c.isalpha() for c in s)
    if letters < 0.6 * len(s):
        return False
    digits = sum(c.isdigit() for c in s)
    if digits > 0.25 * len(s):
        return False
    # table-of-contents row: section number, title, then a page number
    if re.match(r"^\d+(?:\.\d+)?[a-z]?\s+\S", s) and re.search(r"\d\s*$", s):
        return False
    # a short line that never ends in sentence punctuation is a heading or a
    # fragment of a title page, not prose
    if len(words) <= 14 and not re.search(r"[.!?][\"'”’)\]]?\s*$", s):
        return False
    # must contain a lower-case word: all-caps blocks are headings
    if not any(w.islower() for w in words):
        return False
    return True


def clean_text(text, min_words=6, drop_repeats=True):
    """Return the prose lines of text, in order, with repeats removed."""
    out = []
    seen = {}
    for raw in text.replace("\r\n", "\n").replace("\r", "\n").split("\n"):
        line = re.sub(r"[ \t]+", " ", raw).strip()
        if not line:
            if out and out[-1] != "":
                out.append("")
            continue
        if not is_prose_line(line, min_words=min_words):
            continue
        if drop_repeats:
            key = line[:120].lower()
            seen[key] = seen.get(key, 0) + 1
            if seen[key] > 1:
                continue
        out.append(line)
    cleaned = "\n".join(out)
    cleaned = re.sub(r"\n{3,}", "\n\n", cleaned)
    return cleaned.strip()


def clean_stats(original, cleaned):
    ow = len(original.split())
    cw = len(cleaned.split())
    return {"words_in": ow, "words_kept": cw,
            "fraction_kept": (cw / ow) if ow else 0.0}


if __name__ == "__main__":
    import sys
    src = sys.argv[1]
    with open(src, encoding="utf-8", errors="replace") as fh:
        raw = fh.read()
    cleaned = clean_text(raw)
    st = clean_stats(raw, cleaned)
    print("{} -> kept {}/{} words ({:.0%})".format(
        src, st["words_kept"], st["words_in"], st["fraction_kept"]))
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w", encoding="utf-8") as fh:
            fh.write(cleaned + "\n")
        print("wrote", sys.argv[2])
