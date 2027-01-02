#!/usr/bin/env python3
"""The SHORT side's own alert job (the user, Jan 2 2027: "i dont want you mess antyhing in this current alert and alert boxes..i thought
you are creating new tabs for alert for short,and their tabs").

  python3 radar/shorts.py <live.json> <launch.json> <shorts.json> --down <downtrend.json> [--fast] [--premarket F] [--codenews F]
  python3 radar/shorts.py --pre <premarket_live.json> <launch.json> <shorts.json> <codegrade.json> <themes.json> <stocks.json> --down F [--premarket F]

Runs after the buy side's job has sent and published its own (radar/day.py), with its own record (radar-data shorts.json: sent,
items, lost, back, dn) and its own view on the portal (Alerts > Short alerts). It reads alerts.py and newsgap.py for their numbers and
words and writes nothing of theirs: alerts.json, its boxes, caps, group moves and voice never see a short.
The rules: radar/dnshort.py. --pre: NEWS GAP DOWN, 9:20-9:30 (newsgap.py's NEWS GAP mirrored; the user, Jan 1 2027).
Phone: the gap-down heads-ups and START DAY DOWN, as the gap-ups and START DAY; the SHORT and READY alerts are on the portal only."""
import datetime
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alerts  # noqa: E402
import dnshort  # noqa: E402
import newsgap  # noqa: E402

PATTERN = ("bl", "bf", "ft", "tri", "pop", "s3")       # several pattern shorts in one check = one pop-up that names them
ORDER = ("dnspw", "dnsep", "dnsg3", "dnsgb", "dnsgd")     # one stock, several alerts in one check: the first of these pops up
DN_ORDER = {"BELOW 1M LOW": 0, "BELOW 1M CLOSE": 1, "ABOVE 1M": 2}
kind = lambda key: key.split(":", 1)[-1]


def arg(name):
    return sys.argv[sys.argv.index(name) + 1] if name in sys.argv else None


def load(path, empty):
    try:
        return json.load(open(path))
    except Exception:
        return empty


def state_of(path, today):
    s = load(path, {})
    return s if s.get("date") == today else {"date": today, "sent": [], "items": [], "lost": {}, "back": {}}


def rank_of(doc):
    w = {**(doc.get("ep_watch") or {}), **(doc.get("watch") or {})}
    return lambda sym: f" · theme {alerts.gtext(w[sym])}" if sym in w else ""


