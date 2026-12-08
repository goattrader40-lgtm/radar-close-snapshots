#!/usr/bin/env python3
"""5-minute bars (9:30-4:00, SIP, raw) + daily bars for the Squeeze / Flag short check (the user, Dec 7 2026).
Test only: nothing in the portal reads it.

  python3 tools/shorts/fetch_5m.py STOCKS.json START END OUT.json.gz   (needs ALPACA_KEY_ID / ALPACA_SECRET)

Stocks: from the portal's stocks.json, 20-day ADR 3.5%+ and 20-day $ volume $30M+ today (a loose first cut; the exact
$50M / ADR 5% filter is applied per day afterwards, from the daily bars).
"""
import datetime, gzip, json, os, sys, urllib.parse, urllib.request, zoneinfo

NY, UTC = zoneinfo.ZoneInfo("America/New_York"), datetime.timezone.utc
hdr = {"APCA-API-KEY-ID": os.environ["ALPACA_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET"]}
stocks, start, end, out = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
syms = [r["symbol"] for r in json.load(open(stocks))
        if (r.get("adr_20") or 0) >= 3.5 and (r.get("dvol_20_m") or 0) >= 30 and r.get("symbol", "").isalpha()]
extra = os.environ.get("EXTRA", "").split()
syms = sorted(set(syms + extra))
print(len(syms), "stocks")
z = lambda t: t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def get(tf, t0, t1, chunk):
    res, token = {}, None
    while True:
        q = {"symbols": ",".join(chunk), "timeframe": tf, "feed": "sip", "adjustment": "raw", "limit": 10000,
             "start": z(t0), "end": z(t1)}
        if token:
            q["page_token"] = token
        for attempt in range(4):
            try:
                r = json.load(urllib.request.urlopen(urllib.request.Request(
                    "https://data.alpaca.markets/v2/stocks/bars?" + urllib.parse.urlencode(q), headers=hdr), timeout=90))
                break
            except Exception as e:
                print("retry", e)
                if attempt == 3:
                    raise
        for s, bs in (r.get("bars") or {}).items():
            res.setdefault(s, []).extend(bs)
        token = r.get("next_page_token")
        if not token:
            return res


d0, d1 = datetime.date.fromisoformat(start), datetime.date.fromisoformat(end)
t0 = datetime.datetime.combine(d0, datetime.time(9, 30), NY)
t1 = datetime.datetime.combine(d1, datetime.time(16, 0), NY)
data = {"fields5": ["date", "time", "open", "high", "low", "close", "volume"], "fieldsD": ["date", "open", "high", "low", "close", "volume"],
        "m5": {}, "daily": {}}
for i in range(0, len(syms), 50):
    chunk = syms[i:i + 50]
    m = get("5Min", t0, t1, chunk)
    d = get("1Day", t0 - datetime.timedelta(days=50), t1, chunk)
    for s, bs in m.items():
        rows = []
        for b in bs:
            t = datetime.datetime.fromisoformat(b["t"].replace("Z", "+00:00")).astimezone(NY)
            k = t.hour * 60 + t.minute
            if 570 <= k < 960:
                rows.append([t.date().isoformat(), t.strftime("%H:%M"), b["o"], b["h"], b["l"], b["c"], b["v"]])
        data["m5"][s] = rows
    for s, bs in d.items():
        data["daily"][s] = [[b["t"][:10], b["o"], b["h"], b["l"], b["c"], b["v"]] for b in bs]
    print(i + len(chunk), "done", flush=True)
with gzip.open(out, "wt") as f:
    json.dump(data, f, separators=(",", ":"))
print("MB", round(os.path.getsize(out) / 1e6, 1))
