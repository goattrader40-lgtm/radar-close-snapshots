"""DOWNTREND: the mirror of the Watchlist's TREND list, for shorts (the user, Dec 31 2026: "i have wl for trend, i need exact
same for downtrend.mirror of that", "then we will have buy points of those stocks as a short, and short sell alerts").

The mirror is made on the chart, not by writing every rule again: each stock's daily bars are turned upside down (a price p
becomes K / p, so the day's high becomes its low) and the SAME code reads them: scanner/run.py step() with its 1-EP/GAP,
1-UPDAY, 2-POOL and GOB, and the MSF engine's patterns and buy points (scanner/msf.py). So:
  1-EP/GAP -> GAP DOWN     1-UPDAY -> DOWN DAY     2-POOL -> 50 EMA LOST / DOWN MOMENTUM     GOB -> GAP DOWN OUT OF A BASE
  a base breakout -> a base breakdown: the buy point (over the base's highs) -> the SHORT POINT (under the base's lows)
A percent up is the same distance on the chart as a smaller percent down: +4% = -3.8%, +5% = -4.8%, +25% = -20%,
+50% = -33%, "30%+ over the 52-week low" = "23%+ under the 52-week high". The user's own saved 1-UPDAY numbers
(setups/picks.json upday_rule) are mirrored the same way.

NOT mirrored: price, $ and share volume, market cap (read on the real chart), and the EMAs / the 200 SMA (the real ones, so
a close "over the 50 EMA" is the one you see). ADR is the same number on both charts (high / low).
The lists hold no state: every run replays the last DAYS sessions, so a run by hand gives the same list.

Each stacked-down row also carries tomorrow's SHORT points (row "pl", plays_of; the user, Jan 1 2027: "i want those ema boucne
fails only for ep/gob (mirror ones)", "everything else is mirro of ep buys sell side.. and resistance zones,and
brekaoutmirros", "plus chart patterns", "Build all of it"), made by the buy side's own code on the upside-down chart:
  only the mirrored EP / GOB names:  e10, e21, gr = the EP pullbacks (launch.py write_ep_pullback); e50 = the 21 EMA play on
                                     the 50 EMA (an addition: the buy side has no 50 EMA play)
  every name (and the two lists below): rz = a resistance zone overhead (the breakout retest's zone, launch.py follow; else a
                                     broken support, launch.py broken_support); bf = the BULL FLAG list (bullflag.py); ft /
                                     tri / w3 = flat top, lower flat zone, 3rd touch; pop = the pop out of the consolidation
Two more lists, for the whole short cycle (the user, Jan 1 2027: "My main thing is to have ep/gap mirror starts day where we catch
new downtrend days...and watch them after those and our short/sell points", "Add step 1 and 4"), sub-lists of SHORTS:
  START DAYS   START DAYS mirrored: the strong day down through the 21 EMA after an uptrend (launch.py newest_start), your saved
               START DAYS numbers mirrored too (picks.json start_rule); row "sd"; "sw" = what a start day tomorrow needs
  SETUPS       3-SETUPS mirrored (launch.py setups3): Triggered today, Ready, Setting up; row "s3"
radar/dnshort.py reads them on today's 1-minute chart. Prices in "pl" are the real ones.

Reads nothing but the bars and picks.json, writes setups/downtrend.json only: no other list, Launches or alert file changes.
The page (docs/index.html) shows the names whose Trend is stacked down (10 < 21 < 50 EMA, the 50 falling, under the 21).

Usage: python scanner/downtrend.py --bars BARS.json.gz --out setups/downtrend.json [--date YYYY-MM-DD]
"""
import argparse
import contextlib
import copy
import datetime
import io
import json
import os
import re
import sys
import tempfile
import types

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "radar"))
import epp  # noqa: E402
import bullflag  # noqa: E402
import launch  # noqa: E402
import msf  # noqa: E402
import run  # noqa: E402
import screens  # noqa: E402

DAYS = 120                       # sessions replayed (as GOB's first run)
SCALE = 1e6                      # the flipped chart's last price: large, so rounding on it never shows on the real price
SECTION = {"1-EP/GAP": "GAP DOWN", "1-UPDAY": "DOWN DAY", "2-POOL": "50 EMA LOST", run.GB: "GAP DOWN BASE", "START": "START DAYS"}
ORDER = ["2-POOL", "1-UPDAY", "1-EP/GAP", run.GB]     # as TREND: a name on an earlier list keeps that section
NAMES = {"High tight flag": "Low tight flag", "Cup with handle": "Upside-down cup with handle",
         "Cup (no handle)": "Upside-down cup", "Ascending triangle": "Descending triangle",
         "Qullamaggie breakout": "Tight range breakdown", "Base breakout": "Base breakdown", "Bull flag": "Bear flag",
         "Pennant": "Bear pennant", "Deep base breakout": "Deep base breakdown", "Tight flag": "Tight bear flag",
         "Bull flag (falling line)": "Bear flag (rising line)", "Bull pennant (falling line)": "Bear pennant (rising line)"}


def ema(x, n):
    return msf.ema(np.asarray(x, dtype=float), n)


