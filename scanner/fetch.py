"""Downloads 2 years of daily bars for every US stock over the scanner's minimum market cap, plus SPY.
Usage: python scanner/fetch.py OUT.json.gz
Symbol list, market cap and exchange come from Nasdaq's screener; bars from Yahoo Finance.
A daily bar Yahoo serves without its close is filled from Alpaca's daily bars (fill_holes), and a finished session that
stays without a close for many stocks stops the download: no list is built on a chart with a day missing."""
import concurrent.futures as cf
import datetime
import gzip
import json
import os
import sys
import time
import urllib.error
import urllib.request
import zoneinfo

NY = zoneinfo.ZoneInfo("America/New_York")
H = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36",
     "Accept": "application/json, text/plain, */*", "Accept-Language": "en-US,en;q=0.9"}
SETTINGS = json.load(open(os.path.join(os.path.dirname(__file__), "settings.json")))


def get(url, headers=H, timeout=30):
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=timeout) as r:
        return json.load(r)


STOCKS_URL = "https://raw.githubusercontent.com/goattrader40-lgtm/radar-close-snapshots/radar-data/stocks.json"


def fallback_symbols(ex):
    """Nasdaq's screener refused (Nov 10-11 2026: HTTP 403 on every try, no evening scan for the Nov 10 close): the
    portal's own stock file of the last close (radar-data stocks.json: market cap and exchange for every stock the
    day job follows) stands in, so the scan still runs. A few names only Nasdaq's list has are missed that day."""
    print(f"could not download the {ex} list: using the portal's stocks.json instead")
    caps, exch = {}, {}
    try:
        rows = get(STOCKS_URL, H, 60)
    except Exception as e:
        sys.exit(f"could not download the {ex} list, and the portal's stocks.json failed too: {e}")
    for r in rows:
        s, mc = (r.get("symbol") or "").strip(), float(r.get("mcap_b") or 0) * 1e9
        if s and mc >= SETTINGS["standard"]["min_mcap"] and "^" not in s:
            caps[s] = mc
            exch[s] = (r.get("exchange") or "").upper()
    if len(caps) < 1500:
        sys.exit(f"could not download the {ex} list, and the portal's stocks.json has only {len(caps)} stocks")
    print(f"FALLBACK LIST: {len(caps)} stocks from the portal's stocks.json")
    return caps, exch


def symbols():
    NH = dict(H, Origin="https://www.nasdaq.com", Referer="https://www.nasdaq.com/")
    caps, exch = {}, {}
    for ex in ("nasdaq", "nyse", "amex"):
        url = f"https://api.nasdaq.com/api/screener/stocks?tableonly=true&limit=25&offset=0&exchange={ex}&download=true"
        rows = None
        for attempt in range(3):
            try:
                rows = get(url, NH, 60)["data"]["rows"]
                break
            except Exception as e:
                print(f"{ex} list: attempt {attempt + 1} failed: {e}")
                time.sleep(10)
        if not rows:
            return fallback_symbols(ex)
        for r in rows:
            try:
                mc = float(r.get("marketCap") or 0)
            except ValueError:
                mc = 0
            s = (r.get("symbol") or "").strip()
            if s and mc >= SETTINGS["standard"]["min_mcap"] and "^" not in s:
                caps[s] = mc
                exch[s] = ex.upper()
    return caps, exch


def bars(sym):
    url = "https://query1.finance.yahoo.com/v8/finance/chart/" + sym.replace("/", "-").replace(".", "-") + "?range=2y&interval=1d"
    for attempt in range(5):
        try:
            res = get(url)["chart"]["result"][0]
            q = res["indicators"]["quote"][0]
            out = []
            for t, o, h, l, c, v in zip(res.get("timestamp") or [], q.get("open") or [], q.get("high") or [],
                                        q.get("low") or [], q.get("close") or [], q.get("volume") or []):
                if None in (o, h, l):
                    continue
                d = datetime.datetime.fromtimestamp(t, NY).date().isoformat()
                # a bar with its open, high and low but no close (Dec 22 2026: Yahoo served that day's bar without a close
                # from the evening of Dec 22 to the evening of Dec 23, the Dec 23 scan dropped it and built every list on a
                # chart with a day missing: XE's "base top $10.46" for $11.32, 49 of 173 launches with a wrong buy point).
                # Kept as a hole (close None) for fill_holes; never dropped silently
                row = [d, round(o, 4), round(h, 4), round(l, 4), None if c is None else round(c, 4), int(v or 0)]
                if out and out[-1][0] == d:
                    out[-1] = row
                else:
                    out.append(row)
            return sym, out if len(out) >= 30 else None
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return sym, None
            time.sleep(4 * (attempt + 1))
        except Exception:
            time.sleep(4 * (attempt + 1))
    return sym, None


HOLE_STOP = 0.05        # a finished session without a close for more than this share of the stocks stops the download


