#!/usr/bin/env python3
"""The earnings CALL, read by code (the user, Dec 11 2026, on Broadcom's report of Dec 9: "it would be great so we get call
transcript to earnings grading as well", "and we get to our code grade for gap up and downs in premarket", "if call says
bottleneck servers, it would automatically know it", "they wouldnt mention cohr or mu sometimes.. its about mapping";
"no claude it has to be through code").

Usage:
  python3 radar/calltext.py need  <earnings.json>                      how many reports wait for their call now (0 = nothing to do)
  python3 radar/calltext.py run   <earnings.json> [--max=5] [--only=SYM,SYM] [--force]
                                                                        reads the calls, writes each row's "call" and its
                                                                        read / points / why again, in place
  python3 radar/calltext.py probe <out.json> SYM [SYM ...]             the newest call of each stock, for a test

The source: the press release (SEC 8-K) has the numbers, not the call. Yahoo Finance shows each call's transcript (by
Quartr) on its own page, listed under finance.yahoo.com/quote/SYM/earnings-calls/. The page answers a browser, not a plain
script, so a real browser (Playwright's Chromium, as it comes: no disguise) opens the page and the text is read off it.
Nothing of the transcript is kept but a few short quoted sentences, like the press release's.

What is read, from MANAGEMENT's words only (the operator and the analysts' questions are left out):
  1. demand: fact-like statements, not adjectives. Strong = demand over supply / capacity, sold out, supply- or capacity-
     constrained, can't meet demand, record backlog / bookings / orders. Weak = weak / soft / slowing demand, softness,
     inventory digestion / destocking, push-outs, order cancellations, longer sales cycles, cautious customers, paused
     orders, and (Dec 18 2026) near-term headwinds: something named as affecting / weighing on demand, a headwind to
     demand or orders (not one in a comparison with last year, in basis points or from currency), a weak consumer or end
     market. A statement with "no" / "not" just before it is skipped.
     "strong" = 1+ strong statement and NO weak one; "weak" = 2+ weak statements and no strong one; both kinds in one
     call, or a single weak statement = "mixed" (the user, Dec 18 2026, on Micron's call of Dec 17: four "demand exceeds
     supply" sentences for 2027 and the CEO naming near-term headwinds, "more so in NAND versus DRAM"; the call read
     strong, the report Bullish with the memory names as winners, and MU fell 7%, SNDK 4%: "mu reading is wrong").
     -> the Earnings tab's points: strong +1, weak -1, mixed 0 (radar/earnings.py score), the pre-market code grade's
     reason and its C -> B step (radar/codegrade.py earnings_news).
  2. the other themes the call speaks about (radar/theme_words.json "themes", the press release's own rule: a theme word
     with a number, or two of its words; on a call, two such sentences) -> the Event card's "in the report" groups.
  3. what is in short supply: a sentence with a short-supply word (shortage, short supply, bottleneck, scarce, sold out,
     on allocation, lead times stretching, securing supply, prepayments; "tight" and "constrained" only in a sentence
     about supply or right next to the thing) and what a theme sells (theme_words.json "inputs": memory, optics,
     servers, power ...) -> that theme's leaders, on the Event card's "Short supply named on the call"
     line: its sellers have the pricing whatever the reporting company's own read is (Broadcom Dec 9 2026: "supply,
     wafers, memory, substrates, all been so tight" -> Memory & Storage: MU).
  4. what is WEAK, by product (soft_of; the user, Dec 18 2026, on Micron's call of Dec 17: "sndk weakness should have been
     in news read through come on its simple mapping china inventory pc and excess chinese inventory nand"): a sentence
     with a weak-demand statement and no strong one that names a product of radar/theme_words.json "products" within
     140 characters of it marks that product weak. The product after "versus" / "than" is the one NOT meant ("near-term
     demand getting impacted, and certainly more so in NAND versus DRAM" -> NAND flash, not DRAM). -> the product's
     sellers, the purest first, the reporter left out (NAND flash: SNDK, SIMO, SKHY), on the reporter's Event card and
     its News read-through card before the open: "Weak on the call: NAND flash". A warning, not a short.
A call is its report's when Yahoo dates it on the report's day or the day after. It is looked for from the report on, for
40 hours, at most 6 times; a call before the open is on Yahoo hours later, so it reaches the evening runs, not that
morning's open. Gently: at most 5 calls a run, the largest companies first, a pause between page loads, and when Yahoo
refuses a page the run stops asking (nothing is retried in the same run); the Earnings job's next run goes on.
"""
import datetime, json, os, re, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import earnings as E
import event as EV

