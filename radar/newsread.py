#!/usr/bin/env python3
"""What a stock's own news says: the kind of news, what is being bought or built, the buyer it names, and whether it is a
BIG firm deal (the user, Dec 2 2026: "its all about mapping it"; "spacex deal, bloom energy deal, its a whole industry change
... if AEHR takes some kind of contract ... $50 million deal, its totally different"). radar/readthrough.py asks it; nothing
here changes a grade, a list or the News column.

  read(row, sym, mcap_b=None, heavy=False) -> {"kind", "topic", "about": [theme, ...], "named": [...], "amount", "multi", "firm", "big"}

kind    from the code's own label of the news (radar/codegrade.py: the News column): "demand" = a deal, a contract, an order,
        a lease, a supply agreement; "earnings" = a results gap that is not a miss (big when the company is a heavyweight:
        "4# test it", Dec 2 2026); anything else (a buyback, an offering, an analyst note, a takeover, a drug
        item, a leadership change, insider buying) is company-only news: no read-through
topic   for "demand", from the title and the text the row holds (TOPICS, the first that fits): what the money is for, and the
        themes that is about ("power for an AI data center" -> the power themes)
named   the big buyers in the text (NVIDIA, Microsoft, Google, SpaceX, "a hyperscaler", "an AI lab" ...), never the stock itself
big     a firm deal (an order, a contract, a lease, a supply or purchase agreement: not a partnership or a collaboration) that
        is $1B+ or 10%+ of the company's market cap when the news gives a figure ("multibillion-dollar" with no figure = $1B+:
        multi, Dec 16 2026); with no figure, the company has to be a
        heavyweight (one of its theme's 3 largest, or $25B+). Only a big deal reads through to other themes.
"""
import re

DEMAND = (r"\b(contracts?|award(ed|s)?|orders?|agreements?|leases?|supply|partnership|collaborat\w+|partners? with|selected by|design win|"
          r"secures?|wins?|deploy\w*|licens\w+)\b")
ORDER = r"\b(contracts?|award(ed|s)?|orders?|supply (agreements?|deals?)|leases?|design win|deploy\w*|purchase agreements?|licens\w+)\b"   # a firm deal, not a partnership
MULTI_B = r"\bmulti-?\s?billion\b"       # "Multibillion-Dollar Supply Deal" (WSJ on STM / AWS, Dec 16 2026): $1B+ with no figure given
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
      r"award\w*|agreement|funding|contracts?|selected|program|commitment|loans?|grants?|to fund|financing"]),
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
    if c.startswith("Government funding"):        # a US government loan / grant / commitment (codegrade, FRVO Dec 16 2026)
        return "funding"
    if c.startswith("Earnings"):
        return "earnings" if not re.search(r"miss|cut", c, re.I) else "earnings miss"
    if c.startswith(("In the news", "Filing, not classified", "Headline")) or c.startswith(NO_OWN):
        return "demand" if re.search(DEMAND, text, re.I) and not re.search(r"\binsider\b|purchases? shares|stock sale|class action|lawsuit", text, re.I) else "other"
    return c.split(" (")[0].split(":")[0].lower() or "other"


BIG_AMOUNT, BIG_SHARE = 1000.0, 0.10      # $M; share of the market cap
MONEY = re.compile(r"\$\s?([\d,]+(?:\.\d+)?)\s?(billion|million|bn|mm|[bm])\b", re.I)


def amount(text):
    """the biggest dollar figure in the text, $M, or None ("$7.2 Billion" -> 7200, "$7,200M" -> 7200)"""
    best = None
    for m in MONEY.finditer(text or ""):
        v = float(m.group(1).replace(",", "")) * (1000 if m.group(2).lower() in ("billion", "bn", "b") else 1)
        best = v if best is None or v > best else best
    return best


def read(r, sym="", text=None, mcap_b=None, heavy=False):
    text = text_of(r) if text is None else text
    k = kind_of(r, text)
    out = {"kind": k, "topic": None, "about": [], "named": [], "amount": None, "multi": False, "firm": False, "big": False}
    if k == "earnings":            # a results gap of a heavyweight speaks for its chain like a big deal (the user, Dec 2 2026: "its news?")
        out["big"] = bool(heavy)
        return out
    if k == "funding":
        # money from the government with its dollar figure: read like a firm deal by its size ($1B+ or 10%+ of the market
        # cap = big), named "government money"; it speaks for no other theme by itself (the user, Dec 16 2026, FRVO: a
        # $4.8B Department of Energy loan commitment, "not in a read through")
        out.update(topic="government money", amount=amount(text), firm=True)
        a = out["amount"]
        out["big"] = bool(a and (a >= BIG_AMOUNT or (mcap_b and a / (mcap_b * 1000) >= BIG_SHARE)))
        return out
    if k != "demand":
        return out
    for what, about, block, need in TOPICS:
        if all(re.search(w, text, re.I) for w in need):
            out.update(topic=what, about=list(about))
            break
    out["named"] = [nm for tk, nm, rx in BUYERS if tk != sym and re.search(rx, text, re.I)]
    out["amount"], out["firm"] = amount(text), bool(re.search(ORDER, text, re.I))
    out["multi"] = not out["amount"] and bool(re.search(MULTI_B, text, re.I))
    if out["firm"]:
        a = out["amount"]
        out["big"] = (a >= BIG_AMOUNT or bool(mcap_b and a / (mcap_b * 1000) >= BIG_SHARE)) if a else bool(heavy or out["multi"])
    return out


def words(rd):
    """the read in a few words for the alert and the card, or ''"""
    if rd and rd.get("kind") == "earnings":
        return "its earnings report, from one of its theme's largest stocks" if rd.get("big") else ""
    if not rd or not (rd.get("topic") or rd.get("big")):
        return ""
    amt = rd.get("amount")
    return ((rd.get("topic") or "a firm deal") + (f", ${amt / 1000:.1f}B" if amt and amt >= 1000 else f", ${amt:.0f}M" if amt else ", multibillion-dollar" if rd.get("multi") else "")
            + (", buyer named: " + ", ".join(rd["named"][:3]) if rd.get("named") else "") + ("" if rd.get("big") else " (not a big deal: its own theme only)"))
