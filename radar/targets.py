#!/usr/bin/env python3
"""The analysts' price targets after a report, counted by code (the user, Dec 18 2026, on Micron's report of Dec 17:
"mu reading is wrong"; "Yes, agreed").

Micron beat (revenue +2.3%, EPS +3.9%) and the read said Bullish, with the memory names as winners. By 8:20 the next
morning four firms had CUT their price targets (KeyBanc $1,750 -> $1,000, Needham $1,650 -> $1,100, Raymond James
$1,500 -> $990, Morgan Stanley $1,080 -> $1,000) and MU opened 7% lower. The code had those headlines and did not use them.

Usage:
  python3 radar/targets.py run   <earnings.json> [--seen=news_seen.json]     counts for every report in its window, writes
                                                                              each row's "pt" and its read / points / why
                                                                              again, in place
  python3 radar/targets.py probe <out.json> SYM=YYYY-MM-DDTHH:MM[..YYYY-MM-DDTHH:MM] [...] [--seen=news_seen.json]
                                                                              a test: the headlines since that time
  python3 radar/targets.py read  <news_seen.json> SYM "Company name"          a test on kept headlines, no web

What is read: headlines about the company, from its report to 8 PM ET of its reaction day (the session that prices the
report), that say a firm changed its price target: "KeyBanc Adjusts Price Target on Micron Technology to $1,000 From
$1,750", "Needham Maintains Buy on Micron, Lowers Price Target to $1,100", "Micron price target cut to $990 from $1,500
at Raymond James". The two figures decide (lower = a cut); with one figure or none, the verb. Each firm counts once, its
newest change. A target kept ("Maintains $1,300 Price Target") is no change.
The rule (radar/earnings.py score): PT_CUTS (3) or more firms cut and none raised = -2 on the read ("analysts: 4 target
cuts, no raise"). Raises add nothing: a target raised after a beat is the usual thing. A fact from the news, not the
stock's price: the read still never follows the price (the Event card's rule, Dec 11 2026).
The headlines: Alpaca's news API (Benzinga), Yahoo's news search (MT Newswires) and the day's kept headlines
(radar-data news_seen.json, the code grader's), as the code grader reads them. A count once made is kept on the row and
only added to: Yahoo lists a stock's newest items only.
"""
import datetime, json, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import earnings as E
import codegrade as CG

NY = E.NY
PT_CUTS = E.PT_CUTS          # the rule's number lives with the score
SHOW = 6                     # changes kept for the page's hover text
TGT = r"(?:price targets?|target prices?|price objectives?|\bPTs?\b)"
NUM = r"\$\s?(\d[\d,]*(?:\.\d+)?)"
TO_FROM = re.compile(TGT + r"[^$]{0,70}?\bto\s+" + NUM + r"\s+from\s+" + NUM, re.I)
FROM_TO = re.compile(TGT + r"[^$]{0,70}?\bfrom\s+" + NUM + r"\s+to\s+" + NUM, re.I)
ONE_TO = re.compile(TGT + r"[^$]{0,70}?\bto\s+" + NUM, re.I)
DOWN_V = r"(?:lower(?:s|ed|ing)?|cut(?:s|ting)?|reduc(?:e|es|ed|ing)|trim(?:s|med|ming)?|slash(?:es|ed|ing)?|decreas(?:e|es|ed|ing)|drop(?:s|ped)?)"
UP_V = r"(?:rais(?:e|es|ed|ing)|lift(?:s|ed|ing)?|boost(?:s|ed|ing)?|hik(?:e|es|ed|ing)|increas(?:e|es|ed|ing)|bump(?:s|ed)?|ups)"
CUT = re.compile(rf"\b{DOWN_V}\b[^,;:]{{0,45}}?{TGT}|{TGT}[^,;:]{{0,25}}?\b{DOWN_V}\b", re.I)
RAISE = re.compile(rf"\b{UP_V}\b[^,;:]{{0,45}}?{TGT}|{TGT}[^,;:]{{0,25}}?\b{UP_V}\b", re.I)
ACT = (r"(?:adjusts?|maintains?|reiterates?|reaffirms?|keeps?|lowers?|cuts?|reduces?|trims?|slashes?|raises?|lifts?|boosts?|hikes?|"
       r"increases?|upgrades?|downgrades?|initiates?|resumes?|assumes?|sees|bumps?|ups)")
FIRM_HEAD = re.compile(rf"^\s*([A-Z][\w&.'’\- ]{{1,38}}?)\s+(?i:(?:analysts?\s+)?{ACT})\b")
FIRM_TAIL = re.compile(r"\b(?:at|by)\s+([A-Z][\w&.'’\-]*(?: [A-Z&][\w&.'’\-]*){0,3})")
DROP = {"securities", "capital", "markets", "research", "analyst", "analysts", "&", "co", "co.", "llc", "inc", "inc.", "group",
        "partners", "equity", "financial", "global", "company", "and"}
