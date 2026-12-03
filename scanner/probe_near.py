#!/usr/bin/env python3
"""Test-only study (the user, Dec 2 2026: "check old ones at least 2-3 months, see if .5 adr better ... if next day after near
was ready or buy, or following day"): the EP pullback NEAR line, a flat % vs ADR multiples, on the last ~3 months of daily bars.

Every EP day (the 1-EP/GAP rule, any gap, biotech included: the live list's rules since Dec 2 2026) of the last WINDOW sessions;
each evening k while a play waits (the live list's rules: 10 EMA within 10 sessions, no close under the 1.25 ADR floor, no trade
under the EP low, no touch yet; 21 EMA within 30 sessions, the gap intact, no touch yet; the EMA rising), the close's distance
over the EMA (its value at k = tomorrow's level). Outcome: READY the next day (10 EMA: low <= level and under the EP close;
21 EMA: low within 1% over the level or in the gap zone) or within 2 days.
Each line measured two ways (the user, Dec 3 2026: "check see .75 adr from low is better?"): from the evening's close
(as live) and from the day's low ("... low"). For each NEAR line: evenings flagged, READY next day / within 2 days (% of flagged), and of all READY days the share that had a
NEAR flag the evening before (caught) or one of the two evenings before.

  python3 scanner/probe_near.py --bars /tmp/bars.json.gz --out /tmp/probe_near.json"""
import argparse, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import launch  # noqa: E402

WINDOW = 75
LINES = [("pct", 2), ("pct", 3), ("pct", 4), ("adr", 0.33), ("adr", 0.5), ("adr", 0.75), ("adr", 1.0)]


def name(kind, v):
    return f"{v:g}%" if kind == "pct" else f"{v:g} ADR"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", required=True)
    ap.add_argument("--out", required=True)
    a_ = ap.parse_args()
    A, _, _, cal, _ = launch.load(a_.bars, None)
    cfg = json.load(open(os.path.join(HERE, "settings.json")))
    X = cfg["screeners"]["EP-GAPUP-BREAKOUT"]
    P = cfg.get("ep_pullback") or {}
    n10, n21, fl, tol = int(P.get("e10_max_sessions", 10)), int(P.get("e21_max_sessions", 30)), float(P.get("e10_floor_adr", 1.25)), 1.0
    ev = []                                              # (play, dist %, adr0, ready next day, ready within 2 days, low dist %)
    readies = {"p10": 0, "p21": 0}
    flagged_before = {(p, name(*ln) + b, w): 0 for p in ("p10", "p21") for ln in LINES for w in (1, 2) for b in ("", " low")}
    eps = 0
    for s, a in A.items():
        st = a.st
        i = len(st.dates) - 1
        if i < 60:
            continue
        lo_j = max(i - WINDOW, 40)
        for j in range(lo_j, i - 1):
            g = 100 * (st.o[j] / st.c[j - 1] - 1)
            if not (X["gap_pct"] < g and "EP-GAPUP-BREAKOUT" in st.screens(j, cfg)):
                continue
            eps += 1
            C0, L0, PC = float(st.c[j]), float(st.l[j]), float(st.c[j - 1])
            GB = float(max(st.o[j - 1], st.c[j - 1]))
            GT = max(GB, min(float(st.h[j - 1]), L0))
            adr0 = float(st.adr[j]) if st.adr[j] > 0 else 5.0
            floor = C0 * (1 - fl * adr0 / 100)
            for play, em, lim in (("p10", a.e10, n10), ("p21", a.e21, n21)):
                def ready(q):                            # READY on day q (the level = the EMA at q-1)
                    if play == "p10":
                        return st.l[q] <= em[q - 1] and st.l[q] < C0
                    return st.l[q] <= em[q - 1] * (1 + tol / 100) or st.l[q] <= GT
                dist_hist = []                           # the evenings' distances of this play, for the 'caught' share
                for k in range(j, min(j + lim, i)):      # evening k: tomorrow k+1 is 1..lim sessions after the EP day
                    # still waiting at evening k?
                    if k > j:
                        if any(ready(q) for q in range(j + 1, k + 1)):
                            break
                        if play == "p10" and (float(st.c[j + 1:k + 1].min()) < floor or float(st.l[j + 1:k + 1].min()) < L0):
                            break
                        if play == "p21" and float(st.l[j + 1:k + 1].min()) < PC:
                            break
                    up = em[k] > em[k - 1]
                    d = 100 * (float(st.c[k]) / float(em[k]) - 1)
                    dl = 100 * (float(st.l[k]) / float(em[k]) - 1)
                    r1 = ready(k + 1) if up else False
                    r2 = r1 or (k + 2 <= i and up and ready(k + 2) and not ready(k + 1))
                    if up:
                        ev.append((play, d, adr0, r1, r2, dl))
                    dist_hist.append((d, up, dl))
                    if r1:                               # a READY day: was it flagged NEAR 1 / 2 evenings before?
                        readies[play] += 1
                        for ln in LINES:
                            thr = ln[1] if ln[0] == "pct" else ln[1] * adr0
                            for b, ix in (("", 0), (" low", 2)):
                                if dist_hist[-1][ix] <= thr:
                                    flagged_before[(play, name(*ln) + b, 1)] += 1
                                if any(x[ix] <= thr for x in dist_hist[-2:]):
                                    flagged_before[(play, name(*ln) + b, 2)] += 1
                        break
    out = {"sessions": [cal[-WINDOW], cal[-1]], "ep_days": eps, "evenings": {p: sum(1 for e in ev if e[0] == p) for p in ("p10", "p21")},
           "ready_days": readies, "lines": {}}
    for play in ("p10", "p21"):
        E = [e for e in ev if e[0] == play]
        for ln in LINES:
          for b, ix in (("", 1), (" low", 5)):
            thr_of = (lambda e: ln[1]) if ln[0] == "pct" else (lambda e: ln[1] * e[2])
            F = [e for e in E if e[ix] <= thr_of(e)]
            n = len(F)
            out["lines"][f"{play} {name(*ln)}{b}"] = dict(
                near_evenings=n, ready_next_day=sum(e[3] for e in F), ready_within_2=sum(e[4] for e in F),
                ready_next_day_pct=round(100 * sum(e[3] for e in F) / n, 1) if n else None,
                ready_within_2_pct=round(100 * sum(e[4] for e in F) / n, 1) if n else None,
                caught_evening_before_pct=round(100 * flagged_before[(play, name(*ln) + b, 1)] / readies[play], 1) if readies[play] else None,
                caught_2_evenings_pct=round(100 * flagged_before[(play, name(*ln) + b, 2)] / readies[play], 1) if readies[play] else None)
    json.dump(out, open(a_.out, "w"), indent=1, default=lambda o: o.item())
    print(json.dumps(out, indent=1, default=lambda o: o.item()))


if __name__ == "__main__":
    main()