class Down(screens.Stock):
    """one stock on its upside-down chart. self.o/h/l/c, ema21, ema50, sma200, low52 ... are the flipped ones, which is what
    run.py's rules read; R holds the real ones"""

    def __init__(self, sym, bars, bench, p, mcap, exchange=None):
        self.k = k = bars[-1][4] * SCALE
        super().__init__(sym, [[b[0], k / b[1], k / b[3], k / b[2], k / b[4], b[5]] for b in bars], bench, p, mcap, exchange)
        a = np.array([b[1:] for b in bars], dtype=float)
        self.R = R = dict(o=a[:, 0], h=a[:, 1], l=a[:, 2], c=a[:, 3])
        c = R["c"]
        R.update({f"e{n}": ema(c, n) for n in (5, 10, 21, 50)}, s200=msf.sma(c, 200))
        self.ema21, self.ema50, self.sma200 = k / R["e21"], k / R["e50"], k / R["s200"]
        for n, x in (("ema10", k / R["e10"]), ("ema21", self.ema21), ("ema50", self.ema50), ("sma200", self.sma200)):
            self.df[n] = x
        self.dv30 = c * self.avgv30 / 1e6
        self.dv20 = screens.roll_mean(c * self.v, 20) / 1e6

    def standard(self, i, S, ema50_test=True, low_price=False, adr=None, low52=None):
        """screens.Stock.standard with the price minimum read on the real price; the rest is that code"""
        rc = self.R["c"][i]
        lp = S.get("low_price_min_dollar_vol_20d_millions") if low_price else None
        if not (rc >= S["min_price"] or (lp and self.dv20[i] >= lp)):
            return False
        return super().standard(i, dict(S, min_price=0), ema50_test, False, adr, low52)


def trend_down(R, i):
    """radar/pipeline.py trend_at, mirrored; first match wins: Over 21 (over the 21 EMA), Rejected (back under the 21 after a
    close over it), Turn down (the 5 EMA crosses under the 10, that day), Down (10 < 21 < 50, the 10 and 21 falling),
    Resting (10 < 21 < 50, the 10 or 21 not falling); all but the first need 10 < 21 < 50 and the 50 under the day before's"""
    c, e5, e10, e21, e50 = R["c"], R["e5"], R["e10"], R["e21"], R["e50"]
    if i < 51 or np.isnan(e50[i - 1]):
        return None
    if c[i] > e21[i]:
        return "Over 21"
    if not (e10[i] < e21[i] < e50[i] and e50[i] < e50[i - 1]):
        return ""
    if c[i - 1] > e21[i - 1]:
        return "Rejected"
    if e5[i] < e10[i] and e5[i - 1] >= e10[i - 1]:
        return "Turn down"
    return "Down" if e10[i] < e10[i - 1] and e21[i] < e21[i - 1] else "Resting"


def trend_info(R):
    i = R["c"].size - 1
    st = trend_down(R, i)
    if st is None:
        return None, None, None
    d = 1
    while d < 250 and trend_down(R, i - d) == st:
        d += 1
    return st, d, [round(float(x), 4) for x in (R["e5"][i], R["e10"][i], R["e21"][i], R["e50"][i], R["e50"][i - 1], R["c"][i])]


def why_of(name, st, e):
    """the row's reason in the real chart's own numbers (run.py's is written on the flipped one)"""
    k = st.pos.get(e["added"])
    c, o = st.R["c"], st.R["o"]
    if k is None or k < 1:
        return ""
    chg, gap, rv = 100 * (c[k] / c[k - 1] - 1), 100 * (o[k] / c[k - 1] - 1), st.relvol[k]
    if name == "START":
        return f"{chg:+.1f}% on {rv:.1f}x, under its 21 EMA" + ("" if c[k] < st.R["e50"][k] else ", still over its 50 EMA")
    if name == "1-EP/GAP":
        return f"gap {gap:+.1f}%, closed {chg:+.1f}%, rel vol {rv:.1f}"
    if name == "1-UPDAY":
        return f"{chg:+.1f}%, rel vol {rv:.1f}"
    if name == run.GB:
        return f"gap {gap:+.1f}%, closed {chg:+.1f}% on {rv:.1f}x, under its 20-day base low {st.k / e['base_high']:.2f}"
    if e.get("section") == "Momentum":
        return "down momentum " + e["why"].replace("momentum ", "")
    return "first close back under the 50 EMA"


def row_of(name, sym, st, e, d, P):
    """run.py details() on the flipped chart, turned back to real prices"""
    x = run.details(sym, st, d, {q: v for q, v in e.items() if q in ("added",)}, P)
    i, R = st.pos[d], st.R
    back = lambda v: None if v is None else round(st.k / v, 2)          # noqa: E731
    f = lambda v, n=2: None if v is None or np.isnan(v) else round(float(v), n)     # noqa: E731
    sp = back(x["buy_point"])
    hi52, lo52 = float(R["h"][max(0, i - 251):i + 1].max()), float(R["l"][max(0, i - 251):i + 1].min())
    st_, td, tr = trend_info(R)
    pf = lambda n: f(100 * (R["c"][i] / R["c"][i - n] - 1), 0) if i >= n else None     # noqa: E731
    sec = "DOWN MOMENTUM" if name == "2-POOL" and e.get("section") == "Momentum" else SECTION[name]
    return dict(symbol=sym, tv=x["tv"], grade=x["grade"], entries={q: back(v) for q, v in (x["entries"] or {}).items()}, close=f(R["c"][i]), chg_pct=f(100 * (R["c"][i] / R["c"][i - 1] - 1), 1),
                pattern=NAMES.get(x["pattern"], x["pattern"]), short_point=sp,
                to_short_point_pct=None if sp is None else f(100 * (sp / R["c"][i] - 1), 1),
                base_bars=x["base_bars"], adr_pct=x["adr_pct"], rel_vol=x["rel_vol"], dollar_vol_30d_m=x["dollar_vol_30d_m"],
                perf_1m_pct=pf(21), perf_3m_pct=pf(63), perf_6m_pct=pf(126),
                off_52w_high_pct=f(100 * (1 - R["c"][i] / hi52), 1), high_52w=f(hi52), low_52w=f(lo52),
                ema21=f(R["e21"][i]), ema50=f(R["e50"][i]), sma200=f(R["s200"][i]),
                trend=st_, trend_days=td, tr=tr, added=e["added"], section=sec, why=why_of(name, st, e))


