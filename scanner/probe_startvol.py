#!/usr/bin/env python3
"""Study (test only, the user, Nov 30 2026: COHR Nov 27 2026, +14.07% over its 21 EMA on 0.65x, the half day after
Thanksgiving, is no start day): would start days on under 1x volume add edge? Every stock of the 2-year bars, every day.

  current   the start days as the live rule reads them (1x+ volume: L start_rv = 1)
  new       the days that are start days with the volume test off (start_rv = 0) and are not in `current`, by their
            volume (0.8-1x, 0.5-0.8x, under 0.5x); and the half days (Jul 3, the day after Thanksgiving, Dec 24) on their
            own, plus the half days whose volume counted for a full day (x 6.5 / 3.5 hours) would reach 1x
  each      win 5 / 10: the close 5 / 10 sessions on over the start day's close; ran 10 / 20%+: the highest high of
            the next 5 / 10 sessions vs the start day's close; failed 10: a close under the start day's low AND under
            the 21 EMA within 10 sessions (the Start days table's off rule); med10: the median % to the close 10 on

  python3 scanner/probe_startvol.py --bars BARS.json.gz --stocks stocks.json --out OUT.json
"""
import argparse, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import launch  # noqa: E402

L = launch.L
HALF = {"2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27"}
FULL = 6.5 / 3.5


def days(A):
    out = set()
    for s, a in A.items():
        a._sr = {}
        for i in range(max(a.start, 1), a.st.c.size):
            if a.start_day(i):
                out.add((s, i))
    return out


def outcome(a, i):
    c, h, l = a.st.c, a.st.h, a.st.l
    if i + 10 >= c.size:
        return None
    c0 = c[i]
    fail = any(c[k] < l[i] and c[k] < a.e21[k] for k in range(i + 1, i + 11))
    return dict(w5=c[i + 5] > c0, w10=c[i + 10] > c0, r10_5=h[i + 1:i + 6].max() >= 1.1 * c0, r20_5=h[i + 1:i + 6].max() >= 1.2 * c0,
                r10_10=h[i + 1:i + 11].max() >= 1.1 * c0, r20_10=h[i + 1:i + 11].max() >= 1.2 * c0, f10=fail, ret10=100 * (c[i + 10] / c0 - 1))


def summ(rows):
    rows = [r for r in rows if r]
    n = len(rows)
    if not n:
        return dict(n=0)
    pc = lambda k: round(100 * sum(r[k] for r in rows) / n)
    return dict(n=n, win5=pc("w5"), win10=pc("w10"), ran10_in5=pc("r10_5"), ran20_in5=pc("r20_5"), ran10_in10=pc("r10_10"),
                ran20_in10=pc("r20_10"), failed10=pc("f10"), med10=round(float(np.median([r["ret10"] for r in rows])), 1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", required=True)
    ap.add_argument("--stocks", required=True)
    ap.add_argument("--out", required=True)
    a_ = ap.parse_args()
    A = launch.load(a_.bars, a_.stocks)[0]
    L["start_rv"] = 1
    cur = days(A)
    L["start_rv"] = 0
    every = days(A)
    L["start_rv"] = 1
    new = every - cur
    rv = lambda s, i: float(A[s].rv[i])
    date = lambda s, i: A[s].st.dates[i]
    groups = {
        "current (1x+ volume)": cur,
        "new: 0.8-1x": {x for x in new if 0.8 <= rv(*x) < 1},
        "new: 0.5-0.8x": {x for x in new if 0.5 <= rv(*x) < 0.8},
        "new: under 0.5x": {x for x in new if rv(*x) < 0.5},
        "new: all under 1x": new,
        "half days, new (any volume)": {x for x in new if date(*x) in HALF},
        "half days, new, volume x 6.5/3.5 = 1x+": {x for x in new if date(*x) in HALF and rv(*x) * FULL >= 1},
        "half days, current": {x for x in cur if date(*x) in HALF},
    }
    res = {k: summ([outcome(A[s], i) for s, i in v]) for k, v in groups.items()}
    ex = {k: sorted(([s, date(s, i), round(rv(s, i), 2)] for s, i in v), key=lambda r: r[1])[-40:]
          for k, v in groups.items() if k.startswith("half")}
    out = dict(first=min(A[s].st.dates[0] for s in A), last=max(A[s].st.dates[-1] for s in A), stocks=len(A), results=res, half_day_examples=ex)
    json.dump(out, open(a_.out, "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        a = sys.argv
        json.dump(dict(error=traceback.format_exc()[-3000:]), open(a[a.index("--out") + 1], "w"), indent=1)
        raise
