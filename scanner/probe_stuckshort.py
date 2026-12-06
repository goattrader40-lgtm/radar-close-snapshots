#!/usr/bin/env python3
"""Test of the "Stuck short" mark of the TradingView short script (Dec 6 2026), before deciding how resistance is drawn.

  python3 scanner/probe_stuckshort.py --bars BARS.json.gz --out OUT.json      (needs ALPACA_KEY_ID / ALPACA_SECRET)

The short script's rule, default settings, on 5-minute candles (Alpaca SIP, 9:30-16:00), every day starts fresh:
  pivot = a candle with a higher low, higher high and higher close than the one before (never the 9:30 candle);
  new pivot = a higher low and a higher close than the pivot; SHORT = the first close under the pivot's low;
  after a short nothing new until a close over the short candle's high.
"Stuck short" = a SHORT whose pivot candle's high sits at a period high, as of the day before (1M, 3M, 6M, 9M,
  52W, 2Y, 3Y, 4Y, 5Y, all-time, from 10 years of Yahoo daily bars). Three ways of "at" are compared:
  point = within 0.25 ADR of the period's highest high (what the script does now);
  band  = inside the band from the period's highest close to its highest high (the user's resistance);
  band+ = inside the band or within 0.25 ADR of it.
  The user's examples: IONQ Dec 4 2026 12:00 (pivot 11:55 tops 36.22, 1-month high 36.35) is one;
  ENOV Nov 19 2026 (pivot near 27.08, 1-month high 29.89) is not.
Days tested (2 years of daily bars): stocks in play = the day's volume 2x+ its 20-day average, ADR 3.5%+,
  price $5+, $5M+ a day over 20 days, any gap.
Each short is scored to the close: entry = the short candle's close, stop = over the pivot's high (or the short
  candle's high if higher), 0.1% leeway; stopped = a later candle trades over it (-1R), else out at the 4 PM close.
Shorts whose candle closes above the opening-range high are hidden by the script, unless stuck: reported apart.
"""
import argparse, collections, concurrent.futures as cf, datetime, gzip, json, os, sys, time, urllib.error, urllib.parse, urllib.request
import zoneinfo

NY = zoneinfo.ZoneInfo("America/New_York")
UTC = datetime.timezone.utc
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}
PERIODS = [21, 63, 126, 189, 252, 504, 756, 1008, 1260, 10 ** 6]
LEEWAY = 0.001


def events(bars, min_adr=3.5):
    out = []
    for s, rows in bars.items():
        if s == "SPY" or len(rows) < 25:
            continue
        for i in range(21, len(rows)):
            d, o, h, l, c, v = rows[i]
            pc = rows[i - 1][4]
            if pc < 5:
                continue
            w = rows[i - 20:i]
            av = sum(r[5] for r in w) / 20
            dv = sum(r[4] * r[5] for r in w) / 20
            adr = sum((r[2] / r[3] - 1) * 100 for r in w if r[3] > 0) / 20
            if av <= 0 or v < 2 * av or dv < 5e6 or adr < min_adr:
                continue
            out.append({"symbol": s, "date": d, "gap_pct": round((o / pc - 1) * 100, 1), "vol_x": round(v / av, 1), "adr_pct": round(adr, 1)})
    return out


def yahoo_daily(sym):
    url = "https://query1.finance.yahoo.com/v8/finance/chart/" + sym.replace("/", "-").replace(".", "-") + "?range=10y&interval=1d"
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=30) as r:
                res = json.load(r)["chart"]["result"][0]
            q = res["indicators"]["quote"][0]
            rows = []
            for t, o, h, l, c in zip(res.get("timestamp") or [], q["open"], q["high"], q["low"], q["close"]):
                if None in (o, h, l, c):
                    continue
                d = datetime.datetime.fromtimestamp(t, NY).date().isoformat()
                if rows and rows[-1][0] == d:
                    rows[-1] = [d, o, h, l, c]
                else:
                    rows.append([d, o, h, l, c])
            return sym, rows
        except Exception:
            time.sleep(3 * (attempt + 1))
    return sym, None


def levels(rows, day):
    """the period highs (highest close, highest high) and the 20-day ADR in $, as of the day before"""
    idx = {r[0]: i for i, r in enumerate(rows)}
    i = idx.get(day)
    if i is None or i < 21:
        return None, None
    out = []
    for n in PERIODS:
        w = rows[max(0, i - n):i]
        out.append((max(r[4] for r in w), max(r[2] for r in w)))
    adr = sum(r[2] - r[3] for r in rows[i - 20:i]) / 20
    return out, adr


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


def shorts_of_day(cs):
    """the short script's rule (default settings) on one day's 5-minute candles"""
    if not cs or cs[0][0] != "09:30":
        return []
    orh = cs[0][2]
    piv = None          # (low, close, high)
    holding, lvl = False, None
    prev = cs[0][2:5]
    out = []
    for k in range(1, len(cs)):
        tm, o, h, l, c = cs[k]
        if holding and c > lvl:
            holding = False
        if not holding:
            if piv:
                if c < piv[0]:
                    out.append({"k": k, "time": tm, "entry": c, "short_high": h, "piv_high": piv[2], "orh": orh, "above_orh": c > orh})
                    holding, lvl, piv = True, h, None
                elif c > piv[1] and l > piv[0]:
                    piv = (l, c, h)
            elif l > prev[1] and h > prev[0] and c > prev[2]:
                piv = (l, c, h)
        prev = (h, l, c)
    return out


