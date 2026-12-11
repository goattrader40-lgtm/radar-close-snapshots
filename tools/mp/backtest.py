#!/usr/bin/env python3
"""Market Profile backtest (test only): (1) prior-day value area "80% rule", (2) initial-balance first test fade.
  python3 backtest.py mp_bars.npz out.json
"""
import json, sys
import numpy as np

COST_BP = 2.0   # round trip, basis points


def value_area(day, last, mode="vol", share=0.70):
    """day: [390, 5] cents. Returns (val, vah, poc) in cents or None."""
    n = last + 1
    if n < 200:
        return None
    lo, hi = int(day[:n, 2].min()), int(day[:n, 1].max())
    px = day[0, 0]
    bw = max(1, int(round(px * 0.0002)))           # ~2 bp bins
    nb = (hi - lo) // bw + 1
    prof = np.zeros(nb)
    if mode == "vol":
        for k in range(n):
            v = day[k, 4]
            if v <= 0:
                continue
            a, b = (day[k, 2] - lo) // bw, (day[k, 1] - lo) // bw
            prof[a:b + 1] += v / (b - a + 1)
    else:                                           # TPO: one count per 30-minute period that touched the bin
        for p in range(0, n, 30):
            a = (int(day[p:min(p + 30, n), 2].min()) - lo) // bw
            b = (int(day[p:min(p + 30, n), 1].max()) - lo) // bw
            prof[a:b + 1] += 1
    tot = prof.sum()
    if tot <= 0:
        return None
    if mode == "vol":
        poc = int(prof.argmax())
    else:                                           # TPO POC: the max closest to the middle
        mx = np.flatnonzero(prof == prof.max()); poc = int(mx[np.abs(mx - nb / 2).argmin()])
    a = b = poc; acc = prof[poc]
    while acc < share * tot and (a > 0 or b < nb - 1):
        up = prof[b + 1] if b < nb - 1 else -1
        dn = prof[a - 1] if a > 0 else -1
        if up >= dn:
            b += 1; acc += up
        else:
            a -= 1; acc += dn
    return lo + a * bw, lo + (b + 1) * bw, lo + poc * bw + bw // 2


def walk(day, k0, n, side, entry, stop, target):
    """From minute k0 (first minute AFTER entry) to n-1. side +1 long / -1 short. Stop wins a tie.
    Returns (result 'T'/'S'/'E', exit price, exit minute)."""
    for k in range(k0, n):
        h, l = day[k, 1], day[k, 2]
        if side > 0:
            if stop is not None and l <= stop: return "S", min(stop, day[k, 0]), k
            if h >= target: return "T", target, k
        else:
            if stop is not None and h >= stop: return "S", max(stop, day[k, 0]), k
            if l <= target: return "T", target, k
    return "E", day[n - 1, 3], n - 1


def setup1(day, n, va, trig, stopfrac, tgt):
    """trig 'v5' (first 5-min close inside value), 'c30x2' (two 30-min closes inside), 'c30x1'."""
    val, vah, poc = va
    w = vah - val
    o = day[0, 0]
    if w <= 0 or val <= o <= vah:
        return None
    side = 1 if o < val else -1
    inside = lambda c: val < c < vah
    ke = None
    if trig == "v5":
        for k in range(4, min(n, 330), 5):
            if inside(day[k, 3]): ke = k; break
    else:
        need = 2 if trig == "c30x2" else 1; run = 0
        for k in range(29, min(n, 330), 30):
            run = run + 1 if inside(day[k, 3]) else 0
            if run >= need: ke = k; break
    if ke is None:
        return {"armed": 1}
    entry = day[ke, 3]
    far = vah if side > 0 else val
    near = val if side > 0 else vah
    target = far if tgt == "far" else poc
    if (target - entry) * side <= 0:
        return {"armed": 1}
    stop = None if stopfrac is None else near - side * stopfrac * w
    res, px, kx = walk(day, ke + 1, n, side, entry, stop, target)
    pnl = (px - entry) * side / entry * 1e4 - COST_BP
    risk = None if stop is None else (entry - stop) * side
    return {"armed": 1, "trade": 1, "res": res, "bp": pnl, "R": None if not risk else ((px - entry) * side) / risk,
            "side": side, "min": ke, "hold": kx - ke}


