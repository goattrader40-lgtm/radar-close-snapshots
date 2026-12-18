#!/usr/bin/env python3
"""News read-through: a stock gaps on its own news, which other themes does that news speak for (the user, Dec 1 2026).

  python3 radar/readthrough.py <premarket_live.json> <codegrade.json | pmnews.json> <themes.json> [launch.json [stocks.json]]   (prints the cards)

Dec 1 2026: BE +7.5% pre-market on "Bloom Energy Rockets On Huge SpaceX AI Data Center Order". The code tied BE to its own
theme only (Fuel Cells & On-site Power: PLUG, FCEL). The user: "spacex giving this much business to be, its strong signal for
infrastructure plays as powl, vrt and so on. not only be and fuel cell thats the mapping? simple logic"; "then it tags top 2
dogs of those themes (data center power, power generation and builders)"; "hut separate and would do similar as its peers
cifr and so on". So:
  the leader        a stock up GAP (5%)+ pre-market with company news of its own today in the code's news (alerts.own_news),
                    or a headline of its own on a row the code filed as a sector move (the 8:05 / 8:35 runs read BE that way)
  its peers         the stocks of its own theme(s) up PEER_MIN (3%)+, as the NEWS GAP alert shows them (HUT: GLXY, KEEL, CIFR ...)
  the read-through  radar/news_chains.json: the leader's theme is in a chain and its news has the chain's words ("data center")
                    -> the chain's OTHER themes, each with its stocks up RT_MIN (1%)+ pre-market, the biggest move first; the
                    first TOP (2) of a theme are its "top 2" (until the leaders of a theme are identified: another session).
                    Only what the news itself is about: the user dropped a wider ring (optics: "you dont need add anything,
                    you have to go with logic as you said about powl and etc")
Since Dec 2 2026 (the user: "do that in a way it does for others as well.. any news and gappers big ones"; "its all about
mapping it"; "if AEHR takes some kind of contract ... $50 million deal, its totally different than what the spacex and bloom
energy had"), the same mapping for other news:
  the read          radar/newsread.py reads the leader's news: its kind, what is being bought or built, the buyer named, and
                    whether it is a BIG firm deal ($1B+ or 10%+ of its market cap; with no figure: a heavyweight, one of its
                    theme's TOP_N largest or BIG_CAP $B+). Only a big deal reads through to other themes; a small one, a
                    partnership, a buyback, an analyst note, a takeover, a drug item keep the theme's peers only.
  the chains        radar/news_chains.json, four written out: AI data-center power, AI hardware, Chip making, Nuclear power
  earnings          a results gap (not a miss) of a heavyweight reads through its chain the same way, no words needed
                    ("4# test it": "i thought its part of it isnt it? its news?")
  the stars         ★ = the theme's leaders from the evening scan (launch.json group_rank: lead, leaders), first on its line;
                    the alert names 4 a theme: its leaders, then its biggest movers ("top2 agreed leaders/or tops 3-4 names")
  named by the news the themes the news itself is about (newsread TOPICS: power for an AI data center -> the power themes)
Since Dec 11 2026 (the user, on Ciena's report of Dec 10, -5.9% pre-market, and Marvell's of Dec 1, -6.5%: "why i didnt get no
read through"; "2# do that"), the same map on the way down (find_down):
  the leader        a heavyweight (BIG_CAP $B+ or one of its theme's TOP_N largest) down GAP (5%)+ pre-market on news of its
                    own: its earnings report (a beat that is sold counts: CIEN "Earnings beat + raise") or deal / order news
  its peers         the stocks of its own theme(s) down PEER_MIN (3%)+
  the read-through  the chain's OTHER themes, each with its stocks down RT_MIN (1%)+, the theme's leaders first, then the
                    biggest drop first (deal / order news: only with the chain's words, as on the way up)
A smaller company's gap down reads through nothing (its own trouble); an offering, an analyst note, a leadership change
or a drug item neither.
Since Dec 18 2026 (the user, on BlackBerry's report of Dec 17: flat before the open, +8.7% on the day, in no theme: "bb is
no where"; "i wanted at least reading of bearish or bullish"):
  the report read   every card of a stock that has just reported carries the Earnings tab's read of the report from its
                    facts only, no price ("er": Bullish 4, with its why), as on the Event card
  after the open    a stock that reported since the last close and is up OPEN_GAP (5%)+ on the day on OPEN_VOL (2x)+ the
                    usual volume for the time of day gets a card then ("open": true, find_open), with its report read, its
                    theme's stocks up PEER_MIN+ and, for a heavyweight, its chain's other themes up RT_MIN+ (live moves). A
                    stock in no theme, or with nobody moving with it, shows anyway ("alone"): the read is the point
  read again        the pre-market cards are built again after the open with the code's news as it stands then (refresh):
                    Micron's red card of Dec 18 was never shown, the last scan (9:27:38) ran a minute before its news was read
A stock is "listed" when it is on Launches, START DAYS, 3-SETUPS or a Watchlist list (launch.json): marked, not ranked.
Nothing here changes a grade, a list or a rule: radar/newsgap.py adds one line to the NEWS GAP alert, radar/pmlive.py puts
the cards into premarket_live.json ("readthrough") for the Pre-market tab.
"""
import json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import newsread  # noqa: E402

