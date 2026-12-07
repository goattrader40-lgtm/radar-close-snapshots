#!/usr/bin/env python3
"""Test of the short script's ENGULF-DAY-HIGH (Dec 7 2026): does it need a pivot candle before it?

  python3 scanner/probe_engulfday.py --bars BARS.json.gz --out OUT.json      (needs ALPACA_KEY_ID / ALPACA_SECRET)

ENGULF-DAY-HIGH (the user's RBLX Dec 7 9:40): a red candle with a real higher high and a lower low than the
candle before (a miss of up to 0.05 x the 20-day ADR on the low only still counts: HUT Dec 7 10:25, a high 3 cents
under the candle before, is no engulf), closing lower than the candle before,
whose high comes within 0.1 x ADR of the day's high so far (the earlier candles' highs); not the day's first candle;
the first one a day. 5-minute candles (Alpaca SIP, 9:30-16:00).
"Pivot waiting" = the short script's pivot rule run through the day ("All shorts": a close under the pivot's low is a
  short and the pivot is used up): pivot = higher low, higher high, higher close, close over the top of the candle
  before's body; or a green engulfing candle closing over that body; or the day's second candle closing over the
  first candle's close; new pivot = higher low and higher close than the pivot (...) or a green engulfing candle
  closing higher than the pivot's close.
Compared, each a rule of its own (the first ENGULF-DAY-HIGH of the day that passes it):
  now          = every first ENGULF-DAY-HIGH (no pivot needed), split by: a pivot waiting / the candle right before
                 is the pivot / no pivot waiting;
  needs_pivot  = only when a pivot is waiting (a candle without one is skipped, the next one can still be it).
Days: stocks in play (the day's volume 2x+ its 20-day average, ADR 3.5%+, price $5+, $5M+ a day), 2 years.
Scored to the close: entry = the candle's close; stop = over the candle's high (0.1% leeway); stopped = a later
  candle trades over it (-1R), else out at the 4 PM close. Also "day-high stop" = over the day's high so far.
"""
import argparse, collections, datetime, gzip, json, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from probe_stuckshort import events, alpaca_5min, summary, NY  # noqa: E402

LEEWAY = 0.001
EXAMPLES = [("RBLX", "2026-12-07"), ("DOCU", "2026-12-07"), ("PD", "2026-12-07")]


def engulfs_of_day(cs, adr, needs_pivot):
    """the first ENGULF-DAY-HIGH of the day (with needs_pivot: the first one with a pivot waiting)"""
    if not cs or cs[0][0] != "09:30" or not adr:
        return []
    tol = 0.05 * adr
    piv = None          # (low, close, high, k)
    first_close = cs[0][4]
    for k in range(1, len(cs)):
        tm, o, h, l, c = cs[k]
        po, ph, pl, pc = cs[k - 1][1], cs[k - 1][2], cs[k - 1][3], cs[k - 1][4]
        day_high = max(x[2] for x in cs[:k])
        waiting = piv is not None
        right_after = waiting and piv[3] == k - 1
        if c < o and h > ph and l <= pl + tol and c < pc and h >= day_high - 0.1 * adr:
            if not needs_pivot or waiting:
                return [{"k": k, "time": tm, "entry": c, "candle_high": h, "day_high": max(day_high, h),
                         "pivot": "right before" if right_after else "waiting" if waiting else "none",
                         "piv_time": cs[piv[3]][0] if waiting else None}]
        # the pivot rule, after the candle is judged
        eng_pivot = c > o and h > ph and l < pl and c > max(po, pc)
        if piv is not None:
            if c < piv[0]:
                piv = None
            elif (c > piv[1] and l > piv[0] and (h > piv[2] or k != piv[3] + 1) and c > max(po, pc)) or (eng_pivot and c > piv[1]):
                piv = (l, c, h, k)
        elif (l > pl and h > ph and c > pc and c > max(po, pc)) or eng_pivot or (k == 1 and c > first_close):
            piv = (l, c, h, k)
    return []


def score(cs, e, stop):
    entry, k = e["entry"], e["k"]
    risk = stop - entry
    if risk <= 0:
        return None
    stopped = None
    low = entry
    for tm, o, h, l, c in cs[k + 1:]:
        if h > stop * (1 + LEEWAY):
            stopped = tm
            break
        low = min(low, l)
    close = cs[-1][4]
    return {"risk_pct": round(risk / entry * 100, 2), "stopped": stopped, "r_result": round(-1.0 if stopped else (entry - close) / risk, 2),
            "best_r": round((entry - low) / risk, 2), "to_close_pct": round((entry - close) / entry * 100, 2)}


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
    adr = {}
    for s, rows in bars.items():
        for i in range(20, len(rows)):
            adr[(s, rows[i][0])] = sum(r[2] - r[3] for r in rows[i - 20:i]) / 20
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
            for rule in ("now", "needs_pivot"):
                for g in engulfs_of_day(cs, adr.get((e["symbol"], day)), rule == "needs_pivot"):
                    for sk, stop in (("candle-high stop", g["candle_high"]), ("day-high stop", g["day_high"])):
                        sc = score(cs, g, stop)
                        if not sc:
                            continue
                        row = dict(rule=rule, stop=sk, symbol=e["symbol"], date=day, **{k: v for k, v in g.items() if k != "k"}, **sc)
                        if (e["symbol"], day) in EXAMPLES:
                            examples.append(row)
                        if not e.get("example_only"):
                            rows.append(row)
    print(f"{n_days} days, {len(rows)} rows", flush=True)
    groups = {}
    cuts = [("all day", lambda r: True), ("before 10:00", lambda r: r["time"] < "10:00"),
            ("10:00-10:55", lambda r: "10:00" <= r["time"] < "11:00"), ("11:00 on", lambda r: r["time"] >= "11:00")]
    picks = [("now, every one", lambda r: r["rule"] == "now"),
             ("now, pivot right before", lambda r: r["rule"] == "now" and r["pivot"] == "right before"),
             ("now, pivot waiting (not right before)", lambda r: r["rule"] == "now" and r["pivot"] == "waiting"),
             ("now, no pivot", lambda r: r["rule"] == "now" and r["pivot"] == "none"),
             ("rule: needs a pivot", lambda r: r["rule"] == "needs_pivot")]
    for sk in ("candle-high stop", "day-high stop"):
        for cn, cf in cuts:
            for pn, pf in picks:
                key = f"{sk} | {cn} | {pn}"
                groups[key] = summary([r for r in rows if r["stop"] == sk and cf(r) and pf(r)])
                print(key, groups[key], flush=True)
    for r in examples:
        print("example:", json.dumps(r), flush=True)
    with open(a.out, "w") as f:
        json.dump({"made": datetime.datetime.now(NY).isoformat(timespec="seconds"), "about": __doc__,
                   "groups": groups, "examples": examples}, f, separators=(",", ":"))


if __name__ == "__main__":
    main()
