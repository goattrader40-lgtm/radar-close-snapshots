#!/usr/bin/env python3
"""5-minute live prices for Theme & Group Radar.

  python3 radar/live.py <stocks.json> <themes.json> <out live.json> [--force]

Pulls Yahoo quotes for every stock in stocks.json plus the theme ETFs, in batches, and writes
live.json: {"saved_at", "date", "session", "n", "source",
            "rows": {SYM: [price, chg_1d %, volume, quote time, relative volume at time, today's open, earnings time, today's high]}}.
Today's high lets the alerts see a stock that traded over its buy point between two updates and fell back.
Relative volume at time = today's volume from 9:30 to the quote time / the 20-session average volume from
9:30 to the same minute (from volprofile.json, --profile <path>); null without a curve or before 9:31.
From 4:00 on it is the full day / the previous 20 sessions' full-day average (avg_vol_20 in stocks.json).
With --sipcal <state file> the volume is first corrected against the consolidated tape (radar/sipcal.py:
Yahoo's live volume runs ahead of it during the session, a median +11% on Oct 27 2026).
Runs only from 9:30 AM to 4:10 PM ET on trading days unless --force is given (exits 3 = nothing to do).
"""
import concurrent.futures as cf, datetime, http.cookiejar, json, os, sys, time, urllib.error, urllib.parse, urllib.request, zoneinfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sipcal  # noqa: E402

NY = zoneinfo.ZoneInfo("America/New_York")
HOLIDAYS = set("2026-11-26 2026-12-25 2027-01-01 2027-01-18 2027-02-15 2027-03-26 2027-05-31 2027-06-18 "
               "2027-07-05 2027-09-06 2027-11-25 2027-12-24".split())
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
BATCH = 150


def yahoo_sym(s):
    return s.replace("/", "-").replace(".", "-")


# ONE YAHOO LOGIN A DAY (the user, Dec 20 2026: "Look into Yahoo login", then "Build all and go live"). Every run logged in
# afresh (the cookie, then the crumb): the 1-minute checks and the movers' read every minute, the live update every 5,
# about 150 logins by noon. Yahoo refused the login Dec 16 9:34-10:24 and Dec 17 9:38-11:54 (on and off; never on the 8
# mornings Dec 4-15 nor Dec 18), the two busiest gap mornings: the 1-minute checks stopped ("fast: no Yahoo crumb"), the
# live update fell back to the slower per-stock charts, and JBL's POWER DAY came at 9:45 instead of 9:35. Its charts kept
# answering. So a login that works is kept for the day in SESSION_DIR (the cookie and the crumb; on the runner only,
# never published) and every run reuses it; a fresh login only when there is none of today or Yahoo refuses the saved
# crumb (401 / 403), and at most one every RELOGIN_GAP seconds after a failed one. A failure says Yahoo's answer (why).
SESSION_DIR = "/tmp/radar/yahoo"
RELOGIN_GAP = 120


