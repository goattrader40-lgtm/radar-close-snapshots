#!/usr/bin/env python3
"""Test of the user's idea (Dec 7 2026): the best BUY (and SHORT) candles come right after a pivot candle.

  python3 scanner/probe_buyafterpivot.py --bars BARS.json.gz --out OUT.json      (needs ALPACA_KEY_ID / ALPACA_SECRET)

The user: "the best buy candles are the candles right after the pivots. So if there is no pivot right before the buy
candle, we don't buy it." Nothing changes in the script until the user says go.

The buy script's rule as it is now (Dec 7), default settings, 5-minute candles (Alpaca SIP, 9:30-16:00):
  pivot = lower high, lower low and lower close than the candle before, and a close under the bottom of that
  candle's body (never the 9:30 candle); new pivot = lower high and lower close than the pivot, a close under the
  bottom of the candle before's body, and the candle right after the pivot may not be an inside candle of it;
  BUY = the first close over the pivot's high; then nothing new until a close under the buy candle's low.
Compared:
  now          = every BUY of the rule as it is, split by how many candles after the pivot candle it came
                 (1 = the candle right after the pivot, 2, 3+).
  after_only   = the user's idea as its own rule: a close over the pivot's high only counts as a BUY when the
                 candle right before it is the pivot candle; otherwise no buy and the rule carries on (the pivot
                 stays, a new pivot can still form and the candle after it can be the buy).
The short script is checked the same way, mirrored (pivot = higher low, higher high, higher close, a close over the
  top of the candle before's body; SHORT = the first close under the pivot's low; then nothing new until a close
  over the short candle's high). Only shorts that close at or under the opening-range high count ("shown", as with
  the default "No short above the opening-range high"); hidden shorts still start the wait, as in the script.
  Short stops: "pivot stop" = over the pivot's high (or the short candle's high if higher); "day-high stop" = over
  the day's high so far.
Days: stocks in play (the day's volume 2x+ its 20-day average, ADR 3.5%+, price $5+, $5M+ a day), 2 years.
Each buy is scored to the close two ways: entry = the buy candle's close;
  "pivot stop" = under the pivot's low (or the buy candle's low if lower), 0.1% leeway;
  "day-low stop" = under the day's low so far (how the user trades: stop under the day's low);
  stopped = a later candle trades under it (-1R), else out at the 4 PM close.
"""
import argparse, collections, datetime, gzip, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from probe_stuckshort import events, alpaca_5min, summary, NY  # noqa: E402

LEEWAY = 0.001
EXAMPLES = [("FTNT", "2026-12-03"), ("DOCU", "2026-12-02"), ("SNOW", "2026-12-04"), ("NTSK", "2026-11-11")]


def buys_of_day(cs, after_only):
    if not cs or cs[0][0] != "09:30":
        return []
    piv = None          # (high, close, low, k)
    holding, lvl = False, None
    out = []
    for k in range(1, len(cs)):
        tm, o, h, l, c = cs[k]
        po, ph, pl, pc = cs[k - 1][1], cs[k - 1][2], cs[k - 1][3], cs[k - 1][4]
        body_bot = min(po, pc)
        if holding and c < lvl:
            holding = False
        if holding:
            continue
        if piv:
            if c > piv[0]:
                gap = k - piv[3]
                if not after_only or gap == 1:
                    out.append({"k": k, "time": tm, "entry": c, "buy_low": l, "piv_low": piv[2], "after": gap,
                                "day_low": min(x[3] for x in cs[:k + 1])})
                    holding, lvl, piv = True, l, None
            elif c < piv[1] and h < piv[0] and (l < piv[2] or k != piv[3] + 1) and c < body_bot:
                piv = (h, c, l, k)
        elif h < ph and l < pl and c < pc and c < body_bot:
            piv = (h, c, l, k)
    return out


def shorts_of_day(cs, after_only):
    if not cs or cs[0][0] != "09:30":
        return []
    orh = cs[0][2]
    piv = None          # (low, close, high, k)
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
                gap = k - piv[3]
                if not after_only or gap == 1:
                    if c <= orh:
                        out.append({"k": k, "time": tm, "entry": c, "short_high": h, "piv_high": piv[2], "after": gap,
                                    "day_high": max(x[2] for x in cs[:k + 1])})
                    holding, lvl, piv = True, h, None
            elif c > piv[1] and l > piv[0] and (h > piv[2] or k != piv[3] + 1) and c > body_top:
                piv = (l, c, h, k)
        elif l > pl and h > ph and c > pc and c > body_top:
            piv = (l, c, h, k)
    return out


