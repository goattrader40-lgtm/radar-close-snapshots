#!/usr/bin/env python3
"""5-minute vs 15-minute buy candle for the EP gap retest under the rule of Dec 5 2026 (a test tool only: nothing live reads it).
The user, Dec 5 2026: "i want to see results 5min vs 15min" (ZS Nov 25 2026: 5 minutes bought $223.53 at 9:50 and was stopped,
15 minutes bought $218.68 at 11:00, +3R).

  python3 scanner/probe_gapretest5.py --bars BARS.json.gz --stocks radar-data/stocks.json --out OUT.json [--raw RAW.json.gz]

  EP day    the 1-EP/GAP rule (EP-GAPUP-BREAKOUT, as scanner/launch.py write_ep_pullback), every session of the last 2 years
  zones     the 10 and the 21 sessions before the EP day (highest close - highest high), each only when the EP day opened over
            its highest high; each zone on its own
  off       the EP day or a later day CLOSES under the zone's highest high, or a day after it OPENS at or under it
  touch     the first session 1-30 after the EP day whose low comes within 0.25 ADR (the EP day's) over the highest high
  BUY       radar/epp.py check_zone5 on the touch day (and its next morning, the 9:30 candle continuation, when the touch day
            did not close under the zone and the next day opened over it): the first candle after a touch that closes above
            the previous candle's high, the last touch candle's high and the zone's highest high; the 9:30 candle a touch only
            after its high; any time of day (not the last candle). Candle = 5 minutes, and 15 minutes: the same touches
  gap day   also the EP day itself (the gap-day retest, 5-minute candles, by 11:05, stop the day's low), for the record
  stop      the lowest low since the first touch; exits as the evening scan's ep_bought (1/3 at +10%, then breakeven, the rest on
            a daily close under the 21 EMA)
"""
import argparse, collections, datetime, gzip, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "radar"))
import launch  # noqa: E402
import epp     # noqa: E402

WIN, SALE = 30, 10.0


def fetch(req):
    import probe_orh
    out = {}
    for date, syms in sorted(req.items()):
        syms = sorted(set(syms))
        for k in range(0, len(syms), 50):
            try:
                B = probe_orh.bars(date, syms[k:k + 50])
            except Exception as e:
                print("bars", date, repr(e), flush=True)
                continue
            for s, bs in B.items():
                out[f"{date} {s}"] = [list(b) for b in sorted(bs)]
    return out


def from_open(a, i):
    c, o, h, lo = a.st.c, a.st.o, a.st.h, a.st.l
    n = c.size
    for j in range(i + 1, n):
        if lo[j] <= lo[i]:
            px = min(lo[i], o[j])
            break
        if c[j] < a.e21[j]:
            px = c[j]
            break
    else:
        return None
    return dict(ret=100 * (px / o[i] - 1), maxg=100 * (h[i:j + 1].max() / o[i] - 1), r20=100 * (c[i + 20] / o[i] - 1) if i + 20 < n else None)


def score(a, k, buy, stop, after):
    """the trade bought at `buy` on day k (stop `stop`); `after` = the 1-minute bars after the buy that day"""
    st, c, h, lo, o = a.st, a.st.c, a.st.h, a.st.l, a.st.o
    n, risk = c.size, buy - stop
    if risk <= 0:
        return None
    first = buy * (1 + SALE / 100)
    sold, parts, out = False, [], None
    for b in after:                                     # the rest of the buy day, minute by minute
        if b[3] <= stop:
            out = (k, stop)
            break
        if not sold and b[2] >= first:
            sold, stop = True, buy
            parts.append(first)
    if out is None:
        for j in range(k + 1, n):
            if lo[j] <= stop:
                out = (j, min(stop, o[j]))
                break
            if not sold and h[j] >= first:
                sold, stop = True, buy
                parts.append(max(first, o[j]))
                if lo[j] <= stop:
                    out = (j, stop)
                    break
            if c[j] < a.e21[j] and (sold or j - k >= 5):
                out = (j, c[j])
                break
    if out is None:
        return None
    x, px = out
    R = ((parts[0] - buy) / 3 + (px - buy) * 2 / 3) / risk if parts else (px - buy) / risk
    # the plain % read: stop or the first close under the 21 EMA
    y, py = None, None
    for b in after:
        if b[3] <= buy - risk:
            y, py = k, buy - risk
            break
    if y is None:
        for j in range(k + 1, n):
            if lo[j] <= buy - risk:
                y, py = j, min(buy - risk, o[j])
                break
            if c[j] < a.e21[j]:
                y, py = j, c[j]
                break
    mg = max([b[2] for b in after] + list(h[k + 1:min(k + 21, n)])) if (after or k + 1 < n) else buy
    return dict(r=R, sold=sold, days=x - k, risk=100 * risk / buy, ret=100 * (py / buy - 1) if py else None,
                maxg20=100 * (mg / buy - 1), r20=100 * (c[k + 20] / buy - 1) if k + 20 < n else None,
                stopped5=bool(any(lo[j] <= buy - risk for j in range(k + 1, min(k + 6, n))) or any(b[3] <= buy - risk for b in after)))