def build(D, cfg):
    """run.py build() on the upside-down charts (SPY too: the relative strength inside the MSF score)"""
    P = dict(msf.DEFAULTS, **{k: v for k, v in cfg["msf"].items() if not k.startswith("_")})
    P.update(minPrice=0.0, minDolVol=0.0)        # read on the real chart (Down.standard), not on the flipped price
    p = msf.params(base=P)
    bench = {b[0]: 1e6 / b[4] for b in D["bars"]["SPY"]}
    screens.REL_VOL_DAYS = int(cfg["screeners"].get("rel_vol_days", 20))
    S, out = cfg["standard"], {}
    for sym, bars in D["bars"].items():
        mc = D["market_cap"].get(sym, 0)
        if sym == "SPY" or not screens.mcap_ok(S, sym, mc) or len(bars) < 60 or min(b[3] for b in bars) <= 0:
            continue
        out[sym] = Down(sym, bars, bench, p, mc, D.get("exchange", {}).get(sym))
    return out, P


def lists_at(stocks, cfg, cal, last):
    """the four mirrored lists at the close of `last`: run.py step() over the last DAYS sessions"""
    cfg = copy.deepcopy(cfg)
    cfg["lists"]["setups_need_above_sma200"] = False                # no 3-SETUPS here
    state = dict(lists={n: {} for n in run.LISTS}, asof=None, pool_refresh=None, log=[])
    for d in [x for x in cal if x <= last][-DAYS:]:
        run.step(state, d, stocks, cfg, cal, state["log"])
    return dict({n: state["lists"][n] for n in ORDER if n != run.GB}, **{run.GB: state.get("gap_base") or {}}), state["log"]


def day_of(st, k):
    """how a gap-down day ended, for the EP/GAP DOWN tags and boxes (run.py ep_day, mirrored, in the real prices): FADED = closed over its
    open, or in the top half of its range; the lowest close and the lowest low of the 21 sessions before it; its 200 SMA that day"""
    o, h, lo, c = (float(st.R[x][k]) for x in "ohlc")
    a, s2 = max(0, k - 21), float(st.R["s200"][k])
    pos = (c - lo) / (h - lo) if h > lo else 0.0
    return dict(open=round(o, 2), close=round(c, 2), high=round(h, 2), low=round(lo, 2), range_pos=round(pos, 2), close_low_21=round(float(st.R["c"][a:k].min()), 2),
                low_21=round(float(st.R["l"][a:k].min()), 2), sma200=None if np.isnan(s2) else round(s2, 2), faded=bool(c > o or pos > 0.5), over_21d=bool(c >= st.R["c"][a:k].min()))


def nums_of(st, k):
    """a day's own numbers, for the columns and the boxes of START DAYS DOWN and DOWN DAY: its move, gap, volume, close, the close against the
    lowest close of the 21 sessions before it and the 200 SMA, how far under the 52-week high, how many sessions' lowest close, its ADR"""
    c, o, h52, s2 = st.R["c"], st.R["o"], float(st.R["h"][max(0, k - 251):k + 1].max()), float(st.R["s200"][k])
    pc = lambda a, b, n=1: None if not b or np.isnan(b) else round(float(100 * (a / b - 1)), n)       # noqa: E731
    return dict(chg=pc(c[k], c[k - 1]), gap=pc(o[k], c[k - 1]), rv=round(float(st.relvol[k]), 1), close=round(float(c[k]), 2), vs_lc21=pc(c[k], c[max(0, k - 21):k].min()),
                vs200=pc(c[k], s2, 0), under_h52=round(float(100 * (1 - c[k] / h52)), 1), lc_days=st.hc_days(k), adr=round(float(st.adr[k]), 1))


