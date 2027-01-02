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
The read-through (the user, Dec 1 2026, BE's SpaceX order: "its strong signal for infrastructure plays as powl, vrt and so on.
not only be and fuel cell"; radar/readthrough.py, radar/news_chains.json): when the leader's news speaks for a chain of themes
(AI data-center power), the line adds the top 2 of each other theme of the chain up 1%+ pre-market.
Since Dec 2 2026 the line starts with what the news is ("news read: an order or a deal for an AI data center, buyer named:
SpaceX"; radar/newsread.py), and other themes show only for a big firm deal ($1B+ or 10%+ of the market cap; with no figure,
a heavyweight of its theme): AEHR's single order keeps its own theme only. Four chains are written out (radar/news_chains.json).
Since Dec 3 2026 the news is the one the Pre-market tab's News column shows (the user, Dec 3 2026: "its our code news-portal, not
claude grader.. check, i accepts your proposal"): Claude's 8:45 grading (radar-data premarket.json, its catalyst and reason, rows
of today's scan) when it covers the stock, else the code's (codegrade.json) as before. ZS that morning: the code had "Sector move:
Cybersecurity", so the alert said "ZS GAP +9.9% pre-market, NO NEWS" while the 8:45 grading read "Post-quantum security theme:
No company news; cybersecurity stocks are rallying after the NSA, CISA and the Office of the National Cyber Director urged
faster post-quantum encryption upgrades ...". The 8:45 read is one of three: a company catalyst = its own news ("news (8:45): ...",
NEWS GAP); no company news but a theme behind the move = "ZS SECTOR NEWS GAP +9.9% pre-market", "sector news (8:45): Post-quantum
security theme: ..." (it still needs the 8%+ of a gap without news of its own, as before); "No clear news" = NO NEWS, as before.
Since Dec 11 2026 the way down too (the user, on Ciena's report of Dec 10, -5.9% pre-market, and Marvell's of Dec 1: "why i didnt
get no read through"; "2# do that"): a heavyweight ($25B+ or one of its theme's 3 largest, on the launch watch list or not)
down 5%+ pre-market on its earnings report or deal / order news gets one heads-up, "CIEN GAP DOWN -6.9% pre-market ·
READ-THROUGH DOWN", with its theme's stocks down 3%+ and the other themes of its chain down 1%+ (radar/readthrough.py
find_down). Key SYM:rtdown, once a day, default priority, a line in 👀. Nothing when no linked stock is down with it.
Since Jan 1 2027 the NEWS GAP mirrored, for shorts (the user: "i need early gp up (mirror for gapdowns),the one we get at 920
am"): find_newsdown, every liquid stock (setups/downtrend.json "gap", --down) down 5%+ with news of its own, or 8%+ without;
"CRM NEWS GAP DOWN -8.1% pre-market · BELOW 1M LOW", the same news reads, its theme's stocks down with it; several in one scan =
one alert, "NEWS GAPS DOWN (3): ...". Key SYM:newsdn, once a day.
"""
import datetime, json, os, re, sys, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alerts  # noqa: E402
import dnshort  # noqa: E402
import readthrough  # noqa: E402

GAP = 5.0                 # the leader: up this much pre-market, with its own news
SYMP_BIG, SYMP_MIN = 5.0, 3.0     # the sympathy names of its theme: 5%+, and 3-5%
SYMP_MAX = 8              # names a line
NONEWS_GAP = 8.0          # a gap this big with no news of its own is alerted too, and says so ($10+)
LOW_PRICE_VOL = 10.0      # a leader under $10: its news and a pre-market volume of this % of its average day
FROM, TO = (9, 20), (9, 30)
# the alert's tap opens the portal: its Cloudflare address (the name is the PORTAL_PROJECT secret, never written here)
_PP = os.environ.get("PORTAL_PROJECT", "").strip()
PORTAL = f"https://{_PP}.pages.dev/" if _PP else "https://goattrader40-lgtm.github.io/radar-close-snapshots/"
BRIEF_NEWS = 90           # characters of a stock's headline in the combined alert
_BRIEF = {}               # symbol -> its line in the combined alert (find_newsgap fills it)
LOW_GAP, LOW_VOL = 8.0, 3.0       # low priority: a gap under LOW_GAP% on a pre-market volume under LOW_VOL% of its average day
_LOW = set()              # the low-priority symbols of this scan (find_newsgap fills it)
_M1 = {}                  # symbol -> 'ABOVE 1M HIGH' / 'ABOVE 1M CLOSE' / 'BELOW 1M' (find_newsgap fills it)
NO_NEWS_845 = alerts.NO_NEWS_845      # the 8:45 grading's "nothing found" labels
read_845 = alerts.read_845          # Claude's 8:45 read (radar/alerts.py; an analyst action = its own news since Dec 7 2026, RBLX)


def vol_pct(q, avg):
    """the pre-market volume as a % of the stock's average day (20 sessions), or None"""
    return 100.0 * q[3] / avg if len(q) > 3 and q[3] and avg else None


def code_grade(r):
    """the code's grading of the gap in a few words (the user, Dec 1 2026: "can you add their code grading as well there.. its
    kind of summary of premarket gappers.. one spot for all"): "code news A" (how solid the news is; every 5%+ gapper has
    it), and "code grade B (news A)" for the few the code grades in full (the ones that pass its filters), or ''"""
    r = r or {}
    n, g = str(r.get("news") or "").strip(), str(r.get("grade") or "").strip()
    if g and g != "—":
        return f"code grade {g}" + (f" (news {n})" if n else "") + (", under 21-day high" if r.get("under_hi21") else "")
    return f"code news {n}" if n else ""


def rank_rs(w):
    """' · RS 99 · Biotechnology #23/212 · #3 of 97 in it': the stock's RS, its theme's rank and its place in the theme
    (watch fields 16 and 15), for its line in the 9:20 alert (the user, Dec 19 2026: "920# i need to see rs, industry/theme
    ranking/and its rank inside the theme"); '' when the watch row has neither"""
    try:
        rs, th = w[16], w[15]
    except Exception:
        return ""
    return (f" · RS {rs}" + (" ★" if rs >= 97 else "") if rs is not None else "") + (f" · {th}" if th else "")


M1_ORDER = {"ABOVE 1M HIGH": 0, "ABOVE 1M CLOSE": 1, "": 2, "BELOW 1M": 3}      # the order of the combined alert


def find_newsgap(pm_rows, doc, news, themes, sent=(), avg_vol=None, mcap=None, pm845=None):
    """[(key, title, msg, prio, tv)] for the leaders not alerted yet; pm845 = {symbol: Claude's 8:45 grading row} of today"""
    avg_vol, pm845 = avg_vol or {}, pm845 or {}
    names = {**(doc.get("ep_watch") or {}), **(doc.get("watch") or {})}
    lead, how = {}, {}
    for sym, w in names.items():
        q, nw = pm_rows.get(sym), alerts.own_news(news.get(sym))
        if not q or q[0] is None or q[1] is None or q[1] < GAP:
            continue
        r8 = read_845(pm845.get(sym))                   # the 8:45 grading's read wins, as on the Pre-market tab's News column
        if r8:
            nw = r8[1] if r8[0] == "own" else ""
            if nw and alerts.ANALYST_845.search(nw.split(":")[0]):     # the analyst's reason from the code's headline (RBLX Dec 7 2026)
                nw = nw.rstrip(".") + alerts.analyst_why(news.get(sym), nw)
                r8 = (r8[0], nw)
            how[sym] = r8
        vp = vol_pct(q, avg_vol.get(sym))
        if q[0] < alerts.EP_MIN_PRICE:                  # under $10: real news and a high pre-market volume
            if not nw or vp is None or vp < LOW_PRICE_VOL:
                continue
        elif not nw and q[1] < NONEWS_GAP:              # $10+: 5%+ with its news, or 8%+ without (it says NO NEWS)
            continue
        lead[sym] = (q, w, nw)
    mem = {t["theme"]: (t.get("members") or "").split() for t in themes if t.get("theme")}
    try:                                                # the read-through of each leader's news (never stops the alert)
        cards = readthrough.find(pm_rows, news, themes, readthrough.listed_of(doc), mcap=mcap, leaders=readthrough.leaders_of(doc))
        rt, rtb = {c["sym"]: readthrough.line(c) for c in cards}, {c["sym"]: readthrough.line(c, brief=True) for c in cards}
    except Exception as e:
        print(f"newsgap: no read-through: {e!r}", file=sys.stderr)
        rt, rtb = {}, {}
    out = []
    for sym, (q, w, nw) in sorted(lead.items(), key=lambda x: -x[1][0][1]):
        if f"{sym}:newsgap" in sent:
            continue
        r8 = how.get(sym)
        sect = r8[1] if r8 and r8[0] == "sector" else ""
        tag = " (8:45)" if r8 else ""
        last, chg, s200, s50, pivot = q[0], q[1], w[2], w[4], w[1]
        symp, sy5, sy3 = [], [], []
        for th, m in mem.items():
            if sym not in m:
                continue
            got = sorted(((pm_rows[x][1], x) for x in m if x != sym and pm_rows.get(x) and pm_rows[x][1] is not None and pm_rows[x][1] >= SYMP_MIN), reverse=True)
            if not got:
                continue
            f = lambda lst: ", ".join(f"{x} {c:+.1f}%" + (" (own news)" if x in lead else "") for c, x in lst[:SYMP_MAX]) + (f" and {len(lst) - SYMP_MAX} more" if len(lst) > SYMP_MAX else "")
            big, small = [g for g in got if g[0] >= SYMP_BIG], [g for g in got if g[0] < SYMP_BIG]
            sy5 += [x for _, x in big if x not in sy5]
            sy3 += [x for _, x in small if x not in sy3]
            symp.append(f"same theme {th}: " + " · ".join(p for p in ((f"up 5%+: {f(big)}" if big else ""), (f"up 3-5%: {f(small)}" if small else "")) if p))
        vp = vol_pct(q, avg_vol.get(sym))
        label = r8[1] if r8 and r8[0] == "none" else str((news.get(sym) or {}).get("catalyst") or "").strip()
        cgr = code_grade(news.get(sym))
        msg = (f"${last:.2f} ({chg:+.1f}%) pre-market" + (f" at {q[7]}" if len(q) > 7 and q[7] else "")
               + (f" · news{tag}: {nw}" if nw else f" · sector news{tag}: {sect}" if sect
                  else " · NO NEWS of its own found" + (f" ({label})" if label else ""))
               + (f" · {cgr}" if cgr else "")
               + (f" · pre-market volume {q[3]:,.0f} shares = {vp:.0f}% of its average day" if vp is not None else "")
               + (f" · {'over' if last > s50 else 'under'} its 50 EMA ${s50:.2f}" if s50 else "")
               + (f" · {'over' if last > s200 else 'under'} its 200 SMA ${s200:.2f}" if s200 else "")
               + (f" · base high ${pivot:.2f} " + ("cleared" if last > pivot else "not cleared") if pivot else "")
               + "".join(" · " + s_ for s_ in symp) + (" · " + rt[sym] if nw and rt.get(sym) else "")
               + (f" · theme {alerts.gtext(w)}" if rank_rs(w) else "")
               + " · before the open: its own alerts follow from 9:31")
        # its line in the combined alert (the user, Dec 1 2026: "i want it to show news ... and theme up would have tickers name
        # there"): the kind of news and the headline without its source, then its theme's tickers
        r_ = (pm845.get(sym) or {}) if r8 else (news.get(sym) or {})
        why_ = str(r_.get("reason") or "")
        if sect:                                        # "No company news; cybersecurity stocks are rallying after ...": the part after it
            why_ = re.sub(r"^No (new )?company news( found)?[^;.]*[;.]\s*", "", why_, flags=re.I)
        head = (why_ if r8 else why_.split(" (")[0]).split(";")[0].strip()     # the code's "(source time)"; the 8:45 text keeps its own brackets
        aw = alerts.analyst_why(news.get(sym), head) if r8 and nw and alerts.ANALYST_845.search(str(r_.get("catalyst") or "")) else ""
        head = head[:BRIEF_NEWS - 3].rstrip() + "..." if len(head) > BRIEF_NEWS else head
        if aw:                                          # the analyst's reason stays whole: the start of the text gives way to it
            head = (head[:max(20, BRIEF_NEWS - len(aw)) - 3].rstrip() + "...").replace("......", "...") if len(head) + len(aw) > BRIEF_NEWS else head.rstrip(".")
            head += aw
        kind = str(r_.get("catalyst") or "").strip() if r8 else label.replace(" (headline)", "")
        _BRIEF[sym] = (f"{sym} {chg:+.1f}%" + rank_rs(w) + (f" · {cgr}" if cgr else "") + ": "
                       + ((kind + tag + (": " + head if head else "")) if nw
                          else ("SECTOR NEWS" + tag + ": " + kind + (": " + head if head else "")) if sect
                          else "NO NEWS" + (f" ({label})" if label else ""))
                       + (" · theme up 5%+: " + ", ".join(sy5[:SYMP_MAX]) if sy5 else "") + (" · theme up 3-5%: " + ", ".join(sy3[:SYMP_MAX]) if sy3 else "")
                       + (" · " + rtb[sym] if nw and rtb.get(sym) else ""))
        # low priority (the user, Dec 1 2026: "with no premarket volume and small gap as fivn and adea, you can list at bottom of
        # this whole message, meaning low priority!!!"; ADEA +6.3% on 2% of its average day, FIVN +5.2% on 0.3%)
        if nw and chg < LOW_GAP and vp is not None and vp < LOW_VOL:
            _LOW.add(sym)
            msg += " · LOW PRIORITY: a small gap on almost no pre-market volume"
        # the 1-month levels on the pre-market price (the user, Dec 5 2026; radar/alerts.py m1_tag): " · ABOVE 1M HIGH"
        m1t, m1d = alerts.m1_tag(doc, sym, last, w)
        _M1[sym] = m1t.replace(" · ", "")
        msg = msg.replace(" · before the open:", m1d + " · before the open:", 1)
        out.append((f"{sym}:newsgap", (f"{sym} NEWS GAP {chg:+.1f}% pre-market" if nw else f"{sym} SECTOR NEWS GAP {chg:+.1f}% pre-market" if sect
                    else f"{sym} GAP {chg:+.1f}% pre-market, NO NEWS") + m1t,
                    msg, "high", w[10] if len(w) > 10 and w[10] else sym))
    return out


def find_gapdown(pm_rows, doc, news, themes, sent=(), mcap=None):
    """[(key, title, msg, prio, tv)] for the heavyweights gapping down on their report or deal news, not alerted yet: the
    read-through on the way down (radar/readthrough.py find_down)"""
    try:
        cards = readthrough.find_down(pm_rows, news, themes, readthrough.listed_of(doc), mcap=mcap, leaders=readthrough.leaders_of(doc))
    except Exception as e:
        print(f"newsgap: no read-through down: {e!r}", file=sys.stderr)
        return []
    out = []
    for c in cards:
        sym, q = c["sym"], pm_rows.get(c["sym"]) or []
        if f"{sym}:rtdown" in sent:
            continue
        msg = (f"${q[0]:.2f} ({c['chg']:+.1f}%) pre-market" + (f" at {q[7]}" if len(q) > 7 and q[7] else "") + f" · news: {c['news']}"
               + " · " + readthrough.line(c) + " · a warning for these groups, not a buy point")
        out.append((f"{sym}:rtdown", f"{sym} GAP DOWN {c['chg']:+.1f}% pre-market · READ-THROUGH DOWN", msg, "default", sym))
    return out


DN_ORDER = {"BELOW 1M LOW": 0, "BELOW 1M CLOSE": 1, "ABOVE 1M": 2}


def find_newsdown(pm_rows, doc, news, themes, sent=(), avg_vol=None, pm845=None):
    """the NEWS GAP heads-up mirrored: [((key, title, msg, prio, tv), its line in the combined alert, low priority?)]: under the
    1-month low first, then the biggest gap"""
    avg_vol, pm845, out = avg_vol or {}, pm845 or {}, []
    watch = {**(doc.get("ep_watch") or {}), **(doc.get("watch") or {})}        # its RS, theme, rank and place in it
    mem = {t["theme"]: (t.get("members") or "").split() for t in themes if t.get("theme")}
    for sym, w in dnshort.ROWS["gap"].items():
        q = pm_rows.get(sym)
        if f"{sym}:newsdn" in sent or not q or q[0] is None or q[1] is None or q[1] > -GAP:
            continue
        row, r8 = news.get(sym) or {}, read_845(pm845.get(sym))
        nw = (r8[1] if r8[0] == "own" else "") if r8 else alerts.own_news(row)
        if nw and r8 and alerts.ANALYST_845.search(nw.split(":")[0]):
            nw = nw.rstrip(".") + alerts.analyst_why(row, nw)
        if not nw and q[1] > -NONEWS_GAP:
            continue
        last, chg, tag = q[0], q[1], " (8:45)" if r8 else ""
        sect, label = (r8[1] if r8 and r8[0] == "sector" else ""), str(row.get("catalyst") or "").strip()
        vp, cgr, r = vol_pct(q, avg_vol.get(sym)), code_grade(row), dnshort.on_list(sym)
        (m1t, m1d), rank = dnshort.m1_low(last, w), rank_rs(watch[sym]) if sym in watch else ""
        same, d5, d3 = [], [], []
        for th, m in mem.items():
            got = sorted((pm_rows[x][1], x) for x in m if x != sym and pm_rows.get(x) and pm_rows[x][1] is not None and pm_rows[x][1] <= -SYMP_MIN) if sym in m else []
            if got:                                     # split as the gap-ups' (down 5%+, 3-5%)
                big, small = [g for g in got if g[0] <= -SYMP_BIG], [g for g in got if g[0] > -SYMP_BIG]
                d5 += [x for _, x in big if x not in d5]
                d3 += [x for _, x in small if x not in d3]
                f = lambda z: ", ".join(f"{x} {c:+.1f}%" for c, x in z[:SYMP_MAX]) + (f" and {len(z) - SYMP_MAX} more" if len(z) > SYMP_MAX else "")
                same.append(f"same theme {th}: " + " · ".join(p for p in ((f"down 5%+: {f(big)}" if big else ""), (f"down 3-5%: {f(small)}" if small else "")) if p))
        what = f"news{tag}: {nw}" if nw else f"sector news{tag}: {sect}" if sect else "NO NEWS of its own found" + (f" ({label})" if label else "")
        low = bool(nw and chg > -LOW_GAP and vp is not None and vp < LOW_VOL)
        msg = (f"${last:.2f} ({chg:+.1f}%) pre-market" + (f" at {q[7]}" if len(q) > 7 and q[7] else "") + " · " + what + (f" · {cgr}" if cgr else "")
               + (f" · pre-market volume {q[3]:,.0f} shares = {vp:.0f}% of its average day" if vp is not None else "")
               + f" · {'under' if last < w[1] else 'over'} its 50 EMA ${w[1]:.2f}" + (f" · {'under' if last < w[2] else 'over'} its 200 SMA ${w[2]:.2f}" if w[2] else "")
               + dnshort.base_words(last, w, r) + "".join(" · " + x for x in same) + (f" · theme {alerts.gtext(watch[sym])}" if rank else "") + (" · LOW PRIORITY: a small gap on almost no pre-market volume" if low else "") + f" · {m1d}"
               + " · before the open: its own alerts follow from 9:31")
        title = (f"{sym} NEWS GAP DOWN {chg:+.1f}% pre-market" if nw else f"{sym} SECTOR NEWS GAP DOWN {chg:+.1f}% pre-market" if sect
                 else f"{sym} GAP DOWN {chg:+.1f}% pre-market, NO NEWS") + f" · {m1t}"
        brief = f"{sym} {chg:+.1f}% · {m1t}" + rank + (f" · {cgr}" if cgr else "") + ": " + (what[:BRIEF_NEWS + 20].rstrip() + "..." if len(what) > BRIEF_NEWS + 23 else what) \
            + (" · theme down 5%+: " + ", ".join(d5[:SYMP_MAX]) if d5 else "") + (" · theme down 3-5%: " + ", ".join(d3[:SYMP_MAX]) if d3 else "")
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


def batch(found, now):
    """one alert for the several gaps of one scan: (key, title, msg, prio), a line a stock: its gap, its grading, its news,
    its theme's tickers; the low-priority ones (a small gap on almost no pre-market volume) at the bottom. Only low-priority
    ones: a quiet alert of its own title"""
    sym = lambda a: a[0].split(":")[0]
    tk = lambda a: sym(a) + (" " + _M1[sym(a)] if _M1.get(sym(a)) else "")
    top, low = [a for a in found if sym(a) not in _LOW], [a for a in found if sym(a) in _LOW]
    # above the 1-month high first, then above the 1-month close, then the rest, the ones below last; the biggest gap first
    # inside each (found comes by the gap; the user, Dec 19 2026: "i need only 1m high then 1m close to be read out 1st")
    top = sorted(top, key=lambda a: M1_ORDER.get(_M1.get(sym(a)) or "", 2))
    line = lambda a: _BRIEF.get(sym(a)) or a[1]
    if not top:
        return (f"summary:newsgap{now:%H%M}", f"LOW-PRIORITY NEWS GAPS ({len(low)}): " + ", ".join(sym(a) for a in low),
                "\n".join(line(a) for a in low) + "\n(a small gap on almost no pre-market volume)", "default")
    return (f"summary:newsgap{now:%H%M}", f"NEWS GAPS ({len(top)}): " + ", ".join(tk(a) for a in top) + (f" + {len(low)} low priority" if low else ""),
            "\n".join(line(a) for a in top)
            + ("\nLOW PRIORITY (a small gap on almost no pre-market volume):\n" + "\n".join(line(a) for a in low) if low else ""), "high")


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
    avg, mcap = {}, None
    if len(sys.argv) > 6 and not sys.argv[6].startswith("--"):
        try:
            st = json.load(open(sys.argv[6]))
            avg = {r["symbol"]: r.get("avg_vol_20") for r in st}
            mcap = {r["symbol"]: r.get("mcap_b") for r in st}       # for the read-through: a heavyweight of its theme (radar/readthrough.py)
        except Exception as e:
            print(f"newsgap: no average volumes: {e!r}", file=sys.stderr)
    # Claude's 8:45 grading (radar-data premarket.json via day.py premarket_args: "--premarket <file>"), today's scan rows only; no
    # file, another day's, or not graded yet: the code's news alone, as before
    pm845 = {}
    if "--premarket" in sys.argv:
        try:
            rows8 = json.load(open(sys.argv[sys.argv.index("--premarket") + 1]))
            pm845 = {r["symbol"]: r for r in (rows8 if isinstance(rows8, list) else rows8.get("rows") or []) if r.get("scan_date") == today}
        except Exception as e:
            print(f"newsgap: no 8:45 grading: {e!r}", file=sys.stderr)
    found = find_newsgap(pm.get("rows") or {}, doc, alerts.code_news(cg), th, set(state["sent"]), avg, mcap, pm845)
    topic = os.environ.get("NTFY_TOPIC", "").strip()
    # several, or only low-priority ones: one alert names them all, each keeps its line (grouped: no pop-up)
    many = len(found) > 1 or (len(found) == 1 and found[0][0].split(":")[0] in _LOW)
    # saved smallest first, the low-priority ones before the rest: the page puts each new line on top of its box, so the biggest
    # gap ends up first and the low-priority ones at the bottom
    lo_ = lambda a: a[0].split(":")[0] in _LOW
    out = [(a, many) for a in [x for x in reversed(found) if lo_(x)] + [x for x in reversed(found) if not lo_(x)]]
    if many:
        k_, t_, m_, p_ = batch(found, now)
        out.append(((k_, t_, m_, p_, ""), False))
    # the way down: each heavyweight's own heads-up, never in the combined NEWS GAPS alert
    down = find_gapdown(pm.get("rows") or {}, doc, alerts.code_news(cg), th, set(state["sent"]), mcap)
    out += [(a, False) for a in down]
    gdn = []                                            # the NEWS GAP mirrored, for shorts (Jan 1 2027)
    if "--down" in sys.argv:
        try:
            dnshort.load(sys.argv[sys.argv.index("--down") + 1])
            gdn = find_newsdown(pm.get("rows") or {}, doc, alerts.code_news(cg), th, set(state["sent"]), avg, pm845)
        except Exception as e:                          # never at the cost of the gap-ups
            print(f"newsgap: no gap-downs: {e!r}", file=sys.stderr)
    many_dn = len(gdn) > 1 or any(x[2] for x in gdn)
    out += [(x[0], many_dn) for x in reversed(gdn)] + ([(batch_down(gdn, now), False)] if many_dn else [])
    for (key, title, msg, prio, tvs), grouped in out:
        if topic and not grouped:
            try:
                if key.startswith("summary:"):          # the combined alert: a tap opens the portal (its Alerts tab has each stock's line), not a chart
                    req = urllib.request.Request(f"https://ntfy.sh/{topic}", data=msg.encode(), method="POST", headers={
                        "Title": title.encode("ascii", "replace").decode(), "Priority": prio, "Tags": "newspaper", "Click": PORTAL})
                    urllib.request.urlopen(req, timeout=20).close()
                elif key.endswith(":rtdown"):
                    alerts.send(topic, title, msg, prio, tvs, tags="warning")
                else:
                    alerts.send(topic, title, msg, prio, tvs)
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
    if found or down or gdn:
        json.dump(state, open(state_p, "w"), indent=1)
    print(f"newsgap: {len(found) + len(down) + len(gdn)} new" + ("" if topic else " (no NTFY_TOPIC: logged, not sent)"))


if __name__ == "__main__":
    main()
