"""Harvest assistant prose from Claude Code transcripts (.jsonl) as labelled AI text.

Usage: python extract_transcripts.py <projects_dir> <out_file> [--max-per-file N]

Keeps only natural-language text blocks written by the assistant: tool calls,
tool results, code fences, file paths and thinking blocks are dropped.
Transcripts are large, so each file is streamed line by line.
"""
import json
import os
import re
import sys

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

CODEISH = re.compile(
    r"^(\s{4,}|\t|[{}\[\]<>#$]|def |class |import |from \w+ import|"
    r"\d+\s*\||[A-Za-z]:\\|/[a-z]+/|npm |pip |git |cd )"
)


def strip_noise(text):
    # drop fenced code
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"`[^`]{0,200}`", " ", text)
    # drop markdown links' urls but keep label
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    return text


def prose_lines(text):
    out = []
    for raw in text.split("\n"):
        line = raw.rstrip()
        if not line.strip():
            continue
        if CODEISH.match(line):
            continue
        # strip list bullets / heading marks but remember them
        clean = re.sub(r"^\s*([-*+]|\d+[.)])\s+", "", line)
        clean = re.sub(r"^#+\s*", "", clean)
        if len(clean.split()) < 4:
            continue
        letters = sum(ch.isalpha() for ch in clean)
        if letters / max(len(clean), 1) < 0.6:
            continue
        out.append(clean.strip())
    return out


def main():
    src, dst = sys.argv[1], sys.argv[2]
    max_per = 400
    if "--max-per-file" in sys.argv:
        max_per = int(sys.argv[sys.argv.index("--max-per-file") + 1])
    files = []
    for root, _dirs, names in os.walk(src):
        for n in names:
            if n.endswith(".jsonl"):
                files.append(os.path.join(root, n))
    files.sort()
    kept_total = 0
    with open(dst, "w", encoding="utf-8") as out:
        for path in files:
            kept = 0
            try:
                fh = open(path, "r", encoding="utf-8", errors="replace")
            except OSError:
                continue
            with fh:
                for line in fh:
                    if kept >= max_per:
                        break
                    if '"assistant"' not in line:
                        continue
                    try:
                        rec = json.loads(line)
                    except Exception:  # noqa: BLE001
                        continue
                    if rec.get("type") != "assistant":
                        continue
                    msg = rec.get("message") or {}
                    content = msg.get("content")
                    if not isinstance(content, list):
                        continue
                    for block in content:
                        if not isinstance(block, dict):
                            continue
                        if block.get("type") != "text":
                            continue
                        txt = block.get("text") or ""
                        if len(txt) < 120:
                            continue
                        for ln in prose_lines(strip_noise(txt)):
                            out.write(ln + "\n")
                            kept += 1
                            if kept >= max_per:
                                break
            kept_total += kept
            if kept:
                print("{:5d} lines  {}".format(kept, os.path.basename(path)))
    print("total prose lines: {}".format(kept_total))


if __name__ == "__main__":
    main()
