"""The Watchlist's BULL FLAG list (the user, Dec 8 2026; TEST, not live). Their words: "build me wl that shows bull flag forming
stocks ... and trigger day right away"; "it has to be at least 3 days"; "it doesnt have to be text book ... as long as it makes
lower highs and drifting down ... and volume is quiet"; "sometimes top is not part of the flag, sometimes it is ... depends on
drift"; "it has to advance first"; "if U closes above today's high tomorrow its buy point, so we should have U on list today";
"im only interested in stocks that ready day its over 50 ema and 200 sma"; "only for trending stocks 21 ema over 50, 50 over
200"; "you stick with radar rules for stocks we choose ... and we stick with 5+ adrs". Their examples:
  U (Unity) Dec 2 - Dec 7 2026: advance Nov 20 low 44.54 -> Dec 2 top 53.97 (a red candle, part of the flag), Dec 3 and Dec 4
    lower highs / lows on 0.6-0.8x volume on the 10 EMA: Ready Dec 4 (buy point 51.73 = Dec 4's high), Ready again Dec 7
    (closed 50.45 under 51.73).
  AMC Nov 27 - Dec 4 2026 (to see the pattern; at $3 it is under the radar's $10): top Nov 27 3.27 (red, 0.42x), highs 3.17,
    3.11, 3.11 (Dec 1 no lower low, still in the channel), 3.08; Dec 4 closed 3.29 over Dec 3's high 3.08: the trigger day.

The rule on the close of day i (the Ready day):
  stocks   the radar's stock rules (scanner/settings.json "standard": $10+, $700M+ market cap, 700K+ shares and $20M+ a day,
           30%+ over the 52-week low, over the 50 EMA) with an ADR of 5%+ (MIN_ADR)
  trend    the 21 EMA over the 50 EMA over the 200 SMA, the close over the 50 EMA and the 200 SMA
  advance  the top = the latest swing high (over the day before's high) of the last MAX_DAYS sessions that no later day went
           over (U Dec 2 53.97, not its Nov 9 54.26); from the lowest low of the ADV_LOOK sessions before it to
           the top at least ADV_ADR ADRs (U 3.3, AMC 3.0)
  flag     the candles drifting down from the top: the top itself counts when it closed red (under its open: U Dec 2, AMC
           Nov 27), a green top is the advance's last candle; then every day after it. At least MIN_CANDLES (3) candles.
           No day's high more than STEP_ADR ADR over the day before's; lower highs on at least half of the days after the top and lower lows on at least half (an equal low inside the
           channel is fine: AMC Dec 1); the close today under the top day's close; no deeper than MAX_DEPTH_ADR ADRs from the
           top to the flag's lowest low
  quiet    the days after the top at or under VOL_AVG x the 20-day average volume (the one before each day), on average
  riding   today's close within RIDE_ADR ADR of the 10 or the 21 EMA; no close in the flag more than half an ADR under
           the 21 EMA (the agreed bull flag's guard; U Nov 20 2026 closed 44.75, 0.75 ADR under its 21 EMA 46.71: out)
  buy      today's high; the trigger = a trade over it the next session (the live alert, radar/alerts.py find_bullflag), the
           trigger day = a close over it
"""
import datetime
import json
import os

import numpy as np

MIN_ADR = 5.0          # "we stick with 5+ adrs"
MIN_CANDLES = 3        # "at least 3 flag moving candles", the top included when it is red
MIN_DEPTH_ADR = 1.25   # Ready only 1.25+ ADRs deep (the agreed bull flag's 1.25-4; the user, Dec 8 2026, ELVN 1.1: "needs one more day")
BIG_RED_ADR = 1.0      # a one-day flush: a flag candle down 1 ADR+ (open-to-close or close-to-close) ...
FLUSH_SHARE = 0.75     # ... that is 75%+ of the flag's whole drop = a dump, not a drift (the user, Dec 8 2026: BHVN Dec 3 77%,
                       # RPD Dec 7 76% "not a flag"; FROG 73%, CRWD 65%, ZS 65%, KSS 62%, NXPI 61%, OKTA 57% stay: "the only 3 thats not flag")
