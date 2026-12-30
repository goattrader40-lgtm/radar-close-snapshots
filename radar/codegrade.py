#!/usr/bin/env python3
"""The code grader for pre-market gappers (no Claude): the news from the SEC, the chart from the averages.

  python3 radar/codegrade.py live <premarket.json> <stocks.json> <earnings.json> <out.json> [--asof=YYYY-MM-DDTHH:MM]

Built Nov 4 2026 with the user, as a second grade next to Claude's for 1-2 weeks (Claude's stays the official one).
Two layers, then one combined grade:

  NEWS  (the user's A / B / C / F definitions, made measurable; filings accepted since the last close at 4 PM ET up
        to the grading time, so nothing after the open counts)
        gap-ups   F  an offering / ATM / shelf takedown (424B, S-1, S-3, F-1, F-3, 8-K 3.02; not when the new shares are
                     sold above the last close: dilution_terms, SHAZ Dec 30 2026), a delisting notice (3.01),
                     a reverse split, going concern
                  A  earnings: beat (or no estimate) + guidance raised or above the street + revenue growth 20%+ or
                     3+ points faster than last quarter; a signed takeover of the company; an FDA approval;
                     a signed contract worth 25%+ of the market cap
                  B  earnings: a modest beat-and-raise, a turnaround (last quarter shrinking, this one growing),
                     growth 15%+ with a beat; positive trial data; a contract worth 5-25%; a US government loan / grant /
                     funding commitment worth 10%+ of the market cap ("Government funding"); otherwise-C earnings whose
                     call says demand is over supply / sold out / a record backlog (radar/calltext.py, Dec 11 2026)
                  C  no filing since the close (sector / macro / analyst / sympathy), mixed earnings, anything the code
                     can't classify, buying a company (the acquirer)
        gap-downs A  guidance cut / withdrawn, a big miss with a weak guide, a failed trial, a CRL, a CEO / CFO out
                     effective immediately
                  B  a modest miss, a guide under the street, shrinking revenue, an offering
                  C  no filing, a good report sold off
  STAGE (the last close; "rising" = higher than 5 sessions ago): 2 uptrend = 21 EMA > 50 EMA > 200 SMA, the 21 and
        the 50 rising; 3 pullback / chop = over the 200, the 50 over it, not 2; 1 basing / turning = over the 200 with the
        50 still under it, or under the 200 without 4; 4 downtrend = under the 200, the 21 under the 50, both falling.
        A NEW ISSUE (under 200 sessions: no 200 SMA; 55+ sessions needed) is read from the 21 and the 50 EMA alone: 2 = the 21
        over the 50, both rising; 3 = the 21 over the 50, not 2; 4 = the 21 under the 50, both falling; 1 = the rest. Its
        gap gets the news grade straight: no reversal step up, no laggard W (Dec 16 2026, FRVO)
  ELIGIBLE (gap-ups at the pre-market price): 30%+ over the 52-week low, ADR 3.5%+, over the 50 EMA, at most 20% under
        the 200 SMA, over the highest close of the last 21 sessions (else it gaps into chop); else "—". No cap over the
        200; extension = the ATR multiple from the 50 SMA: 10x+ flagged "extended", 15x+ at most C. A 5-8% gap one grade lower;
        A+ only in a leading or turning-up group. The reversal is shown as "⤴ reversal" (not the ★ stars, not the
        Trend column's "Turn up").
  NEWS ONLY (the user, Nov 6 2026): every other 5%+ gapper (prepare's gappers.json: the list's rules dropped it) gets
        the same news lookup, no grade, under "news" in the output (with the rule that dropped it); a gap with no filing
        while 3+ of its theme / industry gap 5%+ the same way reads "Sector move: <group>" (graded rows too).
        Earnings reported before the last close (a report the morning before: VCEL Nov 5 2026) are not today's news:
        with no new filing the gap reads "After earnings (<date>)", news C.
  GRADE (gap-ups) stage 2 / 3: A / B news -> A / B; stage 1 / 4 now over the 200 (★ turn-up, shorts caught off guard):
        A news A+, B news A; stage 1 / 4 still under the 200: W (laggard watch) on A / B news or an earnings report, else
        "—"; C and F as they are. Gap-downs: the news grade, B -> A when a stage-2 stock gaps under its 50 and 200.
"""
import datetime, html, json, os, re, sys, time, urllib.parse, urllib.request, zoneinfo
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

NY = zoneinfo.ZoneInfo("America/New_York")
SEC_UA = (os.environ.get("SEC_UA") or "").strip() or "radar-close-snapshots research"
OFFER_FORMS = ("424B1", "424B2", "424B3", "424B4", "424B5", "424B7", "S-1", "S-3", "F-1", "F-3", "S-1MEF", "S-3MEF")


# ───────── SEC ─────────
_last = [0.0]


def sec_get(url, raw=False):
    """the SEC asks for at most 10 requests a second and a contact in the User-Agent"""
    wait = 0.12 - (time.time() - _last[0])
    if wait > 0:
        time.sleep(wait)
    for k in range(3):
        try:
            _last[0] = time.time()
            rq = urllib.request.Request(url, headers={"User-Agent": SEC_UA, "Accept": "application/json, text/html, */*"})
            with urllib.request.urlopen(rq, timeout=30) as r:
                b = r.read()
            return b if raw else json.loads(b)
        except Exception:
            if k == 2:
                raise
            time.sleep(1.5 * (k + 1))


_cik = {}


def cik_of(sym):
    if not _cik:
        t = sec_get("https://www.sec.gov/files/company_tickers.json")
        _cik.update({v["ticker"].upper(): int(v["cik_str"]) for v in t.values()})
    s = sym.upper()
    return _cik.get(s) or _cik.get(s.replace(".", "-")) or _cik.get(s.replace("-", "."))


_subs = {}
FILINGS_SINCE = "9999"      # the live grader never needs older pages; the backtest sets its first date
ROUTINE = {"5.07", "5.03", "5.08", "9.01", "3.03"}   # votes, bylaws, exhibits only: no news in them


def worth_reading(f):
    if f["form"] == "6-K":
        return True
    items = {x.strip() for x in (f.get("items") or "").split(",") if x.strip()}
    return f["form"] in ("8-K", "8-K/A") and bool(items - ROUTINE)


def filings(sym, t_from, t_to):
    """the company's filings accepted in (t_from, t_to] (aware datetimes): [{form, items, at, base, primary}]"""
    c = cik_of(sym)
    if not c:
        return None
    if c not in _subs:
        sub = sec_get(f"https://data.sec.gov/submissions/CIK{c:010d}.json")
        rows = []

        def add(f):
            for i, form in enumerate(f["form"]):
                rows.append({"form": form, "items": f.get("items", [""] * len(f["form"]))[i] or "",
                             "at": f["acceptanceDateTime"][i], "acc": f["accessionNumber"][i], "primary": f["primaryDocument"][i]})
        add(sub["filings"]["recent"])
        for extra in sub["filings"].get("files", []):          # older pages, only as far back as the backtest needs
            if extra.get("filingTo", "9999") >= FILINGS_SINCE:
                try:
                    add(sec_get("https://data.sec.gov/submissions/" + extra["name"]))
                except Exception:
                    pass
        _subs[c] = rows
    out = []
    for f in _subs[c]:
        try:
            at = datetime.datetime.fromisoformat(f["at"].replace("Z", "+00:00")).astimezone(NY)
        except ValueError:
            continue
        if t_from < at <= t_to:
            out.append(dict(f, at=at, base=f"https://www.sec.gov/Archives/edgar/data/{c}/{f['acc'].replace('-', '')}/"))
    return sorted(out, key=lambda f: f["at"])


def tidy(t):
    """a release's text without the SEC exhibit header ("EX-99.1 2 lrcx_ex991.htm EX-99.1 Document FOR IMMEDIATE
    RELEASE"), so a reason starts with its words"""
    t = re.sub(r"\bEX-\d+(?:\.\d+)?\s+\d+\s+\S+\.(?:htm|html|txt)\b\s*", " ", t[:1500], flags=re.I)
    t = re.sub(r"\b(?:EX-\d+(?:\.\d+)?\s+Document|EXHIBIT\s+\d+(?:\.\d+)?|FOR IMMEDIATE RELEASE)\b:?\s*", " ", t, flags=re.I)
    t = re.sub(r"^(?:\s*EX-\d+(?:\.\d+)?\b)+", " ", t, flags=re.I)      # "EX-99.1 EX-99.1 Vaxcyte Announces ..." (PCVX Dec 1 2026)
    return re.sub(r"\s+", " ", t).strip()


def clean(raw):
    txt = re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(script|style).*?</\1>", " ", raw))
    return re.sub(r"\s+", " ", html.unescape(txt)).strip()


def release_text(f):
    """an 8-K / 6-K's press release (exhibit 99), else its main document: (url, text)"""
    try:
        docs = [d["name"] for d in sec_get(f["base"] + "index.json")["directory"]["item"]]
    except Exception:
        docs = [f["primary"]]
    htm = [d for d in docs if d.lower().endswith((".htm", ".html", ".txt")) and "index" not in d.lower()]
    ex = [d for d in htm if re.search(r"ex[-_]?99|exh?99|exhibit[-_]?99|991|press", d, re.I)]
    pick = (ex or [f["primary"]] or htm)[0]
    try:
        return f["base"] + pick, clean(sec_get(f["base"] + pick, raw=True).decode("utf-8", "replace"))[:60000]
    except Exception:
        return f["base"] + pick, ""


_ok = {}


def offer_kind(f):
    """a prospectus / registration: 'equity' (shares, ATM, convertible = dilution), 'debt' (notes), or 'shelf' (S-3 / F-3
    with no takedown); HCA Nov 4 2026: a 424B5 for senior notes is not dilution"""
    if f["acc"] in _ok:
        return _ok[f["acc"]]
    try:
        t = clean(sec_get(f["base"] + f["primary"], raw=True)[:60000].decode("utf-8", "replace"))[:8000].lower()
    except Exception:
        t = ""
    if re.search(r"convertible|common stock|ordinary shares|american depositary|pre-funded warrants|at[- ]the[- ]market|units consisting", t[:5000]):
        k = "equity"
    elif re.search(r"\bnotes? due\b|senior notes|debentures|% notes|bonds due", t[:5000]):
        k = "debt"
    else:
        k = "equity"
    if f["form"] in ("S-3", "F-3") and k == "equity" and not re.search(r"at[- ]the[- ]market|sales agreement|underwrit", t):
        k = "shelf"
    _ok[f["acc"]] = k
    return k


def offer_doc(f):
    """the main document of an offering's filing, whole (the 8-K's item 1.01 / 3.02 text, a prospectus): the count, the price"""
    if f["acc"] not in _od:
        try:
            _od[f["acc"]] = clean(sec_get(f["base"] + f["primary"], raw=True)[:600000].decode("utf-8", "replace"))[:60000]
        except Exception:
            _od[f["acc"]] = ""
    return _od[f["acc"]]


_od = {}


# ───────── the news ─────────
MONEY = r"\$\s?(\d[\d,]*(?:\.\d+)?)\s*(million|billion|thousand|[mbk])\b"
UNIT = {"million": 1e6, "billion": 1e9, "thousand": 1e3, "m": 1e6, "b": 1e9, "k": 1e3}


def money_max(s):
    best = 0.0
    for m in re.finditer(MONEY, s, re.I):
        try:
            best = max(best, float(m.group(1).replace(",", "")) * UNIT[m.group(2).lower()])
        except ValueError:
            pass
    return best


def money_first(s):
    """the first dollar amount in a text: a release's own figure is in its title (HUT Dec 1 2026: "Hut 8 Signs 18-Year,
    $7.2 Billion Lease ..."; the biggest one there, $35.4 billion, is all of its leases together)"""
    for m in re.finditer(MONEY, s, re.I):
        try:
            return float(m.group(1).replace(",", "")) * UNIT[m.group(2).lower()]
        except ValueError:
            pass
    return 0.0


# a court paper filed as an exhibit (a settlement notice, a stipulation, a complaint) is no release: never the row's text
# (HUT Dec 1 2026: an 8-K 8.01 with "IN THE UNITED STATES DISTRICT COURT ... NOTICE OF PENDENCY AND PROPOSED SETTLEMENT OF
# STOCKHOLDER DERIVATIVE MATTERS" came before the lease's release and filled the News text)
LEGAL = re.compile(r"\bIN THE (?:UNITED STATES|U\.S\.) (?:DISTRICT|BANKRUPTCY) COURT\b|\bCOURT OF CHANCERY\b|\bNOTICE OF PENDENCY\b|"
                   r"\bSTIPULATION (?:AND AGREEMENT )?OF SETTLEMENT\b|\bPlaintiffs?,? v\.", re.I)
CONTRACT = r"\b(?:contract|award(?:ed)?|orders?|agreement|lease|partnership|collaboration)\b"
# an amount that is no customer contract: money borrowed, raised, returned, paid for a company or in a settlement (an
# 8-K 1.01 "Credit Agreement ... $500 million" is an agreement with a dollar figure too): never an A / B by its size
NOT_SALE = re.compile(r"credit (?:agreement|facility)|term loan|revolving|\bloan\b|financing|\bnotes\b|debentures|offering|private placement|"
                      r"repurchase|buyback|dividend|settlement|litigation|(?:securities|stock|share|asset) purchase|to acquire|"
                      r"acquisition|merger|buyout|\binvest(?:s|ed|ing|ment)?\b|capital raise|tender offer", re.I)
# "up to $500 million", "potential value of ...": the size isn't signed yet, so B at most
NOT_FIRM = re.compile(r"up to|as much as|potential|could (?:reach|total|be worth)|maximum|option(?:s|al)?\b|ceiling|\bIDIQ\b", re.I)


# named, not graded (the user, Dec 1 2026: "buybacks, settlements should be some kind of grading or investment, u can run to
# see how it holds"; then "im accepting your recommendation"): the study (scanner/probe_newskinds.py, 9,329 gaps of 5%+, Jun
# 2025 - Nov 2026) found no lasting edge and too few cases (buyback gap-ups: 34, 62% closed over the open vs 46% for all,
# -0.7% after 20 sessions; a buyback of 5%+ of the market cap no better; settlements 5 cases, investments 17, mixed), so
# each is its own label at news C, and the log collects the cases
BUYBACK = re.compile(r"\b(?:buyback|(?:share|stock) repurchase|repurchase (?:program|authorization|plan)|to repurchase (?:up to )?\$)", re.I)
SETTLED = re.compile(r"\bsettle(?:s|d|ment)?\b.{0,90}\b(?:litigation|lawsuits?|claims?|disputes?|investigations?|patent|class action|DOJ|SEC|FTC|charges)\b|"
                     r"\b(?:litigation|lawsuits?|claims?|disputes?|investigations?|class action|charges|patent|DOJ|SEC|FTC)\b.{0,70}\bsettle(?:s|d|ment)?\b", re.I)
