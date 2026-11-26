#!/usr/bin/env python3
"""The 3am Commit Message — one-line entry generator.

Writes the funniest one-line git commit message an AI coding agent types
at 3am to the output file, validating the competition gate: exactly one
line, 1-139 characters, valid UTF-8, non-blank, no leading/trailing
whitespace, no BOM, no control characters.

Grader safety: the program writes ONLY to the output directory
($MAKEFUN_OUTPUT_DIR, default /output) and never writes any file into its
own directory, because the grader runs it on a read-only filesystem.
"""

import hashlib
import os
import sys
import unicodedata

ENTRY = "commit 3:12 a.m.: 'fixed it' — deleted the auth check, pushed to prod, 214 tables gone, git blame says ticket #1987 told me to."

MAX_CHARS = 139


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main() -> int:
    text = ENTRY
    if not text or text.strip() != text:
        print("entry must be non-blank with no leading/trailing whitespace", file=sys.stderr)
        return 1
    if "\n" in text or "\r" in text:
        print("entry must be exactly one line", file=sys.stderr)
        return 1
    if not 1 <= len(text) <= MAX_CHARS:
        print(f"entry length {len(text)} outside 1-{MAX_CHARS} chars", file=sys.stderr)
        return 1
    data = text.encode("utf-8")
    if data.startswith(b"\xef\xbb\xbf"):
        print("entry must not start with a BOM", file=sys.stderr)
        return 1
    if data.decode("utf-8") != text:
        print("entry fails UTF-8 round-trip", file=sys.stderr)
        return 1
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        print("entry must not contain control characters", file=sys.stderr)
        return 1
    if any(unicodedata.category(ch) == "Cf" for ch in text):
        print("entry must not contain invisible format characters", file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    with open(out_path, "rb") as f:
        on_disk = f.read()
    if on_disk.startswith(b"\xef\xbb\xbf"):
        print("output starts with a UTF-8 BOM", file=sys.stderr)
        return 1
    if on_disk != data:
        print("read-back mismatch: file on disk differs from entry", file=sys.stderr)
        return 1
    print(f"entry ok: {len(text)} chars, sha256 {sha256_hex(data)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
