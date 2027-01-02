#!/usr/bin/env python3
"""DOWNTREND shorts, live (the user, Jan 1 2027: "i want those ema boucne fails only for ep/gob (mirror ones)", "everything else
is mirro of ep buys sell side.. and resistance zones,and brekaoutmirros", "plus chart patterns", "Build all of it").

The mirror of the buys, by the buys' own code: today's 1-minute bars are turned upside down (a price p becomes K / p) and
radar/epp.py reads them, so a bounce UP into a falling EMA that fails is the pullback DOWN to a rising EMA that is reclaimed.
The levels come from the evening (setups/downtrend.json row "pl", scanner/downtrend.py plays_of); prices there are the real ones.

  only the mirrored EP / GOB names (row epm):
    10   the first bounce to the 10 EMA within 10 sessions of the gap down   epp.check "10"    15-minute candle
    21   the first bounce to the 21 EMA (or the gap) within 30 sessions      epp.check21       15-minute candle
    50   the same on the 50 EMA (an addition: no buy of this kind exists)    epp.check21       15-minute candle
    gr   the bounce back to the base it gapped out of                        epp.check_zone5    5-minute candle
  every DOWNTREND name:
    rz   a resistance zone: the broken base low, or a broken support         epp.check_level15 15-minute candle
    bf ft tri pop  bear flag, flat bottom under a lone wick, descending triangle (a zone over the base low), the drop out of
         the consolidation; w3 = the 3rd (4th ...) touch of a flat low, a heads-up
    s3   a SETUPS name (3-SETUPS mirrored) under its own short point
  START DAY DOWN (start(), key startdn; the user, Jan 1 2027: "starts day where we catch new downtrend days", "Add step 1 and 4"): the live
  START DAY alert mirrored, any liquid stock; a heads-up, phone and portal as START DAY.
    bl   the base low itself (the list's own short point): under it AND under the 5-minute opening range low, from 9:35 (the user's
         entry; the user, Jan 2 2027: "Fix all of them")
  the gap day itself (gapday(); the user, Jan 2 2027), any liquid stock: pw / ep = POWER DAY / EPISODIC PIVOT mirrored, from 9:35;
  gb / g3 = GAP OUT OF BASE and its 3-minute range break, SHORTS names, from 9:31; rgd / gd = the gap-day retest, until 11:15

The job is radar/shorts.py: its own file (radar-data shorts.json) and its own view of the Alerts tab ("Short alerts"); the buy side's job,
file and boxes do not know it (the user, Jan 2 2027: "i dont want you mess antyhing in this current alert and alert boxes").
Keys: SYM:dnr<play> = READY, a heads-up (the level touched); SYM:dns<play> = SHORT, a trigger. One line for one stock a check:
two levels failing together are one alert that names both. The portal only, no phone push.
In its box (holding): an EMA / gap short while its stop is not reached; a zone or a pattern while under its level too."""
import concurrent.futures
import datetime

import epp

FETCH_PCT = 5.0        # a name's chart is read when the price, or today's high, is within this % under a level
MAX_FETCH = 60         # charts a run; the ones left over go first in the next run
OVER_LOW = 1.3         # 30%+ over the 52-week low, mirrored: at least 1.3x under the 52-week high
LATE = 30              # minutes: a short whose candle closed longer ago (the stock's chart was not read then) is not sent
MIN_ADR = 4.0          # flat bottoms, triangles and their touches (the flat tops' number)
SAME = 0.005           # a pattern level within 0.5% of the list's short point is that short point: the page alerts it
NAME = {"10": "10 EMA", "21": "21 EMA", "50": "50 EMA", "gr": "GAP ZONE", "rz": "RESISTANCE"}
STACKED = ("Down", "Turn down", "Rejected", "Resting")
K = 1e4
ROWS = {"date": None, "rows": [], "gap": {}, "sw": {}}
GAP = 5.0              # the gap-down heads-ups (the user, Jan 1 2027): the gap-ups' own numbers
NONEWS_GAP = 8.0       # ... with no news of its own, and for a stock still over its 50 EMA
POWER_GAP = 10.0


def F(p):
    return None if p is None else K / p


def flip(bars):
    """1-minute bars upside down; the volume is weighted so their VWAP is the real VWAP turned over"""
    return [(m, K / o, K / l, K / h, K / c, v * (h + l + c) / 3) for m, o, h, l, c, v in bars if min(o, h, l, c) > 0]


def load(path):
    """setups/downtrend.json into ROWS"""
    import json
    d = json.load(open(path))
    ROWS.update(date=d.get("date"), rows=d.get("rows") or [], gap=d.get("gap") or {}, sw=d.get("sw") or {})


def names(syms, n=12):
    """the tickers of a combined alert's title: the first n, then how many more"""
    return ", ".join(syms[:n]) + (f", +{len(syms) - n} more" if len(syms) > n else "")


def tagged(items, n=12):
    """a combined gap-down alert's title, as the gap-ups' NEWS GAPS: [(ticker, 1-month word)], under the 1-month low first, then under the
    lowest close: "CRM BELOW 1M LOW, COIN BELOW 1M CLOSE, NOW" """
    o = sorted(items, key=lambda x: {"BELOW 1M LOW": 0, "BELOW 1M CLOSE": 1}.get(x[1], 2))
    return names([s + (" " + t if t.startswith("BELOW") else "") for s, t in o], n)


