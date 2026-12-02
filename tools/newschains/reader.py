#!/usr/bin/env python3
"""Reader v1 for the study (test only): what a news item says, from its title + summary.

  kind    earnings / analyst / noise (insider, award to an executive, lawsuit, donation, certification ...) / takeover /
          capital (offering, buyback) / drug / demand (an order, contract, lease, supply or capacity agreement, funding award)
  topic   only for "demand": what is being bought or built (TOPICS: words that have to be in the text), each topic naming
          the chain it speaks for
  named   the big buyers named in it (NVIDIA, Microsoft, Google, a hyperscaler, an AI lab ...)
"""
import re

KINDS = [
    ("earnings", r"\b(financial results|quarter(ly)? results|reports? (first|second|third|fourth|q[1-4]|fiscal)|earnings|guidance|q[1-4] (20\d\d|results))\b"),
    ("analyst", r"\b(price target|upgrades?|downgrades?|initiates? coverage|reiterates?|(buy|outperform|overweight|neutral|sell) rating|analysts?)\b"),
    ("noise", r"\b(insider|stock sale|form 144|performance stock unit|inducement|class action|lawsuit|motion to dismiss|donat\w+|certification|recognized with|"
              r"protest\w*|appeals court|court ruling|shares (decline|rise|climb|fall|jump)|files? form)\b"),
    ("takeover", r"\b(to acquire|to be acquired|acquires?|acquisition|merger|merge|taken private|buyout|to sell)\b"),
    ("capital", r"\b(offering|private placement|pipe\b|buyback|repurchase|convertible|financing package|equity investment)\b"),
    ("drug", r"\b(fda|phase (i|ii|iii|1|2|3)\b|clinical (trial|study)|therapeutics?|biomarker|obesity medications?)\b"),
    ("demand", r"\b(contracts?|award(ed|s)?|orders?|agreements?|lease|supply|partnership|collaborat\w+|partners? with|selected by|design win|secures?|"
               r"wins?|deploy\w*|funding|invest(ing|s|ment)?|capacity|expan(ds?|sion))\b"),
]
MW = r"\b\d[\d,.]*\s?(mw|gw|megawatts?|gigawatts?)\b"
DC = r"data[- ]cent(er|re)s?|hyperscal\w+|ai (factory|factories|campus\w*|infrastructure|hosting|cloud|lab)|frontier ai|critical it load"
TOPICS = [   # (topic, chain, every one of these has to be in the text)
    ("power for an AI data center", "AI build-out", [DC, r"\bpower\b|generators?|fuel cells?|turbines?|" + MW]),
    ("AI data-center capacity (a lease or capacity deal)", "AI build-out", [DC, r"lease|capacity|hosting agreement|deployment|build-?out|" + MW]),
    ("AI chips, packaging and test", "AI build-out", [r"nvidia|tsmc|hyperscal\w+|ai asic|ai lab|openai|anthropic", r"packaging|asic|wafer|foundry|test(ing)? (equipment|systems?)|custom silicon|inference|burn-in"]),
    ("optics and networking supply", "AI build-out", [r"nvidia|hyperscal\w+|indium phosphide|optical|photonic\w*|transceivers?", r"warrants?|supply|order|agreement|partnership"]),
    ("nuclear power", "Nuclear", [r"nuclear|reactors?|\bsmr\b|x-energy|uranium", r"deal|agreement|selected|contract|supply|order"]),
    ("government money for the theme", "own theme", [r"department of (commerce|energy|defense|war)|federal funding|chips (and science )?act|u\.s\. (army|navy|air force|government)|\bdoe\b|darpa|nasa", r"award\w*|agreement|funding|contract|selected"]),
    ("a tariff or rule for the theme", "own theme", [r"tariffs?|executive order|import (duty|duties)", r".+"]),
]
BUYERS = [("NVDA", r"nvidia"), ("MSFT", r"microsoft"), ("GOOGL", r"google|alphabet"), ("AMZN", r"amazon|aws\b"), ("META", r"\bmeta\b"), ("TSM", r"tsmc"),
          ("ORCL", r"oracle"), ("SPCX", r"spacex"), ("OpenAI", r"openai"), ("Anthropic", r"anthropic"), ("a hyperscaler", r"hyperscal\w+"), ("an AI lab", r"ai lab|frontier ai")]


def kind_of(text):
    for k, rx in KINDS:
        if re.search(rx, text, re.I):
            return k
    return "other"


def read(items, own_name=""):
    """items = [[time, title, summary, ...]]: -> {"kind", "topics": [(topic, chain)], "named": [..], "title"}; the first item
    whose kind is "demand" with a topic wins, else the first "demand", else the first item"""
    best = None
    for n in items:
        text = f"{n[1]}. {n[2]}"
        k = kind_of(n[1]) if kind_of(n[1]) != "other" else kind_of(text)
        tp = [(t, c) for t, c, need in TOPICS if all(re.search(w, text, re.I) for w in need)] if k == "demand" else []
        nm = [b for b, rx in BUYERS if re.search(rx, text, re.I) and not re.search(rx, own_name or "~", re.I)] if k == "demand" else []
        r = {"kind": k, "topics": tp, "named": nm, "title": n[1]}
        rank = (k == "demand" and bool(tp), k == "demand")
        if best is None or rank > best[0]:
            best = (rank, r)
    return best[1] if best else {"kind": "none", "topics": [], "named": [], "title": ""}
