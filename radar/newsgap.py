#!/usr/bin/env python3
"""The NEWS GAP heads-up before the open (the user, Dec 1 2026).

  python3 radar/newsgap.py <premarket_live.json> <launch.json> <alerts.json> <codegrade.json> <themes.json> [stocks.json]

"these main heads up with news need alert even at 9:28 and read out": on Dec 1 2026 BE, HUT, CBRS, VICR and AEHR all gapped
on their own news, and the first heads-up was BE's at 9:31 (the others were under their 50 EMA: 9:35-9:46). From 9:20, after
each pre-market scan (radar/day.py): a stock of the launch watch list (or the EP watch names) up 5%+ pre-market, with
company news of its own today in the code's news file (radar-data codegrade.json: an SEC filing, a company
release or a headline; not "No company news", "Sector move" or "Earlier news"), gets one alert: "HUT NEWS GAP +7.6%
pre-market", with the news, where it sits against its 50 EMA / 200 SMA, and the stocks of its theme gapping with it, split
5%+ and 3-5% ("sympathy names you can show which ones above 5 which ones above 3"; any price: CIFR, KEEL). A stock gapping
with no news of its own and no shape gets nothing here: its 9:31 EARLY heads-up is unchanged. Key SYM:newsgap, once a day;
a heads-up in 👀 that the page chimes and reads out ("News gap, H U T, up 7.6 percent").
The user's answers the same day: under $10 too when the news is real and the volume high ("$10 min, if news real we should
see it as well.. and volume high": pre-market volume 10%+ of its average day; INFQ $8.15, +11.8%, 27.8%); a gap of 8%+
with no news of its own is alerted too and says so ("even with 8% has to have news, if no news, need to stated it, example
8+, no news!!!"; $10+ only); several in one scan come as ONE alert that names them all ("would it be shown like this all at
once? then great.. no need one by one"), each stock keeping its own line in 👀 (key summary:newsgapHHMM).
"""
import datetime, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alerts  # noqa: E402

GAP = 5.0                 # the leader: up this much pre-market, with its own news
SYMP_BIG, SYMP_MIN = 5.0, 3.0     # the sympathy names of its theme: 5%+, and 3-5%
SYMP_MAX = 8              # names a line
NONEWS_GAP = 8.0          # a gap this big with no news of its own is alerted too, and says so ($10+)
LOW_PRICE_VOL = 10.0      # a leader under $10: its news and a pre-market volume of this % of its average day
FROM, TO = (9, 20), (9, 30)


def vol_pct(q, avg):
    """the pre-market volume as a % of the stock's average day (20 sessions), or None"""
    return 100.0 * q[3] / avg if len(q) > 3 and q[3] and avg else None


def find_newsgap(pm_rows, doc, news, themes, sent=(), avg_vol=None):
    """[(key, title, msg, prio, tv)] for the leaders not alerted yet"""
    avg_vol = avg_vol or {}
    names = {**(doc.get("ep_watch") or {}), **(doc.get("watch") or {})}
    lead = {}
    for sym, w in names.items():
        q, nw = pm_rows.get(sym), alerts.own_news(news.get(sym))
        if not q or q[0] is None or q[1] is None or q[1] < GAP:
            continue
        vp = vol_pct(q, avg_vol.get(sym))
        if q[0] < alerts.EP_MIN_PRICE:                  # under $10: real news and a high pre-market volume
            if not nw or vp is None or vp < LOW_PRICE_VOL:
                continue
        elif not nw and q[1] < NONEWS_GAP:              # $10+: 5%+ with its news, or 8%+ without (it says NO NEWS)
            continue
        lead[sym] = (q, w, nw)
    mem = {t["theme"]: (t.get("members") or "").split() for t in themes if t.get("theme")}
    out = []
    for sym, (q, w, nw) in sorted(lead.items(), key=lambda x: -x[1][0][1]):
        if f"{sym}:newsgap" in sent:
            continue
        last, chg, s200, s50, pivot = q[0], q[1], w[2], w[4], w[1]
        symp = []
        for th, m in mem.items():
            if sym not in m:
                continue
            got = sorted(((pm_rows[x][1], x) for x in m if x != sym and pm_rows.get(x) and pm_rows[x][1] is not None and pm_rows[x][1] >= SYMP_MIN), reverse=True)
            if not got:
                continue
            f = lambda lst: ", ".join(f"{x} {c:+.1f}%" + (" (own news)" if x in lead else "") for c, x in lst[:SYMP_MAX]) + (f" and {len(lst) - SYMP_MAX} more" if len(lst) > SYMP_MAX else "")
            big, small = [g for g in got if g[0] >= SYMP_BIG], [g for g in got if g[0] < SYMP_BIG]
            symp.append(f"same theme {th}: " + " · ".join(p for p in ((f"up 5%+: {f(big)}" if big else ""), (f"up 3-5%: {f(small)}" if small else "")) if p))
        vp = vol_pct(q, avg_vol.get(sym))
        label = str((news.get(sym) or {}).get("catalyst") or "").strip()
        msg = (f"${last:.2f} ({chg:+.1f}%) pre-market" + (f" at {q[7]}" if len(q) > 7 and q[7] else "")
               + (f" · news: {nw}" if nw else " · NO NEWS of its own found" + (f" ({label})" if label else ""))
               + (f" · pre-market volume {q[3]:,.0f} shares = {vp:.0f}% of its average day" if vp is not None else "")
               + (f" · {'over' if last > s50 else 'under'} its 50 EMA ${s50:.2f}" if s50 else "")
               + (f" · {'over' if last > s200 else 'under'} its 200 SMA ${s200:.2f}" if s200 else "")
               + (f" · base high ${pivot:.2f} " + ("cleared" if last > pivot else "not cleared") if pivot else "")
               + "".join(" · " + s_ for s_ in symp) + " · before the open: its own alerts follow from 9:31")
        out.append((f"{sym}:newsgap", f"{sym} NEWS GAP {chg:+.1f}% pre-market" if nw else f"{sym} GAP {chg:+.1f}% pre-market, NO NEWS",
                    msg, "high", w[10] if len(w) > 10 and w[10] else sym))
    return out


