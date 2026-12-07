#!/usr/bin/env python3
"""Test of filters for the TradingView short script's SHORT (Dec 7 2026), before changing the main short pattern.

  python3 scanner/probe_shortfilter.py --bars BARS.json.gz --out OUT.json      (needs ALPACA_KEY_ID / ALPACA_SECRET)

The user's FTNT Dec 3 2026 chart: a steady climb, a pivot under almost every candle, and 11:45 shows SHORT on the
first red candle (close 168.67, 8 cents under the 11:40 pivot's low): "that candle not ready for shorting". 12:10
is a good short (11:55 / 12:00 topped near 170.3, 12:05 a lower high, 12:10 closed under 11:55's low).

The short script's rule as it is now (Dec 7), default settings, 5-minute candles (Alpaca SIP, 9:30-16:00):
  pivot = higher low, higher high and higher close than the candle before, and a close over the top of that
  candle's body (never the 9:30 candle); new pivot = higher low and higher close than the pivot, a close over the
  top of the candle before's body, and the candle right after the pivot may not be an inside candle of it;
  SHORT = the first close under the pivot's low; then nothing new until a close over the short candle's high.
  "Shown" = the short closes at or under the opening-range high (the 9:30 candle's high), as with the default
  "No short above the opening-range high".
Filters compared:
  A   = a lower high first: the highest high since the first pivot of the run is not on the candle right before
        the short (at least one candle in between topped lower).
  E5  = the short closes under the 5-period EMA of the 5-minute closes; E9 = under the 9-period EMA.
        The EMAs run over the day's candles, seeded with the prior daily close (the chart's EMA carries over from
        the day before), so they are close to, not exactly, the chart's.
  D   = the user's back-to-back pivots (Dec 7): when the new pivot came on the candle right after the pivot it
        replaced, the short must close under both pivots' lows (D_low) or under both pivots' bodies (D_body).
        D_low_E9 / D_low_E5 = D_low and a close under the 9 / 5 EMA (the user asked to see them together).
  Each filter is run as its own rule: a candle that fails it is no short and the rule carries on (the pivot stays,
  a later close under it can still be the short). Stuck / Gap-stuck / Engulf are other types: not tested here.
Days: stocks in play (the day's volume 2x+ its 20-day average, ADR 3.5%+, price $5+, $5M+ a day), 2 years.
Each short is scored to the close: entry = the short candle's close, stop = over the pivot's high (or the short
  candle's high if higher), 0.1% leeway; stopped = a later candle trades over it (-1R), else out at the 4 PM close.
"""
import argparse, collections, datetime, gzip, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from probe_stuckshort import events, alpaca_5min, summary, NY  # noqa: E402

LEEWAY = 0.001
EXAMPLES = [("FTNT", "2026-12-03"), ("BAH", "2026-12-04"), ("SNOW", "2026-12-04"), ("IONQ", "2026-12-04")]


def ema_series(cs, seed, n):
    a = 2 / (n + 1)
    e = seed
    out = []
    for c in cs:
        e = c[4] if e is None else e + a * (c[4] - e)
        out.append(e)
    return out


def shorts_of_day(cs, prev_close, filt):
    """the rule with one filter: a candle that closes under the pivot's low but fails the filter is no short and the
    rule carries on (the pivot stays, a later close can still be the short)"""
    if not cs or cs[0][0] != "09:30":
        return []
    orh = cs[0][2]
    e5 = ema_series(cs, prev_close, 5)
    e9 = ema_series(cs, prev_close, 9)
    piv = None          # (low, close, high, k, body low)
    prv = None          # the pivot it replaced
    run_start = None    # the first pivot of the run
    holding, lvl = False, None
    out = []
    for k in range(1, len(cs)):
        tm, o, h, l, c = cs[k]
        po, ph, pl, pc = cs[k - 1][1], cs[k - 1][2], cs[k - 1][3], cs[k - 1][4]
        body_top = max(po, pc)
        if holding and c > lvl:
            holding = False
        if holding:
            continue
        if piv:
            if c < piv[0]:
                b2b = prv is not None and piv[3] == prv[3] + 1
                top = max(range(run_start, k), key=lambda j: (cs[j][2], j))
                ok = {"none": True, "A": top < k - 1, "E5": c < e5[k], "E9": c < e9[k],
                      "D_low": (not b2b) or c < min(piv[0], prv[0]),
                      "D_body": (not b2b) or c < min(piv[4], prv[4]),
                      "D_low_E9": ((not b2b) or c < min(piv[0], prv[0])) and c < e9[k],
                      "D_low_E5": ((not b2b) or c < min(piv[0], prv[0])) and c < e5[k]}[filt]
                if ok:
                    out.append({"k": k, "time": tm, "entry": c, "short_high": h, "piv_high": piv[2], "above_orh": c > orh,
                                "b2b": b2b, "top_time": cs[top][0], "ema5": round(e5[k], 2), "ema9": round(e9[k], 2)})
                    holding, lvl, piv, prv, run_start = True, h, None, None, None
            elif c > piv[1] and l > piv[0] and (h > piv[2] or k != piv[3] + 1) and c > body_top:
                prv, piv = piv, (l, c, h, k, min(o, c))
        elif l > pl and h > ph and c > pc and c > body_top:
            piv, prv = (l, c, h, k, min(o, c)), None
            run_start = k
    return out


