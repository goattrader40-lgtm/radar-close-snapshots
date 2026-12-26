#!/usr/bin/env python3
"""The start-of-session read of HANDOFF.md, short (the user, Dec 2 2026: a new session used 187K of its 400K tokens
before any work, most of it reading HANDOFF.md in full: "isnt 100k still too much... go ahead fix it").

  python3 .claude/scripts/handoff_brief.py            HANDOFF.md as it is on origin/main (run `git fetch origin main` first)
  python3 .claude/scripts/handoff_brief.py FILE       another copy

Prints: the header; each session status section IN SHORT (the user, Dec 26 2026: a new session stood at 130K+ after
its first reply, 91K of it the session's own fixed set-up; "yes" to trimming this read): its title, the first line of
each of its points, and in full only the points that say where things stand (State at the wrap-up, Open, Not covered,
Test only, First things to check); "The system" and "Checking a change" in full; the first line of each Open items
bullet, without the "Moved to the archive on ..." pointer lines (counted). Left out (in CLAUDE.md already, or searched
when a task touches them): the Session routine, the ground rules, the two "What the user agreed" sections, the rest of
each status section and of Open items. Search those with: git show origin/main:HANDOFF.md | grep -n -i "word"   (and
HANDOFF_ARCHIVE.md for older decisions). `--full` prints the status sections whole, as before.
"""
import subprocess
import sys

FULL = ("## The system", "## Checking a change")
KEEP = ("- **State at the wrap-up", "- **Open", "- **Not covered", "- **TEST ONLY", "- **Test only", "- **First thing")


def short_status(sec):
    """a status section: its title, each top-level point's first line, and the KEEP points whole"""
    lines = sec.splitlines()
    out, i = [lines[0], ""], 1
    while i < len(lines):
        if lines[i].startswith("- "):
            j = i + 1
            while j < len(lines) and not lines[j].startswith("- "):
                j += 1
            if lines[i].startswith(KEEP):
                out += [l for l in lines[i:j] if l.strip()]
            else:
                out.append(lines[i] + (" [...]" if j - i > 1 else ""))
            i = j
        else:
            i += 1
    return "\n".join(out) + "\n"


def main():
    args = [a for a in sys.argv[1:] if a != "--full"]
    full = "--full" in sys.argv[1:]
    if args:
        text = open(args[0]).read()
    else:
        text = subprocess.run(["git", "show", "origin/main:HANDOFF.md"], capture_output=True, text=True, check=True).stdout
    parts = text.split("\n## ")
    out = [parts[0]]
    skipped = []
    for p in parts[1:]:
        sec = "## " + p
        title = sec.splitlines()[0]
        if title.startswith(FULL) or (full and title.startswith("## Status")):
            out.append(sec)
        elif title.startswith("## Status"):
            out.append(short_status(sec))
        elif title.startswith("## Open items"):
            heads = [l for l in sec.splitlines()[1:] if l.startswith("- ")]
            moved = [l for l in heads if l.startswith("- Moved to the archive")]
            heads = [l for l in heads if not l.startswith("- Moved to the archive")]
            out.append(title + "  (first line of each item only; grep HANDOFF.md for the rest)\n\n" + "\n".join(heads)
                       + (f"\n- ... and {len(moved)} \"Moved to the archive on ...\" pointer lines (grep them when a task touches an older topic)" if moved else "") + "\n")
        else:
            skipped.append(title)
    print("\n".join(out).rstrip())
    print("\n## Not printed (search them when the task touches them)\n\n" + "\n".join("- " + t[3:] for t in skipped)
          + ("" if full else "\n- The rest of each status section above (its points end with [...]): grep HANDOFF.md, or run this with --full"))


if __name__ == "__main__":
    main()
