#!/usr/bin/env python3
"""Test of the user's "stuck at resistance" short (task 1b, Dec 5 2026), before it is coded anywhere.

  python3 scanner/probe_failhigh.py --bars BARS.json.gz --out OUT.json      (needs ALPACA_KEY_ID / ALPACA_SECRET)

The user's read of DOCU Dec 4 2026 (5-minute candles):
  9:30 sets the opening range (high 92.00); 9:35 pokes over it (93.33) but closes back under: its high is the LID;
  9:40, 9:45 (full green body) and 9:50 (tight at the high) all stay under the lid: bulls cannot make a higher high;
  9:55 closes under the low of the candle with the highest close (9:50, low 92.00) = SHORT (close 91.72).
  "Whole point is getting stuck, hitting resistance": the lid should sit in a resistance zone.

Days tested (2 years of daily bars): a gap of 8%+ over the prior close, the day's volume 2x+ its 20-day average,
ADR 3.5%+ (the user: mainly over 5; both groups are reported), price $5+, $5M+ a day over 20 days.
The pattern, on Alpaca SIP 5-minute candles, first hour:
  1. The 9:30 candle's high = the opening-range high (ORH).
  2. The first later candle that trades over the ORH must close back at or under it: its high is the lid (a close
     over the ORH first = a breakout, no setup that day).
  3. After the lid no candle trades over the lid (0.1% leeway: "I missed cents, all good"), else no setup.
  4. SHORT: the first candle after the lid that closes under the low of the candle with the highest close so far.
     Counted when it closes by 10:15 (first 45 minutes) and by 10:30 (first hour).
Resistance zones, as of the day before, the same as the user's Moving Averages resistance script:
  the highs as ranges (1M, 3M, 6M, 9M, 52W, 2Y, 3Y: bottom = the period's highest close, top = its highest high,
  from 5 years of daily bars), and broken support (the script's rules). The lid is "in a zone" when it is inside
  one, or within 0.1 ADR of it; "near" within 0.25 ADR.
Also reported, not part of the script's zones: the nearest past swing high of the last 2 years (a daily high that
  is the highest of the 10 days on each side), because DOCU Dec 4 stalled at the May-June 2025 highs (92.97-94.67),
  which the script's zones do not draw. "At a swing high" = the lid within 0.25 ADR of one.
Each short is scored to the close: entry = the short candle's close, stop = over the lid. R = lid - entry.
  stopped = a later candle traded over the lid; else out at the 4 PM close. Also the best move (to the day's low
  after the entry) in R and in %.
"""
import argparse, collections, concurrent.futures as cf, datetime, gzip, json, os, sys, time, urllib.error, urllib.parse, urllib.request
import zoneinfo

NY = zoneinfo.ZoneInfo("America/New_York")
UTC = datetime.timezone.utc
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
PERIODS = [(21, "1M"), (63, "3M"), (126, "6M"), (189, "9M"), (252, "52W"), (504, "2Y"), (756, "3Y")]
LID_LEEWAY = 0.001


def events(bars, min_adr=3.5):
    out = []
    for s, rows in bars.items():
        if s == "SPY" or len(rows) < 25:
            continue
        for i in range(21, len(rows)):
            d, o, h, l, c, v = rows[i]
            pc = rows[i - 1][4]
            if pc < 5 or o < pc * 1.08:
                continue
            w = rows[i - 20:i]
            av = sum(r[5] for r in w) / 20
            dv = sum(r[4] * r[5] for r in w) / 20
            adr = sum((r[2] / r[3] - 1) * 100 for r in w if r[3] > 0) / 20
            if av <= 0 or v < 2 * av or dv < 5e6 or adr < min_adr:
                continue
            out.append({"symbol": s, "date": d, "gap_pct": round((o / pc - 1) * 100, 1), "vol_x": round(v / av, 1),
                        "adr_pct": round(adr, 1), "prev_close": pc, "open": o})
    return out


