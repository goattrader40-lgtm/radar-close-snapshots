#!/usr/bin/env python3
"""Today's open of a few stocks from each source the job could use (the user, Dec 1 2026, AZTA: the job's open 50.42, the
user's chart 50.00): Yahoo's daily bar and first 1-minute bar, Alpaca's (SIP) daily bar, first 1-minute bar and the first
trades from 9:30 with their conditions (O / Q = the exchange's opening print). probe_open.py out.json SYM ..."""
import datetime, json, os, sys, urllib.parse, urllib.request, zoneinfo
NY = zoneinfo.ZoneInfo("America/New_York")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
hdr = {"APCA-API-KEY-ID": os.environ.get("ALPACA_KEY_ID", ""), "APCA-API-SECRET-KEY": os.environ.get("ALPACA_SECRET", "")}
d = datetime.datetime.now(NY).date()
if len(sys.argv) > 2 and sys.argv[2][:2] == "20":
    d = datetime.date.fromisoformat(sys.argv.pop(2))
utc = lambda h, m, s=0: datetime.datetime(d.year, d.month, d.day, h, m, s, tzinfo=NY).astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def get(url, h):
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=30) as r:
        return json.load(r)


out = {"date": d.isoformat()}
for s in sys.argv[2:]:
    o = out[s] = {}
    for iv, key in (("1d", "yahoo_daily"), ("1m", "yahoo_1min")):
        try:
            p1 = int(datetime.datetime(d.year, d.month, d.day, 4, 0, tzinfo=NY).timestamp())
            r = get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?period1={p1}&period2={p1 + 72000}&interval={iv}", UA)["chart"]["result"][0]
            q = r["indicators"]["quote"][0]
            rows = []
            for t, op, hi, lo, c in zip(r.get("timestamp") or [], q.get("open") or [], q.get("high") or [], q.get("low") or [], q.get("close") or []):
                ts = datetime.datetime.fromtimestamp(t, NY)
                if op and ts.date() == d and (iv == "1d" or (ts.hour, ts.minute) >= (9, 30)):
                    rows.append([ts.strftime("%H:%M"), op, hi, lo, c])
            o[key] = rows[:3]
            if iv == "1d":
                o["yahoo_meta"] = {k: r["meta"].get(k) for k in ("regularMarketPrice", "regularMarketDayHigh", "regularMarketDayLow", "chartPreviousClose", "exchangeName")}
        except Exception as e:
            o[key] = repr(e)
    for tf, key, a, b in (("1Day", "alpaca_daily", utc(0, 0), utc(23, 59)), ("1Min", "alpaca_1min", utc(9, 30), utc(9, 33))):
        try:
            r = get("https://data.alpaca.markets/v2/stocks/bars?" + urllib.parse.urlencode({"symbols": s, "timeframe": tf, "start": a, "end": b, "feed": "sip", "adjustment": "raw"}), hdr)
            o[key] = [[x["t"][11:16], x["o"], x["h"], x["l"], x["c"], x["v"]] for x in (r.get("bars") or {}).get(s, [])][:3]
        except Exception as e:
            o[key] = repr(e)
    try:
        r = get(f"https://data.alpaca.markets/v2/stocks/{s}/trades?" + urllib.parse.urlencode({"start": utc(9, 30), "end": utc(9, 31), "limit": 10000, "feed": "sip"}), hdr)
        tr = r.get("trades") or []
        o["alpaca_first_trades"] = [[t["t"][11:23], t["p"], t["s"], t.get("x"), "".join(t.get("c") or [])] for t in tr[:8]]
        o["alpaca_opening_prints"] = [[t["t"][11:23], t["p"], t["s"], t.get("x"), "".join(t.get("c") or [])] for t in tr if set(t.get("c") or []) & {"O", "Q"}][:4]
        o["alpaca_first_minute"] = {"trades": len(tr), "high": max((t["p"] for t in tr), default=None), "low": min((t["p"] for t in tr), default=None),
                                    "high_100plus": max((t["p"] for t in tr if t["s"] >= 100), default=None)}
    except Exception as e:
        o["alpaca_first_trades"] = repr(e)
json.dump(out, open(sys.argv[1], "w"), indent=1)