NY = E.NY
CV = 3                       # the call rules' version: a call read under an older one is read again while its 40 hours last
                             # (2, Dec 11 2026: a cut outlook / a downturn = weak; scarce needs a supply word; "laser-focused";
                             #  3, Dec 18 2026: near-term headwinds = weak; strong and weak statements in one call = mixed)
HOURS = 40                   # a report's call is looked for this long after the report
TRIES = 6                    # ... and at most this many times
PER_RUN = 5                  # calls read in one run (the largest companies first): Yahoo answers a few page loads in a row,
PAUSE = 4.0                  # then "not found" for a while (Dec 11 2026: 5 of 6 loads in 20 seconds). So: few calls a run,
BUDGET = 240                 # seconds between loads, and the first refusal ends the run; the next run goes on
LIST = "https://finance.yahoo.com/quote/{sym}/earnings-calls/"
CALL_URL = re.compile(r"/quote/[^/]+/earnings/[A-Za-z0-9.\-]+-earnings_call-\d+\.html")
WHEN = re.compile(r"\b([A-Z][a-z]{2})[a-z]* (\d{1,2}), (20\d\d)(?:, (\d{1,2}:\d\d [AP]M))?")

NEG = re.compile(r"\b(no|not|never|without|neither|nor|absence of|hardly|rather than|instead of)\b|n't\b", re.I)
STRONG = [
    ("demand over supply", r"\bdemand\b[^.]{0,90}\b(exceed\w*|outstrip\w*|outpac\w*|ahead of|greater than|in excess of|more than)\b[^.]{0,60}\b(supply|capacity|ability to (supply|ship|deliver|build|serve))"),
    ("supply constrained", r"\b(supply|capacity)[- ]constrained\b|\bconstrained (by|on) (supply|capacity)\b"),
    ("sold out", r"\bsold[- ]out\b|\bfully (booked|allocated|sold|committed)\b"),
    ("can't meet demand", r"\b(can't|cannot|can not|unable to|not able to|couldn't|could not) (meet|keep up with|satisfy|fulfill|serve)\b[^.]{0,40}\bdemand"),
    ("record backlog", r"\brecord (backlog|bookings|orders?|order book|rpo|remaining performance obligations?)\b|\bbacklog\b[^.]{0,50}\b(a record|record high|all-time high|doubled|tripled)\b"),
]
WEAK = [
    ("weak demand", r"\b(weak|weaker|soft|softer|sluggish|muted|subdued|tepid|slowing|declining|lower|reduced)\b (customer |consumer |end[- ]market |underlying |overall )?demand\b"),
    ("weak demand", r"\bdemand\b[^.]{0,30}\b(remains?|is|was|has been|continues to be|were)\b[^.]{0,20}\b(weak|soft|sluggish|muted|subdued|challenging|challenged|under pressure)\b"),
    ("weak demand", r"\bdemand\b[^.]{0,20}\b(weaken\w+|soften\w+|slow(ed|ing|s)\b|declin\w+|deteriorat\w+)"),
    ("weak demand", r"\b(slowdown|decline|drop|deterioration|softening|pullback|weakening) in\b[^.]{0,40}\bdemand\b"),
    ("softness", r"\bsoftness\b|(?<!material )\bweakness (in|among|across)\b|\b(consumer|smartphone|handset|pc|china|end[- ]market|market|macro|demand|volume) weakness\b"),
    # near-term headwinds (Micron Dec 17 2026: export controls, data-center financing and a weak consumer named as "affecting
    # near-term demand, and certainly more so in NAND versus DRAM"; none of it counted): something named as affecting /
    # weighing on / pressuring demand, a headwind to demand or orders. Not "positively impact demand"
    ("demand under pressure", r"(?<!positively )(?<!favorably )\b(affect(s|ed|ing)|impact(s|ed|ing)|weigh(s|ed|ing) on|pressur(e|es|ed|ing)|hurt(s|ing)?|dampen(s|ed|ing)?|hold(s|ing)? back|held back)\b"
                              r" (the |our |their |near[- ]term |short[- ]term |current |customer |consumer |end[- ]market |overall |industry |unit |bit )*demand\b"),
    ("demand under pressure", r"\bdemand (is |was |has been |have been |are |were |being |getting )+(negatively |adversely )?(impacted|affected|pressured|hurt|hit)\b"),
    ("demand headwinds", r"\bheadwinds?\b[^.]{0,80}\b(demand|orders|bookings|spending)\b|\b(demand|orders|bookings|spending)\b[^.]{0,60}\bheadwinds?\b|"
                         r"\bnear[- ]term demand (headwinds?|pressures?|weakness|softness)\b"),      # with "demand": Oracle's "near-term pressure from the
                                                                                   # ramp-up of projects" (Dec 14 2026) is about margins
    # the outlook cut or missed, a downturn (RH Dec 10 2026: "falling short of the 5.5% midpoint of our guidance", "this sharp
    # and sudden downturn", "prudent to lower our expectations"; its call counted one weak statement = mixed)
    ("outlook lowered", r"\b(lower(ed|ing)?|reduc(e|ed|ing)|cut(ting)?|trimm(ed|ing)|revis(e|ed|ing) down(ward)?) (our|the|its) (full[- ]year |fiscal[- ]year |annual |quarterly |fourth[- ]quarter |q[1-4] |revenue |sales |earnings |growth |fy ?\d* ?)*(expectations?|outlook|guidance|forecasts?|targets?)\b"),
    ("short of guidance", r"\b(fell|fall|falling|fallen|came in|coming in|were|was|landed) (well |just |slightly |meaningfully )?(short of|below)\b(?:[^.]|\.\d){0,60}\b(our|the) [^.]{0,30}\b(guidance|expectations?|outlook|forecast)\b|\b(revenue|sales|demand|bookings|orders?) shortfall\b|\bshortfall in (revenue|sales|demand|bookings|orders)\b"),
    ("downturn", r"\b(sharp|sudden|abrupt|significant|severe|unexpected|steep|pronounced)( and (sharp|sudden|abrupt|unexpected))? (downturn|slowdown|deceleration|drop[- ]off|fall[- ]off)\b|\bdownturn in (our |the )?(business|demand|sales|orders|bookings|traffic|housing|the housing market)\b"),
    ("inventory digestion", r"\binventory (digestion|correction|destocking)\b|\bdestocking\b|\bdigest\w* (of )?(their |its |excess |the )?inventor"),
    ("push-outs", r"\bpush[- ]?outs?\b|\border (cancellations?|delays?)\b|\b(paus(e|ed|ing)|delay(ed|ing)|defer(red|ring)) (their |its )?(orders|spending|purchases|projects|deployments)\b"),
    ("longer sales cycles", r"\b(elongat\w+|longer|lengthen\w+|extended) (sales|deal) cycles\b"),
    ("cautious customers", r"\bcustomers? (are |remain |were |have been |became |being )?(more )?(cautious|hesitant)\b|\bbudget (scrutiny|pressure)\b"),
]
# short supply. SURE words say it by themselves; LOOSE_T words (tight, constrained) also describe other things ("tighter
# integration", "power constraints favor optics": Marvell and Credo, Dec 1 2026; "our scarcity principle": Birkenstock,
# Dec 10 2026), so they count only in a sentence about
# supply (SUPPLY) or right next to the thing named ("tight memory conditions")
SURE = re.compile(r"\bshortages?\b|\b(in )?short supply\b|\bbottlenecks?\b|\bsold[- ]out\b|\bon allocation\b|"
                  r"\ballocat(ed|ing) (supply|capacity)\b|\blead[- ]times? (have |has |are |is )?(been )?(extend|stretch|lengthen|push)\w*|"
                  r"\blong(er)? lead[- ]times?\b|\bsecur(e|ed|ing) (enough |sufficient |more |our )?(supply|capacity)\b|\b(supply )?prepayments?\b", re.I)