def yahoo_daily(sym):
    url = "https://query1.finance.yahoo.com/v8/finance/chart/" + sym.replace("/", "-").replace(".", "-") + "?range=5y&interval=1d"
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=30) as r:
                res = json.load(r)["chart"]["result"][0]
            q = res["indicators"]["quote"][0]
            rows = []
            for t, o, h, l, c, v in zip(res.get("timestamp") or [], q["open"], q["high"], q["low"], q["close"], q["volume"]):
                if None in (o, h, l, c):
                    continue
                d = datetime.datetime.fromtimestamp(t, NY).date().isoformat()
                if rows and rows[-1][0] == d:
                    rows[-1] = [d, o, h, l, c, v or 0]
                else:
                    rows.append([d, o, h, l, c, v or 0])
            return sym, rows
        except Exception:
            time.sleep(3 * (attempt + 1))
    return sym, None


def broken_support(rows, upto):
    """the zones of the resistance script's broken support, still standing after day index upto (inclusive)"""
    zones = []
    for k in range(upto + 1):
        c = rows[k][4]
        zones = [z for z in zones if c <= z[1]]          # a close back over a zone's top: gone
        if k <= 40:
            continue
        w = rows[k - 20:k]
        adr = sum((r[2] / r[3] - 1) * 100 for r in w if r[3] > 0) / 20
        vol = sum(r[5] for r in w) / 20
        low40 = min(r[4] for r in rows[k - 40:k])
        chg = (c / rows[k - 1][4] - 1) * 100
        if adr <= 0 or vol <= 0 or not (chg <= -1.5 * adr and rows[k][5] >= 1.5 * vol and c < low40):
            continue
        i0 = k - 1
        lc = hc = rows[k - 1][4]
        while i0 > 0 and k - i0 < 600:
            pc = rows[i0 - 1][4]
            nl, nh = min(lc, pc), max(hc, pc)
            if nh > nl * (1 + 4 * adr / 100):
                break
            i0 -= 1
            lc, hc = nl, nh
        if k - i0 < 20:
            continue
        zl, zh, touch = lc, lc * (1 + 0.5 * adr / 100), lc * (1 + 0.75 * adr / 100)
        tests, last = 0, -99
        for j in range(i0, k):
            if rows[j][3] <= touch:
                if j - last > 3:
                    tests += 1
                last = j
        if tests >= 3:
            zones = [z for z in zones if not (zl <= z[1] and zh >= z[0])]
            zones.append((zl, zh, "BS " + rows[k][0]))
    return zones


def zones_before(rows, day):
    idx = {r[0]: i for i, r in enumerate(rows)}
    i = idx.get(day)
    if i is None or i < 22:
        return None, None
    prior = rows[:i]
    z = []
    for n, lab in PERIODS:
        if len(prior) < n:
            continue
        w = prior[-n:]
        z.append((max(r[4] for r in w), max(r[2] for r in w), lab))
    z += broken_support(rows, i - 1)
    w = prior[-20:]
    adr_d = sum(r[2] - r[3] for r in w) / 20
    return z, adr_d


def zone_match(lid, zones, adr_d):
    best = None
    for lo, hi, lab in zones:
        dist = 0.0 if lo <= lid <= hi else min(abs(lid - lo), abs(lid - hi))
        if best is None or dist < best[0]:
            best = (dist, lab, lo, hi)
    if best is None or adr_d <= 0:
        return "none", None
    a = best[0] / adr_d
    tag = "in" if a <= 0.1 else "near" if a <= 0.25 else "none"
    return tag, {"zone": best[1], "low": round(best[2], 2), "high": round(best[3], 2), "dist_adr": round(a, 2)}


def swing_high_match(rows, day, lid, adr_d):
    idx = {r[0]: i for i, r in enumerate(rows)}
    i = idx.get(day)
    if i is None or adr_d <= 0:
        return None
    best = None
    for j in range(max(10, i - 504), i - 10):
        h = rows[j][2]
        if h == max(r[2] for r in rows[j - 10:j + 11]):
            dd = abs(lid - h) / adr_d
            if best is None or dd < best[0]:
                best = (dd, rows[j][0], h)
    if best is None:
        return None
    return {"date": best[1], "high": round(best[2], 2), "dist_adr": round(best[0], 2)}


