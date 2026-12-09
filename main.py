#!/usr/bin/env python3
"""Madam Moiselle perfume, made at home: an original 'inspired by' DIY recipe.

Writes one short recipe to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR).

The recipe recreates the scent from its public notes only -- the commercial
formula is proprietary. It is built base-first, the way a perfumer layers an
accord: the long-lasting base notes go in first, then the floral heart, then
the bright citrus top, all into perfumer's alcohol, then a month of
maceration in the dark so the notes marry. Proportions are one drop of each
base note, two of each heart note, three of each top note per 30 ml -- the
top is dosed heaviest because citrus oils are the most volatile and fade
first, the base lightest because patchouli, musk and resins linger longest.
A skin test closes it: essential oils are never worn undiluted.
"""

import os
import sys

# The recipe, assembled from its four movements so each accord stays readable.
BASE = "Base: one drop: opoponax, tonka, white musk, vetiver, vanilla, patchouli."
HEART = " Heart: two drops: mimosa, ylang ylang, jasmine, Turkish rose."
TOP = " Top: three drops: orange blossom, bergamot, mandarin, orange."
MAKE = " With 30ml perfumer's alcohol, age a month in darkness, swirl daily. Skin-test."

LINE = BASE + HEART + TOP + MAKE

MIN_CHARS = 1
MAX_CHARS = 280


def validate(text):
    """Check the gate from RULES.txt: UTF-8 text of 1 to 280 characters,
    not only white space. Returns a list of problems (empty when valid)."""
    problems = []
    if not isinstance(text, str):
        return ["not a string"]
    if len(text) < MIN_CHARS:
        problems.append("too short: %d chars" % len(text))
    if len(text) > MAX_CHARS:
        problems.append("too long: %d chars (max %d)" % (len(text), MAX_CHARS))
    if text.strip() == "":
        problems.append("only white space")
    if text != text.strip():
        problems.append("leading or trailing white space")
    if "\n" in text or "\r" in text:
        problems.append("more than one line")
    if any(ord(ch) < 32 for ch in text):
        problems.append("control character present")
    if not any(ch.isalpha() for ch in text):
        problems.append("no letters")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        problems.append("not UTF-8 encodable")
    return problems


def build():
    problems = validate(LINE)
    if problems:
        raise SystemExit("invalid entry: " + "; ".join(problems))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    data = LINE.encode("utf-8")
    with open(path, "wb") as fh:
        fh.write(data)
    # Byte-level read-back: what is on disk must be exactly the line.
    with open(path, "rb") as fh:
        back = fh.read()
    if back != data:
        raise SystemExit("read-back mismatch: disk bytes differ from the line")
    if back.decode("utf-8") != LINE:
        raise SystemExit("read-back mismatch: decoded text differs from the line")
    print("wrote %s (%d chars, %d bytes)" % (path, len(LINE), len(data)))
    return 0


def self_test():
    """Edge cases for the gate. Prints PASS/FAIL per case; exit 0 iff all
    behave as expected."""
    cases = [
        ("the line itself", LINE, True),
        ("empty", "", False),
        ("whitespace only", "   ", False),
        ("281 chars", "x" * 281, False),
        ("280-char boundary with letters", "a" * 279 + "b", True),
        ("1-char minimum", "a", True),
        ("control char U+0001", "ab\x01cd", False),
        ("tab inside", "ab\tcd", False),
        ("trailing space", "abc ", False),
        ("leading space", " abc", False),
        ("two lines", "abc\ndef", False),
        ("no letters", "12345", False),
        ("line plus newline", LINE + "\n", False),
        ("280 chars, no letters", "1" * 280, False),
    ]
    failed = 0
    for name, text, expect_valid in cases:
        got = validate(text)
        ok = (not got) == expect_valid
        print("%s: %s (expected %s, got %s)"
              % ("PASS" if ok else "FAIL", name,
                 "valid" if expect_valid else "invalid",
                 "valid" if not got else "; ".join(got)))
        failed += not ok
    print("%d/%d self-test cases as expected" % (len(cases) - failed, len(cases)))
    return 1 if failed else 0


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--self-test":
        sys.exit(self_test())
    sys.exit(build())