class Yahoo:
    def __init__(self, session_dir=SESSION_DIR):
        self.jar = http.cookiejar.LWPCookieJar()
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(self.jar))
        self.op.addheaders = [("User-Agent", UA), ("Accept", "*/*"), ("Accept-Language", "en-US,en;q=0.9")]
        self.crumb = None
        self.dir = session_dir
        self.why = ""                 # how this run got its login, or why it has none
        self.relogged = False
        self.refused = False          # the saved login was refused and a new one too: quotes() stopped asking (see there)

    def get(self, url, timeout=25):
        with self.op.open(url, timeout=timeout) as r:
            return r.read()

    def _paths(self):
        return os.path.join(self.dir, "session.json"), os.path.join(self.dir, "cookies.lwp")

    def _state(self):
        try:
            return json.load(open(self._paths()[0]))
        except Exception:
            return {}

    def _write(self, st, cookies=False):
        try:
            os.makedirs(self.dir, exist_ok=True)
            sp, cp = self._paths()
            if cookies:
                self.jar.save(cp + ".tmp", ignore_discard=True, ignore_expires=True)
                os.replace(cp + ".tmp", cp)
            json.dump(st, open(sp + ".tmp", "w"))
            os.replace(sp + ".tmp", sp)
        except Exception as e:
            print(f"yahoo: the login was not saved: {e!r}", file=sys.stderr)

    def login(self):
        """today's saved login if there is one, else a fresh one (fresh())"""
        st, today = self._state(), datetime.datetime.now(NY).date().isoformat()
        if st.get("date") == today and st.get("crumb"):
            try:
                self.jar.load(self._paths()[1], ignore_discard=True, ignore_expires=True)
                self.crumb = st["crumb"]
                self.why = f"reused (logged in at {st.get('saved_at', '?')})"
                return True
            except Exception:
                pass
        return self.fresh()

    def fresh(self, force=False):
        """a new login (the cookie, then the crumb), saved for the day's other runs; not when one failed less than
        RELOGIN_GAP seconds ago (force: not when any was made that recently)"""
        st, now = self._state(), datetime.datetime.now(NY)
        last = st.get("tried_ts") or 0
        if now.timestamp() - last < RELOGIN_GAP and (force or not st.get("ok")):
            self.why = f"no new login: the last try was {now.timestamp() - last:.0f} s ago ({st.get('error') or 'ok'}); next after {RELOGIN_GAP} s"
            return False
        errs = []
        self.jar.clear()
        for url in ("https://fc.yahoo.com/", "https://finance.yahoo.com/"):
            try:
                self.get(url, 15)
            except urllib.error.HTTPError:
                pass          # fc.yahoo.com answers 404 but still sets the cookie
            except Exception as e:
                errs.append(f"{url.split('/')[2]}: {str(e)[:80]}")
                continue
            try:
                c = self.get("https://query2.finance.yahoo.com/v1/test/getcrumb", 15).decode().strip()
                if c and "<" not in c and len(c) < 40:
                    self.crumb = c
                    self.why = f"fresh login at {now:%H:%M:%S}"
                    self._write({"date": now.date().isoformat(), "saved_at": f"{now:%H:%M:%S}", "tried_ts": now.timestamp(),
                                 "ok": True, "crumb": c, "error": ""}, cookies=True)
                    return True
                errs.append(f"crumb: an odd answer {c[:40]!r}")
            except urllib.error.HTTPError as e:
                try:
                    body = e.read()[:120].decode(errors="replace")
                except Exception:
                    body = ""
                errs.append(f"crumb: HTTP {e.code} {body}".strip())
            except Exception as e:
                errs.append(f"crumb: {str(e)[:80]}")
        self.why = "login refused: " + "; ".join(errs)[:300]
        self._write({"date": now.date().isoformat(), "tried_ts": now.timestamp(), "ok": False, "crumb": "", "error": self.why})
        return False

    def quotes(self, syms):
        """v7 quote endpoint, BATCH symbols per call. Returns {yahoo_sym: [price, chg%, volume, time, open, earnings, day high]}."""
        out = {}
        for i in range(0, len(syms), BATCH):
            chunk = syms[i:i + BATCH]
            for attempt in range(3):
                q = urllib.parse.urlencode({"symbols": ",".join(chunk), "crumb": self.crumb,
                                            "fields": "regularMarketPrice,regularMarketChangePercent,regularMarketVolume,regularMarketTime,regularMarketOpen,earningsTimestamp,regularMarketDayHigh"})
                try:
                    res = json.loads(self.get("https://query2.finance.yahoo.com/v7/finance/quote?" + q))["quoteResponse"]["result"]
                    for r in res:
                        p = r.get("regularMarketPrice")
                        if p:
                            op, hi = r.get("regularMarketOpen"), r.get("regularMarketDayHigh")
                            out[r["symbol"]] = [round(p, 4), round(r.get("regularMarketChangePercent") or 0, 3),
                                                r.get("regularMarketVolume"), r.get("regularMarketTime"), round(op, 4) if op else None,
                                                r.get("earningsTimestamp"), round(hi, 4) if hi else None]
                    break
                except urllib.error.HTTPError as e:
                    # the saved crumb refused (401 / 403): one fresh login a run, then the batch again
                    if e.code in (401, 403) and not self.relogged:
                        self.relogged = True
                        if self.fresh(force=True):
                            continue
                        # ... and no new login either: every other batch would be refused the same way, and waiting on
                        # each (3 tries, 12 seconds a batch: about 5 minutes for the full list, 1.5 for the 1-minute one)
                        # only delays the charts the caller falls back to. Stop here with what came back (Dec 21 2026)
                        self.refused = True
                        print(f"quotes stopped at batch {i // BATCH}: {e} ({self.why})", file=sys.stderr)
                        return out
                    if attempt == 2:
                        print(f"quote batch {i // BATCH} failed: {e} ({self.why})", file=sys.stderr)
                    time.sleep(2 * (attempt + 1))
                except Exception as e:
                    if attempt == 2:
                        print(f"quote batch {i // BATCH} failed: {e}", file=sys.stderr)
                    time.sleep(2 * (attempt + 1))
        return out

    def chart(self, ysym, tries=3, timeout=25):
        """fallback: one chart call per symbol (no crumb needed)."""
        url = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(ysym)}?range=1d&interval=1d"
        for attempt in range(tries):
            try:
                res = json.loads(self.get(url, timeout))["chart"]["result"][0]
                m = res["meta"]
                p, pc = m.get("regularMarketPrice"), m.get("chartPreviousClose") or m.get("previousClose")
                if p and pc:
                    hi = m.get("regularMarketDayHigh")
                    op = chart_open(res)
                    return [round(p, 4), round((p / pc - 1) * 100, 3), m.get("regularMarketVolume"), m.get("regularMarketTime"),
                            round(op, 4) if op else None, None, round(hi, 4) if hi else None]
                return None
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    return None
                if attempt + 1 < tries:
                    time.sleep(2 * (attempt + 1))
            except Exception:
                if attempt + 1 < tries:
                    time.sleep(2 * (attempt + 1))
        return None

    def charts(self, ysyms, seconds=40, threads=12):
        """{yahoo symbol: its chart row} for a list, for the 1-minute check when Yahoo refuses the login (radar/fast.py): one
        try a stock, 8 seconds at most each, and none started after `seconds` (a check that runs every minute must not hang
        on a Yahoo that does not answer: what came back by then is what the check has). 933 stocks took 9 seconds (Dec 20 2026)."""
        end = time.time() + seconds
        one = lambda k: self.chart(k, tries=1, timeout=8) if time.time() < end else None
        with cf.ThreadPoolExecutor(threads) as pool:
            return {k: v for k, v in zip(ysyms, pool.map(one, ysyms)) if v}


