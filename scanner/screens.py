"""Your TradingView screeners, computed from daily bars.

TradingView wording → test used here (price = today's close):
  'X below Price by a% or more'   →  X <= price × (1 − a/100)
  'X below Price by 0% to b%'     →  price × (1 − b/100) <= X <= price
  'X above Price by 0% to b%'     →  price <= X <= price × (1 + b/100)
  Rel vol                          →  today's volume ÷ average of the previous 10 days
  Perf 1W / 1M / 3M / 6M / 1Y      →  close vs the close 5 / 21 / 63 / 126 / 252 bars ago
  Avg vol 30D                      →  average volume of the last 30 days, today included
"""
import numpy as np

import msf


def roll_mean(x, n):
    out = np.full(x.size, np.nan)
    c = np.cumsum(np.insert(x, 0, 0.0))
    out[n - 1:] = (c[n:] - c[:-n]) / n
    return out


def roll_ext(x, n, fn):
    out = np.full(x.size, np.nan)
    for i in range(x.size):
        out[i] = fn(x[max(0, i - n + 1):i + 1])
    return out


REL_VOL_DAYS = 20      # scanner/settings.json screeners.rel_vol_days (run.py build sets it)


def min_adr_of(S, mcap):
    """the ADR minimum of a stock: S["min_adr"], or S["big_min_adr"] for a company of S["big_mcap_b"] $ billions or more
    (the user, Dec 12 2026: "lets do 4%+ for all of them..only if stock over 100billion then we can do 3.5%+"). Settings
    without the big-company keys: one minimum for all"""
    big = S.get("big_mcap_b")
    return S.get("big_min_adr", S["min_adr"]) if big and (mcap or 0) >= big * 1e9 else S["min_adr"]