LOOSE_T = re.compile(r"\btight(ness|ening)?\b|\bconstrain(ed|ts?)\b|\bscarc(e|ity)\b", re.I)
NOT_THING = re.compile(r"^[- ]?focus", re.I)      # "laser-focused on ... that scarcity principle" (Birkenstock, Dec 10 2026): not a laser
SUPPLY = re.compile(r"\bsuppl(y|ies|iers?)\b|\bavailability\b|\bprocur\w+|\bsourcing\b", re.I)
EASING = re.compile(r"\beas(e|ed|es|ing)\b|\bloosen\w*|\bnormaliz\w+|\babundan\w+|\boversuppl\w+|\bexcess (supply|inventory|capacity)\b|\bimprov\w+ (supply|availability)\b", re.I)
BETWEEN = re.compile(r"^\s*((supply|supplies|markets?|conditions|availability|capacity)\s+)?((is|are|was|were|remains?|has been|have been|"
                     r"being|stays?|stayed|got|getting|so|very|still|quite|extremely|also|all)\s+)*$", re.I)


def next_to(s, t, w):
    """a loose tight word right next to the thing named: "tight memory", "memory is very tight", "lasers remain constrained";
    not "power constraints favor optics" """
    if t.end() <= w.start():
        return not s[t.end():w.start()].strip()
    return bool(BETWEEN.match(s[w.end():t.start()]))