def score(cs, s):
    stop = max(s["piv_high"], s["short_high"])
    e, k = s["entry"], s["k"]
    risk = stop - e
    if risk <= 0:
        return None
    stopped = None
    low = e
    for tm, o, h, l, c in cs[k + 1:]:
        if h > stop * (1 + LEEWAY):
            stopped = tm
            break
        low = min(low, l)
    close = cs[-1][4]
    return {"risk_pct": round(risk / e * 100, 2), "stopped": stopped, "r_result": round(-1.0 if stopped else (e - close) / risk, 2),
            "best_r": round((e - low) / risk, 2), "to_close_pct": round((e - close) / e * 100, 2)}


def summary(rows):
    if not rows:
        return {"n": 0}
    n = len(rows)
    rr = [r["r_result"] for r in rows]
    return {"n": n, "win_rate": round(100 * sum(1 for x in rr if x > 0) / n), "stopped_pct": round(100 * sum(1 for r in rows if r["stopped"]) / n),
            "avg_r": round(sum(rr) / n, 2), "avg_best_r": round(sum(r["best_r"] for r in rows) / n, 2),
            "avg_to_close_pct": round(sum(r["to_close_pct"] for r in rows) / n, 2), "avg_risk_pct": round(sum(r["risk_pct"] for r in rows) / n, 2)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    with gzip.open(a.bars, "rt") as f:
        bars = json.load(f)["bars"]
    ev = events(bars)
    print(f"{len(ev)} in-play days (2x+ volume, ADR 3.5%+)", flush=True)
    for s, d in [("IONQ", "2026-12-04"), ("ENOV", "2026-11-19")]:
        if not any(e["symbol"] == s and e["date"] == d for e in ev):
            ev.append({"symbol": s, "date": d, "gap_pct": None, "vol_x": None, "adr_pct": None, "example_only": True})
    syms = sorted({e["symbol"] for e in ev})
    daily = {}
    with cf.ThreadPoolExecutor(10) as pool:
        for s, rows in pool.map(yahoo_daily, syms):
            if rows:
                daily[s] = rows
    print(f"10-year daily bars for {len(daily)} of {len(syms)} symbols", flush=True)
    hdr = {"APCA-API-KEY-ID": os.environ["ALPACA_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET"]}
    by_day = collections.defaultdict(list)
    for e in ev:
        by_day[e["date"]].append(e)
    shorts, examples, n_days = [], [], 0
    for day in sorted(by_day):
        es = by_day[day]
        cs_all = {}
        names = [e["symbol"] for e in es]
        for j in range(0, len(names), 100):
            cs_all.update(alpaca_5min(names[j:j + 100], day, hdr))
        n_days += 1
        if n_days % 50 == 0:
            print(f"  {day}: {n_days} days, {len(shorts)} shorts", flush=True)
        for e in es:
            cs = cs_all.get(e["symbol"])
            lv, adr = levels(daily.get(e["symbol"]) or [], day)
            if not cs or not lv or not adr:
                continue
            for s in shorts_of_day(cs):
                sc = score(cs, s)
                if not sc:
                    continue
                ph = s["piv_high"]
                dist = [0.0 if lo <= ph <= hi else min(abs(ph - lo), abs(ph - hi)) for lo, hi in lv]
                row = dict(e, **{k: v for k, v in s.items() if k != "k"}, **sc,
                           point=any(abs(ph - hi) <= 0.25 * adr for lo, hi in lv),
                           band=any(x == 0 for x in dist),
                           band_plus=any(x <= 0.25 * adr for x in dist),
                           m1_band=[round(lv[0][0], 2), round(lv[0][1], 2)], adr=round(adr, 2))
                if e.get("example_only"):
                    examples.append(row)
                else:
                    shorts.append(row)
                    if (e["symbol"], day) in (("IONQ", "2026-12-04"), ("ENOV", "2026-11-19")):
                        examples.append(row)
    print(f"{n_days} days, {len(shorts)} shorts", flush=True)
    groups = {}
    for name, f in [("all shorts (shown and hidden)", lambda r: True),
                    ("shown now (close at or under the opening-range high)", lambda r: not r["above_orh"]),
                    ("point: stuck", lambda r: r["point"]),
                    ("point: stuck, under the opening-range high", lambda r: r["point"] and not r["above_orh"]),
                    ("point: stuck, above the opening-range high (newly shown)", lambda r: r["point"] and r["above_orh"]),
                    ("point: not stuck, shown", lambda r: not r["point"] and not r["above_orh"]),
                    ("band: stuck", lambda r: r["band"]),
                    ("band: stuck, under the opening-range high", lambda r: r["band"] and not r["above_orh"]),
                    ("band: stuck, above the opening-range high (newly shown)", lambda r: r["band"] and r["above_orh"]),
                    ("band: not stuck, shown", lambda r: not r["band"] and not r["above_orh"]),
                    ("band+0.25 ADR: stuck", lambda r: r["band_plus"]),
                    ("band+0.25 ADR: not stuck, shown", lambda r: not r["band_plus"] and not r["above_orh"]),
                    ("point and band both", lambda r: r["point"] and r["band"]),
                    ("point only (not band)", lambda r: r["point"] and not r["band"]),
                    ("band only (not point)", lambda r: r["band"] and not r["point"]),
                    ("hidden, not stuck any way", lambda r: r["above_orh"] and not r["band_plus"] and not r["point"])]:
        groups[name] = summary([r for r in shorts if f(r)])
        print(name, groups[name], flush=True)
    for r in examples:
        print("example:", json.dumps(r), flush=True)
    with open(a.out, "w") as f:
        json.dump({"made": datetime.datetime.now(NY).isoformat(timespec="seconds"), "about": __doc__,
                   "in_play_days": len(ev), "groups": groups, "examples": examples,
                   "stuck_shorts": sorted([r for r in shorts if r["point"] or r["band_plus"]], key=lambda r: (r["date"], r["symbol"], r["time"]))}, f, separators=(",", ":"))


if __name__ == "__main__":
    main()
