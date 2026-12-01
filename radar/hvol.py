#!/usr/bin/env python3
"""Each stock's RECORD VOLUME from Yahoo's whole daily history, for the HVE list and the "on pace for HVE" alert.

  python3 radar/hvol.py <stocks.json> <out hvol.json> [SYM ...]

The user, Dec 1 2026: "hve stocks (high volume ever)"; "hve/hv1/hvipo". The scan's daily bars reach 2 years back, so the
record of the years before comes from here: per stock the whole daily history (period1=0, interval=1d: range=max serves
weekly / monthly bars for an old stock, never read a record from those), split-adjusted as Yahoo serves it.
A row: {max, max_date: the highest volume of the whole history and its day; old, old_date: the highest volume BEFORE the
cutoff day (about 18 months back; the scan's own bars cover every day from the cutoff on, so the record at any later day =
the higher of `old` and the bars since); first: the first day of the history; n: its sessions; ref_date, ref_close: the last
full session's close, so the scan can see a split since and rescale (scanner/launch.py hve_scale)}.
Run every Saturday with the all-time highs (.github/workflows/ath.yml) and by hand (radar-tools "hvol").
"""
import concurrent.futures as cf, datetime, json, sys, time, urllib.error, urllib.parse, urllib.request, zoneinfo
NY = zoneinfo.ZoneInfo("America/New_York")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
CUT_DAYS = 548            # the cutoff: this many calendar days back (the scan's bars reach 730)


def history(sym):
    """[(date, close, volume)] of the whole daily history, or None (also when the bars are not daily)"""
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym.replace('/', '-').replace('.', '-'))}"
           f"?period1=0&period2={int(time.time())}&interval=1d&includePrePost=false")
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=40) as r:
                res = json.load(r)["chart"]["result"][0]
            q = res["indicators"]["quote"][0]
            out = []
            for t, c, v in zip(res.get("timestamp") or [], q.get("close") or [], q.get("volume") or []):
                if c is None:
                    continue
                d = datetime.datetime.fromtimestamp(t, NY).date()
                if out and out[-1][0] == d:
                    out[-1] = (d, c, float(v or 0))
                else:
                    out.append((d, c, float(v or 0)))
            if len(out) < 2:
                return None
            gaps = sorted((b[0] - a[0]).days for a, b in zip(out, out[1:]))
            if gaps[int(0.9 * len(gaps))] > 5:           # weekly / monthly bars: no record from those
                return None
            return out
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            time.sleep(3 * (attempt + 1))
        except Exception:
            time.sleep(3 * (attempt + 1))
    return None


def one(sym, today):
    h = [x for x in (history(sym) or []) if x[0] < today]       # full sessions only
    if not h:
        return None
    cut = today - datetime.timedelta(days=CUT_DAYS)
    top = max(h, key=lambda x: x[2])
    old = [x for x in h if x[0] < cut]
    ot = max(old, key=lambda x: x[2]) if old else None
    return dict(max=int(top[2]), max_date=top[0].isoformat(), old=int(ot[2]) if ot else 0, old_date=ot[0].isoformat() if ot else None,
                cutoff=cut.isoformat(), first=h[0][0].isoformat(), n=len(h), ref_date=h[-1][0].isoformat(), ref_close=round(h[-1][1], 4))


def main():
    stocks_p, out_p = sys.argv[1:3]
    syms = sys.argv[3:] or sorted({r["symbol"] for r in json.load(open(stocks_p)) if r.get("symbol")})
    today = datetime.datetime.now(NY).date()
    rows, miss, t0 = {}, [], time.time()
    with cf.ThreadPoolExecutor(8) as ex:
        for s, r in zip(syms, ex.map(lambda s_: one(s_, today), syms)):
            if r:
                rows[s] = r
            else:
                miss.append(s)
    if len(rows) < 0.8 * len(syms):
        sys.exit(f"hvol: only {len(rows)} of {len(syms)} stocks read: not saved")
    json.dump({"saved_at": datetime.datetime.now(NY).isoformat(timespec="seconds"), "n": len(rows), "missing": miss[:300],
               "rows": rows}, open(out_p, "w"), separators=(",", ":"))
    print(f"hvol: {len(rows)} stocks in {time.time() - t0:.0f}s, {len(miss)} missing ({' '.join(miss[:20])})")


if __name__ == "__main__":
    main()