def score_short(cs, b, stop):
    e, k = b["entry"], b["k"]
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


def score(cs, b, stop):
    e, k = b["entry"], b["k"]
    risk = e - stop
    if risk <= 0:
        return None
    stopped = None
    high = e
    for tm, o, h, l, c in cs[k + 1:]:
        if l < stop * (1 - LEEWAY):
            stopped = tm
            break
        high = max(high, h)
    close = cs[-1][4]
    return {"risk_pct": round(risk / e * 100, 2), "stopped": stopped, "r_result": round(-1.0 if stopped else (close - e) / risk, 2),
            "best_r": round((high - e) / risk, 2), "to_close_pct": round((close - e) / e * 100, 2)}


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
    print(f"{len(ev)} days", flush=True)
    hdr = {"APCA-API-KEY-ID": os.environ["ALPACA_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET"]}
    by_day = collections.defaultdict(list)
    for e in ev:
        by_day[e["date"]].append(e)
    rows, examples, n_days = [], [], 0
    for day in sorted(by_day):
        es = by_day[day]
        cs_all = {}
        names = [e["symbol"] for e in es]
        for j in range(0, len(names), 100):
            cs_all.update(alpaca_5min(names[j:j + 100], day, hdr))
        n_days += 1
        if n_days % 50 == 0:
            print(f"  {day}: {n_days} days, {len(rows)} rows", flush=True)
        for e in es:
            cs = cs_all.get(e["symbol"])
            if not cs:
                continue
            for rule in ("now", "after_only"):
                for b in buys_of_day(cs, rule == "after_only"):
                    for sk, stop in (("pivot stop", min(b["piv_low"], b["buy_low"])), ("day-low stop", b["day_low"])):
                        sc = score(cs, b, stop)
                        if not sc:
                            continue
                        row = dict(side="buy", rule=rule, stop=sk, symbol=e["symbol"], date=day, **{k: v for k, v in b.items() if k != "k"}, **sc)
                        if (e["symbol"], day) in EXAMPLES:
                            examples.append(row)
                        if not e.get("example_only"):
                            rows.append(row)
                for b in shorts_of_day(cs, rule == "after_only"):
                    for sk, stop in (("pivot stop", max(b["piv_high"], b["short_high"])), ("day-high stop", b["day_high"])):
                        sc = score_short(cs, b, stop)
                        if not sc:
                            continue
                        row = dict(side="short", rule=rule, stop=sk, symbol=e["symbol"], date=day, **{k: v for k, v in b.items() if k != "k"}, **sc)
                        if (e["symbol"], day) in EXAMPLES:
                            examples.append(row)
                        if not e.get("example_only"):
                            rows.append(row)
    print(f"{n_days} days, {len(rows)} rows", flush=True)
    groups = {}
    cuts = [("all day", lambda r: True), ("by 10:30", lambda r: r["time"] < "10:30"), ("10:30 on", lambda r: r["time"] >= "10:30")]
    picks = [("now, every buy", lambda r: r["rule"] == "now"),
             ("now, right after the pivot (1)", lambda r: r["rule"] == "now" and r["after"] == 1),
             ("now, 2 candles after", lambda r: r["rule"] == "now" and r["after"] == 2),
             ("now, 3+ candles after", lambda r: r["rule"] == "now" and r["after"] >= 3),
             ("idea: only right after a pivot", lambda r: r["rule"] == "after_only")]
    for side, sks in (("buy", ("pivot stop", "day-low stop")), ("short", ("pivot stop", "day-high stop"))):
        for sk in sks:
            for cn, cf in cuts:
                for pn, pf in picks:
                    key = f"{side} | {sk} | {cn} | {pn}".replace("every buy", "every buy" if side == "buy" else "every shown short")
                    groups[key] = summary([r for r in rows if r["side"] == side and r["stop"] == sk and cf(r) and pf(r)])
                    print(key, groups[key], flush=True)
    for r in examples:
        print("example:", json.dumps(r), flush=True)
    with open(a.out, "w") as f:
        json.dump({"made": datetime.datetime.now(NY).isoformat(timespec="seconds"), "about": __doc__,
                   "groups": groups, "examples": examples}, f, separators=(",", ":"))


if __name__ == "__main__":
    main()
