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

Reads nothing but the bars and picks.json, writes setups/downtrend.json only: no other list, Launches or alert file changes.
The page (docs/index.html) shows the names whose Trend is stacked down (10 < 21 < 50 EMA, the 50 falling, under the 21).

Usage: python scanner/downtrend.py --bars BARS.json.gz --out setups/downtrend.json [--date YYYY-MM-DD]
"""
import argparse
import copy
import datetime
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import msf  # noqa: E402
import run  # noqa: E402
import screens  # noqa: E402

DAYS = 120                       # sessions replayed (as GOB's first run)
SCALE = 1e6                      # the flipped chart's last price: large, so rounding on it never shows on the real price
SECTION = {"1-EP/GAP": "GAP DOWN", "1-UPDAY": "DOWN DAY", "2-POOL": "50 EMA LOST", run.GB: "GAP DOWN BASE"}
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
    return dict(symbol=sym, tv=x["tv"], close=f(R["c"][i]), chg_pct=f(100 * (R["c"][i] / R["c"][i - 1] - 1), 1),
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


def make(D, cfg, last=None):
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
            rows.append(row_of(name, sym, st, e, last, P))
    return dict(date=last, made_at=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                counts={n: len(L[n]) for n in ORDER}, rows=rows), stocks


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--date")
    a = ap.parse_args()
    cfg = json.load(open(os.path.join(HERE, "settings.json")))
    cfg["upday_rule"] = run.upday_rule_of(os.path.join(run.OUT, "picks.json"))      # your 1-UPDAY numbers, mirrored
    doc, _ = make(run.load_bars(a.bars), cfg, a.date)
    json.dump(doc, open(a.out, "w"), separators=(",", ":"))
    n = sum(1 for r in doc["rows"] if r["trend"] in ("Down", "Turn down", "Rejected", "Resting"))
    print("DOWNTREND", doc["date"], doc["counts"], len(doc["rows"]), "rows,", n, "stacked down")


if __name__ == "__main__":
    main()