def find_newsdown(pm_rows, doc, news, themes, sent=(), avg_vol=None, pm845=None):
    """the NEWS newsgap.GAP heads-up mirrored: [((key, title, msg, prio, tv), its line in the combined alert, low priority?)]: under the
    1-month low first, then the biggest gap"""
    avg_vol, pm845, out = avg_vol or {}, pm845 or {}, []
    watch = {**(doc.get("ep_watch") or {}), **(doc.get("watch") or {})}        # its RS, theme, rank and place in it
    mem = {t["theme"]: (t.get("members") or "").split() for t in themes if t.get("theme")}
    for sym, w in dnshort.ROWS["gap"].items():
        q = pm_rows.get(sym)
        if f"{sym}:newsdn" in sent or not q or q[0] is None or q[1] is None or q[1] > -newsgap.GAP:
            continue
        row, r8 = news.get(sym) or {}, newsgap.read_845(pm845.get(sym))
        nw = (r8[1] if r8[0] == "own" else "") if r8 else alerts.own_news(row)
        if nw and r8 and alerts.ANALYST_845.search(nw.split(":")[0]):
            nw = nw.rstrip(".") + alerts.analyst_why(row, nw)
        if not nw and q[1] > -newsgap.NONEWS_GAP:
            continue
        last, chg, tag = q[0], q[1], " (8:45)" if r8 else ""
        sect, label = (r8[1] if r8 and r8[0] == "sector" else ""), str(row.get("catalyst") or "").strip()
        vp, cgr, r = newsgap.vol_pct(q, avg_vol.get(sym)), newsgap.code_grade(row), dnshort.on_list(sym)
        (m1t, m1d), rank = dnshort.m1_low(last, w), newsgap.rank_rs(watch[sym]) if sym in watch else ""
        same, d5, d3 = [], [], []
        for th, m in mem.items():
            got = sorted((pm_rows[x][1], x) for x in m if x != sym and pm_rows.get(x) and pm_rows[x][1] is not None and pm_rows[x][1] <= -newsgap.SYMP_MIN) if sym in m else []
            if got:                                     # split as the gap-ups' (down 5%+, 3-5%)
                big, small = [g for g in got if g[0] <= -newsgap.SYMP_BIG], [g for g in got if g[0] > -newsgap.SYMP_BIG]
                d5 += [x for _, x in big if x not in d5]
                d3 += [x for _, x in small if x not in d3]
                f = lambda z: ", ".join(f"{x} {c:+.1f}%" for c, x in z[:newsgap.SYMP_MAX]) + (f" and {len(z) - newsgap.SYMP_MAX} more" if len(z) > newsgap.SYMP_MAX else "")
                same.append(f"same theme {th}: " + " · ".join(p for p in ((f"down 5%+: {f(big)}" if big else ""), (f"down 3-5%: {f(small)}" if small else "")) if p))
        what = f"news{tag}: {nw}" if nw else f"sector news{tag}: {sect}" if sect else "NO NEWS of its own found" + (f" ({label})" if label else "")
        low = bool(nw and chg > -newsgap.LOW_GAP and vp is not None and vp < newsgap.LOW_VOL)
        msg = (f"${last:.2f} ({chg:+.1f}%) pre-market" + (f" at {q[7]}" if len(q) > 7 and q[7] else "") + " · " + what + (f" · {cgr}" if cgr else "")
               + (f" · pre-market volume {q[3]:,.0f} shares = {vp:.0f}% of its average day" if vp is not None else "")
               + f" · {'under' if last < w[1] else 'over'} its 50 EMA ${w[1]:.2f}" + (f" · {'under' if last < w[2] else 'over'} its 200 SMA ${w[2]:.2f}" if w[2] else "")
               + dnshort.base_words(last, w, r) + "".join(" · " + x for x in same) + (f" · theme {alerts.gtext(watch[sym])}" if rank else "") + (" · LOW PRIORITY: a small gap on almost no pre-market volume" if low else "") + f" · {m1d}"
               + " · before the open: its own alerts follow from 9:31")
        title = (f"{sym} NEWS GAP DOWN {chg:+.1f}% pre-market" if nw else f"{sym} SECTOR NEWS GAP DOWN {chg:+.1f}% pre-market" if sect
                 else f"{sym} GAP DOWN {chg:+.1f}% pre-market, NO NEWS") + f" · {m1t}"
        brief = f"{sym} {chg:+.1f}% · {m1t}" + rank + (f" · {cgr}" if cgr else "") + ": " + (what[:newsgap.BRIEF_NEWS + 20].rstrip() + "..." if len(what) > newsgap.BRIEF_NEWS + 23 else what) \
            + (" · theme down 5%+: " + ", ".join(d5[:newsgap.SYMP_MAX]) if d5 else "") + (" · theme down 3-5%: " + ", ".join(d3[:newsgap.SYMP_MAX]) if d3 else "")
        out.append(((f"{sym}:newsdn", title, msg, "high", w[7]), brief, low, (low, DN_ORDER[m1t], chg), m1t))
    out.sort(key=lambda x: x[3])
    return [x[:3] + (x[4],) for x in out]