def score(cs, s):
    stop = max(s["piv_high"], s["short_high"])
    e, k = s["entry"], s["k"]
    risk = stop - e
    if risk <= 0:
        return None
    stopped = None
    low = e
    for tm, o, h, l, c in cs[k + 1:]:
        if h > stop * (1 + LEEWAY):
            stopped = tm
            break
        low = min(low, l)
    close = cs[-1][4]
    return {"risk_pct": round(risk / e * 100, 2), "stopped": stopped, "r_result": round(-1.0 if stopped else (e - close) / risk, 2),
            "best_r": round((e - low) / risk, 2), "to_close_pct": round((e - close) / e * 100, 2)}


FILTERS = [("none", "no filter (now)"), ("A", "A lower high first"), ("E5", "under EMA 5"), ("E9", "under EMA 9"),
           ("D_low", "back-to-back pivots: under both lows"), ("D_body", "back-to-back pivots: under both bodies"),
           ("D_low_E9", "back-to-back under both lows AND under EMA 9"), ("D_low_E5", "back-to-back under both lows AND under EMA 5")]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with gzip.open(a.bars, "rt") as f:
        bars = json.load(f)["bars"]
    ev = events(bars)
    have = {(e["symbol"], e["date"]) for e in ev}
    for s, d in EXAMPLES:
        if (s, d) not in have:
            ev.append({"symbol": s, "date": d, "example_only": True})
    prev_close = {}
    for s, rows in bars.items():
        for i in range(1, len(rows)):
            prev_close[(s, rows[i][0])] = rows[i - 1][4]
    print(f"{len(ev)} days", flush=True)
    hdr = {"APCA-API-KEY-ID": os.environ["ALPACA_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET"]}
    by_day = collections.defaultdict(list)
    for e in ev:
        by_day[e["date"]].append(e)
    shorts, examples, n_days = [], [], 0
    for day in sorted(by_day):
        es = by_day[day]
        cs_all = {}
        names = [e["symbol"] for e in es]
        for j in range(0, len(names), 100):
            cs_all.update(alpaca_5min(names[j:j + 100], day, hdr))
        n_days += 1
        if n_days % 50 == 0:
            print(f"  {day}: {n_days} days, {len(shorts)} shorts", flush=True)
        for e in es:
            cs = cs_all.get(e["symbol"])
            if not cs:
                continue
            for fk, _ in FILTERS:
                for s in shorts_of_day(cs, prev_close.get((e["symbol"], day)), fk):
                    sc = score(cs, s)
                    if not sc:
                        continue
                    row = dict(filter=fk, symbol=e["symbol"], date=day, **{k: v for k, v in s.items() if k != "k"}, **sc)
                    if (e["symbol"], day) in EXAMPLES:
                        examples.append(row)
                    if not e.get("example_only"):
                        shorts.append(row)
    print(f"{n_days} days, {len(shorts)} shorts", flush=True)
    groups = {}
    for scope, sf in [("shown", lambda r: not r["above_orh"]), ("shown, by 10:30", lambda r: not r["above_orh"] and r["time"] < "10:30"),
                      ("shown, 10:30 on", lambda r: not r["above_orh"] and r["time"] >= "10:30"), ("all, shown and hidden", lambda r: True)]:
        for fk, name in FILTERS:
            key = f"{scope} | {name}"
            groups[key] = summary([r for r in shorts if r["filter"] == fk and sf(r)])
            print(key, groups[key], flush=True)
    for r in examples:
        print("example:", json.dumps(r), flush=True)
    with open(a.out, "w") as f:
        json.dump({"made": datetime.datetime.now(NY).isoformat(timespec="seconds"), "about": __doc__,
                   "groups": groups, "examples": examples}, f, separators=(",", ":"))


if __name__ == "__main__":
    main()