def score3(a, k, buy, stop, after, ema):
    """the user's plan (Dec 5 2026: "cut 1/3 in 3r rest breakeven/trail ema"): 1/3 at +3R, then the stop at the buy price; the
    rest (and, before the 3R sale, all of it) out on the first daily close under the EMA (ema: a.e10 or a.e21) from the day
    after the buy, or at the stop. R = (1/3 x 3R + 2/3 x the exit) / risk; without the sale the whole exit."""
    c, h, lo, o = a.st.c, a.st.h, a.st.l, a.st.o
    n, risk = c.size, buy - stop
    if risk <= 0:
        return None
    t3, sold, out = buy + 3 * risk, False, None
    for b in after:
        if b[3] <= stop:
            out = stop
            break
        if not sold and b[2] >= t3:
            sold, stop = True, buy
    if out is None:
        for j in range(k + 1, n):
            if lo[j] <= stop:
                out = min(stop, o[j])
                break
            if not sold and h[j] >= t3:
                sold, stop = True, buy
                if lo[j] <= stop:
                    out = stop
                    break
            if c[j] < ema[j]:
                out = c[j]
                break
    if out is None:
        return None
    return dict(r3=(3 / 3 + 2 * (out - buy) / 3 / risk) if sold else (out - buy) / risk, sold3=sold)


def vwap_at(bars, end):
    """VWAP of the day at the end of the buy candle (minutes after 9:30)"""
    pv = v = 0.0
    for b in bars:
        if b[0] >= end:
            break
        pv += (b[2] + b[3] + b[4]) / 3 * (b[5] or 0)
        v += b[5] or 0
    return pv / v if v else None


def summ3(xs, key):
    if not xs:
        return None
    R = np.array([x[key] for x in xs])
    eq = np.cumsum(R)
    dd = float((np.maximum.accumulate(np.concatenate([[0], eq])) - np.concatenate([[0], eq])).max())
    srt = np.sort(R)[::-1]
    return dict(n=len(xs), win=round(100 * float(np.mean(R > 0))), avg_r=round(float(R.mean()), 2), total_r=round(float(R.sum()), 1),
                avg_r_without_top5=round(float(srt[5:].mean()), 2) if len(srt) > 5 else None, worst_drop_r=round(dd, 1),
                hit3r=round(100 * float(np.mean([x[key.replace("r3", "sold3")] for x in xs]))))


