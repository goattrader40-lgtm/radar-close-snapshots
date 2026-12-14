#!/usr/bin/env python3
"""EP pullbacks: the first touch of the rising 10 / 21 EMA after an episodic pivot, bought on the 15-minute reclaim (the
user, Nov 23 2026: "we should get alert when its ready ... then when its in true state it could alert, buy point
confirmed"; "it has to say in alert message ep pullback buy 10 ema"). The rules come from the EP study of Nov 21-23 2026
(Jan 2023 - Nov 2026, 1-minute SIP bars, the 2022 bear market left out; the playbook's plays 4 and 3b):

  10 EMA (play 4)  the EP day (the 1-EP/GAP rule; the study: gap at most 20%, no cap since Dec 2 2026) up to 10 sessions
                   back; since then no daily close more than 1.25 ADR (the EP day's 20-day ADR) under the EP day's close
                   (the study: 5%; changed Dec 2 2026, the user: LFTO Nov 25) and never a trade under the EP day's low;
                   today is the first touch of the 10 EMA (today's low at or under its value at the last close), the EMA
                   rising at the last close.
                   READY = touched it AND traded under the EP day's close (the dip; without it: 64 trades, -28R).
                   BUY   = the first 15-minute candle from READY on that closes over the 10 EMA and VWAP, not under the
                           floor, today's low still over the EP day's low (the study, with 5% and no EP-low test: 268 trades, 29% won, +0.70R a trade, +187R, worst drop 24R
                           (5-minute candles: +0.58R; 1-minute: +0.33R; without VWAP: +0.37R)).
  21 EMA (play 3b) the EP day up to 30 sessions back; since then never under the EP day's low; today is the first touch
                   of the 21 EMA, rising at the last close.
                   READY = touched it, today's low still over the EP day's low.
                   BUY   = the first 15-minute candle from READY on that closes over the 21 EMA and VWAP with today's low
                           still over the EP day's low: 276 trades, 26% won, +0.62R, +171R, worst drop 34R
                           (5-minute: +0.36R). Under the EP day's low first: no buy (not part of the rule).
  Stop = today's low at the buy. Exits: 1/3 at +10%, the rest breakeven, then a daily close under the 21 EMA.
  The last candle (3:45-4:00 PM) is no buy (the study's: that is a buy at the close).

The evening list is scanner/launch.py write_ep_pullback (setups/ep_pullback.json); radar/alerts.py find_epp reads it with
today's 1-minute chart; this module is the rule both the alerts and the tests use."""

CANDLE = 15          # minutes of the confirming candle (the user's choice after the test: 15)
LAST_WINDOW = 25     # 15-minute windows in a session (9:30-4:00 = 26); the 26th (3:45-4:00) is no buy

# ───────── Dec 14 2026: the TradingView script's rules the user took over (rows 14, 16 and 24 of the comparison) ─────────
# Today's EMA, live (the user, Dec 10 2026, VRDN Nov 17: "it has to use same day's 10 ema"; Dec 11: "intraday has to use
# live ema"): last night's daily EMA moved by the price now, the value the daily chart's line shows.
K10, K21, K50 = 2 / 11, 2 / 22, 2 / 51
M10_LAST_END = 60    # the 10 EMA next-morning buy: its last 5-minute candle ends 10:30 (minutes after 9:30)


def live_ema(level, price, k):
    """today's EMA at this price: its value at the last close moved by the price now"""
    return level + k * (price - level)


def trend_ok(c, trend):
    """every buy AFTER the EP day (10 EMA, 21 EMA, the gap-down zone's retest; the user, Dec 10-11 2026: "close above 50 ema
    for all of them", the 21 EMA over the 50 EMA): the buy candle closes over the daily 50 EMA and today's 21 EMA (live) is
    over today's 50 EMA (live; over last night's 50 EMA the 50 is rising). trend = (the 21 EMA, the 50 EMA) at the last
    close; None or a missing value = not checked. Not the gap day itself, and not a retest of an old resistance (the
    1-month base: CHYM Sep 24 - Oct 1 2026 was 8% under its 50 EMA)"""
    if not trend or not trend[0] or not trend[1]:
        return True
    e21, e50 = trend
    return c > e50 and live_ema(e21, c, K21) > live_ema(e50, c, K50)


def vwap_lows(bars):
    """today's VWAP and lowest low up to each 1-minute bar (bars: [(minute after 9:30, o, h, l, c, v)], sorted)"""
    cv = cpv = 0.0
    vw, lows, lo = [], [], float("inf")
    for m, o, h, l, c, v in bars:
        cv += v
        cpv += v * (h + l + c) / 3
        vw.append(cpv / cv if cv else c)
        lo = min(lo, l)
        lows.append(lo)
    return vw, lows