def chart_open(res):
    """today's open from the same daily chart call: the open of its last daily bar, only when that bar is the quote's own
    day. Without it a day on the fallback had no open for any stock and the Gainers tab's Gap filter showed nothing (the
    user, Dec 2 2026: "i putted any gap over .5% and price above pdh ... why it doesnt show anything")."""
    try:
        ts, opens, qt = res.get("timestamp") or [], res["indicators"]["quote"][0].get("open") or [], res["meta"].get("regularMarketTime")
        if not ts or not opens or not qt or not opens[-1]:
            return None
        day = lambda t: datetime.datetime.fromtimestamp(t, NY).date()
        return opens[-1] if day(ts[-1]) == day(qt) else None
    except Exception:
        return None


GAP_CHECK = 4.0    # the gap (%, either way) from which the quote's open must be confirmed by today's 1-minute chart until 9:50
GAP_LIMIT = 400    # ... and how many such opens a run asks the chart for, on top of the movers'. 400 since Dec 21 2026 (the
#                    user: "Do it"): with 60 a whole-market gap ran out of room, and a stock over the limit has no open, so
#                    no gap alert, until its turn. Nov 23 2026 (QQQ gapped +7.8%; 476 of the 1-minute list's 932 stocks gapped
#                    4%+): 271 of the 387 real 5%+ gappers had no open at 9:31 and 26 still none at 9:34; Dec 16 2026: 7 at
#                    9:31. With 400: none on either day. A chart call takes about 0.1 second: 480 of them 4 seconds
STALE_TOL = 0.3    # %: an open this close to the last session's official open is taken for that session's (the backup)