def lists_of(st, L, sym):
    """row["on"]: every mirrored list the stock is on, each with its OWN day and reason (the user, Jan 2 2027: "its not really mirror of ep/gap
    one.. it has to show its added dates and etc..it has to be mirror. ep/gap wl+start day")"""
    on = {}
    for n, key in (("1-EP/GAP", "EP"), (run.GB, "GOB"), ("1-UPDAY", "DAY"), ("2-POOL", "POOL")):
        e = L[n].get(sym)
        if not e:
            continue
        x, k = dict(added=e["added"], why=why_of(n, st, e)), st.pos.get(e["added"])
        if key in ("EP", "GOB") and k:
            x["day"] = day_of(st, k)
        elif key == "DAY" and k:
            x.update(nums_of(st, k))
        elif key == "POOL":
            x["section"] = "DOWN MOMENTUM" if e.get("section") == "Momentum" else "50 EMA LOST"
        on[key] = x
    full = dict(on)                                      # what the alerts go by: a row hidden on one list keeps its shorts
    if "EP" in on:                                       # as the buy side: a stock on 1-EP/GAP is not shown on 1-UPDAY or GOB (run.py write_outputs)
        on.pop("DAY", None)
        on.pop("GOB", None)
    if "GOB" in on and st.adr[-1] < launch.adr_lim(st, "gob_min_adr"):       # GOB shows a stock only while its ADR is 4%+ (a $1T+ company 3.5%+)
        on.pop("GOB")
    return on, full


LIST_NAME = {"GAP DOWN": "EP/GAP DOWN", "50 EMA LOST": "POOL DOWN"}      # a SETUPS name's source, by the short lists' names


def supports_of(a):
    """the Resistance column mirrored: the levels underneath a short still has to break, each a range, nearest first: [label, low, high, ...]
    (launch.py resistance on the upside-down chart: the 1- to 52-week lows; "bs" = a broken resistance, now support)"""
    k = a.st.k
    return [[x[0], round(k / x[1], 2), round(k / x[2], 2), *x[3:]] for x in launch.resistance(a, a.st.c.size - 1)]


STACKED = ("Down", "Turn down", "Rejected", "Resting")
E50_MAX = 30                     # sessions after the gap down the 50 EMA play waits for its first touch (the 21 EMA's limit)
AWAY_ADR = 1.25                  # a broken support is a short again once the price moved this far from it (the retest's own number)
OVER_ADR = 1.5                   # ... and is off 1.5 ADRs over it (the retest zone's depth)


def arr(st, new_listing):
    """the Launches engine's arrays of one upside-down chart, with the real EMAs"""
    a = launch.Arr(st, launch.LIQ, new_listing=new_listing, sym=st.sym)
    a.e5, a.e10 = st.k / st.R["e5"], st.k / st.R["e10"]
    return a


def gap_plays(A, L, cal):
    """the EP pullbacks of the mirrored EP / GOB names: write_ep_pullback on the upside-down charts (biotech is not left out
    here: no stocks file is given)"""
    lst = {}
    for n in ("1-EP/GAP", run.GB):
        for s, e in L[n].items():
            if s in A and e["added"] > lst.get(s, ""):
                lst[s] = e["added"]
    with tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(io.StringIO()):
        w, o = os.path.join(t, "w.json"), os.path.join(t, "o.json")
        json.dump({"lists": {"1-EP/GAP": [dict(symbol=s, added=d) for s, d in lst.items()]}}, open(w, "w"))
        launch.write_ep_pullback(o, {s: A[s] for s in lst}, cal, None, None, w)
        rows = json.load(open(o))["rows"]
    return lst, rows


def gap_of(a, x):
    """one name's EP plays in real prices: only the ones a touch tomorrow can trigger ("wait")"""
    st, k = a.st, a.st.k
    P = lambda v, n=4: None if v is None else round(k / v, n)       # noqa: E731
    out = dict(ep=x["ep"], days=x["days"], c0=P(x["c0"]), h0=P(x["l0"]), pc=P(x["pc"]), gt=P(x["gt"]), gb=P(x["gb"]))
    n0 = len(out)
    first = lambda p: dict({q: p[q] for q in ("first_touch",) if p.get(q)}, **({"thi": P(p["tlow"])} if p.get("tlow") else {}),       # noqa: E731
                           **({"cont": dict(date=p["cont"]["date"], level=P(p["cont"]["level"]))} if p.get("cont") else {}))
    if x["p10"]["status"] == "wait":
        out["e10"] = dict(level=P(x["p10"]["level"]), ceil=P(x["p10"]["floor"]))
    if x["p21"]["status"] == "wait":
        out["e21"] = dict(level=P(x["p21"]["level"]), **first(x["p21"]))
    z = [dict(level=P(q["level"]), hc=P(q["hc"]), tol=P(q["tol"]), name=q["name"].replace("gap-down", "gap-up"), **first(q))
         for q in (x.get("pgr") or {}).get("zones") or [] if q["status"] == "wait"]
    if z:
        out["gr"] = z
    return out, n0


def e50_of(a, j):
    """the 21 EMA play on the 50 EMA: the 50 falling, its first touch (within 1%) since the gap-down day j, that day and the next
    morning; off once the gap filled (a trade over the close before the gap)"""
    R, i = a.st.R, a.st.c.size - 1
    e, h = R["e50"], R["h"]
    if j < 1 or i + 1 - j > E50_MAX or not e[i] < e[i - 1] or (i > j and h[j + 1:i + 1].max() > R["c"][j - 1]):
        return None
    t = next((q for q in range(j + 1, i + 1) if h[q] >= e[q - 1] / 1.01), None)
    if t is None:
        return dict(level=round(float(e[i]), 4))
    if t != i:
        return None
    return dict(level=round(float(e[i]), 4), first_touch=a.st.dates[t], thi=round(float(h[t]), 4),
                cont=dict(date=a.st.dates[i], level=round(float(e[i - 1]), 4)))


