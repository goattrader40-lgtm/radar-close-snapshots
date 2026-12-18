#!/usr/bin/env python3
"""Event links: when a bellwether reports, which stocks are tied to it, why, and what the bellwether itself said about them.

  python3 radar/event.py build  <bellwethers.json> <earnings.json> <stocks.json> <out events.json> [previous events.json]
  python3 radar/event.py replay <bellwethers.json> <stocks.json> <out> SYM YYYY-MM-DD|prev   (a past report, read again)

The user, Nov 17 2026 (NVDA's report): "it has major implications for all companies depend on nvda ... our code should be
able to connect dots"; "logic and rationale should be accurate linking"; "reason of alert has to be clear explanation ...
price and volume makes me decide, new direct link, fundamental news helps conviction". By code, no Claude:
  the links   radar/bellwethers.json (and, by rule, each named theme's 4 largest core stocks and any of $50B+: all_bellwethers):
              every linked stock written out with its tier (direct tie / one step away / rival / same
              spending) and the reason. A stock without an entry has no link and gets no reason.
  the event   the bellwether is on the Earnings tab (earnings.json): the event runs from the morning of its report to 8 PM ET
              of the reaction session (a report after the close: the next session).
  what it     its own words, quoted: the results filing at the SEC (8-K item 2.02): every exhibit, so NVIDIA's press release
  said        AND its CFO commentary. Each topic of the map (networking, the AI clouds, supply, power ...) keeps the 2
              sentences that say most about it (the topic's words, a number, a change). No sentence = "nothing in the
              release". The earnings call itself is not on the SEC and no free source carries it: the news feed's headlines
              about the bellwether since the report (Alpaca / Benzinga, which carry the call's main remarks) are matched to
              the same topics and shown as "heard", marked as a headline, not a quote.
  the moves   Yahoo quotes of every linked stock (after hours on the evening, pre-market, live); the page refreshes them
              from its own pre-market / live files.
  the proof   where the linked company's own annual report names the bellwether (a stake, a share of its revenue, a contract),
              the map keeps that sentence ("evidence", found by radar/probe_links.py) and the card links to the report
  the read    (the user, Dec 11 2026, Broadcom's report of Dec 9: "based on report has to have reading, winners looser ... then it
              can shows reaction of stocks"; "its about mapping"; "it should show i judge myself"): winners_of. The report read
              from its FACTS only (the Earnings tab's points without the price move: beat / miss, the guide vs the street,
              growth). Bullish or better = WINNERS, somewhat bearish or worse = LOSERS, mixed = none. Who: the LEADERS (the
              evening scan's group levels, 3 a group) of the bellwether's own themes, of the other themes of its chain when
              it is a heavyweight (radar/news_chains.json: AI chips -> servers, networking, optics, memory), and of any other
              theme its report speaks about. The price never picks a winner: each name's move is shown next to it.
              Since Dec 18 2026 (Micron's report of Dec 17: a beat read Bullish, the memory names as winners; four firms cut
              their price targets by 8:20 the next morning and MU opened 7% lower; the user: "mu reading is wrong") two
              more facts are in the score: a call that speaks of strong AND weak demand is mixed (no point), and 3+
              analysts cutting their target with none raising takes 2 points (radar/targets.py, "pt" on the event).
              And what the call names as WEAK, by product, is shown with its sellers ("call.soft": NAND flash -> SNDK,
              SIMO, SKHY; radar/calltext.py soft_of, theme_words.json "products"; the user: "sndk weakness should have
              been in news read through come on its simple mapping"), whatever the read: a warning, not a short.
              LOSERS are named only while the bellwether itself is down 3%+ on the report (the user: "mainly we focus on
              winner / if its gap down then losers with it"; Costco Dec 10 2026: a revenue miss of 0.9% alone named DLTR
              and DG, +2.3% and +2.5%): the page decides it from the live move (docs/index.html EV_LOSE_GAP).
  the call    (the user, Dec 11 2026: "we get call transcript to earnings grading as well", "if call says bottleneck servers,
              it would automatically know it"): radar/calltext.py reads the call's transcript into the Earnings tab's row
              ("call"). Here: the themes management speaks about join the report's ("in the report" groups, marked as said
              on the call), and what it says is in SHORT SUPPLY (memory, optics, servers, power ...: theme_words.json
              "inputs") comes first, "why": "tight", whatever the read: Broadcom Dec 9 2026, "supply, wafers, memory,
              substrates, all been so tight" -> Memory & Storage's leaders. The call's demand statement is shown with it.
  the reason  for each linked stock one line: the event and its result, the stock's tie, the bellwether's sentence about that
              tie. radar/alerts.py puts it on that stock's alerts during the reaction session ("why:"); the Pre-market
              tab's Event card shows all of it.
"""
import concurrent.futures as cf, datetime, html, json, os, re, sys, time, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import earnings as E  # noqa: E402
import theme_event as TE  # noqa: E402
import readthrough as RT  # noqa: E402

NY = E.NY
GV = 5                       # the reader's version: a change re-reads the filing
TIERS = ["direct", "rival", "peer", "theme", "step", "spend"]
TIER_WORDS = {"direct": "direct tie", "rival": "rival", "peer": "same business", "theme": "its theme is in the report",
              "step": "one step away", "spend": "same spending, no tie"}
TIER_LABELS = {"peer": "Same business", "theme": "Its theme is in the report"}
FIRST = ("direct", "rival", "peer", "theme")     # level 1 (direct ties, rivals) and level 2 (the same theme); the derivatives stay off
X_MIN = 5                    # a sentence marks ANOTHER theme only with one of its words and a number, or two of its words
HOME_MAX, THEME_MAX = 12, 6  # stocks listed of the bellwether's own theme / of another theme its report speaks about
GROW = re.compile(r"(?:\bup|grew|growth of|growing|increased|increase of|rose|jumped|surged)\s+(?:by\s+|approximately\s+|more than\s+)?(\d{1,3}(?:\.\d+)?)\s?%"
                  r"|(\d{1,3}(?:\.\d+)?)\s?%\s+(?:year[- ]over[- ]year|from a year ago|y/y|growth|increase)", re.I)
BOILER = re.compile(r"forward-looking|risks and uncertainties|non-gaap (financial )?measures?|conference call|webcast|safe harbor|"
                    r"trademarks?|copyright|reconciliation|investor relations|for (more|further) information|press releases?|"
                    r"undue reliance|no obligation to update|form 10-[kq]|\bsec\b filings|"
                    r"\bwe (consider|define|believe that (these|this))\b|is defined as|useful information to (management|investors)|"
                    r"announced today (its )?financial results", re.I)
CUT = re.compile(r"CONDENSED CONSOLIDATED|About NVIDIA|Certain statements in this|Non-GAAP Measures|Safe Harbor", re.I)
CHANGE = re.compile(r"\b(record|grew|growth|up \d|down \d|increase[ds]?|decrease[ds]?|declined?|driven by|ramp|doubl|tripl|"
                    r"expect(s|ed)?|strong|surpass|exceed|accelerat|sold out|constrain|commitments (increased|were|of)|arriving|in (full )?production|"
                    r"announced|revealed|launched|unveiled|expanded|partner)", re.I)
