#!/usr/bin/env python3
"""The 2-year check of an EP 50 EMA / 200 SMA retest buy (a test tool only: nothing live reads it). The user, Dec 5 2026
(FFIV Dec 3 2026 EP day, Dec 4 low $366.42 under its 50 EMA $366.94 and 200 SMA $369.47, closed $395.90): "build some buy
alert for ep/gap days that when they clear 50 ema/200 sma, it could be during the day, or gap out of both of them, to have
retest of 50ema/200 sma within lets say 1-10 days ... logic of buy would work as we have for previous base breakout retest".

  python3 scanner/probe_ep50.py --bars BARS.json.gz --stocks stocks.json --raw RAW1.json.gz [RAW2 ...] --out OUT.json
                                [--request history/ep50.json]   (the stock-days with no intraday bars yet, for radar/probe_raw.py)

  EP day    the 1-EP/GAP rule (EP-GAPUP-BREAKOUT, as the gap retest study), the last 2 years, that closed over BOTH its 50 EMA
            and 200 SMA after a close under either the day before ("crossed in the day", or "gapped over both" when it opened
            over both)
  line      variant "higher": the higher of the 50 EMA and the 200 SMA at the last close (the main read); "lower": the lower
            one; "50": the 50 EMA alone
  touch     a session 1-10 after the EP day whose low comes within 1% over the line (or under it); every such day until a buy
  off       a close 1 ADR under the line, or a low more than 1.5 ADR under it before a buy that day (the retest zone's depth)
  BUY       radar/epp.py check_level15, the live retest's 15-minute buy: the first 15-minute candle after the touch that closes
            above the previous candle's high, the last touch candle's close, the line and VWAP; not the 3:45 candle. Else
            the 3:45 PM backup: still over the line at 3:45 after a touch that day (over or under VWAP, as live)
  stop      the lowest low since the touch (that day)
  exits     as the gap retest study (the evening scan's ep_bought rule): stopped; 1/3 at +10%, then the stop at the buy
            price; the rest on the first daily close under the 21 EMA (from session 6 without the sale)
  baseline  the same EP days bought at the EP day's open (stop the EP day's low, out on the first close under the 21 EMA)
"""
import argparse, collections, gzip, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "radar"))
import launch  # noqa: E402
import epp     # noqa: E402
from epp import vwap_lows  # noqa: E402

TOL, WIN, SALE, DEPTH_ADR, FAIL_ADR = 1.0, 10, 10.0, 1.5, 1.0
BACKUP_MIN = 375                     # 3:45 PM
SALE_R = float(os.environ.get('SALE_R') or 0)   # SALE_R=3: 1/3 sold at +3R (the user, Dec 5 2026), else at +10%


def load_raw(paths):
    out = {}
    for p in paths:
        d = json.load(gzip.open(p))
        d = d.get("bars", d) if isinstance(d, dict) else {}
        for k, v in d.items():
            if isinstance(v, list) and v and isinstance(v[0], list):
                out.setdefault(k, v)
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
    risk = o[i] - lo[i]
    return dict(ret=100 * (px / o[i] - 1), r=(px - o[i]) / risk if risk > 0 else None)


def score(a, k, buy, stop, after):
    """the trade bought at `buy` on day k (stop `stop`); `after` = the 1-minute bars after the buy that day (gap retest study)"""
    c, h, lo, o = a.st.c, a.st.h, a.st.l, a.st.o
    n, risk = c.size, buy - stop
    if risk <= 0:
        return None
    first = buy + SALE_R * risk if SALE_R else buy * (1 + SALE / 100)      # the first sale: +3R (the user's) or +10%
    sold, parts, out = False, [], None
    for b in after:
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
    mg = max([b[2] for b in after] + list(h[k + 1:min(k + 21, n)])) if (after or k + 1 < n) else buy
    return dict(r=R, sold=sold, days=x - k, risk=100 * risk / buy, ret=100 * ((parts[0] / 3 + px * 2 / 3 if parts else px) / buy - 1),
                maxg20=100 * (mg / buy - 1),
                stopped5=bool(any(b[3] <= buy - risk for b in after) or any(lo[j] <= buy - risk for j in range(k + 1, min(k + 6, n)))))


