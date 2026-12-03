#!/usr/bin/env python3
"""Drama Queen Houseplant -- Make Fun bounty entry (Akun 2), revised.

The houseplant's grudge, rebuilt from scratch: the two clauses are
plain module constants joined by plain string concatenation, the
bounty gate is enforced with ``re`` patterns plus a length check, and
the line is written with low-level ``os.open``/``os.write`` straight
to its final path (no temporary file, mode 0644, read back and
compared byte-for-byte).

Pure stdlib, deterministic, no network. The entry text itself is
untouched -- byte-identical to the builder's version.
"""

import os
import re

MAX_CHARS = 140

# The two clauses of the complaint. These strings ARE the entry text;
# do not edit a single character of them.
FIRST_CLAUSE = "No water since March."
SECOND_CLAUSE = "This grudge is the only thing you ever fed me."

# One line means: no CR or LF anywhere, and no edge whitespace.
_SINGLE_LINE = re.compile(r"[^\r\n]+")
_NO_EDGE_SPACE = re.compile(r"\S(?:.*\S)?", re.DOTALL)


def complaint():
    """Join the neglect and the punchline into a single line."""
    return FIRST_CLAUSE + " " + SECOND_CLAUSE


def check(text):
    """Enforce the bounty gate; raise ValueError naming the failure."""
    if not isinstance(text, str):
        raise TypeError("entry must be a string")
    if not 1 <= len(text) <= MAX_CHARS:
        raise ValueError(
            "entry must be 1-%d characters, got %d" % (MAX_CHARS, len(text))
        )
    if _SINGLE_LINE.fullmatch(text) is None:
        raise ValueError("entry must be a single line")
    if _NO_EDGE_SPACE.fullmatch(text) is None:
        raise ValueError("entry must not have leading or trailing whitespace")
    if not text.strip():
        raise ValueError("entry must not be only whitespace")
    text.encode("utf-8")
    return text


def output_dir():
    """Resolve the directory the bounty harness points at."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def deliver(text):
    """Write entry.txt directly via a file descriptor and verify it."""
    directory = output_dir()
    os.makedirs(directory, exist_ok=True)
    path = os.path.join(directory, "entry.txt")
    payload = text.encode("utf-8")
    fd = os.open(path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644)
    try:
        written = os.write(fd, payload)
        if written != len(payload):
            raise OSError("short write to entry.txt")
    finally:
        os.close(fd)
    os.chmod(path, 0o644)
    with open(path, "rb") as handle:
        if handle.read() != payload:
            raise ValueError(
                "round-trip check failed: entry.txt differs from entry"
            )
    return path


def main():
    line = check(complaint())
    deliver(line)


if __name__ == "__main__":
    main()