MIN_SCORE = 3                # a sentence needs one of the topic's strong words (or three weak ones) to be quoted
CALLISH = re.compile(r"\b(says?|said|sees?|expects?|ceo|cfo|call|guid|outlook|forecast|demand|orders?|backlog)\b", re.I)


def money(v):
    if v is None:
        return "?"
    return f"${v / 1e9:.1f}B" if abs(v) >= 1e9 else f"${v / 1e6:.0f}M"


def next_session(d):
    d = datetime.date.fromisoformat(d) if isinstance(d, str) else d
    while True:
        d += datetime.timedelta(days=1)
        if E.trading(d):
            return d.isoformat()


def window(row):
    """(start, end, reaction day): from the morning of the report to 8 PM ET of the session that reacts to it"""
    react = row["date"] if row.get("when") == "bmo" else next_session(row["date"])
    return row["date"] + "T00:00", react + "T20:00", react


def when_words(row):
    d = datetime.date.fromisoformat(row["date"])
    w = {"bmo": "before the open", "amc": "after the close"}.get(row.get("when"), "")
    return f"{d:%a %b} {d.day}" + (" " + w if w else "")


# ───────── the filing: every exhibit of the results 8-K ─────────
def clean(raw):
    t = re.sub(r"(?is)<(script|style).*?</\1>", " ", raw)
    t = re.sub(r"(?i)</(p|li|div|tr|h[1-6]|table)>|<br\s*/?>", " ¶ ", t)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"[ \t\r\n\xa0]+", " ", html.unescape(t)).strip()


def filing_docs(sec, sym, day_from, day_to):
    """the results filing (8-K item 2.02, or a 6-K) accepted between the two days (ISO): {filed, docs: [{url, kind, text}]}"""
    c = sec.cik.get(sym.upper())
    if not c:
        return None
    sub = json.loads(E.retry(lambda: E.http(f"https://data.sec.gov/submissions/CIK{c:010d}.json", E.SEC_UA)))
    f = sub["filings"]["recent"]
    for i, form in enumerate(f["form"]):
        if form not in ("8-K", "6-K") or (form == "8-K" and "2.02" not in (f["items"][i] or "")):
            continue
        acc_t = datetime.datetime.fromisoformat(f["acceptanceDateTime"][i].replace("Z", "+00:00")).astimezone(NY)
        d = acc_t.date().isoformat()
        if d > day_to:
            continue
        if d < day_from:
            return None
        base = f"https://www.sec.gov/Archives/edgar/data/{c}/{f['accessionNumber'][i].replace('-', '')}/"
        names = [x["name"] for x in json.loads(E.retry(lambda: E.http(base + "index.json", E.SEC_UA)))["directory"]["item"]]
        htm = [n for n in names if n.lower().endswith((".htm", ".html")) and "index" not in n.lower() and n != f["primaryDocument"][i]
               and not re.match(r"R\d+\.htm", n)]                 # R1.htm ...: the filing's data pages, not a document
        docs = []
        for n in htm[:6]:
            time.sleep(0.2)
            try:
                txt = clean(E.http(base + n, E.SEC_UA).decode("utf-8", "replace"))
            except Exception:
                continue
            if len(txt) < 1500:
                continue
            kind = ("supplemental data" if "supplement" in n.lower() else "CFO commentary" if re.search(r"CFO Commentary", txt[:800], re.I)
                    else "press release")
            docs.append({"url": base + n, "kind": kind, "text": txt})
        return {"filed": acc_t.isoformat(timespec="minutes"), "docs": docs}
    return None


def sentences(text):
    m = CUT.search(text, 1500)
    body = text[:m.start()] if m else text
    out = []
    for part in re.split(r"\s*¶\s*", body):
        for s in re.split(r"(?<=[a-z0-9%\)”\"])[.!?]\s+(?=[A-Z“\"$])", part):
            s = s.strip(" ·•-–—")
            if not (50 <= len(s) <= 460) or BOILER.search(s):
                continue
            if sum(ch.isalpha() or ch == " " for ch in s) < 0.72 * len(s):       # a table row, not a sentence
                continue
            out.append(s if s[-1] in ".!?" else s + ".")
    return out


def short(s, n=300):
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0].rstrip(",;:") + " …"


def said_for(docs, topics, min_score=None):
    """{topic: [{text, src, url}]}: the bellwether's own sentences that say most about each topic, at most 2"""
    min_score = MIN_SCORE if min_score is None else min_score
    pool = []
    for d in docs:
        for k, s in enumerate(sentences(d["text"])):
            pool.append((s, d["kind"], d["url"], k))
    out = {}
    for t, spec in topics.items():
        pats = [(re.compile(p, re.I), 3) for p in spec["find"]] + [(re.compile(p, re.I), 1) for p in spec.get("also") or []]
        cand = []
        for s, kind, url, k in pool:
            hits = [w for p, w in pats if p.search(s)]
            if sum(hits) < MIN_SCORE:
                continue
            if sum(hits) + (2 if re.search(r"\$\s?\d|\d\s?%|\d (billion|million)", s) else 0) < max(min_score, spec.get("min") or 0):
                continue
            sc = sum(hits) + (2 if re.search(r"\$\s?\d|\d\s?%|\d (billion|million)", s) else 0) \
                + (1 if CHANGE.search(s) else 0) + (0.5 if kind == "CFO commentary" else 0) - (2 if len(s) > 320 else 0) - (2 if s[0] in "“\"" else 0) - k / 2000      # the plain statement before the quoted remark
            cand.append((sc, s, kind, url))
        cand.sort(key=lambda x: -x[0])
        keep, seen = [], set()
        for sc, s, kind, url in cand:
            key = re.sub(r"\W+", "", s.lower())[:50]
            if key in seen:
                continue
            seen.add(key)
            keep.append({"text": short(s), "src": kind, "url": url})
            if len(keep) == 2:
                break
        if keep:
            out[t] = keep
    return out


def named_for(docs, names, relevant=None):
    """{sym: {text, src, url}}: the report's sentence that names the linked company itself (the strongest reason); only a
    sentence about the business the link is about (the map's 'relevant' words: a line on laptops is no reason for Dell's
    AI servers)"""
    out = {}
    rel = re.compile(relevant, re.I) if relevant else None
    pool = [(s, d["kind"], d["url"]) for d in docs for s in sentences(d["text"]) if not rel or rel.search(s)]
    for sym, pat in (names or {}).items():
        p = re.compile(r"(?<![A-Za-z])(" + pat + r")(?![A-Za-z])")
        cand = [(2 * bool(re.search(r"\$\s?\d|\d\s?%|\d (billion|million)", s)) + bool(CHANGE.search(s)) - len(s) / 400, s, kind, url)
                for s, kind, url in pool if p.search(s)]
        if cand:
            _, s, kind, url = max(cand)
            out[sym] = {"text": short(s, 380), "src": kind, "url": url, "topic": "named"}
    return out


