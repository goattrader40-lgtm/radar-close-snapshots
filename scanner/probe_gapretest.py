#!/usr/bin/env python3
"""The 2-year check of the EP gap retest (a test tool only: nothing live reads it). The user, Dec 3 2026, ZS Nov 23-25 2026:
after an EP / earnings gap, the retest of the gap top is the buy.

  python3 scanner/probe_gapretest.py --bars BARS.json.gz --stocks radar-data/stocks.json --out OUT.json [--raw RAW.json.gz]

  EP day    the 1-EP/GAP rule (EP-GAPUP-BREAKOUT, as scanner/launch.py write_ep_pullback), every session of the last 2 years
  level     the highest high of the 10 sessions before the EP day (ZS: 218.10, Nov 19); the EP day has to open over it
  READY     the first session 1-30 after the EP day whose low comes within 1% over the level (or under it): the touch day,
            first touch only; the gap filled before it (a low under the close before the EP day) = off
  BUY       radar/epp.py check21 on the touch day's 1-minute bars with the level in place of the 21 EMA (no gap zone), the
            gap line = the close before the EP day: the first 15-minute candle that closes above the previous candle's
            high and above the last touch candle's close; the next morning's 9:30 candle continuation (carry21)
  stop      the lowest low since the first touch
  exits     R: stopped; 1/3 at +10%, then the stop at the buy price; the rest on the first daily close under the 21 EMA
            (from session 6 without the sale) - the evening scan's ep_bought rule. Also % to the first close under the 21 EMA
            or the stop, ran 10% / 20% in 20 sessions, the close 20 sessions on
  baseline  the same EP days bought at the open (stop under the EP day's low from the next day, out on the first close under
            the 21 EMA), and the plain gaps of the gap-down base study (950 gaps, 25% won, +2.8% from the open)
"""
import argparse, collections, datetime, gzip, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "radar"))
import launch  # noqa: E402
import epp     # noqa: E402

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
        for j in range(max(12, 40), n - 1):
            if st.dates[j] < first:
                continue
            g = 100 * (st.o[j] / st.c[j - 1] - 1)
            if not (X["gap_pct"] < g and "EP-GAPUP-BREAKOUT" in st.screens(j, cfg)):
                continue
            lvl, pc = float(st.h[j - 10:j].max()), float(st.c[j - 1])
            e = dict(sym=sym, j=j, date=st.dates[j], gap=round(g, 1), level=round(lvl, 2), pc=round(pc, 2),
                     over=bool(st.o[j] > lvl), open=from_open(a, j))
            if e["over"]:
                tol = lvl * (1 + TOL / 100)
                for q in range(j + 1, min(j + 1 + WIN, n)):
                    if st.l[q] <= tol:
                        e["k"] = q
                        e["filled_first"] = bool(st.l[q] < pc and st.o[q] < pc)   # opened under the gap line: off at once
                        break
                    if st.l[q] < pc:
                        e["off"] = st.dates[q]
                        break
                if "k" in e:
                    req[st.dates[e["k"]]].append(sym)
                    if e["k"] + 1 < n:
                        req[st.dates[e["k"] + 1]].append(sym)
            eps.append(e)
    print("EP days", len(eps), "over the level", sum(e["over"] for e in eps), "touched", sum("k" in e for e in eps),
          "1-minute days", sum(len(v) for v in req.values()), flush=True)
    raw = fetch(req)
    if a_.raw:
        with gzip.open(a_.raw, "wt") as f:
            json.dump(raw, f, separators=(",", ":"))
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
        r = epp.check21(b0, e["level"], None, e["pc"])
        day, bars = k, b0
        if not r["buy"] and not r["off"] and r["ready"] and k + 1 < st.c.size:      # the next morning (continuation, or a new touch)
            b1 = [tuple(x) for x in raw.get(f"{st.dates[k + 1]} {e['sym']}", [])]
            if b1:
                low0 = min(x[3] for x in b0 if x[0] >= r["ready"][0])
                r1 = epp.check21(b1, e["level"], None, e["pc"], prior_low=low0, carry=epp.carry21(b0, e["level"], None))
                if r1["buy"] or r1["off"]:
                    r, day, bars = r1, k + 1, b1
        e["ready"] = epp.hhmm(r["ready"][0]) if r["ready"] else None
        if r["off"] and not r["buy"]:
            counts["off: the gap filled"] += 1
            e["result"] = "off"
            continue
        if not r["ready"]:
            counts["no READY in the 1-minute bars"] += 1
            continue
        if not r["buy"]:
            counts["READY, no BUY"] += 1
            e["result"] = "no buy"
            continue
        end, px, stop = r["buy"][0], r["buy"][1], r["buy"][2]
        sc = score(a, day, px, stop, [x for x in bars if x[0] >= end])
        if not sc:
            counts["open trade"] += 1
            continue
        counts["BUY"] += 1
        e.update(result="buy", buy_day=st.dates[day], buy_at=epp.hhmm(end), buy=round(px, 2), stop=round(stop, 2), cont=day > k, **{"t_" + kk: v for kk, v in sc.items()})
        trades.append(dict(sc, sym=e["sym"], ep=e["date"], gap=e["gap"], day=st.dates[day], at=epp.hhmm(end), buy=px, stop=stop, cont=day > k))
    over = [e for e in eps if e["over"]]
    by_year = collections.defaultdict(list)
    for t in trades:
        by_year[t["day"][:4]].append(t)
    out = {"made_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "first": first, "last": cal[-1],
           "ep_days": len(eps), "opened_over_level": len(over), "touched_in_30": sum("k" in e for e in over),
           "off_before_touch": sum(1 for e in over if "off" in e), "counts": dict(counts),
           "retest_buys": summ(trades), "retest_buys_same_day": summ([t for t in trades if not t["cont"]]),
           "retest_buys_next_morning": summ([t for t in trades if t["cont"]]),
           "retest_buys_gap_10plus": summ([t for t in trades if t["gap"] >= 10]),
           "by_year": {y: summ(v) for y, v in sorted(by_year.items())},
           "baseline_same_ep_days_from_open": summ_open([e["open"] for e in over]),
           "baseline_ep_days_with_retest_buy_from_open": summ_open([e["open"] for e in over if e.get("result") == "buy"]),
           "trades": sorted(({k: (round(v, 2) if isinstance(v, float) else v) for k, v in t.items()} for t in trades), key=lambda t: t["day"])}
    print(json.dumps({k: v for k, v in out.items() if k != "trades"}, indent=1))
    zs = [e for e in eps if e["sym"] == "ZS"]
    print("ZS:", json.dumps([{k: v for k, v in e.items() if k not in ("open",)} for e in zs], default=str)[:3000])
    json.dump(out, open(a_.out, "w"), indent=1)


if __name__ == "__main__":
    main()
