#!/usr/bin/env python3
"""The EP pullback plays side by side (a test tool only: nothing live reads it). The user, Dec 5 2026: "did you check 5min
buys if not check compare 10 ema 21 ema gap retest 15min vs 5min, and i want to see with vwap or no vwap".

  python3 scanner/probe_epplays.py --bars BARS.json.gz --stocks stocks.json --raw RAW1.json.gz [...] --out OUT.json
                                   [--request history/NAME.json]   (touch days with no intraday bars, for radar/probe_raw.py)

Every play on the same EP days (the 1-EP/GAP rule EP-GAPUP-BREAKOUT, no biotech / pharma: scanner/launch.py
write_ep_pullback), the last 2 years, each EP day on its own, one try per EP and play (the first touch day), today's live
rules for the daily part:
  p10   10 EMA: sessions 1-10, no close under the floor (EP close - 1.25 ADR) and no trade under the EP low before; the EMA rising;
        touch = low at or under the 10 EMA (last close); READY = touched AND traded under the EP close; BUY = a candle closing
        over the 10 EMA (and VWAP), not under the floor, the EP low held (radar/epp.py check)
  p21   21 EMA: sessions 1-30, no trade under the close before the EP day (the gap line) before; the EMA rising; touch = low
        within 1% over the 21 EMA or in the gap zone; BUY = a candle closing above the previous candle's high and the last
        touch candle's close (radar/epp.py check21; live has no VWAP test)
  pgr   gap retest: the EP day opened over the highest high of the 10 sessions before it; sessions 1-30, the gap line held
        before; touch = low within 1% over that level; BUY as p21 (check21 with the level, no gap zone)
  p50   50 / 200 retest (scanner/probe_ep50.py): the EP day closed over both after a close under either; sessions 1-10;
        line = the higher one; touch = low within 1% over it; BUY = a candle closing above the previous candle's high, the
        last touch candle's close and the line (and VWAP: the live retest's check_level15); off 1.5 ADR under the line
Each play's buy is read with 15-minute and 5-minute candles, with and without a close over VWAP, and with its own trigger
or "HH" (the user, Dec 5 2026: the candle has to clear the previous candle's high and the touched candle's high: a close
above both, the play's other tests kept); no buy in the last 15
minutes (3:45-4:00); not modelled: p21 / pgr's next-morning continuation and the 3:45 PM backups.
Stop = the day's low at the buy. Exits (the user, Dec 5 2026): 1/3 at +3R, then the stop at the buy price, the rest on the
first daily close under the 21 EMA (from session 6 without the sale). The live combination of each play is checked
against radar/epp.py on every touch day (the 'same_as_live' counts)."""
import argparse, collections, gzip, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "radar"))
import launch  # noqa: E402
import epp     # noqa: E402
from epp import vwap_lows  # noqa: E402
import probe_ep50 as P50  # noqa: E402

LAST_MIN = 375                      # no buy candle that ends after 3:45... a candle has to START before 3:45
SALE_R = 3.0
LIVE = {"p10": (15, True), "p21": (15, False), "pgr": (15, False), "p50": (15, True)}


def candles(bars, size):
    c = {}
    for j, b in enumerate(bars):
        w = b[0] // size
        if w not in c:
            c[w] = [b[1], b[2], b[3], b[4], j]
        else:
            c[w][1] = max(c[w][1], b[2]); c[w][2] = min(c[w][2], b[3]); c[w][3] = b[4]; c[w][4] = j
    return c


def buy10(bars, level, c0, l0, floor, size, use_vw, hh=False):
    """epp.check play 10, any candle size, VWAP on / off: (end minute, price, stop) | 'off' | None. hh: the user's trigger
    (Dec 5 2026): the candle also closes above the previous candle's high and above the last touch candle's high"""
    vw, lows = vwap_lows(bars)
    jt = next((j for j, b in enumerate(bars) if b[3] <= level), None)
    jd = next((j for j, b in enumerate(bars) if b[3] < c0), None)
    if jt is None or jd is None:
        return None
    j0 = max(jt, jd)
    if lows[j0] < l0:
        return "off"
    cd = candles(bars, size)
    touch_hi = None
    for w in sorted(cd):
        o, h, lo, c, j = cd[w]
        prev = cd.get(w - 1)
        ok_hh = not hh or (prev is not None and touch_hi is not None and c > prev[1] and c > touch_hi)
        if lo <= level:
            th = h
        else:
            th = None
        if w * size >= LAST_MIN:
            break
        if j < j0:
            if th is not None:
                touch_hi = th
            continue
        if lows[j] < l0:
            return "off"
        if c > level and (not use_vw or c > vw[j]) and c > lows[j] and c >= floor and ok_hh:
            return ((w + 1) * size, c, lows[j])
        if th is not None:
            touch_hi = th
    return "off" if lows[-1] < l0 else None


