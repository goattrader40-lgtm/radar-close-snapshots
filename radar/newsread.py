#!/usr/bin/env python3
"""What a stock's own news says: the kind of news, what is being bought or built, and the buyer it names (the user, Dec 2
2026: the read-through has to depend on "the news or earnings release whatever the case might be that effects what themes,
lines of business and etc"). radar/readthrough.py asks it; nothing here changes a grade, a list or the News column.

  read(row, sym) -> {"kind", "topic", "about": [theme, ...], "block": name or None, "named": [buyer, ...]}

kind    from the code's own label of the news (radar/codegrade.py: the News column), so both say the same:
        "demand"   a deal, a contract, an order, a lease, a supply or capacity agreement (labels "Deal / contract",
                   "Contract / agreement"; "In the news" / an unclassified filing only when the text has those words)
        "earnings" a results gap that is not a miss (the Event card reads the big ones; no read-through here yet)
        anything else (a buyback, an offering, an analyst note, a takeover, a drug item, a leadership change, insider
        buying ...): company-only news, no read-through
topic   only for "demand", from the title and the text the row holds (TOPICS, the first that fits): what the money is for.
        "about" = the themes that topic is about, shown whatever the leader's own theme; "block" = the wider block whose
        proven followers of the leader's theme are shown too (radar/news_follow.json: 3 years of prices).
named   the big buyers in the text (NVIDIA, Microsoft, Google, SpaceX, "a hyperscaler", "an AI lab" ...), never the stock itself.
Tested on the feed's 1,285 own-news gap-ups of Apr 29 - Dec 1 2026 (tools/newschains/results_2026-12-02.txt): the first
version was right on the area in 45 of the 49 it read, and missed about 25 real deals: it is a reason line, not a signal.
"""
import re

DEMAND = (r"\b(contracts?|award(ed|s)?|orders?|agreements?|leases?|supply|partnership|collaborat\w+|partners? with|selected by|design win|"
          r"secures?|wins?|deploy\w*|licens\w+)\b")
ORDER = r"\b(contracts?|award(ed|s)?|orders?|supply agreements?|leases?|design win|deploy\w*|purchase agreements?|licens\w+)\b"   # a firm deal, not a partnership
MW = r"\b\d[\d,.]*\s?(mw|gw|megawatts?|gigawatts?)\b"
DC = r"data[- ]cent(er|re)s?|hyperscal\w+|\bai (factory|factories|campus\w*|infrastructure|hosting|cloud|lab)|frontier ai|critical it load"
DC_SITE = r"data[- ]cent(er|re)s?|hyperscal\w+|\bai (factory|factories|campus\w*)"          # the building itself
POWER = ["Data Center Power & Cooling", "Power Generation (AI Power)", "Data Center Builders & REITs", "Fuel Cells & On-site Power"]
TOPICS = [   # (what the news is, the themes it is about, the wider block, every one of these has to be in the text); the first that fits
    ("nuclear power", ["Nuclear & Uranium", "Power Generation (AI Power)"], "Nuclear and power",
     [r"nuclear|reactors?|\bsmrs?\b|uranium", r"deal|agreement|selected|contract|supply|order|approv\w+"]),
    ("AI data-center capacity (a lease or a capacity deal)", [], "AI build-out",
     [DC, r"\bleases?\b|capacity agreement|data[- ]cent(er|re) capacity|hosting agreement|\bcapacity\b.{0,40}(agreement|deal)|(agreement|deal).{0,60}\bcapacity\b"]),
    ("power for an AI data center", POWER, "AI build-out", [DC, r"\bpower\b|generators?|fuel cells?|turbines?|" + MW]),
    ("optics supply", ["Optics & CPO"], "AI build-out",
     [r"indium phosphide|optical|photonic\w*|transceivers?|\blasers?\b|co-packaged", r"supply|orders?|agreement|partnership|warrants?"]),
    ("memory supply", ["Memory & Storage"], "AI build-out",
     [r"\bdram\b|\bnand\b|\bhbm\b|\bmemory\b|flash storage", r"agreements?|supply|sold[- ]out|design win|orders?"]),
    ("chip packaging and test", ["Semi Test & Packaging"], "AI build-out",
     [r"nvidia|tsmc|ai asic|custom silicon|openai|anthropic|hyperscal\w+|data[- ]cent(er|re)", r"packaging|test(ing)? (equipment|systems?)|burn-in|wafer-level"]),
    ("AI chips", ["AI Chips & CPUs"], "AI build-out",
     [r"nvidia|tsmc|ai asic|custom silicon|openai|anthropic|hyperscal\w+|data[- ]cent(er|re)", r"\basics?\b|foundry|custom silicon|inference|\bcpus?\b|\bgpus?\b|\bchips?\b"]),
    ("an order or a deal for an AI data center", [], "AI build-out", [DC_SITE, ORDER]),
    ("government money", [], None,
     [r"department of (commerce|energy|defense|war)|federal funding|chips (and science )?act|u\.s\. (army|navy|air force|space force|government)|\bdoe\b|darpa|\bnasa\b|pentagon|missile[- ]defense",
      r"award\w*|agreement|funding|contracts?|selected|program"]),
    ("a tariff or a rule", [], None, [r"tariffs?|executive order|import dut(y|ies)", r".+"]),
]
BUYERS = [("NVDA", "NVIDIA", r"nvidia"), ("MSFT", "Microsoft", r"microsoft"), ("GOOGL", "Google", r"google|alphabet"), ("AMZN", "Amazon", r"amazon|\baws\b"),
          ("META", "Meta", r"\bmeta\b"), ("TSM", "TSMC", r"tsmc"), ("ORCL", "Oracle", r"oracle"), ("SPCX", "SpaceX", r"spacex"), ("AAPL", "Apple", r"\bapple\b"),
          ("", "OpenAI", r"openai"), ("", "Anthropic", r"anthropic"), ("", "a hyperscaler", r"hyperscal\w+"), ("", "an AI lab", r"\bai lab\b|frontier ai")]
NO_OWN = ("No company news", "Sector move", "Earlier news")


def text_of(r):
    hd = (r or {}).get("headline") or {}
    return f"{hd.get('title') or ''}. {(r or {}).get('reason') or ''}"


def kind_of(r, text=None):
    c = str((r or {}).get("catalyst") or "").strip()
    text = text_of(r) if text is None else text
    if c.startswith(("Deal / contract", "Contract / agreement")):
        return "demand"
    if c.startswith("Earnings"):
        return "earnings" if not re.search(r"miss|cut", c, re.I) else "earnings miss"
    if c.startswith(("In the news", "Filing, not classified", "Headline")) or c.startswith(NO_OWN):
        return "demand" if re.search(DEMAND, text, re.I) and not re.search(r"\binsider\b|purchases? shares|stock sale|class action|lawsuit", text, re.I) else "other"
    return c.split(" (")[0].split(":")[0].lower() or "other"


def read(r, sym="", text=None):
    text = text_of(r) if text is None else text
    k = kind_of(r, text)
    out = {"kind": k, "topic": None, "about": [], "block": None, "named": []}
    if k != "demand":
        return out
    for what, about, block, need in TOPICS:
        if all(re.search(w, text, re.I) for w in need):
            out.update(topic=what, about=list(about), block=block)
            break
    out["named"] = [nm for tk, nm, rx in BUYERS if tk != sym and re.search(rx, text, re.I)]
    return out


def words(rd):
    """the read in a few words for the alert and the card, or ''"""
    if not rd or not rd.get("topic"):
        return ""
    return rd["topic"] + (", buyer named: " + ", ".join(rd["named"][:3]) if rd.get("named") else "")
