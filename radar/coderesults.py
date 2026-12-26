#!/usr/bin/env python3
"""The results of the code grades (the user, Dec 26 2026: "Yea do 2,4,5"): what each code-graded gapper did afterwards, so the
code grade can be checked as Claude's is (radar/gradelog.py).

  python3 radar/coderesults.py update <codegrade_log.json> <results.json> <stocks.json> <build.json>
      after the close (radar/day.py): the day's closes for every logged stock still being followed. A results.json that
      is missing or empty is filled first from Yahoo's daily bars, back to the log's first day (Nov 4 2026)
  python3 radar/coderesults.py table <codegrade_log.json> <results.json>
      the averages by direction and grade

results.json has its own file: the morning code-grade job rewrites codegrade_log.json, only the evening job writes this one.
  sessions  the market's sessions since the first logged day (the day counts below are sessions, a stock's missing close
            stays missing and shifts nothing)
  rows      {"YYYY-MM-DD SYM": {prev, closes {day: close} while followed, d0, d0_pct, held, r1, r5, r20}}
            d0_pct  gap-day close vs the close before (%)
            held    gap-ups: closed at or above the pre-market price; gap-downs: at or below it
            r1, r5, r20  the close 1, 5 and 20 sessions after the gap day vs the gap-day close (%)
            split   the splits since the gap day (8 = 8 for 1): prev, d0 and the closes are all in today's shares (SNDK's 8-for-1
                    reads -87% in Claude's record, whose closes are not rescaled)
"""
import collections, concurrent.futures as cf, datetime, json, os, sys, time, urllib.request
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
AFTER = (1, 5, 20)
H = {"User-Agent": "Mozilla/5.0"}


def load(p, empty):
    try:
        return json.load(open(p)) or empty
    except (OSError, ValueError):
        return empty


def fill(e, r, sessions):
    """the outcome fields of one entry from its closes; a finished one lets its closes go"""
    c, day = r.get("closes") or {}, e["date"]
    if day not in sessions:
        return
    i = sessions.index(day)
    d0 = c.get(day)
    if d0 is None:
        return
    r["d0"] = d0
    if r.get("prev"):
        r["d0_pct"] = round((d0 / r["prev"] - 1) * 100, 2)
    if e.get("pm_last"):
        pm = e["pm_last"] / (r.get("split") or 1)
        r["held"] = d0 >= pm if e["direction"] == "up" else d0 <= pm
    for n in AFTER:
        if i + n < len(sessions) and c.get(sessions[i + n]) is not None:
            r[f"r{n}"] = round((c[sessions[i + n]] / d0 - 1) * 100, 2)
    if i + AFTER[-1] < len(sessions):
        r.pop("closes", None)
        r["done"] = True


def rescale(r, close, chg, last):
    """a split since the last stored close (`last` = its session): the close before today as today's change gives it is a
    clean multiple away from the stored one -> everything stored moves to today's shares"""
    old = (r.get("closes") or {}).get(last)
    if not old or chg is None or chg <= -99:
        return
    f = old / (close / (1 + chg / 100))
    n = round(f) if f >= 1 else round(1 / f)
    if f >= 1.45 and abs(f / (n if abs(f - 1.5) > 0.05 else 1.5) - 1) < 0.03:
        f = n if abs(f - 1.5) > 0.05 else 1.5
    elif f <= 0.55 and abs(f * n - 1) < 0.03:
        f = 1 / n
    else:
        return
    r["closes"] = {d: round(v / f, 4) for d, v in r["closes"].items()}
    if r.get("prev"):
        r["prev"] = round(r["prev"] / f, 4)
    r["split"] = (r.get("split") or 1) * f


def yahoo(sym, first):
    """({day: close}, {day: split}) from Yahoo's daily bars (in today's shares), a week before `first` on, or None"""
    t1 = int(datetime.datetime.fromisoformat(first).replace(tzinfo=NY).timestamp()) - 8 * 86400
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym.replace('.', '-').replace('/', '-')}?interval=1d&period1={t1}&period2={int(time.time())}&events=split"
    for k in range(3):
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=20))["chart"]["result"][0]
            cl = r["indicators"]["quote"][0]["close"]
            day = lambda t: datetime.datetime.fromtimestamp(t, NY).date().isoformat()
            sp = {day(x["date"]): x["numerator"] / x["denominator"] for x in ((r.get("events") or {}).get("splits") or {}).values() if x.get("denominator")}
            return {day(t): round(c, 4) for t, c in zip(r["timestamp"], cl) if c is not None}, sp
        except Exception:
            time.sleep(1 + k)
    return None