def alpaca_closes(syms, d0, d1, limit=150):
    """{date: {symbol: close}} from Alpaca's daily bars (the user's own keys, feed sip, split-adjusted: the second source of
    radar/pipeline.py), for the sessions d0..d1; gives up after `limit` seconds in all"""
    import urllib.parse
    key, sec = os.environ.get("ALPACA_KEY_ID"), os.environ.get("ALPACA_SECRET")
    if not key or not sec:
        raise RuntimeError("no Alpaca keys in this job")
    hdr = {"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": sec, "Accept": "application/json"}
    back = {x.replace("/", ".").replace("-", "."): x for x in syms}
    names, out, t_end = sorted(back), {}, time.time() + limit
    # the free plan gives nothing of the last 15 minutes
    end = min(datetime.datetime.fromisoformat(d1 + "T00:00:00+00:00") + datetime.timedelta(days=1),
              datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(minutes=16))
    for k in range(0, len(names), 150):
        token = None
        while True:
            q = {"symbols": ",".join(names[k:k + 150]), "timeframe": "1Day", "feed": "sip", "adjustment": "split", "limit": 10000,
                 "start": d0 + "T00:00:00Z", "end": end.strftime("%Y-%m-%dT%H:%M:%SZ")}
            if token:
                q["page_token"] = token
            for attempt in range(5):
                if time.time() > t_end:
                    raise RuntimeError(f"Alpaca too slow (over {limit} seconds)")
                try:
                    res = get("https://data.alpaca.markets/v2/stocks/bars?" + urllib.parse.urlencode(q), headers=hdr)
                    break
                except urllib.error.HTTPError as e:
                    if e.code == 429 or e.code >= 500:
                        time.sleep(4 * (attempt + 1))
                        continue
                    raise RuntimeError(f"Alpaca refused ({e.code})")
                except Exception:
                    time.sleep(4 * (attempt + 1))
            else:
                raise RuntimeError("Alpaca kept failing")
            for a_, bs in (res.get("bars") or {}).items():
                for b_ in bs:
                    if b_.get("c"):
                        out.setdefault(b_["t"][:10], {})[back[a_]] = b_["c"]
            token = res.get("next_page_token")
            time.sleep(0.35)
            if not token:
                break
    return out


def fill_holes(data, closes_of=None):
    """Yahoo's bars without a close (bars()), filled from Alpaca's daily close of that session when it lies inside Yahoo's
    own low-high of the day; a hole that can't be filled is left out, as before. Then the guard: a FINISHED session (older
    than the newest bar) left out for more than HOLE_STOP of the stocks stops here, so the scan and the Launches rebuild
    don't run on a chart with a day missing (the lists stay as they are; the early-morning safety run tries again).
    Returns {date: {no_close, filled, left_out}} (saved in the file as "holes"). Test: RADAR_TEST_HOLE=DATE takes that
    session's closes away first, as Yahoo did, and the report compares the filled closes with Yahoo's own"""
    test_d, truth = os.environ.get("RADAR_TEST_HOLE"), {}
    if test_d:
        for sym, b in data.items():
            for row in b:
                if row[0] == test_d and row[4] is not None:
                    truth[sym], row[4] = row[4], None
    holes = {}
    for sym, b in data.items():
        for row in b:
            if row[4] is None:
                holes.setdefault(row[0], []).append(sym)
    rep, note = {}, ""
    if holes:
        days = sorted(holes)
        try:
            alp = (closes_of or alpaca_closes)(sorted({s for v in holes.values() for s in v}), days[0], days[-1])
        except Exception as e:
            alp, note = {}, str(e)
            print(f"bars without a close: the second source was not read ({e})")
        for sym, b in data.items():
            for row in b:
                if row[4] is None:
                    c = (alp.get(row[0]) or {}).get(sym)
                    if c and row[3] * 0.995 <= c <= row[2] * 1.005:
                        row[4] = round(c, 4)
            data[sym] = [row for row in b if row[4] is not None]
        newest = max(b[-1][0] for b in data.values() if b)
        for d in days:
            left = sum(1 for s in holes[d] if not any(row[0] == d for row in data[s]))
            rep[d] = {"no_close": len(holes[d]), "filled": len(holes[d]) - left, "left_out": left}
            print(f"{d}: Yahoo's bar had no close for {len(holes[d])} stocks; {len(holes[d]) - left} filled from Alpaca, {left} left out")
        if test_d and test_d in rep:
            got = {s: next((row[4] for row in data[s] if row[0] == test_d), None) for s in truth}
            apart = sorted(((abs(got[s] / truth[s] - 1) * 100, s, truth[s], got[s]) for s in truth if got[s]), reverse=True)
            rep[test_d]["test"] = {"compared": len(apart), "apart_over_0.5pct": sum(1 for x in apart if x[0] > 0.5),
                                   "worst": [[s, a, b_, round(p_, 2)] for p_, s, a, b_ in apart[:10]]}
            print("test:", json.dumps(rep[test_d]["test"]))
        bad = [d for d in days if d < newest and rep[d]["left_out"] > HOLE_STOP * len(data)]
        if bad and not test_d:
            sys.exit(f"STOPPED: the daily bars of {', '.join(bad)} have no close for {', '.join(str(rep[d]['left_out']) for d in bad)} of "
                     f"{len(data)} stocks and could not be filled{' (' + note + ')' if note else ''}: no list is built on a chart with a day missing")
    # a stock left with too few bars is no use to the scan (as bars() does)
    for sym in [s for s, b in data.items() if len(b) < 30]:
        del data[sym]
    return rep


def main(path):
    caps, exch = symbols()
    syms = sorted(caps) + ["SPY"]
    print(f"{len(syms)} symbols")
    data = {}
    with cf.ThreadPoolExecutor(10) as pool:
        for sym, b in pool.map(bars, syms):
            if b:
                data[sym] = b
    print(f"{len(data)} symbols downloaded")
    if "SPY" not in data or len(data) < 0.8 * len(syms):
        sys.exit(f"only {len(data)} of {len(syms)} came back")
    holes = fill_holes(data)
    with gzip.open(path, "wt") as f:
        json.dump({"saved_at": datetime.datetime.now(NY).isoformat(timespec="seconds"),
                   "fields": ["date", "open", "high", "low", "close", "volume"],
                   "market_cap": caps, "exchange": exch, "holes": holes, "bars": data}, f, separators=(",", ":"))


if __name__ == "__main__":
    main(sys.argv[1])
