"""List the string literals in the firmware and app sources.

Usage: python tools/en/extract.py > tools/en/strings.tsv
Prints: count<TAB>files<TAB>literal (raw source text between the quotes).
Comments are skipped; b"..." and "..." are both included.
"""
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DIRS = ["src", "apps"]
SKIP = {"abi"}  # ABI crate is CRC-checked against the apps; leave it alone

LIT = re.compile(r'b?"((?:[^"\\\n]|\\.)*)"')


def strip_comments(text):
    out, i, n = [], 0, len(text)
    while i < n:
        if text.startswith("//", i):
            j = text.find("\n", i)
            i = n if j < 0 else j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            i = n if j < 0 else j + 2
        elif text[i] == '"' or (text[i] == "b" and text.startswith('b"', i)):
            m = LIT.match(text, i)
            if m:
                out.append(m.group(0))
                i = m.end()
            else:
                out.append(text[i])
                i += 1
        elif text[i] == "'" and i + 2 < n and text[i + 2] == "'":
            out.append(text[i:i + 3])  # char literal like '"'
            i += 3
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def main():
    seen = defaultdict(set)
    for d in DIRS:
        for f in (ROOT / d).rglob("*.rs"):
            if SKIP & set(f.relative_to(ROOT).parts):
                continue
            for m in LIT.finditer(strip_comments(f.read_text(encoding="utf-8"))):
                s = m.group(1)
                if re.search(r"[A-Za-zÄÖÜäöüß]{2}", s):
                    seen[s].add(str(f.relative_to(ROOT)).replace("\\", "/"))
    for s in sorted(seen):
        files = sorted(seen[s])
        sys.stdout.write(f"{len(files)}\t{','.join(files)}\t{s}\n")


if __name__ == "__main__":
    main()