class Stock:
    """Everything the screeners and lists need for one symbol, for every bar."""

    def __init__(self, sym, bars, bench, p, mcap, exchange=None):
        self.sym, self.mcap, self.exchange = sym, mcap, exchange
        self.dates = [b[0] for b in bars]
        self.pos = {d: k for k, d in enumerate(self.dates)}
        self.df = msf.run_symbol(bars, bench, p)
        d = self.df
        self.o, self.h, self.l, self.c, self.v = (d[k].to_numpy() for k in ("open", "high", "low", "close", "volume"))
        self.ema21, self.ema50, self.sma200, self.adr = (d[k].to_numpy() for k in ("ema21", "ema50", "sma200", "adr"))
        self.avgv30 = roll_mean(self.v, 30)
        self.dv30 = self.c * self.avgv30 / 1e6
        # the liquidity rule: 20-day average shares and $ traded (your rule, Nov 2 2026; was 30-day)
        self.avgv20 = roll_mean(self.v, 20)
        self.dv20 = roll_mean(self.c * self.v, 20) / 1e6
        # relative volume = the day's volume vs the average of the REL_VOL_DAYS sessions before it: 20, the same as
        # Launches, Start days and the portal's Rel vol column (the user, Nov 17 2026: "for rvol it should 20"; was 10)
        prevN = np.full(self.v.size, np.nan)
        prevN[1:] = roll_mean(self.v, REL_VOL_DAYS)[:-1]
        with np.errstate(divide="ignore", invalid="ignore"):
            self.relvol = self.v / prevN
        rng = self.h - self.l
        self.rng_avg10_prev = np.full(rng.size, np.nan)   # average day range of the previous 10 days
        self.rng_avg10_prev[1:] = roll_mean(rng, 10)[:-1]
        self.low52 = roll_ext(self.l, 252, np.min)
        self.high52 = roll_ext(self.h, 252, np.max)

    def perf(self, i, bars):
        return 100 * (self.c[i] / self.c[i - bars] - 1) if i - bars >= 0 else np.nan

    def standard(self, i, S, ema50_test=True):
        # ADR: 4%+, a $100B+ company 3.5%+ (min_adr_of; the user, Dec 12 2026)
        c = self.c[i]
        return bool(c >= S["min_price"] and S["min_mcap"] <= self.mcap <= S["max_mcap"]
                    and self.avgv20[i] >= S["min_avg_vol_20d"] and self.dv20[i] >= S["min_dollar_vol_20d_millions"]
                    and self.adr[i] >= min_adr_of(S, self.mcap) and (not (ema50_test and S["above_ema50"]) or self.ema50[i] < c)
                    and c >= self.low52[i] * (1 + S["min_pct_above_52w_low"] / 100))

    def tight_day(self, k, t):
        """a quiet day: volume at least X% under the 30-day average and a narrow range (DAILY TIGHTNESS settings)"""
        if k < 1:
            return False
        ok = self.v[k] <= self.avgv30[k] * (1 - t["vol_below_avg30_pct"] / 100)
        if t.get("range_vs_avg10_max"):
            ok = ok and self.h[k] - self.l[k] <= t["range_vs_avg10_max"] * self.rng_avg10_prev[k]
        return bool(ok)

    def below50(self, i, n):
        """closed below the daily 50 EMA on each of the last n days"""
        return i - n + 1 >= 0 and all(self.c[k] < self.ema50[k] for k in range(i - n + 1, i + 1))

    def ep_hit(self, i, cfg, std=None):
        """the EP rule alone at bar i: "EP-GAPUP-BREAKOUT", "EP-UNDER-50" or None (screens() and the spacing read it)"""
        S, X = cfg["standard"], cfg["screeners"]
        if i < 2:
            return None
        if std is None:
            std = self.standard(i, S)
        c = self.c[i]
        gap = 100 * (self.o[i] / self.c[i - 1] - 1)
        chg = 100 * (c / self.c[i - 1] - 1)
        # the gap day also has to CLOSE up 5%+ (the user, Nov 14 2026: a gap that fades is no EP; an up day of 4%+ still
        # goes on 1-UPDAY)
        if std and gap > X["EP-GAPUP-BREAKOUT"]["gap_pct"] and self.relvol[i] >= X["EP-GAPUP-BREAKOUT"]["rel_vol"] \
                and chg >= X["EP-GAPUP-BREAKOUT"].get("close_chg_pct", 0):
            return "EP-GAPUP-BREAKOUT"
        # an EP under its 50 EMA that closes over its 1-month closing high (the user, Dec 2 2026, CBRS Dec 1: gap +16%,
        # 2.6x, closed 116.77 = its highest close in 21 sessions, 7% under its 50 EMA 124.5): a hit of its own name, so
        # 1-EP/GAP takes it and the EP PULLBACKS (launch.py, which reads EP-GAPUP-BREAKOUT) stay as they were
        E = X["EP-GAPUP-BREAKOUT"]
        nd = E.get("under_ema50_close_high_days") or 0
        if not std and nd and i - nd >= 0 and not np.isnan(self.ema50[i]) and c <= self.ema50[i] and self.standard(i, S, ema50_test=False) \
                and gap >= E.get("under_ema50_gap_pct", E["gap_pct"]) and self.relvol[i] >= E["rel_vol"] and chg >= E.get("close_chg_pct", 0) \
                and c > self.c[i - nd:i].max():
            return "EP-UNDER-50"
        return None

    def ep_last(self, i, cfg, back=60):
        """the newest EP day that COUNTS up to bar i (included), or None: an EP day needs space_sessions_close sessions without
        one before it (Dec 14 2026: the TradingView script's rule, the user's "yes" to row 5 of the comparison; the user,
        Dec 8 2026, FFIV: EP Dec 3, gap +6.1% Dec 7 = no new EP; "5"; at the daily close sessions 1-5 after an EP day that
        counted are no new EP, Dec 12 2026). Read forward over the last `back` sessions, so a gap day that did not count
        does not block the next one."""
        n = int(cfg["screeners"]["EP-GAPUP-BREAKOUT"].get("space_sessions_close") or 0)
        last = None
        for q in range(max(2, i - back), i + 1):
            if self.ep_hit(q, cfg) and (last is None or q - last > n):
                last = q
        return last

    def ep_blocked(self, i, cfg):
        """the EP day (bar) that makes bar i no new EP: a counted EP day 1 to space_sessions_close sessions before it; None
        when bar i is free (0 = the spacing is off)"""
        n = int(cfg["screeners"]["EP-GAPUP-BREAKOUT"].get("space_sessions_close") or 0)
        if n <= 0 or i < 3:
            return None
        last = self.ep_last(i - 1, cfg)
        return last if last is not None and i - last <= n else None

    def screens(self, i, cfg):
        """names of the screeners this stock passes today (standard filters included)"""
        S, X = cfg["standard"], cfg["screeners"]
        c = self.c[i]
        hits = []
        std = self.standard(i, S)
        if i < 2:
            return hits
        gap = 100 * (self.o[i] / self.c[i - 1] - 1)
        chg = 100 * (c / self.c[i - 1] - 1)
        # the gap day also has to CLOSE up 5%+ (the user, Nov 14 2026: a gap that fades is no EP; an up day of 4%+ still
        # goes on 1-UPDAY)
        ep = self.ep_hit(i, cfg, std)
        if ep:
            hits.append(ep)
        if std and chg >= X["HOTTEST STOCKS"]["chg_pct"] and self.relvol[i] >= X["HOTTEST STOCKS"]["rel_vol"]:
            hits.append("HOTTEST STOCKS")
        nb = X["50 EMA FIRST CLOSE"]["closes_below_before"]
        if std and c > self.ema50[i] and self.below50(i - 1, nb):
            hits.append("50 EMA FIRST CLOSE")
        for name in ("MOMENTUM-1W", "MOMENTUM-1M", "MOMENTUM-3M", "MOMENTUM-6M"):
            m = X[name]
            ok = std and self.perf(i, m["bars"]) > m["perf_pct"]
            if ok and m.get("above_sma200"):
                ok = c > self.sma200[i]
            if ok and m.get("min_pct_above_52w_low"):
                ok = c >= self.low52[i] * (1 + m["min_pct_above_52w_low"] / 100)
            if ok:
                hits.append(name)
        t = X["DAILY TIGHTNESS"]
        n_need, n_look = t.get("min_tight_days", 1), t.get("within_last_days", 1)
        if std and c >= self.low52[i] * (1 + t["min_pct_above_52w_low"] / 100) and c >= self.high52[i] * (1 - t["max_pct_below_52w_high"] / 100) \
                and self.tight_day(i, t) and sum(self.tight_day(k, t) for k in range(max(0, i - n_look + 1), i + 1)) >= n_need:
            hits.append("DAILY TIGHTNESS")
        for name in ("PULLBACK TO 21EMA-MAIN", "PULLBACK TO 50EMA"):
            m = X[name]
            e = self.ema21[i] if m["ema"] == 21 else self.ema50[i]
            ok = std and c * (1 - m["max_above_ema_pct"] / 100) <= e <= c
            if ok and m.get("above_sma200"):
                ok = self.sma200[i] < c
            if ok and m.get("ema21_over_ema50"):
                ok = self.ema21[i] >= self.ema50[i]
            if ok:
                hits.append(name)
        return hits