def support_over(a):
    """the nearest broken support overhead (launch.py broken_support on the real chart), when the price has moved AWAY_ADR ADRs
    from it since it broke or was last touched: the next bounce into it is a fresh one"""
    st, R, i = a.st, a.st.R, a.st.c.size - 1
    c, v = R["c"], st.v
    chg, rv = np.full(c.size, np.nan), np.full(c.size, np.nan)
    chg[1:] = 100 * (c[1:] / c[:-1] - 1)
    rv[20:] = [v[q] / v[q - 20:q].mean() if v[q - 20:q].mean() > 0 else np.nan for q in range(20, c.size)]
    real = types.SimpleNamespace(st=types.SimpleNamespace(c=c, l=R["l"], adr=st.adr, dates=st.dates), chg=chg, rv=rv)
    for lo, hi, d0, d1, dk, n in launch.broken_support(real, i):
        if lo <= c[i]:
            continue
        k, adr = st.pos[dk], float(st.adr[i])
        t = next((q for q in range(i, k, -1) if R["h"][q] >= lo), k)
        if i - k < 2 or R["l"][t:i + 1].min() > lo * (1 - AWAY_ADR * adr / 100) or (t > k and t == i):
            return None
        return dict(kind="support", level=round(lo, 4), wick=round(hi, 4), touch=round(lo, 4), off=round(lo * (1 + OVER_ADR * adr / 100), 4),
                    tests=n, **{"from": dk})
    return None


def zone_of(a, f):
    """the resistance zone a bounce can fail at tomorrow: the last broken base low (the breakout retest's zone, read as radar/
    alerts.py find_retest15 reads it), else a broken support overhead"""
    k = a.st.k
    z, lv = f.get("retest_zone"), f.get("retest_level")
    if z and lv and f.get("retest_away"):
        need = min(f.get("retest_need_low") or 0, 1e99 if f.get("retest_testing") else (f.get("retest_low") or 1e99))
        top = min(z[1], need)
        if top > z[0]:
            return dict(kind="base", level=round(k / lv, 4), wick=round(k / (f.get("retest_level_wick") or lv), 4), touch=round(k / top, 4),
                        off=round(k / z[0], 4), **{"from": f.get("retest_from")})
    return support_over(a)


def patterns_of(a, f, S):
    """the chart patterns the list's own short point does not name: bear flag (the BULL FLAG list), flat bottom under a lone wick,
    lower-high flat zone (descending triangle), the 3rd touch of a flat low, the drop out of the consolidation"""
    st, i = a.st, a.st.c.size - 1
    P = lambda v, n=2: round(st.k / v, n)         # noqa: E731
    out = {}
    g = bullflag.stock_rows(st, a.e10, i)
    if g and g[0] in ("ready", "forming") and st.standard(i, dict(S, min_adr=bullflag.MIN_ADR, big_min_adr=bullflag.MIN_ADR)):
        x = g[1]
        out["bf"] = dict(s=g[0], level=round(float(st.R["l"][i]), 2), n=x["candles"], top=P(x["top"]), since=st.dates[x["top_i"]], vol=x["vol"])
    ft, fs, fw = f.get("flat_top"), f.get("flat_shelf"), f.get("flat_watch")
    if ft and ft.get("wick"):
        out["ft"] = dict(level=P(ft["top"]), edge=P(ft["bottom"]), n=ft["n"], days=ft["tries"])
    if fs:
        out["tri"] = dict(level=P(fs["top"]), edge=P(fs["close_hi"]), n=fs["n"], days=fs["dates"], highs=[P(v) for v in fs["lows"]])
    if fw and (fw.get("n") or 0) >= 2 and not fw.get("touch_today") and fw.get("next_lows") and f.get("gap_base_level"):
        out["w3"] = dict(level=P(max(fw["hi"], f["gap_base_level"])), edge=P(fw["close_hi"]), n=fw["n"], days=fw["dates"], highs=[P(v) for v in fw["next_lows"]])
    fl = f.get("gap_base_flat")
    if fl and fl.get("n"):
        out["flat"] = dict(n=fl["n"], level=P(max(fl["hi"], f["gap_base_level"])), edge=P(fl["close_hi"]), lower=bool(fl.get("lows")))
    gl, v20 = f.get("gap_base_level"), st.v[i - 19:i + 1]      # GAP OUT OF BASE mirrored: its own minimums (launch.L gob_*), real $ volume
    if gl and st.adr[i] >= launch.L["gob_min_adr"] and v20.mean() >= launch.L["gob_min_shares"] \
            and float((st.R["c"][i - 19:i + 1] * v20).mean()) / 1e6 >= launch.L["gob_min_dv"]:
        out["gb"] = dict(level=P(gl), pattern=s3_words(f.get("gap_base_pattern") or "Base top"))
    if str(f.get("pattern") or "").startswith("Pop") and f.get("buy_point"):
        out["pop"] = dict(level=P(f["buy_point"]))
    return out


def liquid(st, i):
    """your Launches minimums on the real price: $10+, 700K+ shares, $20M+ a day; under $10 on $100M+ a day (START DAYS' own
    exception). The ADR is the Launches engine's"""
    Q, c, av = launch.LIQ, st.R["c"], st.v[i - 19:i + 1].mean()
    dv = float((st.R["c"][i - 19:i + 1] * st.v[i - 19:i + 1]).mean()) / 1e6
    return av >= Q["min_avg_vol_20d"] and dv >= Q["min_dollar_vol_20d_millions"] and (c[i] >= Q["min_price"] or dv >= Q["low_price_min_dollar_vol_20d_millions"])