NEAR = 140                   # the tight word and the thing named stand this close (characters)


def pick(rows, now, only=(), force=False):
    """the reports whose call is wanted now, the largest companies first"""
    out = []
    for r in rows:
        if only and r["sym"] not in only:
            continue
        if not (r.get("reported") and r.get("report_at")):
            continue
        if not force:
            c = r.get("call") or {}
            if (c.get("url") and c.get("cv") == CV) or (r.get("call_tries") or 0) >= TRIES:
                continue
            t0 = datetime.datetime.fromisoformat(r["report_at"]).replace(tzinfo=NY)
            if not (t0 <= now <= t0 + datetime.timedelta(hours=HOURS)):
                continue
        out.append(r)
    # the reports with no call yet first, then the calls read under older rules; the largest companies first in each
    return sorted(out, key=lambda r: (bool((r.get("call") or {}).get("url")), -(r.get("mcap_b") or 0)))


# ───────── the page ─────────
JS_LINKS = "() => [...document.querySelectorAll('a[href*=\"earnings_call-\"]')].map((a) => a.getAttribute('href'))"
JS_CALL = """() => {
  const tx = (e) => (e ? (e.innerText || e.textContent || '').replace(/\\s+/g, ' ').trim() : '');
  const items = [...document.querySelectorAll('div.items div.item')].map((it) => ({
    who: tx(it.querySelector('.speakerInfo span')), role: tx(it.querySelector('.speakerDesc')),
    text: [...it.children].filter((c) => c.tagName === 'P').map(tx).join(' ') }));
  const h = tx(document.querySelector('h1')) || document.title;
  const when = [...document.querySelectorAll('span')].map(tx).find((t) => /^[A-Z][a-z]{2}[a-z]* \\d{1,2}, 20\\d\\d/.test(t)) || '';
  return { title: h, when, items };
}"""


class Refused(RuntimeError):
    """Yahoo did not give the page (not found / too many requests): stop asking in this run"""


class Browser:
    """a real browser, as it comes; only the page itself is loaded (no pictures, ads or scripts: the text is in the page)"""
    n = 0

    def __init__(self):
        from playwright.sync_api import sync_playwright
        self.pw = sync_playwright().start()
        exe = os.environ.get("CALL_CHROME") or None            # a test machine's own Chromium; unset = Playwright's
        self.br = self.pw.chromium.launch(executable_path=exe) if exe else self.pw.chromium.launch()
        self.ctx = self.br.new_context(locale="en-US")
        self.ctx.route("**/*", lambda route: route.continue_() if route.request.resource_type == "document" else route.abort())
        self.page = self.ctx.new_page()

    def close(self):
        try:
            self.br.close(); self.pw.stop()
        except Exception:
            pass

    def get(self, url, js):
        if self.n:
            time.sleep(PAUSE)
        self.n += 1
        resp = self.page.goto(url, wait_until="domcontentloaded", timeout=45000)
        st = resp.status if resp else None
        if st != 200:
            raise Refused(f"HTTP {st}")
        return self.page.evaluate(js)

    def newest(self, sym):
        """the newest call's page of a stock, or None"""
        ys = sym.replace(".", "-")
        hrefs = self.get(LIST.format(sym=ys), JS_LINKS) or []
        for h in hrefs:
            m = CALL_URL.search(h or "")
            if m and f"/quote/{ys}/".lower() in m.group(0).lower():
                return "https://finance.yahoo.com" + m.group(0)
        return None

    def call(self, url):
        return self.get(url, JS_CALL)