def summ(xs):
    if not xs:
        return None
    R = np.array([x["r"] for x in xs])
    rets = np.array([x["ret"] for x in xs if x["ret"] is not None])
    mg = np.array([x["maxg20"] for x in xs])
    r20 = np.array([x["r20"] for x in xs if x["r20"] is not None])
    eq = np.cumsum(R)
    dd = float((np.maximum.accumulate(np.concatenate([[0], eq])) - np.concatenate([[0], eq])).max())
    return dict(n=len(xs), win=round(100 * float(np.mean(R > 0))), avg_r=round(float(R.mean()), 2), med_r=round(float(np.median(R)), 2),
                total_r=round(float(R.sum()), 1), worst_drop_r=round(dd, 1), sold10=round(100 * float(np.mean([x["sold"] for x in xs]))),
                risk=round(float(np.median([x["risk"] for x in xs])), 1),
                pct_win=round(100 * float(np.mean(rets > 0))) if rets.size else None, pct_avg=round(float(rets.mean()), 1) if rets.size else None,
                ran10=round(100 * float(np.mean(mg >= 10))), ran20=round(100 * float(np.mean(mg >= 20))),
                stopped5=round(100 * float(np.mean([x["stopped5"] for x in xs]))), avg20d=round(float(r20.mean()), 1) if r20.size else None)


def summ_open(xs):
    xs = [x for x in xs if x]
    if not xs:
        return None
    ret, mg = np.array([x["ret"] for x in xs]), np.array([x["maxg"] for x in xs])
    r20 = np.array([x["r20"] for x in xs if x["r20"] is not None])
    return dict(n=len(xs), win=round(100 * float(np.mean(ret > 0))), avg=round(float(ret.mean()), 1), ran10=round(100 * float(np.mean(mg >= 10))),
                ran20=round(100 * float(np.mean(mg >= 20))), avg20d=round(float(r20.mean()), 1) if r20.size else None)