def base_words(px, w, r):
    """the base low broken or not, for every stock: the list's own short point, else the lowest low of 20 sessions"""
    sp = (r or {}).get("short_point")
    lv = sp or (w[8] if len(w) > 8 else None)
    return ((" · on DOWNTREND" if r else "") + (f"{',' if r else ' ·'} {'short point' if sp else 'base low'} ${lv:.2f} " + ("broken" if px < lv else "not broken") if lv else ""))


def m1_low(px, w):
    """(the title's 1-month word, its text): the gap-ups' ABOVE 1M HIGH / CLOSE, mirrored"""
    t = "BELOW 1M LOW" if px < w[3] else "BELOW 1M CLOSE" if px < w[4] else "ABOVE 1M"
    return t, f"1 month (21 sessions): lowest close ${w[4]:.2f}, low ${w[3]:.2f}"


def watched(r):
    """a row whose short points are live: stacked down, or a START DAYS / SETUPS name (a new turn is not stacked yet)"""
    return bool(r.get("trend") in STACKED or r.get("sd") or r.get("s3"))


def start(live, doc, now, sent, bars_of):
    """START DAY DOWN, live: radar/alerts.py find_start mirrored, on the same numbers (launch.json rules: your START DAYS boxes). A stock that
    closed over its 21 or 50 EMA after an uptrend (ROWS sw) trades under its 21 EMA, down 1 ADR+ (or 4%+ with 0.8 ADR+, mirrored) and your
    day-change number, on your volume pace, under the low of any violent green candle of the last 5 sessions, under your N-day lowest
    close, in the bottom half of today's range and under its 5-minute opening range low. From 9:36, once a day"""
    out, R = [], doc.get("rules") or {}
    if (now.hour, now.minute) < (9, 36) or not (str(live.get("session") or "") > str(ROWS["date"])):
        return out
    high = {r["symbol"]: r.get("high_52w") for r in ROWS["rows"]}
    for sym, w in ROWS["sw"].items():
        q = live["rows"].get(sym)
        if f"{sym}:startdn" in sent or not q or len(q) < 6 or q[0] is None or q[1] is None or q[4] is None or q[1] <= -99:
            continue
        price, chg, rv = q[0], q[1], q[4]
        e21, e50, adr, green, over200, rs_n, rs_lv, first, rc, lc, wt, tv = w
        down = 100 * (1 / (1 + chg / 100) - 1)                       # the same move on the upside-down chart (-4.8% = +5%)
        move = down >= R.get("start_adr", 1) * adr or ("start_pct" in R and down >= max(R["start_pct"], R.get("start_pct_adr", 0.8) * adr))
        srv = R.get("list_start_rv", R.get("start_rv", 1))
        if not (price < e21 and move and rv >= (max(R.get("reclaim_rv", 1), srv) if rc else srv) and (not green or price < green)) \
                or (lc and not price < lc) or down < (R.get("list_start_chg") or 0):
            continue
        h52 = high.get(sym) or (ROWS["gap"].get(sym) or [None] * 6)[5]
        if h52 and price > h52 / (1 + R.get("list_start_low52", 30) / 100):
            continue
        reset = bool(rs_n and rs_lv and price < rs_lv and price < e50 and rv >= R.get("reset_rv", 1))
        if not first and not reset:
            continue
        nowm = now.hour * 60 + now.minute - 570
        b = [x for x in bars_of(sym) if x[0] < nowm]
        orl, hi, lo = min((x[3] for x in b if x[0] < 5), default=None), max((x[2] for x in b), default=None), min((x[3] for x in b), default=None)
        if not orl or not price < orl or price > (hi + lo) / 2:
            continue
        out.append((f"{sym}:startdn", f"{sym} START DAY DOWN: " + ("back under its 21 EMA after a failed start down" if rc else f"the strong down day after its turn of {d_(wt)}" if wt
                    else "under its 21 EMA after an uptrend"),
                    f"{chg:+.1f}% ({down / adr:.1f} ADR) · vol {rv:.1f}x for the time of day · ${price:.2f} under the 21 EMA ${e21:.2f} (the last close's), "
                    + (f"under the 50 EMA ${e50:.2f} too" if price < e50 else f"still over the 50 EMA ${e50:.2f}: the close under it is the confirmation")
                    + f" · under the 5-min opening range low ${orl:.2f} · stop: today's high ${hi:.2f} ({100 * (hi / price - 1) / adr:.1f} ADR)"
                    + (f" · under the green candle's low ${green:.2f}" if green else "") + (f" · under its lowest close of {R.get('list_start_hc')} days ${lc:.2f}" if lc else "")
                    + (f" · NEW DOWNTREND after a reset: {rs_n} higher lows, now under the last one ${rs_lv:.2f}" if reset else ""), "high", tv))
    return out


def on_list(sym):
    """' · on DOWNTREND (GAP DOWN), short point $x broken' of a listed stock's row, or None"""
    return next((r for r in ROWS["rows"] if r["symbol"] == sym and watched(r)), None)