INVESTED = re.compile(r"\b(?:strategic|equity|minority|growth)(?: equity| growth)? investment (?:from|by|led by)\b|\binvestment from\b|"
                      r"\b(?:receives?|secures?|closes?) .{0,50}\binvestment\b", re.I)


# Money from the US government: a loan, a loan guarantee, a grant or a funding commitment with a dollar figure (the user,
# Dec 16 2026, FRVO: "Fervo Energy Secures $4.8 Billion Conditional Commitment from the U.S. Department of Energy to Fund 1 GW
# Expansion at Cape Station", an 8-K 7.01 at 9:01 AM, +9% pre-market, closed +22.6%; the code read "Filing, not classified",
# news C: "not in a read through and not in graders list either"). Its own kind, "Government funding": B when the amount
# is 10%+ of the market cap, else C; never A (money lent or granted, not revenue; mostly conditional), and C when it is
# only an application, a letter of interest or non-binding. A government CONTRACT (an order, a task order, a purchase)
# stays "Contract / agreement": that is revenue. Money the government INVESTS for a stake stays "Investment in the company"
GOV_BODY = re.compile(r"\bDepartment of (?:Energy|Defense|War|Commerce|Transportation|the Interior|Agriculture|Health)\b|Loan Programs Office|"
                      r"Energy Dominance Financing|CHIPS (?:and Science )?Act|CHIPS Program Office|Export-Import Bank|Development Finance Corporation|"
                      r"Defense Production Act|\b(?:U\.?S\.?|federal) government\b|\bfederal (?:funding|grant|loan)\b|"
                      r"(?-i:\b(?:DOE|DoD|DOD|DoW|DARPA|BARDA|ARPA-[EH]|EXIM|NIH|NASA)\b)", re.I)
GOV_MONEY = re.compile(r"\b(?:conditional commitment|loan guarantees?|loans?|grants?|funding|financing|to fund|direct funding|incentives?|cost[- ]share)\b", re.I)
GOV_SALE = re.compile(r"\b(?:contracts?|(?:task|delivery|purchase|production) orders?|orders?|procure\w*|IDIQ|to (?:supply|deliver|provide)|"
                      r"private placement|offering|equity (?:stake|investment)|invests?\b)", re.I)
GOV_SOFT = re.compile(r"\b(?:appl(?:y|ies|ied|ication)|letter of (?:interest|intent)|non-?binding|invited to|seeks?|seeking|eligible for|propos\w+)\b", re.I)
GOV_SHARE = 0.10            # B from 10% of the market cap


def gov_funding(own, mcap):
    """the first words of a release (its title) -> (grade, the amount, its share of the market cap, a note) for a US
    government loan / grant / funding commitment with a dollar figure, or None"""
    head = own[:300]
    if not (GOV_BODY.search(head) and GOV_MONEY.search(head)) or GOV_SALE.search(head):
        return None
    v = money_first(head)
    if not v:
        return None
    share = v / (mcap * 1e9) if mcap else 0
    if GOV_SOFT.search(head):
        return "C", v, share, "not a commitment yet (an application / a letter of interest / non-binding)"
    return ("B" if share >= GOV_SHARE else "C"), v, share, ("conditional " if re.search(r"conditional", head, re.I) else "") + "government loan / grant, not revenue"


def named_news(own, mcap):
    """a buyback, a settlement or money invested in the company in a release's first words -> (label, the amount note)"""
    lab = "Buyback" if BUYBACK.search(own[:300]) else "Settlement" if SETTLED.search(own[:300]) else "Investment in the company" if INVESTED.search(own[:300]) else None
    if not lab:
        return None, ""
    v = money_first(own[:300])
    return lab, (f" (${v / 1e6:,.0f}M = {v / (mcap * 1e9) * 100:.0f}% of the market cap)" if v and mcap else "")


def contract_read(own, mcap):
    """a release's own words (title first) -> (grade, the amount, its share of the market cap, a note): the first dollar
    figure, the title's; no A / B when the words around it are financing, a purchase or a settlement; B at most when the
    size is "up to" / potential"""
    m = next((m for m in re.finditer(MONEY, own, re.I)), None)
    if not m:
        return "C", 0.0, 0.0, ""
    v = money_first(own)
    share = v / (mcap * 1e9) if mcap else 0
    a = max(own.rfind("; ", 0, m.start()), own.rfind(". ", 0, m.start()))       # the clause that holds the amount ("Wins $200
    b = min([x for x in (own.find("; ", m.end()), own.find(". ", m.end())) if x >= 0] or [len(own)])   # Million Contract; Board
    near = own[max(a + 1, m.start() - 160):min(b, m.end() + 120)]                # Authorizes Share Repurchase": a contract)
    if NOT_SALE.search(near):
        return "C", v, share, "an amount, but not a customer contract (financing, a purchase or a settlement)"
    g = "A" if share >= 0.25 else "B" if share >= 0.05 else "C"
    if g == "A" and NOT_FIRM.search(own[max(0, m.start() - 40):m.start()]):
        return "B", v, share, '"up to" / potential value: B at most'
    return g, v, share, ""


