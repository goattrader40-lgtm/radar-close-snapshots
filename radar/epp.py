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


def check(bars, play, level, c0, l0, floor=None, now_min=None, candle=CANDLE):
    """the state of one EP pullback today from its 1-minute bars.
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
    jt = next((j for j, b in enumerate(bars) if b[3] <= level), None)          # the touch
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
        if c > level and c > vw[j] and c > lows[j] and (floor is None or c >= floor):
            out["buy"] = (end, c, lows[j], vw[j], w * candle)
            return out
    if lows[-1] < l0:
        out["off"] = True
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
TOL21 = 1.0          # % over the 21 EMA (its value at the last close) that counts as a touch
FAST_EMA = 30        # minutes after 9:30: a plain 21 EMA touch uses the 5-minute rule until 10:00, then the 15-minute rule
FAST_GAP = 60        # a touch in the gap zone: the 5-minute rule until 10:30; a trigger later = an end-of-day note only
C5 = 5


def check21(bars, level, gap_top, gap_line, prior_low=None, now_min=None):
    """the 21 EMA play today from its 1-minute bars.
    level = the 21 EMA at the last close; gap_top = the high of the day before the EP day (the gap zone runs from it down to
    that day's body top); gap_line = the close before the EP day (a trade under it = the gap filled: the play is off);
    prior_low = the lowest low since an earlier touch day (a late touch yesterday: DLTR Dec 1 -> Dec 2), for the stop.
    In range = a 1-minute low at or under the 21 EMA + TOL21 %, or at or under gap_top (the gap zone: "confluence").
    BUY = the 5-minute candle right after an in-range 5-minute candle closes above that candle's HIGH: in a gap-zone touch
    up to 10:30 (later = "late": the end-of-day note), in a plain 21 EMA touch up to 10:00; a plain touch after that = the
    15-minute candle closing over the 21 EMA and VWAP (not the 3:45-4:00 one).
    Stop = the lowest low since the first touch (today's low so far, or the earlier touch day's low if lower).
    Returns {"ready": (minute, low, "gap" | "ema") | None, "buy": (end minute, price, stop, vwap, start minute, rule) | None,
    "late": the same tuple for a gap-zone trigger after 10:30 | None, "off": the gap filled, "low", "vwap"}"""
    bars = sorted(b for b in bars if b and b[0] is not None and 0 <= b[0] < 390)
    out = {"ready": None, "buy": None, "late": None, "off": False, "low": None, "vwap": None}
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
    if jt is None:
        if lows[-1] < gap_line:
            out["off"] = True
        return out
    if lows[jt] < gap_line:
        out["off"] = True
        return out
    out["ready"] = (bars[jt][0], lows[jt], "gap" if isgap(lows[jt]) else "ema")
    # the candles (5 and 15 minutes) that ended
    def candles(n):
        c = {}
        for j, b in enumerate(bars):
            w = b[0] // n
            if w not in c:
                c[w] = [b[1], b[2], b[3], b[4], j]
            else:
                c[w][1] = max(c[w][1], b[2]); c[w][2] = min(c[w][2], b[3]); c[w][3] = b[4]; c[w][4] = j
        return {w: v for w, v in c.items() if now_min is None or (w + 1) * n <= now_min}
    c5, c15 = candles(C5), candles(CANDLE)
    events = []
    for w in sorted(c5):
        p = c5.get(w - 1)
        if p is None or not inr(p[2]) or c5[w][3] <= p[1]:
            continue
        end, j = (w + 1) * C5, c5[w][4]
        gap = isgap(p[2])
        if gap and end <= FAST_GAP:
            events.append((end, "buy", j, w * C5, "5-minute close above the gap-zone candle's high"))
        elif not gap and end <= FAST_EMA:
            events.append((end, "buy", j, w * C5, "5-minute close above the 21 EMA candle's high"))
        elif gap and end > FAST_GAP:
            events.append((end, "late", j, w * C5, "5-minute close above the gap-zone candle's high, after 10:30"))
    for w in sorted(c15):
        end, j = (w + 1) * CANDLE, c15[w][4]
        if w >= LAST_WINDOW or end <= FAST_EMA or j < jt:
            continue
        c = c15[w][3]
        if c > level and c > vw[j] and c > lows[j]:
            events.append((end, "buy", j, w * CANDLE, "15-minute close over the 21 EMA and VWAP"))
    for end, kind, j, start, rule in sorted(events):
        if lows[j] < gap_line:                  # the gap filled before the trigger
            out["off"] = True
            return out
        stop = min(lows[j], prior_low) if prior_low else lows[j]
        ev = (end, bars[j][4], stop, vw[j], start, rule)
        if kind == "buy":
            out["buy"] = ev
            return out
        if out["late"] is None:
            out["late"] = ev                    # keep looking: a plain 15-minute BUY can still come
    if lows[-1] < gap_line:
        out["off"] = True
    return out


def buy_point15(bars, end):
    """the user's buy point after a 5-minute trigger (Dec 2 2026: "buy point is 15min candle closing at high, meaning higher
    close ... but trigger/alert could be that 5 min"): the first 15-minute candle that closes higher than the 15-minute candle
    before it. At the trigger (end = minutes after 9:30): ("done", start, close, prior close) when the 15-minute candle that
    ended at or before the trigger already closed higher; else ("wait", None, None, the close to beat)"""
    c = {}
    for b in sorted(bars):
        if b[0] < end:
            c[b[0] // CANDLE] = b[4]
    ws = sorted(c)
    full = [w for w in ws if (w + 1) * CANDLE <= end]
    if len(full) >= 2 and c[full[-1]] > c[full[-2]] and (full[-1] + 1) * CANDLE == end:
        return ("done", full[-1] * CANDLE, c[full[-1]], c[full[-2]])
    return ("wait", None, None, c[full[-1]] if full else None)
