#!/usr/bin/env python3
"""Does the pre-market volume of a 5%+ gap-up say anything about its day? (the user, Dec 1 2026: ADEA / FIVN gapped on news with
almost no pre-market volume: "you can look at history yourself to come up with idea"). Every gap-up of the code-grade log
(radar-data codegrade_log.json), Alpaca SIP bars: the pre-market volume 4:00-9:25 as a % of the 20-day average volume, the
gap at the open, and the day: closed over its open, open -> close %, open -> high %, the day's volume vs the average.
probe_pmvolhist.py codegrade_log.json out.json"""
import collections, datetime, json, os, statistics, sys, time, urllib.parse, urllib.request, zoneinfo
NY = zoneinfo.ZoneInfo("America/New_York")
hdr = {"APCA-API-KEY-ID": os.environ.get("ALPACA_KEY_ID", ""), "APCA-API-SECRET-KEY": os.environ.get("ALPACA_SECRET", "")}


def get(params):
    out, tok = [], None
    while True:
        q = dict(params, limit=10000, feed="sip", adjustment="raw")
        if tok:
            q["page_token"] = tok
        for i in range(4):
            try:
                with urllib.request.urlopen(urllib.request.Request("https://data.alpaca.markets/v2/stocks/bars?" + urllib.parse.urlencode(q), headers=hdr), timeout=30) as r:
                    d = json.load(r)
                break
            except Exception:
                if i == 3:
                    raise
                time.sleep(2 + 3 * i)
        out += (d.get("bars") or {}).get(params["symbols"], [])
        tok = d.get("next_page_token")
        if not tok:
            return out


log = [r for r in json.load(open(sys.argv[1])) if r.get("direction") == "up"]
today = datetime.datetime.now(NY).date().isoformat()
rows, errs = [], 0
for r in log:
    s, d = r["symbol"], datetime.date.fromisoformat(r["date"])
    if r["date"] >= today:
        continue
    utc = lambda dd, h, m: datetime.datetime(dd.year, dd.month, dd.day, h, m, tzinfo=NY).astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    try:
        day = get({"symbols": s, "timeframe": "1Day", "start": utc(d - datetime.timedelta(days=45), 0, 0), "end": utc(d, 23, 59)})
        pm = get({"symbols": s, "timeframe": "5Min", "start": utc(d, 4, 0), "end": utc(d, 9, 24)})
    except Exception:
        errs += 1
        continue
    if len(day) < 12 or day[-1]["t"][:10] != r["date"]:
        continue
    prev, t = day[-21:-1], day[-1]
    avg = sum(x["v"] for x in prev) / len(prev)
    pmv = sum(x["v"] for x in pm)
    if not avg or not t["o"]:
        continue
    c = str(r.get("catalyst") or "")
    rows.append({"date": r["date"], "sym": s, "catalyst": c, "news": r.get("news"), "own": not c.startswith(("No company news", "Sector move", "Earlier news")) and bool(c),
                 "pm_pct": round(100 * pmv / avg, 2), "gap": round(100 * (t["o"] / prev[-1]["c"] - 1), 2), "oc": round(100 * (t["c"] / t["o"] - 1), 2),
                 "oh": round(100 * (t["h"] / t["o"] - 1), 2), "rv": round(t["v"] / avg, 2), "price": t["o"]})


def stat(v):
    if not v:
        return {"n": 0}
    return {"n": len(v), "closed_over_open_pct": round(100 * sum(x["oc"] > 0 for x in v) / len(v)), "avg_open_to_close": round(statistics.mean(x["oc"] for x in v), 2),
            "median_open_to_close": round(statistics.median(x["oc"] for x in v), 2), "avg_open_to_high": round(statistics.mean(x["oh"] for x in v), 2),
            "day_vol_2x_pct": round(100 * sum(x["rv"] >= 2 for x in v) / len(v)), "median_day_vol": round(statistics.median(x["rv"] for x in v), 2)}


B = [(0, 1), (1, 3), (3, 5), (5, 10), (10, 1e9)]
name = lambda a, b: f"{a:g}-{b:g}%" if b < 1e9 else f"{a:g}%+"
out = {"built": today, "gap_ups": len(rows), "errors": errs, "days": len({x["date"] for x in rows}),
       "all_gap5": {name(a, b): stat([x for x in rows if x["gap"] >= 5 and a <= x["pm_pct"] < b]) for a, b in B},
       "own_news_gap5": {name(a, b): stat([x for x in rows if x["gap"] >= 5 and x["own"] and a <= x["pm_pct"] < b]) for a, b in B},
       "own_news_gap5_10plus": {name(a, b): stat([x for x in rows if x["gap"] >= 5 and x["own"] and x["price"] >= 10 and a <= x["pm_pct"] < b]) for a, b in B},
       "under3_vs_3plus_own_news": {"under 3%": stat([x for x in rows if x["gap"] >= 5 and x["own"] and x["pm_pct"] < 3]), "3%+": stat([x for x in rows if x["gap"] >= 5 and x["own"] and x["pm_pct"] >= 3])},
       "gap_5_8_own_news": {"under 3%": stat([x for x in rows if 5 <= x["gap"] < 8 and x["own"] and x["pm_pct"] < 3]), "3%+": stat([x for x in rows if 5 <= x["gap"] < 8 and x["own"] and x["pm_pct"] >= 3])},
       "rows": rows}
json.dump(out, open(sys.argv[2], "w"), indent=1)
print({k: v for k, v in out.items() if k != "rows"})
