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


def mcap_ok(S, sym, mc):
    """market cap inside the scans' range ($700M to $2T). A stock named in settings.json standard.max_mcap_keep has no
    ceiling: SPCX sits right at $2,000B and fell off Launches and the Watchlist lists on the days it closed over it (the
    user, Dec 17 2026: "keep it there"). The other $2T+ stocks stay off the lists (the user, Nov 2 2026)."""
    return bool(S["min_mcap"] <= mc and (mc <= S["max_mcap"] or sym in (S.get("max_mcap_keep") or ())))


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

    def standard(self, i, S, ema50_test=True, low_price=False, adr=None, low52=None):
        # ADR: 4%+, a $1T+ company 3.5%+ (min_adr_of; the user, Dec 19 2026; every $100B+ company Dec 12-19)
        # low_price (1-EP/GAP only; the user, Dec 25 2026, ONDS Dec 21 2026 at $5: "for stocks below $10 maybe we put
        # requirement of $70m daily or $100m daily"): a stock under the price minimum passes it when it trades
        # low_price_min_dollar_vol_20d_millions ($100M) a day or more (20-day average); every other test as for any stock
        # adr / low52: the 1-UPDAY list's own numbers in their place (upday; the user, Dec 25 2026); a $1T+ company keeps
        # its lower ADR minimum unless that number is lower still
        c = self.c[i]
        lp = S.get("low_price_min_dollar_vol_20d_millions") if low_price else None
        ma = min_adr_of(S, self.mcap)
        if adr is not None:
            ma = min(adr, ma) if ma != S["min_adr"] else adr
        return bool((c >= S["min_price"] or (lp and self.dv20[i] >= lp)) and mcap_ok(S, self.sym, self.mcap)
                    and self.avgv20[i] >= S["min_avg_vol_20d"] and self.dv20[i] >= S["min_dollar_vol_20d_millions"]
                    and self.adr[i] >= ma and (not (ema50_test and S["above_ema50"]) or self.ema50[i] < c)
                    and c >= self.low52[i] * (1 + (S["min_pct_above_52w_low"] if low52 is None else low52) / 100))

    def hc_days(self, i, cap=252):
        """how many sessions back the close of day i is the highest close: it closed over every close of that many sessions
        before it (counted to `cap`)"""
        n = 0
        while n < cap and i - n - 1 >= 0 and self.c[i - n - 1] < self.c[i]:
            n += 1
        return n

    def upday(self, i, cfg):
        """the 1-UPDAY test of day i (the screener HOTTEST STOCKS): up chg_pct%+ on rel_vol x+ with the standard rules. YOUR
        1-UPDAY NUMBERS (the user, Dec 25 2026, on the four boxes of the START DAYS table: "i want you do same for up days
        wl"), saved from the portal (setups/picks.json "upday_rule" {rv, low52, hc, adr}; run.py puts them in
        cfg["upday_rule"]), take the place of the 1x volume, the 30% over the 52-week low and the ADR 4%, and add "closes over
        the highest close of the hc sessions before it" (0 = no such test). chg ("add day change as well ... day change %",
        the same day) takes the place of the day's 4%. None saved: the rule as it always was. Only
        1-UPDAY: 1-EP/GAP, 2-POOL and every other screen keep the standard numbers"""
        if i < 2:
            return False
        S, X, U = cfg["standard"], cfg["screeners"]["HOTTEST STOCKS"], cfg.get("upday_rule") or {}
        c = self.c[i]
        hc = int(U.get("hc") or 0)
        return bool(self.standard(i, S, adr=U.get("adr"), low52=U.get("low52"))
                    and 100 * (c / self.c[i - 1] - 1) >= U.get("chg", X["chg_pct"]) and self.relvol[i] >= U.get("rv", X["rel_vol"])
                    and (not hc or (i >= hc and c > self.c[i - hc:i].max())))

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

    def gap_base(self, i, cfg):
        """the first day through a 20-day base, on a gap (the list GOB; the user, Dec 19 2026: "stocks that gapped out
        of base at least(20 day base)and closed above it", "it would be 1st day of breaking 20 day base with gap"; CSCO Dec 3
        2026: base high 105.08 of Nov 4, closed 101.44 the day before, opened 106.41, closed 109.06): None, or the day's facts.
          the base high   the highest high of the last base_days (20) sessions, set min_sessions_since_high (5)+ sessions ago:
                          a stock that made that high in the last days already broke out then, so this gap is not the first
                          day (the user agreed the 5, Dec 19 2026)
          the gap         the day before closed at or under the base high; today OPENS over it, and over last night's 50 EMA
                          (the gap out of base alert's rule, Dec 1 2026)
          a real gap      (gap_holds) the day's LOW stays over the high of the day before: the gap is not filled (the user,
                          Dec 19 2026: "low cant touch previous days high", AVGO Dec 17 2026: opened 369.91, low 368.00,
                          under Dec 16's high 368.52: not a real gap; CSCO Dec 3: low 104.93 over Dec 2's high 101.95)
          the day after   (day_after_breakout; the user, Dec 25 2026, CHTR Dec 8 2026) the gap also counts on the day after
                          the stock traded through the base high without a gap: see the code below
          the close       over the base high, and the standard list
                          rules at this close ($10+, market cap, 700K+ shares and $20M+ a day, ADR 4%+ or 3.5%+ for a $1T+
                          company (CSCO came on at 3.67% under the $100B+ rule of Dec 12-19 2026), over the 50 EMA, 30%+ over the 52-week low)
        The gap day closes up 5%+ on volume over 1x (close_chg_pct, rel_vol_over; the user, Dec 25 2026; until then "no volume
        requirement" and any close over the base high). No gap size. No 200 SMA rule (above_sma200 false; the user, Dec 20 2026:
        "drop the 200 sma rule for gob", SITM Dec 17 2026: closed 176.80 under its 200 SMA 184.5, every other rule met)."""
        G = cfg["screeners"].get("GAP OUT OF BASE")
        if not G or i < G["base_days"] + 1:
            return None
        n = G["base_days"]
        w = self.h[i - n:i]
        bh = float(w.max())
        since = 1 + int(np.argmax(w[::-1]))             # sessions from the base high (the latest bar at that price) to today
        base, base_since, day2 = bh, since, False
        if since < G.get("min_sessions_since_high", 1):
            # the gap comes the day AFTER the breakout (day_after_breakout; the user, Dec 25 2026, CHTR Dec 8 2026: "it is
            # clear gob"): Dec 7 traded through the base high 156.56 of Nov 27 without a gap (opened 150.61, high 161.67),
            # Dec 8 opened 167.39 over all of it and closed 178.39. The 20-day high was then Dec 7's own high, 1 session
            # old, so the test above read it as "already broke out". Taken when the day before is the day that broke a base
            # high set min_sessions_since_high+ sessions before IT, and broke it without a gap (it opened at or under it:
            # a gap that day was that day's GOB). Today still has to open and close over the day before's high.
            if not (G.get("day_after_breakout") and since == 1 and i - 1 >= n):
                return None
            w2 = self.h[i - 1 - n:i - 1]
            base, base_since = float(w2.max()), 1 + int(np.argmax(w2[::-1]))
            if base_since < G.get("min_sessions_since_high", 1) or not (self.c[i - 2] <= base and self.o[i - 1] <= base < self.h[i - 1]):
                return None
            day2 = True
        if not (self.c[i - 1] <= bh < self.o[i] and self.c[i] > bh):
            return None
        if G.get("gap_holds") and not self.l[i] > self.h[i - 1]:      # the low touched the day before's high: no real gap
            return None
        # a GOB day is a smaller EP (the user, Dec 25 2026: "GOB DAY HAS OT HAVE ENOUGH VOLUME + GAP +PLUST PERCENTAGE CLOSE",
        # "if you do 5% change", "and do volume over 1x"; TEM Dec 21 2026 closed +5.2% on 0.93x, FTAI Dec 21 +1.8% on 0.76x:
        # "not a gob at all", "not enouhg close above"; CHTR Dec 8 +11.5% on 1.77x and CSCO Dec 3 +7.5% on 1.45x stay): the
        # gap day closes up close_chg_pct%+ on the day before, on volume OVER rel_vol_over x its 20-day average (relvol,
        # the 1-EP/GAP measure). No gap size. Absent = no such test
        chg = 100 * (self.c[i] / self.c[i - 1] - 1)
        if G.get("close_chg_pct") and not chg >= G["close_chg_pct"]:
            return None
        if G.get("rel_vol_over") and not self.relvol[i] > G["rel_vol_over"]:
            return None
        if G.get("open_above_ema50") and not self.o[i] > self.ema50[i - 1]:
            return None
        if G.get("above_sma200") and not self.c[i] > self.sma200[i]:
            return None
        if not self.standard(i, cfg["standard"]):
            return None
        k = i - 1 - base_since if day2 else i - since          # the bar of the base high
        return dict(base_high=round(base, 4), base_high_date=self.dates[k], sessions_since_high=i - k,
                    gap_pct=round(100 * (self.o[i] / self.c[i - 1] - 1), 1), open_over_base_pct=round(100 * (self.o[i] / base - 1), 1),
                    pre_low=round(float(self.l[i - 1]), 4), day_chg_pct=round(chg, 1), day_rel_vol=round(float(self.relvol[i]), 2),
                    **(dict(broke_day=self.dates[i - 1]) if day2 else {}))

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
        std_ep = std or self.standard(i, S, low_price=True)      # 1-EP/GAP: also a stock under $10 on $100M+ a day
        if std_ep and gap > X["EP-GAPUP-BREAKOUT"]["gap_pct"] and self.relvol[i] >= X["EP-GAPUP-BREAKOUT"]["rel_vol"] \
                and chg >= X["EP-GAPUP-BREAKOUT"].get("close_chg_pct", 0):
            hits.append("EP-GAPUP-BREAKOUT")
        # an EP under its 50 EMA that closes over its 1-month closing high (the user, Dec 2 2026, CBRS Dec 1: gap +16%,
        # 2.6x, closed 116.77 = its highest close in 21 sessions, 7% under its 50 EMA 124.5): a hit of its own name, so
        # 1-EP/GAP takes it and the EP PULLBACKS (launch.py, which reads EP-GAPUP-BREAKOUT) stay as they were
        E = X["EP-GAPUP-BREAKOUT"]
        nd = E.get("under_ema50_close_high_days") or 0
        if not std_ep and nd and i - nd >= 0 and not np.isnan(self.ema50[i]) and c <= self.ema50[i] and self.standard(i, S, ema50_test=False, low_price=True) \
                and gap >= E.get("under_ema50_gap_pct", E["gap_pct"]) and self.relvol[i] >= E["rel_vol"] and chg >= E.get("close_chg_pct", 0) \
                and c > self.c[i - nd:i].max():
            hits.append("EP-UNDER-50")
        if self.upday(i, cfg):                    # with your 1-UPDAY numbers when you saved some (upday)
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