def engine(stocks, picks, cfg, cal, last):
    """the Launches engine's arrays of every liquid stock's upside-down chart, your START DAYS numbers read"""
    launch.LIQ.update({k: v for k, v in cfg.get("launch", {}).items() if not k.startswith("_")})
    launch.L.update(launch.start_rule_of(picks))
    return {s: arr(st, st.dates[0] > cal[5]) for s, st in stocks.items() if st.dates[-1] == last and len(st.dates) > 61 and liquid(st, len(st.dates) - 1)}


def starts_of(A):
    """START DAYS mirrored: ({symbol: its start day's bar}, {symbol: what a start day tomorrow needs, in real prices: 21 EMA, 50 EMA, ADR %,
    the low of a violent green candle to clear (0 = none), over the 200 SMA, higher lows of a reset, the last one, the first start,
    the RECLAIM's failed start, the lowest close of your N sessions, a WAITED start's turn day, TradingView name})"""
    sd, sw = {}, {}
    was, launch.LIST_RULE[0] = launch.LIST_RULE[0], launch.list_rule_differs()
    try:
        for s, a in A.items():
            i, k = len(a.st.dates) - 1, a.st.k
            try:
                n = launch.newest_start(a, i)
                if n is not None:
                    sd[s] = n
                w = launch.start_watch_of(a, i)
            except Exception as ex:                      # one stock's read never stops the list
                print("downtrend starts:", s, repr(ex))
                continue
            if w:
                P = lambda v: round(k / v, 2) if v else v               # noqa: E731
                w = list(w) + [None] * (11 - len(w))
                sw[s] = [P(w[0]), P(w[1]), w[2], P(w[3]), w[4], w[5], P(w[6]), w[7], w[8], P(w[9]), w[10], run.tv_symbol(s, a.st.exchange)]
    finally:
        launch.LIST_RULE[0] = was
    return sd, sw


S3_WORDS = [("21 EMA undercut & reclaim", "Failed poke over the 21 EMA"), ("21 EMA retest setup", "21 EMA bounce setup"), ("21 EMA retest", "21 EMA bounce failed"), ("Retest held", "Bounce failed at resistance"),
            ("Breakout undercut & reclaim", "Failed poke over the broken base low"), ("Push out of the 21 EMA", "Push down from the 21 EMA"),
            ("Near the retest zone", "Near the resistance zone"), ("After the breakout", "After the breakdown"), ("Base breakout", "Base breakdown"),
            ("Deep base breakout", "Deep base breakdown"), ("Qullamaggie breakout", "Tight range breakdown"), ("High tight flag", "Low tight flag"),
            ("Ascending triangle", "Descending triangle"), ("Cup", "Upside-down cup"), ("Base top", "Base low"), ("Tight days' high", "Tight days' low"),
            ("falling line", "rising line"), ("trendline", "rising line"), ("Pop out", "Drop out"), ("Bull", "Bear"), ("breakout", "breakdown"), ("Breakout", "Breakdown"),
            ("Buy point", "Short point")]


def s3_words(t):
    """a 3-SETUPS setup's name, mirrored"""
    for a, b in S3_WORDS:
        t = t.replace(a, b)
    return re.sub(r"\bTight flag\b", "Tight bear flag", t)


def setups_of(A, L, last, prev):
    """3-SETUPS mirrored: {symbol: {sec, setup, level (the short point), from}}"""
    wl = {"lists": {n: [dict(symbol=s, tv=s, added=e["added"]) for s, e in L[n].items() if s in A] for n in ("1-EP/GAP", "1-UPDAY", "2-POOL")}}
    out = {}
    for r in launch.setups3(A, last, wl, prev):
        a = A[r["symbol"]]
        if a.st.R["c"][-1] < launch.LIQ["min_price"]:
            continue
        lv, adr = r.get("buy_point"), r.get("adr_pct") or 5.0
        c = float(a.st.R["c"][-1])
        out[r["symbol"]] = dict(sec=r["section"], setup=s3_words(r["setup"]), level=round(a.st.k / lv, 2) if lv else None,
                                away=round((c / (a.st.k / lv) - 1) * 100 / adr, 1) if lv else None, src=SECTION.get(r["source"], "START DAYS"), since=r["added"])
    return out


def left_on(r, gone):
    """the lists a row is still on after your x's: gone = {"ALL": {symbol: day}} (TREND DOWN's x: off everything until a newer day) and {list:
    {symbol: day}} (one list's x: off it until a newer day there)"""
    s, al = r["symbol"], gone.get("ALL") or {}
    if s in al and r["last_in"] <= al[s]:
        return set()
    return {k for k, x in dict(r["full"], **r["on"]).items() if not (s in (gone.get(k) or {}) and (x["added"] or "") <= gone[k][s])}


