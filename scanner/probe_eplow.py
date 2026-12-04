#!/usr/bin/env python3
"""The EP day low reclaim study (a test tool only: nothing live reads it). The user, Dec 4 2026: "another one that it
touches ep days low (or goes below), 1st 1hr closes above it and above vwap same day / next day by 1030, i only need one
alert here, reclaim of ep low ... is this even good buy, check test".

  python3 scanner/probe_eplow.py --bars BARS.json.gz --stocks radar-data/stocks.json --out OUT.json [--raw RAW.json.gz]

  EP day    the 1-EP/GAP rule (EP-GAPUP-BREAKOUT, as the gap retest study), every session of the last 2 years
  touch     the first session 1-30 after the EP day whose low comes within 1% over the EP day's low or under it (first
            touch only); "under" = it traded below the EP low that day
  BUY       the first 1-hour candle (9:30, 10:30 ... 3:30; the last one 30 minutes) from the one the touch came in, that
            closes above the EP day's low and above the day's VWAP: on the touch day, or the next day's 9:30-10:30 candle
            (by 10:30). Bought at that candle's close. One buy per EP
  stop      the lowest low since the touch (to the buy)
  exits     as the gap retest study (the evening scan's ep_bought rule): stopped; 1/3 at +10%, then the stop at the buy
            price; the rest on the first daily close under the 21 EMA (from session 6 without the sale)
  also      30-minute candles instead of 1 hour; a first touch that came after a close under the EP low (left out of the main
            read: the EP failed first); by gap size and by depth under the EP low
"""
import argparse, collections, datetime, gzip, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "radar"))
import launch  # noqa: E402
import epp     # noqa: E402
from epp import vwap_lows  # noqa: E402

TOL, WIN, SALE = 1.0, 30, 10.0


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


HOUR = 60