GAP = 5.0            # the leader's pre-market change, %
PEER_MIN = 3.0       # a stock of its own theme
RT_MIN = 1.0         # a stock of a read-through theme
TOP = 2              # a theme's "top 2"
BIG_CAP = 25.0       # $B: a leader this big speaks for its block whatever its rank in its theme
TOP_N = 3            # ... or one of its theme's 3 largest
LINE_MAX = 5         # themes in the alert line
STAR_MAX = 4         # leaders starred on a theme's line
NAMES = 4            # names of a theme in the alert line: its leaders, then its biggest movers
RT_MAX = 14          # stocks kept of a read-through theme (the card shows them all; the alert line its top 2)
NO_OWN = ("No company news", "Sector move", "Earlier news")
OPEN_GAP = 5.0       # after the open: a stock that has just reported, up this much on the day, %
OPEN_VOL = 2.0       # ... on this volume pace for the time of day (live.json's relative volume at time)


def chains(path=None):
    try:
        return json.load(open(path or os.path.join(HERE, "news_chains.json"))).get("chains") or []
    except Exception as e:
        print(f"readthrough: no chains: {e!r}", file=sys.stderr)
        return []


def news_of(r, direction="up"):
    """(the words of the stock's own news, its text to search, a link, own) or None: `own` False = only a headline on a row
    the code filed as a sector move / no company news. direction: the side the row was graded on (a gap-down's row for
    find_down)"""
    r = r or {}
    c, why = str(r.get("catalyst") or "").strip(), str(r.get("reason") or "").strip()
    if not c or (r.get("direction") or "up") != direction:
        return None
    hd = r.get("headline") or {}
    url = hd.get("url") or next(iter(r.get("sources") or []), "")
    if not c.startswith(NO_OWN):
        t = str(hd.get("title") or "") or why.split(" (")[0]
        return c.replace(" (headline)", "") + ": " + (why[:157] + "..." if len(why) > 160 else why), t + " " + why, url, True
    m = re.search(r"headline: (.+?)(?: \([^()]*\d{1,2}:\d\d [AP]M ET\))?(?:;|$)", why)
    if c.startswith("Earlier news") or not m:
        return None
    return "Headline: " + m.group(1).strip(), m.group(1), url, False


def listed_of(launch):
    """the stocks on Launches, START DAYS, 3-SETUPS or a Watchlist list"""
    out = set()
    for k in ("launches", "start_days", "setups3", "ema50_undercut", "laggards"):
        out |= {r.get("symbol") for r in (launch or {}).get(k) or [] if isinstance(r, dict)}
    out |= {r.get("symbol") for r in ((launch or {}).get("gob_watch") or {}).get("rows") or [] if r.get("lists")}
    return out - {None}


def leaders_of(launch):
    """{theme: [its top leader, its other leaders ...]} from the evening scan's group levels (launch.json group_rank rows: the
    leaders session, Dec 2 2026); the user: "top2 agreed leaders/or tops 3-4 names" """
    out = {}
    for r in ((launch or {}).get("group_rank") or {}).get("rows") or []:
        if r.get("kind") == "theme" and r.get("group"):
            ld = [x for x in [r.get("lead") or ""] + str(r.get("leaders") or "").split() if x]
            out[r["group"]] = list(dict.fromkeys(ld))
    return out