def plays_of(rows, stocks, L, cfg, cal, gone, E):
    """row["pl"] of every stacked-down row (not the ones you took off with the x): tomorrow's short points"""
    rows = [r for r in rows if (r["trend"] in STACKED or r.get("sd") or r.get("s3")) and left_on(r, gone)]
    A = {r["symbol"]: E.get(r["symbol"]) or arr(stocks[r["symbol"]], stocks[r["symbol"]].dates[0] > cal[5]) for r in rows}
    mine, ep = gap_plays(A, L, cal)
    for r in rows:
        s, a = r["symbol"], A[r["symbol"]]
        i, pl = a.st.c.size - 1, {}
        try:
            if s in mine and r["trend"] in STACKED and left_on(r, gone) & {"EP", "GOB"}:
                r["epm"] = True                                       # a mirrored EP / GOB name
                g, n0 = gap_of(a, ep[s]) if s in ep else (dict(ep=mine[s]), 1)
                j = a.st.pos.get(g["ep"])
                e50 = e50_of(a, j) if j is not None else None
                if e50:
                    g["e50"] = e50
                    g.setdefault("pc", round(float(a.st.R["c"][j - 1]), 4))
                    g.setdefault("c0", round(float(a.st.R["c"][j]), 4))
                    g.setdefault("days", i + 1 - j)
                if any(q in g for q in ("e10", "e21", "e50", "gr")):
                    pl["gap"] = g
            i0 = max(60, min(max((k for k in range(i + 1) if a.st.dates[k] <= (r["added"] or cal[-1])), default=i), i))
            f = launch.follow(a, i0, i, pick=True) if i > 61 else {}
            z = zone_of(a, f)
            if z:
                pl["rz"] = z
            pl.update(patterns_of(a, f, cfg["standard"]))
        except Exception as ex:                                       # one stock's read never stops the list
            print("downtrend plays:", s, repr(ex))
        if pl:
            r["pl"] = pl


def gap_watch(D, cfg, last):
    """every liquid stock's levels for the gap-down heads-ups before and at the open (the user, Jan 1 2027: "i need early gp up
    (mirror for gapdowns),the one we get at 920 am ,and then othe oen we get at 931 am"): symbol -> [close, 50 EMA, 200 SMA, the
    1-month lowest low, the 1-month lowest close, the 52-week high, ADR %, TradingView name, the base low (the lowest low of 20 sessions), the
    unfilled gap-up areas of the last 21 sessions [[edge, far edge, day]] (epp.gap_windows mirrored: the gap day's retest)]. Your Launches minimums: $10+,
    700K+ shares and $20M+ a day, ADR 4%+ (the highest 20-day ADR of the last 63 sessions; a $1T+ company 3.5%+)"""
    Q, S, out, K = launch.LIQ, cfg["standard"], {}, 1e6
    for s, bs in D["bars"].items():
        mc = D["market_cap"].get(s, 0)
        if s == "SPY" or len(bs) < 60 or bs[-1][0] != last or not screens.mcap_ok(S, s, mc):
            continue
        a = np.array([b[1:6] for b in bs[-260:]], dtype=float)
        h, lo, c, v = a[:, 1], a[:, 2], a[:, 3], a[:, 4]
        day = 100 * (h / lo - 1)                                   # the ADR, and the highest of the last 63 sessions (launch.L adr_look: as the buy side's watch list)
        adr, adr_hi = float(day[-20:].mean()), max(float(day[i - 20:i].mean()) for i in range(max(20, len(day) - 62), len(day) + 1))
        if c[-1] < Q["min_price"] or v[-20:].mean() < Q["min_avg_vol_20d"] or (c * v)[-20:].mean() / 1e6 < Q["min_dollar_vol_20d_millions"] \
                or adr_hi < (Q["big_min_adr"] if mc >= Q["big_mcap_b"] * 1e9 else Q["min_adr"]):
            continue
        full = np.array([b[4] for b in bs], dtype=float)
        out[s] = [round(float(x), 2) for x in (c[-1], ema(full, 50)[-1])] + [round(float(full[-200:].mean()), 2) if full.size >= 200 else None] \
            + [round(float(x), 2) for x in (lo[-21:].min(), c[-21:].min(), h[-252:].max(), adr)] + [run.tv_symbol(s, D.get("exchange", {}).get(s)), round(float(lo[-20:].min()), 2)] \
            + [[[round(K / t, 2), round(K / b, 2), d] for t, b, d in epp.gap_windows(K / a[:, 0], K / lo, K / h, K / c, [b[0] for b in bs[-260:]], len(a) - 1)]]
    return out


