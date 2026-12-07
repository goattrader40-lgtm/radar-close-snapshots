#!/usr/bin/env python3
"""The FLAT TOP BREAKOUT and its retests on 2 years of history (a test tool only: nothing live reads it).
The user, Dec 6 2026 (PTRN): the agreed rule, then "test it" + the 2-year check, zone 0.25 / 0.5 / 1.5 ADR under the band.

  python3 scanner/probe_flattop.py --bars BARS.json.gz --stocks radar-data/stocks.json --out OUT.json

  flat top   scanner/launch.py flat_top at the close before (3+ tries within 0.25 ADR, a lone wick left out, band = the tries'
             highest close to their highest high), the close at or under the band top
  breakout   the next day trades over the band top (the alert; any volume). Liquid stocks (price $10+, $20M+ and 700K+ a day,
             ADR 3.5%+ at the close before); the live alert takes ADR 4%+ (the "adr4" rows)
             scored as bought at the band top (the open when it opened over it), stop the day's low: 1/3 at +10%, then
             breakeven, the rest out on a close under the 21 EMA (scanner/probe_gapretest5.py score, daily bars)
  retest     after a breakout that CLOSED over the band top, the engine's retest rules on the band (scanner/launch.py
             touch_on with rlv = the band): 1-20 sessions after, no close an ADR under the band bottom, closed 1.25 ADRs over
             the band bottom first, the day's low at or under the band top and 1.5 ADRs under the high since the breakout.
             That day's 1-minute bars: radar/epp.py check_level15 (level = the band bottom, touch = a low at or under the
             band top, off = a low under the zone bottom before a buy) = the 15-minute BUY, stop the low since the touch;
             else the 3:45 PM backup (holding over the band bottom and the 21 EMA, the day's low in the zone): bought at the
             3:45 price, stop the day's low. One buy per breakout. Scored as above with the buy day's 1-minute bars.
  variants   the zone bottom: 0.25 / 0.5 / 1.5 ADR under the band bottom (the top is the band top in all three)
"""
import argparse, collections, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "radar"))
import launch  # noqa: E402
import epp     # noqa: E402
import probe_gapretest5 as P5  # noqa: E402

VARS = (0.25, 0.5, 1.5)
LAST_BAR = 375                       # 3:45 PM


def cat(a, j, e, lo):
    """the 2-year check's own measures (scanner/probe_catalyst.py, the engine's signals): bought at e on day j, low lo"""
    st = a.st
    h, c, n = st.h, st.c, st.c.size
    return dict(ran10=bool(h[j + 1:j + 21].max(initial=0) >= e * 1.1), ran20=bool(h[j + 1:j + 21].max(initial=0) >= e * 1.2),
                fail5=bool((c[j + 1:j + 6] < lo).any()), r20=100 * (c[j + 20] / e - 1) if j + 20 < n else None)


def csum(xs):
    xs = [x for x in xs if "ran10" in x]
    if not xs:
        return None
    r20 = [x["r20"] for x in xs if x["r20"] is not None]
    return dict(n=len(xs), ran10=round(100 * np.mean([x["ran10"] for x in xs])), ran20=round(100 * np.mean([x["ran20"] for x in xs])),
                fail5=round(100 * np.mean([x["fail5"] for x in xs])), med20=round(float(np.median(r20)), 1) if r20 else None)


