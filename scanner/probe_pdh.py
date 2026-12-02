"""One-off question (the user, Dec 2 2026): which liquid stocks opened above the previous day's high (PDH), came back
to touch it, and stayed above it today? Read-only: publishes radar-data probe_pdh.json, changes no list or alert.
  liquid = the Launches list minimums (scanner/settings.json "launch": $10+, 20-day $ volume and shares, 20-day ADR)
  opened above: today's open > PDH
  touched: today's low <= PDH (at it or under it; the user, Dec 2: "touched or went below")
  stayed above: no 5-minute candle closed under the PDH, and the last price is over it
Usage: python3 scanner/probe_pdh.py OUT.json"""
import concurrent.futures as cf, datetime, json, os, sys, time, urllib.request, zoneinfo
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import fetch  # noqa: E402

NY = zoneinfo.ZoneInfo("America/New_York")
LQ = json.load(open(os.path.join(HERE, "settings.json")))["launch"]
TOUCH = 1.0


def chart(sym, rng, iv):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym.replace('/', '-').replace('.', '-')}?range={rng}&interval={iv}"
    for a in range(4):
        try:
            res = fetch.get(url)["chart"]["result"][0]
            q = res["indicators"]["quote"][0]
            out = []
            for t, o, h, l, c, v in zip(res.get("timestamp") or [], q["open"], q["high"], q["low"], q["close"], q["volume"]):
                if None in (o, h, l, c):
                    continue
                out.append([datetime.datetime.fromtimestamp(t, NY), o, h, l, c, v or 0])
            return out
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return []
            time.sleep(3 * (a + 1))
        except Exception:
            time.sleep(3 * (a + 1))
    return []


def daily(sym):
    b = chart(sym, "3mo", "1d")
    d = {}
    for t, o, h, l, c, v in b:
        d[t.date()] = [o, h, l, c, v]
    return sym, sorted(d.items())


def main(out):
    caps, _ = fetch.symbols()
    today = datetime.datetime.now(NY).date()
    cands, nliq = [], 0
    with cf.ThreadPoolExecutor(12) as pool:
        for sym, rows in pool.map(daily, sorted(caps)):
            if len(rows) < 22 or rows[-1][0] != today:
                continue
            prev = rows[-21:-1]
            pc = prev[-1][1][3]
            avgv = sum(r[1][4] for r in prev) / 20
            dv = sum(r[1][3] * r[1][4] for r in prev) / 20 / 1e6
            adr = sum(100 * (r[1][1] / r[1][2] - 1) for r in prev) / 20
            if not (pc >= LQ["min_price"] and avgv >= LQ["min_avg_vol_20d"] and dv >= LQ["min_dollar_vol_20d_millions"] and adr >= LQ["min_adr"]):
                continue
            nliq += 1
            o, h, l, c, v = rows[-1][1]
            pdh = prev[-1][1][1]
            if o > pdh and l <= pdh * TOUCH:
                cands.append(dict(sym=sym, pdh=round(pdh, 4), open=round(o, 4), low=round(l, 4), last=round(c, 4), prev_close=round(pc, 4),
                                  adr=round(adr, 2), dv20=round(dv, 1), mcap_b=round(caps[sym] / 1e9, 2)))
    print(f"{nliq} liquid, {len(cands)} opened above PDH and touched it")
    rows = []
    for x in cands:
        b = [r for r in chart(x["sym"], "1d", "5m") if r[0].date() == today and (r[0].hour, r[0].minute) >= (9, 30)]
        if not b:
            x["note"] = "no 5-minute chart"; rows.append(x); continue
        pdh = x["pdh"]
        t_touch = next((r[0].strftime("%H:%M") for r in b if r[3] <= pdh * TOUCH), None)
        closes_under = [r[0].strftime("%H:%M") for r in b if r[4] < pdh]
        x.update(touch_time=t_touch, low_vs_pdh=round(100 * (x["low"] / pdh - 1), 2), open_vs_pdh=round(100 * (x["open"] / pdh - 1), 2),
                 last_vs_pdh=round(100 * (b[-1][4] / pdh - 1), 2), last=round(b[-1][4], 4), chg=round(100 * (b[-1][4] / x["prev_close"] - 1), 2),
                 closes_under=len(closes_under), first_close_under=closes_under[0] if closes_under else None,
                 bars=len(b), asof=b[-1][0].strftime("%H:%M"))
        x["held"] = bool(not closes_under and b[-1][4] > pdh)
        rows.append(x)
    rows.sort(key=lambda r: (not r.get("held"), -(r.get("chg") or 0)))
    json.dump({"saved_at": datetime.datetime.now(NY).isoformat(timespec="seconds"), "date": today.isoformat(),
               "rules": {"liquid": LQ, "touch_within_pct": 0, "held": "no 5-min close under PDH and last over it"},
               "liquid": nliq, "rows": rows}, open(out, "w"), indent=1, default=str)


if __name__ == "__main__":
    main(sys.argv[1])