def ranked(got, lead_list, down=False):
    """the theme's movers [(chg, sym), ...] with its leaders first (in the group's own order), then the biggest move first ->
    (the list, how many at its front are leaders: STAR_MAX at most; None when the group's leaders are not known).
    down: the biggest drop first"""
    got = sorted(got, reverse=not down)
    if lead_list is None:
        return got, None
    front = [g for s in lead_list for g in got if g[1] == s][:STAR_MAX]
    return front + [g for g in got if g not in front], len(front)


def find(pm_rows, news, themes, listed=(), ch=None, mcap=None, leaders=None):
    """[card, ...], the biggest gap first. card = {"sym", "chg", "news", "url", "own", "kind", "what", "named", "big", "peers":
    [{"theme", "stocks": [[sym, chg, listed, own news], ...]}], "chain": name or None, "read": [{"theme", "stocks": [[sym, chg,
    listed], ...], "why": "chain" | "news"}]}; only leaders with peers or a read-through, or with a big deal of their
    own ("alone": "no theme" | "theme quiet" then, no peers and no read). mcap = {sym: $B} (None: every leader counts as a
    heavyweight)"""
    ch = chains() if ch is None else ch
    mem = {t["theme"]: (t.get("members") or "").split() for t in themes if t.get("theme")}
    chg = lambda s: pm_rows[s][1] if pm_rows.get(s) and pm_rows[s][0] is not None and pm_rows[s][1] is not None else None
    lead = {}
    for sym, r in news.items():
        c, nw = chg(sym), news_of(r)
        if c is not None and c >= GAP and nw:
            lead[sym] = (c, nw)
    out = []
    for sym, (c, (words, text, url, own)) in sorted(lead.items(), key=lambda x: -x[1][0]):
        mine = [t for t, m in mem.items() if sym in m]
        peers = []
        for t in mine:
            got, st_ = ranked([(chg(x), x) for x in mem[t] if x != sym and (chg(x) or 0) >= PEER_MIN], (leaders or {}).get(t) if leaders is not None else None)
            if got:
                peers.append({"theme": t, "stocks": [[x, v, x in listed, x in lead and lead[x][1][3]] for v, x in got], "stars": st_ or 0})
        heavy = mcap is None or (mcap.get(sym) or 0) >= BIG_CAP or any(
            sym in sorted(mem[t], key=lambda x: -(mcap.get(x) or 0))[:TOP_N] for t in mine)
        rd = newsread.read(news.get(sym) or {}, sym, text if not own else None, (mcap or {}).get(sym), heavy)
        want, name = [], None
        if rd["big"]:
            # the chains written out: the leader's theme is in one and its news has the chain's words -> its other themes
            for k in ch:
                if set(k.get("themes") or []) & set(mine) and (rd["kind"] == "earnings" or any(re.search(w, text, re.I) for w in k.get("words") or [])):
                    want += [(t, "chain") for t in k["themes"]]
                    name = name or k["name"]
            want += [(t, "news") for t in rd["about"]]      # and the themes the news itself is about
            name = name or rd.get("topic")
        read, seen, done = [], {sym} | {x[0] for p in peers for x in p["stocks"]}, set()
        for t, why in want:
            if t in mine or t not in mem or t in done:
                continue
            done.add(t)
            got, st_ = ranked([(chg(x), x) for x in mem[t] if x not in seen and (chg(x) or 0) >= RT_MIN], (leaders or {}).get(t) if leaders is not None else None)
            got = got[:RT_MAX]
            seen |= {x for _, x in got}
            if got:
                read.append({"theme": t, "stocks": [[x, v, x in listed] for v, x in got], "why": why, **({} if st_ is None else {"stars": st_})})
        if not own and not read:        # a headline on a sector-move row counts only for a read-through
            continue
        # a big deal of its own shows even with nobody moving with it: a stock in no theme has no "its theme" line and no
        # chain (the user, Dec 16 2026, FRVO +9%: a $4.8B Department of Energy loan commitment, "not in a read through");
        # the card then says what the news is and that no theme stock moves with it ("alone")
        solo = own and rd["big"] and rd["kind"] in ("demand", "funding")       # a deal / government money, not a report
        if peers or read or solo:
            out.append({"sym": sym, "chg": c, "news": words, "url": url if str(url).startswith("https://") else "", "own": own,
                        "kind": rd["kind"], "what": newsread.words(rd), "named": rd["named"], "big": rd["big"],
                        "peers": peers, "chain": name if read else None, "read": read,
                        **({} if peers or read else {"alone": "no theme" if not mine else "theme quiet"})})
    return out