def alpaca_5min(syms, day, hdr):
    t0 = datetime.datetime.fromisoformat(day).replace(hour=9, minute=30, tzinfo=NY)
    z = lambda t: t.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    q = {"symbols": ",".join(x.replace("/", ".") for x in syms), "timeframe": "5Min", "feed": "sip", "adjustment": "raw",
         "limit": 10000, "start": z(t0), "end": z(t0 + datetime.timedelta(minutes=390))}
    out = {}
    while True:
        res = None
        for attempt in range(5):
            try:
                with urllib.request.urlopen(urllib.request.Request("https://data.alpaca.markets/v2/stocks/bars?" + urllib.parse.urlencode(q),
                                                                   headers=hdr), timeout=60) as r:
                    res = json.load(r)
                break
            except urllib.error.HTTPError as e:
                time.sleep(15 if e.code == 429 else 3 * (attempt + 1))
            except Exception:
                time.sleep(3 * (attempt + 1))
        if res is None:
            return out
        for s, rows in (res.get("bars") or {}).items():
            out.setdefault(s.replace(".", "/"), []).extend(rows)
        if not res.get("next_page_token"):
            break
        q["page_token"] = res["next_page_token"]
    for s, rows in out.items():
        cs = []
        for b in rows:
            t = datetime.datetime.fromisoformat(b["t"].replace("Z", "+00:00")).astimezone(NY)
            if datetime.time(9, 30) <= t.time() < datetime.time(16, 0):
                cs.append((t.strftime("%H:%M"), b["o"], b["h"], b["l"], b["c"]))
        out[s] = sorted(cs)
    return out


def pattern(cs):
    """the user's DOCU read on 5-minute candles; returns the setup or None"""
    if not cs or cs[0][0] != "09:30":
        return None
    orh = cs[0][2]
    lid = lid_i = None
    for k in range(1, len(cs)):
        tm, o, h, l, c = cs[k]
        if tm >= "10:30":
            return None
        if lid is None:
            if h > orh:
                if c > orh:
                    return None                   # a breakout over the opening range: not this setup
                lid, lid_i = h, k
            continue
        if h > lid * (1 + LID_LEEWAY):
            return None                           # traded over the lid: not stuck
        hc = max(range(k), key=lambda j: cs[j][4])
        if c < cs[hc][3]:
            return {"orh": orh, "lid": lid, "lid_time": cs[lid_i][0], "hc_time": cs[hc][0], "hc_low": cs[hc][3],
                    "short_time": tm, "entry": c, "k": k}
    return None


def score(cs, s):
    lid, e, k = s["lid"], s["entry"], s["k"]
    risk = lid - e
    if risk <= 0:
        return None
    low = e
    stopped = None
    for tm, o, h, l, c in cs[k + 1:]:
        if h > lid * (1 + LID_LEEWAY):
            stopped = tm
            break
        low = min(low, l)
    close = cs[-1][4]
    r_close = -1.0 if stopped else (e - close) / risk
    return {"risk_pct": round(risk / e * 100, 2), "stopped": stopped, "r_result": round(r_close, 2),
            "best_r": round((e - low) / risk, 2), "best_pct": round((e - low) / e * 100, 2),
            "close": close, "to_close_pct": round((e - close) / e * 100, 2)}