def quote_gap(v):
    """the gap the quote's own numbers show, in %: its open over the last close (price / (1 + change)); None without an open."""
    try:
        return (v[4] / (v[0] / (1 + (v[1] or 0) / 100)) - 1) * 100 if v[4] and v[0] else None
    except Exception:
        return None


def fill_opens(y, got, now, limit=80, cache_p="/tmp/radar/out/opens.json"):
    """Yahoo's quote leaves an NYSE stock's open empty for its first ~10 minutes (Oct 28 2026: STNG and EAT met their
    alert rules at 9:35 / 9:37 and alerted at 9:45, while Nasdaq's ICLR and AXGN alerted at 9:35), and even with an open
    in it the alerts can wait (GKOS Oct 29: its 9:31 heads-up and 9:35 power day came at 9:46). So until 9:50 every stock
    moving 3%+ takes its open from Yahoo's 1-minute chart (the first bar from 9:30), once, kept for the day (cache_p);
    after that only those still without one. got: {yahoo sym: [price, chg, vol, time, open, earnings]}, filled in place.
    Returns [(symbol, the quote's open, the chart's)] for the ones taken from the chart this time.

    And in its first minutes the quote can still carry YESTERDAY's open next to today's price (the user, Dec 19 2026, on
    Dec 11's 9:31 heads-ups: "3-4 items here doesnt match requirements": ELF "EP gap, gap +6.8%" was Dec 10's open
    $121.53 over Dec 10's close $113.82, the real open $114.51 = +0.6%; KVYO "+9.7%" was -0.9%; 40 of the 122 early gap
    heads-ups of Dec 4-18 were such). A stock that fell hard the day before then shows a big gap while it is flat, so the
    3% rule above never looked at it. So until 9:50 an open that shows a gap of GAP_CHECK%+ either way counts only once
    today's 1-minute chart gives it (up to GAP_LIMIT more chart calls a run, the biggest gaps first).

    The backup when that chart has no bar of today yet (the user, Dec 20 2026: "ok build it test and go live"; Dec 4-18 the
    1-minute chart had no first bar at 9:31 for 48 of 78 real early gaps and 10 of 15 gaps out of base moving 3%+, e.g.
    CHTR Dec 8, so waiting for it moved a real 9:31 alert to 9:32 or later): Yahoo's daily chart of the stock (5 days).
    Its bar of today, if there is one, else the quote's open, is taken unless it is within STALE_TOL% of the LAST
    SESSION's official open, the daily chart's bar before today: then it is that session's open (ELF Dec 11: 121.53 =
    Dec 10's open) and the stock has no open yet (None: no gap alert, the next minute's run asks again). An open taken
    this way is not kept for the day: the 1-minute chart's replaces it once it answers. No daily chart, or no session
    before today in it: no open yet. Dec 4-18: the 41 false early gaps still blocked, 69 of the 70 real ones on time
    (TTAN Dec 4 opened at Dec 3's open, $76.54 / $76.55: it waits for the 1-minute chart). Each decision is written
    to the opens file (cache_p, "backup": {symbol: [time, the open, "kept" / "yesterday's" / "no daily chart"]})."""
    if not ((now.hour, now.minute) >= (9, 30) and now.hour < 16):
        return []
    try:
        raw = json.load(open(cache_p))
        raw = raw if raw.get("date") == now.date().isoformat() else {}
    except Exception:
        raw = {}
    cache, blog = dict(raw.get("opens") or {}), dict(raw.get("backup") or {})
    for k, v in got.items():
        if k in cache:
            v[4] = cache[k]
    early = (now.hour, now.minute) < (9, 50)
    todo = [k for k, v in got.items() if k not in cache and abs(v[1] or 0) >= 3 and (v[4] is None or early)][:limit]
    check = []                                                  # opens showing a big gap, not from the chart yet
    if early:
        check = sorted((k for k, v in got.items() if k not in cache and abs(quote_gap(v) or 0) >= GAP_CHECK),
                       key=lambda k: -abs(quote_gap(got[k])))
        todo += [k for k in check if k not in todo][:GAP_LIMIT]

    def first_open(ysym):
        try:
            r = json.loads(y.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(ysym)}?range=1d&interval=1m", 15))["chart"]["result"][0]
            for t, o in zip(r.get("timestamp") or [], r["indicators"]["quote"][0].get("open") or []):
                ts = datetime.datetime.fromtimestamp(t, NY)
                if o and ts.date() == now.date() and (ts.hour, ts.minute) >= (9, 30):
                    return round(o, 4)
        except Exception:
            pass
        return None
    def day_opens(ysym):
        """(today's open, the last session's open) from Yahoo's daily chart; (None, None) when it does not answer"""
        try:
            r = json.loads(y.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(ysym)}?range=5d&interval=1d", 15))["chart"]["result"][0]
            rows = [(datetime.datetime.fromtimestamp(t, NY).date(), o) for t, o in zip(r.get("timestamp") or [], r["indicators"]["quote"][0].get("open") or []) if o]
            prev = [o for d, o in rows if d < now.date()]
            return next((o for d, o in rows if d == now.date()), None), (prev[-1] if prev else None)
        except Exception:
            return None, None
    done = []
    with cf.ThreadPoolExecutor(12) as pool:
        for k, o in zip(todo, pool.map(first_open, todo)):
            if o:
                done.append((k, got[k][4], o))
                got[k][4] = cache[k] = o
    asked = set(todo)
    back = [k for k in check if k not in cache and k in asked]             # a big gap the 1-minute chart has no bar for yet
    hm = f"{now:%H:%M}"
    with cf.ThreadPoolExecutor(12) as pool:
        for k, (t_open, y_open) in zip(back, pool.map(day_opens, back)):
            o = t_open or got[k][4]
            if not o or not y_open:
                got[k][4] = None
                blog[k] = [hm, o, "no daily chart"]
            elif abs(o / y_open - 1) * 100 <= STALE_TOL:
                got[k][4] = None                                # the last session's open: no open yet
                blog[k] = [hm, o, "yesterday's"]
            else:
                got[k][4] = round(o, 4)                         # today's: kept for this run only
                blog[k] = [hm, o, "kept"]
    for k in check:
        if k not in cache and k not in back:
            got[k][4] = None                                    # over the run's limit: no open yet, the next run asks again
    if done or back:
        try:
            os.makedirs(os.path.dirname(cache_p), exist_ok=True)
            json.dump({"date": now.date().isoformat(), "opens": cache, "backup": blog}, open(cache_p, "w"))
        except Exception:
            pass
    return done


