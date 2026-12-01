#!/usr/bin/env python3
"""Study (test only; the user, Dec 1 2026: NET Nov 27 2026 "supposed to get to start day on november 27th it shows now in
november 30th"; "fix it for half days so we dont miss stuff like cohr"; the EARLY START tag: "ok"; RSI divergence: "test it
lets see results"; "why wulf not in our start day for yesterday"). Every stock of the 2-year bars, every day.

  why        each start-day test with its number for the asked stock-days (WULF Nov 30, NET Nov 27 / 30, COHR Nov 27)
  half       the half days (Jul 3, the day after Thanksgiving, Dec 24): the market's median relative volume on them, and the
             start days the list gains when a half day's volume counts for a full day (x 6.5 / 3.5 hours)
  early      EARLY START candidates: every start-day test passed but the volume (1x) and / or the move (1 ADR, or 4%+ and
             0.8 ADR), by a floor for the move and for the volume: how many a year, how they did, how many became a real
             start day within 5 sessions and how much higher
  rsi        the live start days with and without a bullish RSI divergence before them (RSI 14: a lower low in price, a
             higher low in the RSI), and the same for the start days under 1x volume

  python3 scanner/probe_start2.py --bars BARS.json.gz --stocks stocks.json --out OUT.json
"""
import argparse, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import launch  # noqa: E402

L = launch.L
HALF = {"2024-07-03", "2024-11-29", "2024-12-24", "2025-07-03", "2025-11-28", "2025-12-24", "2026-11-27", "2026-12-24"}
FULL = 6.5 / 3.5
MINN = 100
ASK = [("WULF", "2026-11-30"), ("NET", "2026-11-27"), ("NET", "2026-11-30"), ("COHR", "2026-11-27")]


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
    if i + 20 >= c.size:
        return None
    c0 = c[i]
    return dict(w10=c[i + 10] > c0, r20_10=h[i + 1:i + 11].max() >= 1.2 * c0, r10_10=h[i + 1:i + 11].max() >= 1.1 * c0,
                r20_20=h[i + 1:i + 21].max() >= 1.2 * c0, f5=any(c[k] < l[i] for k in range(i + 1, i + 6)),
                f10=any(c[k] < l[i] and c[k] < a.e21[k] for k in range(i + 1, i + 11)), ret20=100 * (c[i + 20] / c0 - 1))


def summ(A, keys):
    rows = [r for r in (outcome(A[s], i) for s, i in keys) if r]
    n = len(rows)
    if not n:
        return dict(all=len(keys), n=0)
    pc = lambda k: round(100 * sum(r[k] for r in rows) / n)
    return dict(all=len(keys), n=n, win10=pc("w10"), ran10_in10=pc("r10_10"), ran20_in10=pc("r20_10"), ran20_in20=pc("r20_20"),
                failed5=pc("f5"), failed10=pc("f10"), avg20=round(float(np.mean([r["ret20"] for r in rows])), 1),
                med20=round(float(np.median([r["ret20"] for r in rows])), 1))


def rsi14(c, n=14):
    d = np.diff(c)
    up, dn = np.where(d > 0, d, 0.0), np.where(d < 0, -d, 0.0)
    out = np.full(c.size, np.nan)
    if c.size <= n + 1:
        return out
    au, ad = up[:n].mean(), dn[:n].mean()
    out[n] = 100 - 100 / (1 + au / ad) if ad > 0 else 100.0
    for k in range(n, d.size):
        au, ad = (au * (n - 1) + up[k]) / n, (ad * (n - 1) + dn[k]) / n
        out[k + 1] = 100 - 100 / (1 + au / ad) if ad > 0 else 100.0
    return out