def backfill(log, asof):
    """the results file from nothing: every logged stock's daily closes up to `asof`"""
    if not log:
        return {"sessions": [], "rows": {}}
    first = min(e["date"] for e in log)
    syms = sorted({e["symbol"] for e in log})
    with cf.ThreadPoolExecutor(6) as pool:
        px = dict(zip(syms, pool.map(lambda s: yahoo(s, first), syms)))
    spy = yahoo("SPY", first)
    if not spy or sum(v is None for v in px.values()) > 0.2 * len(syms):
        raise SystemExit("backfill: Yahoo did not answer, nothing saved (the next evening tries again)")
    sessions = [d for d in sorted(spy[0]) if first <= d <= asof]
    rows = {}
    for e in log:
        cl, sp = px.get(e["symbol"]) or ({}, {})
        c = {d: v for d, v in cl.items() if d <= asof}
        before = [d for d in sorted(c) if d < e["date"]]
        rows[e["key"]] = {"prev": c[before[-1]] if before else None, "closes": {d: v for d, v in c.items() if d >= e["date"]}}
        f = 1
        for d, x in sp.items():
            f *= x if d > e["date"] else 1
        if f != 1:
            rows[e["key"]]["split"] = f
    print("backfill:", len(rows), "entries,", len(sessions), "sessions,", sum(v is None for v in px.values()), "stocks without bars")
    return {"sessions": sessions, "rows": rows}


def update(log_p, res_p, stocks_p, build_p):
    log = [e for e in load(log_p, []) if e.get("key") and e.get("symbol")]
    asof = json.load(open(build_p))[0]["asof"]
    res = load(res_p, None)
    if not res or not res.get("rows"):
        res = backfill(log, asof)
    elif res["sessions"] and asof > res["sessions"][-1]:
        # an evening that never ran: the sessions since are read again from Yahoo, or the day counts would shift
        spy = yahoo("SPY", res["sessions"][0])
        if spy and any(res["sessions"][-1] < d < asof for d in spy[0]):
            again = backfill(log, asof)
            res["sessions"] = again["sessions"]
            for k, r in again["rows"].items():
                if r["closes"] and not (res["rows"].get(k) or {}).get("done"):
                    res["rows"][k] = r
    st = {s["symbol"]: s for s in json.load(open(stocks_p))}
    if log and asof >= min(e["date"] for e in log) and asof not in res["sessions"]:
        res["sessions"] = sorted(res["sessions"] + [asof])
    n = 0
    for e in log:
        r = res["rows"].setdefault(e["key"], {"prev": None, "closes": {}})
        if r.get("done"):
            continue
        s = st.get(e["symbol"]) or {}
        if s.get("price") and not s.get("no_new_price") and asof >= e["date"] and asof not in r.setdefault("closes", {}):
            i = res["sessions"].index(asof) if asof in res["sessions"] else 0
            if i:
                rescale(r, s["price"], s.get("chg_1d"), res["sessions"][i - 1])
            r["closes"][asof] = s["price"]
            n += 1
            if asof == e["date"] and not r.get("prev") and s.get("chg_1d") is not None and s["chg_1d"] > -100:
                r["prev"] = round(s["price"] / (1 + s["chg_1d"] / 100), 4)
        fill(e, r, res["sessions"])
    json.dump(res, open(res_p, "w"), separators=(",", ":"))
    print(json.dumps({"asof": asof, "closes_recorded": n, "rows": len(res["rows"]), "sessions": len(res["sessions"])}))


def table(log_p, res_p):
    log, res = load(log_p, []), load(res_p, {"rows": {}})
    g = collections.defaultdict(list)
    for e in log:
        r = res["rows"].get(e["key"])
        if r and r.get("d0_pct") is not None:
            g[(e["direction"], e["grade"])].append(r)
    avg = lambda R, k: (lambda v: f"{sum(v) / len(v):+.2f}% ({len(v)})" if v else "-")([x[k] for x in R if x.get(k) is not None])
    for k in sorted(g, key=lambda k: (k[0] != "up", k[1])):
        R = g[k]
        held = [x["held"] for x in R if x.get("held") is not None]
        print(f"{k[0]:5}{k[1]:3} n={len(R):4} held {100 * sum(held) / max(1, len(held)):3.0f}%  gap day {avg(R, 'd0_pct'):16} 1 day {avg(R, 'r1'):16} 5 days {avg(R, 'r5'):16} 20 days {avg(R, 'r20')}")


if __name__ == "__main__":
    {"update": update, "table": table}[sys.argv[1]](*sys.argv[2:])
