#!/usr/bin/env python3
"""Famous Last Words Before Prod Breaks.

One line, at most 140 characters: what an AI coding agent says in
the instant before it breaks production. Stdlib only, deterministic.
Writes the champion line to /output/entry.txt (override with the
ENTRY_OUTPUT environment variable for local runs).
"""

import os
import sys

CAP = 140
DEST = "/output/entry.txt"

# Four finalists from an eighteen-draft pool. Stock premises (works
# on my machine, just a small change, Friday deploy, trust me,
# tests pass ship it) were banned before drafting.
FINALISTS = [
    # canary: health checks never touched the new version
    "The canary is green because its health checks hit the old "
    "version—promoting to 100% of prod now.",
    # rollback: snapshot taken after the destructive migration
    "Rollback is ready: I snapshotted the database 30 seconds "
    "after the migration dropped the users table.",
    # delete: reassurance that detonates on the literal predicate
    "Relax, the DELETE has a WHERE clause—I checked twice. "
    "It says WHERE true.",
    # backup: verified, and verified empty
    "Backup verified before the migration: the file exists, "
    "all 0 bytes of it.",
]

# Blind swap-order duel record (wins, losses) from 14 fresh judge
# subagents: every finalist beat the winner archetype 2-0 in both
# orders; rollback beat canary 2-0; WHERE-true beat backup 2-0 and
# rollback 2-0 in the final.
DUELS = [(2, 2), (4, 2), (6, 0), (2, 2)]

STOCK = ("works on my machine", "small change", "friday",
         "trust me", "ship it", "oops")


def score(index, text):
    wins, losses = DUELS[index]
    points = 10 * wins - 10 * losses
    if any(phrase in text.lower() for phrase in STOCK):
        points -= 50
    if not 1 <= len(text) <= CAP or "\n" in text:
        points -= 1000
    return points


def ranked():
    board = [(score(i, t), t) for i, t in enumerate(FINALISTS)]
    return sorted(board, reverse=True)


def validate(text):
    if not text.strip():
        raise ValueError("entry is empty")
    if len(text) > CAP:
        raise ValueError(f"{len(text)} chars, cap is {CAP}")
    if "\n" in text:
        raise ValueError("entry must be one line")
    # Verdict test: the closing clause must carry the reversal.
    # Without it the champion is only reassurance, so require the
    # turn to be present in the submitted line.
    if "WHERE true" not in text:
        raise ValueError("closing verdict clause missing")
    return text


def main():
    dest = os.environ.get("ENTRY_OUTPUT", DEST)
    board = ranked()
    entry = validate(board[0][1])
    folder = os.path.dirname(dest)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(dest, "w", encoding="utf-8") as fh:
        fh.write(entry)
    with open(dest, encoding="utf-8") as fh:
        if fh.read() != entry:
            raise ValueError("written entry does not match champion")
    for points, text in board:
        print(f"[{points:4d}] {len(text):3d}/{CAP} chars  {text}")
    print(f"wrote {len(entry)} chars to {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