def zones_of(st, j, adr0):
    zs = []
    for nm, n in (("10 day", 10), ("1 month", 21)):
        hi, hc = float(st.h[max(0, j - n):j].max()), float(st.c[max(0, j - n):j].max())
        if st.o[j] > hi and all(abs(hi - z[0]) > 1e-9 for z in zs):
            zs.append((hi, hc, nm, hi * (1 + epp.GD_TOUCH_ADR * adr0 / 100)))
    return zs


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", required=True)
    ap.add_argument("--stocks", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--raw", default=None)
    a_ = ap.parse_args()
    A, groups, GS, cal, S = launch.load(a_.bars, a_.stocks)
    cfg = json.load(open(os.path.join(HERE, "settings.json")))
    X = cfg["screeners"]["EP-GAPUP-BREAKOUT"]
    first = cal[max(0, len(cal) - 504)]
    cases, gdays, req, counts = [], [], collections.defaultdict(list), collections.Counter()
    for sym, a in A.items():
        st = a.st
        n = st.c.size
        for j in range(40, n - 1):
            if st.dates[j] < first:
                continue
            g = 100 * (st.o[j] / st.c[j - 1] - 1)
            if not (X["gap_pct"] < g and "EP-GAPUP-BREAKOUT" in st.screens(j, cfg)):
                continue
            counts["EP days"] += 1
            adr0 = float(st.adr[j]) if st.adr[j] > 0 else 5.0
            zs = zones_of(st, j, adr0)
            if not zs:
                counts["EP opened under its 10-day high"] += 1
                continue
            gdays.append(dict(sym=sym, j=j, zones=zs, pc=float(st.c[j - 1])))
            req[st.dates[j]].append(sym)
            for z in zs:
                if st.c[j] < z[0]:
                    counts["zone off: the EP day closed under it"] += 1
                    continue
                k = None
                for q in range(j + 1, min(j + 1 + WIN, n)):
                    if st.o[q] <= z[0]:
                        counts["zone off: opened under it before a touch"] += 1
                        break
                    if st.l[q] <= z[3]:
                        k = q
                        break
                    if st.c[q] < z[0]:
                        break
                if k is None:
                    continue
                counts["zone touched"] += 1
                cases.append(dict(sym=sym, j=j, k=k, zone=z, gap=round(g, 1), adr0=adr0))
                req[st.dates[k]].append(sym)
                if k + 1 < n:
                    req[st.dates[k + 1]].append(sym)
    print(json.dumps(counts), "1-minute days", sum(len(v) for v in req.values()), flush=True)
    raw = fetch(req)
    if a_.raw:
        with gzip.open(a_.raw, "wt") as f:
            json.dump(raw, f, separators=(",", ":"))
    VAR = {5: (5, None), 15: (15, None), "5_skip0.25": (5, 0.25), "5_skip0.3": (5, 0.3), "5_skip0.5": (5, 0.5)}
    R = {v: [] for v in VAR}
    res_counts = {v: collections.Counter() for v in VAR}
    for e in cases:
        a, k, z = A[e["sym"]], e["k"], e["zone"]
        st = a.st
        b0 = [tuple(x) for x in raw.get(f"{st.dates[k]} {e['sym']}", [])]
        if not b0:
            for var in R:
                res_counts[var]["no 1-minute bars"] += 1
            continue
        for var, (size, hx) in VAR.items():
            last = 390 - 2 * size                        # not the last candle of the day
            r, day, bars = epp.check_zone5(b0, [z], now_min=None, last_end=last, size=size, hod_adr=hx, adr=e["adr0"]), k, b0
            if not r["buy"] and st.c[k] >= z[0] and k + 1 < st.c.size and st.o[k + 1] > z[0]:
                b1 = [tuple(x) for x in raw.get(f"{st.dates[k + 1]} {e['sym']}", [])]
                cz = epp.carry5(b0, [z], size) if b1 else None
                if b1:
                    r1 = epp.check_zone5(b1, [z], last_end=last, carry=cz, size=size, hod_adr=hx, adr=e["adr0"])
                    if r1["buy"]:
                        lo0 = r["tlow"] if r["tlow"] is not None else z[0]
                        r1["buy"] = r1["buy"][:2] + (min(r1["buy"][2] if r1["buy"][2] is not None else lo0, lo0),) + r1["buy"][3:]
                        r, day, bars = r1, k + 1, b1
            if not r["buy"]:
                res_counts[var]["touched, no buy" if r["touch"] else "no touch in the 1-minute bars"] += 1
                continue
            end, px, stop = r["buy"][0], r["buy"][1], r["buy"][2]
            sc = score(a, day, px, stop, [x for x in bars if x[0] >= end])
            if not sc:
                res_counts[var]["open trade or no risk"] += 1
                continue
            res_counts[var]["BUY"] += 1
            vw = vwap_at(bars, end)
            s10, s21 = score3(a, day, px, stop, [x for x in bars if x[0] >= end], a.e10), score3(a, day, px, stop, [x for x in bars if x[0] >= end], a.e21)
            if not s10 or not s21:
                continue
            sc.update(r3_10=s10["r3"], sold3_10=s10["sold3"], r3_21=s21["r3"], sold3_21=s21["sold3"], over_vwap=bool(vw and px > vw))
            R[var].append(dict(sc, sym=e["sym"], ep=st.dates[e["j"]], zone=z[2], gap=e["gap"], day=st.dates[day],
                                at=epp.hhmm(end - size), buy=round(px, 2), stop=round(stop, 2), cont=day > k))
    # the gap day itself (5 minutes, by 11:05)
    G = []
    for e in gdays:
        a, j = A[e["sym"]], e["j"]
        b0 = [tuple(x) for x in raw.get(f"{a.st.dates[j]} {e['sym']}", [])]
        if not b0:
            continue
        r = epp.check_gapday5(b0, e["zones"], e["pc"])
        if r["buy"]:
            end, px, stop = r["buy"][0], r["buy"][1], r["buy"][2]
            sc = score(a, j, px, stop, [x for x in b0 if x[0] >= end])
            s10, s21 = score3(a, j, px, stop, [x for x in b0 if x[0] >= end], a.e10), score3(a, j, px, stop, [x for x in b0 if x[0] >= end], a.e21)
            if sc and s10 and s21:
                vw = vwap_at(b0, end)
                sc.update(r3_10=s10["r3"], sold3_10=s10["sold3"], r3_21=s21["r3"], sold3_21=s21["sold3"], over_vwap=bool(vw and px > vw))
                G.append(dict(sc, sym=e["sym"], ep=a.st.dates[j], day=a.st.dates[j], at=epp.hhmm(end - 5), buy=round(px, 2), stop=round(stop, 2),
                              zone=r["buy"][6][2], both=len(e["zones"]) > 1))
    by_year = lambda xs: {y: summ([t for t in xs if t["day"][:4] == y]) for y in sorted({t["day"][:4] for t in xs})}
    out = {"made_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "first": first, "last": cal[-1],
           "counts": dict(counts), "counts_5": dict(res_counts[5]), "counts_15": dict(res_counts[15]),
           "buys_5min": summ(R[5]), "buys_15min": summ(R[15]),
           "buys_5min_10day_zone": summ([t for t in R[5] if t["zone"] == "10 day"]), "buys_15min_10day_zone": summ([t for t in R[15] if t["zone"] == "10 day"]),
           "buys_5min_1month_zone": summ([t for t in R[5] if t["zone"] == "1 month"]), "buys_15min_1month_zone": summ([t for t in R[15] if t["zone"] == "1 month"]),
           "by_year_5": by_year(R[5]), "by_year_15": by_year(R[15]),
           "gap_day_5min_by_1105": summ(G),
           "plan3r": {name: {f"{part}_trail{e}": summ3([x for x in xs if part == "all" or (part == "over_vwap") == x["over_vwap"]], f"r3_{e}")
                             for part in ("all", "over_vwap", "under_vwap") for e in ("10", "21")}
                      for name, xs in (("after_ep_5min", R[5]), ("after_ep_15min", R[15]), ("after_ep_5min_10day_zone", [x for x in R[5] if x["zone"] == "10 day"]),
                                       ("after_ep_15min_10day_zone", [x for x in R[15] if x["zone"] == "10 day"]), ("gap_day_5min", G))},
           "gap_day_by_zone": {f"{zn}{'' if b is None else (' (both zones)' if b else ' (one zone)')}": {
                                   "plan10pct": summ(xs), "trail21": summ3(xs, "r3_21"), "trail10": summ3(xs, "r3_10"),
                                   "trail21_over_vwap": summ3([x for x in xs if x["over_vwap"]], "r3_21")}
                               for zn, b in (("10 day", None), ("1 month", None), ("10 day", True))
                               for xs in [[x for x in G if x["zone"] == zn and (b is None or x["both"] == b)]] if xs},
           "plan10pct_by_vwap": {name: {"over_vwap": summ([x for x in xs if x["over_vwap"]]), "under_vwap": summ([x for x in xs if not x["over_vwap"]])}
                                 for name, xs in (("after_ep_5min", R[5]), ("after_ep_15min", R[15]), ("gap_day_5min", G))},
           "skip_near_high_10day_zone": {f"{var}": {"counts": dict(res_counts[var]), "plan10pct": summ(xs), "trail21": summ3(xs, "r3_21"),
                                                     "trail21_touch_day": summ3([x for x in xs if not x["cont"]], "r3_21"),
                                                     "trail21_next_morning": summ3([x for x in xs if x["cont"]], "r3_21")}
                                         for var in R if var != 15 for xs in [[x for x in R[var] if x["zone"] == "10 day"]]},
           "skip_near_high_changed": [dict(sym=a0["sym"], day=a0["day"], at_now=a0["at"], buy_now=a0["buy"], r_now=a0["r3_21"],
                                           at_skip=b0_["at"] if b0_ else None, buy_skip=b0_["buy"] if b0_ else None, r_skip=b0_["r3_21"] if b0_ else None)
                                      for a0 in R[5] if a0["zone"] == "10 day"
                                      for b0_ in [next((x for x in R["5_skip0.3"] if x["sym"] == a0["sym"] and x["ep"] == a0["ep"] and x["zone"] == a0["zone"]), None)]
                                      if not b0_ or (b0_["at"], b0_["day"]) != (a0["at"], a0["day"])][-60:],
           "trades_5": sorted(R[5], key=lambda t: t["day"]), "trades_15": sorted(R[15], key=lambda t: t["day"]),
           "trades_gap_day": sorted(G, key=lambda t: t["day"])}
    print(json.dumps({k: v for k, v in out.items() if not k.startswith("trades")}, indent=1))
    for s_ in ("ZS", "BOX"):
        print(s_, [t for t in R[5] + R[15] if t["sym"] == s_][-4:])
    json.dump(out, open(a_.out, "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
