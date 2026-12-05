#!/usr/bin/env python3
"""The retest of the breakout level: its two ADR tests on the last 2 years (a study, Dec 5 2026; NTSK Dec 1-2 2026).

  python3 scanner/probe_retestadr.py --bars BARS.json.gz --stocks radar-data/stocks.json --out OUT.json

The live rule (scanner/launch.py touch_on): after the breakout it first closed 1.25 ADRs over the level (the bodies'
top) and the pullback's low is 1.5 ADRs under the highest point since the breakout. Each variant changes only these two
tests (L retest_away_adr, retest_pull_adr, retest_away_high = the highest point over the wick top instead of the close
over the bodies' top) and follows every launch day by day for 60 sessions (until the 50 EMA is lost), as the 2-year
check does. Each retest is bought at that day's close, stop under the day's low:
  ran10 / ran20  the high reached +10% / +20% within 20 sessions (%)
  fail5          a close under the day's low within 5 sessions (%)
  med20          the median change 20 sessions on (%)
  avg_r / win    the trade managed as the user does: out at the stop (the day's low; a gap under it at the open), else
                 on the first close under the 21 EMA; avg in R (risk = the close minus the day's low), win % of trades
"new" = retest days the current rule doesn't have, "same" = the ones both have.
"""
import argparse, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import launch  # noqa: E402

L = launch.L
VARIANTS = [("current: close 1.25 ADR over the bodies' top / 1.5", 1.25, 1.5, 0),
            ("highest point 1.25 ADR over the wick top / 1.5 (every use: retest, breakout U&R, retest_away)", 1.25, 1.5, 1),
            ("highest point 1.25 ADR over the bodies' top / 1.5 (every use)", 1.25, 1.5, 2)]


def outcome(a, j):
    st, c, lo, h, o = a.st, a.st.c, a.st.l, a.st.h, a.st.o
    e, stop, n = c[j], lo[j], c.size
    risk = e - stop
    r = None
    if risk > 0:
        for k in range(j + 1, n):
            if lo[k] <= stop:
                r = (min(stop, o[k]) - e) / risk
                break
            if c[k] < a.e21[k]:
                r = (c[k] - e) / risk
                break
    # the user's management (Dec 5 2026): bought at the close, stop under the day's low; 1/3 sold at +3R, then the stop on
    # the rest at breakeven; the rest out on a daily close under the 21 EMA (r_u21) or the 10 EMA (r_u10). Daily bars: a day
    # that reaches both the stop and +3R counts as the stop first; a gap under the stop fills at the open
    def user(ema):
        if risk <= 0:
            return None
        tgt, sold, sl = e + 3 * risk, False, stop
        for k in range(j + 1, n):
            if lo[k] <= sl:
                px = min(sl, o[k])
                return (1 / 3 * 3 + 2 / 3 * (px - e) / risk) if sold else (px - e) / risk
            if not sold and h[k] >= tgt:
                sold, sl = True, e
            if c[k] < ema[k]:
                return (1 / 3 * 3 + 2 / 3 * (c[k] - e) / risk) if sold else (c[k] - e) / risk
        return None
    return dict(r_u21=user(a.e21), r_u10=user(a.e10), ran10=bool(h[j + 1:j + 21].max(initial=0) >= e * 1.1), ran20=bool(h[j + 1:j + 21].max(initial=0) >= e * 1.2),
                fail5=bool((c[j + 1:j + 6] < lo[j]).any()), r20=100 * (c[j + 20] / e - 1) if j + 20 < n else None, r=r)