def heard_for(arts, topics, since):
    """{topic: [{text, src, url}]} from the news feed's headlines about the bellwether since the report, at most 2 a topic"""
    out = {}
    ts = lambda n: datetime.datetime.fromisoformat(str(n.get("created_at") or "1970-01-01T00:00:00Z").replace("Z", "+00:00")).astimezone(NY)
    A = [n for n in arts if ts(n).isoformat() >= since and len(n.get("symbols") or []) <= 4 and n.get("headline")]
    for t, spec in topics.items():
        pats = [re.compile(p, re.I) for p in spec["find"] + (spec.get("also") or [])]
        cand = []
        for n in A:
            hl = html.unescape(n["headline"])
            hits = sum(1 for p in pats if p.search(hl))
            if hits:
                cand.append((hits + (2 if CALLISH.search(hl) else 0), ts(n), hl, n))
        cand.sort(key=lambda x: (-x[0], x[1]))
        keep, seen = [], set()
        for _, tm, hl, n in cand:
            key = re.sub(r"\W+", "", hl.lower())[:40]
            if key in seen:
                continue
            seen.add(key)
            keep.append({"text": short(hl, 220), "src": f"{n.get('source') or 'news'} {tm:%b} {tm.day} {tm:%H:%M} ET", "url": n.get("url") or ""})
            if len(keep) == 2:
                break
        if keep:
            out[t] = keep
    return out


# ───────── the result, the moves ─────────
def result_line(r):
    p = []
    if r.get("rev_act"):
        s = "revenue " + money(r["rev_act"])
        if r.get("rev_est"):
            s += f" vs {money(r['rev_est'])} est"
            if r.get("rev_surprise") is not None:
                s += f" ({r['rev_surprise']:+.1f}%)"
        if r.get("rev_growth") is not None:
            s += f", {r['rev_growth']:+.0f}% y/y"
        p.append(s)
    if r.get("eps_act") is not None:
        p.append(f"EPS {r['eps_act']:.2f}" + (f" vs {r['eps_est']:.2f} est" if r.get("eps_est") is not None else ""))
    g = r.get("guide") or {}
    if g.get("mid") and abs(g.get("vs_street") or 0) > 12:
        g = {}                               # a guide read 12%+ off the street is most likely another figure (TGT Nov 18 2026: -15%)
    if g.get("mid"):
        p.append(("next quarter's" if g.get("kind") == "q" else "the year's") + " revenue guide " + money(g["mid"])
                 + (f" ({g['vs_street']:+.1f}% vs the street)" if g.get("vs_street") is not None else ""))
    elif g.get("dir") in ("raised", "lowered", "reaffirmed"):
        p.append("guidance " + g["dir"])
    return "; ".join(p)


OUTLOOK = [re.compile(r"expected to be (?:between |in the range of )?\$\s?(\d[\d,.]*)\s*(billion|million)?\s*(?:and|to|-|–)\s*\$?\s?(\d[\d,.]*)\s*(billion|million)", re.I),
           re.compile(r"(?:revenue|net sales)[^.]{0,60}in the range of \$\s?(\d[\d,.]*)\s*(billion|million)?\s*(?:and|to|-|–)\s*\$?\s?(\d[\d,.]*)\s*(billion|million)", re.I),
           re.compile(r"expected to be \$\s?(\d[\d,.]*)\s*(billion|million)", re.I),
           # Broadcom: "First quarter fiscal year 2027 revenue guidance of approximately $38.7 billion" (Dec 9 2026)
           re.compile(r"revenue guidance of (?:approximately |about )?\$\s?(\d[\d,.]*)\s*(billion|million)", re.I)]


def outlook_mid(text):
    """the midpoint, in dollars, of a revenue outlook sentence ('$130.0 billion, plus or minus 3%', 'between $206.0 billion
    and $213.0 billion', 'in the range of $56-59 billion')"""
    u = lambda x: 1e9 if (x or "").lower() == "billion" else 1e6
    for k, p in enumerate(OUTLOOK):
        g = p.search(text or "")
        if not g:
            continue
        if k >= 2:
            return float(g.group(1).replace(",", "")) * u(g.group(2))
        a, b = float(g.group(1).replace(",", "")), float(g.group(3).replace(",", ""))
        return (a * u(g.group(2) or g.group(4)) + b * u(g.group(4))) / 2
    return None


def own_words(said, row, lead=("datacenter", "outlook"), n=2):
    """the result in the bellwether's own sentences: the first sentence of each of its lead topics (the map's "lead": NVIDIA
    Data Center revenue and the outlook; a cloud giant its capital spending and its cloud), the outlook's $ figure
    against the saved estimate"""
    p = []
    for t in lead:
        if said.get(t) and len(p) < n:
            x = short(said[t][0]["text"], 200).rstrip(".")
            if t == "outlook":
                v, est = outlook_mid(said[t][0]["text"]), (row.get("nq") or {}).get("rev")
                if v and est and 0.5 < v / est < 2:
                    x += f" ({(v / est - 1) * 100:+.1f}% vs the {money(est)} estimate)"
            if x not in p:
                p.append(x)
    return "; ".join(p)


# ───────── level 2: the same theme (the user, Nov 18 2026) ─────────
def load_words(map_path):
    try:
        return json.load(open(os.path.join(os.path.dirname(os.path.abspath(map_path)), "theme_words.json")))
    except Exception as e:
        print("no theme words:", repr(e)[:120])
        return {"themes": {}, "niches": {}, "generic": {}}


def members(S, T, any_adr=False):
    """the tradable stocks of a theme, the largest first (any_adr: the liquid ones whatever their ADR: a theme's bellwether is
    often a giant under your 3% ADR, Walmart for Retail)"""
    ok = (lambda s: (s.get("mcap_b") or 0) >= TE.MCAP_MIN and (s.get("dvol_20_m") or 0) >= TE.DVOL_MIN) if any_adr else TE.tradable
    return sorted((k for k, s in S.items() if T in TE.themes_of(s) and ok(s)), key=lambda k: -(S[k].get("mcap_b") or 0))


BW_TOP = 4            # a theme's bellwethers: its BW_TOP largest tradable core stocks ...
BW_CAP = 50.0         # ... and any core stock of $BW_CAP B+ (the user, Dec 2 2026, Marvell's report of Dec 1: "why it didnt show
                      # mrvl reported yesterdya improtant one?": MRVL, $135B, is the 4th of AI Networking; the rule was the 2 largest)
RANK_WORDS = ["largest", "second-largest", "third-largest", "fourth-largest"]


