#!/usr/bin/env python3
"""The gap retests, old rule vs the new rule of Dec 5 2026 (a test tool only: nothing live reads it).

  python3 scanner/probe_gapretest6.py --bars BARS.json.gz --stocks radar-data/stocks.json --out OUT.json

  old   gap day: the 1-month zone when the open cleared it, else the 10-day one; touch 0.25 ADR; the last buy candle 11:00-11:05.
        after the EP: the 10-day zone; touch 0.25 ADR.
  new   both (radar/epp.py base_zone): the 1-month base when the open cleared its high, else the highest unfilled gap-down area
        of the 21 sessions under the open (the gap-down day's open or close, the higher - the day before's low), else none;
        touch 0.25 ADR, at most 1% (epp.touch_line); the gap day's last buy candle 11:10-11:15.
  The rest as scanner/probe_gapretest5.py: off rules, the next-morning continuation, stops, the scoring (score: 1/3 at +10%;
  score3: 1/3 at 3R, then breakeven, the rest on a daily close under the 21 EMA); after the EP 5- and 15-minute candles.
"""
import argparse, collections, datetime, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "radar"))
import launch  # noqa: E402
import epp     # noqa: E402
import probe_gapretest5 as P5  # noqa: E402

WIN = 30


def zone_of(st, j, adr0, scheme, gapday):
    o = float(st.o[j])
    if scheme == "new":
        g = epp.gap_windows(st.o, st.h, st.l, st.c, st.dates, j - 1) if j >= 22 else []
        return epp.base_zone(o, float(st.h[j - 21:j].max()), float(st.c[j - 21:j].max()), g, adr0)
    hi10, hc10 = float(st.h[j - 10:j].max()), float(st.c[j - 10:j].max())
    hi21, hc21 = float(st.h[j - 21:j].max()), float(st.c[j - 21:j].max())
    line = lambda hi: hi * (1 + epp.GD_TOUCH_ADR * adr0 / 100)
    if gapday and o > hi21:
        return [(hi21, hc21, "1 month", line(hi21))]
    if o > hi10:
        return [(hi10, hc10, "10 day", line(hi10))]
    return []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", required=True)
    ap.add_argument("--stocks", required=True)
    ap.add_argument("--out", required=True)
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
            for scheme in ("old", "new"):
                zg = zone_of(st, j, adr0, scheme, True)
                if zg:
                    counts[f"{scheme}: gap day with a zone ({zg[0][2][:3]})"] += 1
                    gdays.append(dict(sym=sym, j=j, zones=zg, pc=float(st.c[j - 1]), scheme=scheme))
                    req[st.dates[j]].append(sym)
                za = zone_of(st, j, adr0, scheme, False)
                if not za:
                    continue
                z = za[0]
                if st.c[j] < z[0]:
                    continue
                k = None
                for q in range(j + 1, min(j + 1 + WIN, n)):
                    if st.o[q] <= z[0]:
                        break
                    if st.l[q] <= z[3]:
                        k = q
                        break
                    if st.c[q] < z[0]:
                        break
                if k is None:
                    continue
                counts[f"{scheme}: after-EP zone touched ({z[2][:3]})"] += 1
                cases.append(dict(sym=sym, j=j, k=k, zone=z, gap=round(g, 1), adr0=adr0, scheme=scheme))
                req[st.dates[k]].append(sym)
                if k + 1 < n:
                    req[st.dates[k + 1]].append(sym)
    req = {d: sorted(set(v)) for d, v in req.items()}
    print(json.dumps(counts), "1-minute days", sum(len(v) for v in req.values()), flush=True)
    raw = P5.fetch(req)
    R = collections.defaultdict(list)
    for e in cases:
        a, k, z = A[e["sym"]], e["k"], e["zone"]
        st = a.st
        b0 = [tuple(x) for x in raw.get(f"{st.dates[k]} {e['sym']}", [])]
        if not b0:
            continue
        for size in (5, 15):
            last = 390 - 2 * size
            r, day, bars = epp.check_zone5(b0, [z], last_end=last, size=size), k, b0
            if not r["buy"] and st.c[k] >= z[0] and k + 1 < st.c.size and st.o[k + 1] > z[0]:
                b1 = [tuple(x) for x in raw.get(f"{st.dates[k + 1]} {e['sym']}", [])]
                if b1:
                    r1 = epp.check_zone5(b1, [z], last_end=last, carry=epp.carry5(b0, [z], size), size=size)
                    if r1["buy"]:
                        lo0 = r["tlow"] if r["tlow"] is not None else z[0]
                        r1["buy"] = r1["buy"][:2] + (min(r1["buy"][2] if r1["buy"][2] is not None else lo0, lo0),) + r1["buy"][3:]
                        r, day, bars = r1, k + 1, b1
            if not r["buy"]:
                continue
            end, px, stop = r["buy"][0], r["buy"][1], r["buy"][2]
            after = [x for x in bars if x[0] >= end]
            sc, s21 = P5.score(a, day, px, stop, after), P5.score3(a, day, px, stop, after, a.e21)
            if not sc or not s21:
                continue
            sc.update(r3_21=s21["r3"], sold3_21=s21["sold3"])
            R[(e["scheme"], size)].append(dict(sc, sym=e["sym"], ep=st.dates[e["j"]], zone=z[2], day=st.dates[day],
                                               at=epp.hhmm(end - size), buy=round(px, 2), stop=round(stop, 2), cont=day > k))
    G = collections.defaultdict(list)
    for e in gdays:
        a, j = A[e["sym"]], e["j"]
        b0 = [tuple(x) for x in raw.get(f"{a.st.dates[j]} {e['sym']}", [])]
        if not b0:
            continue
        last = epp.GD_LAST_END if e["scheme"] == "new" else 95
        r = epp.check_zone5(b0, e["zones"], pc=e["pc"], last_end=last)
        if not r["buy"]:
            continue
        end, px = r["buy"][0], r["buy"][1]
        stop = r["low"]
        after = [x for x in b0 if x[0] >= end]
        sc, s21 = P5.score(a, j, px, stop, after), P5.score3(a, j, px, stop, after, a.e21)
        if sc and s21:
            vw = P5.vwap_at(b0, end)
            sc.update(r3_21=s21["r3"], sold3_21=s21["sold3"], over_vwap=bool(vw and px > vw))
            G[e["scheme"]].append(dict(sc, sym=e["sym"], day=a.st.dates[j], at=epp.hhmm(end - 5), buy=round(px, 2), stop=round(stop, 2),
                                       zone=e["zones"][0][2]))
    kind = lambda x: "1 month" if x["zone"].startswith("1 month") else ("gap area" if x["zone"].startswith("gap") else "10 day")
    block = lambda xs: {"all": {"plan10pct": P5.summ(xs), "trail21": P5.summ3(xs, "r3_21")},
                        **{f"zone {zn}": {"plan10pct": P5.summ(ys), "trail21": P5.summ3(ys, "r3_21")}
                           for zn in ("1 month", "gap area", "10 day") for ys in [[x for x in xs if kind(x) == zn]] if ys}}
    out = {"made_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "first": first, "last": cal[-1],
           "counts": dict(counts),
           "gap_day": {s: block(G[s]) for s in ("old", "new")},
           "gap_day_new_over_vwap": P5.summ3([x for x in G["new"] if x["over_vwap"]], "r3_21"),
           "gap_day_new_under_vwap": P5.summ3([x for x in G["new"] if not x["over_vwap"]], "r3_21"),
           "after_ep": {f"{s} {size}min": block(R[(s, size)]) for s in ("old", "new") for size in (5, 15)},
           "examples": [t for xs in list(R.values()) + list(G.values()) for t in xs if t["sym"] in ("ZS", "PD", "BOX", "IONQ", "RGTI", "SAIL") and t["day"] >= "2026-11-20"],
           "trades_gap_day_new": sorted(G["new"], key=lambda t: t["day"]),
           "trades_after_new_15": sorted(R[("new", 15)], key=lambda t: t["day"]),
           "trades_after_new_5": sorted(R[("new", 5)], key=lambda t: t["day"])}
    print(json.dumps({k: v for k, v in out.items() if not k.startswith("trades")}, indent=1))
    json.dump(out, open(a_.out, "w"), indent=1, default=float)


if __name__ == "__main__":
    main()