DOWN_KINDS = ("earnings", "earnings miss", "demand")      # the news of a heavyweight that speaks for its chain on the way down


def find_down(pm_rows, news, themes, listed=(), ch=None, mcap=None, leaders=None):
    """the same map on the way down (the user, Dec 11 2026: "2# do that"): [card, ...], the biggest drop first. A card is find()'s
    with "dir": "down": the leader = a heavyweight down GAP+ pre-market on its own earnings report or deal / order news; "peers" =
    its theme's stocks down PEER_MIN+; "read" = the chain's other themes with their stocks down RT_MIN+. Only leaders with
    peers or a read-through. mcap = {sym: $B}: needed (no market caps = no heavyweight = no card)"""
    if not mcap:
        return []
    ch = chains() if ch is None else ch
    mem = {t["theme"]: (t.get("members") or "").split() for t in themes if t.get("theme")}
    chg = lambda s: pm_rows[s][1] if pm_rows.get(s) and pm_rows[s][0] is not None and pm_rows[s][1] is not None else None
    lead_of = lambda t: (leaders or {}).get(t) if leaders is not None else None
    out = []
    for sym, r in news.items():
        c, nw = chg(sym), news_of(r, "down")
        if c is None or c > -GAP or not nw or not nw[3]:
            continue
        words, text, url, _ = nw
        mine = [t for t, m in mem.items() if sym in m]
        heavy = (mcap.get(sym) or 0) >= BIG_CAP or any(sym in sorted(mem[t], key=lambda x: -(mcap.get(x) or 0))[:TOP_N] for t in mine)
        kind = newsread.kind_of(r)
        if not heavy or kind not in DOWN_KINDS:
            continue
        peers = []
        for t in mine:
            got, st_ = ranked([(chg(x), x) for x in mem[t] if x != sym and chg(x) is not None and chg(x) <= -PEER_MIN], lead_of(t), down=True)
            if got:
                peers.append({"theme": t, "stocks": [[x, v, x in listed, False] for v, x in got], "stars": st_ or 0})
        want, name = [], None
        for k in ch:
            if set(k.get("themes") or []) & set(mine) and (kind != "demand" or any(re.search(w, text, re.I) for w in k.get("words") or [])):
                want += k["themes"]
                name = name or k["name"]
        read, seen, done = [], {sym} | {x[0] for p in peers for x in p["stocks"]}, set()
        for t in want:
            if t in mine or t not in mem or t in done:
                continue
            done.add(t)
            got, st_ = ranked([(chg(x), x) for x in mem[t] if x not in seen and chg(x) is not None and chg(x) <= -RT_MIN], lead_of(t), down=True)
            got = got[:RT_MAX]
            seen |= {x for _, x in got}
            if got:
                read.append({"theme": t, "stocks": [[x, v, x in listed] for v, x in got], "why": "chain", **({} if st_ is None else {"stars": st_})})
        if peers or read:
            what = ("its earnings report, sold: from one of its theme's largest stocks" if kind.startswith("earnings")
                    else "deal / order news, sold: from one of its theme's largest stocks")
            out.append({"sym": sym, "chg": c, "dir": "down", "news": words, "url": url if str(url).startswith("https://") else "", "own": True,
                        "kind": kind, "what": what, "named": [], "big": True, "peers": peers, "chain": name if read else None, "read": read})
    return sorted(out, key=lambda c_: c_["chg"])