def call_day(when):
    m = WHEN.search(when or "")
    if not m or m.group(1) not in E.MON:
        return None
    return datetime.date(int(m.group(3)), E.MON[m.group(1)], int(m.group(2))).isoformat()


# ───────── the reading (no browser: a list of {who, role, text}) ─────────
def management(items):
    """the company's own turns: not the operator, not the analysts. The company's people are the speakers heard BEFORE the
    questions start (the prepared remarks); an analyst can carry a title without the word (Toll Brothers Dec 8 2026: a
    "Director of ..." asking "if demand continues to remain soft" was read as management). A call with no question
    section found: everyone but the operator and the speakers marked as analysts"""
    turns = [i for i in items if (i.get("text") or "").strip()]
    is_op = lambda i: bool(re.match(r"operator\b", (i.get("who") or "").strip(), re.I))
    is_an = lambda i: bool(re.search(r"analyst", i.get("role") or "", re.I))
    own, found = set(), False
    for i in turns:
        if is_op(i):
            if own and re.search(r"question", i["text"], re.I):
                found = True; break
            continue
        if not is_an(i):
            own.add((i.get("who") or "").strip())
    if found and own:
        return [i for i in turns if not is_op(i) and not is_an(i) and (i.get("who") or "").strip() in own]
    return [i for i in turns if not is_op(i) and not is_an(i)]


def spoken(turns):
    """[(sentence, who)] of the turns, the boilerplate left out"""
    out = []
    for i in turns:
        who = " · ".join(x for x in ((i.get("who") or "").strip(), (i.get("role") or "").strip()) if x)
        for s in re.split(r"(?<=[a-z0-9%\)”\"])[.!?]\s+(?=[A-Z“\"$])", i["text"]):
            s = s.strip()
            if 40 <= len(s) <= 520 and not EV.BOILER.search(s):
                out.append((s if s[-1] in ".!?" else s + ".", who))
    return out


# a headwind in a comparison with last year is arithmetic, not demand (Nike Dec 17 2026: "second quarter revenues in the prior
# year included approximately 400 basis points of headwinds associated with increased wholesale shipments")
COMP = re.compile(r"\bbasis points?\b|\bbps\b|\bprior[- ]year\b|\byear[- ]ago\b|\blast year\b|\bcomparisons?\b|\bcomps?\b|\bforeign (exchange|currency)\b|\bfx\b|\bcurrency\b", re.I)


def negated(s, at):
    return bool(NEG.search(s[max(0, at - 40):at]))


def demand_of(sents, all_hits=False):
    """{"side": "strong" | "weak" | "mixed" | None, "strong": n, "weak": n, "what": the strongest statement's name, "q": [quotes]}"""
    hit, seen = {"strong": [], "weak": []}, set()
    for s, who in sents:
        key = re.sub(r"\W+", "", s.lower())[:60]
        if key in seen:                       # the same sentence said twice counts once
            continue
        seen.add(key)
        for side, pats in (("strong", STRONG), ("weak", WEAK)):
            for name, p in pats:
                m = re.search(p, s, re.I)
                if m and name == "demand headwinds" and COMP.search(s):
                    continue                  # a comparison's headwind, not demand
                if m and not negated(s, m.start()):
                    hit[side].append((name, s, who)); break
    ns, nw = len(hit["strong"]), len(hit["weak"])
    # strong only with no weak statement beside it (Dec 18 2026, Micron: 4 strong and the near-term headwinds read "strong")
    side = "strong" if ns >= 1 and nw == 0 else "weak" if nw >= 2 and ns == 0 else "mixed" if ns + nw else None
    if not side:
        return None
    lead = hit["strong"] if side == "strong" else hit["weak"] if side == "weak" else hit["strong"][:1] + hit["weak"][:1]
    order = [n for n, _ in (STRONG if side != "weak" else WEAK)]
    lead = sorted(lead, key=lambda x: order.index(x[0]) if x[0] in order else 99) if side != "mixed" else lead
    out = {"side": side, "strong": ns, "weak": nw, "what": lead[0][0],
           "q": [{"text": EV.short(s, 260), "who": who, "what": n} for n, s, who in lead[:2]]}
    if side == "mixed" and ns and nw:      # both kinds: the weak statement's name too ("demand over supply, but softness")
        out["weak_what"] = hit["weak"][0][0]
    if all_hits:                           # a test (probe): every counted statement, short
        out["hits"] = [{"side": k, "what": n, "text": EV.short(s, 200), "who": who.split(" · ")[0]} for k in ("strong", "weak") for n, s, who in hit[k]]
    return out


