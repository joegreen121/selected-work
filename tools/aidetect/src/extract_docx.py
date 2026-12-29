"""Extract plain text from a .docx file, one paragraph per line.

Usage: python extract_docx.py <in.docx> <out.txt>
No third-party dependencies: a .docx is a zip holding word/document.xml.
"""
import re
import sys
import zipfile


def docx_text(path):
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if n == "word/document.xml"]
        if not names:
            return ""
        xml = z.read("word/document.xml").decode("utf-8", "replace")
    # paragraph boundaries
    xml = re.sub(r"</w:p>", "\n", xml)
    # tabs and breaks inside runs
    xml = re.sub(r"<w:tab[^>]*/>", " ", xml)
    xml = re.sub(r"<w:br[^>]*/>", "\n", xml)
    # keep only text nodes
    out_lines = []
    for raw_par in xml.split("\n"):
        texts = re.findall(r"<w:t(?:\s[^>]*)?>(.*?)</w:t>", raw_par, flags=re.S)
        if not texts:
            continue
        line = "".join(texts)
        line = line.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
        line = line.replace("&quot;", '"').replace("&apos;", "'")
        line = re.sub(r"[ \t]+", " ", line).strip()
        if line:
            out_lines.append(line)
    return "\n".join(out_lines)


def main():
    src, dst = sys.argv[1], sys.argv[2]
    text = docx_text(src)
    with open(dst, "w", encoding="utf-8") as fh:
        fh.write(text + "\n")
    print("{} -> {} ({} chars, {} paragraphs)".format(
        src, dst, len(text), text.count("\n") + 1))


if __name__ == "__main__":
    main()