def early(live, doc, now, sent, earn_from, news_of, own_news, rank=lambda sym: ""):
    """EARLY GAP DOWN, 9:31-9:34 every minute: radar/alerts.py find_early and find_early_lists, mirrored. A liquid stock (ROWS
    gap) opening 5%+ down: under its 50 EMA = an EP gap (10%+: a power-day gap); back under both the 50 EMA and the 200 SMA =
    a catalyst gap; still over its 50 EMA only with news of its own, or 8%+ down; a DOWNTREND name always when it trades under
    its open. 30%+ over the 52-week low, mirrored. [(key, title, msg, prio, tv)]"""
    out = []
    for sym, w in ROWS["gap"].items():
        q = live["rows"].get(sym)
        if f"{sym}:earlydn" in sent or not q or len(q) < 6 or not q[5] or not q[0] or q[1] is None:
            continue
        price, chg, rv, op = q[0], q[1], q[4], q[5]
        gap = (op / (price / (1 + chg / 100)) - 1) * 100
        if gap > -GAP or price > w[5] / OVER_LOW:
            continue
        c0, e50, s200 = w[:3]
        r = on_list(sym)
        was = [n for n, m in (("50 EMA", e50), ("200 SMA", s200)) if m and c0 > m]
        under, both = price < e50, price < e50 and (not s200 or price < s200)
        nw = own_news((doc.get("_code_news") or {}).get(sym))
        what = ("power-day gap" if under and gap <= -POWER_GAP else "catalyst gap" if both and was else "EP gap" if under
                else "big gap over its 50 EMA" if gap <= -(GAP if nw else NONEWS_GAP) else "on DOWNTREND" if r and price < op else None)
        if not what:
            continue
        ern = q[6] if len(q) > 6 else None
        earn = bool(ern and earn_from <= ern <= now.timestamp() + 3600)
        nk, ntx, ntag = (None, "", "") if earn else news_of(doc, sym)
        m1t, m1d = m1_low(op, w)
        out.append((f"{sym}:earlydn", f"{sym} EARLY GAP DOWN {gap:+.1f}%: {what}" + (" on earnings" if earn else " on news" if nk == "own" else
                    " (sector news, no earnings)" if nk == "sector" else " (no news found)") + f" · OPENED {m1t}",
                    f"gap {gap:+.1f}% · ${price:.2f} ({chg:+.1f}%)" + (f" · {'news' if nk == 'own' else 'sector news'}{ntag}: {ntx}" if nk else "")
                    + (f" · was over its {' & '.join(was)}, now under" if was and both else f" · {'under' if under else 'over'} its 50 EMA ${e50:.2f}")
                    + (f" · {'under' if price < s200 else 'over'} its 200 SMA ${s200:.2f}" if s200 and not (was and both) else "")
                    + base_words(price, w, r) + rank(sym) + f" · {m1d}" + (f" · vol {rv:.1f}x so far (rough: the opening auction)" if rv else "")
                    + " · a heads-up only: its SHORT alerts follow if it meets them", "default", w[7], gap))
    out.sort(key=lambda a: a[5])
    return [a[:5] for a in out]


def d_(day):
    try:
        return datetime.date.fromisoformat(str(day)[:10]).strftime("%b %-d")
    except ValueError:
        return str(day)


def levels(r):
    """{play: the price a bounce has to reach} of one row"""
    pl, out = r.get("pl") or {}, {}
    g = pl.get("gap") or {}
    for q, e in (("10", "e10"), ("21", "e21"), ("50", "e50")):
        if g.get(e):
            out[q] = g[e]["level"] / (1 if q == "10" else 1 + epp.TOL21 / 100)
            if q == "21" and g.get("gt"):
                out[q] = min(out[q], g["gt"])
    if g.get("gr"):
        out["gr"] = min(z["tol"] for z in g["gr"])
    if pl.get("rz"):
        out["rz"] = pl["rz"]["touch"]
    return out


