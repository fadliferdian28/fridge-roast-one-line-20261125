#!/usr/bin/env python3
"""Copy the one-line roast to the judge's entry path.

Reads entry.txt beside this script, checks the gate (UTF-8, 1-200 chars,
not only whitespace), writes it straight to $MAKEFUN_OUTPUT_DIR/entry.txt
and confirms the destination hash matches the source.
"""

import hashlib
import os
import sys

SOURCE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.txt")
DEFAULT_OUTPUT_DIR = "/output"
OUTPUT_NAME = "entry.txt"
MAX_CHARS = 200


def fail(message):
    print("gate failed: " + message, file=sys.stderr)
    return 1


def main():
    try:
        with open(SOURCE, "rb") as handle:
            raw = handle.read()
    except OSError as error:
        return fail("cannot read %s: %s" % (SOURCE, error))

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as error:
        return fail("entry.txt is not valid UTF-8: %s" % error)

    if "\n" in text or "\r" in text:
        return fail("entry.txt must be a single line")
    if not text.strip():
        return fail("entry.txt is only whitespace")
    if len(text) > MAX_CHARS:
        return fail("entry.txt is %d chars, limit is %d" % (len(text), MAX_CHARS))

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or DEFAULT_OUTPUT_DIR
    destination = os.path.join(output_dir, OUTPUT_NAME)

    if os.path.exists(destination) and os.path.samefile(SOURCE, destination):
        return fail("source and destination are the same file: %s" % destination)

    os.makedirs(output_dir, exist_ok=True)
    with open(destination, "wb") as handle:
        handle.write(raw)

    source_hash = hashlib.sha256(raw).hexdigest()
    with open(destination, "rb") as handle:
        written = handle.read()
    if hashlib.sha256(written).hexdigest() != source_hash:
        return fail("sha256 mismatch after writing %s" % destination)

    print("wrote %d bytes to %s (sha256 %s)" % (len(written), destination, source_hash))
    return 0


if __name__ == "__main__":
    sys.exit(main())