def make(D, cfg, last=None, gone=None, prev=()):
    if last:
        D = dict(D, bars={s: [b for b in bs if b[0] <= last] for s, bs in D["bars"].items()})
        D["bars"] = {s: b for s, b in D["bars"].items() if b}
    cal = [b[0] for b in D["bars"]["SPY"]]
    last = cal[-1]
    stocks, P = build(D, cfg)
    L, _ = lists_at(stocks, cfg, cal, last)
    rows, seen = [], set()
    for name in ORDER:
        for sym, e in sorted(L[name].items()):
            st = stocks.get(sym)
            if sym in seen or st is None or last not in st.pos:
                continue
            # 2-POOL lets go of a stock under the price minimum; run.py reads that on the flipped price, so it is done here
            if name == "2-POOL" and st.R["c"][st.pos[last]] < cfg["standard"]["min_price"]:
                continue
            seen.add(sym)
            r = row_of(name, sym, st, e, last, P)
            # every list it is on, for the short watchlist's sub-lists (the section is the first one only, as on TREND)
            r["lists"] = [r["section"] if n == name else "DOWN MOMENTUM" if n == "2-POOL" and L[n][sym].get("section") == "Momentum" else SECTION[n]
                          for n in ORDER if sym in L[n]]
            rows.append(r)
    # START DAYS and SETUPS, mirrored: on the row the stock has, or a row of its own (not stacked down yet: a new turn)
    E = engine(stocks, os.path.join(run.OUT, "picks.json"), cfg, cal, last)
    sd, sw = starts_of(E)
    s3 = setups_of(E, L, last, prev)
    by = {r["symbol"]: r for r in rows}
    for s in sorted(set(sd) | set(s3)):
        st = stocks[s]
        if s not in by:
            day = st.dates[sd[s]] if s in sd else s3[s]["since"]
            r = by[s] = row_of("START", s, st, {"added": day}, last, P)
            r["lists"] = []
            if r["trend"] is None:
                del by[s]
                continue
            rows.append(r)
        r = by[s]
        r.setdefault("on", {})
        if s in sd:
            k, R = sd[s], st.R
            r["lists"].append("START DAYS")
            r["sd"] = dict(day=st.dates[k], chg=round(float(100 * (R["c"][k] / R["c"][k - 1] - 1)), 1), rv=round(float(E[s].rv_start[k]), 1),
                           close=round(float(R["c"][k]), 2), high=round(float(R["h"][k]), 2),
                           since=round(float(100 * (R["c"][-1] / R["c"][k] - 1)), 1), n=len(st.dates) - 1 - k, why=why_of("START", st, {"added": st.dates[k]}))
        if s in s3:
            r["lists"].append("SETUPS")
            r["s3"] = s3[s]
    for r in rows:
        s, st = r["symbol"], stocks[r["symbol"]]
        r["on"], r["full"] = lists_of(st, {n: ({} if n == "2-POOL" and r["close"] < cfg["standard"]["min_price"] else L[n]) for n in ORDER}, s)
        if s in sd:
            a, k = E[s], sd[s]
            r["on"]["START"] = dict(nums_of(st, k), added=st.dates[k], why=r["sd"]["why"], rv=r["sd"]["rv"], under50=bool(st.R["c"][k] < st.R["e50"][k]),
                                    **({"reclaim": True} if a.reclaim_start(k) and not a.start_day(k) else {}), **({"waited": True} if a.waited_start(k) and not a.start_day(k) else {}))
        if s in s3:
            x = s3[s]
            src = "START DAYS DOWN" if x["src"] == "START DAYS" else LIST_NAME.get(x["src"], x["src"])
            r["on"]["SETUPS"] = dict(x, added=x["since"], src=src, why=x["setup"] + (f" {x['level']:.2f}" + (f", {x['away']:.1f} ADR away" if x["sec"] != "Triggered today" else "") if x["level"] else "")
                                     + f" (from {src} {x['since']})")
        try:
            r["support"] = supports_of(E.get(s) or arr(st, st.dates[0] > cal[5]))
        except Exception as ex:
            print("downtrend support:", s, repr(ex))
        r["last_in"] = max(r["added"] or "", (r.get("sd") or {}).get("day") or "")      # your x holds until a newer one
    plays_of(rows, stocks, L, cfg, cal, gone or {}, E)
    for r in rows:
        r.pop("full")
    return dict(date=last, made_at=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                counts={n: len(L[n]) for n in ORDER}, rows=rows, gap=gap_watch(D, cfg, last), sw=sw), stocks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--date")
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(HERE, "settings.json")))
    cfg["upday_rule"] = run.upday_rule_of(os.path.join(run.OUT, "picks.json"))      # your 1-UPDAY numbers, mirrored
    try:
        pk = json.load(open(os.path.join(run.OUT, "picks.json")))
        gone = {n: {s: v.get("added") or "" for s, v in x.items()} for n, x in dict(pk.get("removed_shorts") or {}, ALL=pk.get("removed_down") or {}).items()}
    except Exception:
        gone = {}
    try:                                                 # yesterday's SETUPS: a name on the list stays on 3-SETUPS' looser numbers
        prev = {r["symbol"] for r in json.load(open(a.out))["rows"] if r.get("s3")}
    except Exception:
        prev = set()
    doc, _ = make(run.load_bars(a.bars), cfg, a.date, gone, prev)
    json.dump(doc, open(a.out, "w"), separators=(",", ":"))
    n = sum(1 for r in doc["rows"] if r["trend"] in ("Down", "Turn down", "Rejected", "Resting"))
    print("DOWNTREND", doc["date"], doc["counts"], len(doc["rows"]), "rows,", n, "stacked down,",
          sum(1 for r in doc["rows"] if r.get("sd")), "start days,", sum(1 for r in doc["rows"] if r.get("s3")), "setups,", len(doc["sw"]), "watched for a start day;",
          sum(1 for r in doc["rows"] if r.get("epm")), "mirrored EP / GOB,", len(doc["gap"]), "watched for a gap down; short points:",
          {k: sum(1 for r in doc["rows"] if k in (r.get("pl") or {}) or k in ((r.get("pl") or {}).get("gap") or {}))
           for k in ("e10", "e21", "e50", "gr", "rz", "bf", "ft", "tri", "w3", "pop", "flat")})


if __name__ == "__main__":
    main()
