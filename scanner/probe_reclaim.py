#!/usr/bin/env python3
"""Study (test only; the user, Dec 3 2026, LSCC: option A "only 21 ema", the RECLAIM START; the 2-year check). Every stock of the
2-year bars, every day: the plain start days (start_day) next to the reclaim starts (reclaim_start: back over the 21 EMA
within 20 sessions after the stock's newest start day failed, no downtrend needed), with the same outcome measures as
probe_start2.py (ran 10% / 20%+ in 10 / 20 sessions by the high, failed in 5 sessions = a close under the start day's low,
failed in 10 = a close under the low and the 21 EMA, the close 20 sessions later), by half of the period, by the days since the
failure and by the volume, plus the named reclaim starts.

  python3 scanner/probe_reclaim.py --bars BARS.json.gz --stocks stocks.json --out OUT.json
"""
import argparse, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import launch  # noqa: E402
from probe_start2 import outcome, summ  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", required=True)
    ap.add_argument("--stocks", required=True)
    ap.add_argument("--out", required=True)
    a_ = ap.parse_args()
    A = launch.load(a_.bars, a_.stocks)[0]
    plain, rec, info = set(), set(), {}
    for s, a in A.items():
        a._sr = {}
        for i in range(max(a.start, 1), a.st.c.size):
            if a.start_day(i):
                plain.add((s, i))
            elif a.reclaim_start(i):
                rec.add((s, i))
                f = launch.failed_start(a, i)
                info[(s, i)] = f
    date = lambda s, i: A[s].st.dates[i]
    dates = sorted({date(*x) for x in plain | rec})
    mid = dates[len(dates) // 2] if dates else ""
    years = len({d for a in A.values() for d in a.st.dates[max(a.start, 1):]}) / 252
    out = dict(first=min(a.st.dates[0] for a in A.values()), last=max(a.st.dates[-1] for a in A.values()), stocks=len(A),
               years=round(years, 2), rules={k: launch.L[k] for k in launch.L if k.startswith("start")})
    out["plain_start_days"] = summ(A, plain)
    out["reclaim_starts"] = summ(A, rec)
    out["reclaim_per_year"] = round(len(rec) / years, 1) if years else None
    out["by_half"] = {f"to {mid}: plain": summ(A, {x for x in plain if date(*x) <= mid}), f"to {mid}: reclaim": summ(A, {x for x in rec if date(*x) <= mid}),
                      f"after {mid}: plain": summ(A, {x for x in plain if date(*x) > mid}), f"after {mid}: reclaim": summ(A, {x for x in rec if date(*x) > mid})}
    gap = lambda x: x[1] - info[x][1]
    out["reclaim_by_sessions_since_failure"] = {"1-5": summ(A, {x for x in rec if gap(x) <= 5}), "6-10": summ(A, {x for x in rec if 5 < gap(x) <= 10}),
                                                "11-20": summ(A, {x for x in rec if gap(x) > 10})}
    rv = lambda x: float(A[x[0]].rv_start[x[1]])
    out["reclaim_by_volume"] = {"0.8-1x": summ(A, {x for x in rec if rv(x) < 1}), "1-2x": summ(A, {x for x in rec if 1 <= rv(x) < 2}), "2x+": summ(A, {x for x in rec if rv(x) >= 2})}
    out["plain_by_volume"] = {"0.8-1x": summ(A, {x for x in plain if rv(x) < 1}), "1x+": summ(A, {x for x in plain if rv(x) >= 1})}
    # a reclaim after a reclaim (its own start failed too)
    out["reclaim_after_reclaim"] = sum(1 for x in rec if (x[0], info[x][0]) in rec)
    # the named reclaim starts: the newest 60 and the biggest 20-session runs
    rows = []
    for s, i in rec:
        a, (k, j) = A[s], info[(s, i)]
        o = outcome(a, i)
        rows.append(dict(symbol=s, date=date(s, i), close=round(float(a.st.c[i]), 2), chg_pct=round(float(a.chg[i]), 1), rel_vol=round(rv((s, i)), 2),
                         ema21=round(float(a.e21[i]), 2), failed_start=date(s, k), failed_on=date(s, j), sessions_since_failure=i - j,
                         ran20_in20=bool(o["r20_20"]) if o else None, failed5=bool(o["f5"]) if o else None,
                         ret20=round(float(o["ret20"]), 1) if o else None,
                         max20_pct=round(100 * (float(a.st.h[i + 1:i + 21].max()) / float(a.st.c[i]) - 1), 1) if i + 1 < a.st.c.size else None))
    rows.sort(key=lambda r: r["date"])
    out["reclaim_newest"] = rows[-60:]
    out["reclaim_best"] = sorted([r for r in rows if r["max20_pct"] is not None], key=lambda r: -r["max20_pct"])[:20]
    out["reclaim_worst"] = sorted([r for r in rows if r["ret20"] is not None], key=lambda r: r["ret20"])[:15]
    lscc = [r for r in rows if r["symbol"] == "LSCC"]
    out["lscc"] = lscc
    json.dump(out, open(a_.out, "w"), indent=1)
    print(json.dumps({k: out[k] for k in ("plain_start_days", "reclaim_starts", "reclaim_per_year", "lscc")}, indent=1)[:3000])


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        a = sys.argv
        json.dump(dict(error=traceback.format_exc()[-3000:]), open(a[a.index("--out") + 1], "w"), indent=1)
        raise