OLD_LOOK = 63          # the top day rejected at an older high (the user, Dec 8 2026, ZETA Dec 3: "this movement its not a flag"; the
OLD_NEAR = 0.01        # agreed flag: "a high that only retests an older top is the 2nd try of a flat top, no pole", ARM May 6): its high
REJECT_BODY_ADR = 0.5  # within 1% of the highest high of the 3 months before (to 3 sessions before it), closed red half an ADR+ under
REJECT_LOW = 0.2       # its open, in the bottom 20% of its range. ZETA: 38.65 vs 38.80 Nov 13, -0.73 ADR, at 7%. U Dec 2 stays (-0.15 ADR, mid-range)
SPIKE_ADR = 1.0        # the spike has to hold: when the top (or the day before it) was a green day up 1 ADR+ close-to-close, no close
                       # under that day's low (the user, Dec 8 2026, "not a flag": CRWD Dec 3 +13.5% then 245.47 < 259.67, ENTG Dec 3
                       # +11.1% then 152.73 < 155.48, NXPI, OKTA, ZS "same"; PRCT Dec 3 +8.9% and ELVN Dec 2 +8.5% still over it: stay)
FORMING_CANDLES = 2    # Forming = 2 flag candles, every other rule passing (the user, Dec 8 2026: "forming ... at least 2"; U Dec 3)
MAX_DAYS = 22          # the top at most this many sessions back (the agreed bull flag's 5 to 22 sessions)
ADV_LOOK = 10          # the advance: the lowest low of the 10 sessions before the top
ADV_ADR = 3.0          # ... to the top, at least 3 ADRs
MAX_DEPTH_ADR = 4.0    # the agreed bull flag's deepest (1.25-4 ADRs; no minimum here: "doesnt have to be text book")
VOL_AVG = 1.1          # the agreed bull flag's quiet drift (APLD 0.82x, AEHR 0.81x; not APPN 1.17x)
RIDE_ADR = 1.0         # riding the 10 or 21 EMA
UNDER21_ADR = 0.5      # no close more than half an ADR under the 21 EMA in the flag (the agreed bull flag, Nov 1 2026)
STEP_ADR = 0.25        # a day's high at most this many ADRs over the day before's (a drift, not a bounce)


def ema(x, n):
    k, out, e = 2.0 / (n + 1), np.empty(len(x)), float(x[0])
    for j, v in enumerate(x):
        e = float(v) * k + e * (1 - k)
        out[j] = e
    return out