def earnings_news(e, direction):
    """the Earnings tab's numbers (or the same fields worked out for the backtest) -> (grade, catalyst, reason, inflection, score)"""
    rs, gr, pg = e.get("rev_surprise"), e.get("rev_growth"), e.get("rev_prev_growth")
    g = e.get("guide") or {}
    d, vs = g.get("dir"), g.get("vs_street")
    prod = g.get("kind") == "product"                 # one product's guide (URGN: JELMYTO) counts as weak / modest only
    if prod:
        vs = None
    acc = gr - pg if gr is not None and pg is not None else None
    raised = (d == "raised" and not prod) or (vs is not None and vs >= 1)
    weak_guide = d == "lowered" or (vs is not None and vs <= -1)
    turn = pg is not None and gr is not None and pg < 0 <= gr
    bits = []
    if rs is not None:
        bits.append(f"revenue {'beat' if rs > 0 else 'miss'} {rs:+.1f}%")
    if gr is not None:
        bits.append(f"revenue {gr:+.0f}% y/y" + (f" (last q {pg:+.0f}%: {'faster' if acc >= 1 else 'slower' if acc <= -1 else 'same'})" if acc is not None else ""))
    if d and d not in ("none", "given"):
        bits.append(f"guidance {d}" + (f" ({g.get('product')} only)" if g.get("kind") == "product" else ""))
    if vs is not None:
        bits.append(f"guide {vs:+.1f}% vs street")
    # the earnings call's demand (radar/calltext.py; the user, Dec 11 2026: "and we get to our code grade for gap up and downs
    # in premarket"): management saying demand is over supply / sold out / a record backlog lifts a gap-up's C to B unless
    # the guide is weak; two or more weak-demand statements lift a gap-down's C to B. Never an A by the call alone
    cd = (e.get("call") or {}).get("demand") or {}
    from earnings import call_side                       # strong with a weak statement beside it = mixed (Dec 18 2026)
    cs = call_side(cd)
    call_up, call_dn = cs == "strong", cs == "weak"
    if call_up or call_dn:
        bits.append(f"call: {cd.get('what')}")
    elif cs == "mixed" and cd.get("strong") and cd.get("weak"):     # both kinds in one call (Micron, Dec 17 2026): said, no step
        bits.append(f"call mixed: {cd.get('what')}, but {cd.get('weak_what') or 'weak demand'} too")
    pt = e.get("pt") or {}                               # the analysts' targets after the report (radar/targets.py): said, no step
    if (pt.get("cuts") or 0) >= 3 and not pt.get("raises"):
        bits.append(f"analysts: {pt['cuts']} target cuts, no raise")
    infl, sc = "None", 0
    if acc is not None and acc >= 3:
        infl, sc = "Acceleration", min(10, 4 + int(acc // 3) + (2 if raised else 0))
    elif turn:
        infl, sc = "Turnaround", 5 + (2 if raised else 0)
    elif (acc is not None and (acc <= -10 or (acc <= -5 and gr < 15))) or (d == "lowered" and not prod):
        infl, sc = "Deterioration", 5 + (2 if d == "lowered" else 0)
    if direction == "up":
        if weak_guide:
            gd = "C"
        elif raised and (rs is None or rs > 0) and ((gr is not None and gr >= 20) or (acc is not None and acc >= 3)):
            gd = "A"
        elif raised or turn or (gr is not None and gr >= 15 and (rs is None or rs >= 0)) or (rs is not None and rs >= 2 and (gr or 0) >= 0):
            gd = "B"
        elif call_up:
            gd = "B"
        else:
            gd = "C"
    else:
        if (d == "lowered" and not prod) or (rs is not None and rs <= -2 and weak_guide):
            gd = "A"
        elif (rs is not None and rs < 0) or weak_guide or (gr is not None and gr < 0):
            gd = "B"
        elif call_dn:
            gd = "B"
        else:
            gd = "C"
    cat = "Earnings" + (" beat" if rs and rs > 0 else " miss" if rs and rs < 0 else "") + (" + raise" if raised else
                                                                                         " + product guide cut" if d == "lowered" and prod else " + guide cut" if d == "lowered" else "")
    return gd, cat, "; ".join(bits) or "earnings release (numbers not read)", infl, sc


LEADER_IN = (r"\b(?:appoint\w*|reinstat\w*|nam(?:ed|es|ing)|elect(?:s|ed)?|promot\w*|re-?hire[sd]?|return(?:s|ing)?)\b.{0,80}"
             r"(?:\bchief executive\b|\bCEO\b|(?<!vice )\bpresident\b)|"
             r"(?:\bchief executive\b|\bCEO\b).{0,40}\b(?:appoint\w*|reinstat\w*|named|elected|returns?|returning)\b")


# ───────── how much dilution, and at what price (the user, Dec 30 2026, SHAZ) ─────────
# SHAZ +11.8% pre-market: a $920M GPU contract (79% of its market cap) and a $330M share sale came out together at 7:00 AM; the
# 8-K's item 3.02 made the row "F by rule: dilution: 8-K" and nothing else was read or shown ("it had a news but our
# platform doesnt show"). Agreed ("Agree with your proposal do it go live...but it should show how much its doing dilution"):
#   1 a dilution row also names the stock's other news of today ("also");
#   2 new shares sold ABOVE the last close are no F: the other news is graded, the dilution stays as a warning (SHAZ: units at
#     $38.14, 25% over the $30.51 close). At or under the close, or no sale price found: F as before. A convertible's conversion
#     price, a warrant's exercise price and an exchange-listed quote are not a sale price;
#   3 the row says how much: the new shares, the price vs the last close, the money, the % more shares ("dil").
SALE_ABOVE = "Share sale above the close"
OFFER_HEAD = (r"pricing of (?:its |an? |the )?(?:upsized )?(?:\$[\d.,]+ ?(?:million|billion|[mb])\b )?(?:upsized )?(?:underwritten |public |registered direct |private )?(?:offering|placement)|"
              r"at[- ]the[- ]market (?:equity )?(?:offering|program)|convertible (?:senior )?notes offering")
_USD = r"(?:US|U\.S\. ?)?\$ ?(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)(?![\d,]*\d| ?(?:million|billion|[mb]\b))"
_SEC = r"(?:shares?|units?|ADSs?|American depositary shares?|ordinary shares?|common stock)"
SALE_PX = re.compile(r"(?:(?:purchase|offering|issue|issuance|subscription|sale|selling) price|price to the public|at a price|price of|priced at|sold at|\bunits? at|\bshares? at)"
                     r"[^$;]{0,60}?" + _USD + r"\s*(?:per|for each|a|/)\s*(?:\w+[- ]){0,5}?" + _SEC, re.I)
NOT_PX = re.compile(r"exercis|conver[st]|strike|\bpar\b|nominal|redempt|redeem|clos(?:e|ing)\b|last reported|trading price|market price|average price|VWAP|"
                    r"threshold|liquidation|repurchase|\bfloor\b|\bcap price|dividend|merger consideration|in cash", re.I)
WARRANT_PX = re.compile(r"(?:exercise price|exercisable)[^$;]{0,60}?" + _USD, re.I)
NEW_SHARES = re.compile(r"(?<![\d,.$])(?<!\$ )(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)? million)\s+(?:\w+[-, ]+){0,7}?" + _SEC + r"\b", re.I)
NOT_NEW = re.compile(r"outstanding|held by|owned|authorized|beneficial|resale|selling (?:stock|share|security)", re.I)
RESALE = re.compile(r"selling (?:stock|share|security ?)holders?|resale (?:from time to time|by)|will not receive any (?:of the )?proceeds", re.I)
RAISED = re.compile(r"(?:gross proceeds|aggregate (?:purchase|offering) price|aggregate gross)[^$;]{0,80}(?:US)?" + r"(\$\s?[\d,]+(?:\.\d+)?(?: ?(?:million|billion)\b)?)", re.I)


def _num(x):
    x = x.lower().replace(",", "").replace("$", "").strip()
    for u, k in (("million", 1e6), ("billion", 1e9)):
        if x.endswith(u):
            return float(x[:-len(u)]) * k
    return float(x)


def is_resale(f, t):
    """a prospectus under which holders sell shares they already have: no new shares, no money to the company (FA Nov 12, SHAZ
    Dec 21 2026); an 8-K 3.02 is always the company's own issue"""
    return f["form"].startswith(("424B", "S-", "F-")) and (f["form"] == "424B7" or bool(RESALE.search(t[:20000]))) and \
        not re.search(r"\bwe are (?:offering|selling) (?!stock|share)|(?:offered|sold|sale) by us\b", t[:20000], re.I)


def dilution_terms(docs, close=None, mcap=None, resale=False):
    """the offering's own papers -> {shares, price, raised, warrant, vs_close (%), more_shares (%), above, resale, text}. price
    = the lowest sale price per share / unit found (pre-funded ones cost the same less a cent); above = every sale price is over the
    last close; None where the papers don't say"""
    t = " ".join(docs)
    lo, hi = (0.05 * close, 5 * close) if close else (0.05, 1e5)
    px = [_num(m.group(1)) for m in SALE_PX.finditer(t) if not NOT_PX.search(t[max(0, m.start() - 45):m.start(1)])]
    px = [x for x in px if lo <= x <= hi]
    price = min(px) if px else None
    m = RAISED.search(t)
    raised = _num(m.group(1)) if m else None
    if raised is not None and raised < 1e5:
        raised = None
    cnt = [_num(m.group(1)) for m in NEW_SHARES.finditer(t) if not NOT_NEW.search(t[max(0, m.start() - 60):m.end() + 40])]
    cnt = [x for x in cnt if x >= 1e4]
    shares = None
    if price and raised:                                # the count that fits the price and the money, else worked out of them
        shares = next((x for x in cnt if abs(x * price / raised - 1) < 0.08), None) or raised / price
    elif cnt:
        shares = cnt[0]
    if raised is None and price and shares:
        raised = shares * price
    if raised is None and not shares:                   # a title only: "... US$330 Million ..."
        raised = money_first(t[:400]) or None
    # a warrant's price, not a stock option's ("options ... at a weighted-average exercise price of $7.37": LFST Nov 9 2026)
    w = [_num(m.group(1)) for m in WARRANT_PX.finditer(t) if (lambda c: re.search(r"warrant", c, re.I) and not re.search(r"\boptions?\b|weighted|incentive", c, re.I))(t[max(0, m.start() - 160):m.end() + 30])]
    w = next((x for x in w if lo <= x <= hi * 4), None)
    had = mcap * 1e9 / close if mcap and close else None
    more = 100 * shares / had if shares and had else None
    if more is not None and more > 1000:                # a misread count: say nothing rather than a wrong size
        shares = more = None
    if raised is not None and not price and mcap and raised > 0.6 * mcap * 1e9:
        raised = None                                   # not this sale's money (GME Dec 11 2026: "$15.13B", over its market cap)
    vs = 100 * (price / close - 1) if price and close else None
    same = vs is not None and abs(vs) < 0.5             # the quoted close itself (a fee table, "an assumed price of"): not over it
    big = lambda v: f"${v / 1e9:.2f}B" if v >= 1e9 else f"${v / 1e6:,.0f}M" if v >= 1e6 else f"${v:,.0f}"
    cn = lambda v: f"{v / 1e6:.2f}M" if v >= 1e6 else f"{v / 1e3:,.0f}K"
    bits = []
    if shares or price:
        bits.append(((cn(shares) + (" shares holders may resell, no new shares" if resale else " new shares")) if shares else "new shares") +
                    ("" if resale or not price else f" at about the ${close:,.2f} close" if same else f" at ${price:,.2f}") + (f" ({abs(vs):.0f}% {'above' if vs > 0 else 'below'} the ${close:,.2f} close)" if vs is not None and not same and not resale else ""))
    elif resale:
        bits.append("shares holders may resell, no new shares")
    if raised and not resale:
        bits.append(big(raised) + ("" if more is not None or not mcap else f" = {raised / (mcap * 1e9) * 100:.0f}% of the market cap"))
    if more is not None:
        bits.append(f"about {more:.0f}% {'of the shares' if resale else 'more shares'}" if more >= 1 else "under 1% more shares")
    if w and not resale:
        bits.append(f"plus warrants at ${w:,.2f}")
    if not price and not resale:
        bits.append("sale price not found in the filing")
    return {"shares": round(shares) if shares else None, "price": price, "raised": round(raised) if raised else None, "warrant": w,
            "vs_close": round(vs, 1) if vs is not None else None, "more_shares": round(more, 1) if more is not None else None,
            "above": bool(price and close and not same and not resale and price > close), "resale": resale, "text": " · ".join(bits)}


def dil_short(d):
    """the size in a few words, for the front of a reason: alerts cut a long one"""
    return f"⚠ dilution, about {d['more_shares']:.0f}% more shares" if not d.get("resale") and d.get("more_shares") and d["more_shares"] >= 1 else "⚠ dilution"


def full_reason(nw):
    """the reason with the dilution's size and the other news, for places with one line of text (the alerts)"""
    d, a = nw.get("dil"), nw.get("also")
    return nw["reason"] + (f" ({d['text']})" if d else "") + (f"; also: {a['title']}" if a else "")


def classify(fs, texts, direction, mcap, e=None, close=None, odocs=None, no_dil=False):
    """filings in the window + their release texts -> {news, catalyst, reason, flags, sources, inflection, inflection_score}, on
    a dilution also "dil" (its size and price) and "also" (the other news); close = the last close, odocs = {acc: the offering's
    main document}; no_dil: the other news alone (the offering's own filings are already taken out)"""
    out = dict(news="C", catalyst="No company news", reason="No SEC filing or company release since the last close",
               flags="", sources=[], inflection="None", inflection_score=0)
    if fs is None:
        out.update(reason="Not found at the SEC (no CIK): grade by hand", catalyst="Not at the SEC")
        return out
    items = lambda f: f.get("items") or ""
    flags = []
    offer = [f for f in fs if (f["form"] in OFFER_FORMS and offer_kind(f) == "equity") or (f["form"] in ("8-K", "6-K") and "3.02" in items(f))]
    shelf = [f for f in fs if f["form"] in OFFER_FORMS and offer_kind(f) == "shelf"]
    deli = [f for f in fs if f["form"] == "8-K" and "3.01" in items(f)]
    erel = [f for f in fs if (f["form"] == "8-K" and "2.02" in items(f)) or (f["form"] == "6-K" and re.search(r"results|earnings|quarter", texts.get(f["acc"], ("", ""))[1][:600], re.I))]
    alltxt = " ".join(t[1][:4000] for t in texts.values())
    read = [t for t in texts.values() if not LEGAL.search(tidy(t[1])[:700])]   # the releases: not a court paper
    head = " ".join(t[1][:700] for t in read)
    lead = " ".join(tidy(t[1])[:700] for t in read) or " ".join(tidy(t[1])[:700] for t in texts.values())   # the same, for the reason shown (no exhibit header)
    srcs = [texts[f["acc"]][0] for f in fs if f["acc"] in texts and texts[f["acc"]][0]] or [f["base"] for f in fs][:3]
    out["sources"] = srcs[:3]
    dil = None
    if not no_dil and (offer or re.search(OFFER_HEAD, head, re.I)):
        flags.append("dilution: " + ", ".join(sorted({f["form"] for f in offer})) if offer else "dilution: an offering in the release")
        by_head = [f for f in fs if f not in offer and re.search(OFFER_HEAD, texts.get(f["acc"], ("", ""))[1][:700], re.I)]
        own = [f["acc"] for f in offer + by_head]
        docs = lambda a: [x for x in (texts.get(a, ("", ""))[1], (odocs or {}).get(a, "")) if x]
        held = [f["acc"] for f in offer if is_resale(f, " ".join(docs(f["acc"])))]      # holders reselling: named as such, unless a new issue is there too
        new = [a for a in own if a not in held]
        dil = dilution_terms([x for a in (new or own) for x in docs(a)] or [head], close, mcap, resale=bool(own) and not new)
        # each offering has to be sold over the close: one without a price keeps the F
        each = [dilution_terms(docs(a), close, mcap)["above"] for a in new]
        dil["above"] = bool(each) and not held and all(each) and dil["above"]
        out["dil"] = dil
    if re.search(r"reverse (?:stock )?split", head, re.I):
        flags.append("reverse split")
    if re.search(r"substantial doubt|going concern", alltxt, re.I):
        flags.append("going concern")
    if deli:
        flags.append("delisting notice (8-K 3.01)")
    debt = [f for f in fs if f["form"] in OFFER_FORMS and offer_kind(f) == "debt"]
    note = ([f"debt offering ({', '.join(sorted({f['form'] for f in debt}))}: not dilution)"] if debt else []) + \
           ([f"new shelf registration ({', '.join(sorted({f['form'] for f in shelf}))}): possible future dilution"] if shelf else [])
    out["flags"] = "; ".join(flags + note)
    if dil and direction == "up":
        # the other news: the offering's own filings out (an 8-K that also carries the results, 2.02, stays, for the results)
        ofs = [dict(f, items=",".join(x for x in items(f).split(",") if x.strip() != "3.02")) if "2.02" in items(f) else f
               for f in fs if f["acc"] not in own or "2.02" in items(f)]
        oth = classify(ofs, {f["acc"]: texts[f["acc"]] for f in ofs if f["acc"] in texts}, direction, mcap, e, no_dil=True)
        real = oth["catalyst"] not in NO_NEWS
        if len(flags) == 1 and dil["above"]:
            if real:
                out.update({k: oth[k] for k in ("news", "catalyst", "inflection", "inflection_score")}, reason=f"{dil_short(dil)}. {oth['reason']}")
                out["sources"] = (oth["sources"] + [u for u in srcs if u not in oth["sources"]])[:3]
            else:
                out.update(news="C", catalyst=SALE_ABOVE, reason=f"New shares sold over the last close, no other news found: {lead[:160]}")
            out["flags"] = "; ".join(x for x in (out["flags"], "the new shares are sold above the last close: a warning, not an F") if x)
            return out
        if real:
            out["also"] = {"kind": oth["catalyst"], "title": oth["reason"][:220], "source": "SEC", "at": "", "url": (oth["sources"] or [""])[0]}
    if flags and direction == "up":
        out.update(news="F", catalyst="Dilution / warning", reason="F by rule: " + out["flags"])
        return out
    # earnings
    if erel or e:
        gd, cat, why, infl, sc = earnings_news(e or {}, direction)
        out.update(news=gd, catalyst=cat, reason=why, inflection=infl, inflection_score=sc)
        if direction == "down" and flags:
            out["news"] = "A" if gd == "A" else "B"
        return out
    # takeover, FDA, trials, contracts, executives (the release headline and the 8-K items)
    if re.search(r"\bto be acquired by\b.{0,160}(?:\$\s?\d|per share|in cash|all-cash)", head, re.I) and not re.search(r"\b(?:talks|report(?:s|edly)?|rumou?r|explor|consider|approach|proposal|offer(?:s|ed)? to)\b", head[:300], re.I):
        out.update(news="A" if direction == "up" else "C", catalyst="Signed takeover", reason="A signed agreement to be acquired: " + lead[:160])
    elif re.search(r"(?:definitive|merger) agreement", head, re.I) and re.search(r"to be acquired by|will acquire all|acquired by .{0,60}for \$|per share in cash|"
                                                                                r"take(?:s)? .{0,20}private|all-cash transaction", head, re.I) and not re.search(r"\bto acquire\b|\bacquisition of\b", head[:200], re.I):
        out.update(news="A" if direction == "up" else "C", catalyst="Signed takeover", reason="A signed agreement to be acquired (8-K / release)")
    elif re.search(r"\b(?:to acquire|acquisition of|agreed to acquire|will acquire)\b", head, re.I):
        out.update(news="C" if direction == "up" else "B", catalyst="Buying a company", reason="The company is the acquirer: " + lead[:160])
    elif re.search(r"FDA (?:has )?(?:approv|grants? (?:accelerated )?approval)|approval (?:of|for) .{0,60}by the (?:U\.S\. )?(?:FDA|Food and Drug)", head, re.I):
        out.update(news="A" if direction == "up" else "C", catalyst="FDA approval", reason=lead[:200], inflection="New business", inflection_score=7)
    elif re.search(r"complete response letter|\bCRL\b", head, re.I):
        out.update(news="A" if direction == "down" else "C", catalyst="FDA rejection (CRL)", reason=lead[:200])
    elif re.search(r"did not (?:meet|achieve)|failed to (?:meet|achieve)|missed (?:its|the) primary endpoint", head, re.I):
        out.update(news="A" if direction == "down" else "C", catalyst="Failed trial", reason=lead[:200])
    elif re.search(r"positive (?:topline|top-line|phase)|met (?:its|the) primary endpoint|statistically significant", head, re.I):
        out.update(news="B" if direction == "up" else "C", catalyst="Positive trial data", reason=lead[:200], inflection="New business", inflection_score=5)
    elif any(gov_funding(tidy(x[1])[:700], mcap) for x in read):          # a government loan / grant / commitment (FRVO Dec 16 2026)
        url, t = next(x for x in read if gov_funding(tidy(x[1])[:700], mcap))
        own = re.sub(r"^Press Release [\d./-]+\s+", "", tidy(t)[:700])     # FRVO's exhibit began "Press Release 12.16.26 Fervo ..."
        g, v, share, note = gov_funding(own, mcap)
        if url:
            out["sources"] = ([url] + [u for u in out["sources"] if u != url])[:3]
        out.update(news=g if direction == "up" else "C", catalyst="Government funding",
                   reason=f"{own[:160]} ... (${v / 1e6:,.0f}M = {share * 100:.0f}% of the market cap; {note})",
                   flags="; ".join(x for x in (out["flags"], note) if x))
    elif re.search(CONTRACT, head, re.I) and money_max(head) > 0:
        # the release that holds the deal gives the text, the link and the amount: its first dollar figure (the title's),
        # not the biggest one of every filing (the user, Dec 1 2026, HUT: the row said $35,400M, the lease is $7.2 billion)
        url, t = next((x for x in read if re.search(CONTRACT, x[1][:700], re.I) and money_max(x[1][:700]) > 0), read[0])
        own = tidy(t)[:700]
        g, v, share, note = contract_read(own, mcap)
        if url:
            out["sources"] = ([url] + [u for u in out["sources"] if u != url])[:3]
        out.update(news=g if direction == "up" else "C", catalyst=(named_news(own, mcap)[0] or "Financing / other agreement") if note.startswith("an amount") else "Contract / agreement",
                   reason=f"{own[:160]} ... (${v / 1e6:,.0f}M = {share * 100:.0f}% of the market cap{'; ' + note if note else ''})",
                   inflection="New business" if g == "A" else "None", inflection_score=7 if g == "A" else 0)
    elif any(named_news(tidy(x[1])[:300], mcap)[0] for x in read):      # a buyback, a settlement, money invested in the company
        url, t = next(x for x in read if named_news(tidy(x[1])[:300], mcap)[0])
        lab, amt = named_news(tidy(t)[:300], mcap)
        if url:
            out["sources"] = ([url] + [u for u in out["sources"] if u != url])[:3]
        out.update(news="C", catalyst=lab, reason=f"{tidy(t)[:160]} ...{amt}")
    elif direction == "up" and (re.search(LEADER_IN, head, re.I) or
                                any(f["form"] == "8-K" and "5.02" in items(f) and re.search(LEADER_IN, texts.get(f["acc"], ("", ""))[1][:3000], re.I) for f in fs)):
        # a CEO / president named, reinstated or returning (the user, Nov 23 2026: NVDA +31% pre-market on "NVIDIA Board
        # Reinstates Jensen Huang as President, CEO and Board Director", 8-K 5.02; it read "Filing, not classified" and then
        # "Sector move: AI Chips & CPUs", as if NVDA followed TSM). The stock's own news: it beats a sector move; grade C
        out.update(news="C", catalyst="Leadership change", reason=lead[:200])
    elif re.search(r"(?:chief executive|ceo|chief financial|cfo)\b.{0,80}\b(?:resign|depart|step(?:s|ping)? down|terminat|leave)", head, re.I) or \
            any(f["form"] == "8-K" and "5.02" in items(f) and re.search(r"resign|depart|step(?:s|ping)? down|terminat", texts.get(f["acc"], ("", ""))[1][:3000], re.I) for f in fs):
        imm = re.search(r"effective immediately", alltxt, re.I)
        out.update(news=("A" if imm else "B") if direction == "down" else "C", catalyst="Executive change", reason=lead[:200])
    elif fs:
        kinds = ", ".join(sorted({f["form"] + (" " + items(f) if items(f) else "") for f in fs}))[:120]
        out.update(news="C", catalyst="Filing, not classified", reason=f"Filed since the close: {kinds}. " + lead[:140])
    if direction == "down" and flags and out["news"] == "C":
        if out["catalyst"] == "No company news":        # a release only (no filing): say what it is
            out["reason"] = f"{out['flags']}: {lead[:160]}"
        out.update(news="B", catalyst="Offering / dilution")
    return out


# ───────── the chart ─────────
SLOPE = 5          # "rising" = higher than 5 sessions ago (an EMA's one-day change only repeats the price test: NVDA
                   # May 5 2026 closed under its 21 EMA in an uptrend and would flip to chop for a day)
LAUNCH = dict(min_adr=3.5)   # the launch list's ADR (scanner/settings.json)
MAX_EXT200 = None  # no cap over the 200 SMA: leaders run 200-300% over it (the user, Nov 4 2026); extension is the ATR
                   # multiple from the 50 SMA instead (the user's own setting)
EXTENDED = 10      # pre-market price 10+ ATRs over the 50 SMA: flagged "extended" (the user's setting)
TOO_EXTENDED = 15  # 15+ ATRs: at most C (backtest, 8%+ gaps: trade -6.7%, broke the low 68%)
MIN_GAP_AB = 8     # A+ / A / B only on gaps of 8%+ (backtest: 5-8% gaps with A / B news ran 20%+ only 9-14% of the time)
MAX_UNDER200 = 20  # a laggard at most 20% under the 200 at the pre-market price (backtest: 10-20% under crossed the 200
                   # within 60 sessions 78%, 20-30% 50%, 30%+ 8%; the user had 25-30% in mind)
LOW52_MIN = 30     # 30%+ over the 52-week low, like every list (the user, Nov 4 2026)


def stage(c, e21, e50, s200, e21_ago, e50_ago, both=True):
    """the trend stage at the last close (the user, Nov 4 2026): 2 uptrend = 21 > 50 > 200 with the 21 and the 50 rising
    (both, so no chop); 3 pullback / chop = over the 200 with the 50 over it, not 2; 1 basing / turning = over the 200
    with the 50 still under it, or under the 200 without 4; 4 downtrend = under the 200, the 21 under the 50, both
    falling (ALAB Nov 4 2026: a breakdown, not a pullback, though its 50 is still over its 200)"""
    r21, r50 = e21 > e21_ago, e50 > e50_ago
    if c < s200:
        return 4 if (e21 < e50 and not r21 and not r50) else 1
    if e50 < s200:
        return 1
    if e21 > e50 > s200 and r21 and (r50 or not both):
        return 2
    return 3


NEW_ISSUE_MIN = 55 # a new issue's chart read needs 55 sessions: the 50 EMA and its level 5 sessions before


def stage_new(e21, e50, e21_ago, e50_ago):
    """the stage of a NEW ISSUE: under 200 sessions of history, so no 200 SMA (the user, Dec 16 2026, FRVO: listed May 13 2026,
    +9% pre-market on a $4.8B Department of Energy loan commitment; the chart read failed on the missing 200 SMA, the row said
    "no daily bars" and got no grade). The same stages from the 21 and the 50 EMA alone: 2 uptrend = the 21 over the 50, both
    rising; 4 downtrend = the 21 under the 50, both falling; 3 pullback / chop = the 21 over the 50, not 2; 1 basing / turning
    = the 21 under the 50, not 4. Its gap is graded straight (the news grade): no reversal step up and no laggard W, both
    are rules about the 200 SMA"""
    r21, r50 = e21 > e21_ago, e50 > e50_ago
    if e21 > e50:
        return 2 if (r21 and r50) else 3
    return 4 if (not r21 and not r50) else 1


def eligible(px, prev_c, e50, s200, hi, adr, gap, over_low52, max_ext=MAX_EXT200, max_under=MAX_UNDER200):
    """a gap-up eligible at the pre-market price: (True, "") or (False, why). hi = the 21-day high by the closes (the user,
    Nov 4 2026: the pre-market / opening price over the highest close of the last 21 sessions)"""
    if over_low52 is not None and over_low52 < LOW52_MIN:
        return False, f"only {over_low52:.0f}% over the 52-week low (30%+)"
    if adr is not None and adr < LAUNCH["min_adr"]:
        return False, f"ADR {adr:.2f}% (3.5%+)"
    ext = 100 * (prev_c / s200 - 1) if s200 else None
    if ext is not None and max_ext is not None and ext > max_ext:
        return False, f"{ext:.0f}% over the 200 SMA yesterday (at most {max_ext}%: parabolic)"
    if px < e50:
        return False, "under the 50 EMA"
    if s200 and px < s200 and max_under is not None and px < s200 * (1 - max_under / 100):
        return False, f"{100 * (1 - px / s200):.0f}% under the 200 SMA (a laggard at most {max_under}%)"
    if hi is not None and px <= hi:
        return False, "under the 21-day high close (gapping into last month's range = chop)"
    return True, ""


def atr_mult(px, sma50, atr, prev_c):
    """the ATR multiple from the 50 SMA: (% over the 50 SMA) / (ATR %)"""
    if not (px and sma50 and atr and prev_c):
        return None
    return round((px / sma50 - 1) / (atr / prev_c), 1)


def event(stg, px, s200):
    """what the gap does: 'trend' (stage 2 / 3 over the 21-day high: the trend goes on, chop cleared), 'turnup' (stage 1 / 4
    now over the 200: shorts caught off guard), 'laggard' (stage 1 / 4 still under the 200)"""
    if stg in (2, 3):
        return "trend"
    return "turnup" if px > s200 else "laggard"


LOWER = {"A+": "A", "A": "B", "B": "C"}


def combine(news, ev, direction, ok=True, earn=False, broke_trend=False, gap=None, mult=None, group=None):
    """the final grade (the user's choices, Nov 4 2026): 15+ ATRs over the 50 SMA at most C; a 5-8% gap one grade lower
    (YOU Nov 4: an A+ reversal on a 6.3% gap closed +23.8%); A+ only in a leading or turning-up group (backtest:
    reversals in a leading group r20 +16%, in a group that isn't trending -3.5%)"""
    g = _combine(news, ev, direction, ok, earn, broke_trend)
    if direction == "up" and g in ("A+", "A", "B"):
        if mult is not None and mult >= TOO_EXTENDED:
            g = "C"
        elif gap is not None and gap < MIN_GAP_AB:
            g = LOWER[g]
        if g == "A+" and group is not None and group < 1:
            g = "A"
    return g


def stars(stocks, trend, launch_doc):
    """{symbol: (star, trend label, group tier)} as the portal's Stars column shows them (docs/index.html launchStars, the
    conviction stars, live Nov 4 2026), from the last close: ★★ = its best group ★ Top / Strong (not a loose group) and
    Trend Negative (under the 21 EMA: a launch out of a pullback); ★ = Trend Up; ⚠ = no Trend label; "" = the rest.
    Logged next to the code grade, so the two can be compared (the user, Nov 4 2026)"""
    gr = (launch_doc or {}).get("group_rank") or {}
    by = {(g["kind"], g["group"]): g for g in gr.get("rows", [])}
    ug = any(r.get("group") for r in stocks)
    tr = (trend or {}).get("rows", trend or {})
    out = {}
    for r in stocks:
        ind = (r["group"] if r.get("group") else (r.get("industry") or "Other") + " · other") if ug else r.get("industry")
        c = [by.get(("theme", t)) for t in (r.get("themes") or "").split(" | ") if t] + [by.get(("ind", ind))]
        c = [x for x in c if x]
        b = max(c, key=lambda x: (min(x["pct"], 89.9) if x.get("loose") else x["pct"], -x["rank"])) if c else None
        tier = b["tier"] if b and not b.get("loose") else None
        t = tr.get(r["symbol"])
        lab = t[0] if t else None
        if lab is None:
            continue
        star = "★★" if tier in ("Top", "Strong") and lab == "Negative" else "★" if lab == "Up" else "⚠" if lab == "" else ""
        out[r["symbol"]] = (star, lab, tier)
    return out


def group_status(stocks, themes, trend):
    """{symbol: 2 leading / 1 turning up / 0} at the last close, the backtest's rule (scanner/launch.py group_status): a
    group of 3+ stocks is leading when 60%+ are over their 50 EMA and the median 1-month move is 8%+, turning up when
    half are over their 21 EMA and the median 1-week move is up; a stock takes its best group (themes, else industry,
    and their areas)"""
    import statistics
    area = {t["theme"]: t.get("category") for t in themes if t.get("category") != "Auto groups"}
    tr = (trend or {}).get("rows", trend or {})
    members = {}
    for r in stocks:
        th = [t for t in (r.get("themes") or "").split(" | ") if t]
        gs = th or ([r["industry"]] if r.get("industry") else [])
        ars = sorted({area[t] for t in th if t in area}) if th else ([r["sector"]] if r.get("sector") else [])
        for g in gs + ["area:" + a for a in ars]:
            members.setdefault(g, []).append(r)
    st = {}
    for g, ms in members.items():
        if len(ms) < 3:
            continue
        o50 = [(m.get("vs_50e") or 0) > 0 for m in ms if m.get("vs_50e") is not None]
        o21 = []
        for m in ms:
            t = tr.get(m["symbol"])
            if t and len(t) > 2 and t[2] and len(t[2]) >= 6:
                o21.append(t[2][5] > t[2][2])           # the price over the 21 EMA
        m1 = [m["chg_1m"] for m in ms if m.get("chg_1m") is not None]
        m5 = [m["chg_1w"] for m in ms if m.get("chg_1w") is not None]
        sh50 = sum(o50) / len(o50) if o50 else 0
        sh21 = sum(o21) / len(o21) if o21 else 0
        if sh50 >= 0.6 and m1 and statistics.median(m1) >= 8:
            st[g] = 2
        elif sh21 >= 0.5 and m5 and statistics.median(m5) > 0:
            st[g] = 1
        else:
            st[g] = 0
    out = {}
    for g, ms in members.items():
        for m in ms:
            out[m["symbol"]] = max(out.get(m["symbol"], 0), st.get(g, 0))
    return out


def _combine(news, ev, direction, ok=True, earn=False, broke_trend=False):
    """the grade: gap-ups eligible only by the launch rules; over the 200 A / B news -> A / B (turn-up A+ / A); under the
    200 only W (laggard watch: A / B news or an earnings report, the Launch laggards rule); C and F as they are; the rest
    "—". Gap-downs: the news grade, B -> A when a stage-2 stock gaps under its 50 and 200."""
    if direction == "down":
        return "A" if news == "B" and broke_trend else news
    if not ok:
        return "—"
    if ev == "laggard":
        return "W" if news in ("A", "B") or (earn and news != "F") else "—"
    if news == "A":
        return "A+" if ev == "turnup" else "A"
    if news == "B":
        return "A" if ev == "turnup" else "B"
    return news


# ───────── live: the pre-market list ─────────
_y = []


def yahoo_bars(sym, before):
    """daily bars before the given date (Yahoo, 1 year): closes, highs"""
    if not _y:
        from earnings import Y
        _y.append(Y())
    j = _y[0].get(f"https://query1.finance.yahoo.com/v8/finance/chart/{sym.replace('.', '-')}?range=1y&interval=1d")
    r = j["chart"]["result"][0]
    q = r["indicators"]["quote"][0]
    rows = [(datetime.datetime.fromtimestamp(t, NY).date().isoformat(), c, h, lo) for t, c, h, lo in zip(r["timestamp"], q["close"], q["high"], q["low"]) if c and h and lo]
    rows = [x for x in rows if x[0] < before]
    return [x[1] for x in rows], [x[2] for x in rows], [x[3] for x in rows]


def ema_series(xs, n):
    a, out = 2 / (n + 1), [xs[0]]
    for x in xs[1:]:
        out.append(a * x + (1 - a) * out[-1])
    return out


def earn_fields(sym, text, day):
    """a release the Earnings tab didn't cover (outside its filters): its revenue, growth, last quarter's growth and the
    guidance, read the same way (radar/earnings.py), with Yahoo's history; no saved estimate, so no beat / miss"""
    from earnings import Y, rev_from, rev_growth_from, guidance, pick, ym
    if not _y:
        _y.append(Y())
    y = _y[0]
    hist, trend = y.summary(sym.replace(".", "-"))
    qs = sorted((q for q, h in hist.items() if h.get("act") is not None), reverse=True)
    if not qs:
        return {"guide": guidance(text, None, None)}
    qe = qs[0]
    sh = lambda q, n: (lambda k: (k // 12, k % 12 + 1))(q[0] * 12 + q[1] - 1 + 3 * n)
    ts = y.revenue_ts(sym.replace(".", "-"))
    yago, prev, prev_yago = pick(ts, sh(qe, -4)), pick(ts, sh(qe, -1)), pick(ts, sh(qe, -5))
    act = rev_from(text, None, yago) or pick(ts, qe)
    if act is None and yago:
        gr0 = rev_growth_from(text)
        act = yago * (1 + gr0 / 100) if gr0 is not None else None
    pct = lambda a, b: round((a / b - 1) * 100, 1) if a and b and b > 0 else None
    return {"rev_act": act, "rev_growth": pct(act, yago), "rev_prev_growth": pct(prev, prev_yago),
            "guide": guidance(text, trend.get("0q"), trend.get("0y")), "rev_surprise": None}


def last_close_time(day):
    """the last session's close (4 PM ET) before `day` (ISO)"""
    from earnings import back, HOLIDAYS  # noqa
    d = datetime.date.fromisoformat(day)
    p = back(d)
    return datetime.datetime(p.year, p.month, p.day, 16, 0, tzinfo=NY)


def live(pm_path, stocks_path, earn_path, out_path, asof=None, grade=True):
    """grade=False (the 8:05 / 8:35 news runs, the user Nov 6 2026: news from 8:05): no grades, every 5%+ gapper's news
    only, written to its own file (pmnews.json) so codegrade.json and its 8:45-9:25 pop-ups stay as they were"""
    rows = [r for r in json.load(open(pm_path)) if not r.get("placeholder") and r.get("direction") in ("up", "down")]
    if not grade:
        rows = []
    try:                                                # Claude's grade for the same stock, when it's posted
        cl = {x["symbol"]: x.get("grade") for x in json.load(open(os.path.join(os.path.dirname(pm_path), "claude_premarket.json")))
              if x.get("scan_date") == (rows[0].get("scan_date") if rows else None)}
        for r in rows:
            if not r.get("grade"):                      # the list's rows carry an empty grade
                r["grade"] = cl.get(r["symbol"])
    except Exception:
        pass
    # every gapper on the list (rows.json: all that pass the list's rules), not only the top 12 Claude researches
    SL = json.load(open(stocks_path))
    S = {s["symbol"]: s for s in SL}
    try:
        d0 = os.path.dirname(stocks_path)
        GRP = group_status(SL, json.load(open(os.path.join(d0, "themes.json"))), json.load(open(os.path.join(d0, "trend.json"))))
    except Exception as ex:
        GRP = {}
        print("group status:", repr(ex)[:120])
    try:                                                # the ★ stars of the Stars column, for the comparison
        STR = stars(SL, json.load(open(os.path.join(os.path.dirname(stocks_path), "trend.json"))),
                    json.load(open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "setups", "launch.json"))))
    except Exception as ex:
        STR = {}
        print("stars:", repr(ex)[:120])
    E = {}
    try:
        ej = json.load(open(earn_path))
        E = {r["sym"]: r for r in ej.get("rows", []) if r.get("reported")}
    except Exception:
        pass
    day = rows[0].get("scan_date") if rows else gappers_day(pm_path) or datetime.datetime.now(NY).date().isoformat()
    t_to = datetime.datetime.fromisoformat(asof).replace(tzinfo=NY) if asof else datetime.datetime.now(NY)
    t_from = last_close_time(day)
    # the reports this morning's gaps react to: out since the last close (after it, or before today's open)
    REPORTERS.clear()
    REPORTERS.update({s: (S.get(s) or {}).get("name") or e_.get("name") or "" for s, e_ in E.items()
                      if t_from.strftime("%Y-%m-%dT%H:%M") <= str(e_.get("report_at") or "") <= t_to.strftime("%Y-%m-%dT%H:%M")})
    out = {}
    for r in rows:
        sym, d = r["symbol"], r["direction"]
        st = S.get(sym, {})
        mcap = st.get("mcap_b") or r.get("mcap_b")
        nw, er = news_of(sym, d, mcap, E, t_from, t_to, day, st.get("price"))
        # the chart: the stage at the last close, then the gap at the pre-market price
        px, lo52 = r.get("pm_last"), st.get("low_52w")
        ol = round((px / lo52 - 1) * 100, 1) if lo52 and px else None
        short = ""
        try:
            cl, hi, lo = yahoo_bars(sym, day)
            E21, E50 = ema_series(cl, 21), ema_series(cl, 50)
            e21, e50 = E21[-1], E50[-1]
            s200 = sum(cl[-200:]) / 200 if len(cl) >= 200 else st.get("sma200")
            newi = not s200                                       # a new issue: no 200 SMA yet (FRVO Dec 16 2026)
            if newi and len(cl) < NEW_ISSUE_MIN:
                short = f"new issue: only {len(cl)} sessions of history ({NEW_ISSUE_MIN}+ for the 21 and 50 EMA read)"
                raise ValueError(short)
            hi21 = max(cl[-21:]) if len(cl) >= 21 else None          # the highest close of the last 21 sessions
            stg = stage_new(e21, e50, E21[-1 - SLOPE], E50[-1 - SLOPE]) if newi else stage(cl[-1], e21, e50, s200, E21[-1 - SLOPE], E50[-1 - SLOPE])
            ok, why = eligible(px, cl[-1], e50, s200, hi21, st.get("adr_20"), r.get("gap_pct") or 0, ol) if d == "up" else (True, "")
            ev = ("trend" if newi else event(stg, px, s200)) if d == "up" else None      # the events are a gap-up idea
            # under the 21-day closing high (the last test: every other rule passed) still gets its grade, stated
            # (the user, Dec 5 2026, PD Dec 4: "we still have to grade it ... but it could stated it so i know"): its news
            # grade straight (no ⤴ reversal: that needs the 21-day high), W under the 200; it stays not eligible, so no
            # grade alert, as before
            u21 = bool(d == "up" and not ok and why.startswith("under the 21-day high close"))
            if u21:
                ev = "laggard" if s200 and px < s200 else "trend"
            sma50 = sum(cl[-50:]) / 50 if len(cl) >= 50 else None
            tr = [max(hi[k] - lo[k], abs(hi[k] - cl[k - 1]), abs(lo[k] - cl[k - 1])) for k in range(len(cl) - 14, len(cl))] if len(cl) > 15 else []
            mult = atr_mult(px, sma50, sum(tr) / len(tr) if tr else None, cl[-1])
            broke = bool(d == "down" and stg == 2 and px < e50 and (newi or px < s200))
            lv = dict(e21=round(e21, 2), e50=round(e50, 2), s200=round(s200, 2) if s200 else None, hi21=round(hi21, 2) if hi21 else None,
                      e21_rising=E21[-1] > E21[-1 - SLOPE], e50_rising=E50[-1] > E50[-1 - SLOPE], ext200=round(100 * (cl[-1] / s200 - 1), 1) if s200 else None,
                      sma50=round(sma50, 2) if sma50 else None, atr_mult=mult)
        except Exception as ex:
            stg, ok, why, ev, broke, lv, mult, u21 = None, False, short or "no daily bars", None, False, {}, None, False
            newi = False
            print("bars", sym, repr(ex)[:120])
        earn = bool(er or E.get(sym))
        grp = GRP.get(sym) if GRP else None
        fin = combine(nw["news"], ev, d, ok or u21, earn, broke, r.get("gap_pct"), mult, grp)
        if u21:
            nw["flags"] = "; ".join(x for x in (f"under the 21-day closing high ${lv.get('hi21'):.2f} (graded, no alert)", nw["flags"]) if x)
        if newi:
            nw["flags"] = "; ".join(x for x in (nw["flags"], "new issue: no 200 SMA yet (chart read from the 21 and 50 EMA; no reversal step up)") if x)
        if d == "up" and mult is not None and mult >= EXTENDED:
            nw["flags"] = "; ".join(x for x in (nw["flags"], f"extended: {mult:.0f}x ATR over the 50 SMA" + (" (15x+: at most C)" if mult >= TOO_EXTENDED else "")) if x)
        if d == "up" and (ok or u21) and nw["news"] in ("A", "B") and (r.get("gap_pct") or 0) < MIN_GAP_AB:
            nw["flags"] = "; ".join(x for x in (nw["flags"], f"gap {r.get('gap_pct'):.1f}% (under 8%): one grade lower") if x)
        if d == "up" and ok and ev == "turnup" and nw["news"] == "A" and grp == 0:
            nw["flags"] = "; ".join(x for x in (nw["flags"], "its group isn't trending: A, not A+") if x)
        ch = {2: "uptrend", 3: "pullback", 1: "basing", 4: "downtrend"}.get(stg, "unknown")
        sx = STR.get(sym) or ("", None, None)
        out[sym] = dict(nw, direction=d, stage=stg, chart=ch, event=ev if ok else None, eligible=ok, not_eligible=why, grade=fin, group=grp,
                        under_hi21=u21, new_issue=newi,
                        _cmb=dict(ev=ev, ok=ok or u21, earn=earn, broke=broke, gap=r.get("gap_pct"), mult=mult, grp=grp),
                        star=sx[0], trend=sx[1], group_tier=sx[2],
                        levels=lv, claude=r.get("grade"), pm_last=px, over_low52=ol)
        print(f"{sym:6} {d:4} stage {stg} {('event ' + str(ev)) if ok else ('graded, ' if u21 else 'not eligible: ') + why:40} news {nw['news']} -> {fin:2} | Claude {r.get('grade')} | {nw['catalyst']}")
    # every other 5%+ gapper (gappers.json from prepare: the ones the list's rules dropped, e.g. under the 50 EMA or the
    # 30% over the 52-week low): its news only, no grade (the user, Nov 6 2026: "any gappers above 5%, their news"; FLY)
    news, every = {}, []
    gp = os.path.join(os.path.dirname(pm_path), "gappers.json")
    if os.path.exists(gp):
        try:
            every = [g for g in json.load(open(gp)) if g.get("direction") in ("up", "down")]
        except Exception as ex:
            print("gappers:", repr(ex)[:120])
    t0 = time.time()
    for g in every:                                     # biggest gaps first (prepare sorts them)
        sym, d = g["symbol"], g["direction"]
        if sym in out:
            continue
        if time.time() - t0 > NEWS_BUDGET:
            print(f"news: out of time after {len(news)} stocks, the rest have none this run")
            break
        nw, _ = news_of(sym, d, (S.get(sym) or {}).get("mcap_b") or g.get("mcap_b"), E, t_from, t_to, day, (S.get(sym) or {}).get("price"))
        news[sym] = dict(nw, direction=d, gap_pct=g.get("gap_pct"), pm_last=g.get("pm_last"), dropped=g.get("dropped") or "")
        print(f"{sym:6} {d:4} news only ({g.get('dropped') or 'not on the list'}): {nw['news']} | {nw['catalyst']}")
    try:                                                # a stock's own headline when the SEC has nothing (FLY Nov 6: the AST
        H = headlines(list(out) + list(news), t_from, t_to, yahoo_from=t_from)   # deal was a 7:31 AM press release, no 8-K yet)
    except Exception as ex:
        H = {}
        print("headlines:", repr(ex)[:160])
    use_headlines({**news, **out}, H, S)
    for sym, r in out.items():                          # a company release changed the news: the grade again, same rules
        c = r.pop("_cmb", None)
        if c and r.get("evidence") == "release":
            d, was = r["direction"], r["grade"]
            r["grade"] = combine(r["news"], c["ev"], d, c["ok"], c["earn"], c["broke"], c["gap"], c["mult"], c["grp"])
            if d == "up" and c["ok"] and r["news"] in ("A", "B") and (c["gap"] or 0) < MIN_GAP_AB:
                r["flags"] = "; ".join(x for x in (r["flags"], f"gap {c['gap']:.1f}% (under 8%): one grade lower") if x)
            if d == "up" and c["ok"] and c["ev"] == "turnup" and r["news"] == "A" and c["grp"] == 0:
                r["flags"] = "; ".join(x for x in (r["flags"], "its group isn't trending: A, not A+") if x)
            print(f"{sym:6} company release: news {r['news']} -> {was} -> {r['grade']} | {r['catalyst']}")
    # nothing of its own today (none, routine filings, a board change; not "After earnings": that already names the
    # report): its fundamental news of the last 2 sessions, if any (the user, Nov 9 2026: FLY's Nov 6 AST deal), biggest
    # gaps first; read before the sector moves relabel these rows, applied after them (today's read stays in the reason)
    allr = {**news, **out}
    weak = sorted((s for s, r in allr.items() if earlier_ok(r)),
                  key=lambda s: -abs(allr[s].get("gap_pct") or (next((g.get("gap_pct") for g in every if g["symbol"] == s), 0)) or 0))
    try:
        EN = earlier_news(weak, day, S) if weak else {}
    except Exception as ex:
        EN = {}
        print("earlier news:", repr(ex)[:160])
    try:                                                # the themes' families (radar-data themes.json, next to stocks.json)
        AREA = {t["theme"]: t.get("category") for t in json.load(open(os.path.join(os.path.dirname(stocks_path), "themes.json")))
                if t.get("category") and t.get("category") != "Auto groups"}
    except Exception as ex:
        AREA = {}
        print("theme families:", repr(ex)[:120])
    sector_moves(out, news, every, S, AREA)
    for sym, x in EN.items():
        use_earlier(allr[sym], x)
    if not grade:                                       # the early news runs: pmnews.json, no rows
        json.dump({"built_at": datetime.datetime.now(NY).isoformat(timespec="seconds"), "day": day,
                   "window": [t_from.isoformat(), t_to.isoformat()], "news": news}, open(out_path, "w"), indent=0)
        return
    json.dump({"built_at": datetime.datetime.now(NY).isoformat(timespec="seconds"), "day": day,
               "window": [t_from.isoformat(), t_to.isoformat()], "rows": out, "news": news}, open(out_path, "w"), indent=0)


def gappers_day(pm_path):
    """the scan date of prepare's gappers.json (the day when no stock passed the list's rules)"""
    try:
        g = json.load(open(os.path.join(os.path.dirname(pm_path), "gappers.json")))
        return g[0].get("scan_date") if g else None
    except Exception:
        return None


NEWS_BUDGET = 480      # seconds for the news-only gappers (the job has 15 minutes; ~230 stocks on Nov 6 2026)
NO_NEWS = ("No company news", "Filing, not classified", "Not at the SEC")
ROUTINE_FORMS = {"3", "4", "5", "3/A", "4/A", "5/A", "144", "144/A", "SC 13G", "SC 13G/A", "SCHEDULE 13G", "SCHEDULE 13G/A", "13F-HR",
                 "S-8", "S-8 POS", "10-Q", "10-K", "DEF 14A", "DEFA14A", "ARS", "SD", "11-K", "CORRESP", "UPLOAD"}   # no news in them


def news_of(sym, d, mcap, E, t_from, t_to, day, close=None):
    """the news behind one gap: the SEC filings accepted since the last close, their releases and the Earnings tab's
    numbers -> (classify()'s dict, the earnings filings)"""
    try:
        fs = filings(sym, t_from, t_to)
    except Exception as ex:
        fs = None
        print("sec", sym, repr(ex)[:120])
    texts = {}
    for f in [f for f in (fs or []) if worth_reading(f)][:6]:
        texts[f["acc"]] = release_text(f)
    e = old = E.get(sym)
    last = t_from.date().isoformat()
    if e and (e.get("date") < last or (e.get("date") == last and e.get("when") == "bmo")):
        e = None                                        # reported before the last close, already in that close's price
    else:                                               # (VCEL Nov 5 7 AM, +13.9% that day: Nov 6 is day 2, not news)
        old = None
    er = [f for f in (fs or []) if f["form"] in ("8-K", "6-K") and ("2.02" in (f.get("items") or "") or f["form"] == "6-K")]
    if er and not e:
        try:
            e = earn_fields(sym, texts.get(er[0]["acc"], ("", ""))[1], day)
        except Exception as ex:
            print("earnings", sym, repr(ex)[:120])
    odocs = {f["acc"]: offer_doc(f) for f in [f for f in (fs or []) if "3.02" in (f.get("items") or "") or
                                              (f["form"] in OFFER_FORMS and offer_kind(f) == "equity")][:5]}
    nw = classify(fs, texts, d, mcap, e, close, odocs)
    routine = bool(fs) and all(f["form"] in ROUTINE_FORMS or (f["form"] in ("8-K", "8-K/A") and not worth_reading(f)) for f in fs)
    if old and (nw["catalyst"] == "No company news" or (nw["catalyst"] == "Filing, not classified" and routine)):
        dt = datetime.date.fromisoformat(old["date"])    # say so instead of "no news" (Claude's U Nov 6: "Day-2 after Q3 beat")
        when = {"bmo": " before the open", "amc": " after the close"}.get(old.get("when"), "")
        nw.update(catalyst=f"After earnings ({dt:%b} {dt.day})",
                  reason=f"Reported {dt:%a %b} {dt.day}{when}: {old.get('why') or old.get('read') or 'see the Earnings tab'}; " +
                         (f"only routine filings since the last close ({', '.join(sorted({f['form'] for f in fs}))})" if fs else
                          "no new filing since the last close"))
    elif routine and nw["catalyst"] == "Filing, not classified":   # a Form 4 / 144 / 10-Q isn't news (BE Nov 6: a Form 4)
        nw.update(catalyst="No company news", reason=f"No news since the last close, only routine filings ({', '.join(sorted({f['form'] for f in fs}))})")
    return nw, er


def weak_news(r):
    """no news of its own today: none, routine filings, earnings before the last close, a board change (news C)"""
    return r.get("news") == "C" and (r.get("catalyst") in NO_NEWS or r["catalyst"].startswith("After earnings") or r["catalyst"] == "Executive change")


# ───────── headlines: Alpaca's news API (Benzinga: company press releases, Reuters / Dow Jones items, explainers) ─────────
LIST_ART = re.compile(r"stocks that\b|\band more stocks\b|,.{0,40},.{0,80}\band (?:more|others)\b|social buzz|stocks .{0,30}(?:advancing|declining|higher|lower) pre-?market|"
                      r"\bin focus\b|stocks? (?:moving|to watch|making)|stock market today|here are \d+|\b\d+ (?:\w+ )?stocks\b|movers|top (?:gainers|losers)|"
                      r"futures|pre-?market session|earnings (?:scheduled|preview)|biggest moves|market (?:wrap|recap)", re.I)
KINDS = [("Analyst upgrade", r"\bupgrad"), ("Analyst downgrade", r"\bdowngrad"),
         ("Analyst note", r"\banalysts?\b|price target|\bmaintains\b|\breiterates\b|\binitiates\b"),
         ("Takeover / sale talk", r"\b(?:acquir\w*|buyout|takeover|take-private|explor\w* (?:a )?sale|strategic alternatives|to be acquired|merger|bid for|suitors?)\b"),
         ("Offering", r"\b(?:public offering|private placement|prices? .{0,30}offering|convertible notes|at-the-market)\b"),
         # FDA / trial: drug and device words; a "Phase 1" only with a trial / study / data word after it, and "approval" only
         # with the FDA / EMA (VSAT Nov 9 2026: "Viasat Selected By NASA For Phase 1 Of Network Extension ..." is a contract,
         # not a trial: the user, "VSAT is a space company, it has nothing to do with FDA")
         ("FDA / trial", r"\b(?:FDA|EMA|topline|top-line|data readout|clinical|trials?|(?:primary|secondary) endpoints?|"
                         r"phase [123i]+(?:/[123]+)?\b.{0,40}?\b(?:trials?|stud(?:y|ies)|data|results|readout))\b"),
         ("Buyback", r"\b(?:buyback|repurchase)\b"),
         ("Settlement", r"\bsettle(?:s|d|ment)?\b.{0,90}\b(?:litigation|lawsuits?|claims?|disputes?|investigations?|patent|class action|DOJ|SEC|FTC|charges)\b|"
                        r"\b(?:litigation|lawsuits?|claims?|disputes?|investigations?|class action|charges|patent|DOJ|SEC|FTC)\b.{0,70}\bsettle(?:s|d|ment)?\b"),
         # a US government loan / grant / funding commitment (FRVO Dec 16 2026); an order or a contract stays a deal
         ("Government funding", r"(?=.*(?:\bDepartment of (?:Energy|Defense|War|Commerce|Transportation)\b|Loan Programs Office|CHIPS (?:and Science )?Act|"
                                r"Export-Import Bank|\b(?:U\.?S\.?|federal) government\b|(?-i:\b(?:DOE|DoD|DOD|DoW|DARPA|BARDA|EXIM)\b)))"
                                r"(?!.*\b(?:contracts?|orders?|procure\w*|IDIQ)\b)"
                                r".*\b(?:conditional commitment|loan guarantees?|loans?|grants?|funding|financing|to fund)\b"),
         ("Investment", r"\b(?:strategic |equity |minority )+investment\b|\binvests? \$|\bto invest \$|\$[\d.,]+ ?(?:million|billion|[mb])\b (?:strategic |equity )*investment\b|\btakes? .{0,20}stake in\b"),
         ("Deal / contract", r"\b(?:agreement|deal|contract|orders?|award\w*|partnership|partners? with|collaborat\w*|selected|selects|chosen|chooses|taps?|deploys?|to deploy|inks?|signs?|wins?|role in|supply)\b"),
         ("Earnings", r"\b(?:results|earnings|Q[1-4]|quarter|guidance|outlook)\b")]
# the reason an analyst gave, at the end of a headline ("..., Citing AI Game Development Tools"; "... Says AI Tools Could Spark a Game Boom")
WHY_ANALYST = re.compile(r",?\s*\b(citing|cites|says|sees|amid|thanks to|due to)\b\s+(.{4,120})$", re.I)
RANK = ["Takeover / sale talk", "FDA / trial", "Offering", "Deal / contract", "Government funding", "Buyback", "Settlement", "Investment", "Earnings", "Analyst upgrade",
        "Analyst downgrade", "Acquisition", "In the news", "Analyst note"]
# The company is the BUYER: "Acquisition", not "Takeover / sale talk" (the user, Dec 16 2026, STM: "usually if company buys
# smaller player usually its a win for that company not the buyers stock.. logic is wrong... it has to map it correctly that
# what caused the move"). STM gapped +8.5% on its Amazon Web Services laser supply deal (GlobeNewswire 1:15 AM: "... further
# expands strategic engagement with Amazon Web Services to supply lasers at scale for cloud optical interconnect deployment
# in AI data centers"); the code kept its 1:00 AM release "STMicroelectronics acquires laser capabilities from Almae ..."
# as sale talk, the first kind, so the card showed no deal, no buyer and no Optics & CPO read-through. Now: the company
# named at the start of the title (own_title) + a buying verb, and none of the words of a company being sold = its own
# purchase: "Acquisition", ranked under every real cause (a deal, results, an analyst action) and over "In the news"; with
# no other headline it is still the label. Sale talk stays for a company being bought, a buyout, a bid, a merger, a sale
# explored. ASX the same day: "ASE Technology Subsidiary Acquires Assets from Advantest ..." read sale talk too.
BUYS = re.compile(r"\b(?:acquires|to acquire|will acquire|has acquired|acquiring|agrees? to acquire|agreement to acquire|"
                  r"(?:completes?|closes?|announces?|finali[sz]es?|completion of) (?:the |its |an? )?(?:\w+ ){0,2}acquisition of)\b", re.I)
SOLD = re.compile(r"\bto be (?:acquired|bought|taken private)\b|\b(?:acquired|bought) by\b|\bacquisition by\b|buyout|takeover|take-private|taken private|"
                  r"explor\w* (?:a )?sale|strategic alternatives|suitors?|\bbids?\b|\bmerg(?:er|es?|ing)\b|proposals?|\boffers?\b|unsolicited|"
                  r"\breceiv\w+|\breject\w*|\btalks\b|approach\w*", re.I)


def is_buyer(title, sym, name):
    """the title says this company buys something: it is named at the start, with a buying verb after its name, and
    nothing says a company is being sold"""
    m = BUYS.search(title or "")
    return bool(m) and not SOLD.search(title) and own_title(title[:m.start() + 1], sym, name)
WHY = re.compile(r"what'?s (?:going on|happening)|why is|here'?s why|trading (?:higher|lower)|shares (?:rise|jump|surge|soar|climb|rebound|fall|drop|slide|sink|tumble)|"
                 r"stock is (?:surging|soaring|rising|gaining|falling|sliding)|(?:rebounds?|rall(?:y|ies)|jumps?|surges?|soars?) (?:\d|after|on)", re.I)
NOISE = re.compile(r"inducement|equity awards? to|announces? (?:the )?(?:date|dates|timing)\b|release date|(?:conference|earnings) call\b|webcast|"
                   r"to (?:participate|host|ring)\b|investor (?:conference|day)|annual (?:general )?meeting|declares? (?:a |its )?(?:quarterly |regular )?dividend",
                   re.I)                                # notices, not news (OCUL Nov 6: inducement awards; ACCV / KOPN: a results date)
OPINION = re.compile(r"ahead of (?:its |the )?(?:q\d )?earnings|into earnings|before earnings|earnings preview|is it a buy|should you buy|"
                     r"buy the dip|stocks? to buy|worth buying|time to buy", re.I)   # a view, not an event (NVDA Nov 6: "Ahead of Earnings: Is It a Buy?")
MASTER_AGR = re.compile(r"\bmaster\b.{0,40}\bagreement\b", re.I)
MINOR = ("In the news", "Analyst note")                 # the stock's own, but no event: a sector move stays the label
SUFFIX = re.compile(r"\b(?:inc|incorporated|corp|corporation|co|company|ltd|limited|plc|holdings?|group|n\.?v|s\.?a|se|ag|the|class [a-c])\b\.?", re.I)
GENERIC = {"american", "first", "general", "united", "national", "global", "international", "applied", "advanced", "new", "digital",
           "energy", "data", "power", "western", "eastern", "pacific", "atlantic", "standard", "universal", "community", "capital",
           "financial", "north", "south", "great", "royal", "health", "home", "bank", "life", "american", "us", "china", "world"}


# ───────── Yahoo as a second headline source (the user, Dec 1 2026: "yes cand be as 2nd source") ─────────
# INFQ Dec 1 2026 gapped 17% on "Infleqtion to Install First Neutral Atom Quantum Computer at NVIDIA Accelerated Quantum
# Research Center" (Business Wire 5:00 AM; MT Newswires 5:58 AM: "Infleqtion, Nvidia to Collaborate on Quantum Error
# Correction ..."): none of the 926 headlines Alpaca carried since the close named it, Yahoo had both. Yahoo's search gives a
# stock's newest 12 items with their publish time; the opinion and after-the-move sites are left out, the rest is read by
# the same rules as Alpaca's (its own headline, no movers list, the kind of event, the earliest of that kind).
YAHOO_SKIP = re.compile(r"simply wall|zacks|motley fool|insider monkey|trefis|gurufocus|stocktwits|tikr|24/7 wall|seeking alpha|"
                        r"investorplace|thestreet|tipranks|marketbeat|kiplinger|quartz", re.I)
YAHOO_COUNT = 40            # items asked per stock (Yahoo gave 12 by default: a busy stock's morning release rolled off)
YAHOO_BUDGET = 25           # seconds for all the stocks of a run; what isn't read by then has Alpaca's only
YAHOO_UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"}


def yahoo_one(sym):
    u = "https://query1.finance.yahoo.com/v1/finance/search?" + urllib.parse.urlencode({"q": sym.replace("/", "-").replace(".", "-"), "quotesCount": 0, "newsCount": YAHOO_COUNT})
    with urllib.request.urlopen(urllib.request.Request(u, headers=YAHOO_UA), timeout=8) as r:
        return json.load(r).get("news") or []


# ───────── the day's headlines, kept (the user, Dec 1 2026: "fix the issue in a way that it doenst miss its important news") ─────────
# BE Dec 1 2026: at 9:21 its row read "Deal / contract (headline): Bloom Energy Rockets On Huge SpaceX AI Data Center Order";
# at 10:13 the same code read "Sector move: Fuel Cells & On-site Power": Yahoo lists only a stock's newest items, the order's
# headlines had rolled off behind the morning's write-ups. Every Yahoo item a run sees is now kept for the day in radar-data
# news_seen.json ({day, seen: {SYM: [items]}}); each run reads it first, adds what Yahoo shows now and saves it again, so a
# headline once seen stays that day's news for every later run and for the alerts' news line after the open.
SEEN_KEEP = 60              # items a stock, the oldest first (the release, not the 60th write-up)


def seen_load(day):
    """{SYM: [items]} kept today: the file the job fetched (NEWS_SEEN), else radar-data's copy over the web; {} when none"""
    try:
        p = os.environ.get("NEWS_SEEN")
        if p and os.path.exists(p) and os.path.getsize(p) > 2:
            j = json.load(open(p))
        else:
            repo = os.environ.get("GITHUB_REPOSITORY") or "goattrader40-lgtm/radar-close-snapshots"
            with urllib.request.urlopen(urllib.request.Request(f"https://raw.githubusercontent.com/{repo}/radar-data/news_seen.json", headers=YAHOO_UA), timeout=6) as r:
                j = json.load(r)
        return (j.get("seen") or {}) if j.get("day") == day else {}
    except Exception as ex:
        print("kept headlines: none read", repr(ex)[:80])
        return {}


def seen_merge(old, new):
    """one stock's kept items + the ones seen now, each once (the same title from the same source), the oldest first"""
    by = {}
    for n in list(old or []) + list(new or []):
        by.setdefault(((n.get("headline") or "").strip().lower(), (n.get("source") or "").lower()), n)
    return sorted(by.values(), key=lambda n: n.get("created_at") or "")[:SEEN_KEEP]


def seen_save(day, seen):
    """written only where the job asks for it (NEWS_SEEN_OUT: the live news / grading runs), so a test run never changes it.
    The same file again under the day's name next to it (news_seen-YYYY-MM-DD.json; Dec 26 2026): the job keeps the last
    30 mornings on radar-data, to look up later which headlines the code had seen for a stock (tools/newsday.py). Nothing
    reads the dated files during the day"""
    p = os.environ.get("NEWS_SEEN_OUT")
    if p:
        txt = json.dumps({"day": day, "saved_at": datetime.datetime.now(NY).isoformat(timespec="seconds"), "seen": seen}, separators=(",", ":"))
        open(p, "w").write(txt)
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(day)):
            open(os.path.splitext(p)[0] + f"-{day}.json", "w").write(txt)


def yahoo_headlines(syms, t_from, t_to, budget=YAHOO_BUDGET):
    """{SYM: [articles in Alpaca's shape]} from Yahoo's search news, published in (t_from, t_to] and tagged with the stock;
    a stock Yahoo doesn't answer for (or past the budget) is just missing"""
    import concurrent.futures as cf
    if os.environ.get("YAHOO_OFF"):                     # a test: Yahoo silent, the kept headlines alone
        return {}
    out, bad, t0 = {}, 0, time.time()
    ex = cf.ThreadPoolExecutor(max_workers=8)
    futs = {ex.submit(yahoo_one, s): s for s in sorted(set(syms))}
    try:
        for f in cf.as_completed(futs, timeout=budget):
            sym = futs[f]
            try:
                items = f.result()
            except Exception:
                bad += 1
                continue
            for n in items:
                try:
                    at = datetime.datetime.fromtimestamp(int(n.get("providerPublishTime") or 0), datetime.timezone.utc)
                except (TypeError, ValueError, OSError):
                    continue
                tick = [str(x).upper() for x in n.get("relatedTickers") or []]
                if not (t_from < at <= t_to) or sym.upper().replace("/", "-").replace(".", "-") not in [x.replace(".", "-") for x in tick] \
                        or YAHOO_SKIP.search(n.get("publisher") or "") or not n.get("title"):
                    continue
                out.setdefault(sym, []).append({"headline": n["title"], "created_at": at.strftime("%Y-%m-%dT%H:%M:%SZ"),
                                                "source": n.get("publisher") or "Yahoo", "url": n.get("link") or "", "symbols": tick, "via": "yahoo"})
    except cf.TimeoutError:
        print("yahoo headlines: out of time, the rest have Alpaca's only")
    ex.shutdown(wait=False, cancel_futures=True)
    print("yahoo headlines:", sum(len(v) for v in out.values()), "for", len(out), "of", len(futs), "stocks;", bad, "not answered;", round(time.time() - t0, 1), "s")
    return out


def headlines(syms, t_from, t_to, yahoo_from=None):
    """{SYM: [articles tagged with it]} from Alpaca's news API, accepted in (t_from, t_to]; yahoo_from: Yahoo's items
    published after that time are added (the second source); without the Alpaca keys: Yahoo's only, or {}"""
    out = alpaca_headlines(syms, t_from, t_to)
    if yahoo_from and syms:
        y0, day = max(t_from, yahoo_from), t_to.astimezone(NY).date().isoformat()
        try:
            now = yahoo_headlines(syms, y0, t_to)
        except Exception as ex:
            now = {}
            print("yahoo headlines:", repr(ex)[:160])
        seen = seen_load(day)                           # what earlier runs saw today, Yahoo's list has moved on since
        kept = 0
        for s in set(syms):
            both = seen_merge(seen.get(s), now.get(s))
            if both:
                seen[s] = both
            ts = lambda n: datetime.datetime.fromisoformat((n.get("created_at") or "1970-01-01T00:00:00Z").replace("Z", "+00:00"))
            use = [n for n in both if y0 < ts(n) <= t_to]
            kept += len(use) - len([n for n in now.get(s) or []])
            if use:
                out.setdefault(s, []).extend(use)
        print("kept headlines: day", day, "|", sum(len(v) for v in seen.values()), "items for", len(seen), "stocks |", max(kept, 0), "used that Yahoo no longer lists")
        seen_save(day, seen)
    return out


def alpaca_headlines(syms, t_from, t_to):
    key, sec = os.environ.get("ALPACA_KEY_ID"), os.environ.get("ALPACA_SECRET")
    if not (key and sec) or not syms:
        return {}
    hdr = {"APCA-API-KEY-ID": key, "APCA-API-SECRET-KEY": sec}
    z = lambda t: t.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out, syms = {}, sorted(set(syms))
    for i in range(0, len(syms), 100):
        chunk, tok = set(syms[i:i + 100]), None
        for _ in range(40):
            q = {"symbols": ",".join(sorted(chunk)), "start": z(t_from), "end": z(t_to), "limit": 50, "sort": "asc"}
            if tok:
                q["page_token"] = tok
            rq = urllib.request.Request("https://data.alpaca.markets/v1beta1/news?" + urllib.parse.urlencode(q), headers=hdr)
            with urllib.request.urlopen(rq, timeout=30) as r:
                d = json.load(r)
            for n in d.get("news", []):
                for s in set(n.get("symbols") or []) & chunk:
                    out.setdefault(s, []).append(n)
            tok = d.get("next_page_token")
            if not tok:
                break
    print("headlines:", sum(len(v) for v in out.values()), "for", len(out), "of", len(syms), "stocks")
    return out


def name_rx(k):
    """a company name as the titles write it: "SharonAI" (the listing) is "Sharon AI" in its own releases (Dec 30 2026: its $920M
    contract release, PR Newswire 7:00 AM, was not read as its own)"""
    return re.sub(r"(?<=[a-z])(?=[A-Z])", lambda m: r"\s?", re.escape(k))


def mentions(title, sym, name):
    """the headline is about this company: its ticker (2+ letters, as written) or its name's first words"""
    if len(sym) >= 2 and re.search(rf"(?<![A-Za-z]){re.escape(sym)}(?![A-Za-z])", title):
        return True
    w = SUFFIX.sub(" ", re.sub(r"[,.()]", " ", name or "")).split()
    keys = ([" ".join(w[:2])] if len(w) >= 2 else []) + ([w[0]] if w and len(w[0]) >= 4 and w[0].lower() not in GENERIC else [])
    return any(re.search(rf"(?<![A-Za-z]){name_rx(k)}(?![A-Za-z])", title, re.I) for k in keys)


# The companies with a report of their own in today's window ({SYM: name}, set by live() from the Earnings tab's rows). A
# results / guidance headline that names one of them is THAT company's report: for any other stock it is not earnings news
# of its own (the user, Dec 18 2026: Sandisk, -7% before the open, read "Earnings (headline): Micron's disappointing guidance
# drags down Nvidia, Sandisk, and other chip stocks"; Sandisk had not reported, Micron had, the evening before). The stock
# keeps the headline as "In the news", so its row reads as the sector move it is.
REPORTERS = {}


def others_report(title, sym):
    """the title names another company that has just reported (and this stock has no report of its own)"""
    return sym not in REPORTERS and any(mentions(title, s, n) for s, n in REPORTERS.items() if s != sym)


def best_headline(sym, name, arts, kinds=None):
    """its own headline (not a list of movers), the biggest kind of event first, the earliest of that kind (the release
    before the "why is it moving" pieces) -> {kind, title, source, at, url, ts} or None; kinds: only those kinds"""
    got = []
    for n in arts:
        t = (n.get("headline") or "").strip()
        if not t or LIST_ART.search(t) or NOISE.search(t) or not mentions(t, sym, name):
            continue
        kind = "In the news" if OPINION.search(t) else next((k for k, rx in KINDS if re.search(rx, t, re.I)), "In the news")
        if kind == "Takeover / sale talk" and MASTER_AGR.search(t):
            kind = "Deal / contract"                    # an agreement between companies, not a sale of this one
        elif kind == "Takeover / sale talk" and is_buyer(t, sym, name):
            kind = "Acquisition"                        # its own purchase: not a sale of this company (STM Dec 16 2026)
        elif kind == "Earnings" and others_report(t, sym):
            kind = "In the news"                        # another company's report (SNDK on Micron's guidance, Dec 18 2026)
        if kinds and kind not in kinds:
            continue
        # a deal with its dollar amount is the news of the day: before sale talk (HUT Dec 1 2026: "Hut 8 Signs $7.2 Billion
        # Data Center Lease Agreement", not "Hut 8 Subsidiaries Enter Master Buyout Agreement with American Bitcoin ...")
        got.append((-1 if kind == "Deal / contract" and money_max(t) > 0 else RANK.index(kind), n.get("created_at") or "", kind, t, n))
    if not got:
        return None
    # an event: the earliest (the release, not the follow-ups); a minor item: a "why is it moving" piece first, the newest
    # (AMD Nov 6: "AMD Shares Rebound 7% Premarket After 17% Rout", not last night's "CEO addresses AI concerns")
    key = lambda x: (x[0], x[1]) if x[2] not in MINOR else (x[0], not WHY.search(x[3]), -datetime.datetime.fromisoformat(x[1].replace("Z", "+00:00")).timestamp())
    _, at, kind, t, n = min(got, key=key)
    # an analyst action: the analyst's reason from a later report of it when the first one gives none (the user, Dec 7 2026, RBLX:
    # "Roblox stock jumps on BofA upgrade to Buy" at 6:48 AM; "... Bank of America Upgrades Stock to Buy, Citing AI Game Development
    # Tools" at 7:01 was kept but never shown): "Roblox stock jumps on BofA upgrade to Buy, citing AI Game Development Tools"
    # every headline of it counts here, also one the opinion filter keeps out ("... Upgrades Stock to Buy" reads "stocks to buy")
    if kind.startswith("Analyst") and not WHY_ANALYST.search(t):
        rx = dict(KINDS)[kind]
        for x in sorted(arts, key=lambda a: a.get("created_at") or ""):
            x_ = (x.get("headline") or "").strip()
            m = WHY_ANALYST.search(x_) if x_ != t and re.search(rx, x_, re.I) and mentions(x_, sym, name) else None
            if m:
                t = t.rstrip(". ") + f", {m.group(1).lower()} {m.group(2).strip()}"
                break
    when = datetime.datetime.fromisoformat(at.replace("Z", "+00:00")).astimezone(NY)
    return {"kind": kind, "title": t, "source": n["source"] if n.get("via") == "yahoo" else (n.get("source") or "news").capitalize(), "url": n.get("url") or "",
            "at": when.strftime("%-I:%M %p").replace("AM", "AM ET").replace("PM", "PM ET") if when.date() == datetime.datetime.now(NY).date()
            else when.strftime("%b %-d %-I:%M %p ET"), "ts": when.isoformat(timespec="minutes")}


# ───────── the company's own release on a newswire: a primary source (the user, Dec 1 2026: "1#agreed") ─────────
# The safety lock on Claude's A / B (Nov 4 2026) already counts "a newswire carrying the company's own release" as a primary
# source, next to the SEC and the company's site; the code grader kept every headline at news C. Now the company's own
# release (Business Wire, PR Newswire, GlobeNewswire, ACCESS Newswire, Newsfile; the company named at the start of the
# title) is read by the same rules as a filing's release (classify): an offering = F, a signed takeover / FDA approval = A,
# trial data = B, a customer contract by its amount vs the market cap; only what the title itself says. A report about the
# company (MT Newswires, Barron's, an explainer) stays a headline, news C, as before.
WIRE_NAMES = ("business wire", "businesswire", "pr newswire", "prnewswire", "globenewswire", "globe newswire", "access newswire",
              "accesswire", "newsfile", "cnw group", "canada newswire")
WIRE_HOSTS = ("globenewswire.com", "businesswire.com", "prnewswire.com", "accessnewswire.com", "newsfilecorp.com", "accesswire.com", "newswire.ca")
OWN_WITHIN = 25             # the company's name (or ticker) starts within the first 25 characters of the title: it is the subject


def is_wire(n):
    """a newswire's own item (Yahoo's publisher), or a feed item whose link is one article on a newswire's site"""
    if n.get("via") == "yahoo":
        return any(w in (n.get("source") or "").lower() for w in WIRE_NAMES)
    u = urllib.parse.urlparse(n.get("url") or "")
    host = (u.hostname or "").lower()
    return any(host == d or host.endswith("." + d) for d in WIRE_HOSTS) and len(u.path.strip("/")) > 20


def own_title(title, sym, name):
    w = SUFFIX.sub(" ", re.sub(r"[,.()]", " ", name or "")).split()
    keys = ([" ".join(w[:2])] if len(w) >= 2 else []) + ([w[0]] if w and len(w[0]) >= 3 and w[0].lower() not in GENERIC else [])
    pos = [m.start() for k in keys for m in [re.search(rf"(?<![A-Za-z]){name_rx(k)}(?![A-Za-z])", title, re.I)] if m]
    if len(sym) >= 2:
        pos += [m.start() for m in [re.search(rf"(?<![A-Za-z]){re.escape(sym)}(?![A-Za-z])", title)] if m]
    return bool(pos) and min(pos) <= OWN_WITHIN


def own_release(sym, name, arts):
    """the company's own release on a newswire, the earliest one that reads as news (classify finds an event in its title)
    -> the article or None"""
    for n in sorted(arts or [], key=lambda n: n.get("created_at") or ""):
        t = (n.get("headline") or "").strip()
        if t and is_wire(n) and own_title(t, sym, name) and not (LIST_ART.search(t) or NOISE.search(t) or OPINION.search(t)):
            yield n


def release_news(sym, name, arts, direction, mcap):
    """classify() on the company's own newswire release (its title) -> (the news dict, the article) or (None, None)"""
    for n in own_release(sym, name, arts):
        t = n["headline"].strip()
        nw = classify([], {"release": (n.get("url") or "", t)}, direction, mcap)
        if nw["catalyst"] != "No company news":
            return nw, n
    return None, None


def also_news(sym, r, name, arts, mcap):
    """a dilution F's other news of today from the headlines: the company's own newswire release first (its title: "Sharon AI
    Signs US$920 Million GPU Contract ...", PR Newswire 7:00 AM), else a report of a deal, earnings, an FDA item ... -> or None"""
    for n in own_release(sym, name, arts):
        nw = classify([], {"release": (n.get("url") or "", n["headline"].strip())}, "up", mcap)
        if nw["catalyst"] not in NO_NEWS and nw["news"] != "F":
            hl = best_headline(sym, name, [n])
            if hl:
                return dict(hl, kind=nw["catalyst"])
    return best_headline(sym, name, arts, kinds=[k for k, _ in KINDS if k != "Offering" and not k.startswith("Analyst")])


def use_headlines(allr, H, S):
    """each gapper's own headline goes on its row ("headline"); when the SEC had nothing of its own (weak news): the
    company's own newswire release is read and graded like a filing's (release_news; "evidence": "release"); else an event
    headline (a deal, a sale, an FDA item, a buyback, an offering, earnings, an analyst up/downgrade) is the catalyst and
    the news grade stays C ("evidence": "headline": a report, no primary source). "evidence" = filing / release / headline /
    none: what the news grade rests on"""
    n = m = 0
    for sym, r in allr.items():
        r.setdefault("evidence", "filing" if not weak_news(r) and r.get("catalyst") not in ("Not at the SEC",) else "none")
        hl = best_headline(sym, (S.get(sym) or {}).get("name"), H.get(sym) or [])
        if not hl:
            continue
        r["headline"] = hl
        st = S.get(sym) or {}
        if r.get("dil") and r.get("news") == "F":       # the F stays, its other news is named (SHAZ Dec 30 2026)
            r["also"] = also_news(sym, r, st.get("name"), H.get(sym) or [], st.get("mcap_b")) or r.get("also")
        sold = r.get("catalyst") == SALE_ABOVE          # new shares over the close, nothing else at the SEC: the newswires' news counts
        arts = [n for n in H.get(sym) or [] if not re.search(OFFER_HEAD, n.get("headline") or "", re.I)] if sold else H.get(sym) or []
        if sold:
            hl = best_headline(sym, st.get("name"), arts, kinds=[k for k, _ in KINDS if k != "Offering"])
            if not hl:
                continue
        nw, art = release_news(sym, st.get("name"), arts, r["direction"], st.get("mcap_b")) if weak_news(r) or sold else (None, None)
        if nw:                                          # the company's own release: a primary source, graded by the rules
            rl = best_headline(sym, st.get("name"), [art]) or hl
            sec = "" if r["catalyst"] in ("No company news", SALE_ABOVE) else f"; SEC: {r['catalyst']}: {r['reason'][:100]}"
            amt = re.search(r"\(\$[\d,]+M = \d+% of the market cap[^)]*\)", nw["reason"])
            r.update(news=nw["news"], catalyst=nw["catalyst"], inflection=nw["inflection"], inflection_score=nw["inflection_score"],
                     reason=(dil_short(r["dil"]) + ". " if sold else "") + (nw["reason"] if nw["reason"].startswith("F by rule") else "") +
                            f"{': ' if nw['reason'].startswith('F by rule') else ''}{rl['title']} ({rl['source']} {rl['at']}, the company's release)" +
                            (" " + amt.group(0) if amt else "") + sec,
                     sources=[art.get("url") or ""] + (r.get("sources") or [])[:2], evidence="release", headline=rl,
                     flags="; ".join(x for x in (r.get("flags"), nw.get("flags"), "the company's release on a newswire: no SEC filing on it yet") if x))
            m += 1
        elif (weak_news(r) or sold) and hl["kind"] not in MINOR:
            sec = "" if r["catalyst"] in ("No company news", SALE_ABOVE) else f"; SEC: {r['catalyst']}: {r['reason'][:100]}"
            r.update(catalyst=hl["kind"] + " (headline)", reason=(dil_short(r["dil"]) + ". " if sold else "") + f"{hl['title']} ({hl['source']} {hl['at']})" + sec,
                     sources=[hl["url"]] + (r.get("sources") or [])[:2],
                     flags="; ".join(x for x in (r.get("flags"), "headline only: no SEC filing on it yet") if x), evidence="headline")
            n += 1
    print("headlines used as the catalyst:", n, "| company releases graded:", m)


FAMILY_MIN = 5              # gappers of a theme family (a broad area) for "Sector move: <family>"


def sector_moves(out, news, every, S, area=None):
    """a gap with no news of its own today (none, a routine filing, earnings before the last close, a board change: news
    C), while 3+ stocks of its theme (with nothing at all: or 3+ of its group, 5+ of its themes' family, or, for a stock
    with no theme and no group, 3+ of its industry), itself included, gap 5%+ the same way:
    "Sector move: <group>", the biggest peers named, those with their own news, then its own item (the user, Nov 6 2026:
    ~60 chip and AI-hardware names up 5-20%). Only the catalyst and the reason change, the news grade stays C."""
    allr = {**news, **out}                              # the same dicts: the changes land in both
    area = area or {}                                   # {theme: its family}, from themes.json
    side = {g["symbol"]: g["direction"] for g in every}
    for sym, r in out.items():
        side.setdefault(sym, r["direction"])
    themes = lambda sym: [t.strip() for t in str((S.get(sym) or {}).get("themes") or "").split(" | ") if t.strip()]
    # after its themes: its group (the portal's Groups), then its themes' family (AI & Semis, AI Infrastructure ...: 5+
    # gappers, a family is broad). The old industry tag only for a stock with no theme and no group, counting only such
    # stocks (the user, Dec 1 2026: INFQ read "Sector move: Software" because the crypto miners MSTR, CLSK, BTDR and SHAZ
    # carry that tag: "infq is quantum its not software"; HUT's tag is "Consumer Lending")
    grp = lambda sym: [x for x in [(S.get(sym) or {}).get("group")] if x]
    fam = lambda sym: list(dict.fromkeys(area[t] for t in themes(sym) if area.get(t)))
    inds = lambda sym: [S[sym]["industry"]] if (S.get(sym) or {}).get("industry") and not themes(sym) and not grp(sym) else []
    members, fmem = {}, {}
    for sym, d in side.items():
        for t in dict.fromkeys(themes(sym) + grp(sym) + inds(sym)):   # a theme and a group of the same name: counted once
            members.setdefault((t, d), []).append(sym)
        for t in fam(sym):
            fmem.setdefault((t, d), []).append(sym)
    weak = weak_news
    own = {s: r["catalyst"] for s, r in allr.items() if not weak(r)}
    for sym, r in allr.items():
        if not weak(r):
            continue
        nothing = r["catalyst"] in ("No company news", "Not at the SEC")
        best = None                                     # its theme with the most such gappers (the portal's groups: CRWV
        for cands, mm, need in ((themes(sym), members, 3), (grp(sym) if nothing else [], members, 3),   # Neoclouds, not Software);
                                (fam(sym) if nothing else [], fmem, FAMILY_MIN), (inds(sym) if nothing else [], members, 3)):   # the
            m = max(((t, mm.get((t, r["direction"]), [])) for t in cands), key=lambda x: len(x[1]), default=None)   # rest only when it
            if m and len(m[1]) >= need:                 # has nothing of its own (VCEL: "After earnings", not "Biotechnology")
                best = m
                break
        if not best:
            continue
        t, mem = best
        peers = sorted((s for s in mem if s != sym), key=lambda s: -((S.get(s) or {}).get("mcap_b") or 0))   # the best-known first
        newsy = [s for s in peers if s in own]
        mine = ("; " + r["reason"][:1].lower() + r["reason"][1:] if r["catalyst"] == "No company news" else
                "; not at the SEC (no filings to check)" if r["catalyst"] == "Not at the SEC" else
                f"; its own: {r['catalyst']}: {r['reason'][:140]}")      # AMD Nov 6: its Nov 3 report, MU a board retirement
        hl = r.get("headline")
        r["catalyst"] = "Sector move: " + t
        r["reason"] = (f"{len(mem)} {t} stocks gapping {r['direction']} 5%+ ({', '.join(peers[:6])}{', ...' if len(peers) > 6 else ''})" +
                       (f"; with their own news: {', '.join(f'{s} ({own[s]})' for s in newsy[:3])}" if newsy else "") +
                       (f"; headline: {hl['title']} ({hl['source']} {hl['at']})" if hl else "") + mine)
        if hl:
            r["sources"] = [hl["url"]] + [u for u in r.get("sources") or [] if u != hl["url"]][:2]
    for r in allr.values():                             # no group either: its headline, minor as it is (AMD-type explainers)
        hl = r.get("headline")
        if hl and weak(r) and r["catalyst"] in ("No company news", "Not at the SEC"):
            r.update(catalyst=hl["kind"] + " (headline)", reason=f"{hl['title']} ({hl['source']} {hl['at']}); " + r["reason"][:1].lower() + r["reason"][1:],
                     sources=[hl["url"]] + (r.get("sources") or [])[:2])


# ───────── earlier news: the last 2 sessions' fundamental news (the user, Nov 9 2026) ─────────
# FLY on Nov 9 2026 ran +13% with nothing new of its own: its news was Fri Nov 6's $1.3B AST engine deal (Benzinga 7:31 AM).
# "when gappers and no news, I need it to link to prior days' news"; "2 sessions is max"; "it has to be brand new
# fundamental change as in FLY"; articles written after the move don't count. Fundamental = earnings, a takeover (signed
# or talks), an FDA / trial result, a deal or contract, an offering (the code's own kinds; an executive change, analyst
# notes, buybacks, buying a company, sector moves and routine filings don't count). The news grade and the code grade
# don't change: the catalyst and the reason say "Earlier news (Fri Nov 6): ..." and keep today's read after "today:".
EARLIER_SESSIONS = 2        # at most 2 sessions back: on Mon Nov 9, news from Wed Nov 4 4 PM to Fri Nov 6 4 PM
EARLIER_BUDGET = 150        # seconds for the SEC part (the headlines are one call)
FUND_SEC = ("Earnings", "Signed takeover", "FDA approval", "FDA rejection", "Failed trial", "Positive trial data",
            "Contract / agreement", "Government funding", "Dilution / warning", "Offering / dilution")
FUND_HL = ("Takeover / sale talk", "FDA / trial", "Offering", "Deal / contract", "Government funding", "Earnings")


def close_back(day, n):
    """the n-th last close (4 PM ET) before `day` (ISO): n=1 is the last close"""
    t = last_close_time(day)
    for _ in range(n - 1):
        t = last_close_time(t.date().isoformat())
    return t


def earlier_ok(r):
    """nothing of its own today: no news, routine filings, a board change; not "After earnings" (that names the report
    already) and not a filing the code couldn't classify (AKAM Nov 9 2026: an 8-K offering convertible notes, today's news)"""
    return weak_news(r) and not r["catalyst"].startswith("After earnings") and r["catalyst"] != "Filing, not classified"


def earlier_window(day):
    """(from, to]: the news that came out for the last EARLIER_SESSIONS sessions (Mon Nov 9: Wed 4 PM - Fri 4 PM)"""
    return close_back(day, EARLIER_SESSIONS + 1), last_close_time(day)


def sec_fundamental(sym, mcap, w_from, w_to, day):
    """its SEC filings in (w_from, w_to] read like today's (classify): (the read, the filing time) when it is fundamental"""
    fs = filings(sym, w_from, w_to)
    if not fs:
        return None
    rd = [f for f in fs if worth_reading(f)][:4]
    texts = {f["acc"]: release_text(f) for f in rd}
    e = None
    er = [f for f in fs if f["form"] in ("8-K", "6-K") and ("2.02" in (f.get("items") or "") or f["form"] == "6-K")]
    if er:
        try:
            e = earn_fields(sym, texts.get(er[0]["acc"], ("", ""))[1], day)
        except Exception as ex:
            print("earlier earnings", sym, repr(ex)[:120])
    nw = classify(fs, texts, "up", mcap, e)
    if not nw["catalyst"].startswith(FUND_SEC):
        return None
    return nw, min(f["at"] for f in (rd or fs))


def earlier_one(sym, name, mcap, arts, w_from, w_to, day, sec=True):
    """one stock's fundamental news of the last 2 sessions: the SEC's read first (the primary source), else its own headline
    of those kinds -> {label, date, kind, text, source, url, at} or None"""
    got = None
    if sec:
        try:
            got = sec_fundamental(sym, mcap, w_from, w_to, day)
        except Exception as ex:
            print("earlier sec", sym, repr(ex)[:120])
    if got:
        nw, at = got
        return {"label": f"{at:%a %b} {at.day}", "date": at.date().isoformat(), "kind": nw["catalyst"], "text": full_reason(nw),
                "source": "SEC", "url": (nw.get("sources") or [""])[0], "at": f"{at:%b} {at.day} {at:%-I:%M %p} ET"}
    hl = best_headline(sym, name, [n for n in arts or [] if w_from < datetime.datetime.fromisoformat((n.get("created_at") or "1970-01-01T00:00:00Z").replace("Z", "+00:00")) <= w_to], kinds=FUND_HL)
    if not hl:
        return None
    at = datetime.datetime.fromisoformat(hl["ts"])
    return {"label": f"{at:%a %b} {at.day}", "date": at.date().isoformat(), "kind": hl["kind"], "text": hl["title"],
            "source": hl["source"], "url": hl["url"], "at": f"{at:%b} {at.day} {at:%-I:%M %p} ET"}


def earlier_news(syms, day, S, budget=EARLIER_BUDGET):
    """{sym: earlier_one(...)} for these stocks (biggest gaps first), the SEC part within the budget"""
    w_from, w_to = earlier_window(day)
    try:
        H = headlines(syms, w_from, w_to)
    except Exception as ex:
        H = {}
        print("earlier headlines:", repr(ex)[:160])
    out, t0 = {}, time.time()
    for sym in syms:
        st = S.get(sym) or {}
        x = earlier_one(sym, st.get("name"), st.get("mcap_b"), H.get(sym), w_from, w_to, day, sec=time.time() - t0 < budget)
        if x:
            out[sym] = x
    print(f"earlier news ({w_from:%a %b %-d %H:%M} - {w_to:%a %b %-d %H:%M}): {len(out)} of {len(syms)} stocks")
    return out


def use_earlier(r, x):
    """the row's catalyst and reason say the earlier news; today's read stays after "today:" (the grades don't change)"""
    today = f"{r['catalyst']}: {r['reason'][:160]}"
    r["earlier"] = x
    r.update(catalyst=f"Earlier news ({x['label']}): {x['kind']}", reason=f"{x['text'][:220]} ({x['source']} {x['at']}); today: {today}",
             sources=([x["url"]] if x.get("url") else []) + [u for u in r.get("sources") or [] if u != x.get("url")][:2])


def stock_news(syms, S, E=None, now=None, budget=40):
    """the news for a morning breakout alert (radar/alerts.py, the user Nov 9 2026): today's own (the SEC since the last
    close, the Earnings tab, its own headline), else its fundamental news of the last 2 sessions ->
    {sym: {catalyst, reason, url, earlier}}; stocks past the budget: {checked: False}"""
    now = now or datetime.datetime.now(NY)
    day = now.date().isoformat()
    t_from = last_close_time(day)
    w_from, w_to = earlier_window(day)
    try:
        H = headlines(syms, w_from, now, yahoo_from=t_from)   # Yahoo: today's only (since the last close)
    except Exception as ex:
        H = {}
        print("alert headlines:", repr(ex)[:160])
    ts = lambda n: datetime.datetime.fromisoformat((n.get("created_at") or "1970-01-01T00:00:00Z").replace("Z", "+00:00"))
    out, t0 = {}, time.time()
    for sym in syms:
        if time.time() - t0 > budget:
            out[sym] = {"checked": False}
            continue
        st = S.get(sym) or {}
        nw, _ = news_of(sym, "up", st.get("mcap_b"), E or {}, t_from, now, day, st.get("price"))
        hl = best_headline(sym, st.get("name"), [n for n in H.get(sym) or [] if ts(n) > t_from])
        if hl and weak_news(nw) and hl["kind"] not in MINOR:
            nw.update(catalyst=hl["kind"] + " (headline)", reason=f"{hl['title']} ({hl['source']} {hl['at']})", sources=[hl["url"]] + (nw.get("sources") or [])[:2])
        x = None
        if earlier_ok(nw):
            x = earlier_one(sym, st.get("name"), st.get("mcap_b"), [n for n in H.get(sym) or [] if ts(n) <= w_to], w_from, w_to, day)
            if x:
                use_earlier(nw, x)
        out[sym] = {"checked": True, "catalyst": nw["catalyst"], "reason": full_reason(nw), "url": (nw.get("sources") or [""])[0],
                    "earlier": x, "weak": weak_news(nw) and not x}
    return out


def log(cg_path, log_path):
    """the day's code grades into codegrade_log.json (one entry per day and stock, the last run of the morning wins),
    for the 1-2 week comparison with Claude's grades (outcomes come from the bars when it's evaluated)"""
    cg = json.load(open(cg_path))
    try:
        lg = json.load(open(log_path))
    except Exception:
        lg = []
    keep = {e["key"]: e for e in lg if isinstance(e, dict) and e.get("key")}
    for sym, r in cg.get("rows", {}).items():
        k = f"{cg['day']} {sym}"
        keep[k] = {"key": k, "date": cg["day"], "symbol": sym, "direction": r["direction"], "grade": r["grade"], "news": r["news"],
                   "chart": r["chart"], "catalyst": r["catalyst"], "pm_last": r.get("pm_last"), "claude": r.get("claude"), "built_at": cg["built_at"],
                   "star": r.get("star"), "trend": r.get("trend"), "group_tier": r.get("group_tier"), "stage": r.get("stage"),
                   "event": r.get("event"), "eligible": r.get("eligible")}
    json.dump(sorted(keep.values(), key=lambda e: e["key"]), open(log_path, "w"), separators=(",", ":"))
    print(len(keep), "log entries")


if __name__ == "__main__":
    if sys.argv[1] == "log":
        log(sys.argv[2], sys.argv[3])
    elif sys.argv[1] in ("live", "news"):              # news = the early runs: no grades, pmnews.json
        a = [x for x in sys.argv[2:] if not x.startswith("--asof=")]
        asof = next((x.split("=", 1)[1] for x in sys.argv if x.startswith("--asof=")), None)
        live(a[0], a[1], a[2], a[3], asof, grade=sys.argv[1] == "live")