def read(play, r, bars, nowm, price, op, yesterday):
    """one play today: {"ready": (minute, high, text) | None, "short": dict | None, "off": text | None}"""
    out = {"ready": None, "short": None, "off": None}
    g, fb = (r.get("pl") or {}).get("gap") or {}, flip(bars)
    if not fb:
        return out
    buy = rule = None
    if play == "10":
        p = g["e10"]
        x = epp.check(fb, "10", F(p["level"]), F(g["c0"]), F(g["h0"]), floor=F(p["ceil"]), now_min=nowm)
        lv, where = p["level"], f"the falling 10 EMA ${p['level']:.2f}"
        if x["ready"]:
            out["ready"] = (x["ready"][0], K / x["ready"][1])
        if x["buy"]:
            end, px, st, vw, start = x["buy"]
            buy, rule = (end, start, px, st), f"under the 10 EMA ${lv:.2f} and VWAP ${K / vw:.2f}"
        if x["off"]:
            out["off"] = f"over the gap-down day's high ${g['h0']:.2f}"
        need = f"a 15-minute candle closing under ${lv:.2f} and VWAP"
    elif play in ("21", "50"):
        p = g["e" + play]
        lv, gt = p["level"], g.get("gt") if play == "21" else None
        carry = None
        if p.get("cont"):
            carry = yesterday(p["cont"]["date"], play, lambda b: epp.carry21(flip(b), F(p["cont"]["level"]), F(gt)))
        x = epp.check21(fb, F(lv), F(gt), F(g["pc"]), prior_low=F(p.get("thi")), now_min=nowm, carry=carry)
        where = f"the falling {play} EMA ${lv:.2f}"
        if x["ready"]:
            out["ready"] = (x["ready"][0], K / x["ready"][1])
            if x["ready"][2] == "gap":
                where = f"the gap ${gt:.2f}-${g['gb']:.2f}"
        if x["buy"]:
            end, px, st, vw, start, _ = x["buy"]
            buy, rule = (end, start, px, st), f"under the candle before it, under {where}"
        if x["off"]:
            out["off"] = f"the gap filled, over ${g['pc']:.2f}"
        need = f"a 15-minute candle closing under the low of the one before it and under ${lv:.2f}"
    elif play == "gr":
        zs = [z for z in g["gr"] if not (op and op >= z["level"])]       # an open at or over the zone: no retest today
        if not zs:
            out["off"] = "opened at or over the gap zone"
            return out
        zones = [(F(z["level"]), F(z["hc"]), z["name"], F(z["tol"])) for z in zs]
        ct, carry = next((z["cont"] for z in zs if z.get("cont")), None), None
        if ct:
            carry = yesterday(ct["date"], "gr", lambda b: epp.carry5(flip(b), zones))
        x = epp.check_zone5(fb, zones, now_min=nowm, last_end=385, carry=carry, clear15=True)
        z0 = x["buy"][6] if x["buy"] else x["touch"][2] if x["touch"] else zones[0]
        where = f"the {z0[2]} base it gapped out of, ${K / z0[0]:.2f}-${K / z0[1]:.2f}"
        if x["touch"]:
            out["ready"] = (x["touch"][0], K / x["touch"][1])
        if x["buy"]:
            end, px, st, start = x["buy"][:4]
            prior = max((z["thi"] for z in zs if z.get("thi")), default=0)
            buy, rule = (end, start, px, min(st, F(prior)) if prior else st), f"under the candle before it, under {where}"
        need = f"a 5-minute candle closing under the low of the one before it and under ${K / z0[0]:.2f}"
    else:
        z = r["pl"]["rz"]
        lv, e21, adr = z["level"], r.get("ema21"), r.get("adr_pct") or 5.0
        over = F(e21) if z["kind"] == "base" and e21 and z["wick"] * (1 - adr / 100) <= e21 <= lv * (1 + adr / 100) else None
        x = epp.check_level15(fb, F(lv), F(z["touch"]), F(z["off"]), now_min=nowm, over=over)
        lo, hi = sorted((lv, z["wick"]))
        where = (f"the base low it broke {d_(z['from'])}" if z["kind"] == "base" else f"the support it broke {d_(z['from'])} (tested {z['tests']} times)") \
            + f", ${lo:.2f}-${hi:.2f}"
        if x["touch"]:
            out["ready"] = (x["touch"][0], K / x["touch"][1])
        if x["buy"]:
            end, px, st, vw, start = x["buy"][:5]
            buy, rule = (end, start, px, st), f"under the candle before it, under {where} and VWAP ${K / vw:.2f}"
        if x["off"]:
            out["off"] = f"through the zone, over ${z['off']:.2f}"
        need = f"a 15-minute candle closing under the low of the one before it, under ${lv:.2f} and VWAP"
    out.update(where=where, need=need)
    if buy:
        end, start, px, st = buy
        mins = end - start
        out["short"] = dict(at=end, price=K / px, stop=K / st, level=None if play != "rz" else r["pl"]["rz"]["level"], where=where,
                            text=f"the {epp.hhmm(start)}-{epp.hhmm(end)} {mins}-minute candle closed ${K / px:.2f} {rule}")
    return out


def gates(r, price, sma=True):
    """30%+ over the 52-week low and over the 200 SMA, mirrored"""
    if r.get("high_52w") and price > r["high_52w"] / OVER_LOW:
        return False
    return not (sma and r.get("sma200") and price >= r["sma200"])


