#!/usr/bin/env python3
"""The Earnings tab: this week's reports for the stocks that pass your rules, their results, guidance and the read.

  python3 radar/earnings.py <stocks.json> <previous earnings.json or ""> <out earnings.json>

No Claude: every number comes from free sources, every read from fixed rules.
  calendar   Nasdaq's earnings calendar, Monday to Friday of this week (Saturday / Sunday: next week)
  who        stocks.json (the last close) with your Earnings rules (scanner/settings.json "earnings"): market cap
             $700M+, 20-day average $ volume $30M+ and 600K+ shares, price $10+, ADR 3.5%+, 30%+ over the 52-week low.
             Once on this week's list a stock stays for the week. Not filtered on the 50 EMA: the table shows it.
  estimates  Yahoo (earningsTrend) for the quarter being reported, the next quarter and the year, saved before the
             report: after a report Yahoo moves on to the next quarter, so they are frozen once the report is in
  results    the company's press release (SEC 8-K item 2.02, exhibit 99) filed at release time: revenue, and the
             guidance read from its outlook text; EPS from Yahoo (earningsHistory) or Nasdaq (adjusted, like the
             estimate); Yahoo's quarterly revenue as the backup
  prices     Yahoo quotes: the pre-market price (after hours on the evening of an after-close report, the live
             price during the session); vs 200D / vs 50 EMA against stocks.json (the last close); vs 20D high against
             the highest high of the previous 20 sessions (Yahoo daily bars); over the 52-week low.
  read       Strong bullish / Bullish / Mixed / Somewhat bearish / Bearish, from points (see score()).
The SEC wants a contact in the User-Agent: the SEC_UA secret.
"""
import concurrent.futures as cf, datetime, html, json, os, re, sys, time, urllib.parse, urllib.request, zoneinfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from live import Yahoo, UA, HOLIDAYS  # noqa: E402

NY = zoneinfo.ZoneInfo("America/New_York")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DEF_RULES = json.load(open(os.path.join(ROOT, "scanner", "settings.json")))["earnings"]
# your rules from the portal's Earnings tab (the user, Nov 9 2026: "make this part a filter so I can adjust whatever I
# want on those criteria"): earnings/rules.json on main, saved by the tab's Save button with the GitHub key (like the
# Graded gappers rules); a value out of range = the default; null = that rule off; none saved = scanner/settings.json
RULES_FILE = os.path.join(ROOT, "earnings", "rules.json")
ER_LIM = {"min_mcap": (0, 5e12), "min_dollar_vol_20d_millions": (0, 1e6), "min_avg_vol_20d": (0, 1e10), "min_price": (0, 1e5),
          "min_adr": (0, 100), "min_pct_above_52w_low": (0, 1e4)}
MAX_ROWS = 700          # looser rules: at most this many reports a week (the most liquid newcomers), so the run ends in time


def load_rules(path=RULES_FILE):
    R = dict(DEF_RULES)
    try:
        doc = json.load(open(path))
    except Exception:
        doc = {}
    for k, (lo, hi) in ER_LIM.items():
        if k in doc:
            v = doc[k]
            if v is None:
                R[k] = None
            elif isinstance(v, (int, float)) and not isinstance(v, bool) and lo <= v <= hi:
                R[k] = float(v)
    R["saved_at"] = doc.get("saved_at", "")
    return R


RULES = load_rules()
SEC_UA = (os.environ.get("SEC_UA") or "").strip() or "radar-close-snapshots research"
GV = 10         # the press-release reader's version: a change re-reads every release of the week
MON = {m: i for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}


def http(url, ua=UA, timeout=25):
    rq = urllib.request.Request(url, headers={"User-Agent": ua, "Accept": "application/json, text/html, */*",
                                              "Accept-Language": "en-US,en;q=0.9"})
    with urllib.request.urlopen(rq, timeout=timeout) as r:
        return r.read()


def retry(fn, n=3, wait=1.5):
    for i in range(n):
        try:
            return fn()
        except Exception:
            if i == n - 1:
                raise
            time.sleep(wait * (i + 1))


def num(x):
    if x is None:
        return None
    if isinstance(x, (int, float)):
        return float(x)
    s = str(x).replace("$", "").replace(",", "").strip()
    neg = s.startswith("(") and s.endswith(")")
    s = s.strip("()")
    try:
        v = float(s)
    except ValueError:
        return None
    return -v if neg else v


def pct(a, b):
    """a vs b in %, None when either is missing; growth off a negative or zero base is not a percentage"""
    if a is None or b is None or b <= 0:
        return None
    return round((a / b - 1) * 100, 1)


# ───────── who: your rules on the last close ─────────
def passes(s):
    p, lo = s.get("price") or 0, s.get("low_52w")
    ok = lambda k, v: RULES.get(k) is None or v >= RULES[k]          # a rule set to null is off
    return (ok("min_mcap", (s.get("mcap_b") or 0) * 1e9) and ok("min_avg_vol_20d", s.get("avg_vol_20") or 0)
            and ok("min_dollar_vol_20d_millions", s.get("dvol_20_m") or 0) and ok("min_price", p)
            and ok("min_adr", s.get("adr_20") or 0) and (s.get("mcap_b") or 0) * 1e9 <= (RULES.get("max_mcap") or 9e99)
            and (RULES.get("min_pct_above_52w_low") is None or not lo or p >= lo * (1 + RULES["min_pct_above_52w_low"] / 100)))


# ───────── calendar: Nasdaq, the week's days ─────────
def week_days(now):
    d = now.date()
    mon = d + datetime.timedelta(days=(7 - d.weekday()) if d.weekday() >= 5 else -d.weekday())
    return [(mon + datetime.timedelta(days=i)).isoformat() for i in range(5)]


def trading(d):
    return d.weekday() < 5 and d.isoformat() not in HOLIDAYS


def back(d, n=1):
    """n trading days before d"""
    while n:
        d -= datetime.timedelta(days=1)
        if trading(d):
            n -= 1
    return d


def fwd(d):
    """the next trading day after d"""
    d += datetime.timedelta(days=1)
    while not trading(d):
        d += datetime.timedelta(days=1)
    return d


def reaction_day(r):
    """the session that reacts to a report (ISO): its own day, or the next session for a report after the close"""
    return fwd(datetime.date.fromisoformat(r["date"])).isoformat() if r.get("when") == "amc" else r["date"]


def react_of(r, kind, px, reg, prv, now, today):
    """is the row's move the reaction to its report? Sets move_after and, when it is, the saved reaction (react_move,
    react_kind): after hours on the report's own evening, then the pre-market and the session that react to it, and from
    that session's close on the DAY's own move"""
    # the reaction session of a report after the close is the NEXT session, not the first day the row is seen (a week's
    # rows are rebuilt on Sunday: last week's reports got "react_day" = that Sunday and the weekend's quote as their move)
    rday = reaction_day(r)
    if r["when"] == "amc" and r["date"] < today:
        r["react_day"] = rday
    r["move_after"] = bool(px and now.isoformat() >= r["report_at"] and (
        (r["when"] == "bmo" and r["date"] == today) or
        (r["when"] == "amc" and ((r["date"] == today and kind == "after hours") or r["date"] < today <= rday))
        or (r["when"] in ("dmh", "tns") and r["date"] <= today and r.get("reported"))))
    if r["move_after"]:
        mv, mk = r.get("move"), kind
        # the evening of the reaction day: the day's own move (its close against the close before), not the evening's
        # drift from that close. RH Dec 11 2026: -22.6% on the day ($83.29 -> $64.46) was saved as "+0.0% after hours"
        # (31 of that week's 34 after-close reports had the evening's drift as their reaction)
        if kind == "after hours" and reg and prv and rday == today and r["when"] in ("bmo", "amc"):
            mv, mk = pct(reg, prv), "close"
            r["react_for"] = today
        r["react_move"], r["react_kind"] = mv, mk


def reaction_days(now):
    """t0 = today (the last trading day on a weekend or holiday), p1 / p2 / p3 / p4 = the 1 / 2 / 3 / 4 trading days before
    it. Today's reactions = t0 before the open + p1 after the close; Day 2 = p1 before the open + p2 after the close; Day 3
    (the user, Nov 6 2026) = p2 before the open + p3 after the close; Day 4 (the user, Nov 10 2026: "same logic") = p3
    before the open + p4 after the close"""
    t0 = now.date() if trading(now.date()) else back(now.date())
    return t0.isoformat(), back(t0).isoformat(), back(t0, 2).isoformat(), back(t0, 3).isoformat(), back(t0, 4).isoformat()


def nasdaq(day):
    j = json.loads(retry(lambda: http(f"https://api.nasdaq.com/api/calendar/earnings?date={day}")))
    return ((j.get("data") or {}).get("rows")) or []


