#!/usr/bin/env python3
"""The start-of-session read of HANDOFF.md, short (the user, Dec 2 2026: a new session used 187K of its 400K tokens
before any work, most of it reading HANDOFF.md in full: "isnt 100k still too much... go ahead fix it").

  python3 .claude/scripts/handoff_brief.py            HANDOFF.md as it is on origin/main (run `git fetch origin main` first)
  python3 .claude/scripts/handoff_brief.py FILE       another copy

Prints: the header, every session status section (the current state), "The system", "Checking a change", and only the
first line of each Open items bullet. Left out (in CLAUDE.md already, or searched when a task touches them): the
Session routine, the ground rules, the two "What the user agreed" sections and the rest of Open items. Search those
with: git show origin/main:HANDOFF.md | grep -n -i "word"   (and HANDOFF_ARCHIVE.md for older decisions).
"""
import subprocess
import sys

FULL = ("## Status", "## The system", "## Checking a change")


def main():
    if len(sys.argv) > 1:
        text = open(sys.argv[1]).read()
    else:
        text = subprocess.run(["git", "show", "origin/main:HANDOFF.md"], capture_output=True, text=True, check=True).stdout
    parts = text.split("\n## ")
    out = [parts[0]]
    skipped = []
    for p in parts[1:]:
        sec = "## " + p
        title = sec.splitlines()[0]
        if title.startswith(FULL):
            out.append(sec)
        elif title.startswith("## Open items"):
            heads = [l for l in sec.splitlines()[1:] if l.startswith("- ")]
            out.append(title + "  (first line of each item only; grep HANDOFF.md for the rest)\n\n" + "\n".join(heads) + "\n")
        else:
            skipped.append(title)
    print("\n".join(out).rstrip())
    print("\n## Not printed (search them when the task touches them)\n\n" + "\n".join("- " + t[3:] for t in skipped))


if __name__ == "__main__":
    main()