# ───────── the report read on a card, and the cards after the open (Dec 18 2026) ─────────
def reported_for(earn_rows, day, events=None):
    """{SYM: {"er": the report read, "url": its release}}: the reports the session `day` reacts to (out before its open or
    after the close before). The Earnings tab's rows, and the bellwethers that are not on the tab (radar-data events.json: a
    card's own row, e.g. Darden; their read is the Event card's verdict). The read = the report's facts only, no price
    (radar/earnings.py score; the Event card's rule, Dec 11 2026)"""
    import earnings as E
    out = {}
    for r in earn_rows or []:
        try:
            if r.get("reported") and r.get("when") in ("bmo", "amc") and E.reaction_day(r) == day:
                read, pts, why = E.score(dict(r, move_after=False, move=None))
                if read:
                    out[r["sym"]] = {"er": {"read": read, "points": pts, "why": why}, "url": r.get("rel_url") or ""}
        except Exception:
            continue
    for ev in (events or {}).get("events") or []:
        v = ev.get("verdict") or {}
        if ev.get("sym") not in out and ev.get("kind") == "earnings" and ev.get("status") == "out" and ev.get("react_day") == day and v.get("read"):
            out[ev["sym"]] = {"er": {"read": v["read"], "points": v.get("points"), "why": v.get("why") or ""},
                              "url": next((d.get("url") for d in ev.get("docs") or [] if d.get("url")), "")}
    return out


def add_reads(cards, rep):
    """each card of a stock that has just reported gets its report read ("er")"""
    for c in cards:
        e = rep.get(c.get("sym"))
        if e:
            c["er"] = e["er"]
        else:
            c.pop("er", None)
    return cards


def find_open(live_rows, rep, themes, listed=(), ch=None, mcap=None, leaders=None, have=(), at=""):
    """the cards after the open: [card, ...] for the stocks of `rep` (reported_for) not in `have`, up OPEN_GAP+ on the day on
    OPEN_VOL+ the usual volume for the time of day. A card is find()'s with "open": True, "at": the time, "vol": the pace,
    "er": the report read; its peers and read-through are measured on the live moves. live_rows = live.json's rows
    ([price, change %, volume, time, relative volume at time, ...])"""
    ch = chains() if ch is None else ch
    mem = {t["theme"]: (t.get("members") or "").split() for t in themes if t.get("theme")}
    chg = lambda s: live_rows[s][1] if live_rows.get(s) and live_rows[s][0] is not None and live_rows[s][1] is not None else None
    lead_of = lambda t: (leaders or {}).get(t) if leaders is not None else None
    out = []
    for sym, e in rep.items():
        row = live_rows.get(sym)
        c, rv = chg(sym), (row[4] if row and len(row) > 4 else None)
        if sym in have or c is None or c < OPEN_GAP or rv is None or rv < OPEN_VOL:
            continue
        er = e["er"]
        mine = [t for t, m in mem.items() if sym in m]
        heavy = bool(mcap) and ((mcap.get(sym) or 0) >= BIG_CAP or any(sym in sorted(mem[t], key=lambda x: -(mcap.get(x) or 0))[:TOP_N] for t in mine))
        peers = []
        for t in mine:
            got, st_ = ranked([(chg(x), x) for x in mem[t] if x != sym and (chg(x) or 0) >= PEER_MIN], lead_of(t))
            if got:
                peers.append({"theme": t, "stocks": [[x, v, x in listed, x in rep] for v, x in got], "stars": st_ or 0})
        want, name = [], None
        for k in ch if heavy else []:               # a heavyweight's results speak for its chain, as before the open
            if set(k.get("themes") or []) & set(mine):
                want += k["themes"]
                name = name or k["name"]
        read, seen, done = [], {sym} | {x[0] for p_ in peers for x in p_["stocks"]}, set()
        for t in want:
            if t in mine or t not in mem or t in done:
                continue
            done.add(t)
            got, st_ = ranked([(chg(x), x) for x in mem[t] if x not in seen and (chg(x) or 0) >= RT_MIN], lead_of(t))
            got = got[:RT_MAX]
            seen |= {x for _, x in got}
            if got:
                read.append({"theme": t, "stocks": [[x, v, x in listed] for v, x in got], "why": "chain", **({} if st_ is None else {"stars": st_})})
        url = e.get("url") or ""
        out.append({"sym": sym, "chg": c, "news": "Earnings: " + er["why"], "url": url if str(url).startswith("https://") else "", "own": True,
                    "kind": "earnings", "what": "its earnings report, running after the open" + (": from one of its theme's largest stocks" if heavy and mine else ""),
                    "named": [], "big": heavy, "peers": peers, "chain": name if read else None, "read": read,
                    "open": True, "at": at, "vol": rv, "er": er,
                    **({} if peers or read else {"alone": "no theme" if not mine else "theme quiet"})})
    return sorted(out, key=lambda c_: -c_["chg"])