def divergence(a, i, look=40, wing=3, recent=12):
    """a bullish RSI divergence before bar i: the last two swing lows (a low under the `wing` lows on each side; the right
    side may be cut by bar i) of the `look` sessions before it, the later one within `recent` sessions: its low is lower, its
    RSI higher. Returns (divergence, the RSI at the later low) or (False, None) without two swing lows"""
    l, r = a.st.l, a._rsi
    piv = []
    for k in range(max(wing + 15, i - look), i):
        lo, hi = max(0, k - wing), min(i, k + wing + 1)       # bars up to the start day itself
        if l[k] <= l[lo:hi].min() and not np.isnan(r[k]):
            if piv and k - piv[-1] <= wing:                    # two equal lows side by side: keep the later
                piv[-1] = k
            else:
                piv.append(k)
    if len(piv) < 2 or i - piv[-1] > recent:
        return False, None
    p1, p2 = piv[-2], piv[-1]
    return bool(l[p2] < l[p1] and r[p2] > r[p1]), float(r[p2])


def why(a, i):
    st, c = a.st, a.st.c
    n = L["start_down_look"]
    adr = float(st.adr[i])
    need = min(L["start_adr"] * adr, max(L["start_pct"], L["start_pct_adr"] * adr))
    return dict(date=st.dates[i], close=float(c[i]), prev_close=float(c[i - 1]), open=float(st.o[i]), high=float(st.h[i]), low=float(st.l[i]),
                chg_pct=round(float(a.chg[i]), 2), adr_pct=round(adr, 2), move_adrs=round(float(a.chg[i]) / adr, 2), move_needed_pct=round(need, 2),
                move_ok=bool(a.start_move(i)), gap_pct=round(float(a.gap[i]), 2), rel_vol=round(float(a.rv[i]), 2), rel_vol_ok=bool(a.rv[i] >= L["start_rv"]),
                volume=float(st.v[i]), close_in_range=round(float(a.clpos[i]), 2), top_half_ok=bool(a.clpos[i] >= L["min_clpos"]),
                ema21=round(float(a.e21[i]), 2), ema50=round(float(a.e50[i]), 2), over_ema21=bool(c[i] > a.e21[i]),
                day_before_under_21_or_50=bool(c[i - 1] < a.e21[i - 1] or c[i - 1] < a.e50[i - 1]),
                closes_under_21_of_last=int(sum(1 for k in range(i - n, i) if c[k] < a.e21[k])), closes_under_needed=L["start_down"],
                ema21_falling=bool(a.e21[i - 1] < a.e21[i - 1 - n]), red_candle_inside=bool(a.red_inside(i)), liquid=bool(a.liquid[i]),
                over_low52_pct=round(100 * (float(c[i]) / float(st.low52[i]) - 1), 1), low52_ok=bool(c[i] >= st.low52[i] * (1 + L["min_above_low52"] / 100)),
                vol_avg20_before=round(float(st.v[i - 20:i].mean())), vol_avg20_with_today=round(float(st.v[i - 19:i + 1].mean())),
                vol_avg50_before=round(float(st.v[i - 50:i].mean())), vol_avg50_with_today=round(float(st.v[i - 49:i + 1].mean())),
                rel_vol_50_before=round(float(st.v[i] / st.v[i - 50:i].mean()), 2), rel_vol_50_with_today=round(float(st.v[i] / st.v[i - 49:i + 1].mean()), 2),
                start_raw=bool(a.start_raw(i)), start_day=bool(a.start_day(i)), rsi=round(float(a._rsi[i]), 1), divergence=divergence(a, i))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", required=True)
    ap.add_argument("--stocks", required=True)
    ap.add_argument("--out", required=True)
    a_ = ap.parse_args()
    A = launch.load(a_.bars, a_.stocks)[0]
    for a in A.values():
        a._rsi = rsi14(a.st.c)
        a._rv0 = a.rv.copy()
    date = lambda s, i: A[s].st.dates[i]
    base = dict(start_rv=L["start_rv"], start_adr=L["start_adr"], start_pct=L["start_pct"], start_pct_adr=L["start_pct_adr"])
    cur = days(A)
    out = dict(first=min(a.st.dates[0] for a in A.values()), last=max(a.st.dates[-1] for a in A.values()), stocks=len(A), rules=base)
    years = len({d for a in A.values() for d in a.st.dates[max(a.start, 1):]}) / 252

    # why
    out["why"] = {}
    for s, d in ASK:
        if s in A and d in A[s].st.pos:
            A[s]._sr = {}
            out["why"][f"{s} {d}"] = why(A[s], A[s].st.pos[d])
        else:
            out["why"][f"{s} {d}"] = "no bar"

    # half days: the market's median relative volume per date (the 12 lowest, to check the calendar), and the gain
    med = {}
    for a in A.values():
        for i in range(max(a.start, 1), a.st.c.size):
            if a.liquid[i] and not np.isnan(a.rv[i]):
                med.setdefault(a.st.dates[i], []).append(float(a.rv[i]))
    med = {d: round(float(np.median(v)), 2) for d, v in med.items() if len(v) >= MINN}
    out["lowest_volume_dates"] = sorted(med.items(), key=lambda x: x[1])[:12]
    out["half_day_median_rv"] = {d: med.get(d) for d in sorted(HALF)}
    for a in A.values():
        for d in HALF:
            if d in a.st.pos:
                a.rv[a.st.pos[d]] = a._rv0[a.st.pos[d]] * FULL
    half = days(A)
    gained = sorted(half - cur, key=lambda x: (date(*x), x[0]))
    out["half"] = dict(now=len(cur), with_half_day_volume=len(half), gained=len(half - cur), lost=len(cur - half),
                       gained_rows=[[s, date(s, i), round(float(A[s]._rv0[i]), 2), round(float(A[s].chg[i]), 1)] for s, i in gained],
                       lost_rows=[[s, date(s, i)] for s, i in sorted(cur - half)],
                       gained_outcome=summ(A, half - cur), half_days_now=summ(A, {x for x in cur if date(*x) in HALF}))
    for a in A.values():
        a.rv[:] = a._rv0

    # the volume vs the 50-day average (the user's TradingView line, Dec 1 2026) in place of the 20-day one
    def roll50(v):
        o = np.full(v.size, np.nan)
        cs = np.concatenate([[0.0], np.cumsum(v)])
        o[50:] = (cs[50:-1] - cs[:-51]) / 50          # the 50 sessions before the day
        return o
    for a in A.values():
        a._sr = {}
        a.rv_start = np.array([(a.st.v[i] / x if x and x > 0 else np.nan) * (launch.HALF_DAY_X if launch.half_day(a.st.dates[i]) else 1) for i, x in enumerate(roll50(a.st.v))])
    v50 = days(A)
    for a in A.values():
        a.rv_start = np.array([a._rv0[i] * launch.HALF_DAY_X if launch.half_day(a.st.dates[i]) else a._rv0[i] for i in range(a._rv0.size)])
        a._sr = {}
    live = days(A)
    out["vol50"] = dict(live_20day=summ(A, live), with_50day=summ(A, v50), only_50day=summ(A, v50 - live), only_20day=summ(A, live - v50),
                        has_50=[f"{s} {d}" for s, d in ASK if s in A and d in A[s].st.pos and (s, A[s].st.pos[d]) in v50])

    # the start days a 0.8x volume rule adds (the move as live), the last 6 sessions, one by one (the user, Dec 1 2026)
    L["start_rv"] = 0.8
    r08 = days(A) - live
    L.update(base)
    for a in A.values():
        a._sr = {}
    cal = sorted({d for a in A.values() for d in a.st.dates[-8:]})[-6:]
    row = lambda s, i: dict(symbol=s, date=date(s, i), close=float(A[s].st.c[i]), chg_pct=round(float(A[s].chg[i]), 1), move_adrs=round(float(A[s].chg[i] / A[s].st.adr[i]), 2),
                            rel_vol=round(float(A[s].rv_start[i]), 2), ema21=round(float(A[s].e21[i]), 2), over_50ema=bool(A[s].st.c[i] > A[s].e50[i]),
                            under_200=bool(A[s].st.c[i] <= A[s].s200[i]), last=float(A[s].st.c[-1]), since_pct=round(100 * (float(A[s].st.c[-1]) / float(A[s].st.c[i]) - 1), 1),
                            low_since=float(A[s].st.l[i:].min()), day_low=float(A[s].st.l[i]), dollar_vol_m=round(float(A[s].st.c[i] * A[s].st.v[i - 20:i].mean() / 1e6)))
    out["recent08"] = dict(sessions=cal, added=sorted((row(s, i) for s, i in r08 if date(s, i) in cal), key=lambda r: (r["date"], -r["rel_vol"])),
                           live_per_day={d: sum(1 for x in live if date(*x) == d) for d in cal})

    # early: all tests but volume / move, by floors
    out["early"] = {}
    for mv_name, mv in (("move 0.5 ADR+", (99, 0, 0.5)), ("move 3%+ and 0.5 ADR+", (99, 3, 0.5)), ("move 4%+ and 0.6 ADR+", (99, 4, 0.6)), ("move as live", None)):
        for vol in (0, 0.5, 0.7, 0.8):
            L.update(base)
            L["start_rv"] = vol
            if mv:
                L["start_adr"], L["start_pct"], L["start_pct_adr"] = mv
            ev = days(A) - cur
            L.update(base)
            for a in A.values():
                a._sr = {}
            # a real start day of the same stock within 5 sessions after it, and how much higher it closed
            later = []
            for s, i in ev:
                k = next((k for k in range(i + 1, min(i + 6, A[s].st.c.size)) if (s, k) in cur), None)
                if k is not None:
                    later.append(100 * (A[s].st.c[k] / A[s].st.c[i] - 1))
            r = summ(A, ev)
            r.update(per_year=round(len(ev) / years), real_start_within_5=len(later),
                     real_start_higher_by_med=round(float(np.median(later)), 1) if later else None,
                     has=[f"{s} {d}" for s, d in ASK if s in A and d in A[s].st.pos and (s, A[s].st.pos[d]) in ev])
            out["early"][f"{mv_name}, volume {vol}x+"] = r

    # rsi divergence
    def split(keys, name):
        dv, nd, none, os_ = set(), set(), set(), set()
        for s, i in keys:
            d, r = divergence(A[s], i)
            (none if r is None else dv if d else nd).add((s, i))
            if r is not None and r < 30:
                os_.add((s, i))
        out["rsi"][name] = {"with divergence": summ(A, dv), "two swing lows, no divergence": summ(A, nd), "no two swing lows": summ(A, none),
                            "the last swing low's RSI under 30": summ(A, os_), "all": summ(A, keys)}
        return dv

    out["rsi"] = {}
    dv = split(cur, "live start days")
    L["start_rv"] = 0
    lowvol = days(A) - cur
    L.update(base)
    for a in A.values():
        a._sr = {}
    split(lowvol, "start days under 1x volume")
    split({x for x in lowvol if A[x[0]]._rv0[x[1]] >= 0.8}, "start days 0.8-1x volume")
    # the divergence by half of the period (does it hold in both?)
    ds = sorted(date(*x) for x in cur)
    mid = ds[len(ds) // 2] if ds else ""
    out["rsi"]["live start days, by half"] = {
        f"to {mid}: with": summ(A, {x for x in dv if date(*x) <= mid}), f"to {mid}: without": summ(A, {x for x in cur - dv if date(*x) <= mid}),
        f"after {mid}: with": summ(A, {x for x in dv if date(*x) > mid}), f"after {mid}: without": summ(A, {x for x in cur - dv if date(*x) > mid})}
    out["rsi"]["examples_with"] = sorted(([s, date(s, i)] for s, i in dv), key=lambda r: r[1])[-25:]
    json.dump(out, open(a_.out, "w"), indent=1)
    print(json.dumps({k: out[k] for k in ("why", "half_day_median_rv")}, indent=1)[:3000])


if __name__ == "__main__":
    try:
        main()
    except Exception:
        import traceback
        a = sys.argv
        json.dump(dict(error=traceback.format_exc()[-3000:]), open(a[a.index("--out") + 1], "w"), indent=1)
        raise