def all_bellwethers(bw, S, themes, W):
    """the written maps plus, for every named theme, its BW_TOP largest tradable core stocks and any core stock of $BW_CAP B+
    (Nov 18 2026: the two largest, the user: 'agree'; widened Dec 2 2026): their report is a reading of the theme. Each gets
    'home' (its themes); one without a written map reads the generic topics, its theme's words and its theme's niches"""
    B = {k: dict(v) for k, v in bw["bellwethers"].items()}
    home, home_rank = {}, {}
    for t in themes or []:
        if t.get("category") == "Auto groups":
            continue
        # the theme's own (core) stocks only (the user, Nov 20 2026: Keysight, auto-added to Semi Test & Packaging for moving
        # with it, was read as that theme's first reading; it is electronic test and measurement). A themes file without
        # the core list (an old one) keeps every member
        core_ = set(str(t.get("members") or "").split())
        ms = [x for x in members(S, t["theme"], True) if not core_ or x in core_]
        for i, sym in enumerate(ms):
            if i >= BW_TOP and (S[sym].get("mcap_b") or 0) < BW_CAP:
                continue
            home.setdefault(sym, []).append(t["theme"])
            home_rank[(sym, t["theme"])] = i
    for sym, Ts in home.items():
        if sym in B:
            B[sym]["home"] = Ts
            continue
        nm = re.sub(r"\s+(Inc\.?|Corp(oration)?\.?|Ltd\.?|Limited|plc|PLC|N\.V\.|S\.A\.|Holdings?|Group|Company|Co\.|\(The\))\b.*$", "", str(S[sym].get("name") or sym)).strip(" ,") or sym
        topics = {k: dict(v) for k, v in (W.get("generic") or {}).items()}
        for T in Ts:
            if (W.get("themes") or {}).get(T):
                topics["theme:" + T] = {"label": T, "find": W["themes"][T], "also": [], "min": X_MIN}
            for n, spec in ((W.get("niches") or {}).get(T) or {}).items():
                topics[f"niche:{T}:{n}"] = {"label": n, "find": spec["find"], "also": [], "min": X_MIN}
        rk = lambda T: RANK_WORDS[home_rank[(sym, T)]] if home_rank.get((sym, T), 0) < len(RANK_WORDS) else "one of the largest"
        what = " ".join(f"{nm} is {'' if rk(T).startswith('one') else 'the '}{rk(T)} stock{'s' if rk(T).startswith('one') else ''} of your {T} theme." for T in Ts) + \
            (" Its report is the first reading of that business for the whole group" if all(home_rank.get((sym, T), 0) < 2 for T in Ts)
             else " Its report is a reading of that business for the whole group") + ": no map is written for it, the links are its theme."
        B[sym] = {"name": nm, "auto": True, "home": Ts, "what": what, "topics": topics, "lead": ["recurring", "revenue", "outlook"],
                  "names": {}, "links": []}
    return B


def growth_of(text):
    """the first stated growth % of a sentence ('grew 32%', '110% from a year ago'), None without one"""
    g = GROW.search(text or "")
    return float(g.group(1) or g.group(2)) if g else None


def fastest(m, said, n=3):
    """the topics with the highest stated growth: where the report is growing fastest"""
    out, seen = [], set()
    for t, v in said.items():
        if t in ("outlook", "margin") or not v:
            continue
        g = growth_of(v[0]["text"])
        key = v[0]["text"][:60]
        if g is None or g < 5 or key in seen:
            continue
        seen.add(key)
        out.append({"label": (m["topics"].get(t) or {}).get("label") or t, "pct": g, "text": v[0]["text"], "src": v[0]["src"], "url": v[0]["url"],
                    "accel": bool(re.search(r"accelerat", v[0]["text"], re.I))})
    return sorted(out, key=lambda x: -x["pct"])[:n]


def accel_words(row):
    """speeding up or slowing (the user: 'acceleration could be this quarter and their guidance is a sign'): this quarter's
    revenue growth against the quarter before's, and against the growth its guide implies"""
    g, gp, gg = row.get("rev_growth"), row.get("rev_prev_growth"), (row.get("guide") or {}).get("growth")
    if g is None:
        return ""
    if abs((row.get("guide") or {}).get("vs_street") or 0) > 12 or (row.get("guide") or {}).get("kind") != "q":
        gg = None                            # only next quarter's guide, and only one read close to the street
    p = []
    if gp is not None:
        p.append(f"the quarter before {gp:+.0f}% y/y: " + ("speeding up" if g - gp >= 1 else "slowing" if gp - g >= 1 else "steady"))
    if gg is not None:
        p.append(f"its guide implies {gg:+.0f}%: " + ("faster still" if gg - g >= 1 else "slower" if g - gg >= 1 else "about the same"))
    return "; ".join(p)


def with_themes(B, m, S, said, xsaid, W, first=FIRST):
    """the map and the sentences with level 2 added: 1. the stocks of the bellwether's own theme(s) ('same business'), each
    with the sentence on its niche when the report has one; 2. the main stocks of every OTHER theme the report speaks about
    (a sentence with that theme's words and a number: 'its theme is in the report'). A stock with a direct tie or a rival
    stays where it is; a written reason is kept. Returns (map copy, sentences copy)"""
    m2 = dict(m, topics=dict(m["topics"]), links=list(m["links"]))
    said2 = dict(said)
    taken = {B} | {s for L in m["links"] for s, v in L["stocks"].items() if v[0] in ("direct", "rival")}
    written = {s: v[1] for L in m["links"] for s, v in L["stocks"].items()}
    nm, lead = m["name"], [t for t in (m.get("lead") or []) if t in m["topics"]]
    nms = nm + ("'" if nm.endswith("s") else "'s")
    for T in (m.get("home") or []) if "peer" in first else []:
        niches = (W.get("niches") or {}).get(T) or {}
        tkey = "theme:" + T
        st = {}
        for sym in [x for x in members(S, T) if x not in taken][:HOME_MAX]:
            mine = [(growth_of(said[f"niche:{T}:{n}"][0]["text"]) or 0, n) for n, spec in niches.items()
                    if sym in spec["stocks"] and said.get(f"niche:{T}:{n}")]
            mine.sort(reverse=True)
            tp = [f"niche:{T}:{n}" for _, n in mine] + ([tkey] if tkey in m["topics"] else []) + lead
            if not tp:
                continue
            st[sym] = ["peer", f"Same business as {nm}: your {T} theme" + (f", and {mine[0][1]} inside it" if mine else "") +
                       f". {nms} report can mean demand is strong for the whole group, or that it is taking business from the others: "
                       f"{sym}'s own price tells which.", tp]
            taken.add(sym)
        if st:
            m2["links"].append({"theme": T, "auto": True, "topics": ([tkey] if tkey in m["topics"] else []) + lead or lead,
                                "why": f"{nm} is one of the two largest stocks of your {T} theme: its report is the first reading of that business. "
                                       "For the others it is either the group's demand or business taken from them; price decides.",
                                "stocks": st})
    for T, qs in (xsaid or {}).items() if "theme" in first else []:
        if T in (m.get("home") or []):
            continue
        key = "x:" + T
        st = {}
        for sym in [x for x in members(S, T) if x not in taken][:THEME_MAX]:
            st[sym] = ["theme", written.get(sym) or f"One of the main stocks of your {T} theme, which {nms} report speaks about. "
                       f"No direct tie to {nm} is known: the sentence is about its line of business.", [key]]
            taken.add(sym)
        if st:
            m2["topics"][key] = {"label": T, "find": [], "also": []}
            said2[key] = qs
            m2["links"].append({"theme": T, "auto": True, "topics": [key], "stocks": st,
                                "why": f"{nms} report speaks about this business, so its main stocks are listed. No direct tie is claimed."})
    return m2, said2