def summ(rows):
    if not rows:
        return dict(n=0)
    r20 = [x["r20"] for x in rows if x["r20"] is not None]
    rr = [x["r"] for x in rows if x["r"] is not None]
    return dict(n=len(rows), ran10=round(100 * np.mean([x["ran10"] for x in rows])), ran20=round(100 * np.mean([x["ran20"] for x in rows])),
                fail5=round(100 * np.mean([x["fail5"] for x in rows])), med20=round(float(np.median(r20)), 1) if r20 else None,
                avg_r=round(float(np.mean(rr)), 2) if rr else None,
                **{f"you_{m}": (lambda v: dict(avg_r=round(float(np.mean(v)), 2), win=round(100 * float(np.mean(np.array(v) > 0))),
                                               total_r=round(float(np.sum(v))), halves=[round(float(np.mean(x)), 2) for x in np.array_split(np.array(v), 2)])
                                if v else None)([x["r_" + m] for x in rows if x.get("r_" + m) is not None]) for m in ("u21", "u10")}, win=round(100 * float(np.mean(np.array(rr) > 0))) if rr else None,
                halves_avg_r=[round(float(np.mean(h_)), 2) if len(h_) else None for h_ in np.array_split(np.array(rr), 2)] if rr else None)


def retests(A, keys):
    """{(symbol, day index): outcome} of every retest held in the launches' first 60 sessions"""
    out = {}
    for s, i0 in keys:
        a = A[s]
        n = a.st.c.size
        for j in range(i0 + 1, min(n - 1, i0 + 61)):
            f = launch.follow(a, i0, j)
            if f["lost_50ema"]:
                break
            for kind in ("Retest", "Breakout undercut & reclaim"):
                if f["stage"].startswith(kind):
                    out[(kind, s, j)] = outcome(a, j)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", required=True)
    ap.add_argument("--stocks", required=True)
    ap.add_argument("--out", required=True)
    a_ = ap.parse_args()
    A, groups, GS, cal, S = launch.load(a_.bars, a_.stocks)
    keys = sorted({(s, i) for s, i, k, gs, gn in launch.detect(A, groups, GS, cal, S)})
    since = os.environ.get("RETEST_SINCE")       # only the buy points from this day on, each listed (the user, Dec 5 2026)
    if since:
        VARIANTS[:] = VARIANTS[:2]
        keys = [(s, i) for s, i in keys if A[s].st.dates[min(i + 61, A[s].st.c.size - 1)] >= since]
    keep = {k: L[k] for k in ("retest_away_adr", "retest_pull_adr", "retest_away_high")}
    res, base, dates = {}, None, [d for a in A.values() for d in (a.st.dates[0], a.st.dates[-1])]
    for name, aw, pl, hi in VARIANTS:
        L.update(retest_away_adr=aw, retest_pull_adr=pl, retest_away_high=hi)
        got = retests(A, keys)
        if base is None:
            base = got
        new = [v for k, v in got.items() if k not in base]
        res[name] = dict(all=summ(list(got.values())), same=summ([v for k, v in got.items() if k in base]), new=summ(new),
                         dropped=summ([v for k, v in base.items() if k not in got]),
                         by_kind={kd: summ([v for k, v in got.items() if k[0] == kd]) for kd in ("Retest", "Breakout undercut & reclaim")},
                         new_examples=[f"{kd} {s} {A[s].st.dates[j]}" for kd, s, j in sorted(k for k in got if k not in base)][:40])
        if since:
            def row(k, v, tag):
                kd, s_, j = k
                st_ = A[s_].st
                return dict(change=tag, kind=kd, sym=s_, day=st_.dates[j], close=round(float(st_.c[j]), 2), low=round(float(st_.l[j]), 2),
                            r_21ema=None if v["r_u21"] is None else round(v["r_u21"], 2), r_10ema=None if v["r_u10"] is None else round(v["r_u10"], 2),
                            best_pct_20d=round(100 * (st_.h[j + 1:j + 21].max(initial=st_.c[j]) / st_.c[j] - 1), 1))
            res[name]["list"] = sorted([row(k, v, "added") for k, v in got.items() if k not in base and A[k[1]].st.dates[k[2]] >= since]
                                       + [row(k, v, "dropped") for k, v in base.items() if k not in got and A[k[1]].st.dates[k[2]] >= since],
                                       key=lambda r: (r["day"], r["sym"]))
            res[name]["same_since"] = len([k for k in got if k in base and A[k[1]].st.dates[k[2]] >= since])
        print(name, res[name]["all"], "new", res[name]["new"], flush=True)
    L.update(keep)
    json.dump(dict(launches=len(keys), first=min(dates), last=max(dates), variants=res), open(a_.out, "w"), indent=1)


if __name__ == "__main__":
    main()