def patterns(r, q, orl):
    """the chart patterns of one row at this price: [(key, title, text, level)]"""
    pl, sym, out = r.get("pl") or {}, r["symbol"], []
    price, rv, op, sp, cl = q[0], q[4], q[5] if len(q) > 5 else None, r.get("short_point"), r["close"]
    adr = r.get("adr_pct") or 0
    st3 = r.get("s3") or {}
    own = lambda lv: bool(sp and lv <= sp * (1 + SAME))                       # noqa: E731  the list's short point: the base low alert
    vol = f" · vol {rv:.1f}x for the time of day" if rv is not None else ""
    days = lambda x: ", ".join("-".join(d_(y) for y in str(v).split("/")) for v in x)       # noqa: E731
    b = pl.get("bf")
    if b and b["s"] == "ready" and price < b["level"]:
        out.append((f"{sym}:dnsbf", "BEAR FLAG", f"${price:.2f} under yesterday's low ${b['level']:.2f} · flag: {b['n']} candles up from the low"
                    f" ${b['top']:.2f} ({d_(b['since'])}), volume {b['vol']:.2f}x" + vol, b["level"]))
    if sp and cl > sp > price and rv is not None and not (b and b["s"] == "ready" and abs(b["level"] / sp - 1) < SAME):      # its bear flag names the same level
        lo, fl = orl(), pl.get("flat")
        if lo and price < lo:
            out.append((f"{sym}:dnsbl", "BASE LOW" + (f" ({r['pattern']})" if r.get("pattern") else ""), f"${price:.2f} under ${sp:.2f} and the 5-min opening range low ${lo:.2f}"
                        + (f" · flat base low, {fl['n']} touches of ${fl['level']:.2f}-${fl['edge']:.2f}" if fl else "") + vol + f" · {r.get('why') or ''}", sp))
    b = pl.get("ft")
    if b and adr >= MIN_ADR and not own(b["level"]) and cl >= b["level"] > price:
        out.append((f"{sym}:dnsft", "FLAT BOTTOM", f"${price:.2f} under the flat bottom ${b['level']:.2f}-${b['edge']:.2f}, {b['n']} tries: {days(b['days'])}" + vol, b["level"]))
    b = pl.get("tri")
    if b and adr >= MIN_ADR and not own(b["level"]) and cl >= b["level"] > price and rv is not None and rv >= 1:
        lo = orl()
        if lo and price < lo:
            out.append((f"{sym}:dnstri", f"DESCENDING TRIANGLE, {b['n']} touches", f"${price:.2f} under the flat low ${b['level']:.2f}-${b['edge']:.2f} ({days(b['days'])};"
                        f" lower highs {', '.join(f'${v:.2f}' for v in b['highs'])}) and the 5-min opening range low ${lo:.2f}" + vol, b["level"]))
    b = pl.get("pop")
    if b and op and op < b["level"] and price <= b["level"] and op < cl:
        out.append((f"{sym}:dnspop", "DROP OUT OF THE CONSOLIDATION", f"opened ${op:.2f} under yesterday's tight candle and the falling 10 and 21 EMA (${b['level']:.2f}), now ${price:.2f}" + vol, b["level"]))
    if st3.get("level") and (st3.get("away") or 0) >= 0 and not own(st3["level"]) and price < st3["level"] <= cl and not st3["setup"].startswith("Drop out"):
        out.append((f"{sym}:dnss3", f"SETUPS {st3['sec']}: {st3['setup']}", f"${price:.2f} under ${st3['level']:.2f}" + vol, st3["level"]))
    return out