def tight_of(sents, W, skip=()):
    """{theme: {text, who}}: what the call says is in short supply, by what each theme sells (theme_words.json "inputs")"""
    out = {}
    for T, words in (W.get("inputs") or {}).items():
        if T in skip or not words:
            continue
        pats = [re.compile(p, re.I) for p in words]
        best = None
        for s, who in sents:
            if EASING.search(s):
                continue
            ws = [m for p in pats for m in p.finditer(s) if not NOT_THING.match(s[m.end():m.end() + 8])]
            if not ws:
                continue
            dist = lambda a, b: max(a.start(), b.start()) - min(a.end(), b.end())
            sure = [m for m in SURE.finditer(s) if not negated(s, m.start())]
            loose = [m for m in LOOSE_T.finditer(s) if not negated(s, m.start())]
            gaps = [dist(a, b) for a in sure for b in ws]
            gaps += [dist(a, b) for a in loose for b in ws if SUPPLY.search(s) or next_to(s, a, b)]
            gap = min(gaps, default=None)
            if gap is not None and gap <= NEAR and (best is None or gap < best[0]):
                best = (gap, s, who)
        if best:
            out[T] = {"text": EV.short(best[1], 260), "who": best[2]}
    return out


VERSUS = re.compile(r"\b(versus|vs\.?|than|compared (to|with)|relative to|as opposed to|unlike)\s+(the |our )?$", re.I)


def soft_of(sents, W, me=""):
    """[{"theme", "product", "stocks", "n", "text", "who"}]: the products the call names as weak (theme_words.json "products";
    the user, Dec 18 2026: Micron's call -> Sandisk). A sentence counts when it has a weak-demand statement (WEAK, not
    negated), no strong one, and the product's word within NEAR characters of the weak words; a product named right after
    "versus" / "than" is the one that is not meant. `me` (the reporter) is left out of the stocks; n = the sentences"""
    weak = [re.compile(rx, re.I) for _, rx in WEAK]
    strong = [re.compile(rx, re.I) for _, rx in STRONG]
    out = []
    for T, prods in (W.get("products") or {}).items():
        for name, spec in prods.items():
            pats = [re.compile(p, re.I) for p in spec.get("find") or []]
            best, n = None, 0
            for s, who in sents:
                hits = [m for (nm_, _), rx in zip(WEAK, weak) for m in rx.finditer(s) if not negated(s, m.start()) and not (nm_ == "demand headwinds" and COMP.search(s))]
                if not hits or any(m for rx in strong for m in rx.finditer(s) if not negated(s, m.start())):
                    continue
                ws = [m for p in pats for m in p.finditer(s) if not VERSUS.search(s[max(0, m.start() - 24):m.start()])]
                if not ws:
                    continue
                gap = min(max(a.start(), b.start()) - min(a.end(), b.end()) for a in hits for b in ws)
                if gap <= NEAR:
                    n += 1
                    if best is None or gap < best[0]:
                        best = (gap, s, who)
            stocks = [x for x in spec.get("stocks") or [] if x != me]
            if best and stocks:
                out.append({"theme": T, "product": name, "stocks": stocks, "n": n, "text": EV.short(best[1], 260), "who": best[2]})
    return sorted(out, key=lambda x: -x["n"])


def facts(page, url, own_themes, W, all_hits=False, me=""):
    """one call page -> what a row keeps of it (all_hits: a test, every counted demand statement; me: the reporter)"""
    turns = management(page.get("items") or [])
    sents = spoken(turns)
    docs = [{"text": i["text"], "kind": "earnings call", "url": url} for i in turns]
    # another theme counts as spoken about on a call with 2+ such sentences (a call is long: one sentence is a passing word;
    # Copart Dec 1 2026: one line on its "net interest income" read as Big Banks)
    themes = {T: qs for T, qs in (EV.themes_said(docs, W, tuple(own_themes)) if docs else {}).items() if len(qs) >= 2}
    out = {"url": url, "title": (page.get("title") or "")[:140], "when": (page.get("when") or "")[:40], "day": call_day(page.get("when")),
           "n": sum(len(i["text"]) for i in turns), "turns": len(turns)}
    d = demand_of(sents, all_hits)
    if d:
        out["demand"] = d
    soft = soft_of(sents, W, me)
    if soft:
        out["soft"] = soft
    if themes:
        out["themes"] = themes
    t = tight_of(sents, W, tuple(own_themes))
    if t:
        out["tight"] = t
    return out


