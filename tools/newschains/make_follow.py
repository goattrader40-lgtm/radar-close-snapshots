#!/usr/bin/env python3
"""radar/news_follow.json from the history check (tools/newschains/check.py on chains_all.json): for each leader theme, the
themes of its block that followed its 5%+ gaps over 3 years, with the numbers. TEST BRANCH until the user's go.

  python3 tools/newschains/make_follow.py <check_all.json> <out news_follow.json>

A pair (leader theme -> follower theme) is kept only INSIDE a block written beforehand (BLOCKS: no pair-mining across the
whole market, that gave nonsense) and when the history shows it: 15+ event days, the follower beat the market (its beta
taken out) by 0.3%+ on average, t 2+, up on 55%+ of the days, neither half of the period negative. "fade": the followers
that opened up 1-5% then lagged the market after the open (t -2 or worse). The 4 themes of the chain live since Dec 1 2026
(AI data-center power) always follow each other (the user's own read: BE -> POWL, VRT), with the numbers when there are any;
Fuel Cells has BE alone in the price file, so it uses the whole power chain's numbers."""
import json, sys

POWER = ["Fuel Cells & On-site Power", "Data Center Power & Cooling", "Power Generation (AI Power)", "Data Center Builders & REITs"]
BLOCKS = {
    "AI build-out": POWER + ["AI Chips & CPUs", "AI Servers & ODMs", "AI Networking", "Optics & CPO", "Memory & Storage",
                             "Wafer Fab Equipment", "Semi Subsystems", "Semi Test & Packaging",
                             "Analog & Auto Semis", "GaN & SiC Power", "Electronic Components & Instruments"],
    "Nuclear and power": ["Nuclear & Uranium", "Power Generation (AI Power)"],
    "Travel": ["Airlines", "Cruise Lines", "Hotels"],
    "China": ["China Internet", "China EV"],
    "Metals": ["Gold Miners", "Silver Miners", "Copper & Base Metals"],
}
PC = "POWER CHAIN (4 themes)"


def main():
    d = json.load(open(sys.argv[1]))
    M = {(r["x"], r["y"]): r for r in d["rows"]}
    out = {"_note": "Which themes followed a leader theme's 5%+ gaps, Dec 2023 - Nov 2026 (tools/newschains: check.py, make_follow.py; the "
                    "user, Dec 2 2026: the mapping has to be accurate, proven on history before it goes in). day = the follower theme's "
                    "move that day minus its beta x the market, %; up = the share of event days it beat the market; n = event days; "
                    "open = the same after the open; fade = the followers that gapped 1-5% lagged after the open. radar/readthrough.py reads it.",
           "period": d["period"], "blocks": BLOCKS, "follow": {}}
    for block, themes in BLOCKS.items():
        for x in themes:
            rows = []
            for y in themes:
                if y == x:
                    continue
                live = x in POWER and y in POWER
                r = M.get((x, y)) or (M.get((PC, y)) if x == POWER[0] else None)
                s = r and r.get("day")
                ok = bool(s) and s["n"] >= 15 and s["mean"] >= 0.3 and s["t"] >= 2.0 and s["up"] >= 55 and all(
                    (h is None or h["mean"] >= -0.1) for h in (r.get("day_h1"), r.get("day_h2")))
                if not (ok or live):
                    continue
                e = {"theme": y, "block": block}
                if s:
                    tr, o = r.get("trade"), r.get("o2c")
                    e.update(day=s["mean"], up=s["up"], n=s["n"], t=s["t"], open=o["mean"] if o else None,
                             fade=bool((tr and tr["t"] <= -2) or (o and o["t"] <= -2)), proven=ok)
                else:
                    e.update(proven=False)
                if live:
                    e["live"] = True
                rows.append(e)
            rows.sort(key=lambda e: (not e.get("live"), -(e.get("t") or 0)))
            if rows:
                out["follow"].setdefault(x, [])
                out["follow"][x] += [e for e in rows if e["theme"] not in {q["theme"] for q in out["follow"][x]}]
    json.dump(out, open(sys.argv[2], "w"), indent=1)
    for x, v in out["follow"].items():
        print(f"{x}: " + " | ".join(f"{e['theme']}{' *' if e.get('live') else ''}" + (f" {e['day']:+.2f}/{e['up']}%/n{e['n']}" if 'day' in e else " (no numbers)") + (" FADE" if e.get('fade') else "") + ("" if e.get("proven") else " ~") for e in v))


if __name__ == "__main__":
    main()