ALIAS = {"bankofamerica": "bofa", "jp": "jpmorgan", "jpmorganchase": "jpmorgan", "briley": "briley", "btig": "btig"}


def money(x):
    return float(x.replace(",", ""))


def firm_key(name):
    w = [x for x in re.sub(r"[^a-z& ]", "", (name or "").lower().replace("j.p.", "jp").replace("b. riley", "briley")).split() if x not in DROP]
    k = "".join(w[:3])
    return ALIAS.get(k, k)


def parse(title, sym="", name=""):
    """one headline -> {"dir": "cut" | "raise", "old", "new", "firm"} or None (no price-target change in it)"""
    t = (title or "").strip()
    if not re.search(TGT, t, re.I):
        return None
    old = new = None
    m = TO_FROM.search(t)
    if m:
        new, old = money(m.group(1)), money(m.group(2))
    else:
        m = FROM_TO.search(t)
        if m:
            old, new = money(m.group(1)), money(m.group(2))
    if old is not None and new is not None:
        if old == new:
            return None
        d = "cut" if new < old else "raise"
    else:
        c, r = CUT.search(t), RAISE.search(t)
        if bool(c) == bool(r):                       # neither, or both ("cuts X's target, raises Y's"): not read
            return None
        d = "cut" if c else "raise"
        m1 = ONE_TO.search(t)
        new = money(m1.group(1)) if m1 else None
    firm = None
    m = FIRM_HEAD.match(t)
    if m and not re.search(TGT, m.group(1), re.I) and not (sym and CG.mentions(m.group(1), sym, name)):
        firm = m.group(1).strip()
    if not firm:
        for m in FIRM_TAIL.finditer(t):
            if not (sym and CG.mentions(m.group(1), sym, name)):
                firm = m.group(1).strip()
    return {"dir": d, "old": old, "new": new, "firm": firm}


def count(arts, sym, name, t_from, t_to):
    """{firm key: {"dir", "old", "new", "firm", "at"}}: each firm's newest change in the window"""
    out = {}
    for n in sorted(arts or [], key=lambda n: n.get("created_at") or ""):
        t = (n.get("headline") or "").strip()
        try:
            at = datetime.datetime.fromisoformat(str(n.get("created_at") or "").replace("Z", "+00:00"))
        except ValueError:
            continue
        if not t or not (t_from < at <= t_to) or CG.LIST_ART.search(t) or not CG.mentions(t, sym, name):
            continue
        p = parse(t, sym, name)
        if not p:
            continue
        key = firm_key(p["firm"]) or ("to" + str(p["new"]) if p["new"] else "unnamed")
        out[key] = dict(p, at=at.astimezone(NY).isoformat(timespec="minutes"))
    return out


def summary(firms):
    """the row's "pt": counts, the firms, and a few lines for the page's hover text"""
    cuts = [f for f in firms.values() if f["dir"] == "cut"]
    ups = [f for f in firms.values() if f["dir"] == "raise"]
    fm = lambda v: ("$" + f"{v:,.0f}") if v is not None else "?"
    line = lambda f: (f.get("firm") or "a firm") + (f" {fm(f['old'])} → {fm(f['new'])}" if f.get("old") is not None else f" to {fm(f['new'])}" if f.get("new") is not None else "")
    big = sorted(cuts, key=lambda f: (f["new"] / f["old"]) if f.get("old") and f.get("new") else 1)
    return {"cuts": len(cuts), "raises": len(ups), "firms": firms,
            "q": [line(f) for f in big[:SHOW]] + [line(f) + " (raised)" for f in ups[:max(0, SHOW - len(big))]]}


def window(r):
    """(from, to): the report's moment to 8 PM ET of its reaction day"""
    t0 = datetime.datetime.fromisoformat(r["report_at"]).replace(tzinfo=NY)
    rd = datetime.date.fromisoformat(E.reaction_day(r))
    return t0, datetime.datetime.combine(rd, datetime.time(20, 0), NY)


def pick(rows, now):
    """the reports whose window is open now"""
    out = []
    for r in rows:
        if not (r.get("reported") and r.get("report_at") and r.get("when") in ("bmo", "amc")):
            continue
        t0, t1 = window(r)
        if t0 <= now <= t1 + datetime.timedelta(hours=4):
            out.append(r)
    return out


