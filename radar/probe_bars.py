#!/usr/bin/env python3
"""One past day's minute bars for a few stocks, to read the chart (the gap-day retest, Dec 5 2026: BOX Dec 2).

  python3 radar/probe_bars.py <out.json> DATE SYM ...   (needs ALPACA_KEY_ID / ALPACA_SECRET)
  -> {"date": DATE, "SYM": {"min": [[minute after 9:30, open, high, low, close, volume], ...] (9:30-4:00, SIP, raw),
                            "daily": [[date, open, high, low, close, volume], ...] (the 40 sessions up to DATE)}}
Test only: nothing reads it.
"""
import datetime, json, os, sys, urllib.parse, urllib.request, zoneinfo

NY, UTC = zoneinfo.ZoneInfo("America/New_York"), datetime.timezone.utc
hdr = {"APCA-API-KEY-ID": os.environ["ALPACA_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET"]}
day = datetime.date.fromisoformat(sys.argv[2])
syms = sys.argv[3:]
z = lambda t: t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def get(tf, start, end):
    out, token = {}, None
    while True:
        q = {"symbols": ",".join(syms), "timeframe": tf, "feed": "sip", "adjustment": "raw", "limit": 10000,
             "start": z(start), "end": z(end)}
        if token:
            q["page_token"] = token
        r = json.load(urllib.request.urlopen(urllib.request.Request(
            "https://data.alpaca.markets/v2/stocks/bars?" + urllib.parse.urlencode(q), headers=hdr), timeout=60))
        for s, bs in (r.get("bars") or {}).items():
            out.setdefault(s, []).extend(bs)
        token = r.get("next_page_token")
        if not token:
            return out


t0 = datetime.datetime.combine(day, datetime.time(9, 30), NY)
mins = get("1Min", t0, t0 + datetime.timedelta(minutes=390))
days = get("1Day", t0 - datetime.timedelta(days=70), t0 + datetime.timedelta(hours=8))
res = {"date": day.isoformat()}
for s in syms:
    m = []
    for b in mins.get(s, []):
        t = datetime.datetime.fromisoformat(b["t"].replace("Z", "+00:00")).astimezone(NY)
        k = (t.hour * 60 + t.minute) - 570
        if 0 <= k < 390:
            m.append([k, b["o"], b["h"], b["l"], b["c"], b["v"]])
    d = [[b["t"][:10], b["o"], b["h"], b["l"], b["c"], b["v"]] for b in days.get(s, [])][-40:]
    res[s] = {"min": m, "daily": d}
    print(s, len(m), "minutes,", len(d), "days")
json.dump(res, open(sys.argv[1], "w"), separators=(",", ":"))
