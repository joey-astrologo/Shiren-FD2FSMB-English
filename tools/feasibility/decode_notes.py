#!/usr/bin/env python3
"""Write a UTF-8 copy of the hack author's notes with readable folder names.

Usage:
    python3 tools/feasibility/decode_notes.py [--out DIR]

Reads every .txt, .ini, .idn and .html file under "fd2fsmb patch/", decodes it
from Shift-JIS (CP932) and writes it under build/notes-utf8/ by default. Folder
and file names that were mangled when the zip was extracted are repaired where
the original bytes can be recovered. The originals are not touched.
"""
import argparse
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SRC = os.path.join(ROOT, "fd2fsmb patch")
TEXT_EXTENSIONS = (".txt", ".ini", ".idn", ".html")


def repair(name):
    """Undo a Shift-JIS name that was read as a Western or Cyrillic code page."""
    for wrong in ("cp1252", "cp1251"):
        try:
            return name.encode(wrong).decode("cp932")
        except (UnicodeEncodeError, UnicodeDecodeError):
            pass
    return name


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=os.path.join(ROOT, "build", "notes-utf8"))
    args = ap.parse_args()

    count = 0
    for root, _dirs, files in os.walk(SRC):
        for f in files:
            if os.path.splitext(f)[1].lower() not in TEXT_EXTENSIONS:
                continue
            rel = os.path.relpath(os.path.join(root, f), SRC)
            fixed = os.path.join(*[repair(part) for part in rel.split(os.sep)]).replace("\ufffd", "_")
            data = open(os.path.join(root, f), "rb").read()
            dst = os.path.join(args.out, fixed)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            open(dst, "w", encoding="utf-8").write(data.decode("cp932", "replace"))
            count += 1
    print("wrote %d files to %s" % (count, args.out))


if __name__ == "__main__":
    main()
