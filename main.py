#!/usr/bin/env python3
"""One-Star Earth: An Alien's Verdict — make.fun bounty entry.

Writes a two-sentence one-star review of planet Earth, filed by a
disappointed alien tourist, to ``entry.txt`` in the output directory
(``/output`` by default, or ``$MAKEFUN_OUTPUT_DIR`` when set).

The review treats Earth's public transport as a hotel amenity gone
wrong: a complimentary shuttle that is late, wheezing, and stops
every hundred metres. It lands one specific grievance — forty
minutes late, then paid to stand in traffic — and closes on the
verdict a real review site would publish.

Gate (from the bounty kit): the file must be UTF-8 text of 1 to 250
characters, not only white space, and at most two sentences. This
program checks all of that before writing anything.

Standard library only. No network, no clock reads, no randomness,
no environment reads other than the output directory: two runs
always produce byte-identical output.

Usage:
    python3 main.py                 write entry.txt to /output
    python3 main.py --check         validate the review, write nothing
    python3 main.py --self-test     prove two runs are byte-identical
    python3 main.py --output-dir D  write entry.txt into D instead
"""

import argparse
import os
import re
import sys
import tempfile
from pathlib import Path

MAX_CHARS = 250
MAX_SENTENCES = 2

REVIEW = (
    "The complimentary shuttle \u2014 a wheezing metal box the locals "
    "call a bus \u2014 arrived forty minutes late and stopped every "
    "hundred metres to swallow more passengers. One star: I came for "
    "the famous blue oceans and left having paid to stand in traffic."
)

SENTENCE_END = re.compile(r"[.!?]")


def sentence_count(text):
    """Count sentence-ending marks, ignoring the colon after One star."""
    return len(SENTENCE_END.findall(text))


def check(text):
    """Validate *text* against the bounty gate; return a list of problems."""
    problems = []
    if not text or text.isspace():
        problems.append("entry is empty or only white space")
    if len(text) > MAX_CHARS:
        problems.append(
            "entry is %d characters, over the %d limit" % (len(text), MAX_CHARS)
        )
    if len(text) < 1:
        problems.append("entry is shorter than 1 character")
    if text != text.strip():
        problems.append("entry starts or ends with white space")
    if "\n" in text or "\r" in text:
        problems.append("entry must be one block of text, no line breaks")
    if "  " in text:
        problems.append("entry contains a double space")
    if "!" in text:
        problems.append("entry uses an exclamation mark; deadpan, not shouting")
    if sentence_count(text) > MAX_SENTENCES:
        problems.append(
            "entry has %d sentences, over the %d limit"
            % (sentence_count(text), MAX_SENTENCES)
        )
    if not any(ch.isalnum() for ch in text):
        problems.append("entry contains no letters or digits")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        problems.append("entry is not encodable as UTF-8: %s" % exc)
    return problems


def write_entry(out_dir):
    """Validate the review and write it to ``entry.txt``; return its path."""
    problems = check(REVIEW)
    if problems:
        raise SystemExit("invalid entry: " + "; ".join(problems))
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"
    target.write_text(REVIEW, encoding="utf-8")
    written = target.read_text(encoding="utf-8")
    if written != REVIEW:
        raise SystemExit("written entry does not match the review")
    # Re-check the file on disk, not just the in-memory string: the
    # gate scores the file, so the file itself must pass it.
    on_disk = check(written)
    if on_disk:
        raise SystemExit("written file fails the gate: " + "; ".join(on_disk))
    return target


def self_test():
    """Write the entry twice into fresh dirs; the bytes must match."""
    with tempfile.TemporaryDirectory() as first:
        with tempfile.TemporaryDirectory() as second:
            one = write_entry(Path(first))
            two = write_entry(Path(second))
            if one.read_bytes() != two.read_bytes():
                print("SELF-TEST FAIL: two runs produced different bytes")
                return 1
    problems = check(REVIEW)
    if problems:
        print("SELF-TEST FAIL: " + "; ".join(problems))
        return 1
    print(
        "SELF-TEST PASS: %d characters, %d sentences, "
        "byte-identical across two runs"
        % (len(REVIEW), sentence_count(REVIEW))
    )
    return 0


def build_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--output-dir",
        default=None,
        help="directory to write entry.txt into (default: $MAKEFUN_OUTPUT_DIR or /output)",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="validate the review against the gate without writing anything",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="prove two runs produce byte-identical output",
    )
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    if args.self_test:
        return self_test()
    if args.check:
        problems = check(REVIEW)
        if problems:
            print("CHECK FAIL: " + "; ".join(problems))
            return 1
        print(REVIEW)
        print(
            "CHECK PASS: %d characters, %d sentences, valid UTF-8"
            % (len(REVIEW), sentence_count(REVIEW))
        )
        return 0
    out_dir = args.output_dir or os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    target = write_entry(out_dir)
    print("Wrote %d characters to %s" % (len(REVIEW), target))
    return 0


if __name__ == "__main__":
    sys.exit(main())