def flag_at(o, h, l, c, v, e10, e21, e50, s200, adr, i, need=None):
    """the bull flag on the close of day i (the arrays of one stock), or None. adr = the ADR in % for every day"""
    if i < 60 or not (adr[i] == adr[i]) or adr[i] <= 0:
        return None
    if not (e21[i] > e50[i] > s200[i] > 0 and c[i] > e50[i] and c[i] > s200[i]):
        return None
    a = adr[i] / 100 * c[i]                                       # one ADR in $
    t = None                                                     # the top: the latest swing high nothing after it went over
    for k in range(i - 1, max(1, i - MAX_DAYS) - 1, -1):
        if h[k] >= h[k + 1:i + 1].max() and h[k] > h[k - 1]:
            t = k
            break
    if t is None:
        return None
    top_in = c[t] < o[t]                                         # a red top is a flag candle
    old = h[max(0, t - OLD_LOOK):max(0, t - 3)]                  # rejected at an older high: a failed try, not a flag
    if old.size and abs(h[t] / old.max() - 1) <= OLD_NEAR and o[t] - c[t] >= REJECT_BODY_ADR * a \
            and c[t] - l[t] <= REJECT_LOW * (h[t] - l[t]):
        return None
    if any(c[k] > o[k] and c[k] - c[k - 1] >= SPIKE_ADR * a and c[i] < l[k] for k in (t - 1, t)):
        return None                                              # the spike given back: a failed push, not a flag
    n = (i - t) + (1 if top_in else 0)
    if n < (need or MIN_CANDLES):
        return None
    s0 = max(0, t - ADV_LOOK)
    pl = s0 + int(np.argmin(l[s0:t]))                            # the advance's low
    adv = (h[t] - l[pl]) / a
    if adv < ADV_ADR:
        return None
    d = range(t + 1, i + 1)                                      # the days after the top
    if any(h[k] > h[k - 1] + STEP_ADR * a for k in d):           # drifting: no day's high over the day before's (a little)
        return None
    lh = sum(1 for k in d if h[k] < h[k - 1])
    ll = sum(1 for k in d if l[k] < l[k - 1])
    m = i - t
    if 2 * lh < m or 2 * ll < m or c[i] >= c[t]:
        return None
    low = float(l[t:i + 1].min())
    depth = (h[t] - low) / a
    if depth > MAX_DEPTH_ADR:
        return None
    for k in range(t if top_in else t + 1, i + 1):               # no one-day flush: one red candle that is most of the drop
        drop = max(o[k] - c[k], c[k - 1] - c[k]) / a
        if drop >= BIG_RED_ADR and drop >= FLUSH_SHARE * depth:
            return None
    rv = [v[k] / v[k - 20:k].mean() for k in d if k >= 20 and v[k - 20:k].mean() > 0]
    vavg = float(np.mean(rv)) if rv else None
    if vavg is None or vavg > VOL_AVG:
        return None
    if min(abs(c[i] - e10[i]), abs(c[i] - e21[i])) > RIDE_ADR * a:
        return None
    if any(c[k] < e21[k] - UNDER21_ADR * adr[k] / 100 * c[k] for k in range(t, i + 1)):   # the agreed flag's guard
        return None
    return dict(top=round(float(h[t]), 2), top_i=t, top_in=bool(top_in), candles=n, adv_low=round(float(l[pl]), 2), adv_i=pl,
                adv_adr=round(float(adv), 1), adv_pct=round(100 * (h[t] / l[pl] - 1), 1), depth_adr=round(float(depth), 1), depth=float(depth),
                vol=round(vavg, 2), buy=round(float(h[i]), 2), low=round(low, 2))


def is_ready(f):
    """Ready = 3+ flag candles AND 1.25+ ADRs deep (the agreed bull flag's depth); a flag short of either is Forming"""
    return bool(f and f["candles"] >= MIN_CANDLES and f["depth"] >= MIN_DEPTH_ADR)


def stock_rows(st, e10, i):
    """this stock's BULL FLAG read on day i: ('ready', flag: 3+ candles) / ('trig' or 'tried', the flag of the day before) /
    ('forming', flag: 2 candles, no buy point yet) / None"""
    o, h, l, c, v = st.o, st.h, st.l, st.c, st.v
    f = flag_at(o, h, l, c, v, e10, st.ema21, st.ema50, st.sma200, st.adr, i, need=FORMING_CANDLES)
    if is_ready(f):
        return "ready", f
    p = flag_at(o, h, l, c, v, e10, st.ema21, st.ema50, st.sma200, st.adr, i - 1) if i > 0 else None
    if is_ready(p) and h[i] > p["buy"]:
        return ("trig" if c[i] > p["buy"] else "tried"), p
    if f:
        return "forming", f
    return None


