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
  named by the news the themes the news itself is about (newsread TOPICS: power for an AI data center -> the power themes)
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
RT_MAX = 14          # stocks kept of a read-through theme (the card shows them all; the alert line its top 2)
NO_OWN = ("No company news", "Sector move", "Earlier news")


def chains(path=None):
    try:
        return json.load(open(path or os.path.join(HERE, "news_chains.json"))).get("chains") or []
    except Exception as e:
        print(f"readthrough: no chains: {e!r}", file=sys.stderr)
        return []


def news_of(r):
    """(the words of the stock's own news, its text to search, a link, own) or None: `own` False = only a headline on a row
    the code filed as a sector move / no company news"""
    r = r or {}
    c, why = str(r.get("catalyst") or "").strip(), str(r.get("reason") or "").strip()
    if not c or (r.get("direction") or "up") != "up":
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


def find(pm_rows, news, themes, listed=(), ch=None, mcap=None):
    """[card, ...], the biggest gap first. card = {"sym", "chg", "news", "url", "own", "kind", "what", "named", "big", "peers":
    [{"theme", "stocks": [[sym, chg, listed, own news], ...]}], "chain": name or None, "read": [{"theme", "stocks": [[sym, chg,
    listed], ...], "why": "chain" | "news"}]}; only leaders with peers or a read-through. mcap = {sym: $B} (None: every
    leader counts as a heavyweight)"""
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
            got = sorted(((chg(x), x) for x in mem[t] if x != sym and (chg(x) or 0) >= PEER_MIN), reverse=True)
            if got:
                peers.append({"theme": t, "stocks": [[x, v, x in listed, x in lead and lead[x][1][3]] for v, x in got]})
        heavy = mcap is None or (mcap.get(sym) or 0) >= BIG_CAP or any(
            sym in sorted(mem[t], key=lambda x: -(mcap.get(x) or 0))[:TOP_N] for t in mine)
        rd = newsread.read(news.get(sym) or {}, sym, text if not own else None, (mcap or {}).get(sym), heavy)
        want, name = [], None
        if rd["big"]:
            # the chains written out: the leader's theme is in one and its news has the chain's words -> its other themes
            for k in ch:
                if set(k.get("themes") or []) & set(mine) and any(re.search(w, text, re.I) for w in k.get("words") or []):
                    want += [(t, "chain") for t in k["themes"]]
                    name = name or k["name"]
            want += [(t, "news") for t in rd["about"]]      # and the themes the news itself is about
            name = name or rd.get("topic")
        read, seen, done = [], {sym} | {x[0] for p in peers for x in p["stocks"]}, set()
        for t, why in want:
            if t in mine or t not in mem or t in done:
                continue
            done.add(t)
            got = sorted(((chg(x), x) for x in mem[t] if x not in seen and (chg(x) or 0) >= RT_MIN), reverse=True)[:RT_MAX]
            seen |= {x for _, x in got}
            if got:
                read.append({"theme": t, "stocks": [[x, v, x in listed] for v, x in got], "why": why})
        if not own and not read:        # a headline on a sector-move row counts only for a read-through
            continue
        if peers or read:
            out.append({"sym": sym, "chg": c, "news": words, "url": url if str(url).startswith("https://") else "", "own": own,
                        "kind": rd["kind"], "what": newsread.words(rd), "named": rd["named"], "big": rd["big"],
                        "peers": peers, "chain": name if read else None, "read": read})
    return out


def line(card, brief=False):
    """the read-through in one line for the NEWS GAP alert: what the news is, then each theme's top 2 (LINE_MAX themes at most),
    or ''. brief: without the counts, for the combined alert"""
    if not card:
        return ""
    head = f"news read: {card['what']}" if card.get("what") else ""
    if not card.get("read"):
        return head
    show = card["read"][:LINE_MAX]
    head += " · " if head else ""
    if brief:
        return head + "read-through: " + "; ".join(f"{t['theme']}: " + ", ".join(f"{x[0]} {x[1]:+.1f}%" for x in t["stocks"][:TOP]) for t in show)
    return (head + f"read-through, {card['chain']}: " + "; ".join(
        f"{t['theme']}: " + ", ".join(f"{x[0]} {x[1]:+.1f}%" for x in t["stocks"][:TOP])
        + (f" (+{len(t['stocks']) - TOP} more up 1%+)" if len(t["stocks"]) > TOP else "") for t in show)
        + (f"; and {len(card['read']) - len(show)} more themes on the Pre-market tab" if len(card["read"]) > len(show) else ""))


def load_news(cg):
    return {**((cg or {}).get("news") or {}), **((cg or {}).get("rows") or {})}


if __name__ == "__main__":
    pm, cg, th = (json.load(open(p)) for p in sys.argv[1:4])
    th = th.get("themes", []) if isinstance(th, dict) else th
    ls = listed_of(json.load(open(sys.argv[4]))) if len(sys.argv) > 4 else set()
    mc = {r["symbol"]: r.get("mcap_b") for r in json.load(open(sys.argv[5]))} if len(sys.argv) > 5 else None
    for c_ in find(pm.get("rows") or {}, load_news(cg), th, ls, mcap=mc):
        print(c_["sym"], f"{c_['chg']:+.1f}%", "|", c_["kind"], "|", c_["what"] or "-", "| peers:", [(p["theme"], len(p["stocks"])) for p in c_["peers"]])
        for t in c_["read"]:
            print("     ", t["why"], "|", t["theme"], "|", ", ".join(f"{x[0]} {x[1]:+.1f}" for x in t["stocks"][:8]))
        print("   ", line(c_))