def themes_said(docs, W, skip=()):
    """{theme: [sentences]}: the themes OTHER than its own that the report speaks about. A sentence found only by words that
    are also its OWN theme's words is the company on its own business, not on the other theme (Costco Dec 10 2026: its
    'Comparable Sales' slide linked Gap, AEO, ANF and URBN as 'its theme is in the report')"""
    themes = W.get("themes") or {}
    specs = {T: {"find": f, "also": []} for T, f in themes.items() if f and T not in skip}
    out = said_for(docs, specs, X_MIN)
    own = [re.compile(p, re.I) for T in skip for p in themes.get(T) or []]
    if own:
        for T in list(out):
            pats = [re.compile(p, re.I) for p in themes.get(T) or []]
            keep = []
            for q in out[T]:
                spans = [m.span() for p in pats for m in p.finditer(q["text"])]
                mine = [m.span() for p in own for m in p.finditer(q["text"])]
                if any(not any(a < d and c < b for c, d in mine) for a, b in spans):     # a word of that theme outside its own words
                    keep.append(q)
            if keep:
                out[T] = keep
            else:
                del out[T]
    return out


WIN_READS, LOSE_READS = ("Strong bullish", "Bullish"), ("Somewhat bearish", "Bearish")
WIN_N = 3                    # names a group: its leaders (the evening scan's group levels), else its largest stocks


def launch_leaders(path=None):
    """{theme: [its top leader, its leaders ...]} of the last evening scan (setups/launch.json group_rank), or {}"""
    try:
        return RT.leaders_of(json.load(open(path or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "setups", "launch.json"))))
    except Exception as e:
        print(f"event: no leaders: {e!r}", file=sys.stderr)
        return {}


def winners_of(B, row, S, themes, xsaid, leaders, chains=None, tight=None):
    """(verdict, groups): the report read from its facts, and who it speaks for (the user, Dec 11 2026; see the top of the file).
    verdict = {"read", "points", "why", "side": "winners" | "losers" | None}; groups = [{"theme", "why": "own" | "chain" |
    "said", "chain": its name, "quote": the report's sentence for "said", "stocks": [[sym, is a leader], ...]}]: its own
    themes first, then its chain's, then the themes its report speaks about. No side (a mixed report) = no groups.
    tight = {theme: quote}: what its earnings call says is in short supply (radar/calltext.py; the user, Dec 11 2026: "if
    call says bottleneck servers, it would automatically know it"): these groups come first with "why": "tight", whatever
    the side, a mixed report included: the sellers of a scarce thing have the pricing"""
    read, pts, why = E.score(dict(row, move_after=False, move=None))         # the facts only: no price in the read
    side = "winners" if read in WIN_READS else "losers" if read in LOSE_READS else None
    verdict = {"read": read, "points": pts, "why": why, "side": side}
    mem = {t["theme"]: (t.get("members") or "").split() for t in themes or [] if t.get("theme")}
    mine = [t for t, m in mem.items() if B in m]
    cap = lambda x: (S.get(x) or {}).get("mcap_b") or 0
    heavy = cap(B) >= RT.BIG_CAP or any(B in sorted(mem[t], key=lambda x: -cap(x))[:RT.TOP_N] for t in mine)
    want = [(t, "tight", None) for t in (tight or {}) if t not in mine]
    if side:
        want += [(t, "own", None) for t in mine]
        for k in (RT.chains() if chains is None else chains) if heavy else []:
            if set(k.get("themes") or []) & set(mine):
                want += [(t, "chain", k["name"]) for t in k["themes"]]
        want += [(t, "said", None) for t in (xsaid or {})]
    groups, done = [], set()
    for t, w, name in want:
        if t in done or t not in mem:
            continue
        done.add(t)
        pool = [x for x in mem[t] if x != B and x in S]
        lead = [x for x in leaders.get(t) or [] if x in pool][:WIN_N]
        rest = [x for x in sorted(pool, key=lambda x: -cap(x)) if x not in lead][:WIN_N - len(lead)]
        if lead or rest:
            g = {"theme": t, "why": w, "stocks": [[x, True] for x in lead] + [[x, False] for x in rest]}
            if name:
                g["chain"] = name
            if w == "said":
                q0 = (xsaid.get(t) or [{}])[0]
                g["quote"] = q0.get("text") or ""
                if q0.get("src") == "earnings call":
                    g["src"] = "call"
            if w == "tight":
                g["quote"] = (tight.get(t) or {}).get("text") or ""
            groups.append(g)
    return verdict, groups


def lead_words(m, said, row):
    """the Earnings tab's reading (revenue, EPS, guide vs the estimates) with the bellwether's key sentence; before the tab
    has read the report, its own sentences alone"""
    lead = tuple(m.get("lead") or ("datacenter", "outlook"))
    res = result_line(row)
    if not res:
        return own_words(said, row, lead)
    key = own_words(said, row, lead[:1], 1)
    a = accel_words(row)
    return res + (" (" + a + ")" if a else "") + ("; " + key if key else "")


def quote_move(q, now):
    """(move %, kind, price) the way the Earnings tab reads a quote: pre-market, live, after hours, else the close"""
    st = q.get("marketState") or ""
    reg, prv = q.get("regularMarketPrice"), q.get("regularMarketPreviousClose")
    pre, post = q.get("preMarketPrice"), q.get("postMarketPrice")
    pre_t, post_t, reg_t = q.get("preMarketTime") or 0, q.get("postMarketTime") or 0, q.get("regularMarketTime") or 0
    if st == "PRE" or (st in ("PREPRE", "CLOSED") and pre and pre_t > reg_t and now.hour < 10):
        px, kind, ref = pre, "pre-market", reg
    elif st == "REGULAR":
        px, kind, ref = reg, "live", prv
    elif post and post_t > reg_t:
        px, kind, ref = post, "after hours", reg
    else:
        px, kind, ref = reg, "close", prv
    if not (px and ref):
        return None
    return [round((px / ref - 1) * 100, 2), kind, round(px, 4)]