def batch_down(found, now):
    """one alert for the several gap-downs of one scan, as batch()"""
    sym = lambda x: x[0][0].split(":")[0]
    top, low = [x for x in found if not x[2]], [x for x in found if x[2]]
    return (f"summary:newsdn{now:%H%M}", (f"NEWS GAPS DOWN ({len(top)}): " + dnshort.tagged([(sym(x), x[3]) for x in top]) + (f" + {len(low)} low priority" if low else "")) if top
            else f"LOW-PRIORITY NEWS GAPS DOWN ({len(low)}): " + dnshort.names([sym(x) for x in low]),
            "\n".join(x[1] for x in top) + (("\n" if top else "") + "LOW PRIORITY (a small gap on almost no pre-market volume):\n" + "\n".join(x[1] for x in low) if low else ""),
            "high" if top else "default", "")


def publish(new, state, state_p, now, pre=False):
    """one pop-up a stock a check, one for several patterns or gap-downs of a check; every alert keeps its own line"""
    sym = lambda a: a[0].split(":")[0]
    rank = lambda a: ORDER.index(kind(a[0])) if kind(a[0]) in ORDER else 50 + (kind(a[0]).startswith("dnr")) * 10 + (kind(a[0]) == "earlydn") * 20
    first = {}
    for a in sorted(new, key=rank):
        first.setdefault(sym(a), a[0])
    solo, out = [a for a in new if first[sym(a)] == a[0]], []
    for ks, head, tag, prio in ((PATTERN, "DOWNTREND SHORTS", "dnpat", "high"), (("earlydn",), "EARLY GAPS DOWN", "earlydn", "default")):
        g = [a for a in solo if kind(a[0]).replace("dns", "", 1) in ks or kind(a[0]) in ks]
        if len(g) > 1:
            solo = [a for a in solo if a not in g]
            names = dnshort.tagged([(sym(a), a[1].rsplit("OPENED ", 1)[-1]) for a in g]) if tag == "earlydn" else dnshort.names([sym(a) for a in g])
            out.append((f"summary:{tag}{now:%H%M}", f"{head} ({len(g)}): {names}", "\n".join(a[1].replace(" EARLY GAP DOWN", "").replace(" DOWNTREND SHORT -", "") for a in g), prio, ""))
    topic = os.environ.get("NTFY_TOPIC", "").strip()
    alone = {a[0] for a in solo}
    for a in [a for a in reversed(new) if a[0] not in alone] + solo + out:
        key, title, msg, prio, tv = a[:5]
        summ = key.startswith("summary:")
        it = {"key": key, "time": f"{now:%H:%M}", "title": title, "msg": msg, "tv": tv, "kind": "summary" if summ else "trigger" if kind(key).startswith("dns") else "heads-up"}
        if key not in alone and not summ:
            it["grouped"] = True
        elif topic and (kind(key) in ("newsdn", "earlydn", "startdn") or (summ and "earlydn" in key) or "newsdn" in key):
            try:
                alerts.send(topic, title, msg, prio, tv or "", "chart_with_downwards_trend")
            except Exception as e:
                print("alert not sent:", e, file=sys.stderr)
        state["items"].append(it)
        state["sent"].append(key)
        print(f"{now:%H:%M} {title}: {msg}")
    state["sent"] = sorted(set(state["sent"]))
    json.dump(state, open(state_p, "w"), separators=(",", ":"))