def rescore(r):
    """the row's read again with its call in (earnings.py's own last step)"""
    rr = dict(r, move=r.get("react_move"), move_after=r.get("react_move") is not None, move_kind=r.get("react_kind"))
    r["read"], r["points"], r["why"] = E.score(rr) if r.get("reported") else (None, None, None)
    if r.get("why") and r.get("rel_src"):
        r["why"] += f" · from the {r['rel_src']}, no SEC filing yet"


def load_words():
    return json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "theme_words.json")))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    opts = {a.split("=")[0]: (a.split("=", 1)[1] if "=" in a else "1") for a in sys.argv[2:] if a.startswith("--")}
    args = [a for a in sys.argv[2:] if not a.startswith("--")]
    now = datetime.datetime.now(NY)
    W = load_words()
    if mode == "probe":
        out_p, syms = args[0], [s.upper() for s in args[1:]]
        res, b = {"built_at": now.isoformat(timespec="seconds"), "calls": {}, "errors": []}, None
        try:
            b = Browser()
            for sym in syms:
                try:
                    url = b.newest(sym)
                    if not url:
                        res["calls"][sym] = None; continue
                    pg = b.call(url)
                    res["calls"][sym] = facts(pg, url, (), W, all_hits=True, me=sym)
                except Refused as e:
                    res["errors"].append(f"{sym}: Yahoo refused the page ({e}): stopped asking"); break
                except Exception as e:
                    res["errors"].append(f"{sym}: {e!r}"[:200])
        except Exception as e:
            res["errors"].append(f"browser: {e!r}"[:200])
        finally:
            if b:
                b.close()
        json.dump(res, open(out_p, "w"), indent=1)
        print(len(res["calls"]), "asked,", sum(1 for v in res["calls"].values() if v), "read,", len(res["errors"]), "errors")
        return
    earn_p = args[0]
    doc = json.load(open(earn_p))
    only = tuple(s.upper() for s in (opts.get("--only") or "").split(",") if s)
    want = pick(doc.get("rows") or [], now, only, "--force" in opts)
    if mode == "need":
        print(len(want)); return
    if mode != "run":
        sys.exit(__doc__)
    want = want[:int(opts.get("--max") or PER_RUN)]
    if not want:
        print("calls: nothing to read"); return
    t_end, n_ok, errs, b = time.time() + BUDGET, 0, [], None
    try:
        b = Browser()
        for r in want:
            if time.time() > t_end:
                break
            try:
                url = b.newest(r["sym"])
                r["call_tries"] = (r.get("call_tries") or 0) + 1          # Yahoo answered: one look used
                if not url:
                    continue
                pg = b.call(url)
                day = call_day(pg.get("when"))
                last = EV.next_session(r["date"])
                if not day or not (r["date"] <= day <= last):              # an older quarter's call: this report's is not up yet
                    continue
                if not pg.get("items"):
                    errs.append(f"{r['sym']}: the page has no transcript"); continue
                r["call"] = dict(facts(pg, url, (r.get("themes") or "").split(" | ") if isinstance(r.get("themes"), str) else (), W, me=r["sym"]),
                                 read_at=now.isoformat(timespec="minutes"), cv=CV)
                rescore(r)
                n_ok += 1
            except Refused as e:
                errs.append(f"{r['sym']}: Yahoo refused the page ({e}): stopped asking in this run"); break
            except Exception as e:
                errs.append(f"{r['sym']}: {e!r}"[:160])
    except Exception as e:
        errs.append(f"browser: {e!r}"[:200])
    finally:
        if b:
            b.close()
    doc["call_errors"] = errs[:20]
    json.dump(doc, open(earn_p + ".tmp", "w"), separators=(",", ":"), default=str)
    os.replace(earn_p + ".tmp", earn_p)
    print(f"calls: {len(want)} wanted, {n_ok} read, {len(errs)} errors", *errs[:5], sep="\n  " if errs else " ")


if __name__ == "__main__":
    main()