def summ(xs):
    xs = [x for x in xs if x]
    if not xs:
        return None
    R = np.array([x["r"] for x in xs])
    eq = np.concatenate([[0], np.cumsum(R)])
    dd = float((np.maximum.accumulate(eq) - eq).max())
    return dict(n=len(xs), win=round(100 * float(np.mean(R > 0))), avg_r=round(float(R.mean()), 2), med_r=round(float(np.median(R)), 2),
                total_r=round(float(R.sum()), 1), worst_drop_r=round(dd, 1), sold10=round(100 * float(np.mean([x["sold"] for x in xs]))),
                risk=round(float(np.median([x["risk"] for x in xs])), 1), avg_pct=round(float(np.mean([x["ret"] for x in xs])), 1),
                ran10=round(100 * float(np.mean([x["maxg20"] >= 10 for x in xs]))), stopped5=round(100 * float(np.mean([x["stopped5"] for x in xs]))))


def line_of(a, q, variant):
    e, s = float(a.e50[q - 1]), float(a.s200[q - 1])
    return max(e, s) if variant == "higher" else min(e, s) if variant == "lower" else e


def buy_on(bars, L, adr):
    """(minute, price, stop, rule, over_vwap) of the buy on a touch day's 1-minute bars, or None; 'off' when it broke too deep"""
    r = epp.check_level15(bars, L, L * (1 + TOL / 100), L * (1 - DEPTH_ADR * adr / 100))
    if r["buy"]:
        b = r["buy"]
        return dict(minute=b[0], price=b[1], stop=b[2], rule="15m", over_vwap=True)
    if r["off"] or not r["touch"]:
        return "off" if r["off"] else None
    bars = sorted(x for x in bars if x and 0 <= x[0] < 390)
    upto = [x for x in bars if x[0] < BACKUP_MIN]
    if not upto or upto[-1][4] <= L:
        return None
    vw, lows = vwap_lows(upto)
    t = r["touch"][0]
    since = [x[3] for x in upto if x[0] >= t - t % epp.CANDLE]
    if not since:                                # touched only in the last candle: no backup buy
        return None
    stop = min(since)
    return dict(minute=BACKUP_MIN, price=upto[-1][4], stop=stop, rule="3:45", over_vwap=bool(upto[-1][4] > vw[-1]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", required=True)
    ap.add_argument("--stocks", required=True)
    ap.add_argument("--raw", nargs="*", default=[])
    ap.add_argument("--out", required=True)
    ap.add_argument("--request", default=None)
    ap.add_argument("--since", default=None)
    a_ = ap.parse_args()
    A, groups, GS, cal, S = launch.load(a_.bars, a_.stocks)
    cfg = json.load(open(os.path.join(HERE, "settings.json")))
    X = cfg["screeners"]["EP-GAPUP-BREAKOUT"]
    first = a_.since or cal[max(0, len(cal) - 504)]
    raw = load_raw(a_.raw)
    print("intraday stock-days loaded", len(raw), flush=True)
    eps, need = [], collections.defaultdict(set)
    for sym, a in A.items():
        st = a.st
        n = st.c.size
        for j in range(201, n - 1):
            if st.dates[j] < first:
                continue
            g = 100 * (st.o[j] / st.c[j - 1] - 1)
            if not (X["gap_pct"] < g and "EP-GAPUP-BREAKOUT" in st.screens(j, cfg)):
                continue
            e50p, s200p = float(a.e50[j - 1]), float(a.s200[j - 1])
            if not (st.c[j - 1] < e50p or st.c[j - 1] < s200p):
                continue
            if not (st.c[j] > a.e50[j] and st.c[j] > a.s200[j]):
                continue
            ep = dict(sym=sym, j=j, date=st.dates[j], gap=round(g, 1), kind="gapped over both" if st.o[j] > max(e50p, s200p) else "crossed in the day",
                      adr=float(st.adr[j]), open=from_open(a, j), tries={})
            for v in ("higher", "lower", "50"):
                days = []
                for q in range(j + 1, min(j + 1 + WIN, n)):
                    L = line_of(a, q, v)
                    if st.l[q] <= L * (1 + TOL / 100):
                        days.append(q)
                        need[st.dates[q]].add(sym)
                    if st.c[q] < L * (1 - FAIL_ADR * ep["adr"] / 100):
                        break
                ep["tries"][v] = days
            eps.append(ep)
    print("EP days that cleared both lines", len(eps), "| touched (higher line)", sum(bool(e["tries"]["higher"]) for e in eps), flush=True)
    missing = {d: sorted(s for s in syms if f"{d} {s}" not in raw) for d, syms in need.items()}
    missing = {d: s for d, s in missing.items() if s}
    nmiss = sum(len(s) for s in missing.values())
    print("touch days", sum(len(s) for s in need.values()), "| without intraday bars", nmiss, flush=True)
    if a_.request:
        json.dump(dict(sorted(missing.items())), open(a_.request, "w"), indent=0)
    res, trades, examples = {}, collections.defaultdict(list), []
    for v in ("higher", "lower", "50"):
        cnt = collections.Counter()
        for e in eps:
            a, st = A[e["sym"]], A[e["sym"]].st
            for q in e["tries"][v]:
                bars = raw.get(f"{st.dates[q]} {e['sym']}")
                if not bars:
                    cnt["touch day without intraday bars"] += 1
                    break
                L = line_of(a, q, v)
                b = buy_on([tuple(x) for x in bars], L, e["adr"])
                if b == "off":
                    cnt["off: too deep under the line"] += 1
                    break
                if not b:
                    continue
                after = [x for x in sorted(bars) if x[0] >= b["minute"]]
                sc = score(a, q, b["price"], b["stop"], after)
                if sc:
                    sc.update(sym=e["sym"], ep=e["date"], buy_day=st.dates[q], session=q - e["j"], rule=b["rule"], over_vwap=b["over_vwap"],
                              price=round(b["price"], 2), stop=round(b["stop"], 2), line=round(L, 2), kind=e["kind"], gap=e["gap"])
                    trades[v].append(sc)
                    cnt["bought"] += 1
                break
            else:
                cnt["touched, no buy" if e["tries"][v] else "no touch in 10 sessions"] += 1
        T = trades[v]
        res[v] = dict(counts=dict(cnt), all=summ(T), by_rule={r: summ([t for t in T if t["rule"] == r]) for r in ("15m", "3:45")},
                      backup_under_vwap=summ([t for t in T if t["rule"] == "3:45" and not t["over_vwap"]]),
                      by_kind={k: summ([t for t in T if t["kind"] == k]) for k in ("crossed in the day", "gapped over both")},
                      by_session={s: summ([t for t in T if lo <= t["session"] <= hi]) for s, lo, hi in (("1-2", 1, 2), ("3-5", 3, 5), ("6-10", 6, 10))},
                      by_year={y: summ([t for t in T if t["buy_day"][:4] == y]) for y in sorted({t["buy_day"][:4] for t in T})})
    base = [e["open"] for e in eps if e["open"] and e["open"]["r"] is not None]
    out = dict(first=first, last=cal[-1], ep_days=len(eps), touch_days_without_bars=nmiss, variants=res,
               baseline_open=dict(n=len(base), win=round(100 * float(np.mean([b["ret"] > 0 for b in base]))) if base else None,
                                  avg_pct=round(float(np.mean([b["ret"] for b in base])), 1) if base else None,
                                  avg_r=round(float(np.mean([b["r"] for b in base])), 2) if base else None),
               trades={v: trades[v] for v in trades})
    json.dump(out, open(a_.out, "w"), indent=1, default=float)
    for v in res:
        print(v, json.dumps(res[v]["counts"]), json.dumps(res[v]["all"]))
    print("baseline", out["baseline_open"])


if __name__ == "__main__":
    main()
