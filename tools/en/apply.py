"""Apply tools/en/strings_en.tsv to the firmware and app sources.

Replaces whole string literals only ("..." and b"..."), outside comments,
in src/ and apps/ (never abi/, whose source is CRC-checked by the apps).
Fails if any German entry is not found, so a new upstream release shows
what changed. Usage: python tools/en/apply.py [--check]
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).parent))
from extract import LIT, strip_comments  # noqa: E402


def load_map():
    pairs = {}
    for line in (Path(__file__).parent / "strings_en.tsv").read_text(encoding="utf-8").splitlines():
        if not line or line.startswith("#"):
            continue
        de, en = line.split("\t")
        if de in pairs:
            sys.exit(f"duplicate entry: {de!r}")
        pairs[de] = en
    return pairs


def literal_spans(text):
    """(start, end, inner) for each string literal that is not inside a comment."""
    clean = strip_comments(text)
    # strip_comments keeps literals verbatim and drops comments, so walk both in step
    spans, pos = [], 0
    for m in LIT.finditer(clean):
        lit = m.group(0)
        i = text.find(lit, pos)
        while i >= 0 and _in_comment(text, i):
            i = text.find(lit, i + 1)
        if i < 0:
            continue
        spans.append((i, i + len(lit), m.group(1), lit.startswith("b")))
        pos = i + len(lit)
    return spans


def _in_comment(text, i):
    line_start = text.rfind("\n", 0, i) + 1
    if "//" in text[line_start:i] and text[line_start:i].count('"') % 2 == 0:
        return True
    return text.rfind("/*", 0, i) > text.rfind("*/", 0, i)


def main():
    check = "--check" in sys.argv
    pairs = load_map()
    used = set()
    changed = 0
    for d in ("src", "apps"):
        for f in sorted((ROOT / d).rglob("*.rs")):
            if "abi" in f.relative_to(ROOT).parts:
                continue
            text = f.read_text(encoding="utf-8")
            out, last, n = [], 0, 0
            for s, e, inner, is_b in literal_spans(text):
                if inner in pairs:
                    used.add(inner)
                    out.append(text[last:s])
                    out.append(('b"' if is_b else '"') + pairs[inner] + '"')
                    last, n = e, n + 1
            if n:
                out.append(text[last:])
                changed += n
                if not check:
                    f.write_text("".join(out), encoding="utf-8", newline="\n")
                print(f"{n:3d}  {f.relative_to(ROOT)}")
    missing = set(pairs) - used
    for m in sorted(missing):
        print("NOT FOUND:", repr(m))
    # Group titles are wrapped by the UI; menu tile names ("a|b") only need
    # each line to fit a tile (TILE_CHARS = 7 in src/ui/list.rs).
    longer = [(k, v) for k, v in pairs.items()
              if not k.startswith("\\x0")
              and (max(map(len, v.split("|"))) > 7 if "|" in v else len(v) > len(k))]
    for k, v in longer:
        print("LONGER:", repr(k), "->", repr(v))
    print(f"{changed} literals {'would change' if check else 'changed'}")
    return 1 if missing or longer else 0


if __name__ == "__main__":
    sys.exit(main())