def assemble(B, m, row, S, said, heard, mv, status, named=None, first=FIRST):
    """the event: its links (theme by theme, each stock with tier, reason and move), and the one-line reasons"""
    res = lead_words(m, said, row) if status == "out" else ""
    bm = mv.get(B)
    head = f"{B} earnings ({when_words(row)})"
    lead = head + (": " + res if res else " are out" if status != "due" else "")
    if bm and status != "due":
        lead += f"; {B} {bm[0]:+.1f}% {bm[1]}"
    links, best, themes = [], {}, {}
    for L in m["links"]:
        qs = [dict(x, topic=m["topics"][t]["label"]) for t in L["topics"] for x in (said.get(t) or [])[:1]][:2]
        hs = [dict(x, topic=m["topics"][t]["label"]) for t in L["topics"] for x in (heard.get(t) or [])[:1]][:2]
        st = []
        for sym, v in L["stocks"].items():
            tier, why = v[0], v[1]
            if sym not in S or tier not in first:              # the 1st impact only (the user, Nov 17 2026)
                continue
            tp = v[2] if len(v) > 2 else L["topics"]           # the stock's own topics, else the theme's
            q1 = [dict(x, topic=m["topics"][t]["label"]) for t in tp for x in (said.get(t) or [])[:1]][:1] if len(v) > 2 else qs
            h1 = [dict(x, topic=m["topics"][t]["label"]) for t in tp for x in (heard.get(t) or [])[:1]][:1] if len(v) > 2 else hs
            e = (m.get("evidence") or {}).get(sym)             # the linked company's own annual report naming the bellwether
            st.append({"sym": sym, "tier": tier, "why": why, "mv": mv.get(sym), "named": (named or {}).get(sym),
                       "said": q1[:1] if len(v) > 2 else None, "level": 2 if tier in ("peer", "theme") else 1,
                       # a 5th entry = the proof is in ANOTHER company's filing (the bellwether's own prospectus naming its
                       # supplier: Anthropic's on AMD, Dec 12 2026), not the stock's own report
                       "ev": dict({"text": e[0], "url": e[1], "form": e[2], "filed": e[3]}, **({"of": e[4]} if len(e) > 4 else {})) if e else None})
            if sym not in best or TIERS.index(tier) < TIERS.index(best[sym][0]):
                best[sym] = (tier, why, {"topics": tp}, q1, h1)
        st.sort(key=lambda x: TIERS.index(x["tier"]))
        if not st:
            continue
        links.append({"theme": L["theme"], "why": L["why"], "topics": [m["topics"][t]["label"] for t in L["topics"]],
                      "said": qs, "heard": hs, "stocks": st, "level": 2 if L.get("auto") else 1})
        if status != "due" and L["theme"] not in themes:
            themes[L["theme"]] = lead + ". " + L["why"] + said_words(m["name"], qs, hs, m["topics"][L["topics"][0]]["label"] if L["topics"] else "it")
    alerts = {}
    if status != "due":
        for sym, (tier, why, L, qs, hs) in best.items():
            nm = (named or {}).get(sym)
            alerts[sym] = f"{lead}. {sym}, {TIER_WORDS[tier]}: {why}" + (
                f" {m['name']} named it in its report: “{short(nm['text'], 260)}” ({nm['src']})" if nm
                else said_words(m["name"], qs, hs, m["topics"][L["topics"][0]]["label"] if L["topics"] else "it"))
    return links, alerts, themes, lead


def said_words(name, qs, hs, label):
    if qs:
        q = qs[0]
        return f" {name} on {q['topic']}: “{short(q['text'], 240)}” ({q['src']})"
    if hs:
        return f" Heard on {hs[0]['topic']}: {hs[0]['text']} ({hs[0]['src']}, a headline)"
    return f" {name}'s release says nothing on {label}."


def yahoo_moves(syms, now, errors):
    try:
        y = E.Y()
        Q = y.quotes([s.replace(".", "-") for s in syms])
    except (Exception, SystemExit) as e:
        errors.append(f"quotes: {e!r}"[:160])
        return {}
    out = {}
    for s in syms:
        q = Q.get(s.replace(".", "-"))
        mv = quote_move(q, now) if q else None
        if mv:
            out[s] = mv
    return out


def own_rows(bw, rows, prev, now, errors, force=()):
    """a row like the Earnings tab's for each bellwether the tab doesn't carry (your Earnings rules leave MSFT and GOOGL out:
    ADR under 3%): the report day and time from Yahoo, the estimates saved before the report (Yahoo moves on after it), then
    the release read with the tab's own reader (revenue, EPS, guidance). Kept in events.json ("own_rows") from 10 days before
    the report to the end of its reaction session. A results filing accepted today sets the day whatever Yahoo's date says"""
    need = [b for b in bw["bellwethers"] if b not in rows or b in force]
    old = {k: v for k, v in ((prev or {}).get("own_rows") or {}).items() if k in need and now.isoformat()[:16] <= window(v)[1]}
    if not need:
        return {}
    out, today, sec = dict(old), now.date().isoformat(), None
    try:
        y = E.Y()
        Q = y.quotes([b.replace(".", "-") for b in need])
    except (Exception, SystemExit) as e:
        errors.append(f"own rows, quotes: {e!r}"[:160])
        return out
    for b in need:
        r = out.get(b)
        if not r and b in force and b in rows:                 # the test: the tab's day and time, none of its reading
            r = out[b] = dict({k: rows[b].get(k) for k in ("sym", "date", "when", "time", "report_at", "nq", "rev_est", "eps_est", "rev_yago")}, own=True)
        if not r:
            ts = (Q.get(b.replace(".", "-")) or {}).get("earningsTimestamp")
            if not ts:
                continue
            t = datetime.datetime.fromtimestamp(ts, NY)
            if not (-1 <= (t.date() - now.date()).days <= 10):
                continue
            w = "bmo" if t.hour < 12 else "amc" if t.hour >= 15 else "dmh"
            r = out[b] = {"sym": b, "own": True, "date": t.date().isoformat(), "when": w, "time": t.strftime("%H:%M"),
                          "report_at": t.date().isoformat() + ("T07:00" if w == "bmo" else "T16:00" if w == "amc" else "T12:00")}
        try:
            if not r.get("est_frozen") and now.isoformat() < r["report_at"]:
                hist, trend = y.summary(b.replace(".", "-"))
                t0 = trend.get("0q") or {}
                r.update(eps_est=t0.get("eps"), eps_yago=t0.get("eps_yago"), rev_est=t0.get("rev"), rev_yago=t0.get("rev_yago"),
                         nq=trend.get("+1q"), fy=trend.get("0y"), est_at=now.isoformat(timespec="minutes"))
            if not r.get("rel_url") and r["date"] >= today or (not r.get("rel_url") and now.isoformat() >= r["report_at"]):
                sec = sec or E.SEC()
                rel = sec.release(b, today if r["date"] > today else r["date"])
                time.sleep(0.2)
                if rel:
                    ft = datetime.datetime.fromisoformat(rel["filed"])
                    if ft.date().isoformat() != r["date"]:                  # out on another day than Yahoo's date
                        w = "bmo" if ft.hour < 12 else "amc" if ft.hour >= 15 else "dmh"
                        r.update(date=ft.date().isoformat(), when=w, report_at=rel["filed"][:16])
                    E.use_release(r, rel)
                    if r.get("rel_eps") is not None:
                        r["eps_act"] = r["rel_eps"]
                    r["rev_surprise"], r["rev_growth"] = E.pct(r.get("rev_act"), r.get("rev_est")), E.pct(r.get("rev_act"), r.get("rev_yago"))
                    try:                                         # the quarter before's own y/y: speeding up or slowing
                        ts = y.revenue_ts(b.replace(".", "-"))
                        ks = sorted(k for k, v in ts.items() if v)
                        if ks and r.get("rev_act") and abs(ts[ks[-1]] / r["rev_act"] - 1) < 0.005:
                            ks = ks[:-1]                          # Yahoo already has the quarter just reported
                        if ks and ts.get((ks[-1][0] - 1, ks[-1][1])):
                            r["rev_prev_growth"] = E.pct(ts[ks[-1]], ts[(ks[-1][0] - 1, ks[-1][1])])
                    except Exception:
                        pass
                    r.pop("headline", None)
        except (Exception, SystemExit) as e:
            errors.append(f"own row {b}: {e!r}"[:160])
    return out