def pre():
    pm_p, launch_p, state_p, news_p, themes_p, stocks_p = sys.argv[2:8]
    now = datetime.datetime.now(alerts.NY)
    today = now.date().isoformat()
    pm, doc, cg = load(pm_p, {}), load(launch_p, {}), load(news_p, {})
    if not newsgap.FROM <= (now.hour, now.minute) < newsgap.TO or pm.get("date") != today or cg.get("day") != today:
        print("shorts: 0 new (no pre-market scan or news file of today, or outside 9:20-9:30)")
        return
    th = load(themes_p, [])
    avg = {r["symbol"]: r.get("avg_vol_20") for r in load(stocks_p, [])}
    rows8 = load(arg("--premarket"), []) if arg("--premarket") else []
    pm845 = {r["symbol"]: r for r in (rows8 if isinstance(rows8, list) else rows8.get("rows") or []) if r.get("scan_date") == today}
    state = state_of(state_p, today)
    found = find_newsdown(pm.get("rows") or {}, doc, alerts.code_news(cg), th.get("themes", []) if isinstance(th, dict) else th, set(state["sent"]), avg, pm845)
    if not found:
        print("shorts: 0 new")
        return
    many = len(found) > 1 or any(x[2] for x in found)
    topic = os.environ.get("NTFY_TOPIC", "").strip()
    for a, grouped in [(x[0], many) for x in reversed(found)] + ([(batch_down(found, now), False)] if many else []):
        if topic and not grouped:
            try:
                alerts.send(topic, a[1], a[2], a[3], a[4], "chart_with_downwards_trend")
            except Exception as e:
                print("alert not sent:", e, file=sys.stderr)
        state["items"].append(dict({"key": a[0], "time": f"{now:%H:%M}", "title": a[1], "msg": a[2], "tv": a[4], "kind": "summary" if a[0].startswith("summary:") else "heads-up"},
                                   **({"grouped": True} if grouped else {})))
        state["sent"].append(a[0])
        print(f"{now:%H:%M} {a[1]}: {a[2]}")
    json.dump(state, open(state_p, "w"), separators=(",", ":"))
    print(f"shorts: {len(found)} new")


def main():
    if not arg("--down"):
        print("shorts: 0 new (no DOWNTREND list)")
        return
    dnshort.load(arg("--down"))
    if sys.argv[1] == "--pre":
        return pre()
    live, doc, state_p = load(sys.argv[1], {}), load(sys.argv[2], {}), sys.argv[3]
    now = datetime.datetime.now(alerts.NY)
    today, hm = now.date().isoformat(), (now.hour, now.minute)
    if live.get("session") != today or hm < (9, 31) or not (today > str(dnshort.ROWS["date"] or "9")):
        print("shorts: 0 new (not in today's session yet)")
        return
    state = state_of(state_p, today)
    sent, before = set(state["sent"]), json.dumps(state, sort_keys=True)
    pm = load(arg("--premarket"), []) if arg("--premarket") else []
    doc["_pm845"] = {r["symbol"]: r for r in (pm if isinstance(pm, list) else pm.get("rows") or []) if r.get("scan_date") == today}
    cg = load(arg("--codenews"), {}) if arg("--codenews") else {}
    doc["_code_news"] = alerts.code_news(cg) if cg.get("day") == today else {}
    d0, rank, seen = datetime.date.fromisoformat(doc["date"]), rank_of(doc), {}
    earn_from = datetime.datetime(d0.year, d0.month, d0.day, 15, 30, tzinfo=alerts.NY).timestamp()

    def bars(sym):                                      # each chart once a check
        if sym not in seen:
            seen[sym] = alerts.chart_bars_today(sym)
        return seen[sym]
    H = dict(EP_GAP=alerts.EP_GAP, EP_RV=alerts.EP_RV, EP_MIN_PRICE=alerts.EP_MIN_PRICE, news_of=alerts.news_of, rank=rank, earn_from=earn_from)
    fast, new = "--fast" in sys.argv, []
    parts = [("gap day", lambda: dnshort.gapday(live, doc, now, sent, state, bars, H))]
    if hm < (9, 35):
        parts.append(("early gap-downs", lambda: dnshort.early(live, doc, now, sent, earn_from, alerts.news_of, alerts.own_news, rank)))
    else:
        parts += [("shorts", lambda: dnshort.find(live, now, sent, state, bars, alerts.chart_bars_day, fast=fast)),
                  ("start days down", lambda: dnshort.start(live, doc, now, sent, bars) if not fast else [])]
    for name, fn in parts:                              # one part's error never stops the others
        try:
            new += fn()
        except Exception as e:
            print(f"shorts, {name}: {e!r}", file=sys.stderr)
    dnshort.holding(live, state, f"{now:%H:%M}")
    publish(new, state, state_p, now)
    print(f"shorts: {len(new)} new" + ("" if json.dumps(state, sort_keys=True) == before else ", changed"))


if __name__ == "__main__":
    main()