def buy21(bars, level, gap_top, gap_line, size, use_vw, tol=epp.TOL21, hh=False):
    """epp.check21 without the continuation, any candle size, VWAP on / off"""
    vw, lows = vwap_lows(bars)
    t = level * (1 + tol / 100)
    inr = lambda lo: lo <= t or (gap_top is not None and lo <= gap_top)
    jt = next((j for j, b in enumerate(bars) if inr(b[3])), None)
    if jt is None or lows[jt] < gap_line:
        return "off" if lows[-1] < gap_line else None
    c = candles(bars, size)
    last_touch = None
    for w in sorted(c):
        o, h, lo, cl, j = c[w]
        if lows[j] < gap_line:
            return "off"
        prev = c.get(w - 1)
        if (last_touch is not None and prev is not None and w * size < LAST_MIN and cl > prev[1] and cl > last_touch
                and (not use_vw or cl > vw[j])):
            return ((w + 1) * size, cl, lows[j])
        if inr(lo):
            last_touch = h if hh else cl
    return "off" if lows[-1] < gap_line else None


def buy50(bars, level, top, bottom, size, use_vw, hh=False):
    """epp.check_level15, any candle size, VWAP on / off"""
    vw, lows = vwap_lows(bars)
    c = candles(bars, size)
    last_touch = None
    for w in sorted(c):
        o, h, lo, cl, j = c[w]
        if bottom and lows[j] < bottom:
            return "off"
        prev = c.get(w - 1)
        if (last_touch is not None and prev is not None and w * size < LAST_MIN and cl > prev[1] and cl > last_touch
                and cl > level and (not use_vw or cl > vw[j])):
            return ((w + 1) * size, cl, lows[j])
        if lo <= top:
            last_touch = h if hh else cl
    return "off" if bottom and lows[-1] < bottom else None