def shape(c):
    """what a card says, without its prices: a card is written again only when this changes (the page shows the live moves)"""
    er = c.get("er") or {}
    return [c.get("sym"), c.get("dir"), c.get("news"), er.get("read"), er.get("points"), c.get("alone"), c.get("chain"),
            [[p_["theme"], sorted(x[0] for x in p_["stocks"])] for p_ in c.get("peers") or []],
            [[t["theme"], sorted(x[0] for x in t["stocks"])] for t in c.get("read") or []]]


def refresh(pm, news, themes, launch, stocks, earn_rows=None, live=None, reread=False, now_hm="", events=None):
    """premarket_live.json's cards after the open -> (the cards, changed?): the pre-market cards built again with the news as
    it stands (reread), every card's report read, and the cards after the open (from 9:35; their theme lines follow the live
    moves; a card once shown stays for the day, with the time it first showed)"""
    was = pm.get("readthrough") or []
    pre, opn = [c for c in was if not c.get("open")], [c for c in was if c.get("open")]
    ls = listed_of(launch) if launch else set()
    ld = leaders_of(launch) if launch else None
    mc = {r["symbol"]: r.get("mcap_b") for r in stocks or []}
    day = pm.get("date")
    if reread and news and news.get("day") == day and pm.get("rows"):
        nw = load_news(news)
        pre = find(pm["rows"], nw, themes, ls, mcap=mc, leaders=ld) + find_down(pm["rows"], nw, themes, ls, mcap=mc, leaders=ld)
    rep = reported_for(earn_rows, day, events) if earn_rows or events else {}
    if rep:
        add_reads(pre, rep)
    if live and live.get("session") == day and live.get("rows") and rep and now_hm >= "09:35":
        old = {c["sym"]: c for c in opn}
        new = {c["sym"]: c for c in find_open(live["rows"], rep, themes, ls, mcap=mc, leaders=ld, have={c["sym"] for c in pre}, at=now_hm)}
        for sym, c in new.items():
            if sym in old:
                c["at"] = old[sym].get("at") or c["at"]
                if shape(c) == shape(old[sym]):
                    new[sym] = old[sym]                # the same card: only its prices moved
        opn = [new.get(c["sym"], c) for c in opn] + [c for sym, c in new.items() if sym not in old]
    cards = pre + opn
    return cards, json.dumps(cards, sort_keys=True) != json.dumps(was, sort_keys=True)


def names(t, down=False):
    """a theme's names for the alert line: its leaders (starred), then its biggest movers, NAMES at most (without the group's
    leaders: its TOP biggest movers, as before Dec 2 2026)"""
    k = t.get("stars")
    if k is None:
        return [f"{x[0]} {x[1]:+.1f}%" for x in t["stocks"][:TOP]], TOP
    show = t["stocks"][:k] + sorted(t["stocks"][k:], key=lambda x: x[1] if down else -x[1])[:max(NAMES - k, 0)]
    return [("★ " if i < k else "") + f"{x[0]} {x[1]:+.1f}%" for i, x in enumerate(show)], len(show)


def line(card, brief=False):
    """the read-through in one line for the NEWS GAP alert: what the news is, then each theme's leaders and biggest movers
    (LINE_MAX themes at most), or ''. brief: without the counts, for the combined alert"""
    if not card:
        return ""
    if card.get("dir") == "down":       # the way down: its theme's stocks down 3%+, then the chain's other themes down 1%+
        nm = lambda t: ", ".join(names(t, True)[0]) + (f" (+{len(t['stocks']) - names(t, True)[1]} more)" if not brief and len(t["stocks"]) > names(t, True)[1] else "")
        own = "; ".join(f"its theme {t['theme']} (down 3%+): " + nm(t) for t in card.get("peers") or [])
        rd = card.get("read") or []
        oth = (f"read-through DOWN, {card['chain']} (down 1%+): " + "; ".join(f"{t['theme']}: " + nm(t) for t in rd[:LINE_MAX])
               + (f"; and {len(rd) - LINE_MAX} more themes on the Pre-market tab" if len(rd) > LINE_MAX else "")) if rd else ""
        return " · ".join(p for p in (f"news read: {card['what']}", own, oth) if p)
    head = f"news read: {card['what']}" if card.get("what") else ""
    if not card.get("read"):
        return head
    show = card["read"][:LINE_MAX]
    head += " · " if head else ""
    if brief:
        return head + "read-through: " + "; ".join(f"{t['theme']}: " + ", ".join(names(t)[0]) for t in show)
    return (head + f"read-through, {card['chain']}: " + "; ".join(
        f"{t['theme']}: " + ", ".join(names(t)[0])
        + (f" (+{len(t['stocks']) - names(t)[1]} more up 1%+)" if len(t["stocks"]) > names(t)[1] else "") for t in show)
        + (f"; and {len(card['read']) - len(show)} more themes on the Pre-market tab" if len(card["read"]) > len(show) else ""))