def rvol_at(vol, qtime, curve, avg20=None):
    """today's volume so far / the average volume from 9:30 to the same minute.
    From 4:00 the quote's volume includes the closing auction, which the curves (9:30-3:59) leave out, so it is
    the full day / the previous 20 sessions' full-day average instead, the same number the after-close rebuild shows."""
    if not vol or not qtime:
        return None
    t = datetime.datetime.fromtimestamp(qtime, NY)
    if (t.hour, t.minute) >= (16, 0):
        return round(vol / avg20, 2) if avg20 else None
    if not curve:
        return None
    m = t.hour * 60 + t.minute + t.second / 60 - 570                 # minutes since 9:30
    if m < 1:
        return None
    pos = m / 5                                                       # curve[j] = average through 9:30 + 5(j+1) min
    j = int(pos)
    lo = curve[j - 1] if j >= 1 else 0
    hi = curve[min(j, len(curve) - 1)]
    exp = lo + (hi - lo) * (pos - j) if j < len(curve) else curve[-1]
    return round(vol / exp, 2) if exp > 0 else None


def main():
    stocks_p, themes_p, out_p = sys.argv[1:4]
    prof = {}
    if "--profile" in sys.argv:
        try:
            prof = json.load(open(sys.argv[sys.argv.index("--profile") + 1]))["rows"]
        except Exception as e:
            print(f"no volume curves: {e}", file=sys.stderr)
    force = "--force" in sys.argv
    now = datetime.datetime.now(NY)
    if not force and (now.weekday() >= 5 or now.date().isoformat() in HOLIDAYS
                      or not ((now.hour, now.minute) >= (9, 30) and (now.hour, now.minute) <= (16, 10))):
        print("outside market hours: nothing to do")
        sys.exit(3)
    stocks = json.load(open(stocks_p))
    themes = json.load(open(themes_p))
    syms = [r["symbol"] for r in stocks]
    etf = {e for t in themes for e in (t.get("etfs") or "").split()}
    if "--etfs" in sys.argv:
        try:
            etf |= set(json.load(open(sys.argv[sys.argv.index("--etfs") + 1]))["rows"])
        except Exception as e:
            print(f"no etfs file: {e}", file=sys.stderr)
    syms += sorted(etf - set(syms))
    ymap = {yahoo_sym(s): s for s in syms}
    y = Yahoo()
    got, source = {}, ""
    if y.login():
        got = y.quotes(list(ymap))
        source = "yahoo quote"
    opened = fill_opens(y, got, now) if source == "yahoo quote" else []
    if len(got) < 0.5 * len(ymap):     # crumb refused or blocked: fall back to chart calls for the liquid names
        source = "yahoo chart"
        liquid = [yahoo_sym(r["symbol"]) for r in stocks
                  if (r.get("mcap_b") or 0) >= 0.7 and (r.get("avg_vol_30d") or 0) >= 300_000]
        liquid += [yahoo_sym(s) for s in syms[len(stocks):]]
        todo = [s for s in liquid if s not in got]
        with cf.ThreadPoolExecutor(12) as pool:
            for s, v in zip(todo, pool.map(y.chart, todo)):
                if v:
                    got[s] = v
    rows = {ymap[k]: v for k, v in got.items() if k in ymap}
    avg20 = {r["symbol"]: r.get("avg_vol_20") for r in stocks}
    off = {}
    if "--sipcal" in sys.argv:
        try:
            off = sipcal.offsets(rows, sys.argv[sys.argv.index("--sipcal") + 1], set(prof), now)
        except Exception as e:
            print(f"sipcal failed: {e}", file=sys.stderr)
    fixed = 0
    for s, v in rows.items():
        hi = v.pop(6) if len(v) > 6 else None
        ern = v.pop(5) if len(v) > 5 else None
        op = v.pop(4) if len(v) > 4 else None
        fv = sipcal.corrected(v[2], v[3], off.get(s)) if off else None
        if fv is not None:
            v[2] = fv                                              # Yahoo's surplus over the exact volume, measured 16+ min ago
            fixed += 1
        v.append(rvol_at(v[2], v[3], prof.get(s), avg20.get(s)))
        v.append(op)                                               # the open, for the launch trigger's gap
        v.append(ern)                                              # the last / next earnings time, for the earnings tag
        v.append(hi)                                               # today's high: a buy point touched between updates
    if len(rows) < 300:
        sys.exit(f"only {len(rows)} quotes came back, not saving")
    times = sorted(v[3] for v in rows.values() if v[3])
    session = datetime.datetime.fromtimestamp(times[len(times) // 2], NY).date().isoformat() if times else now.date().isoformat()
    json.dump({"saved_at": now.isoformat(timespec="seconds"), "date": now.date().isoformat(), "session": session,
               "n": len(rows), "source": source, "open_from_chart": sorted(ymap.get(k[0], k[0]) for k in opened), "rows": rows},
              open(out_p, "w"), separators=(",", ":"))
    print(json.dumps({"saved_at": now.isoformat(timespec="seconds"), "session": session, "quotes": len(rows), "yahoo": y.why,
                      "with_rvol": sum(1 for v in rows.values() if v[4] is not None), "volume_corrected": fixed,
                      "of": len(ymap), "source": source}))


if __name__ == "__main__":
    main()
