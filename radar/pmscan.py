#!/usr/bin/env python3
"""The 8:25 / 8:40 AM pre-market gap scan for Theme & Group Radar (premarket.yml; until Dec 24 2026 written inside it).

  python3 radar/pmscan.py [out, default premarket/latest.json]

For every liquid stock in close/latest.json (20-day average $ volume $15M+), today's pre-market 5-minute bars from Yahoo
give the gap vs the previous close, the pre-market high / low and the last bar; the stocks gapping 3%+ either way are
saved. The 8:45 grading and the code grader read the file (radar/premarket_build.py prepare), with the live scanner's
price and volume on top.
A morning without Yahoo's bars (Dec 24 2026, a half day: Yahoo's chart had none of the day until the 9:30 open; the
8:25, 8:40 and 8:47 runs all ended "only 0 of 2239 came back, not saving" and the graded list kept the day before):
when under 30% of the stocks come back from Yahoo, the others are read from Alpaca's consolidated-tape 5-minute bars
(radar/pmlive.py alpaca_pm_volume: 15 minutes behind on the free plan, with real volume). "source" in the file says
which; nothing is saved only when both together are under 30%.
Test only (radar-tools `pmdry`): RADAR_TEST_ASOF=YYYY-MM-DDTHH:MM, RADAR_TEST_NO_YAHOO_BARS=1 (see radar/pmlive.py).
"""
import concurrent.futures as cf, datetime, json, os, sys, time, urllib.error, urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pmlive                                                         # noqa: E402

NY = pmlive.NY
H = {"User-Agent": pmlive.UA, "Accept": "application/json, text/plain, */*"}


def get(url, timeout=20):
    with urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=timeout) as r:
        return json.load(r)


def main():
    out_p = sys.argv[1] if len(sys.argv) > 1 else "premarket/latest.json"
    now = pmlive.clock()
    manual = os.environ.get("GITHUB_EVENT_NAME") == "workflow_dispatch"
    if not manual and (now.weekday() >= 5 or not (8 <= now.hour < 9 or (now.hour == 9 and now.minute < 25))):
        print("Outside 8:00-9:25 AM ET on a weekday: nothing to do.")
        return
    # universe: liquid names from the evening snapshot (their last close is the gap reference)
    snap = json.load(open("close/latest.json"))["rows"]
    base = {r["symbol"]: r for r in snap if (r.get("dvol_20") or 0) >= 15e6 and r.get("close")}
    print(f"{len(base)} liquid symbols")
    today = now.date()
    cut = min((9, 30), (now.hour, now.minute)) if pmlive.ASOF else (9, 30)

    def scan(sym):
        if pmlive.NO_YAHOO_BARS:
            return None
        url = ("https://query1.finance.yahoo.com/v8/finance/chart/" + sym.replace("/", "-").replace(".", "-")
               + "?range=2d&interval=5m&includePrePost=true")
        for attempt in range(4):
            try:
                res = get(url)["chart"]["result"][0]
                q = res["indicators"]["quote"][0]
                bars = []
                for t, c, h, l, v in zip(res.get("timestamp") or [], q.get("close") or [], q.get("high") or [],
                                         q.get("low") or [], q.get("volume") or []):
                    ts = datetime.datetime.fromtimestamp(t, NY)
                    if ts.date() == today and (ts.hour, ts.minute) < cut and c is not None:
                        bars.append((ts, c, h or c, l or c, v or 0))
                if not bars:
                    return None
                prev = base[sym]["close"] if base[sym].get("date") != str(today) else None
                if not prev:
                    prev = (res.get("meta") or {}).get("chartPreviousClose")
                if not prev:
                    return None
                last = bars[-1][1]
                vol = sum(b[4] for b in bars)
                dv = sum(b[1] * b[4] for b in bars)
                return {"symbol": sym, "prev_close": round(prev, 4), "pm_last": round(last, 4),
                        "gap_pct": round((last / prev - 1) * 100, 2),
                        "pm_high": round(max(b[2] for b in bars), 4), "pm_low": round(min(b[3] for b in bars), 4),
                        "pm_volume": int(vol), "pm_dvol": round(dv), "last_bar": bars[-1][0].strftime("%H:%M")}
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    return None
                time.sleep(2 * (attempt + 1))
            except Exception:
                time.sleep(2 * (attempt + 1))
        return None

    with cf.ThreadPoolExecutor(12) as pool:
        got = [r for r in pool.map(scan, sorted(base)) if r]
    source = "yahoo"
    if len(got) < 0.3 * len(base):
        # Yahoo's bars are missing: the other stocks from Alpaca's bars (the gap from the same saved close)
        have = {r["symbol"] for r in got}
        vols, asof = pmlive.alpaca_pm_volume(sorted(s for s in base if s not in have), today)
        n0 = len(got)
        for sym, (vol, dv, last, end, _first, hi, lo) in vols.items():
            prev = base[sym]["close"] if base[sym].get("date") != str(today) else None
            if not prev or not last:
                continue
            h, m = map(int, end.split(":"))                           # the bar's end -> its start, as Yahoo's rows have it
            got.append({"symbol": sym, "prev_close": round(prev, 4), "pm_last": round(last, 4),
                        "gap_pct": round((last / prev - 1) * 100, 2),
                        "pm_high": round(hi or last, 4), "pm_low": round(lo or last, 4),
                        "pm_volume": int(vol), "pm_dvol": round(dv),
                        "last_bar": f"{(h * 60 + m - 5) // 60:02d}:{(h * 60 + m - 5) % 60:02d}"})
        source = (f"alpaca bars to {asof.strftime('%H:%M') if asof else '?'} for {len(got) - n0} stocks "
                  f"(Yahoo's chart had pre-market bars for {n0} only)")
        print(source)
    movers = [r for r in got if abs(r["gap_pct"]) >= 3]
    print(f"{len(got)} with pre-market bars, {len(movers)} gapping 3%+ either way")
    if len(got) < 0.3 * len(base):
        sys.exit(f"only {len(got)} of {len(base)} came back, not saving")
    os.makedirs(os.path.dirname(out_p) or ".", exist_ok=True)
    with open(out_p, "w") as f:
        json.dump({"saved_at": now.isoformat(timespec="seconds"), "date": str(today), "scanned": len(got), "source": source,
                   "rows": sorted(movers, key=lambda r: -r["pm_dvol"])}, f, separators=(",", ":"))


if __name__ == "__main__":
    main()