def live_same(play, bars, args, got):
    """the live function's buy on the same bars (15-minute candles, the live VWAP rule) vs ours"""
    if play == "p10":
        r = epp.check(bars, "10", args["level"], args["c0"], args["l0"], floor=args["floor"])
        live = (r["buy"][0], r["buy"][1]) if r["buy"] else None
    elif play in ("p21", "pgr"):
        r = epp.check21(bars, args["level"], args["gap_top"], args["gap_line"])
        live = (r["buy"][0], r["buy"][1]) if r["buy"] and not r["buy"][5].startswith("15-minute candle, the morning") else None
    else:
        r = epp.check_level15(bars, args["level"], args["top"], args["bottom"])
        live = (r["buy"][0], r["buy"][1]) if r["buy"] else None
    ours = (got[0], got[1]) if isinstance(got, tuple) else None
    return live == ours


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", required=True)
    ap.add_argument("--stocks", required=True)
    ap.add_argument("--raw", nargs="*", default=[])
    ap.add_argument("--out", required=True)
    ap.add_argument("--request", default=None)
    a_ = ap.parse_args()
    P50.SALE_R = SALE_R
    A, groups, GS, cal, S = launch.load(a_.bars, a_.stocks)
    cfg = json.load(open(os.path.join(HERE, "settings.json")))
    X = cfg["screeners"]["EP-GAPUP-BREAKOUT"]
    PP = dict(e10_max_sessions=10, e10_floor_adr=1.25, e21_max_sessions=30, max_gap_pct=None, skip_industries=["Biotechnology", "Pharmaceuticals"])
    PP.update({k: v for k, v in (cfg.get("ep_pullback") or {}).items() if not k.startswith("_")})
    ind = {r["symbol"]: r.get("industry") for r in json.load(open(a_.stocks))}
    skip = set(PP["skip_industries"] or [])
    first = cal[max(0, len(cal) - 504)]
    raw = P50.load_raw(a_.raw)
    print("intraday stock-days loaded", len(raw), flush=True)
    tries, need = [], collections.defaultdict(set)
    neps = 0
    for sym, a in A.items():
        if ind.get(sym) in skip:
            continue
        st = a.st
        n = st.c.size
        for j in range(201, n - 1):
            if st.dates[j] < first:
                continue
            g = 100 * (st.o[j] / st.c[j - 1] - 1)
            if not (X["gap_pct"] < g and (PP["max_gap_pct"] is None or g <= PP["max_gap_pct"]) and "EP-GAPUP-BREAKOUT" in st.screens(j, cfg)):
                continue
            neps += 1
            C0, L0, PC = float(st.c[j]), float(st.l[j]), float(st.c[j - 1])
            GB = float(max(st.o[j - 1], st.c[j - 1]))
            GT = max(GB, min(float(st.h[j - 1]), L0))
            adr0 = float(st.adr[j]) if st.adr[j] > 0 else 5.0
            floor = C0 * (1 - PP["e10_floor_adr"] * adr0 / 100)
            base = dict(sym=sym, ep=st.dates[j], j=j)
            # p10
            for q in range(j + 1, min(j + 1 + PP["e10_max_sessions"], n)):
                if st.l[q] <= a.e10[q - 1]:
                    if a.e10[q - 1] > a.e10[q - 2]:
                        tries.append(dict(base, play="p10", q=q, args=dict(level=float(a.e10[q - 1]), c0=C0, l0=L0, floor=floor)))
                    break
                if st.c[q] < floor or st.l[q] < L0:
                    break
            # p21
            for q in range(j + 1, min(j + 1 + PP["e21_max_sessions"], n)):
                if st.l[q] <= a.e21[q - 1] * (1 + epp.TOL21 / 100) or st.l[q] <= GT:
                    if a.e21[q - 1] > a.e21[q - 2]:
                        tries.append(dict(base, play="p21", q=q, args=dict(level=float(a.e21[q - 1]), gap_top=GT, gap_line=PC)))
                    break
                if st.l[q] < PC:
                    break
            # pgr
            lvl = float(st.h[j - 10:j].max())
            if st.o[j] > lvl:
                for q in range(j + 1, min(j + 1 + PP["e21_max_sessions"], n)):
                    if st.l[q] <= lvl * (1 + epp.TOLGR / 100):
                        tries.append(dict(base, play="pgr", q=q, args=dict(level=lvl, gap_top=None, gap_line=PC)))
                        break
                    if st.l[q] < PC:
                        break
            # p50
            e50p, s200p = float(a.e50[j - 1]), float(a.s200[j - 1])
            if (st.c[j - 1] < e50p or st.c[j - 1] < s200p) and st.c[j] > a.e50[j] and st.c[j] > a.s200[j]:
                for q in range(j + 1, min(j + 1 + P50.WIN, n)):
                    L = P50.line_of(a, q, "higher")
                    if st.l[q] <= L * (1 + P50.TOL / 100):
                        tries.append(dict(base, play="p50", q=q, args=dict(level=L, top=L * (1 + P50.TOL / 100),
                                                                            bottom=L * (1 - P50.DEPTH_ADR * float(st.adr[j]) / 100))))
                        break
                    if st.c[q] < L * (1 - P50.FAIL_ADR * float(st.adr[j]) / 100):
                        break
    for t in tries:
        need[A[t["sym"]].st.dates[t["q"]]].add(t["sym"])
    missing = {d: sorted(s for s in syms if f"{d} {s}" not in raw) for d, syms in need.items()}
    missing = {d: s for d, s in missing.items() if s}
    nmiss = sum(len(s) for s in missing.values())
    print("EP days", neps, "| touch days by play", dict(collections.Counter(t["play"] for t in tries)), "| without intraday bars", nmiss, flush=True)
    if a_.request:
        json.dump(dict(sorted(missing.items())), open(a_.request, "w"), indent=0)
    res, same = {}, collections.Counter()
    for play in ("p10", "p21", "pgr", "p50"):
        res[play] = {}
        for size, use_vw, hh in [(sz, v, t) for t in (False, True) for sz in (15, 5) for v in (True, False)]:
            if True:
                T, cnt = [], collections.Counter()
                for t in tries:
                    if t["play"] != play:
                        continue
                    a = A[t["sym"]]
                    bars = raw.get(f"{a.st.dates[t['q']]} {t['sym']}")
                    if not bars:
                        cnt["no intraday bars"] += 1
                        continue
                    bars = sorted(tuple(b) for b in bars if b and 0 <= b[0] < 390)
                    x = t["args"]
                    got = (buy10(bars, x["level"], x["c0"], x["l0"], x["floor"], size, use_vw, hh) if play == "p10"
                           else buy21(bars, x["level"], x["gap_top"], x["gap_line"], size, use_vw,
                                      epp.TOLGR if play == "pgr" else epp.TOL21, hh) if play in ("p21", "pgr")
                           else buy50(bars, x["level"], x["top"], x["bottom"], size, use_vw, hh))
                    if (size, use_vw) == LIVE[play] and not hh:
                        same[(play, live_same(play, bars, x, got))] += 1
                    if not isinstance(got, tuple):
                        cnt["off" if got == "off" else "no buy"] += 1
                        continue
                    after = [b for b in bars if b[0] >= got[0]]
                    sc = P50.score(a, t["q"], got[1], got[2], after)
                    if sc:
                        sc.update(sym=t["sym"], ep=t["ep"], day=a.st.dates[t["q"]], minute=got[0])
                        T.append(sc)
                        cnt["bought"] += 1
                key = ("HH " if hh else "") + f"{size}min {'VWAP' if use_vw else 'no VWAP'}" + (" (live)" if (size, use_vw) == LIVE[play] and not hh else "")
                res[play][key] = dict(counts=dict(cnt), all=P50.summ(T),
                                      by_year={y: P50.summ([x for x in T if x["day"][:4] == y]) for y in sorted({x["day"][:4] for x in T})})
    out = dict(first=first, last=cal[-1], ep_days=neps, missing=nmiss, same_as_live={f"{k[0]} {'same' if k[1] else 'DIFFERENT'}": v for k, v in same.items()},
               plays=res)
    json.dump(out, open(a_.out, "w"), indent=1, default=float)
    print("same as live:", out["same_as_live"])
    for play, r in res.items():
        for k, v in r.items():
            s = v["all"]
            print(play, k, v["counts"], s and (s["n"], s["win"], s["avg_r"], s["total_r"], s["worst_drop_r"]))


if __name__ == "__main__":
    main()