def batch(found, now):
    """one alert for the several gaps of one scan: (key, title, msg)"""
    def brief(a):
        sym, m = a[0].split(":")[0], a[2]
        chg = a[1].split(" GAP ")[1].split("%")[0]
        nw = m.split(" · news: ")[1].split(" · ")[0] if " · news: " in m else "NO NEWS"
        nw = nw.split(": ", 1)[0] if nw != "NO NEWS" else nw            # the kind of news; the headline is on the stock's own line
        n5 = sum(len([x for x in part.split(" · ")[0].split(", ") if "%" in x]) for part in m.split("up 5%+: ")[1:])
        return f"{sym} {chg}% ({nw}" + (f"; {n5} of its theme up 5%+" if n5 else "") + ")"
    return (f"summary:newsgap{now:%H%M}", f"NEWS GAPS ({len(found)}): " + ", ".join(a[0].split(":")[0] for a in found),
            " · ".join(brief(a) for a in found) + " · before the open; each stock's line in 👀 has its news and its theme")


def main():
    pm_p, launch_p, state_p, news_p, themes_p = sys.argv[1:6]
    now = datetime.datetime.now(alerts.NY)
    today = now.date().isoformat()
    if not (FROM <= (now.hour, now.minute) < TO) and "--force" not in sys.argv:
        print("newsgap: outside 9:20-9:30")
        return
    pm, doc, cg = json.load(open(pm_p)), json.load(open(launch_p)), json.load(open(news_p))
    if pm.get("date") != today or cg.get("day") != today:
        print(f"newsgap: no pre-market scan or news file of today ({pm.get('date')}, {cg.get('day')})")
        return
    th = json.load(open(themes_p))
    th = th.get("themes", []) if isinstance(th, dict) else th
    try:
        state = json.load(open(state_p))
    except Exception:
        state = {}
    if state.get("date") != today:
        state = {"date": today, "sent": []}
    avg = {}
    if len(sys.argv) > 6 and not sys.argv[6].startswith("--"):
        try:
            avg = {r["symbol"]: r.get("avg_vol_20") for r in json.load(open(sys.argv[6]))}
        except Exception as e:
            print(f"newsgap: no average volumes: {e!r}", file=sys.stderr)
    found = find_newsgap(pm.get("rows") or {}, doc, alerts.code_news(cg), th, set(state["sent"]), avg)
    topic = os.environ.get("NTFY_TOPIC", "").strip()
    many = len(found) > 1                               # several: one alert names them all, each keeps its line (grouped: no pop-up)
    out = [(a, many) for a in found]
    if many:
        k_, t_, m_ = batch(found, now)
        out.append(((k_, t_, m_, "high", ""), False))
    for (key, title, msg, prio, tvs), grouped in out:
        if topic and not grouped:
            try:
                alerts.send(topic, title, msg, prio, tvs or "SPY")
            except Exception as e:
                print("alert not sent:", e, file=sys.stderr)
                if not key.startswith("summary:"):
                    continue
        it = {"key": key, "time": f"{now:%H:%M}", "title": title, "msg": msg, "tv": tvs, "kind": "summary" if key.startswith("summary:") else "heads-up", "groups": []}
        if grouped:
            it["grouped"] = True
        state.setdefault("items", []).append(it)
        state.setdefault("log", []).append(f"{now:%H:%M} {title}: {msg}")
        state["sent"] = sorted(set(state["sent"]) | {key})
        print(f"{now:%H:%M} {title}: {msg}")
    if found:
        json.dump(state, open(state_p, "w"), indent=1)
    print(f"newsgap: {len(found)} new" + ("" if topic else " (no NTFY_TOPIC: logged, not sent)"))


if __name__ == "__main__":
    main()
