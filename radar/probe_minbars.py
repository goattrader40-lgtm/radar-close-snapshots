#!/usr/bin/env python3
"""One past day's minute bars for a few stocks, to read the chart (the gap-day retest, Dec 5 2026: BOX Dec 2).

  python3 radar/probe_minbars.py <out.json> DATE SYM ... [DATE SYM ...]   (needs ALPACA_KEY_ID / ALPACA_SECRET)
  -> {"days": {DATE: {"SYM": {"min": [[minute after 9:30, open, high, low, close, volume], ...] (9:30-4:00, SIP, raw),
                            "daily": [[date, open, high, low, close, volume], ...] (the 40 sessions up to DATE)}}}}
Test only: nothing reads it.
"""
import datetime, json, os, sys, urllib.parse, urllib.request, zoneinfo

NY, UTC = zoneinfo.ZoneInfo("America/New_York"), datetime.timezone.utc
hdr = {"APCA-API-KEY-ID": os.environ["ALPACA_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET"]}
# "DATE SYM ... [DATE SYM ...]": several days in one run
plan, cur = [], None
for a in sys.argv[2:]:
    if a[:2] == "20" and "-" in a:
        cur = (datetime.date.fromisoformat(a), []); plan.append(cur)
    else:
        cur[1].append(a)
z = lambda t: t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def get(tf, start, end, syms):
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


res = {"days": {}}
for day, syms in plan:
    t0 = datetime.datetime.combine(day, datetime.time(9, 30), NY)
    mins = get("1Min", t0, t0 + datetime.timedelta(minutes=390), syms)
    # the SIP feed refuses the last 15 minutes: a day's end capped at 16 minutes ago (Dec 7 2026, a same-day run: 403)
    end = min(t0 + datetime.timedelta(hours=8), datetime.datetime.now(UTC) - datetime.timedelta(minutes=16))
    days = get("1Day", t0 - datetime.timedelta(days=70), end, syms)
    out = res["days"].setdefault(day.isoformat(), {})
    for s in syms:
        m = []
        for b in mins.get(s, []):
            t = datetime.datetime.fromisoformat(b["t"].replace("Z", "+00:00")).astimezone(NY)
            k = (t.hour * 60 + t.minute) - 570
            if 0 <= k < 390:
                m.append([k, b["o"], b["h"], b["l"], b["c"], b["v"]])
        d = [[b["t"][:10], b["o"], b["h"], b["l"], b["c"], b["v"]] for b in days.get(s, [])][-40:]
        out[s] = {"min": m, "daily": d}
        print(day, s, len(m), "minutes,", len(d), "days")
json.dump(res, open(sys.argv[1], "w"), separators=(",", ":"))