def summ(xs):
    if not xs:
        return None
    R = np.array([x["r"] for x in xs])
    top1 = np.sort(R)[:max(1, int(len(R) * 0.99))]
    eq = np.cumsum(R)
    dd = float((np.maximum.accumulate(np.concatenate([[0], eq])) - np.concatenate([[0], eq])).max())
    return dict(n=len(xs), win=round(100 * float(np.mean(R > 0))), avg_r=round(float(R.mean()), 2), med_r=round(float(np.median(R)), 2),
                total_r=round(float(R.sum()), 1), avg_r_no_top1pct=round(float(top1.mean()), 2), worst_drop_r=round(dd, 1), sold10=round(100 * float(np.mean([x["sold"] for x in xs]))),
                risk=round(float(np.median([x["risk"] for x in xs])), 1), stopped5=round(100 * float(np.mean([x["stopped5"] for x in xs]))))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", required=True)
    ap.add_argument("--stocks", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-touch-days", type=int, default=6000)
    a_ = ap.parse_args()
    A, groups, GS, cal, S = launch.load(a_.bars, a_.stocks)
    first = cal[max(0, len(cal) - 504)]
    days_in = [d for d in cal if d >= first]
    counts = collections.Counter()
    bos, arms = [], []                 # breakouts; breakouts that closed over the band top (retest candidates)
    for sym, a in A.items():
        st = a.st
        n = st.c.size
        h, l, c, o = st.h, st.l, st.c, st.o
        for j in range(60, n):
            if st.dates[j] < first or not a.liquid20[j - 1]:
                continue
            if h[j] <= c[j - 1]:
                continue
            ft = launch.flat_top(a, j - 1)
            if not ft or not ft.get("wick") or h[j] <= ft["top"]:      # the live alert: a flat top under a lone wick only
                continue
            top, bot, adr = float(ft["top"]), float(ft["bottom"]), float(st.adr[j - 1])
            buy = max(top, float(o[j]))
            x = dict(sym=sym, day=st.dates[j], j=j, top=top, bottom=bot, adr=round(adr, 2), n=ft["n"], wick=ft.get("wick"),
                     gap=bool(o[j] > top), closed_over=bool(c[j] > top), rv=round(float(a.rv[j]), 2),
                     over50=bool(c[j - 1] > a.e50[j - 1]))
            sc = P5.score(a, j, buy, float(l[j]), []) if l[j] < buy else None
            x.update(cat(a, j, float(c[j]), float(l[j])))      # as the engine's signals: bought at the close
            if sc:
                x.update(r=sc["r"], sold=sc["sold"], risk=sc["risk"], stopped5=sc["stopped5"], ret=sc["ret"], maxg20=sc["maxg20"])
            bos.append(x)
            counts["breakouts"] += 1
            if c[j] > top:
                arms.append(x)
    print(json.dumps(counts), flush=True)
    # the retest candidates: the touch days per variant (the zone bottom only changes the off rule and the daily low check)
    req, cand = collections.defaultdict(set), []
    for x in arms:
        a = A[x["sym"]]
        st = a.st
        h, l, c = st.h, st.l, st.c
        f, top, bot = x["j"], x["top"], x["bottom"]
        n = c.size
        for k in range(f + 1, min(f + launch.L["retest_days"] + 1, n)):
            ak = float(st.adr[k - 1]) if st.adr[k - 1] > 0 else 5.0
            if (c[f + 1:k] < bot * (1 - ak / 100)).any():
                break                                       # no longer held (the zone is gone)
            if c[f:k].max() < bot * (1 + 1.25 * ak / 100):
                continue                                    # not armed yet: it hasn't advanced 1.25 ADRs
            need = h[f:k].max() * (1 - 1.5 * ak / 100)
            ztop = min(top, need)
            if l[k] > ztop:
                continue
            cand.append(dict(x=x, k=k, ztop=ztop, adr=ak))
            req[st.dates[k]].add(x["sym"])
            break                                           # the first touch day of each breakout (one buy per breakout)
    counts["retest touch days"] = len(cand)
    ntouch = sum(len(v) for v in req.values())
    print("touch days", ntouch, flush=True)
    raw = P5.fetch({d: sorted(s) for d, s in req.items()}) if ntouch <= a_.max_touch_days else {}
    res = {v: [] for v in VARS}
    rc = {v: collections.Counter() for v in VARS}
    for cd in cand:
        x, k, ztop, ak = cd["x"], cd["k"], cd["ztop"], cd["adr"]
        a = A[x["sym"]]
        st = a.st
        bars = raw.get(f"{st.dates[k]} {x['sym']}")
        for v in VARS:
            zb = x["bottom"] * (1 - v * ak / 100)
            if not bars:
                rc[v]["no 1-minute bars"] += 1
                continue
            r15 = epp.check_level15(bars, x["bottom"], ztop, zb)
            t = None
            if r15["buy"]:
                end, px, stop = r15["buy"][0], r15["buy"][1], r15["buy"][2]
                sc = P5.score(a, k, px, stop, [b for b in bars if b[0] >= end])
                t = dict(how="15-min", time=epp.hhmm(end))
            elif not r15["off"]:
                b345 = [b for b in bars if b[0] < LAST_BAR]
                if b345:
                    px, lo = b345[-1][4], min(b[3] for b in b345)
                    if (x["bottom"] < px <= x["bottom"] * (1 + 1.5 * ak / 100) and px > a.e21[k - 1] and zb <= lo <= ztop):
                        stop = lo
                        sc = P5.score(a, k, px, stop, [b for b in bars if b[0] >= LAST_BAR])
                        t = dict(how="3:45 PM", time="15:45")
            if t is None:
                rc[v]["off (under the zone)" if r15["off"] else "touched, no buy"] += 1
                continue
            if not sc:
                rc[v]["buy, not scored"] += 1
                continue
            rc[v]["buy " + t["how"]] += 1
            res[v].append(dict(**cat(a, k, px, stop), sym=x["sym"], breakout=x["day"], day=st.dates[k], px=round(px, 2), stop=round(stop, 2), band=[x["bottom"], x["top"]],
                               adr=x["adr"], how=t["how"], time=t["time"], r=round(sc["r"], 2), sold=sc["sold"], risk=round(sc["risk"], 1),
                               stopped5=sc["stopped5"], ret=sc["ret"]))
    nd = len(days_in)

    def bsum(xs):
        xs_ = [x for x in xs if "r" in x]
        s = summ(xs_) or {}
        s.update(engine_measures_at_the_close=csum(xs), breakouts=len(xs), per_day=round(len(xs) / nd, 2), max_day=max(collections.Counter(x["day"] for x in xs).values()) if xs else 0,
                 closed_over=round(100 * float(np.mean([x["closed_over"] for x in xs]))) if xs else None,
                 gap=round(100 * float(np.mean([x["gap"] for x in xs]))) if xs else None,
                 wick=round(100 * float(np.mean([bool(x["wick"]) for x in xs]))) if xs else None)
        return s

    def rsum(xs):
        s = summ(xs) or {}
        s.update(engine_measures=csum(xs), buys=len(xs), per_day=round(len(xs) / nd, 3), by15=sum(1 for x in xs if x["how"] == "15-min"))
        return s
    out = dict(
        about=__doc__, sessions=nd, first=first, last=cal[-1], counts=dict(counts),
        breakouts=dict(all_35=bsum(bos), adr4=bsum([x for x in bos if x["adr"] >= 4]),
                       adr4_over50=bsum([x for x in bos if x["adr"] >= 4 and x["over50"]]),
                       adr4_closed_over=bsum([x for x in bos if x["adr"] >= 4 and x["closed_over"]]),
                       adr4_wick=bsum([x for x in bos if x["adr"] >= 4 and x["wick"]])),
        retests={str(v): dict(counts=dict(rc[v]), all_35=rsum(res[v]), adr4=rsum([t for t in res[v] if t["adr"] >= 4]))
                 for v in VARS},
        ptrn=[x for x in bos if x["sym"] == "PTRN"][-3:] + [t for v in VARS for t in res[v] if t["sym"] == "PTRN"][-3:],
        breakout_list=sorted(bos, key=lambda x: x["day"]),
        trades={str(v): sorted(res[v], key=lambda t: t["day"]) for v in VARS})
    json.dump(out, open(a_.out, "w"), default=lambda o: o.item() if hasattr(o, "item") else str(o))
    print(json.dumps(out["breakouts"]["adr4"]), json.dumps({v: out["retests"][v]["adr4"] for v in out["retests"]}), flush=True)


if __name__ == "__main__":
    main()