def build(bw, earn, S, prev, now, force=(), themes=None, W=None):
    rows = {r["sym"]: r for r in earn.get("rows", [])}
    pv = {e["id"]: e for e in (prev or {}).get("events", [])}
    errors, events, sec = [], [], None
    W = W or {"themes": {}, "niches": {}, "generic": {}}
    BW = all_bellwethers(bw, S, themes, W)
    leaders = launch_leaders()
    own = own_rows({"bellwethers": BW}, rows, prev, now, errors, force)
    rows.update(own)
    for B, m in BW.items():
        row = rows.get(B)
        if not row or not row.get("report_at"):
            continue
        start, end, react = window(row)
        if not (start <= now.isoformat()[:16] <= end):
            continue
        eid = f"{B}:{row['date']}"
        status = "due" if now.isoformat() < row["report_at"] else "out" if (row.get("reported") or row.get("rel_url")) else "waiting"
        said, heard, docs, filed, named, feed_n, xsaid = {}, {}, [], None, {}, None, {}
        old = pv.get(eid) or {}
        if status != "due":
            if old.get("gv") == GV and len(old.get("docs") or []) >= (2 if not m.get("auto") else 1):
                said, docs, filed, named, xsaid = old.get("said_all") or {}, old["docs"], old.get("filed"), old.get("named") or {}, old.get("themes_said") or {}
            else:
                try:
                    sec = sec or E.SEC()
                    fd = filing_docs(sec, B, row["date"], next_session(row["date"]))
                    if fd and fd["docs"]:
                        said, named = said_for(fd["docs"], m["topics"]), named_for(fd["docs"], m.get("names"), m.get("relevant"))
                        xsaid = themes_said(fd["docs"], W, m.get("home") or ())
                        docs, filed = [{"url": d["url"], "kind": d["kind"]} for d in fd["docs"]], fd["filed"]
                except Exception as e:
                    errors.append(f"sec {B}: {e!r}"[:160])
                    said, docs, filed, named, xsaid = old.get("said_all") or {}, old.get("docs") or [], old.get("filed"), old.get("named") or {}, old.get("themes_said") or {}
            try:
                arts = E.feed([B], datetime.datetime.fromisoformat(row["report_at"]).replace(tzinfo=NY), now).get(B, [])
                heard = heard_for(arts, m["topics"], datetime.datetime.fromisoformat(row["report_at"]).replace(tzinfo=NY).isoformat())
                feed_n = len(arts)
            except Exception as e:
                errors.append(f"news feed {B}: {e!r}"[:160])
                heard = old.get("heard_all") or {}
            if docs and status == "waiting":
                status = "out"
        first = tuple(bw.get("first") or FIRST)
        # the earnings call (radar/calltext.py, on the Earnings tab's row): the themes it speaks about join the report's, what
        # it says is in short supply comes first. Read from the row at every build, never kept from the build before
        call = (row.get("call") or {}) if status == "out" else {}
        cq = lambda q: {"text": q.get("text") or "", "src": "earnings call", "url": call.get("url")}
        tight = {T: cq(q) for T, q in (call.get("tight") or {}).items() if T not in (m.get("home") or [])}
        xall = dict({T: [q] for T, q in tight.items()}, **{T: qs for T, qs in (xsaid or {}).items() if T not in tight})
        for T, qs in (call.get("themes") or {}).items():
            if T not in xall and T not in (m.get("home") or []):
                xall[T] = [cq(q) for q in qs]
        m2, said2 = with_themes(B, m, S, said, xall if status != "due" else {}, W, first)
        linked = sorted({s for L in m2["links"] for s, v in L["stocks"].items() if s in S and v[0] in first})
        if not linked:
            continue
        verdict, wins = winners_of(B, row, S, themes, xall, leaders, tight=tight) if status == "out" else (None, [])
        # what the call names as weak, by product, with its sellers (radar/calltext.py soft_of; the user, Dec 18 2026: Micron's
        # call -> Sandisk): shown on the card whatever the read, a warning
        soft = [q for q in (call.get("soft") or []) if q.get("stocks")]
        mv = yahoo_moves([B] + sorted(set(linked) | {x for g in wins for x, _ in g["stocks"]} | {x for q in soft for x in q["stocks"] if x in S}), now, errors)
        if not mv and old.get("moves"):
            mv = old["moves"]
        links, alerts, themes_, lead = assemble(B, m2, row, S, said2, heard, mv, status, named, first)
        events.append({"id": eid, "gv": GV, "sym": B, "name": m["name"], "kind": "earnings", "date": row["date"], "when": row.get("when"),
                       "when_words": when_words(row), "react_day": react, "status": status, "what": m["what"], "lead": lead,
                       "result": lead_words(m, said, row) if status == "out" else "", "read": row.get("read") if status == "out" else None,
                       "auto": bool(m.get("auto")), "home": m.get("home") or [], "fastest": fastest(m, said) if status == "out" else [],
                       "verdict": verdict, "winners": wins,
                       "call": {k: call.get(k) for k in ("url", "title", "when", "demand", "soft") if call.get(k)} if call.get("url") else None,
                       # the analysts' price targets after the report (radar/targets.py, on the Earnings tab's row; Dec 18 2026)
                       "pt": {k: (row.get("pt") or {}).get(k) for k in ("cuts", "raises", "q")} if status == "out" and row.get("pt") else None,
                       "themes_said": xsaid, "filed": filed, "docs": docs, "said_all": said, "named": named, "heard_all": heard, "feed_n": feed_n, "own_row": bool(row.get("own")),
                       "moves": mv, "moves_at": now.isoformat(timespec="minutes"),
                       "links": links, "alerts": alerts, "themes": themes_})
    return {"built_at": now.isoformat(timespec="seconds"), "tiers": dict(bw.get("tiers") or {}, **TIER_LABELS), "events": events, "own_rows": own,
            "bellwethers": len(BW), "alert_reasons": bool(bw.get("alert_reasons")), "errors": errors[:20]}