def setup2(day, n, stopf, tgtf, level):
    """Fade the first touch of the IB high / low after 10:30. stop / target as fractions of the IB range."""
    if n < 120:
        return []
    ibh, ibl = int(day[:60, 1].max()), int(day[:60, 2].min())
    r = ibh - ibl
    if r <= 0:
        return []
    out = []
    first = None
    for lv, side in ((ibh, -1), (ibl, 1)):
        kt = None
        for k in range(60, min(n, 360)):
            if (side < 0 and day[k, 1] >= lv) or (side > 0 and day[k, 2] <= lv):
                kt = k; break
        if kt is None:
            continue
        out.append([kt, lv, side])
    out.sort()
    trades = []
    for i, (kt, lv, side) in enumerate(out):
        if level == "first" and i > 0: break
        if level == "second" and i == 0: continue
        entry = lv if (day[kt, 0] - lv) * side >= 0 else day[kt, 0]   # a minute that opens through the level: its open
        stop = lv - side * stopf * r
        target = lv + side * tgtf * r
        # the touch minute: only the stop can count (the low may have come before the touch)
        if (side < 0 and day[kt, 1] >= stop) or (side > 0 and day[kt, 2] <= stop):
            res, px, kx = "S", stop, kt
        else:
            res, px, kx = walk(day, kt + 1, n, side, entry, stop, target)
        pnl = (px - entry) * side / entry * 1e4 - COST_BP
        trades.append({"res": res, "bp": pnl, "R": (px - entry) * side / (stopf * r), "side": side, "min": kt, "hold": kx - kt,
                       "rng_bp": r / entry * 1e4})
    return trades


def summ(ts):
    if not ts:
        return {"n": 0}
    bp = np.array([t["bp"] for t in ts]); res = [t["res"] for t in ts]
    d = {"n": len(ts), "target%": round(100 * res.count("T") / len(ts), 1), "stop%": round(100 * res.count("S") / len(ts), 1),
         "eod%": round(100 * res.count("E") / len(ts), 1), "win%": round(100 * float((bp > 0).mean()), 1),
         "avg_bp": round(float(bp.mean()), 1), "med_bp": round(float(np.median(bp)), 1),
         "pf": round(float(bp[bp > 0].sum() / max(1e-9, -bp[bp < 0].sum())), 2),
         "t": round(float(bp.mean() / (bp.std(ddof=1) / np.sqrt(len(bp)))), 2) if len(bp) > 2 and bp.std() > 0 else None}
    return d


def main():
    z = np.load(sys.argv[1])
    syms, dates, bars, last = [str(s) for s in z["syms"]], [str(d) for d in z["dates"]], z["bars"], z["last"]
    etf = {"SPY", "QQQ", "IWM"}
    grp = lambda s: "ETF" if s in etf else "STOCK"
    half = len(dates) // 2
    res = {"syms": syms, "days": len(dates), "first": dates[0], "last": dates[-1], "s1": {}, "s2": {}}
    vas = {}
    for mode in ("vol", "tpo"):
        for i in range(len(syms)):
            for j in range(len(dates)):
                if last[i, j] >= 0:
                    vas[mode, i, j] = value_area(bars[i, j], int(last[i, j]), mode)
    # setup 1
    for mode in ("vol", "tpo"):
        for trig in ("v5", "c30x1", "c30x2"):
            for stopfrac in (None, 0.0, 0.15, 0.30):
                for tgt in ("far", "poc"):
                    key = f"{mode}|{trig}|stop={stopfrac}|tgt={tgt}"
                    buckets, opens = {}, {}
                    for i, s in enumerate(syms):
                        for j in range(1, len(dates)):
                            if last[i, j] < 0 or vas.get((mode, i, j - 1)) is None: continue
                            n = int(last[i, j]) + 1
                            t = setup1(bars[i, j], n, vas[mode, i, j - 1], trig, stopfrac, tgt)
                            for b in ("ALL", grp(s), s, grp(s) + ("_H1" if j < half else "_H2")):
                                opens.setdefault(b, [0, 0, 0]); opens[b][0] += 1
                                if t: opens[b][1] += 1
                                if t and t.get("trade"):
                                    opens[b][2] += 1; buckets.setdefault(b, []).append(t)
                    res["s1"][key] = {b: dict(summ(buckets.get(b, [])), days=o[0], open_outside=o[1]) for b, o in opens.items()}
    # setup 2
    for level in ("first", "second", "both"):
        for stopf, tgtf in ((0.25, 0.25), (0.10, 0.10), (0.15, 0.30), (0.25, 0.50), (0.50, 0.25), (0.10, 0.25), (0.20, 0.10), (0.5, 0.5)):
            key = f"{level}|stop={stopf}|tgt={tgtf}"
            buckets = {}
            for i, s in enumerate(syms):
                for j in range(len(dates)):
                    if last[i, j] < 0: continue
                    for t in setup2(bars[i, j], int(last[i, j]) + 1, stopf, tgtf, level):
                        for b in ("ALL", grp(s), s, grp(s) + ("_H1" if j < half else "_H2"),
                                  grp(s) + ("_IBH" if t["side"] < 0 else "_IBL")):
                            buckets.setdefault(b, []).append(t)
            res["s2"][key] = {b: summ(v) for b, v in buckets.items()}
    json.dump(res, open(sys.argv[2], "w"), indent=0)
    print("done", len(dates), "days")


if __name__ == "__main__":
    main()