def check(bars, play, level, c0, l0, floor=None, now_min=None, candle=CANDLE, live=False, trend=None):
    """the state of one EP pullback today from its 1-minute bars.
    live (the 10 EMA play since Dec 14 2026): the touch is read against TODAY's 10 EMA, live (live_ema: a minute's low at or
    under the EMA at that minute's close), not its value at the last close; a close over the live EMA is the same as a close
    over last night's, so the buy candle's test does not change. trend = (21 EMA, 50 EMA) at the last close: trend_ok.
    play "10" or "21"; level = the EMA's value at the last close; c0 / l0 = the EP day's close / low; floor = the lowest buy
    (play 10: 1.25 ADR under c0, from the evening list); now_min = minutes since 9:30 now (None = the whole day is known: the tests).
    Returns {"ready": (minute, low so far) | None, "buy": (candle end minute, price, stop, vwap, candle start minute) | None,
    "off": True when the play broke the EP day's low before a buy (both plays since Dec 2 2026), "low": today's low so far, "vwap": the latest VWAP}"""
    bars = sorted(b for b in bars if b and b[0] is not None and 0 <= b[0] < 390)
    out = {"ready": None, "buy": None, "off": False, "low": None, "vwap": None}
    if not bars:
        return out
    if now_min is not None:                      # only finished minutes
        bars = [b for b in bars if b[0] < now_min]
        if not bars:
            return out
    vw, lows = vwap_lows(bars)
    out["low"], out["vwap"] = lows[-1], vw[-1]
    jt = next((j for j, b in enumerate(bars) if b[3] <= (live_ema(level, b[4], K10) if live else level)), None)   # the touch
    if jt is None:
        return out
    if play == "10":
        jd = next((j for j, b in enumerate(bars) if b[3] < c0), None)          # the dip under the EP day's close
        if jd is None:
            return out
        j0 = max(jt, jd)
    else:
        j0 = jt
    if lows[j0] < l0:                                                       # touched only after breaking the EP low
        out["off"] = True
        return out
    out["ready"] = (bars[j0][0], lows[j0])
    # the 15-minute windows that ended (now_min) and whose last bar is at or after READY
    last = {}
    for j, b in enumerate(bars):
        last[b[0] // candle] = j
    for w in sorted(last):
        if w >= LAST_WINDOW:
            break
        end = (w + 1) * candle
        if now_min is not None and now_min < end:
            break
        j = last[w]
        if j < j0:
            continue
        c = bars[j][4]
        if lows[j] < l0:
            out["off"] = True
            return out
        if c > level and c > vw[j] and c > lows[j] and (floor is None or c >= floor) and trend_ok(c, trend):
            out["buy"] = (end, c, lows[j], vw[j], w * candle)
            return out
    if lows[-1] < l0:
        out["off"] = True
    return out


def check10m(bars, level, yclose, l0, floor=None, trend=None, now_min=None, last_end=M10_LAST_END):
    """the 10 EMA play's NEXT-MORNING buy (the user, Dec 10 2026, AMTM Dec 9-10; in the radar since Dec 14 2026): yesterday
    touched its 10 EMA and closed back over it in the top half of its range, with no intraday 10 EMA buy (the evening list's
    p10 "cont"). BUY = the first 5-minute candle, ending by 10:30, that closes over yesterday's close, over the 10 EMA
    (level: its value at the last close; a close over it is a close over today's live one), over VWAP, not under the
    floor, with the trend (trend_ok); once. Off once today's low is under the EP day's low. Stop = today's low.
    Returns {"buy": (candle end minute, price, stop, vwap, candle start minute) | None, "off", "low", "vwap"}"""
    bars = sorted(b for b in bars if b and b[0] is not None and 0 <= b[0] < 390)
    out = {"buy": None, "off": False, "low": None, "vwap": None}
    if now_min is not None:
        bars = [b for b in bars if b[0] < now_min]
    if not bars:
        return out
    vw, lows = vwap_lows(bars)
    out["low"], out["vwap"] = lows[-1], vw[-1]
    last = {}
    for j, b in enumerate(bars):
        last[b[0] // GD_CANDLE] = j
    for w in sorted(last):
        end = (w + 1) * GD_CANDLE
        if end > last_end or (now_min is not None and now_min < end):
            break
        j = last[w]
        c = bars[j][4]
        if lows[j] < l0:
            out["off"] = True
            return out
        if c > yclose and c > level and c > vw[j] and (floor is None or c >= floor) and trend_ok(c, trend):
            out["buy"] = (end, c, lows[j], vw[j], w * GD_CANDLE)
            return out
    if lows[-1] < l0:
        out["off"] = True
    return out


ORB_MIN = 5          # the EP / power day's opening range: 9:30-9:35


def check_orb(bars, n=ORB_MIN, from_min=0, now_min=None):
    """the opening range breakout of an EP / power day (the user's entry: "enters only on a break of the 5-minute opening
    range high; stop under the day's low"; the TradingView script's 1+2b; in the radar since Dec 14 2026): the first finished
    1-minute candle, from 9:35 and from from_min on, that CLOSES over the high of the first n minutes.
    Returns {"orh": the range's high | None, "buy": (minute after the candle, close, the day's low so far, the candle's
    minute) | None}"""
    bars = sorted(b for b in bars if b and b[0] is not None and 0 <= b[0] < 390)
    if now_min is not None:
        bars = [b for b in bars if b[0] < now_min]
    rng = [b[2] for b in bars if b[0] < n]
    out = {"orh": max(rng) if rng and bars[-1][0] >= n - 1 else None, "buy": None}
    if out["orh"] is None:
        return out
    low = None
    for b in bars:
        low = b[3] if low is None else min(low, b[3])
        if b[0] >= max(n, from_min) and b[4] > out["orh"]:
            out["buy"] = (b[0] + 1, b[4], low, b[0])
            break
    return out


def hhmm(minute):
    """minutes after 9:30 -> "10:30" """
    t = 570 + minute
    return f"{t // 60:02d}:{t % 60:02d}"


# ───────── the 21 EMA play, the user's rule of Dec 2 2026 (HAWK Nov 25, DLTR Dec 1-2) ─────────
# "as long as gap was intact (its only for 21 ema touch)"; "if gap fills we dont wait for touch to 21 ema ... 1% is good for
# tolerance"; "5min next candle close above that candle would trigger"; "when i say gap fills its has two part higher high of
# that day, then highest part of body close or open"; "morning ends 1030"; "if no confluence ... before 10 am we still do 5min
# thing, instead of 15 min.. 15min is good for rest of the day"; a touch after 10:30 keeps the play for the next morning.
# Then (same day, after HAWK's 15-minute candles): "ready- means it touched 21 ema ... 5min candle whatever touched 21 ema
# thats the one for ready alert// and 15min candle i descibred is buy trigger" (a higher high + a close above the last touch
# candle's close); a live BUY when that candle starts by 10:30 ("ok"), later the end-of-day note. Then (DLTR Dec 1-2): "lets
# just apply it throughout the day so we have one rule" (a live BUY at any time) and "dec 2nd should be triggered as well
# (ready and buy) if 2 days in a row". Then: "930 candle itself is buy as well, bcs its kind of continuation ... its only
# for this kind of moves" and "we do only ... 1st touch 21 ema": the play = the first touch day and its next morning, then
# done. Then (ADMA Dec 1 2026: the 13:00 candle "didn't clear previous candle's high", the 14:00 candle "cleared everything"):
# the BUY candle has to CLOSE above the previous 15-minute candle's high; a close equal to it is no buy (PGNY Dec 2, 10:15).
# The next morning the 9:30-9:45 15-minute candle is a BUY when it comes back into the touch zone, makes a higher high
# than yesterday's last 15-minute candle and closes above yesterday's last touch candle's close (DLTR Dec 2: $143.35 at 9:45).
TOL21 = 1.0          # % over the 21 EMA (its value at the last close) that counts as a touch
# The gap retest (the user, Dec 3 2026, ZS: EP Nov 23, open 238.01; the gap top 218.10 = the highest high of the 10 sessions
# before the EP day (Nov 19); Nov 25 READY 9:50 (the 9:50 5-minute candle, low 219.04), BUY on the 11:00 15-minute candle:
# a close 218.68 above 10:45's high 218.37 and the last touch close 216.62, stop 214.54): check21 with the gap top as the
# level and no gap zone; the gap line = the close before the EP day (off under it). 2-year check (Dec 2024 - Dec 2026,
# 1-minute bars, scanner/probe_gapretest.py on test/ep-gap-retest, radar-data probe_gapretest.json): 457 buys, 22% won,
# +0.26R a trade (median -1R), +117R, worst drop 58R; the same stocks bought at the EP day's open -2.9%
TOLGR = 1.0          # % over the gap top that counts as a touch


def carry21(bars, level, gap_top):
    """yesterday (the first touch day) for the next morning's continuation buy: (the close of its last 15-minute candle in
    the touch zone, the high of its last 15-minute candle), or None (no touch in its bars). level = the 21 EMA that day"""
    bars = sorted(b for b in bars if b and b[0] is not None and 0 <= b[0] < 390)
    tol = level * (1 + TOL21 / 100)
    c = {}
    for b in bars:
        w = b[0] // CANDLE
        if w not in c:
            c[w] = [b[2], b[3], b[4]]
        else:
            c[w][0] = max(c[w][0], b[2]); c[w][1] = min(c[w][1], b[3]); c[w][2] = b[4]
    touch = [w for w in sorted(c) if c[w][1] <= tol or (gap_top is not None and c[w][1] <= gap_top)]
    if not touch:
        return None
    return (c[touch[-1]][2], c[max(c)][0])


def check_level15(bars, level, top, bottom, now_min=None, over=None):
    """the 15-minute buy of a base breakout's retest and of its undercut & reclaim (the user, Dec 4 2026: "15 mins buy i agree",
    like the EP 21 EMA play below, check21, "has to be above vwap as well, if not then 345 regular backup end of day one").
    level = the breakout level (the bodies' top: ANF 171.09); top = the zone's top a low has to reach (the retest: the zone top
    and the pullback's new low; the reclaim: the level itself); bottom = a low under it before a buy = off (the retest failed:
    too deep; 0 for the reclaim).
    TOUCH = a 15-minute candle whose low is at or under top. BUY = the first 15-minute candle after a touch candle that CLOSES
    above the high of the 15-minute candle before it, above the close of the last touch candle, above the level and above
    VWAP (at that candle's last minute). Not the 3:45-4:00 candle (the 3:45 PM "holding into the close" alert is the backup).
    Stop = the lowest low since the first touch.
    over = the 21 EMA when it sits at the breakout level (the retest's confluence): the buy candle must close above it too
    (the user, Dec 14 2026: "if tis retest of breakout level,then no needed", then "actually if both happens same time then
    we need 21 ema to be reclaim then we get alert for buy"); None = no such condition.
    Returns {"touch": (minute, low) | None, "buy": (end, price, stop, vwap, start, prev_high, last_touch) | None, "off", "low", "vwap"}"""
    bars = sorted(b for b in bars if b and b[0] is not None and 0 <= b[0] < 390)
    out = {"touch": None, "buy": None, "off": False, "low": None, "vwap": None}
    if now_min is not None:
        bars = [b for b in bars if b[0] < now_min]
    if not bars:
        return out
    vw, lows = vwap_lows(bars)
    out["low"], out["vwap"] = lows[-1], vw[-1]
    c = {}                                       # 15-minute candles: open, high, low, close, last bar index
    for j, b in enumerate(bars):
        w = b[0] // CANDLE
        if w not in c:
            c[w] = [b[1], b[2], b[3], b[4], j]
        else:
            c[w][1] = max(c[w][1], b[2]); c[w][2] = min(c[w][2], b[3]); c[w][3] = b[4]; c[w][4] = j
    done = [w for w in sorted(c) if now_min is None or (w + 1) * CANDLE <= now_min]
    last_touch, first = None, None
    for w in done:
        o, h, lo, cl, j = c[w]
        if bottom and lows[j] < bottom:          # under the zone before a buy: no retest today
            out["off"] = True
            return out
        prev = c.get(w - 1)
        if (last_touch is not None and prev is not None and w < LAST_WINDOW and cl > prev[1] and cl > last_touch
                and cl > level and cl > vw[j] and (over is None or cl > over)):
            out["buy"] = ((w + 1) * CANDLE, cl, lows[j], vw[j], w * CANDLE, prev[1], last_touch)
            return out
        if lo <= top:
            last_touch = cl
            if first is None:
                first = (next((b[0] for b in bars if b[0] // CANDLE == w and b[3] <= top), w * CANDLE), lo)
                out["touch"] = first
    if bottom and lows[-1] < bottom:
        out["off"] = True
    return out


def check21(bars, level, gap_top, gap_line, prior_low=None, now_min=None, carry=None, trend=None):
    """the 21 EMA play today from its 1-minute bars (the user, Dec 2 2026, HAWK Nov 25).
    level = the 21 EMA at the last close; gap_top = the gap zone's top (the high of the day before the EP day, capped at the
    EP day's low); gap_line = the close before the EP day (a trade under it = the gap filled: off); prior_low = the lowest
    low since an earlier touch day (DLTR Dec 1 -> Dec 2), for the stop.
    In range = a low within TOL21 % over the 21 EMA, or at or under gap_top.
    READY = the first 5-minute candle that touches (the alert as that candle closes; HAWK: the 9:40 candle, low 15.87).
    BUY = the first 15-minute candle after a touch that CLOSES above the high of the 15-minute candle before it (clears it)
    AND above the close of the last 15-minute candle that touched (ADMA Dec 1: 13:00 closed 13.11 under 12:45's high 13.12:
    no; 13:45 closed 13.05 = 13:30's high: no; 14:00 closed 13.18 over 13:45's high 13.11: BUY) (HAWK: 9:45 high 16.14 < 16.45 no; 10:00 high 16.18 but close
    15.93 under 16.12 no; 10:15 high 16.02 < 16.18 no; 10:30 high 16.23 > 16.02, close 16.14 > 15.98: BUY $16.14 at 10:45).
    A live BUY at any time of day (DLTR Dec 1: the 3:30 candle, $143.07 at 3:45).
    carry = carry21() of yesterday when yesterday was the first touch day: the 9:30-9:45 candle is then a BUY when it is in
    the touch zone itself, closes above the high of yesterday's last 15-minute candle and above yesterday's last touch
    candle's close (DLTR Dec 2: low 141.52, high 143.41 over 143.09, close 143.35 over 142.11: $143.35 at 9:45).
    Not the 3:45-4:00 candle. Stop = the lowest low since the first touch (an earlier touch day's low counts).
    trend = (21 EMA, 50 EMA) at the last close (Dec 14 2026): the BUY candle also passes trend_ok, else the check reads on.
    A 21 EMA touch buys only back over the 21 EMA (the user, Dec 14 2026: SLS, 21 EMA 15.04, low 14.41 on the 9:30 candle,
    BUY 14.76 on the 11:15 candle, 1.9% under it: "its not even above 21 ema"; "if its 21 ema touch then yes go live"):
    when the last touch candle touched the 21 EMA and not the gap zone, the buy candle must also CLOSE above the 21 EMA
    (level); the same for the next morning's 9:30 candle. A gap-zone touch is as before (its level is the gap).
    Returns {"ready": (minute, low, "gap" | "ema") | None, "buy": (end, price, stop, vwap, start, rule) | None,
    "off": the gap filled, "low", "vwap"}"""
    bars = sorted(b for b in bars if b and b[0] is not None and 0 <= b[0] < 390)
    out = {"ready": None, "buy": None, "off": False, "low": None, "vwap": None}
    if now_min is not None:
        bars = [b for b in bars if b[0] < now_min]
    if not bars:
        return out
    vw, lows = vwap_lows(bars)
    out["low"], out["vwap"] = lows[-1], vw[-1]
    tol = level * (1 + TOL21 / 100)
    inr = lambda lo: lo <= tol or (gap_top is not None and lo <= gap_top)
    isgap = lambda lo: gap_top is not None and lo <= gap_top
    jt = next((j for j, b in enumerate(bars) if inr(b[3])), None)
    if jt is None or lows[jt] < gap_line:
        out["off"] = lows[-1] < gap_line
        return out
    out["ready"] = (bars[jt][0], lows[jt], "gap" if isgap(lows[jt]) else "ema")
    c = {}                                       # 15-minute candles: open, high, low, close, last bar index
    for j, b in enumerate(bars):
        w = b[0] // CANDLE
        if w not in c:
            c[w] = [b[1], b[2], b[3], b[4], j]
        else:
            c[w][1] = max(c[w][1], b[2]); c[w][2] = min(c[w][2], b[3]); c[w][3] = b[4]; c[w][4] = j
    done = [w for w in sorted(c) if now_min is None or (w + 1) * CANDLE <= now_min]
    last_touch, last_gap = None, False
    for w in done:
        o, h, lo, cl, j = c[w]
        if lows[j] < gap_line:                   # the gap filled before a buy
            out["off"] = True
            return out
        if w == 0 and carry and inr(lo) and cl > carry[1] and cl > carry[0] and (isgap(lo) or cl > level) and trend_ok(cl, trend):     # the next morning's continuation
            stop = min(lows[j], prior_low) if prior_low else lows[j]
            out["buy"] = (CANDLE, cl, stop, vw[j], 0,
                          f"15-minute candle, the morning after the first touch: back in the touch zone (low {lo:.2f}), a close above the high of "
                          f"yesterday's last 15-minute candle ({cl:.2f} over {carry[1]:.2f}) and a close above yesterday's last touch candle's close ({carry[0]:.2f})")
            return out
        prev = c.get(w - 1)
        if last_touch is not None and prev is not None and w < LAST_WINDOW and cl > prev[1] and cl > last_touch \
                and (last_gap or cl > level) and trend_ok(cl, trend):          # a 21 EMA touch: back over the 21 EMA too (SLS Dec 14 2026); the trend (Dec 14 2026)
            stop = min(lows[j], prior_low) if prior_low else lows[j]
            out["buy"] = ((w + 1) * CANDLE, cl, stop, vw[j], w * CANDLE,
                          f"15-minute candle: a close above the previous candle's high ({cl:.2f} over {prev[1]:.2f}) and a close above the last touch candle's close ({last_touch:.2f})"
                          + ("" if last_gap else f" and above the 21 EMA ({level:.2f})"))
            return out
        if inr(lo):
            last_touch, last_gap = cl, isgap(lo)
    if lows[-1] < gap_line:
        out["off"] = True
    return out



# ───────── the gap-day retest, the user's rule of Dec 5 2026 (BOX Dec 2) ─────────
# "trigger when gap up day pulls back to base high in gap day, then we buy at 1st candle (5min) closing above the high of
# candle touched (or went below, or within percentage of gap)"; "i will stick with 5min on ep day itself, its fast moving
# days"; "no need for vwap on this trade, its specifically for ep/power day only/gap day.. only by 1030"; the zone "1month or
# 10 day, but it has to be true gap between opening price and that 10 day or 1month" (highest high and highest close, "same
# logic as we have for all retests"); "check we should go by adr%"; the buy: "5min candle clearing previous candle high, plus
# last touched candle's high.. very simple". The day after the EP day is the live gap retest above (check21, 15 minutes).
# BOX Dec 2 2026: opened $48.50 over its 10-day / 1-month high $47.58 (highest close $46.78), touched 9:40-9:50 (low $46.85
# at 9:45), BUY on the 9:55 candle $47.64 (a close over 9:50's high $47.43, the previous and the last touch candle), stop $46.85.
GD_CANDLE = 5        # minutes of the gap-day candles
CLEAR_15 = 15        # the days after the EP day: the BUY candle's 15-minute candle has not touched the zone (Dec 7 2026, SAIL)
GD_TOUCH_ADR = 0.25  # a low within this part of an ADR over a zone's highest high is a touch,
GD_TOUCH_MAX_PCT = 1.0  # but at most 1% over it (the user, Dec 5 2026, ZS Nov 23: a 6% ADR made the band 1.5%, the 10:10 low
                        # $223.35 a touch 1.5% over the zone; "even for 4 ADRs it would make 1%")
GD_DAY_TOUCH_MAX_PCT = 0.5   # ON THE GAP DAY at most 0.5% over it (Dec 14 2026: the TradingView script's GD touch tolerance, the
                             # user's "yes" to row 11 of the comparison); the days after the EP day keep the 1%
GD_LAST_END = 105    # the last gap-day buy candle ends at 11:15 (minutes after 9:30; the user, Dec 5 2026: 11:05, then ZS Nov 23
                     # "11:15 is the buy time": the 11:10-11:15 candle $221.21)


def touch_line(hi, adr, max_pct=GD_TOUCH_MAX_PCT):
    """the touch line over a zone's highest high: 0.25 ADR, at most max_pct % (1%; the gap day 0.5%: GD_DAY_TOUCH_MAX_PCT)"""
    return hi * (1 + min(GD_TOUCH_ADR * (adr or 0), max_pct) / 100)


def gap_windows(o, h, l, c, dates, end):
    """the unfilled gap-down areas of the 21 sessions up to `end` (included), BODY TO BODY (Dec 14 2026: the TradingView
    script's zone, the user's "yes" to row 10 of the comparison; the user, Dec 9 2026, IONQ: "lowest body to highest body
    empty space, wick ok"):
      a REAL gap down on day q: its high under the day before's low (AVAV Nov 11-12 2026: the wicks overlap, high $125.44
      over the low $123.84 = no gap);
      bottom = the gap-down day's body top (its open or close, the higher);
      top = the day before's body bottom (its open or close, the lower), cut down by the bodies of the days before it that
      reach into the space (walking back until a body bottom is at or under the gap day's body top; ZS: Nov 3's body 220.79
      cut into the Nov 4-5 gap -> $216.62-220.79);
      unfilled = no BODY from the gap day on reached that top (wicks may: IONQ EP Dec 3 2026, the Nov 13 gap $30.01-30.86).
    Until Dec 14 2026: up to the day before's LOW, unfilled = no HIGH since reached it (ZS $216.62-220.07).
    [(top, bottom, date of the gap-down day)]"""
    out = []
    for q in range(max(1, end - 19), end + 1):
        btop = float(max(o[q], c[q]))
        top = float(min(o[q - 1], c[q - 1]))
        if not (btop < top and float(h[q]) < float(l[q - 1])):
            continue
        for j in range(q - 2, max(q - 61, -1), -1):
            bb = float(min(o[j], c[j]))
            if bb <= btop:
                break
            top = min(top, bb)
        if max(float(max(o[k], c[k])) for k in range(q, end + 1)) < top:
            out.append((top, btop, str(dates[q])))
    return out


def zone_tag(name):
    """the zone in an alert's title (the user, Dec 5 2026: "i want it wording say 1 month, so i know its more important than
    lower time frame"): '1 MONTH' for the 1-month base, 'gap-down zone' for the lower one"""
    return "1 MONTH" if str(name).startswith("1 month") else ("gap-down zone" if str(name).endswith("gap-down") else str(name))


def base_zone(op, hi21, hc21, gaps, adr, max_pct=GD_TOUCH_MAX_PCT):
    """the zone the gap cleared, for both retests (the gap day and the days after the EP; the user, Dec 5 2026: "lowest is 1
    month base; anything lower than that has to have this kind of setup: clear gap zone as in PD/ZS"):
      the 1-month base (highest close - highest high of the last 21 sessions) when the open cleared its high;
      else the highest unfilled gap-down area of those 21 sessions under the open (gap_windows, body to body since Dec 14
      2026: ZS Nov 23 $216.62-220.79, the Nov 5 gap down);
      else none (no play).
    max_pct: the touch line's cap in % (1; the gap day 0.5: GD_DAY_TOUCH_MAX_PCT).
    [(highest high or the area's top, highest close or the area's bottom, name, touch line)]"""
    if op and hi21 and hc21 and op > hi21:
        return [(float(hi21), float(hc21), "1 month", touch_line(hi21, adr, max_pct))]
    g = [x for x in (gaps or []) if op and x[0] < op]
    if g:
        top, bot, d = max(g, key=lambda x: x[0])
        try:
            import datetime
            d = datetime.date.fromisoformat(d[:10]).strftime("%b %d").replace(" 0", " ")   # "Nov 5"
        except ValueError:
            pass
        return [(top, bot, f"{d} gap-down", touch_line(top, adr, max_pct))]
    return []


def is_gapdown(zone):
    """a base_zone zone that is a gap-down area (its name ends "gap-down"), not the 1-month base"""
    return str(zone[2]).endswith("gap-down")


def candles5(bars, size=GD_CANDLE):
    """{window: [open, high, low, close, [the 1-minute bars]]} of 5-minute candles (size: minutes, 15 for the study)"""
    c = {}
    for b in bars:
        w = b[0] // size
        if w not in c:
            c[w] = [b[1], b[2], b[3], b[4], [b]]
        else:
            c[w][1] = max(c[w][1], b[2]); c[w][2] = min(c[w][2], b[3]); c[w][3] = b[4]; c[w][4].append(b)
    return c


def touch_low(w, cd):
    """the candle's low that counts for a touch: every 5-minute candle's whole low, the 9:30 one too (Dec 14 2026: the
    TradingView script's rule, the user's "yes" to row 11 of the comparison; the user, Dec 12 2026, NAVN Dec 11: the 9:30
    candle dipped into the zone first and spiked after).
    Until Dec 14 2026 the 9:30 candle counted only after its high (the user, Dec 5 2026: "930 candle can be a touch but if
    it pulls down first then goes up" it is none: BIIB Dec 3 dipped to $271.00 in its first minutes, then ran to $295)"""
    return cd[2]


def check_zone5(bars, zones, pc=None, now_min=None, last_end=GD_LAST_END, carry=None, size=GD_CANDLE, hod_adr=None, adr=None, clear15=False, trend=None):
    """the 5-minute retest of the zones (base_zone: (highest high, highest close, name, touch line)), on the gap day
    (check_gapday5) and on the days after it (the live gap retest, eppgr_items; the user, Dec 5 2026: "buy lets do it same
    5min, and make sure it is clearing the zone").
    TOUCH = a 5-minute candle whose low (touch_low) is at or under a zone's touch line (the deepest zone it reached is the
    touched zone). BUY = the first 5-minute candle after a touch that CLOSES above the high of the candle before it, above the
    high of the last touch candle and above the touched zone's highest high (it clears the zone), ending by last_end.
    carry (the morning after the touch day) = (yesterday's last touch candle's high, yesterday's last 5-minute candle's high,
    the zone): the 9:30 candle itself is a BUY when it comes back into the touch zone and closes above both and the zone.
    pc = yesterday's close on the gap day: a trade under it before a buy = off (the gap filled).
    hod_adr, adr (study only; tried Dec 5 2026 and dropped: the 2-year check +0.22R a trade vs +0.33R): a BUY candle closing within hod_adr ADRs of the day's high so far
    (this candle's high included) is skipped (out["skipped"]) and the check reads on: a later touch, a later BUY (ZS Nov 25
    2026: 9:50 $223.53 was 0.29 ADR under the day's high $227.71, skipped; 10:35 $218.54 bought). Not the 9:30 continuation.
    clear15 (the days after the EP day, eppgr_items; the user, Dec 7 2026, SAIL: "that 5 minutes has to be a part of the
    15-minute candle that it didn't touch the zone, so it's away from the zone"): a BUY candle counts only when no 5-minute
    candle of its 15-minute candle (9:30, 9:45, 10:00 ...) up to it, itself included, touched a zone (SAIL Dec 7: 14:10-14:15
    closed $24.52 over 14:10's high, but 14:00-14:15 had touched the zone: no buy then); the check reads on.
    trend (the days after the EP day, Dec 14 2026) = (21 EMA, 50 EMA) at the last close: a BUY off a GAP-DOWN zone also passes
    trend_ok (the candle closes over the 50 EMA, today's 21 EMA over today's 50 EMA), else the check reads on; a BUY off the
    1-month base (an old resistance) needs no such test (the TradingView script, the user, Dec 13 2026, CHYM).
    Stop = the lowest low since the first touch (the gap day: since the open, the day's low).
    Only complete candles (now_min: the minutes after 9:30 that are out).
    Returns {"touch": (minute, low, zone) | None, "buy": (end, price, stop, start, prev_high, touch_high, zone) | None,
    "off", "low", "tlow": the lowest low since the first touch}"""
    bars = sorted(b for b in bars if b and b[0] is not None and 0 <= b[0] < 390)
    out = {"touch": None, "buy": None, "off": False, "low": None, "tlow": None, "skipped": []}
    if now_min is not None:
        bars = [b for b in bars if b[0] < now_min]
    if not bars or not zones:
        return out
    c = candles5(bars, size)
    done = [w for w in sorted(c) if now_min is None or (w + 1) * size <= now_min]
    low, tlow, touch, hod = None, None, None, None   # touch = (the last touch candle's high, its zone); hod = the day's high
    for w in done:
        o, h, lo, cl, _ = c[w]
        if (w + 1) * size > last_end:
            break                                # past the last buy candle: no buy today
        low = lo if low is None else min(low, lo)
        hod = h if hod is None else max(hod, h)
        if tlow is not None:
            tlow = min(tlow, lo)
        if pc and lo < pc:                       # the gap filled before a buy (this candle included)
            out.update(off=True, low=low, tlow=tlow)
            return out
        prev = c.get(w - 1)
        in15 = clear15 and any(touch_low(k, c[k]) is not None and any(touch_low(k, c[k]) <= z[3] for z in zones)
                               for k in range(w - w % (CLEAR_15 // size), w + 1) if k in c)
        if (touch is not None and prev is not None and cl > prev[1] and cl > touch[0] and cl > touch[1][0] and not in15
                and (not is_gapdown(touch[1]) or trend_ok(cl, trend))):
            if hod_adr and adr and (hod / cl - 1) * 100 / adr < hod_adr:
                out["skipped"].append((w * size, cl, hod))   # too close to the day's high: read on
            else:
                out.update(buy=((w + 1) * size, cl, tlow, w * size, prev[1], touch[0], touch[1]), low=low, tlow=tlow)
                return out
        tl = touch_low(w, c[w])
        hit = [z for z in zones if tl is not None and tl <= z[3]]
        if w == 0 and carry and hit and cl > carry[0] and cl > carry[1] and cl > carry[2][0] and (not is_gapdown(carry[2]) or trend_ok(cl, trend)):
            # the morning after the touch day: the 9:30 candle back in the touch zone closing above yesterday's highs
            out.update(touch=(0, tl, carry[2]), buy=(size, cl, lo, 0, carry[1], carry[0], carry[2]), low=low, tlow=lo)
            return out
        if hit:
            touch = (h, min(hit, key=lambda z: z[0]))
            if tlow is None:
                tlow = tl
            if out["touch"] is None:
                out["touch"] = (w * size, tl, touch[1])
    out.update(low=low if low is not None else min(b[3] for b in bars), tlow=tlow)
    return out


def check_gapday5(bars, zones, pc, now_min=None):
    """the gap day (radar/alerts.py find_gapday): check_zone5 by 11:05, off under yesterday's close; stop = the day's low"""
    r = check_zone5(bars, zones, pc=pc, now_min=now_min, last_end=GD_LAST_END)
    if r["buy"]:
        r["buy"] = r["buy"][:2] + (r["low"],) + r["buy"][3:]
    return r


def carry5(bars, zones, size=GD_CANDLE):
    """the touch day's last touch candle and last candle, for the next morning (check_zone5 carry): (the last touch candle's
    high, the last 5-minute candle's high, its zone), or None"""
    c = candles5(sorted(b for b in bars if b and 0 <= b[0] < 390), size)
    last = None
    for w in sorted(c):
        tl = touch_low(w, c[w])
        hit = [z for z in zones if tl is not None and tl <= z[3]]
        if hit:
            last = (c[w][1], min(hit, key=lambda z: z[0]))
    if not last or not c:
        return None
    return (last[0], c[max(c)][1], last[1])