def yahoo_calendar(y, day):
    """Yahoo's earnings calendar for one New York day: {Yahoo ticker: "time-pre-market" | "time-after-hours" | None}.
    The stand-in for Nasdaq's calendar (Dec 22 2026: Nasdaq closed to the jobs since Dec 16-17; Yahoo's per-stock earnings
    date, the Nov 11 backup, moves to the next quarter days after a report, so last week's reporters dropped out of the
    Day 2-4 views: ACN, out Dec 17). Checked from a job Dec 22 2026: Dec 17 = KMX ACN GIS CTAS MU NKE BB ... with times."""
    d0 = datetime.date.fromisoformat(day)
    out, off = {}, 0
    while off < 1500:
        body = {"sortType": "ASC", "entityIdType": "sp_earnings", "sortField": "startdatetime",
                "includeFields": ["ticker", "startdatetime", "startdatetimetype"],
                "query": {"operator": "and", "operands": [{"operator": "eq", "operands": ["region", "us"]},
                                                           {"operator": "gte", "operands": ["startdatetime", day]},
                                                           {"operator": "lt", "operands": ["startdatetime", (d0 + datetime.timedelta(days=2)).isoformat()]}]},
                "offset": off, "size": 100}
        rq = urllib.request.Request("https://query1.finance.yahoo.com/v1/finance/visualization?lang=en-US&region=US&crumb="
                                    + urllib.parse.quote(y.y.crumb), data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
        def once():
            with y.y.op.open(rq, timeout=25) as r:
                return json.load(r)
        doc = ((retry(once)["finance"]["result"][0].get("documents")) or [{}])[0]
        cols = [c.get("id") for c in doc.get("columns") or []]
        got = doc.get("rows") or []
        for row in got:
            x = dict(zip(cols, row))
            try:
                t = datetime.datetime.fromisoformat((x.get("startdatetime") or "").replace("Z", "+00:00")).astimezone(NY)
            except ValueError:
                continue
            if t.date() != d0 or not x.get("ticker"):
                continue
            kind = (x.get("startdatetimetype") or "").upper()
            out[x["ticker"].upper()] = ("time-pre-market" if kind == "BMO" else "time-after-hours" if kind == "AMC" else None if kind == "TNS"
                                        else "time-pre-market" if t.hour < 12 else "time-after-hours" if t.hour >= 16 else None)
        off += 100
        if len(got) < 100:
            break
    return out


def q_end(fq):
    """Nasdaq's 'Sep/2026' -> (2026, 9)"""
    m = re.match(r"([A-Za-z]{3})/(\d{4})", fq or "")
    return (int(m.group(2)), MON.get(m.group(1).title())) if m else None


def yahoo_fq(end, report_day):
    """the quarter a report covers, as Nasdaq writes it ('Sep/2026'), from the end of Yahoo's current-quarter estimate:
    that quarter while Yahoo is still on the one being reported (it ended before the report day), the one before once
    Yahoo has moved on (its current quarter ends after the report day)"""
    q = ym(end)
    if not q:
        return None
    if end[:10] > report_day:
        q = qshift(q, -1)
    return f"{[m for m, i in MON.items() if i == q[1]][0]}/{q[0]}"


def qshift(q, n):
    """(2026, 9) shifted by n quarters: qshift((2026, 9), -1) = (2026, 6)"""
    k = q[0] * 12 + (q[1] - 1) + 3 * n
    return (k // 12, k % 12 + 1)


def ym(iso):
    return (int(iso[:4]), int(iso[5:7])) if iso and len(iso) >= 7 else None


def near(a, b):
    """the same fiscal quarter, a month apart allowed (Nasdaq says Aug, Yahoo the 31st or the next month's end)"""
    return bool(a and b and abs((a[0] * 12 + a[1]) - (b[0] * 12 + b[1])) <= 1)


def pick(d, k):
    return next((v for kk, v in d.items() if near(kk, k)), None) if k else None


# ───────── Yahoo: report time, estimates, EPS, quotes, daily bars ─────────
class Y:
    def __init__(self):
        self.y = Yahoo()
        if not self.y.login():
            raise SystemExit("could not get a Yahoo crumb")

    def get(self, url):
        return json.loads(retry(lambda: self.y.get(url + ("&" if "?" in url else "?") + "crumb=" + urllib.parse.quote(self.y.crumb))))

    def summary(self, s, chart=False):
        """EPS history and estimates; with chart=True also Yahoo's earnings chart [(label '3Q2026', revenue), ...] (oldest
        first): it gets a new quarter's revenue hours to days before the revenue timeseries (AVEX Nov 12 2026)"""
        res = self.get(f"https://query2.finance.yahoo.com/v10/finance/quoteSummary/{urllib.parse.quote(s)}"
                       f"?modules=earningsHistory,earningsTrend" + (",earnings" if chart else ""))["quoteSummary"]["result"][0]
        hist = {}
        for h in (res.get("earningsHistory") or {}).get("history") or []:
            q = (h.get("quarter") or {}).get("fmt")
            if q:
                hist[ym(q)] = {"act": (h.get("epsActual") or {}).get("raw"), "est": (h.get("epsEstimate") or {}).get("raw")}
        trend = {}
        for t in (res.get("earningsTrend") or {}).get("trend") or []:
            e, r = t.get("earningsEstimate") or {}, t.get("revenueEstimate") or {}
            trend[t.get("period")] = {"end": t.get("endDate"), "eps": (e.get("avg") or {}).get("raw"),
                                      "eps_yago": (e.get("yearAgoEps") or {}).get("raw"),
                                      "rev": (r.get("avg") or {}).get("raw"), "rev_yago": (r.get("yearAgoRevenue") or {}).get("raw")}
        if not chart:
            return hist, trend
        ch = [(q.get("date"), (q.get("revenue") or {}).get("raw"))
              for q in (((res.get("earnings") or {}).get("financialsChart") or {}).get("quarterly") or [])]
        return hist, trend, ch

    def revenue_ts(self, s):
        now = int(time.time())
        res = self.get(f"https://query1.finance.yahoo.com/ws/fundamentals-timeseries/v1/finance/timeseries/{urllib.parse.quote(s)}"
                       f"?type=quarterlyTotalRevenue&period1={now - 86400 * 800}&period2={now}")["timeseries"]["result"]
        out = {}
        for t in res:
            for v in t.get("quarterlyTotalRevenue") or []:
                if v and v.get("asOfDate"):
                    out[ym(v["asOfDate"])] = (v.get("reportedValue") or {}).get("raw")
        return out

    def quotes(self, syms):
        out = {}
        for i in range(0, len(syms), 100):
            q = urllib.parse.urlencode({"symbols": ",".join(syms[i:i + 100]),
                                        "fields": "regularMarketPrice,regularMarketPreviousClose,regularMarketTime,preMarketPrice,"
                                                  "preMarketTime,postMarketPrice,postMarketTime,marketState,earningsTimestamp,"
                                                  "earningsTimestampStart,earningsTimestampEnd,isEarningsDateEstimate"})
            for r in self.get("https://query2.finance.yahoo.com/v7/finance/quote?" + q)["quoteResponse"]["result"]:
                out[r["symbol"]] = r
        return out

    def high20(self, s, today):
        """the highest high of the previous 20 sessions (today's bar left out)"""
        j = self.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?range=3mo&interval=1d")
        r = j["chart"]["result"][0]
        ts, hi = r.get("timestamp") or [], ((r.get("indicators") or {}).get("quote") or [{}])[0].get("high") or []
        bars = [(datetime.datetime.fromtimestamp(t, NY).date().isoformat(), h) for t, h in zip(ts, hi) if h]
        bars = [b for b in bars if b[0] < today][-20:]
        return round(max(h for _, h in bars), 4) if len(bars) >= 10 else None


    def closes(self, s):
        """{day: close} of the last 3 months"""
        j = self.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(s)}?range=3mo&interval=1d")
        r = j["chart"]["result"][0]
        ts, cl = r.get("timestamp") or [], ((r.get("indicators") or {}).get("quote") or [{}])[0].get("close") or []
        out = {datetime.datetime.fromtimestamp(t, NY).date().isoformat(): c for t, c in zip(ts, cl) if c}
        # the newest bar has no close for some hours after the bell (RH Dec 11 2026, 8:24 PM: None): the session's last price
        m = r.get("meta") or {}
        if m.get("regularMarketPrice") and m.get("regularMarketTime"):
            t = datetime.datetime.fromtimestamp(m["regularMarketTime"], NY)
            if t.hour >= 16 or t.date() < datetime.datetime.now(NY).date():
                out.setdefault(t.date().isoformat(), m["regularMarketPrice"])
        return out


COVER = 4000        # a first exhibit shorter than this with no figures in it is a cover note: the results are in the next one


# ───────── SEC: the results press release ─────────
class SEC:
    def __init__(self):
        self.cik = {}
        try:
            t = json.loads(retry(lambda: http("https://www.sec.gov/files/company_tickers.json", SEC_UA)))
            self.cik = {v["ticker"].upper(): int(v["cik_str"]) for v in t.values()}
        except Exception as e:
            print("SEC tickers:", repr(e)[:200])

    def release(self, sym, since):
        """the newest 8-K with item 2.02 accepted on or after `since` (ISO date): (filed ET, url, plain text)"""
        c = self.cik.get(sym.upper().replace("-", ".")) or self.cik.get(sym.upper().replace(".", "-")) or self.cik.get(sym.upper())
        if not c:
            return None
        sub = json.loads(retry(lambda: http(f"https://data.sec.gov/submissions/CIK{c:010d}.json", SEC_UA)))
        f = sub["filings"]["recent"]
        for i, form in enumerate(f["form"]):
            if form not in ("8-K", "6-K") or (form == "8-K" and "2.02" not in (f["items"][i] or "")):
                continue
            acc_t = datetime.datetime.fromisoformat(f["acceptanceDateTime"][i].replace("Z", "+00:00")).astimezone(NY)
            if acc_t.date().isoformat() < since:
                return None                                     # the newest results filing is older: not out yet
            acc = f["accessionNumber"][i]
            base = f"https://www.sec.gov/Archives/edgar/data/{c}/{acc.replace('-', '')}/"
            docs = [d["name"] for d in json.loads(retry(lambda: http(base + "index.json", SEC_UA)))["directory"]["item"]]
            htm = [d for d in docs if d.lower().endswith((".htm", ".html")) and "index" not in d.lower()]
            ex = [d for d in htm if re.search(r"ex[-_]?99|exh?99|exhibit[-_]?99|ex-?99|991|pressrelease|press", d, re.I)]
            pick = (ex or [d for d in htm if d != f["primaryDocument"][i]] or htm or [None])[0]
            if not pick:
                return None
            def text_of(name):
                raw = http(base + name, SEC_UA).decode("utf-8", "replace")
                t = re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(script|style).*?</\1>", " ", raw))
                return re.sub(r"\s+", " ", html.unescape(t)).strip()
            txt = text_of(pick)
            # a cover note ("has released its financial results ... in a shareholder letter"): the results and the outlook are
            # in the filing's next exhibit. RH Dec 10 2026 (the user: "says somewhat bearish, but ... earnings call was really
            # bad"): the one-page note was read, so the letter's lowered outlook (Q4 growth 7-9% = -7.0% vs the street) was
            # missed. The longest other exhibit is read instead
            if len(txt) < COVER and len(re.findall(r"\$\s?\d", txt)) < 3:
                best = None
                for name in [d for d in ex if d != pick][:3]:
                    try:
                        time.sleep(0.15)
                        t2 = text_of(name)
                    except Exception:
                        continue
                    if len(t2) > max(len(txt), len(best[1]) if best else 0):
                        best = (name, t2)
                if best:
                    pick, txt = best
            return {"filed": acc_t.isoformat(timespec="minutes"), "url": base + pick, "text": txt}
        return None


UNIT = {"million": 1e6, "billion": 1e9, "m": 1e6, "b": 1e9, "mm": 1e6, "bn": 1e9, "thousand": 1e3}
MONEY = r"\$\s?(\d[\d,]*(?:\.\d+)?)\s*(million|billion|bn|mm|m|b)?\b"
RANGE2 = r"(?:\s*(?:to|-|–|—|−|and)\s*\$?\s?(\d[\d,]*(?:\.\d+)?)\s*(million|billion|bn|mm|m|b)?\b)?"   # '$375.0 − 415.0' (ADEA)


NEXT = re.compile(r"\s*(?:\(\d\)\s*)?(?:to\s+)?\$\s?(\d[\d,]*(?:\.\d+)?)\s*(million|billion|bn|mm|m|b)?\b", re.I)
ROWNUM = re.compile(r"\s*(?:\(\d\)\s*)?\$?\s?(\d[\d,]*(?:\.\d+)?)\s*(million|billion|bn|mm|m|b)?\b(?!\s*%)", re.I)
YEARS = re.compile(r"\b(?:Q[1-4]|fiscal|FY|(?:three|six|nine|twelve) months ended[^0-9]{0,30}\d{1,2},?)?\s*(20\d\d)\b[^$%]{0,40}?\b(20\d\d)\b", re.I)


def scaled(v, u, ref):
    """a $ figure in dollars: its own unit, else the table scale that fits the reference (thousands / millions)"""
    if u:
        return v * UNIT.get(u.lower(), 1)
    for sc in (1, 1e3, 1e6, 1e9):
        if 0.6 <= v * sc / ref <= 1.7:
            return v * sc
    return v


def same(v, raw, u, b):
    """v (read from the printed figure raw, e.g. '271.7') is last year's b, to the figure's own rounding
    ('$271.7M' = 271,713,000; but '$594 million' is not 595,700,000: VAL Nov 2 2026 was flat y/y)"""
    if not (v and b and raw and num(raw)):
        return False
    dec = len(raw.split(".")[1]) if "." in raw else 0
    half = 0.5 * 10 ** -dec * (v / num(raw)) + 1
    return half <= v * 0.002 and abs(v - b) <= half     # too rounded to tell ('$1.5 billion', IT / KD): not last year's


def rev_from(text, est, yago):
    """the quarter's revenue from the release's first part (before the outlook); checked against the estimate.
    Two figures in a row (a table: 'Revenues $271.7M $309.0M', or 'from $271.7 million to $309.0 million') = last
    year's and this year's: the one that is not last year's quarter (Yahoo's year-ago revenue), else the column of the
    later year in the table's header (DUOL Nov 3 2026: Q3 2025 $271.7M | Q3 2026 $309.0M; the reader took $271.7M)."""
    head = text[:12000]
    cut = re.search(r"\b(outlook|guidance)\b", head[1500:], re.I)
    if cut:
        head = head[:1500 + cut.start()]
    ref = est or yago
    gap = r"(?:[^$.;]|\.(?=\d)){0,70}?"              # '... increased 6.2% to $727.0 million' (SKY / SN)
    total = r"\btotal (?:net |operating )?(?:revenues?|sales)\b" + gap + MONEY
    anyrev = (r"\b(?:total |net |quarterly |record |third[- ]quarter |fourth[- ]quarter |first[- ]quarter |second[- ]quarter |q[1-4] )*"
              r"(?:revenues?|sales)\b(?: and other income)?" + gap + MONEY)
    # positions are in `text` (head is its start): the head's figures first, then 'Total revenue' in the tables further
    # down (TVTX Nov 2 2026: the table's Total revenue $224.6M; the text only had product sales)
    tbl = (r"\btotal (?:net |operating )?revenues?(?: and other income)?\s*(?:\(\d\)\s*)?:?\s*\$?\s?(\d[\d,]*(?:\.\d+)?)"   # a table row:
           r"\s*(million|billion)?\b(?!\s*%)")      # 'Total revenue 224,563 164,859' (not 'total revenue, grew 214%': DOCN)
    row1 = r"\b(?:reported )?(?:net )?(?:revenues?|sales)\s*(?:\(\d\)\s*)?:?\s*\$\s?(\d[\d,]*(?:\.\d+)?)\s*(million|billion)?\b(?!\s*%)"
    ms = [*re.compile(total, re.I).finditer(text, 0, len(head)), *re.compile(tbl, re.I).finditer(text, len(head), 40000),
          *re.compile(anyrev, re.I).finditer(text, 0, len(head)),
          *re.compile(row1, re.I).finditer(text, len(head), 40000)]   # 'Net Sales $ 3,715 $ 3,481' further down (EL, PRGO, CVI, ERO)
    rough = None
    for m in ms:
        if re.search(r"\b(?:for|of)\s+(?!the\b|our\b|its\b|\$|Q[1-4]\b|(?:Fiscal|First|Second|Third|Fourth|Quarter|Full|Year|"
                     r"Three|Six|Nine|Twelve|Total|Net|Fiscal|The|Our)\b)[A-Z][A-Za-z0-9]+|[®™]", m.group(0)):
            continue                                    # one product's sales ('sales of FILSPARI®', 'revenue for Lumvoa')
        if re.search(r"\b(?!GAAP\b|NYSE\b|EBITDA\b)[A-Z]{4,}[®™]?\s+(?:net\s+)?(?:product\s+)?$", text[max(0, m.start() - 40): m.start()]):
            continue                                    # 'FILSPARI net product sales of $200 million' (TVTX)
        # the company's 'Total revenue' first: the first revenue figure can be one product's (URGN Nov 4 2026:
        # 'ZUSDURI net product revenue of $68.0 million'; total revenue $89.0 million)
        pre = text[max(0, m.start() - 80): m.start()].lower()
        if re.search(r"expect|outlook|guidance|between|range|forecast", pre + m.group(0)[:60].lower()) \
                and not re.search(r"\bq[1-4] 20\d\d\s*$", pre):   # 'Q3 2026 Revenue of $321 million' after an outlook line (DOCN)
            continue
        if re.search(r"\b(?:nine|six|twelve) months\b|year[- ]to[- ]date|\bytd\b|for the (?:full )?(?:fiscal )?year\b|full[- ]year|trailing",
                     pre[-40:] + m.group(0).lower()):
            continue                                    # not the quarter ('Third Quarter Fiscal Year 2026' is: LIFE / LITE)
        if not ref:
            continue
        v = scaled(num(m.group(1)), m.group(2), ref)
        raw = m.group(1)
        old1 = same(v, m.group(1), m.group(2), yago)
        n2 = NEXT.match(text, m.end())
        v2 = scaled(num(n2.group(1)), n2.group(2) or m.group(2), ref) if n2 else None
        row, p = [], m.end()                            # the row's next figures ('$ 13,377 $ 11,536 $ 9,246 $ 35,166')
        for _ in range(4):
            nx = ROWNUM.match(text, p)
            if not nx:
                break
            row.append(nx); p = nx.end()
        later_old = any(same(scaled(num(x.group(1)), x.group(2) or m.group(2), ref), x.group(1), x.group(2) or m.group(2), yago)
                        for x in row)
        if v2 is not None and 0.6 <= v2 / ref <= (1.7 if est else 4):
            old2 = same(v2, n2.group(1), n2.group(2) or m.group(2), yago)
            if old1 and not old2:
                v, raw = v2, n2.group(1)                # the first figure is last year's quarter
            elif not old1 and later_old:
                pass                                    # last year's is further along the row: the first is this quarter
                                                        # (AMD: Q3'26 $13,377 | Q2'26 $11,536 | Q3'25 $9,246)
            elif not old1 and not old2:
                hd = [y for y in YEARS.finditer(text[max(0, m.start() - 1500): m.start()])]
                if hd and int(hd[-1].group(2)) > int(hd[-1].group(1)):
                    v, raw = v2, n2.group(1)            # the header puts last year first
        elif old1:
            continue                                    # last year's figure alone ('compared to $271.7 million')
        if 0.6 <= v / ref <= (1.7 if est else 4):
            dec = len(raw.split(".")[1]) if "." in raw else 0
            if 0.5 * 10 ** -dec * (v / num(raw)) > v * 0.005:
                rough = rough or v                      # '$1.1 billion': look on for the exact figure in the tables
                continue                                # (FBIN Nov 3 2026: $1,113.7M; '$1.1B' read as a -2.1% miss)
            if rough is None or abs(v / rough - 1) <= 0.06:
                return v
    return rough


def rev_growth_from(text):
    """'revenue grew 32% year-over-year' in the release's first part (before the outlook): the quarter's growth"""
    head = text[:8000]
    cut = re.search(r"\b(outlook|guidance)\b", head[1500:], re.I)
    if cut:
        head = head[:1500 + cut.start()]
    m = re.search(r"\b(?:total )?revenues?\b[^.;$]{0,40}?\b(?:grew|increased|rose|was up|up)\b\s*(?:by\s*)?(\d+(?:\.\d+)?)\s*%", head, re.I)
    return float(m.group(1)) if m else None


def eps_from(text, est):
    """the adjusted (non-GAAP) EPS in the release, checked against the estimate"""
    head = text[:15000]
    for m in re.finditer(r"(?:non-gaap|adjusted)(?:[^.;]|\.(?=\d)){0,140}?(?:\$\s?(\(?-?\d+\.\d{2}\)?)\s+per (?:diluted )?share|(?:eps|earnings per (?:diluted )?share|net income per (?:diluted )?share)\b[^.;$]{0,40}?\(?\$\s?(\(?-?\d+\.\d{2}\)?))", head, re.I):
        v = num(m.group(1) or m.group(2))
        if v is None:
            continue
        if est is None or abs(v - est) <= max(abs(est) * 1.5, 0.3):
            return v
    return None


WORDS = {"single-digit": 5, "single digit": 5, "teens": 15, "twenties": 25, "thirties": 35, "forties": 45, "fifties": 55,
         "sixties": 65, "seventies": 75}
LEVEL = {"low": -3, "mid": 0, "high": 3}


# the word right before 'revenue' / 'sales' that still means the whole company ('consolidated revenue', 'first quarter revenue',
# 'we expect revenue'); any other word there names one business line ('AI semiconductor revenue', 'subscription revenue')
WHOLE_CO = re.compile(r"^(total|consolidated|net|gaap|non-gaap|adjusted|organic|reported|company|companywide|group|overall|quarter|quarterly|"
                      r"year|full-year|annual|fiscal|period|q[1-4]|fy\d*|h[12]|\d+|(first|second|third|fourth)(-quarter)?|our|its|the|their|"
                      r"of|for|in|and|that|with|to|on|by|see|sees|expect\w*|anticipat\w*|project\w*|forecast\w*|estimat\w*|guid\w*|"
                      r"outlook|target\w*|deliver\w*|generat\w*|report\w*|ending|ended|a|an|is|are|be|at)$", re.I)


def segment_line(before):
    """True when the text right before 'revenue' / 'sales' names one business line, not the whole company (AVGO Dec 9 2026:
    'we expect AI semiconductor revenue of $26.0 billion' was read as the quarter's guide, -29.7% vs the street; the company's
    guide was 'consolidated revenue of $38.7 billion', +4.7%). No word before it, or a punctuation mark = the whole company"""
    b = before.rstrip()
    if not b or not re.search(r"[A-Za-z0-9]$", b):
        return False
    w = re.search(r"([A-Za-z0-9][A-Za-z0-9\-]*)$", b).group(1)
    return not WHOLE_CO.match(w)


def guidance(text, nq, fy):
    """the outlook: direction (raised / lowered / reaffirmed / given / none) and, when a revenue number is there, its
    midpoint vs the street and vs the same period a year ago. nq / fy = the saved estimates {rev, rev_yago, end}."""
    head = text[:2500]
    # the outlook section: the first 'outlook' / 'guidance' (or 'we expect') with an expectation about revenue right after it
    anchors = []
    for m in re.finditer(r"\b(business outlook|financial outlook|outlook|guidance|we expect|the company expects|company expects|"
                         r"estimates the following|for the (?:fourth|first|second|third) quarter of 20\d\d)\b", text[1500:], re.I):
        nxt = text[1500 + m.start(): 1500 + m.start() + 900]
        if re.search(r"\bexpect|\banticipat|\bguid|\bproject|\bforecast|\bestimat|\boutlook", nxt, re.I) and re.search(r"revenue|sales", nxt, re.I):
            if not anchors or m.start() - anchors[-1].start() > 600:
                anchors.append(m)
        if len(anchors) >= 6:
            break
    m0 = None                                       # the words (raised / lowered ...): the first outlook section, as before
    for m in re.finditer(r"\b(business outlook|financial outlook|outlook|guidance|we expect|the company expects|company expects)\b", text[1500:], re.I):
        nxt = text[1500 + m.start(): 1500 + m.start() + 900]
        if re.search(r"\bexpect|\banticipat|\bguid|\bproject|\bforecast", nxt, re.I) and re.search(r"revenue|sales", nxt, re.I):
            m0 = m
            break
    body = text[1500 + m0.start(): 1500 + m0.start() + 3500] if m0 else ""
    # the number: that section first, then the later ones (ALAB / RAL Nov 2026: '$730 million to $750 million' further down)
    bodies = ([body] if body else []) + [text[1500 + a.start(): 1500 + a.start() + 3500] for a in anchors
                                         if not m0 or abs(a.start() - m0.start()) > 600]
    scan = head + " " + body
    g = {"dir": "none"}
    up = re.search(r"\b(rais(?:e|es|ed|ing)|increas(?:e|es|ed|ing)|boost(?:s|ed)?|lift(?:s|ed)?|upgrad\w*)\b[^.;]{0,90}?\b(guidance|outlook|forecast|expectations)\b"
                   r"|\b(guidance|outlook)\b[^.;]{0,25}\b(raised|increased)\b", scan, re.I)
    # lowered: also "lower our expectations" (as the raised side already reads "expectations"), and never from a sentence about
    # spending ("we have reduced our capital plan from the last outlook": RH Dec 10 2026, whose letter says "prudent to lower
    # our expectations")
    dn = next((m for m in re.finditer(
        r"\b(lower(?:s|ed|ing)?|reduc(?:e|es|ed|ing)|cut(?:s|ting)?|downgrad\w*|withdr[ae]w\w*)\b[^.;]{0,90}?\b(guidance|outlook|forecast|expectations)\b"
        r"|\b(guidance|outlook)\b[^.;]{0,25}\b(lowered|reduced|cut|withdrawn)\b", scan, re.I)
        if not re.search(r"\bcapital (plan|expenditures?|spending|investments?)\b|\bcapex\b", m.group(0), re.I)), None)
    keep = re.search(r"\b(reaffirm\w*|reiterat\w*|maintain\w*|confirm\w*)\b[^.;]{0,90}?\b(guidance|outlook|forecast)\b", scan, re.I)
    lt = lambda x: x if x and not re.search(r"long[- ]term|multi[- ]year", x.group(0), re.I) else None
    up, dn, keep = lt(up), lt(dn), lt(keep)          # a long-term target isn't this year's guide (ADEA Nov 2 2026)
    if up and dn:
        g["dir"] = "mixed"
    elif up:
        g["dir"] = "raised"
    elif dn:
        g["dir"] = "lowered"
    elif keep:
        g["dir"] = "reaffirmed"
    elif m0 and re.search(r"\bexpect\w*\b", body, re.I) and re.search(r"revenue|sales", body, re.I):
        g["dir"] = "given"
    hit = up or dn or keep
    if hit:
        s = scan[max(0, hit.start() - 60): hit.end() + 140]
        g["text"] = s.strip()
    # a revenue number in the outlook: a $ range, a single $ figure, or a growth rate
    best = best_prod = best_seg = None
    # the saved full-year estimate is for the year that just ENDED when the next quarter ends after it (a fourth-quarter
    # report): the new year's guide is not measured against it (CIEN Dec 10 2026: 'fiscal year 2027 ... $8.60 billion' read
    # +33.8% vs the street's fiscal 2026; its first-quarter guide of $1.85 billion is +0.3%)
    fy_ok = not (nq and fy and nq.get("end") and fy.get("end") and fy["end"] < nq["end"])
    # a $ figure in any outlook section first, then a growth rate (ALAB: the $730-750 million is in the second section)
    for phase, body in [("$", b) for b in bodies] + [("%", b) for b in bodies]:
        if phase == "%" and not best and best_seg:      # only one business line's $ figure was found: used as before (Dec 11 2026)
            best = best_seg
            break
        for unitless in ((False, True) if phase == "$" else ()):   # sentences with units first; then tables under '(in millions)'
            for m in re.finditer(r"\b(?:revenues?|sales|net sales)\b[^.;$%]{0,80}?" + MONEY + RANGE2, body, re.I):
                a = num(m.group(1))
                ua = (m.group(2) or m.group(4) or "").lower()
                b = num(m.group(3)) if m.group(3) else None
                ub = (m.group(4) or ua).lower()
                if a is None or bool(ua or ub) == unitless:
                    continue
                hdr = body[max(0, m.start() - 300): m.start()]
                p_old = re.search(r"\b(previous|prior)\b", hdr, re.I)
                p_new = re.search(r"\b(raised|updated|revised|new|current|lowered|reduced)\b", hdr, re.I)
                if p_old and p_new and p_old.start() < p_new.start():
                    n2 = re.compile(r"\s*\$\s?(\d[\d,]*(?:\.\d+)?)" + RANGE2).match(body, m.end())
                    if not n2:                          # 'Previous | Raised' columns: the second one (SOLS Nov 4 2026)
                        continue
                    a, b = num(n2.group(1)), num(n2.group(2)) if n2.group(2) else None
                if b is not None and not (a and 0.5 <= b / a <= 2):
                    b = None                            # not a range ('$300 million to 2027')
                if unitless:                            # a table without units: its '(in millions)' marker (DUOL Nov 3 2026)
                    mk = list(re.finditer(r"\bin (thousands|millions|billions)\b", body[:m.start()], re.I))
                    if not mk or m.start() - mk[-1].end() > 600:
                        continue
                    ua = ub = {"thousands": "thousand", "millions": "million", "billions": "billion"}[mk[-1].group(1).lower()]
                ctx = body[max(0, m.start() - 160): m.end()].lower()
                if re.search(r"\b(was|were|totaled|grew|increased|decreased|declined|reported|achieved)\b",
                             m.group(0).lower().replace("(reported)", "")) \
                        or not re.search(r"expect|anticipat|guid|outlook|forecast|project|to be|will be|range|between|approximately", ctx):
                    continue                              # a result or a company profile, not a forecast
                if not b and re.match(r"\s*\$?\s?\d[\d,]*(?:\.\d+)?\s*\(?-?\d+(?:\.\d+)?\s*\)?\s*%", body[m.end():m.end() + 30]):
                    continue                              # a results row: this year, last year, change % (EL Nov 2026)
                lo, hi = a * UNIT.get(ua or ub, 1), (b * UNIT.get(ub, 1) if b else a * UNIT.get(ua or ub, 1))
                mid = (lo + hi) / 2
                near = []
                for kind, e in (("q", nq), ("fy", fy if fy_ok else None)):
                    if e and e.get("rev") and 0.7 <= mid / e["rev"] <= 1.45:
                        near.append((abs(mid / e["rev"] - 1), kind, e))
                prior = prior_mid(body, m, a, b, ua or ub, prev_first=bool(p_old and p_new and p_old.start() < p_new.start()))
                prod = product_of(body[max(0, m.start() - 120): m.end() + 20])
                if prod:                                # one product's guide (URGN: JELMYTO ~$90M): shown, not vs the street
                    if not best_prod:
                        best_prod = {"kind": "product", "product": prod, "lo": lo, "hi": hi, "mid": mid, "prior_mid": prior,
                                     "said": body[max(0, m.start() - 40): m.end() + 10].strip()}
                    continue
                if near:
                    _, kind, e = min(near)
                    cand = {"kind": kind, "lo": lo, "hi": hi, "mid": mid, "vs_street": pct(mid, e["rev"]),
                            "growth": pct(mid, e.get("rev_yago")), "period_end": e.get("end"), "prior_mid": prior,
                            "said": body[max(0, m.start() - 40): m.end() + 10].strip(),
                            "near_words": body[max(0, m.start() - 200): m.start() + 20]}
                    # one business line's figure ('AI semiconductor revenue of $26.0 billion') waits: the company's own
                    # figure, here or in a later outlook section, comes first (AVGO Dec 9 2026)
                    if segment_line(body[max(0, m.start() - 60): m.start()]):
                        best_seg = best_seg or cand
                        continue
                    best = cand
                    break
            if best:
                break
        if phase == "%" and not best:
            best = best_prod
        if not best and phase == "%":
            m = None
            for mm in re.finditer(r"\b(?:total )?(?:revenues?|sales)\b[^.;]{0,30}?\b(?:to )?grow\w*\b[^.;]{0,50}?(?:(\d+(?:\.\d+)?)\s*%(?:\s*(?:to|-|–)\s*(\d+(?:\.\d+)?)\s*%)?"
                                  r"|\b(low|mid|high)[- ](single[- ]digit|teens|twenties|thirties|forties|fifties|sixties|seventies)\b)", body, re.I):
                pre = body[max(0, mm.start() - 200): mm.start()].lower()
                if re.search(r"from (new )?products|segment|new product", body[mm.start(): mm.start() + 40].lower()):
                    continue                              # a product line's growth, not the company's
                if re.search(r"expect|anticipat|guid|outlook|forecast|project", pre + mm.group(0).lower()) and not re.search(r"\bgrew\b", mm.group(0).lower()):
                    m = mm
                    break
            if m:
                if m.group(1):
                    gr = (float(m.group(1)) + float(m.group(2) or m.group(1))) / 2
                else:
                    gr = WORDS[m.group(4).lower().replace(" ", "-")] + LEVEL[m.group(3).lower()]
                ctx = body[max(0, m.start() - 300): m.start()].lower()
                kind = "fy" if re.search(r"full[- ]year|fiscal (year )?20\d\d|for (the )?(year|20\d\d)\b|annual", ctx) and not re.search(r"quarter", ctx[-120:]) else "q"
                e = nq if kind == "q" else (fy if fy_ok else None)
                mid = e["rev_yago"] * (1 + gr / 100) if e and e.get("rev_yago") else None
                best = {"kind": kind, "growth": round(gr, 1), "mid": mid, "vs_street": pct(mid, e.get("rev")) if e and mid else None,
                        "period_end": e.get("end") if e else None, "said": body[max(0, m.start() - 40): m.end() + 10].strip()}
        if best:
            break
    if best:
        nw = best.pop("near_words", "") if isinstance(best, dict) else ""
        g.update(best)
        if g["dir"] in ("none", "given") and nw:
            if re.search(r"\b(rais(?:e|es|ed|ing)|increas(?:e|es|ed|ing))\b[^.;]{0,60}?\b(guidance|outlook)\b", nw, re.I):
                g["dir"] = "raised"
            elif re.search(r"\b(lower(?:s|ed|ing)?|reduc(?:e|es|ed|ing)|cut(?:s)?)\b[^.;]{0,60}?\b(guidance|outlook)\b", nw, re.I):
                g["dir"] = "lowered"
        if g["dir"] == "none":
            g["dir"] = "given"
        pm = best.get("prior_mid")
        if pm and best.get("mid"):
            by = "raised" if best["mid"] > pm * 1.002 else "lowered" if best["mid"] < pm * 0.998 else "reaffirmed"
            g["by_numbers"] = by            # the new vs the prior range beats the words (ADEA Nov 2 2026: $375-415M
            words = g["dir"]                # vs $395-435M read 'reaffirmed' from 'reiterate ... long-term outlook')
            if best.get("product") or words in ("given", "reaffirmed", "none") or words == by:
                g["dir"] = by
            elif by != "reaffirmed":        # the words say raised and the revenue numbers lowered, or the reverse
                g["dir"] = "mixed"
    return g


def prior_mid(body, m, a, b, unit, prev_first=False):
    """the prior guidance for the same line, when the release shows it: the other column of an 'Updated | Prior'
    table (ADEA), the first column of a 'Previous | Raised' table (SOLS), or '... compared with its prior guidance
    (range) of $97 million to $101 million' (URGN)"""
    sc = UNIT.get(unit, 1)
    fig = r"\$?\s?(\d[\d,]*(?:\.\d+)?)\s*(?:million|billion|bn|mm|m|b)?\b"
    rng = fig + r"(?:\s*(?:to|-|–|—|−)\s*" + fig + ")?"
    if prev_first:                                  # the first figure of the row is the previous guide
        m1 = re.compile(r"\$\s?(\d[\d,]*(?:\.\d+)?)" + RANGE2).search(body, m.start())
        if m1:
            x, y = num(m1.group(1)), num(m1.group(2)) if m1.group(2) else None
            return (x + (y or x)) / 2 * sc if x else None
        return None
    hdr = body[max(0, m.start() - 300): m.start()]
    if re.search(r"\b(updated|revised|new|current|raised|lowered)\b[^$]{0,60}\b(prior|previous)\b", hdr, re.I) \
            or re.search(r"\bas of \d{1,2}/\d{1,2}/\d{2,4}\s+as of \d{1,2}/\d{1,2}/\d{2,4}", hdr, re.I):   # 'As of 11/3 | As of 8/6' (QDEL)
        m2 = re.compile(r"\s*\$\s?" + rng).match(body, m.end())       # the next column of the row
        if m2:
            x, y = num(m2.group(1)), num(m2.group(2)) if m2.group(2) else None
            if x and 0.5 <= x / a <= 2:
                return (x + (y or x)) / 2 * sc
    m3 = re.compile(r"[^.;]{0,80}?\b(?:prior|previous|previously)\b[^$.;]{0,60}?\$\s?" + rng, re.I).match(body, m.end())
    if m3:
        x, y = num(m3.group(1)), num(m3.group(2)) if m3.group(2) else None
        u = re.search(r"\b(million|billion)\b", m3.group(0), re.I)
        s2 = UNIT.get(u.group(1).lower(), sc) if u else sc
        if x and 0.5 <= x * s2 / (a * sc) <= 2:
            return (x + (y or x)) / 2 * s2
    return None


NOT_PRODUCT = {"GAAP", "NYSE", "NASDAQ", "EBITDA", "FY", "USD", "ARR", "SAAS"}


def product_of(s):
    """'net product revenue guidance for JELMYTO' -> 'JELMYTO': a guide for one product (a brand in capitals)"""
    m = re.search(r"\b(?:revenues?|sales)\b[^.;$]{0,40}?\b(?:for|of)\s+([A-Z][A-Z0-9]{3,})\b", s)
    return m.group(1) if m and m.group(1) not in NOT_PRODUCT else None


# ───────── the read ─────────
READS = [(6, "Strong bullish"), (3, "Bullish"), (0, "Mixed"), (-3, "Somewhat bearish"), (-99, "Bearish")]
PT_CUTS = 3     # analysts' price targets after the report (radar/targets.py): this many firms cut and none raised = -2


def call_side(cd):
    """the call's demand side by today's rule, also for a call read before Dec 18 2026: strong with a weak statement beside
    it is mixed (Micron Dec 17 2026 was stored "strong" on 4 strong and 1 weak statement)"""
    side = (cd or {}).get("side")
    return "mixed" if side == "strong" and (cd.get("weak") or 0) >= 1 else side


def headline_guide(title, nq, fy, said=""):
    """the guidance in a Benzinga earnings headline, for a report with no SEC release read (the user, Nov 12 2026, AVEX:
    "AEVEX Raises FY2026 Sales Guidance from $700.000M-$720.000M to $820.000M-$840.000M vs $743.050M Est" was the news,
    the tab read only the EPS miss). Same shape as guidance(): direction, and for a sales / revenue guide the range, its
    midpoint vs the street (the headline's 'vs ... Est') and vs a year ago. None when the headline isn't a guidance one."""
    m = re.search(r"\b(Raises|Lowers|Cuts|Trims|Reduces|Boosts|Increases|Affirms|Reaffirms|Maintains|Reiterates|Narrows|Sees|"
                  r"Expects|Issues|Initiates|Guides)\b(.{0,40}?)\bGuidance\b(.*)$", title or "")
    if not m:                                      # "Acme Sees Q4 Sales $500.000M-$520.000M vs $505.000M Est" (no "Guidance")
        m = re.search(r"\b(Sees|Expects)\b\s+((?:Q[1-4]|FY\s?\d{2,4})[^$]{0,25}?\b(?:Sales|Revenue|EPS))\b(.*)$", title or "")
    if not m:
        return None
    verb, per, rest = m.group(1).lower(), m.group(2), m.group(3)
    d = {"raises": "raised", "boosts": "raised", "increases": "raised", "lowers": "lowered", "cuts": "lowered", "trims": "lowered",
         "reduces": "lowered", "affirms": "reaffirmed", "reaffirms": "reaffirmed", "maintains": "reaffirmed",
         "reiterates": "reaffirmed", "narrows": "reaffirmed"}.get(verb, "given")
    g = {"dir": d, "src": "headline", "text": title + (" (" + said + ")" if said else ""), "said": title}
    yr = re.search(r"\bFY\s?(\d{2,4})\b", per)
    g["kind"] = "fy" if yr else "q" if re.search(r"\bQ[1-4]\b", per) else None
    if not re.search(r"\b(Sales|Revenue)\b", per, re.I):
        return g                                   # an EPS guide: the direction only
    def money(x):
        mm = re.match(r"\$?([\d,]+(?:\.\d+)?)([KMB])", x)
        return float(mm.group(1).replace(",", "")) * {"K": 1e3, "M": 1e6, "B": 1e9}[mm.group(2)] if mm else None
    rng = r"\$[\d,.]+[KMB](?:\s*-\s*\$[\d,.]+[KMB])?"
    def mid_of(x):
        v = [money(t) for t in re.findall(r"\$[\d,.]+[KMB]", x)]
        v = [t for t in v if t]
        return (v[0], v[-1], (v[0] + v[-1]) / 2) if v else (None, None, None)
    fr = re.search(r"\bfrom\s+(" + rng + r")\s+to\s+(" + rng + r")", rest)
    of = re.search(r"\b(?:of|at|to)\s+(" + rng + r")", rest) or re.match(r"\s*(" + rng + r")", rest)
    est = re.search(r"\bvs\s+(\$[\d,.]+[KMB])\s+Est", rest)
    if fr:
        _, _, g["prior_mid"] = mid_of(fr.group(1))
        g["lo"], g["hi"], g["mid"] = mid_of(fr.group(2))
        if g["mid"] and g["prior_mid"]:          # the numbers beat the word (a narrowed range with a lower midpoint = lowered)
            by = "raised" if g["mid"] > g["prior_mid"] * 1.002 else "lowered" if g["mid"] < g["prior_mid"] * 0.998 else "reaffirmed"
            g["by_numbers"] = by
            if d in ("given", "reaffirmed") or d == by:
                g["dir"] = by
            elif by != "reaffirmed":
                g["dir"] = "mixed"
    elif of:
        g["lo"], g["hi"], g["mid"] = mid_of(of.group(1))
    if g.get("mid") and est and money(est.group(1)):
        g["vs_street"] = pct(g["mid"], money(est.group(1)))
    e = fy if g["kind"] == "fy" else nq if g["kind"] == "q" else None
    if g.get("mid") and e and e.get("rev_yago") and (g["kind"] != "fy" or not yr or str(e.get("end") or "")[:4].endswith(yr.group(1)[-2:])):
        g["growth"] = pct(g["mid"], e["rev_yago"])
    return g


def score(r):
    """points: revenue surprise ±1/2, EPS surprise ±1/2, guidance (raised +2, above the street +1 more / +2 alone,
    lowered -3, below the street -2; one product's guide raised +1 / lowered -1), revenue growth 25%+ +1 / shrinking -1, the
    earnings call's demand (radar/calltext.py: management says demand is over supply, sold out, a record backlog and
    nothing weak +1; two or more weak-demand statements and no strong one -1; strong and weak statements in one call =
    mixed, 0, said in the why; the user, Dec 11 and Dec 18 2026), the analysts' price targets after the report
    (radar/targets.py: PT_CUTS or more firms cut and none raised -2; the user, Dec 18 2026, Micron's report of Dec 17:
    Bullish on a beat while the CEO named near-term demand headwinds and four firms cut their targets by the open),
    the move after the report ±1/2.
    6+ Strong bullish, 3-5 Bullish, 0-2 Mixed, -1 to -3 Somewhat bearish, -4 or less Bearish."""
    pts, why = 0, []
    rs = r.get("rev_surprise")
    if rs is not None:
        p = 2 if rs >= 2 else 1 if rs > 0 else -2 if rs <= -2 else -1 if rs < 0 else 0
        pts += p; why.append(f"revenue {'beat' if rs > 0 else 'miss' if rs < 0 else 'in line'} {rs:+.1f}%")
    es = r.get("eps_surprise")
    if es is not None:
        p = 2 if es >= 10 else 1 if es > 0 else -2 if es <= -10 else -1 if es < 0 else 0
        pts += p; why.append(f"EPS {'beat' if es > 0 else 'miss' if es < 0 else 'in line'} {es:+.1f}%")
    g = r.get("guide") or {}
    d, vs = g.get("dir"), g.get("vs_street")
    if g.get("kind") == "product":               # one product's guide (URGN Nov 4 2026, JELMYTO): +1 / -1
        if d in ("raised", "lowered"):
            pts += 1 if d == "raised" else -1; why.append(f"{g.get('product')} guide {d}")
    elif d == "raised":
        pts += 2; why.append("guidance raised")
    elif d == "lowered":
        pts -= 3; why.append("guidance lowered")
    elif d == "mixed":
        why.append("guidance raised and lowered")
    elif d == "reaffirmed":
        why.append("guidance reaffirmed")
    if vs is not None:
        if vs >= 1:
            pts += 1 if d == "raised" else 2; why.append(f"guide {vs:+.1f}% vs street")
        elif vs <= -1:
            pts -= 2; why.append(f"guide {vs:+.1f}% vs street")
    gr = r.get("rev_growth")
    if gr is not None:
        if gr >= 25:
            pts += 1; why.append(f"revenue +{gr:.0f}% y/y")
        elif gr < 0:
            pts -= 1; why.append(f"revenue {gr:.0f}% y/y")
    cd = (r.get("call") or {}).get("demand") or {}
    side = call_side(cd)
    if side == "strong":
        pts += 1; why.append(f"call: {cd.get('what') or 'demand over supply'}")
    elif side == "weak":
        pts -= 1; why.append(f"call: {cd.get('what') or 'weak demand'} ({cd.get('weak')} statements)")
    elif side == "mixed" and cd.get("strong") and cd.get("weak"):      # both kinds: no point, but said
        why.append(f"call mixed: {cd.get('what') or 'demand over supply'}, but {cd.get('weak_what') or 'weak demand'} too "
                   f"({cd.get('strong')} strong, {cd.get('weak')} weak statements)")
    pt = r.get("pt") or {}
    if (pt.get("cuts") or 0) >= PT_CUTS and not pt.get("raises"):
        pts -= 2; why.append(f"analysts: {pt['cuts']} target cuts, no raise")
    mv = r.get("move") if r.get("move_after") else None
    if mv is not None:
        p = 2 if mv >= 5 else 1 if mv >= 2 else -2 if mv <= -5 else -1 if mv <= -2 else 0
        pts += p; why.append(f"{mv:+.1f}% {'on the day' if r.get('move_kind') == 'close' else r.get('move_kind') or ''}".strip())
    if not why:
        return None, None, None
    return next(n for lim, n in READS if pts >= lim), pts, ", ".join(why)


# ───────── the build ─────────
def use_release(r, rel):
    """read a release's text (the SEC filing, or the same release on the newswire) into the row"""
    r.pop("rel_src", None)
    r.update(rel_url=rel["url"], rel_filed=rel["filed"], reported=True, est_frozen=True, gv=GV)
    rv = rev_from(rel["text"], r.get("rev_est"), r.get("rev_yago"))
    if rv:
        r["rev_act"], r["rev_src"] = rv, "press release"
    elif r.get("rev_yago") and r.get("rev_src") != "Yahoo":
        gr = rev_growth_from(rel["text"])
        if gr is not None:
            r["rev_act"], r["rev_src"] = r["rev_yago"] * (1 + gr / 100), f"press release (≈ from its {gr:g}% growth)"
    ep = eps_from(rel["text"], r.get("eps_est"))
    if ep is not None:
        r["rel_eps"] = ep
    if r.get("eps_src") != "Yahoo" and r.get("rel_eps") is not None:
        r["eps_act"], r["eps_src"] = r["rel_eps"], "press release"
    r["guide"] = guidance(rel["text"], r.get("nq"), r.get("fy"))
    r["eps_oneoff"] = bool(re.search(r"one-time (?:income[- ])?tax benefit|valuation allowance|one-time gain|non-recurring gain|"
                                     r"gain on (?:the )?sale of", rel["text"][:20000], re.I))
    r["headline"] = rel["text"][:400]


# ───────── out, no SEC filing yet: the newswire release, else the news feed's own figures ─────────
# (the user, Nov 12 2026: "yes do that"; NBIS and HBM file their 6-K hours after the release, and the reads are wanted by the
# open). By code, no Claude: Alpaca's news API (Benzinga and the wires it carries), the keys the code grader already uses.
WIRES = ("globenewswire.com", "businesswire.com", "prnewswire.com", "newsfilecorp.com", "accesswire.com")
HL_NUM = r"\$?\(?(-?\d[\d,]*(?:\.\d+)?)\)?\s?(K|M|B|T)?"
HL_UNIT = {"K": 1e3, "M": 1e6, "B": 1e9, "T": 1e12, None: 1.0, "": 1.0}
HL_EPS = re.compile(r"\b(?:Adj\.?\s+|GAAP\s+)?EPS\s+(\$?\(?-?\d[\d,]*(?:\.\d+)?\)?)\s+(?:Beats?|Miss(?:es)?|In-?Line|Meets?|Tops?|vs\.?)", re.I)
HL_REV = re.compile(r"\b(?:Sales|Revenue)\s+" + HL_NUM + r"\s+(?:Beats?|Miss(?:es)?|In-?Line|Meets?|Tops?|vs\.?)", re.I)
HL_GUIDE = re.compile(r"\b(Raises|Lifts|Boosts|Lowers|Cuts|Reduces|Affirms|Reaffirms|Maintains|Narrows|Sees|Issues|Expects)\s+"
                      r"(FY\s?\d{2,4}|Q[1-4](?:\s?FY\d{2,4})?|Full[- ]Year(?:\s\d{4})?)\s+(?:Adj\.?\s+)?(Sales|Revenue)\s+(?:Guidance|Outlook)?\s*"
                      r"(?:from\s+" + HL_NUM + r"(?:\s?-\s?" + HL_NUM + r")?\s+to\s+|of\s+)?" + HL_NUM + r"(?:\s?-\s?" + HL_NUM + r")?"
                      r"(?:\s+vs\.?\s+" + HL_NUM + r"\s+Est)?", re.I)


def hl_money(v, u):
    x = float(str(v).replace(",", "").replace("$", ""))
    return x * HL_UNIT.get((u or "").upper() or None, 1.0)


def hl_read(titles):
    """EPS, revenue and the revenue guide as the news feed's earnings headlines print them (Benzinga's fixed wording:
    'Q3 EPS $(0.13) Beats $(1.24) Estimate, Sales $1.050B Beat $907.172M Estimate'; 'Affirms FY2026 Sales Guidance of
    $3.000B-$3.400B vs $3.372B Est'; 'Raises FY2026 Sales Guidance from $700.000M-$720.000M to $820.000M-$840.000M vs
    $743.050M Est') -> {eps, rev, guide}; only what is printed, nothing guessed"""
    out = {}
    for t in titles:
        m = HL_EPS.search(t)
        if m and "eps" not in out:
            raw = m.group(1)
            v = float(re.sub(r"[$(),]", "", raw))
            out["eps"] = -abs(v) if "(" in raw else v
        m = HL_REV.search(t)
        if m and "rev" not in out:
            out["rev"] = hl_money(m.group(1), m.group(2))
        m = HL_GUIDE.search(t)
        if m and "guide" not in out:
            verb, per = m.group(1).lower(), m.group(2).upper()
            lo = hl_money(m.group(8), m.group(9))
            hi = hl_money(m.group(10), m.group(11) or m.group(9)) if m.group(10) else lo
            if not m.group(9) and m.group(11):           # '$3.000-$3.400B': the unit printed once, at the end
                lo = hl_money(m.group(8), m.group(11))
            d = {"raises": "raised", "lifts": "raised", "boosts": "raised", "lowers": "lowered", "cuts": "lowered", "reduces": "lowered",
                 "affirms": "reaffirmed", "reaffirms": "reaffirmed", "maintains": "reaffirmed"}.get(verb, "given")
            g = {"dir": d, "kind": "q" if per.startswith("Q") else "fy", "lo": lo, "hi": hi, "mid": (lo + hi) / 2, "text": t[:200], "said": t[:200]}
            if m.group(4) and m.group(6):
                g["prior_mid"] = (hl_money(m.group(4), m.group(5) or m.group(7)) + hl_money(m.group(6), m.group(7))) / 2
            if m.group(12):
                est = hl_money(m.group(12), m.group(13))
                g["vs_street"] = round(100 * (g["mid"] / est - 1), 1) if est else None
            out["guide"] = g
    return out


def feed(syms, t_from, t_to):
    """{SYM: [articles]} from Alpaca's news API, oldest first; {} without the keys (as radar/codegrade.py headlines)"""
    key, sec = os.environ.get("ALPACA_KEY_ID"), os.environ.get("ALPACA_SECRET")
    if not (key and sec) or not syms:
        return {}
    hdr = {"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": sec}
    z = lambda t: t.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out, syms = {}, sorted(set(syms))
    for i in range(0, len(syms), 100):
        chunk, tok = set(syms[i:i + 100]), None
        for _ in range(20):
            q = {"symbols": ",".join(sorted(chunk)), "start": z(t_from), "end": z(t_to), "limit": 50, "sort": "asc"}
            if tok:
                q["page_token"] = tok
            rq = urllib.request.Request("https://data.alpaca.markets/v1beta1/news?" + urllib.parse.urlencode(q), headers=hdr)
            with urllib.request.urlopen(rq, timeout=30) as resp:
                d = json.load(resp)
            for n in d.get("news", []):
                for x in set(n.get("symbols") or []) & chunk:
                    out.setdefault(x, []).append(n)
            tok = d.get("next_page_token")
            if not tok:
                break
    return out


def wire_text(url):
    raw = http(url, UA).decode("utf-8", "replace")
    txt = re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(script|style).*?</\1>", " ", raw))
    return re.sub(r"\s+", " ", html.unescape(txt)).strip()


RESULTS_HL = re.compile(r"\b(results|quarter|earnings)\b", re.I)


def late_reports(rows, syms, now, errors):
    """reports that are out (the report time passed, today's or last evening's) with no SEC filing read: 1. the release on a
    newswire the news feed links to, read like the filing; 2. else the EPS / revenue / guide the feed's earnings headlines
    print. The SEC filing, when it arrives, replaces either (use_release)"""
    cut = (now - datetime.timedelta(days=2)).date().isoformat()
    late = [s for s in syms if not rows[s].get("rel_url") and now.isoformat() >= rows[s]["report_at"] and rows[s]["date"] >= cut]
    if not late:
        return
    try:
        arts = feed(late, now - datetime.timedelta(days=3), now)
    except Exception as e:
        errors.append(f"news feed: {e!r}"[:160]); return
    n_w = n_h = 0
    for sym in late:
        r = rows[sym]
        A = [n for n in arts.get(sym, []) if str(n.get("created_at") or "")[:10] >= back(datetime.date.fromisoformat(r["date"])).isoformat()
             and len(n.get("symbols") or []) <= 3]
        w = next((n for n in A if any(h in (n.get("url") or "") for h in WIRES) and RESULTS_HL.search(n.get("headline") or "")), None)
        if w:
            try:
                txt = wire_text(w["url"])
                if len(txt) > 1500:
                    t = datetime.datetime.fromisoformat(str(w["created_at"]).replace("Z", "+00:00")).astimezone(NY)
                    use_release(r, {"url": w["url"], "filed": t.isoformat(timespec="minutes"), "text": txt})
                    r["rel_src"] = "newswire"
                    n_w += 1
                    continue
            except Exception as e:
                if "403" not in repr(e):               # the wires refuse a script more often than not (GlobeNewswire, Nov 12 2026: 403):
                    errors.append(f"wire {sym}: {e!r}"[:160])     # then the feed's headlines below; no error for that
        h = hl_read([n.get("headline") or "" for n in A])
        if not h:
            continue
        if h.get("rev") and r.get("rev_src") != "Yahoo":
            r["rev_act"], r["rev_src"] = h["rev"], "news headline"
        if h.get("eps") is not None:
            r["rel_eps"] = h["eps"]
            if r.get("eps_src") != "Yahoo":
                r["eps_act"], r["eps_src"] = h["eps"], "news headline"
        if h.get("guide"):
            g = h["guide"]
            ref = r.get("nq") if g["kind"] == "q" else r.get("fy")
            if ref and ref.get("rev_yago"):
                g["growth"] = pct(g["mid"], ref["rev_yago"])
            if ref:
                g["period_end"] = ref.get("end")
            r["guide"] = g
        r.update(reported=True, est_frozen=True, rel_src="news headlines")
        n_h += 1
    print("late reports:", len(late), "| read from the newswire", n_w, "| from the feed's headlines", n_h)


NEWS = {}


def main():
    stocks_p, prev_p, out_p = sys.argv[1], sys.argv[2], sys.argv[3]
    global NEWS
    NEWS = {}
    if len(sys.argv) > 4:                    # today's pre-market news (radar-data pmnews.json), for reports out without a filing
        try:
            pn = json.load(open(sys.argv[4]))
            if pn.get("day") == datetime.datetime.now(NY).date().isoformat():
                NEWS = pn.get("news") or {}
        except Exception:
            NEWS = {}
    now = datetime.datetime.now(NY)
    today = now.date().isoformat()
    days = week_days(now)
    t0, p1, p2, p3, p4 = reaction_days(now)
    extra = sorted({p1, p2, p3, p4} - set(days))    # last week's days the reaction views need (on a Monday to Thursday)
    S = {s["symbol"]: s for s in json.load(open(stocks_p))}
    prev = {}
    if prev_p and os.path.exists(prev_p):
        try:
            pj = json.load(open(prev_p))
            if pj.get("days") == days:
                prev = {r["sym"]: r for r in pj.get("rows", [])}
        except Exception:
            prev = {}
    errors = []

    # 1. the week's calendar, your rules
    cal, miss = {}, 0
    for d in extra + days:
        if miss >= 2:                                # two days in a row without an answer: Nasdaq is closed to this job, the
            errors.append(f"nasdaq {d}: not asked (no answer for the two days before)")   # other days are not waited for
            continue                                 # (Dec 2026: 75 seconds a day, 11 minutes of every run)
        try:
            for x in nasdaq(d):
                sym = (x.get("symbol") or "").upper()
                if sym:
                    cal[sym] = (d, x)
            miss = 0
        except Exception as e:
            errors.append(f"nasdaq {d}: {e!r}"[:200]); miss += 1
        time.sleep(0.4)
    # Nasdaq refused (Nov 9-11 2026: HTTP 403 for every day, the week's tables went blank after Monday): Yahoo's
    # earnings date of every stock that passes your rules stands in for the days Nasdaq didn't give (the user, Nov 11
    # 2026: "fix it"). Yahoo has no fiscal quarter and no time-of-day flag: the quarter comes from its estimates
    # (yahoo_fq below), before / after the open from its report time as before
    failed = [e.split(":")[0].split()[-1] for e in errors if e.startswith("nasdaq ")]
    y = None
    if failed:
        try:
            y = Y()
            ysym = {k.replace(".", "-").replace("/", "-"): k for k in S}
            n_c = 0
            for d in failed:                         # Yahoo's calendar of that day first (Dec 22 2026)
                try:
                    for tk, when in yahoo_calendar(y, d).items():
                        sym = ysym.get(tk)
                        if sym and sym not in cal:
                            cal[sym] = (d, {"name": S[sym].get("name"), "yahoo": True, "ytime": when}); n_c += 1
                except Exception as e:
                    errors.append(f"yahoo calendar {d}: {e!r}"[:200])
                time.sleep(0.3)
            print(f"Nasdaq's calendar failed for {len(failed)} day(s): {n_c} reports from Yahoo's calendar")
            errors.append(f"calendar from Yahoo's calendar for {len(failed)} day(s): {n_c} reports")
            want = [k for k, s in S.items() if passes(s) or k in prev]
            YQ = y.quotes([k.replace(".", "-") for k in want])
            n_y = 0
            for sym in want:
                q = YQ.get(sym.replace(".", "-")) or {}
                for key in ("earningsTimestamp", "earningsTimestampStart"):
                    ts = q.get(key)
                    d = datetime.datetime.fromtimestamp(ts, NY).date().isoformat() if ts else None
                    if d in failed and sym not in cal:
                        cal[sym] = (d, {"name": S[sym].get("name"), "yahoo": True}); n_y += 1
            print(f"Nasdaq's calendar failed for {len(failed)} day(s): {n_y} reports from Yahoo's dates ({len(want)} stocks asked)")
            errors.append(f"calendar from Yahoo for {len(failed)} day(s): {n_y} reports")
        except (Exception, SystemExit) as e:
            errors.append(f"yahoo calendar: {e!r}"[:200])
        for sym, r in prev.items():                  # and a name already on a failed day stays on it
            if sym not in cal and r.get("date") in failed and sym in S:
                cal[sym] = (r["date"], {"name": r.get("name"), "kept": True, "fiscalQuarterEnding": r.get("fq")})
    rows = {}
    for sym, (d, x) in cal.items():
        s = S.get(sym)
        if not s:
            continue
        if sym not in prev and not passes(s):
            continue
        r = dict(prev.get(sym) or {})
        if x.get("yahoo") or x.get("kept"):          # no Nasdaq row: what the file already had stays (quarter, Nasdaq's time and EPS)
            x = dict(x, fiscalQuarterEnding=x.get("fiscalQuarterEnding") or r.get("fq"),
                     time={"bmo": "time-pre-market", "amc": "time-after-hours"}.get(r.get("nasdaq_when")) or x.get("ytime"),
                     epsForecast=r.get("nasdaq_eps_est"), eps=r.get("nasdaq_eps"))
        r.update(sym=sym, name=s.get("name") or x.get("name"), date=d, fq=x.get("fiscalQuarterEnding"),
                 nasdaq_when={"time-pre-market": "bmo", "time-after-hours": "amc"}.get(x.get("time")),
                 nasdaq_eps_est=num(x.get("epsForecast")), nasdaq_eps=num(x.get("eps")), industry=s.get("industry"),
                 nasdaq_eps_yago=num(x.get("lastYearEPS")) if x.get("lastYearEPS") else (prev.get(sym) or {}).get("nasdaq_eps_yago"),
                 themes=s.get("themes") or "", mcap_b=s.get("mcap_b"), adr=s.get("adr_20"), dvol_20_m=s.get("dvol_20_m"),
                 avg_vol_20=s.get("avg_vol_20"), close=s.get("price"), sma200=s.get("sma200"), ema50=s.get("ema50"),
                 low_52w=s.get("low_52w"), high_52w=s.get("high_52w"))
        rows[sym] = r
    for sym, r in prev.items():                      # a date that moved out of the week drops the row
        if sym not in rows and r.get("reported"):
            rows[sym] = r                            # but a report already in stays for the week
    capped = 0
    if len(rows) > MAX_ROWS:                         # looser rules: the most liquid newcomers, the ones already in stay
        new = sorted((s_ for s_ in rows if s_ not in prev), key=lambda s_: -((S.get(s_) or {}).get("dvol_20_m") or 0))
        drop = new[max(0, MAX_ROWS - (len(rows) - len(new))):]
        for s_ in drop:
            del rows[s_]
        capped = len(drop)
        print(f"capped: {capped} newcomers left out (more than {MAX_ROWS} reports pass your rules)")
    syms = sorted(rows)
    print(len(cal), "on the calendar,", len(syms), "pass your rules")

    y = y or Y()
    # 2. quotes: report time, prices
    try:
        Q = y.quotes([s.replace(".", "-") for s in syms])
    except Exception as e:
        Q = {}; errors.append(f"yahoo quotes: {e!r}"[:200])
    for sym in syms:
        r, q = rows[sym], Q.get(sym.replace(".", "-")) or {}
        ts = q.get("earningsTimestamp")
        if ts:
            t = datetime.datetime.fromtimestamp(ts, NY)
            if t.date().isoformat() == r["date"] and not (t.hour == 0 and t.minute == 0):
                r["when"] = "bmo" if t.hour < 12 else "amc" if t.hour >= 15 else "dmh"
                r["time"] = t.strftime("%H:%M")
        r["when"] = r.get("nasdaq_when") or r.get("when") or "tns"
        # the report's moment: before the open = that morning; after the close = that evening
        r["report_at"] = r["date"] + ("T07:00" if r["when"] == "bmo" else "T16:00" if r["when"] == "amc" else "T12:00")
        st = q.get("marketState") or ""
        reg, prv = q.get("regularMarketPrice"), q.get("regularMarketPreviousClose")
        pre, post = q.get("preMarketPrice"), q.get("postMarketPrice")
        pre_t, post_t = q.get("preMarketTime") or 0, q.get("postMarketTime") or 0
        reg_t = q.get("regularMarketTime") or 0
        px = kind = ref = None
        if st == "PRE" or (st in ("PREPRE", "CLOSED") and pre and pre_t > reg_t and now.hour < 10):
            px, kind, ref = pre, "pre-market", reg
        elif st == "REGULAR":
            px, kind, ref = reg, "live", prv
        elif post and post_t > reg_t:
            px, kind, ref = post, "after hours", reg
        else:
            px, kind, ref = reg, "close", prv
        if px:
            r.update(px=round(px, 4), px_kind=kind, px_time=datetime.datetime.fromtimestamp(
                {"pre-market": pre_t, "after hours": post_t}.get(kind, reg_t) or reg_t, NY).strftime("%H:%M"),
                move=pct(px, ref) if ref else None)
            r["vs200"] = pct(px, r["sma200"]) if r.get("sma200") else None
            r["vs50"] = pct(px, r["ema50"]) if r.get("ema50") else None
            r["over_low52"] = pct(px, r["low_52w"]) if r.get("low_52w") else None
        react_of(r, kind, px, reg, prv, now, today)
        r["move_kind"] = kind

    # 3. the 20-day high, the estimates (frozen at the report), EPS actual
    def per(sym):
        r = rows[sym]
        ysym = sym.replace(".", "-")
        try:
            if r.get("high20_day") != today:
                r["high20"], r["high20_day"] = y.high20(ysym, today), today
        except Exception as e:
            errors.append(f"bars {sym}: {e!r}"[:160])
        if r.get("px") and r.get("high20"):
            r["vs20h"] = pct(r["px"], r["high20"])
        # a reaction day that is over without its close-to-close move saved (a run missed, last week's rows after the Sunday
        # rebuild, a move saved before this rule): from the daily closes, once
        rday = reaction_day(r)
        if r.get("when") in ("bmo", "amc") and rday < today and now.isoformat() >= r["report_at"] and not (r.get("react_kind") == "close" and r.get("react_for") == rday):
            try:
                cl = y.closes(ysym)
                days_ = sorted(d for d in cl if d < rday)
                if rday in cl and days_:
                    r["react_move"], r["react_kind"], r["react_for"] = pct(cl[rday], cl[days_[-1]]), "close", rday
            except Exception as e:
                errors.append(f"reaction {sym}: {e!r}"[:160])
        try:
            hist, trend, chart = y.summary(ysym, chart=True)
        except Exception as e:
            errors.append(f"summary {sym}: {e!r}"[:160]); return
        t0 = trend.get("0q") or {}
        if not r.get("fq"):                          # a report from Yahoo's calendar: the quarter from Yahoo's estimates
            r["fq"] = yahoo_fq(t0.get("end"), r["date"])
        qe = q_end(r.get("fq"))
        if not r.get("est_frozen"):
            if qe and near(ym(t0.get("end")), qe):           # Yahoo still on the quarter being reported
                r.update(eps_est=t0.get("eps"), eps_yago=t0.get("eps_yago"), rev_est=t0.get("rev"), rev_yago=t0.get("rev_yago"),
                         nq=trend.get("+1q"), fy=trend.get("0y"), est_from="before the report")
            elif qe:                                     # already moved on: the report is out, estimates from history
                h = pick(hist, qe) or {}
                r.update(eps_est=h.get("est") or r.get("nasdaq_eps_est"), nq=t0, fy=trend.get("0y"),
                         est_from="after the report (Yahoo had moved on)")
                yago = (qe[0] - 1, qe[1])
                hy = pick(hist, yago)
                r["eps_yago"] = hy.get("act") if hy else r.get("eps_yago")
                if r.get("rev_yago") is None:
                    try:
                        r["rev_yago"] = pick(y.revenue_ts(ysym), yago)
                    except Exception:
                        pass
        h = pick(hist, qe)
        if h and h.get("est") is not None and (r.get("eps_est_src") or "").startswith("Nasdaq"):
            r["eps_est"] = h["est"]; r.pop("eps_est_src", None)     # undo the old swap: Yahoo's estimate back
        # last quarter (q/q): Yahoo's EPS (the same basis as the actual) and revenue, and last quarter's own y/y
        pq = qshift(qe, -1) if qe else None
        hp = pick(hist, pq) if pq else None
        if hp and hp.get("act") is not None:
            r["eps_prev"] = hp["act"]
        if pq and r.get("rev_prev") is None:
            try:
                ts = y.revenue_ts(ysym)
                r["rev_prev"], r["rev_prev_yago"] = pick(ts, pq), pick(ts, qshift(qe, -5))
            except Exception as e:
                errors.append(f"revenue history {sym}: {e!r}"[:160])
        if h and h.get("act") is not None and now.isoformat() >= r["report_at"]:
            r["eps_act"], r["eps_src"] = h["act"], "Yahoo"
            if h.get("est") is not None and r.get("eps_est") is None:
                r["eps_est"] = h["est"]
        elif r.get("rel_eps") is not None:
            r["eps_act"], r["eps_src"] = r["rel_eps"], "press release"
        elif r.get("nasdaq_eps") is not None and now.isoformat() >= r["report_at"]:
            r["eps_act"], r["eps_src"] = r["nasdaq_eps"], "Nasdaq"
        if (r.get("reported") or r.get("eps_act") is not None) and r.get("rev_act") is None and qe:
            try:
                rv = pick(y.revenue_ts(ysym), qe)
                if rv:
                    r["rev_act"], r["rev_src"] = rv, "Yahoo"
            except Exception:
                pass
            # not in the timeseries yet: Yahoo's earnings chart, only when its quarter before the newest is last quarter's
            # revenue we already have (so its newest is this report's quarter). The user, Nov 12 2026, AVEX (no SEC results
            # filing, the timeseries still at June): "it could have compared last q at least" -> $189.7M, q/q -6.0%
            rp, vals = r.get("rev_prev"), [v for _, v in chart if v]
            if r.get("rev_act") is None and rp and len(vals) >= 2 and abs(vals[-2] / rp - 1) < 0.005 and abs(vals[-1] / rp - 1) >= 0.0005:
                r["rev_act"], r["rev_src"] = vals[-1], "Yahoo (earnings chart)"
    with cf.ThreadPoolExecutor(6) as ex:
        list(ex.map(per, syms))

    # 4. the press release (results out?)
    sec = SEC()
    for sym in syms:
        r = rows[sym]
        if now.isoformat() < r["report_at"][:10] + "T00:00" or (r.get("rel_url") and r.get("gv") == GV):
            continue
        since = (datetime.date.fromisoformat(r["date"]) - datetime.timedelta(days=1)).isoformat()
        try:
            rel = sec.release(sym, since)
        except Exception as e:
            errors.append(f"sec {sym}: {e!r}"[:160]); rel = None
        time.sleep(0.15)
        if not rel:
            continue
        use_release(r, rel)
    try:
        late_reports(rows, syms, now, errors)
    except Exception as e:
        errors.append(f"late reports: {e!r}"[:160])
    # 4b. out, but no SEC filing yet (the user, Nov 12 2026, NBIS: the release was out at 7:13 AM, the tab still said "reports
    # Thu" after 9:00: a foreign company files its 6-K hours after the release): the pre-market news headline (pmnews.json,
    # the code grader's feed) stands in until the filing is read
    for sym in syms:
        r = rows[sym]
        hd = (NEWS.get(sym) or {}).get("headline") if not r.get("rel_url") and now.isoformat() >= r["report_at"] else None
        if hd and hd.get("title") and str(hd.get("ts") or "")[:10] >= r["date"]:
            r["out_headline"] = {k: hd.get(k) for k in ("title", "at", "source", "url", "kind")}
            # its guidance (AVEX Nov 12 2026), kept until the SEC release is read (the release's own reading replaces it)
            if not r.get("guide") or (r.get("guide") or {}).get("src") == "headline":
                hg = headline_guide(hd["title"], r.get("nq"), r.get("fy"), " ".join(x for x in (hd.get("source"), hd.get("at")) if x))
                if hg:
                    r["guide"] = hg
        else:
            r.pop("out_headline", None)
        # a release read without any guidance in it (NBIS Nov 12 2026: the 6-K read at 9:22 AM had none; the headline "Nebius
        # Group Affirms FY2026 Sales Guidance of $3.000B-$3.400B vs $3.372B Est" had it): the headline's guidance stands in
        hd2 = (NEWS.get(sym) or {}).get("headline") if r.get("rel_url") and now.isoformat() >= r["report_at"] else None
        if hd2 and hd2.get("title") and str(hd2.get("ts") or "")[:10] >= r["date"] and \
                (not r.get("guide") or r["guide"].get("dir") in (None, "none") or r["guide"].get("src") == "headline"):
            hg = headline_guide(hd2["title"], r.get("nq"), r.get("fy"), " ".join(x for x in (hd2.get("source"), hd2.get("at")) if x))
            if hg:
                r["guide"] = hg
    for sym in syms:
        r = rows[sym]
        # Yahoo's estimate stays paired with Yahoo's actual (the same adjusted basis). The old swap to Nasdaq's estimate
        # when the two were 3x apart (MPC Nov 3 2026: Yahoo 26.00 vs Nasdaq 3.01; MPC reported 26.93: Yahoo was right)
        # set Nasdaq's estimate against Yahoo's actual: FRSH +1000%, PCOR +264%, LIFE +390% (Nov 2026).
        if r.get("eps_act") is not None and now.isoformat() >= r["report_at"]:
            r["reported"], r["est_frozen"] = True, True
        est = r.get("eps_est")
        if r.get("eps_src") == "Nasdaq" and r.get("nasdaq_eps_est") is not None:
            est = r["eps_est"] = r["nasdaq_eps_est"]            # Nasdaq's actual vs Nasdaq's estimate (LQDA / TNGX Nov 2026)
            r["eps_est_src"] = "Nasdaq (with Nasdaq's actual)"
        r["eps_surprise"] = (round((r["eps_act"] - est) / abs(est) * 100, 1)
                             if r.get("eps_act") is not None and est not in (None, 0) else None)
        if r["eps_surprise"] is not None and r["eps_act"] and (abs(r["eps_est"]) > 3 * abs(r["eps_act"]) or abs(r["eps_act"]) > 3 * abs(r["eps_est"])) \
                and abs(r["eps_act"] - r["eps_est"]) > 0.5:
            r["eps_surprise"], r["eps_est_odd"] = None, True      # 3x+ apart: a bad estimate or a one-off, no surprise scored (MPC)
        if r.get("eps_yago") is None and r.get("nasdaq_eps_yago") is not None:
            r["eps_yago"] = r["nasdaq_eps_yago"]
        r["eps_growth"] = pct(r.get("eps_act"), r.get("eps_yago")) if r.get("eps_act") is not None else None
        if r["eps_growth"] is not None and abs(r["eps_yago"]) < 0.05:
            r["eps_growth"], r["eps_nm"] = None, True        # a year-ago EPS under 5 cents: % is meaningless (AEHR 0.01 -> 0.28)
        elif r["eps_growth"] is not None and r.get("eps_oneoff") and r["eps_yago"] > 0 and r["eps_yago"] > 2.5 * abs(r["eps_act"]):
            r["eps_growth"], r["eps_nm"] = None, "one-off"    # last year's quarter had a one-time gain (DUOL: -80.6% on a tax benefit)
        r["eps_qoq"] = pct(r.get("eps_act"), r.get("eps_prev")) if r.get("eps_src") in ("Yahoo", "press release") else None
        if r["eps_qoq"] is not None and abs(r["eps_prev"]) < 0.05:
            r["eps_qoq"] = None
        r["rev_qoq"] = pct(r.get("rev_act"), r.get("rev_prev"))
        r["rev_prev_growth"] = pct(r.get("rev_prev"), r.get("rev_prev_yago"))   # last quarter's y/y: speeding up or slowing
        r["eps_turn"] = bool(r.get("eps_act") is not None and r.get("eps_yago") is not None and r["eps_yago"] <= 0 < r["eps_act"])
        r["rev_surprise"] = pct(r.get("rev_act"), r.get("rev_est"))
        r["rev_growth"] = pct(r.get("rev_act"), r.get("rev_yago"))
        rr = dict(r, move=r.get("react_move"), move_after=r.get("react_move") is not None, move_kind=r.get("react_kind"))
        r["read"], r["points"], r["why"] = score(rr) if r.get("reported") else (None, None, None)
        if r.get("why") and r.get("rel_src"):
            r["why"] += f" · from the {r['rel_src']}, no SEC filing yet"

    out = {"built_at": now.isoformat(timespec="seconds"), "days": days, "today": today, "rules": RULES, "capped": capped,
           "react": {"t0": t0, "p1": p1, "p2": p2, "p3": p3, "p4": p4}, "extra_days": extra,
           "n_calendar": len(cal), "rows": [rows[s] for s in syms], "errors": errors[:40]}
    json.dump(out, open(out_p, "w"), separators=(",", ":"), default=str)
    print(len(syms), "rows,", sum(1 for s in syms if rows[s].get("reported")), "reported,", len(errors), "errors")


if __name__ == "__main__":
    main()