def write(path, A, cal, S):
    """setups/bullflag.json for the Watchlist's BULL FLAG list and the live alert (radar/alerts.py find_bullflag):
    rows: symbol -> {s: forming (2 candles, no buy point) / ready / trig (closed over yesterday's high: the trigger day) / tried (traded over, closed back under),
    the flag's numbers, close, adr}. A Ready row's buy = tonight's high, tomorrow's trigger"""
    today, rows = cal[-1], {}
    SA = dict(S, min_adr=MIN_ADR, big_min_adr=MIN_ADR)     # 5%+ for every stock, a $100B+ company too
    for s, a in A.items():
        st = a.st
        i = len(st.dates) - 1
        if st.dates[i] != today or i < 61:
            continue
        r = stock_rows(st, a.e10, i)
        if not r:
            continue
        kind, f = r
        if not st.standard(i if kind in ("ready", "forming") else i - 1, SA):      # the radar's stock rules on the Ready day
            continue
        f = dict(f, s=kind, close=round(float(st.c[i]), 2), high=round(float(st.h[i]), 2), adr=round(float(st.adr[i]), 1),
                 top_date=st.dates[f.pop("top_i")], adv_date=st.dates[f.pop("adv_i")])
        f.pop("depth", None)
        if kind != "ready":
            f["chg"] = round(100 * (st.c[i] / st.c[i - 1] - 1), 1)
        rows[s] = f
    with open(path, "w") as fh:
        json.dump(dict(date=today, made_at=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                       rules=dict(min_adr=MIN_ADR, min_candles=MIN_CANDLES, max_days=MAX_DAYS, adv_adr=ADV_ADR,
                                  max_depth_adr=MAX_DEPTH_ADR, vol_avg=VOL_AVG, ride_adr=RIDE_ADR), rows=rows),
                  fh, separators=(",", ":"))
    n = {k: sum(1 for r in rows.values() if r["s"] == k) for k in ("forming", "ready", "trig", "tried")}
    print(f"bull flag: {n['forming']} forming, {n['ready']} ready, {n['trig']} triggered today, {n['tried']} tried and closed back under")


def history(A, cal, S, days, out):
    """a test tool (nothing live reads it): every Ready / trigger day of the last `days` sessions on the whole scan, with each
    found stock's bars for the charts and how it went (the highest high of the 20 sessions after the Ready day vs the buy
    point; failed = a close under the Ready day's low within 5 sessions after a trigger)"""
    SA = dict(S, min_adr=MIN_ADR, big_min_adr=MIN_ADR)     # 5%+ for every stock, a $100B+ company too
    ev, bars = [], {}
    for s, a in A.items():
        st = a.st
        n = len(st.dates)
        if n < 80:
            continue
        hit = False
        for i in range(max(61, n - days), n):
            if st.dates[i] not in cal[-days:] or not st.standard(i, SA):
                continue
            f = flag_at(st.o, st.h, st.l, st.c, st.v, a.e10, st.ema21, st.ema50, st.sma200, st.adr, i, need=FORMING_CANDLES)
            if not is_ready(f):
                continue
            j = i + 1
            trig = bool(j < n and st.h[j] > f["buy"])
            ev.append(dict(sym=s, date=st.dates[i], top_date=st.dates[f["top_i"]], adv_date=st.dates[f["adv_i"]],
                           **{k: v for k, v in f.items() if not k.endswith("_i")},
                           next=st.dates[j] if j < n else None, traded_over=trig if j < n else None,
                           closed_over=bool(j < n and st.c[j] > f["buy"]) if j < n else None,
                           best20=round(100 * (st.h[j:j + 20].max() / f["buy"] - 1), 1) if trig else None,
                           failed=bool((st.c[j:j + 6] < st.l[i]).any()) if trig else None))
            hit = True
        if hit:
            k0 = max(0, n - days - 60)
            bars[s] = [[st.dates[k], *(round(float(x[k]), 2) for x in (st.o, st.h, st.l, st.c)), int(st.v[k]),
                        round(float(a.e10[k]), 2), round(float(st.ema21[k]), 2), round(float(st.ema50[k]), 2),
                        round(float(st.sma200[k]), 2)] for k in range(k0, n)]
    with open(out, "w") as fh:
        json.dump(dict(date=cal[-1], days=days, events=ev, bars=bars), fh, separators=(",", ":"))
    print(f"bull flag history: {len(ev)} Ready days on {len(bars)} stocks in {days} sessions")


if __name__ == "__main__":
    import argparse
    import sys
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import launch
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", required=True)
    ap.add_argument("--stocks")
    ap.add_argument("--out", required=True)            # tonight's file (as the evening scan writes it)
    ap.add_argument("--history")                       # + the test history
    ap.add_argument("--days", type=int, default=60)
    x = ap.parse_args()
    A_, _g, _gs, cal_, S_ = launch.load(x.bars, x.stocks)
    write(x.out, A_, cal_, S_)
    if x.history:
        history(A_, cal_, S_, x.days, x.history)