def find(live, now, sent, state, bars_of, day_bars_of, fast=False):
    """this check's new alerts [(key, title, msg, prio, tv)]; state["dn"] keeps the shorts of the day, state["lost"] / ["back"]
    what left its box"""
    nowm = now.hour * 60 + now.minute - 570
    if not ROWS["rows"] or nowm < 5 or not (str(live.get("session") or "") > str(ROWS["date"])):
        return []
    memo, rows, out = state.setdefault("dn", {}), live["rows"], []
    shorts, off, seen = memo.setdefault("shorts", {}), memo.setdefault("off", {}), memo.setdefault("yday", {})
    t = f"{now:%H:%M}"
    want, todo = [], []
    for r in ROWS["rows"]:
        sym, q = r["symbol"], rows.get(r["symbol"])
        if not watched(r) or not (r.get("pl") or r.get("s3")) or not q or not q[0]:
            continue
        hi = q[7] if len(q) > 7 and q[7] and nowm >= 15 else q[0]             # Yahoo's day high is yesterday's until 9:45
        lv = {p: x for p, x in levels(r).items() if f"{sym}:dns{p}" not in sent and f"{sym}:{p}" not in off
              and gates(r, q[0], sma=p == "rz" and not r.get("sd"))
              and (f"{sym}:dnr{p}" in sent or (not fast and max(q[0], min(hi, 2 * q[0])) >= x / (1 + FETCH_PCT / 100)))}
        if lv:
            want.append((r, q, lv))
        if not fast:
            todo.append((r, q))
    left = set(memo.get("left") or [])
    want.sort(key=lambda w: (not any(f"{w[0]['symbol']}:dnr{p}" in sent for p in w[2]), w[0]["symbol"] not in left,
                             min(x / w[1][0] for x in w[2].values())))
    if not fast:
        memo["left"] = [w[0]["symbol"] for w in want[MAX_FETCH:]]
    want = want[:MAX_FETCH]
    with concurrent.futures.ThreadPoolExecutor(4) as ex:
        charts = dict(zip([w[0]["symbol"] for w in want], ex.map(bars_of, [w[0]["symbol"] for w in want])))

    def yday(sym):
        def get(day, play, fn):                                  # what yesterday's touch left, worked out once a day
            k = f"{sym}:{play}"
            if k not in seen:
                b = day_bars_of(sym, day)
                if not b:
                    return None
                seen[k] = fn(b)
            return seen[k]
        return get
    for r, q, lv in want:
        sym, bars, hot, near = r["symbol"], charts.get(r["symbol"]), [], []
        if not bars:
            continue
        for p in lv:
            x = read(p, r, bars, nowm, q[0], q[5] if len(q) > 5 else None, yday(sym))
            if x["short"]:
                hot.append((p, x))
            elif x["off"]:
                off[f"{sym}:{p}"] = x["off"]
                if f"{sym}:dnr{p}" in sent:
                    state.setdefault("lost", {})[f"{sym}:dnr{p}"] = {"at": t, "price": round(q[0], 2), "why": x["off"]}
            elif x["ready"] and f"{sym}:dnr{p}" not in sent:
                near.append((p, x))
        adr, tv = r.get("adr_pct") or 5.0, r.get("tv") or sym
        g = (r.get("pl") or {}).get("gap") or {}
        gap = f" · gapped down {d_(g['ep'])}, {g.get('days')} sessions ago" if g and any(p != "rz" for p, _ in hot + near) else ""
        if hot:
            # a stop already traded since the candle, or the candle is long past: no alert, the play is done
            hot = [(p, x) for p, x in hot if q[0] < x["short"]["stop"] and nowm - x["short"]["at"] <= LATE
                   or off.update({f"{sym}:{p}": "its stop was hit before the check, or its candle is long past"})]
        if hot:
            p0, s0 = hot[0][0], hot[0][1]["short"]
            stop = max(x["short"]["stop"] for _, x in hot)
            risk = 100 * (stop / s0["price"] - 1)
            key = f"{sym}:dns{p0}"
            out.append((key, f"{sym} DOWNTREND SHORT - " + " + ".join(NAME[p] for p, _ in hot) + f" ${s0['price']:.2f}",
                        f"the bounce failed: {s0['text']}" + "".join(f" · and under {x['short']['where']}" for _, x in hot[1:])
                        + f" · stop ${stop:.2f}, the bounce's high: risk {risk:.1f}% = {risk / adr:.1f} ADR" + gap, "high", tv))
            shorts[key] = dict(stop=round(stop, 4), level=s0["level"], at=t)
            for p, _ in hot:                                     # one alert for them all; their READY lines make room
                state["sent"].append(f"{sym}:dns{p}")
            for p in NAME:
                if f"{sym}:dnr{p}" in sent and any(p == h for h, _ in hot):
                    state.setdefault("lost", {})[f"{sym}:dnr{p}"] = {"at": t, "price": round(q[0], 2), "why": "fired"}
        if near:
            p0, x0 = near[0]
            key = f"{sym}:dnr{p0}"
            out.append((key, f"{sym} DOWNTREND SHORT READY - " + " + ".join(NAME[p] for p, _ in near),
                        f"bounced to {x0['where']} at {epp.hhmm(x0['ready'][0])} (high ${x0['ready'][1]:.2f})" + "".join(f" and to {x['where']}" for _, x in near[1:])
                        + f" · now ${q[0]:.2f} · the short: {x0['need']} · stop: the bounce's high" + gap, "default", tv))
            for p, _ in near:
                state["sent"].append(f"{sym}:dnr{p}")
    for r, q in todo:
        sym = r["symbol"]
        if len(q) < 5 or not gates(r, q[0], sma=not r.get("sd")):       # a new turn can still be over its 200 SMA
            continue
        box = {}

        def orl(s=sym):
            if s not in box:
                b = [x for x in bars_of(s) if x[0] < 5]
                box[s] = min((x[3] for x in b), default=None)
            return box[s]
        if f"{sym}:dnsbl" in sent:
            new = []
        else:                                            # one pattern a day, and the base low after it
            one = any(f"{sym}:dns{x}" in sent for x in ("bf", "ft", "tri", "pop", "s3"))
            new = [a for a in patterns(r, q, orl) if a[0].endswith(":dnsbl") or not one]
        if new:
            key, what, text, lv = new[0]
            i = next((i for i, a in enumerate(out) if a[0].startswith(f"{sym}:dns")), None)
            if i is not None:                                    # one alert a stock a check: the failed bounce's, which names this too
                a = out[i]
                out[i] = (a[0], a[1], a[2] + f" · also {what}: {text}", *a[3:])
                state["sent"].append(key)
                continue
            out.append((key, f"{sym} DOWNTREND SHORT - {what} ${q[0]:.2f}", text + f" · {q[1]:+.1f}%" + " · stop: the day's high", "high", r.get("tv") or sym))
            shorts[key] = dict(stop=None, level=lv, at=t)
        w = (r.get("pl") or {}).get("w3")
        if w and (r.get("adr_pct") or 0) >= MIN_ADR and w["level"] <= q[0] <= w["edge"] and f"{sym}:dnrw3" not in sent:
            n = w["n"] + 1
            nth = f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"
            out.append((f"{sym}:dnrw3", f"{sym} DESCENDING TRIANGLE: {nth} touch", f"${q[0]:.2f} in the flat low ${w['level']:.2f}-${w['edge']:.2f}"
                        f" ({', '.join(d_(x) for x in w['days'])}, today) · lower highs {', '.join(f'${v:.2f}' for v in w['highs'])} · the short is under ${w['level']:.2f}",
                        "default", r.get("tv") or sym))
    return out