def kept(path, syms):
    """{SYM: [items]} of the day's kept headlines (radar-data news_seen.json), any day's file: the window decides"""
    try:
        seen = json.load(open(path)).get("seen") or {}
        return {s: seen.get(s) or [] for s in syms if seen.get(s)}
    except Exception:
        return {}


def gather(syms, t_from, t_to, seen_path=None):
    """{SYM: [articles]} from Alpaca, Yahoo's search and the kept headlines"""
    A = {}
    try:
        for s, v in E.feed(syms, t_from, t_to).items():
            A.setdefault(s, []).extend(v)
    except Exception as e:
        print("targets: news feed:", repr(e)[:120])
    try:
        for s, v in CG.yahoo_headlines(syms, t_from, t_to).items():
            A.setdefault(s, []).extend(v)
    except Exception as e:
        print("targets: yahoo:", repr(e)[:120])
    for s, v in kept(seen_path, syms).items() if seen_path else ():
        A.setdefault(s, []).extend(v)
    return A


def rescore(r):
    """the row's read again with the targets in (earnings.py's own last step)"""
    rr = dict(r, move=r.get("react_move"), move_after=r.get("react_move") is not None, move_kind=r.get("react_kind"))
    r["read"], r["points"], r["why"] = E.score(rr) if r.get("reported") else (None, None, None)
    if r.get("why") and r.get("rel_src"):
        r["why"] += f" · from the {r['rel_src']}, no SEC filing yet"


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    opts = {a.split("=")[0]: (a.split("=", 1)[1] if "=" in a else "1") for a in sys.argv[2:] if a.startswith("--")}
    args = [a for a in sys.argv[2:] if not a.startswith("--")]
    now = datetime.datetime.now(NY)
    if mode == "read":                                   # a test on kept headlines: no web
        seen = json.load(open(args[0])).get("seen") or {}
        sym, name = args[1].upper(), args[2] if len(args) > 2 else ""
        f = count(seen.get(sym) or [], sym, name, now - datetime.timedelta(days=3650), now + datetime.timedelta(days=1))
        print(json.dumps(summary(f), indent=1, ensure_ascii=False))
        return
    if mode == "probe":
        out_p, res = args[0], {"built_at": now.isoformat(timespec="seconds"), "rows": {}}
        S = {}
        try:
            S = {s["symbol"]: s for s in json.load(open(opts["--stocks"]))} if opts.get("--stocks") else {}
        except Exception:
            S = {}
        for a in args[1:]:
            sym, _, span = a.partition("=")
            sym = sym.upper()
            a0, _, a1 = span.partition("..")
            t0 = datetime.datetime.fromisoformat(a0).replace(tzinfo=NY)
            t1 = datetime.datetime.fromisoformat(a1).replace(tzinfo=NY) if a1 else now
            arts = gather([sym], t0, t1, opts.get("--seen")).get(sym) or []
            f = count(arts, sym, (S.get(sym) or {}).get("name") or "", t0, t1)
            res["rows"][sym] = dict(summary(f), headlines=len(arts), window=[t0.isoformat(timespec="minutes"), t1.isoformat(timespec="minutes")])
            print(sym, len(arts), "headlines |", res["rows"][sym]["cuts"], "cuts,", res["rows"][sym]["raises"], "raises")
        json.dump(res, open(out_p, "w"), indent=1, ensure_ascii=False)
        return
    if mode != "run":
        sys.exit(__doc__)
    earn_p = args[0]
    doc = json.load(open(earn_p))
    want = pick(doc.get("rows") or [], now)
    if not want:
        print("targets: no report in its window"); return
    syms = [r["sym"] for r in want]
    A = gather(syms, min(window(r)[0] for r in want), now, opts.get("--seen"))
    n = 0
    for r in want:
        t0, t1 = window(r)
        firms = dict((r.get("pt") or {}).get("firms") or {})
        firms.update(count(A.get(r["sym"]) or [], r["sym"], r.get("name") or "", t0, min(t1, now)))
        if not firms:
            continue
        was = (r.get("pt") or {}).get("cuts"), (r.get("pt") or {}).get("raises")
        r["pt"] = summary(firms)
        rescore(r)
        n += (r["pt"]["cuts"], r["pt"]["raises"]) != was
        if r["pt"]["cuts"] >= PT_CUTS and not r["pt"]["raises"]:
            print(f"targets: {r['sym']} {r['pt']['cuts']} cuts, no raise -> {r['read']} {r['points']}")
    json.dump(doc, open(earn_p + ".tmp", "w"), separators=(",", ":"), default=str)
    os.replace(earn_p + ".tmp", earn_p)
    print(f"targets: {len(want)} reports in their window, {n} with new changes")


if __name__ == "__main__":
    main()