# ───────── a past report read again (the test of the reader and of the links) ─────────
def daily(y, sym, d0, d1):
    p1 = int(datetime.datetime.combine(d0, datetime.time(), NY).timestamp())
    p2 = int(datetime.datetime.combine(d1, datetime.time(), NY).timestamp())
    j = y.get(f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym.replace('.', '-'))}?period1={p1}&period2={p2}&interval=1d")
    r = j["chart"]["result"][0]
    q = ((r.get("indicators") or {}).get("quote") or [{}])[0]
    return [(datetime.datetime.fromtimestamp(t, NY).date().isoformat(), o, c) for t, o, c in
            zip(r.get("timestamp") or [], q.get("open") or [], q.get("close") or []) if o and c]


def replay(bw, S, B, day, themes=None, W=None):
    W = W or {"themes": {}, "niches": {}, "generic": {}}
    m = all_bellwethers(bw, S, themes, W)[B]
    errors = []
    sec = E.SEC()
    if day == "prev":                      # the newest results filing more than a week old: the report before this one
        fd = filing_docs(sec, B, "1900-01-01", (datetime.datetime.now(NY).date() - datetime.timedelta(days=7)).isoformat())
    else:
        fd = filing_docs(sec, B, day, next_session(day))
    if not fd:
        return {"built_at": datetime.datetime.now(NY).isoformat(timespec="seconds"), "events": [], "errors": [f"no results filing of {B} on {day}"]}
    filed = datetime.datetime.fromisoformat(fd["filed"])
    amc = filed.hour >= 15
    row = {"date": filed.date().isoformat(), "when": "amc" if amc else "bmo", "report_at": fd["filed"][:16]}
    react = window(row)[2]
    said, named = said_for(fd["docs"], m["topics"]), named_for(fd["docs"], m.get("names"), m.get("relevant"))
    xsaid = themes_said(fd["docs"], W, m.get("home") or ())
    first = tuple(bw.get("first") or FIRST)
    m0, said0 = m, said                                   # the written map and its sentences, before level 2 is added
    m, said = with_themes(B, m0, S, said0, xsaid, W, first)
    linked = sorted({s for L in m["links"] for s, v in L["stocks"].items() if s in S and v[0] in first})
    mv = {}
    try:
        y = E.Y()
        rd = datetime.date.fromisoformat(react)

        def one(s):
            try:
                bars = daily(y, s, rd - datetime.timedelta(days=8), rd + datetime.timedelta(days=1))
                i = next(k for k, b in enumerate(bars) if b[0] == react)
                pc = bars[i - 1][2]
                return s, [round((bars[i][2] / pc - 1) * 100, 2), "that session, close to close", round(bars[i][2], 4), round((bars[i][1] / pc - 1) * 100, 2)]
            except Exception:
                return s, None
        with cf.ThreadPoolExecutor(6) as ex:
            mv = {s: v for s, v in ex.map(one, [B] + linked) if v}
    except (Exception, SystemExit) as e:
        errors.append(f"bars: {e!r}"[:160])
    links, alerts, themes, lead = assemble(B, m, row, S, said, {}, mv, "out", named, first)
    head = next((d["text"][:500] for d in fd["docs"] if d["kind"] == "press release"), "")
    ev = {"id": f"{B}:{row['date']}", "gv": GV, "sym": B, "name": m["name"], "kind": "earnings", "date": row["date"], "when": row["when"],
          "when_words": when_words(row), "react_day": react, "status": "out", "replay": True, "what": m["what"], "lead": lead, "result": lead_words(m, said, row),
          "auto": bool(m.get("auto")), "home": m.get("home") or [], "fastest": fastest(m0, said0), "themes_said": xsaid, "headline": head, "filed": fd["filed"], "docs": [{"url": d["url"], "kind": d["kind"], "chars": len(d["text"]), "sentences": len(sentences(d["text"]))} for d in fd["docs"]],
          "said_all": said, "named": named, "heard_all": {}, "moves": mv, "links": links, "alerts": alerts, "themes": themes}
    return {"built_at": datetime.datetime.now(NY).isoformat(timespec="seconds"), "tiers": dict(bw.get("tiers") or {}, **TIER_LABELS), "events": [ev], "errors": errors}


def main():
    mode = sys.argv[1]
    bw = json.load(open(sys.argv[2]))
    W = load_words(sys.argv[2])
    tp = next((a[9:] for a in sys.argv if a.startswith("--themes=")), None)       # themes.json: every theme's two largest stocks are bellwethers
    TH = json.load(open(tp)) if tp else []
    if mode == "build":
        earn, S = json.load(open(sys.argv[3])), {s["symbol"]: s for s in json.load(open(sys.argv[4]))}
        prev = None
        rest = [a for a in sys.argv[6:] if not a.startswith("--")]
        if rest:
            try:
                prev = json.load(open(rest[0]))
            except Exception:
                prev = None
        force = tuple(a[6:].upper() for a in sys.argv if a.startswith("--own="))     # a test: read this one without the Earnings tab's row
        out = build(bw, earn, S, prev, datetime.datetime.now(NY), force, TH, W)
        json.dump(out, open(sys.argv[5], "w"), separators=(",", ":"))
    else:                                    # replay <map> <stocks> <out> SYM DAY|prev [SYM DAY|prev ...]
        S = {s["symbol"]: s for s in json.load(open(sys.argv[3]))}
        out = {"built_at": datetime.datetime.now(NY).isoformat(timespec="seconds"), "tiers": dict(bw.get("tiers") or {}, **TIER_LABELS), "events": [], "errors": []}
        a = [x for x in sys.argv[5:] if not x.startswith("--")]
        for k in range(0, len(a) - 1, 2):
            try:
                o = replay(bw, S, a[k].upper(), a[k + 1], TH, W)
                out["events"] += o["events"]; out["errors"] += o["errors"]
            except (Exception, SystemExit) as e:
                out["errors"].append(f"{a[k]}: {e!r}"[:200])
        json.dump(out, open(sys.argv[4], "w"), separators=(",", ":"))
    for e in out["events"]:
        print(e["id"], e["status"], "| docs", len(e["docs"]), "| topics said", sorted(e["said_all"]), "| heard", sorted(e["heard_all"]),
              "| linked stocks", len(e["alerts"]) or sum(len(L["stocks"]) for L in e["links"]), "| moves", len(e["moves"]))
    if not out["events"]:
        print("no event now")
    for x in out["errors"]:
        print("error:", x)


if __name__ == "__main__":
    main()