def summary(rows):
    if not rows:
        return {"n": 0}
    n = len(rows)
    rr = [r["r_result"] for r in rows]
    return {"n": n, "win_rate": round(100 * sum(1 for x in rr if x > 0) / n), "stopped_pct": round(100 * sum(1 for r in rows if r["stopped"]) / n),
            "avg_r": round(sum(rr) / n, 2), "avg_best_r": round(sum(r["best_r"] for r in rows) / n, 2),
            "reached_1r_pct": round(100 * sum(1 for r in rows if r["best_r"] >= 1) / n),
            "reached_2r_pct": round(100 * sum(1 for r in rows if r["best_r"] >= 2) / n),
            "avg_best_pct": round(sum(r["best_pct"] for r in rows) / n, 2), "avg_risk_pct": round(sum(r["risk_pct"] for r in rows) / n, 2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with gzip.open(a.bars, "rt") as f:
        bars = json.load(f)["bars"]
    ev = events(bars)
    print(f"{len(ev)} gap days (8%+ gap, 2x+ volume, ADR 3.5%+)")
    syms = sorted({e["symbol"] for e in ev})
    daily = {}
    with cf.ThreadPoolExecutor(10) as pool:
        for s, rows in pool.map(yahoo_daily, syms):
            if rows:
                daily[s] = rows
    print(f"5-year daily bars for {len(daily)} of {len(syms)} symbols")
    hdr = {"APCA-API-KEY-ID": os.environ["ALPACA_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET"]}
    by_day = collections.defaultdict(list)
    for e in ev:
        by_day[e["date"]].append(e)
    shorts, n_days, n_bars = [], 0, 0
    for day in sorted(by_day):
        es = by_day[day]
        cs_all = {}
        names = [e["symbol"] for e in es]
        for j in range(0, len(names), 100):
            cs_all.update(alpaca_5min(names[j:j + 100], day, hdr))
        n_days += 1
        for e in es:
            cs = cs_all.get(e["symbol"])
            if not cs:
                continue
            n_bars += 1
            s = pattern(cs)
            if not s:
                continue
            sc = score(cs, s)
            if not sc:
                continue
            zs, adr_d = zones_before(daily.get(e["symbol"]) or [], day)
            tag, zinfo = zone_match(s["lid"], zs or [], adr_d or 0) if zs else ("unknown", None)
            sw = swing_high_match(daily.get(e["symbol"]) or [], day, s["lid"], adr_d or 0)
            s.pop("k")
            shorts.append(dict(e, **s, **sc, zone_tag=tag, zone=zinfo, swing=sw, at_swing=bool(sw and sw["dist_adr"] <= 0.25),
                               first45=s["short_time"] <= "10:10"))
    print(f"{n_days} days, {n_bars} gap days with 5-minute bars, {len(shorts)} shorts")
    groups = {}
    for name, f in [("all", lambda r: True),
                    ("first 45 min", lambda r: r["first45"]),
                    ("first 45 min, ADR 5%+", lambda r: r["first45"] and r["adr_pct"] >= 5),
                    ("first 45 min, lid in a zone", lambda r: r["first45"] and r["zone_tag"] == "in"),
                    ("first 45 min, lid in or near a zone", lambda r: r["first45"] and r["zone_tag"] in ("in", "near")),
                    ("first 45 min, lid not near a zone", lambda r: r["first45"] and r["zone_tag"] == "none"),
                    ("first 45 min, ADR 5%+, lid in or near a zone", lambda r: r["first45"] and r["adr_pct"] >= 5 and r["zone_tag"] in ("in", "near")),
                    ("first 45 min, ADR 5%+, lid not near a zone", lambda r: r["first45"] and r["adr_pct"] >= 5 and r["zone_tag"] == "none"),
                    ("first 45 min, lid at a past swing high", lambda r: r["first45"] and r["at_swing"]),
                    ("first 45 min, lid in/near a zone or at a swing high", lambda r: r["first45"] and (r["at_swing"] or r["zone_tag"] in ("in", "near"))),
                    ("first 45 min, lid at no zone and no swing high", lambda r: r["first45"] and not r["at_swing"] and r["zone_tag"] == "none"),
                    ("10:15-10:30 only", lambda r: not r["first45"])]:
        groups[name] = summary([r for r in shorts if f(r)])
        print(name, groups[name])
    docu = [r for r in shorts if r["symbol"] == "DOCU" and r["date"] == "2026-12-04"]
    print("DOCU Dec 4:", docu)
    with open(a.out, "w") as f:
        json.dump({"made": datetime.datetime.now(NY).isoformat(timespec="seconds"), "about": __doc__,
                   "gap_days": len(ev), "gap_days_with_bars": n_bars, "groups": groups, "docu_dec4": docu,
                   "shorts": sorted(shorts, key=lambda r: (r["date"], r["symbol"]))}, f, separators=(",", ":"))


if __name__ == "__main__":
    main()
