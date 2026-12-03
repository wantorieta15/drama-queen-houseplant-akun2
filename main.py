#!/usr/bin/env python3
"""Drama Queen Houseplant -- Make Fun bounty entry (Akun 2).

A houseplant with no water since March files its one-line grudge to
``<MAKEFUN_OUTPUT_DIR>/entry.txt``: the grudge is the only thing its
owner ever fed it.

Pure stdlib, deterministic, no network. :class:`GrudgeComposer` joins
the two clauses of the complaint, :func:`check_entry` enforces the
bounty gate (UTF-8, 1-140 characters, one line, no edge whitespace),
and :func:`write_entry` writes straight to the final path (never via a
temporary file, mode 0644) and reads the file back to prove it holds
exactly the intended bytes.
"""

import os

MAX_CHARS = 140


class GrudgeComposer:
    """Join the complaint's two clauses into one line.

    Clause one states the neglect with an absurdly precise date; clause
    two turns at the end -- the grudge itself is the only meal the owner
    ever served.
    """

    CLAUSES = (
        "No water since March.",
        "This grudge is the only thing you ever fed me.",
    )

    def compose(self):
        return " ".join(self.CLAUSES)


CHECKS = (
    ("type", lambda t: isinstance(t, str)),
    ("length", lambda t: 1 <= len(t) <= MAX_CHARS),
    ("single-line", lambda t: "\n" not in t and "\r" not in t),
    ("no-padding", lambda t: t == t.strip()),
    ("not-blank", lambda t: bool(t.strip())),
)


def check_entry(text):
    """Run every gate check in order; raise on the first failure."""
    for name, predicate in CHECKS:
        if not predicate(text):
            raise ValueError("gate check %r failed" % name)
    text.encode("utf-8")
    return text


def resolve_output_dir():
    return os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"


def write_entry(text, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    payload = text.encode("utf-8")
    with open(path, "wb") as handle:
        handle.write(payload)
    os.chmod(path, 0o644)
    with open(path, "rb") as handle:
        written = handle.read()
    if written != payload:
        raise ValueError("round-trip check failed: entry.txt differs from entry")
    return path


def main():
    entry = check_entry(GrudgeComposer().compose())
    write_entry(entry, resolve_output_dir())


if __name__ == "__main__":
    main()
