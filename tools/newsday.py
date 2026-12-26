#!/usr/bin/env python3
"""Which headlines the code had seen for a stock on a morning, and the one it picked (the user, Dec 26 2026: the kept
headlines of the last 30 mornings, radar-data news_seen-YYYY-MM-DD.json).

  python3 tools/newsday.py SYM [YYYY-MM-DD] [--file=news_seen.json]

Each kept headline with its time (ET), its source and the kind the code reads it as ("-": not the stock's own headline,
a list of movers or noise); ">>" marks the code's pick among ALL the kept ones (a morning run only counts the ones since
the last close and up to its own time, so compare the times). Without a date: the last morning. Reads only.
"""
import datetime, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "radar"))
import codegrade as C  # noqa: E402


def show(ref):
    r = subprocess.run(["git", "show", f"origin/radar-data:{ref}"], capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else None


def main():
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    f = next((x.split("=", 1)[1] for x in sys.argv[1:] if x.startswith("--file=")), None)
    sym, day = a[0].upper(), (a[1] if len(a) > 1 else None)
    if f:
        txt = open(f).read()
    else:
        subprocess.run(["git", "fetch", "-q", "--depth", "1", "origin", "+refs/heads/radar-data:refs/remotes/origin/radar-data"])
        txt = (show(f"news_seen-{day}.json") if day else None) or show("news_seen.json")
    j = json.loads(txt or "{}")
    if not j or (day and j.get("day") != day):
        sys.exit(f"no kept headlines for {day}: the mornings are kept from the day this went live, 30 of them")
    arts = (j.get("seen") or {}).get(sym) or []
    try:
        name = next((s.get("name") for s in json.loads(show("stocks.json") or "[]") if s.get("symbol") == sym), None)
    except ValueError:
        name = None
    pick = C.best_headline(sym, name, arts)
    print(f"{sym} ({name or 'name not found'}) · {j.get('day')} · {len(arts)} kept headlines · saved {j.get('saved_at')}")
    for n in sorted(arts, key=lambda n: n.get("created_at") or ""):
        one = C.best_headline(sym, name, [n])
        t = datetime.datetime.fromisoformat((n.get("created_at") or "1970-01-01T00:00:00Z").replace("Z", "+00:00")).astimezone(C.NY)
        mark = ">>" if pick and one and one["title"].startswith((n.get("headline") or "").strip()[:60]) and one["kind"] == pick["kind"] and one["ts"] == pick["ts"] else "  "
        print(f"{mark} {t:%b %d %H:%M} | {(one or {}).get('kind', '-'):22} | {str(n.get('source') or '')[:18]:18} | {(n.get('headline') or '').strip()[:140]}")
    print("the pick among all kept headlines:", f"{pick['kind']}: {pick['title']}" if pick else "none of its own")


if __name__ == "__main__":
    main()