def load_news(cg):
    return {**((cg or {}).get("news") or {}), **((cg or {}).get("rows") or {})}


def _load(p):
    try:
        return json.load(open(p)) if p and p != "-" and os.path.exists(p) else None
    except Exception:
        return None


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--refresh":
        # python3 radar/readthrough.py --refresh <premarket_live.json> <news.json | -> <themes.json> <launch.json | -> <stocks.json>
        #         [--earnings=earnings.json] [--events=events.json] [--live=live.json] [--reread] [--at=HH:MM]
        # (the day job, after the open)
        import datetime, zoneinfo
        opts = {a.split("=")[0]: (a.split("=", 1)[1] if "=" in a else "1") for a in sys.argv[2:] if a.startswith("--")}
        args = [a for a in sys.argv[2:] if not a.startswith("--")]
        pm, th = json.load(open(args[0])), json.load(open(args[2]))
        th = th.get("themes", []) if isinstance(th, dict) else th
        ej = _load(opts.get("--earnings")) or {}
        at = opts.get("--at") or datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York")).strftime("%H:%M")
        cards, changed = refresh(pm, _load(args[1]), th, _load(args[3]), _load(args[4]) or [], ej.get("rows"), _load(opts.get("--live")),
                                 "--reread" in opts, at, _load(opts.get("--events")))
        if changed:
            pm["readthrough"], pm["read_at"] = cards, at
            json.dump(pm, open(args[0] + ".tmp", "w"), separators=(",", ":"))
            os.replace(args[0] + ".tmp", args[0])
        for c_ in cards:
            print(c_["sym"], f"{c_['chg']:+.1f}%", "| after the open" if c_.get("open") else "| DOWN" if c_.get("dir") == "down" else "|",
                  (c_.get("er") or {}).get("read") or "-", "| peers:", [(p_["theme"], len(p_["stocks"])) for p_ in c_["peers"]], "| read:", [t["theme"] for t in c_["read"]])
        print("read-through:", len(cards), "cards,", "changed" if changed else "same")
        sys.exit(0)
    pm, cg, th = (json.load(open(p)) for p in sys.argv[1:4])
    th = th.get("themes", []) if isinstance(th, dict) else th
    ls = listed_of(json.load(open(sys.argv[4]))) if len(sys.argv) > 4 else set()
    mc = {r["symbol"]: r.get("mcap_b") for r in json.load(open(sys.argv[5]))} if len(sys.argv) > 5 else None
    ld = leaders_of(json.load(open(sys.argv[4]))) if len(sys.argv) > 4 else None
    for c_ in find(pm.get("rows") or {}, load_news(cg), th, ls, mcap=mc, leaders=ld):
        print(c_["sym"], f"{c_['chg']:+.1f}%", "|", c_["kind"], "|", c_["what"] or "-", "| peers:", [(p["theme"], len(p["stocks"])) for p in c_["peers"]])
        for t in c_["read"]:
            print("     ", t["why"], "|", t["theme"], "|", ", ".join(f"{x[0]} {x[1]:+.1f}" for x in t["stocks"][:8]))
        print("   ", line(c_))
    for c_ in find_down(pm.get("rows") or {}, load_news(cg), th, ls, mcap=mc, leaders=ld):
        print(c_["sym"], f"{c_['chg']:+.1f}%", "| DOWN |", c_["kind"], "|", c_["what"])
        print("   ", line(c_))
