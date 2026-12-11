#!/usr/bin/env python3
"""Test only (Dec 10 2026): 1-minute regular-session bars of a few liquid names, ~2 years, for the Market Profile
backtest (prior-day value area "80% rule" and the initial-balance first test). Nothing live reads it.

  python3 tools/mp/fetch_mp.py <out.npz> <status.json> START END SYM ...   (needs ALPACA_KEY_ID / ALPACA_SECRET)
  -> npz: syms, dates, bars[sym, day, minute 0..389, (open, high, low, close in cents, volume)] int32 (split-adjusted;
     a minute with no trade = the previous close, volume 0), last[sym, day] = last minute that traded (-1 = no data)
"""
import datetime, json, os, sys, time, traceback, urllib.error, urllib.parse, urllib.request, zoneinfo
import numpy as np

NY, UTC = zoneinfo.ZoneInfo("America/New_York"), datetime.timezone.utc
out_npz, out_status = sys.argv[1], sys.argv[2]
status = {"ok": False, "pages": 0, "errors": []}


def run():
    hdr = {"APCA-API-KEY-ID": os.environ["ALPACA_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET"]}
    start, end = datetime.date.fromisoformat(sys.argv[3]), datetime.date.fromisoformat(sys.argv[4])
    syms = sys.argv[5:]
    z = lambda t: t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    cap = datetime.datetime.now(UTC) - datetime.timedelta(minutes=20)   # the SIP feed refuses the last 15 minutes
    raw = {s: {} for s in syms}                                          # sym -> date -> {minute: (o, h, l, c, v)}
    d = start
    while d <= end:
        d2 = min(end, (d.replace(day=1) + datetime.timedelta(days=32)).replace(day=1) - datetime.timedelta(days=1))
        t0 = datetime.datetime.combine(d, datetime.time(9, 30), NY)
        t1 = min(datetime.datetime.combine(d2, datetime.time(16, 0), NY), cap)
        token = None
        while t0 < t1:
            q = {"symbols": ",".join(syms), "timeframe": "1Min", "feed": "sip", "adjustment": "split", "limit": 10000,
                 "start": z(t0), "end": z(t1)}
            if token:
                q["page_token"] = token
            url = "https://data.alpaca.markets/v2/stocks/bars?" + urllib.parse.urlencode(q)
            for attempt in range(8):
                try:
                    r = json.load(urllib.request.urlopen(urllib.request.Request(url, headers=hdr), timeout=90)); break
                except urllib.error.HTTPError as e:
                    if e.code == 429 or e.code >= 500:
                        time.sleep(5 + 5 * attempt); continue
                    raise RuntimeError(f"HTTP {e.code} {e.read()[:200]!r} for {d}")
                except Exception:
                    time.sleep(5 + 5 * attempt)
            else:
                raise RuntimeError(f"gave up on {d}")
            status["pages"] += 1
            for s, bs in (r.get("bars") or {}).items():
                for b in bs:
                    t = datetime.datetime.fromisoformat(b["t"].replace("Z", "+00:00")).astimezone(NY)
                    k = t.hour * 60 + t.minute - 570
                    if 0 <= k < 390:
                        raw[s].setdefault(t.date().isoformat(), {})[k] = (b["o"], b["h"], b["l"], b["c"], b["v"])
            token = r.get("next_page_token")
            time.sleep(0.35)
            if not token:
                break
        print(d, status["pages"], "pages", flush=True)
        d = d2 + datetime.timedelta(days=1)
    dates = sorted({x for s in syms for x in raw[s]})
    bars = np.zeros((len(syms), len(dates), 390, 5), dtype=np.int32)
    last = np.full((len(syms), len(dates)), -1, dtype=np.int16)
    for i, s in enumerate(syms):
        for j, dt in enumerate(dates):
            m = raw[s].get(dt)
            if not m:
                continue
            last[i, j] = max(m)
            prev = round(m[min(m)][0] * 100)
            for k in range(390):
                if k in m:
                    o, h, l, c, v = m[k]
                    bars[i, j, k] = (round(o * 100), round(h * 100), round(l * 100), round(c * 100), min(int(v), 2**31 - 1))
                    prev = round(c * 100)
                else:
                    bars[i, j, k] = (prev, prev, prev, prev, 0)
    np.savez_compressed(out_npz, syms=np.array(syms), dates=np.array(dates), bars=bars, last=last)
    status.update(ok=True, syms=syms, days=len(dates), first=dates[0], last=dates[-1],
                  per_sym={s: len(raw[s]) for s in syms}, mb=round(os.path.getsize(out_npz) / 1e6, 1))


try:
    run()
except Exception:
    status["errors"].append(traceback.format_exc()[-1500:])
json.dump(status, open(out_status, "w"))
print(json.dumps(status)[:600])
