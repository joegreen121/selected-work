"""Extract prose paragraphs from a tree of markdown files written by an AI agent.

Usage: python extract_md.py <out_file> <dir> [<dir> ...] [--min-words 25]

Code fences, tables, YAML front matter, link URLs and one-line bullets are
dropped; what is left is running prose.
"""
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass


def md_prose(text, min_words=25):
    text = re.sub(r"^---\n.*?\n---\n", "", text, flags=re.S)       # front matter
    text = re.sub(r"```.*?```", "\n\n", text, flags=re.S)          # code fences
    text = re.sub(r"`[^`\n]{0,200}`", " ", text)                   # inline code
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)              # images
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)           # links
    out = []
    for block in re.split(r"\n\s*\n", text):
        lines = [ln.strip() for ln in block.split("\n") if ln.strip()]
        lines = [ln for ln in lines if not ln.startswith("|")]      # tables
        lines = [ln for ln in lines if not re.match(r"^[-=*_]{3,}$", ln)]
        lines = [re.sub(r"^#+\s*", "", ln) for ln in lines]
        if not lines:
            continue
        # keep bullets only if they are full sentences
        joined = []
        for ln in lines:
            stripped = re.sub(r"^\s*([-*+]|\d+[.)])\s+", "", ln)
            joined.append(stripped)
        para = " ".join(joined)
        para = re.sub(r"\s+", " ", para).strip()
        words = para.split()
        if len(words) < min_words:
            continue
        letters = sum(ch.isalpha() for ch in para)
        if letters / max(len(para), 1) < 0.65:
            continue
        digits = sum(ch.isdigit() for ch in para)
        if digits / max(len(para), 1) > 0.06:
            continue
        out.append(para)
    return out


def main():
    dst = sys.argv[1]
    dirs = [a for a in sys.argv[2:] if not a.startswith("--")]
    min_words = 25
    if "--min-words" in sys.argv:
        min_words = int(sys.argv[sys.argv.index("--min-words") + 1])
    seen = set()
    n_files = 0
    n_paras = 0
    with open(dst, "w", encoding="utf-8") as out:
        for d in dirs:
            for root, _dd, names in os.walk(d):
                if any(p in root for p in (".git", "node_modules", "__pycache__")):
                    continue
                for n in sorted(names):
                    if not n.endswith(".md"):
                        continue
                    path = os.path.join(root, n)
                    try:
                        with open(path, encoding="utf-8", errors="replace") as fh:
                            text = fh.read()
                    except OSError:
                        continue
                    paras = md_prose(text, min_words)
                    if not paras:
                        continue
                    n_files += 1
                    # keep file boundaries: pseudo-documents must be built from
                    # contiguous paragraphs of one file, never from a shuffle
                    out.write("@@FILE@@ {}\n".format(path.replace("\\", "/")))
                    for p in paras:
                        key = p[:120]
                        if key in seen:
                            continue
                        seen.add(key)
                        out.write(p + "\n")
                        n_paras += 1
    print("{}: {} paragraphs from {} files".format(dst, n_paras, n_files))


if __name__ == "__main__":
    main()