def candles(bars, size):
    """[(start, end, close)] of `size`-minute candles from 9:30, the last one shorter"""
    out = {}
    for b in bars:
        s = (b[0] // size) * size
        out.setdefault(s, []).append(b)
    return [(s, bs[-1][0] + 1, bs[-1][4]) for s, bs in sorted(out.items())]


def reclaim(bars, lvl, size, from_min=0):
    """the first `size`-minute candle starting at or after the candle holding `from_min` that closes over lvl and over
    VWAP: (end minute, price, its index in bars) or None"""
    if not bars:
        return None
    vw, _ = vwap_lows(bars)
    at = {b[0]: i for i, b in enumerate(bars)}
    for s, e, c in candles(bars, size):
        if s + size <= from_min:
            continue
        i = max(at[m] for m in at if m < e)
        if c > lvl and c > vw[i]:
            return e, c, i
    return None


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
    eps, req = [], collections.defaultdict(list)
    for sym, a in A.items():
        st = a.st
        n = st.c.size
        for j in range(40, n - 1):
            if st.dates[j] < first:
                continue
            g = 100 * (st.o[j] / st.c[j - 1] - 1)
            if not (X["gap_pct"] < g and "EP-GAPUP-BREAKOUT" in st.screens(j, cfg)):
                continue
            lvl = float(st.l[j])
            e = dict(sym=sym, j=j, date=st.dates[j], gap=round(g, 1), low=round(lvl, 2), open=from_open(a, j))
            tol = lvl * 1.01
            for q in range(j + 1, min(j + 1 + 30, n)):
                if st.l[q] <= tol:
                    e["k"] = q
                    e["under"] = bool(st.l[q] < lvl)
                    e["depth"] = round(100 * (1 - st.l[q] / lvl), 2)
                    e["closed_under_before"] = bool((st.c[j + 1:q] < lvl).any())
                    break
            if "k" in e:
                req[st.dates[e["k"]]].append(sym)
                if e["k"] + 1 < n:
                    req[st.dates[e["k"] + 1]].append(sym)
            eps.append(e)
    print("EP days", len(eps), "touched the EP low in 30", sum("k" in e for e in eps),
          "1-minute days", sum(len(v) for v in req.values()), flush=True)
    raw = fetch(req)
    if a_.raw:
        with gzip.open(a_.raw, "wt") as f:
            json.dump(raw, f, separators=(",", ":"))
    res = {}
    for size in (HOUR, 30):
        trades, counts = [], collections.Counter()
        for e in eps:
            if "k" not in e:
                continue
            a, k = A[e["sym"]], e["k"]
            st = a.st
            b0 = [tuple(x) for x in raw.get(f"{st.dates[k]} {e['sym']}", [])]
            if not b0:
                counts["no 1-minute bars"] += 1
                continue
            lvl = e["low"]
            t0 = next((b[0] for b in b0 if b[3] <= lvl * 1.01), None)
            if t0 is None:
                counts["no touch in the 1-minute bars"] += 1
                continue
            r, day, bars = reclaim(b0, lvl, size, t0), k, b0
            if r is None and k + 1 < st.c.size:
                b1 = [tuple(x) for x in raw.get(f"{st.dates[k + 1]} {e['sym']}", [])]
                r1 = reclaim([b for b in b1 if b[0] < 60], lvl, size) if b1 else None
                if r1 is not None and r1[0] <= 60:
                    r, day, bars = r1, k + 1, b1
            if r is None:
                counts["no reclaim by 10:30 the next day"] += 1
                continue
            end, px, i = r
            if day == k:                                 # the lowest low from the touch to the buy
                stop = min(b[3] for b in b0 if t0 <= b[0] < end)
            else:
                stop = min(min(b[3] for b in b0 if b[0] >= t0), min(b[3] for b in bars if b[0] < end))
            sc = score(a, day, px, stop, [x for x in bars if x[0] >= end])
            if not sc:
                counts["open trade / no risk"] += 1
                continue
            counts["BUY"] += 1
            trades.append(dict(sc, sym=e["sym"], ep=e["date"], gap=e["gap"], day=st.dates[day], at=epp.hhmm(end), buy=px, stop=stop,
                               next_day=day > k, under=e["under"], depth=e["depth"], failed_first=e["closed_under_before"],
                               days_after=k - e["j"]))
        main_ = [t for t in trades if not t["failed_first"]]
        by_year = collections.defaultdict(list)
        for t in main_:
            by_year[t["day"][:4]].append(t)
        res["1h" if size == HOUR else "30min"] = {
            "counts": dict(counts),
            "all_buys": summ(trades),
            "main_read (no close under the EP low before the touch)": summ(main_),
            "touch_only (low within 1% over, not under)": summ([t for t in main_ if not t["under"]]),
            "went_under": summ([t for t in main_ if t["under"]]),
            "under_0_3pct": summ([t for t in main_ if t["under"] and t["depth"] <= 3]),
            "under_3pct_plus": summ([t for t in main_ if t["under"] and t["depth"] > 3]),
            "same_day": summ([t for t in main_ if not t["next_day"]]),
            "next_day_by_1030": summ([t for t in main_ if t["next_day"]]),
            "touch_in_1_5_sessions": summ([t for t in main_ if t["days_after"] <= 5]),
            "touch_in_6_30_sessions": summ([t for t in main_ if t["days_after"] > 5]),
            "gap_10plus": summ([t for t in main_ if t["gap"] >= 10]),
            "gap_under_10": summ([t for t in main_ if t["gap"] < 10]),
            "failed_first (closed under the EP low before)": summ([t for t in trades if t["failed_first"]]),
            "by_year": {y: summ(v) for y, v in sorted(by_year.items())},
            "trades": sorted(({kk: (round(v, 2) if isinstance(v, float) else v) for kk, v in t.items()} for t in trades), key=lambda t: t["day"]),
        }
    out = {"made_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "first": first, "last": cal[-1],
           "ep_days": len(eps), "touched_ep_low_in_30": sum("k" in e for e in eps),
           "baseline_all_ep_days_from_open": summ_open([e["open"] for e in eps]), **res}
    print(json.dumps({k: ({kk: vv for kk, vv in v.items() if kk != "trades"} if isinstance(v, dict) else v) for k, v in out.items()}, indent=1))
    json.dump(out, open(a_.out, "w"), indent=1)


if __name__ == "__main__":
    main()