def gapday(live, doc, now, sent, state, bars_of, H):
    """the gap day itself, the buys' rules on the upside-down prices (a 5% gap up = 4.8% down). H: alerts.py's numbers and helpers.
    POWER DOWN DAY / EPISODIC PIVOT DOWN (alerts.py find), GAP DOWN OUT OF BASE (find_gob), GAP DAY RETEST (find_gapday)"""
    nowm = now.hour * 60 + now.minute - 570
    if nowm < 1 or not (str(live.get("session") or "") > str(ROWS["date"])):
        return []
    R, memo, out, t = doc.get("rules") or {}, state.setdefault("dn", {}), [], f"{now:%H:%M}"
    shorts, off, gapped = memo.setdefault("shorts", {}), memo.setdefault("off", {}), set(memo.get("gapped") or [])
    lost, rows = state.setdefault("lost", {}), live["rows"]

    def add(key, title, msg, tv, prio="high", **s):
        out.append((key, title, msg, prio, tv))
        if s:
            shorts[key] = dict(dict(stop=None, level=None, at=t), **s)
    low_of = lambda b, n: min((x[3] for x in b if x[0] < n), default=None)           # noqa: E731
    for r in ROWS["rows"]:                                                             # GAP DOWN OUT OF BASE, 9:31 on
        g, sym = (r.get("pl") or {}).get("gb"), r["symbol"]
        q = rows.get(sym)
        if not g or not watched(r) or not q or len(q) < 6 or not q[0] or not q[5] or q[4] is None:
            continue
        price, chg, rv, op, lv, k1, k3 = q[0], q[1], q[4], q[5], g["level"], f"{sym}:dnsgb", f"{sym}:dnsg3"
        if not (r["close"] >= lv > op) or (r.get("ema50") and op >= r["ema50"]) or not gates(r, price, sma=False):
            continue
        gapped.add(sym)
        for k in (k1, k3):                                                             # the 9:50 volume check: under 1x = out
            s = shorts.get(k)
            if s and 20 <= nowm <= 60 and not s.get("checked"):
                s["checked"] = True
                if rv < R.get("gob_rv", 1) and not s.get("out"):
                    s["out"], lost[k] = True, {"at": t, "price": round(price, 2), "why": f"volume {rv:.1f}x at 9:50, under 1x: out"}
        if price >= lv or (rv < R.get("gob_rv", 1) and nowm >= 20):
            continue
        w = ROWS["gap"].get(sym)
        base = f"opened ${op:.2f}, {100 * (op / lv - 1):+.1f}% under its base low ${lv:.2f} ({g['pattern']})"
        tail = f" · now ${price:.2f} ({chg:+.1f}%) · vol {rv:.1f}x for the time of day" + H["rank"](sym)
        if k1 not in sent:
            m1 = m1_low(op, w) if w else None
            add(k1, f"{sym} GAP DOWN OUT OF BASE" + (f" · OPENED {m1[0]}" if m1 else ""), base + tail + (f" · {m1[1]}" if m1 else "")
                + " · the entry: under the 3-minute opening range low, the stop its high; out at 9:50 if the volume pace isn't 1x", r.get("tv") or sym, level=lv)
        if nowm >= 3 and k3 not in sent and rv >= R.get("gob_rv", 1):
            b = [x for x in bars_of(sym) if x[0] < min(nowm, 3)]
            lo, hi = low_of(b, 3), max((x[2] for x in b), default=None)
            if lo and hi and price < lo:
                add(k3, f"{sym} GAP DOWN OUT OF BASE: 3-min low broke ${price:.2f}", f"${price:.2f} under the 3-minute opening range low ${lo:.2f} · stop ${hi:.2f}, its high: risk"
                    f" {100 * (hi / price - 1):.1f}% = {100 * (hi / price - 1) / (r.get('adr_pct') or 5):.1f} ADR · " + base + tail, r.get("tv") or sym, stop=hi, level=lv)
    for sym, w in ROWS["gap"].items():
        q = rows.get(sym)
        if not q or len(q) < 6 or not q[0] or not q[5] or q[1] is None or q[1] <= -99:
            continue
        price, chg, rv, op, (c0, e50, s200, lo21, lc21, h52) = q[0], q[1], q[4], q[5], w[:6]
        prev = price / (1 + chg / 100)
        fg, fd = 100 * (prev / op - 1), 100 * (prev / price - 1)                       # the gap and the move, upside down
        if fg < H["EP_GAP"]:
            continue
        gapped.add(sym)
        if nowm < 5 or rv is None or price < H["EP_MIN_PRICE"] or rv < H["EP_RV"]:
            continue
        gap, kp, ke = 100 * (op / prev - 1), f"{sym}:dnspw", f"{sym}:dnsep"
        if price < e50 and price < lc21 and price <= h52 / OVER_LOW and kp not in sent:
            power = rv >= R.get("power_rv", 4) and fg >= R.get("power_gap", 8) and fd >= R.get("power_chg", 10)
            orl = low_of(bars_of(sym), 3) if op >= lc21 and (power or ke not in sent) else None
            if (power or ke not in sent) and (op < lc21 or (orl and price < orl)):
                ern = q[6] if len(q) > 6 else None
                earn = bool(ern and H["earn_from"] <= ern <= now.timestamp() + 3600)
                nk, ntx, ntag = (None, "", "") if earn else H["news_of"](doc, sym)
                m1t, m1d = m1_low(price, w)
                was = [n for n, m in (("50 EMA", e50), ("200 SMA", s200)) if m and c0 > m and price < m]
                add(kp if power else ke, f"{sym} " + ("POWER DOWN DAY" if power else "EPISODIC PIVOT DOWN") + (" on earnings" if earn else "") + f" · {m1t}",
                    f"{chg:+.1f}% · gap {gap:+.1f}% · vol {rv:.1f}x for the time of day · ${price:.2f} under its 21-day closing low ${lc21:.2f}"
                    + (f" (opened over it) and its 3-minute opening range low ${orl:.2f}" if op >= lc21 else "") + f" · {m1d}"
                    + (f" · was over its {' & '.join(was)}, now under" if was else "") + H["rank"](sym)
                    + (f" · {'news' if nk == 'own' else 'sector news'}{ntag}: {ntx}" if nk else "") + " · stop: the day's high", w[7], level=min(e50, lc21))
        ks, kr, zs = f"{sym}:dnsgd", f"{sym}:dnrgd", None                              # the retest of the base it gapped out of, by 11:15
        if nowm <= epp.GD_LAST_END + epp.GD_CANDLE and ks not in sent and f"{sym}:gd" not in off and op < e50 and op >= H["EP_MIN_PRICE"] and price <= h52 / OVER_LOW:
            zs = epp.base_zone(F(op), F(lo21), F(lc21), [(F(a), F(b), d) for a, b, d in (w[9] if len(w) > 9 else [])], w[6])
        if not zs or (kr not in sent and price < F(max(z[3] for z in zs)) / (1 + FETCH_PCT / 100)):
            continue
        b = [x for x in bars_of(sym) if x[0] < nowm]
        x = epp.check_gapday5(flip(b), zs, F(prev), now_min=nowm) if b else None
        if not x:
            continue
        zt = lambda z: f"its {z[2].replace('gap-down', 'gap-up')} zone ${K / z[0]:.2f}-${K / z[1]:.2f}"              # noqa: E731
        if x["off"]:
            off[f"{sym}:gd"] = "the gap filled"
            if kr in sent:
                lost[kr] = {"at": t, "price": round(price, 2), "why": f"the gap filled, over ${prev:.2f}"}
        elif x["buy"] and nowm - x["buy"][0] <= LATE and price < K / x["buy"][2]:
            end, px, st, start, _, _, z = x["buy"]
            px, st = K / px, K / st
            v = [y for y in b if y[0] < end]
            vw = sum(y[5] * (y[2] + y[3] + y[4]) / 3 for y in v) / max(1, sum(y[5] for y in v))
            add(ks, f"{sym} GAP DAY RETEST SHORT ${px:.2f}" + (" · OVER VWAP" if px >= vw else ""), f"the bounce failed: the {epp.hhmm(start)}-{epp.hhmm(end)} 5-minute candle closed ${px:.2f}"
                f" under the candle before it and under {zt(z)} · opened ${op:.2f} (gap {gap:+.1f}%) · stop ${st:.2f}, today's high: risk {100 * (st / px - 1):.1f}%"
                f" = {100 * (st / px - 1) / (w[6] or 5):.1f} ADR · VWAP ${vw:.2f}" + (": still OVER it (weaker)" if px >= vw else ": under it") + f" · vol {rv:.1f}x", w[7], stop=st)
            if kr in sent:
                lost[kr] = {"at": t, "price": round(price, 2), "why": "fired"}
        elif x["touch"] and kr not in sent and nowm <= epp.GD_LAST_END:
            m, hi, z = x["touch"]
            add(kr, f"{sym} GAP DAY RETEST READY", f"bounced to {zt(z)} on the {epp.hhmm(m)} 5-minute candle (high ${K / hi:.2f}) · opened ${op:.2f} (gap {gap:+.1f}%) · now ${price:.2f}"
                f" · the short: a 5-minute candle closing under the low of the one before it and under ${K / z[0]:.2f}, by {epp.hhmm(epp.GD_LAST_END)} · stop: today's high · off over"
                f" yesterday's close ${prev:.2f}", w[7], "default")
    memo["gapped"] = sorted(gapped)
    return out


def holding(live, state, t):
    """today's shorts in their box: out at the stop (for the day) or back over the level; back in when under it again"""
    lost, back = state.setdefault("lost", {}), state.setdefault("back", {})
    for key, s in (state.get("dn") or {}).get("shorts", {}).items():
        q = (live.get("rows") or {}).get(key.split(":")[0])
        if not q or not q[0] or s.get("out"):
            continue
        px = {"at": t, "price": round(q[0], 2)}
        if s["stop"] and q[0] >= s["stop"]:
            s["out"] = True
            lost[key] = dict(px, why=f"its stop ${s['stop']:.2f} was hit")
            back.pop(key, None)
        elif s["level"] and q[0] >= s["level"]:
            lost.setdefault(key, dict(px, why=f"back over ${s['level']:.2f}"))
        elif key in lost:
            del lost[key]
            back[key] = px
