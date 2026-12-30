#!/usr/bin/env python3
"""What the company-release rule (codegrade.release_news) and the contract reader would have graded on the gappers of the
code-grade log (radar-data codegrade_log.json, Nov 4 2026 on), next to the logged code news grade and Claude's grade.
  python3 radar/probe_newsgrade.py <codegrade_log.json> <stocks.json> <out.json>   -> radar-data probe_newsgrade.json
Each day: the feed's headlines from the last close to 9:25 AM that day (Alpaca keeps its history; Yahoo's newest-12 list
has none, so the live run sees more releases than this replay); a logged row whose news was weak (C: no news, a sector
move, a headline, an unclassified filing) gets the release rule; a logged SEC contract gets the new contract reader."""
import collections, datetime, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import codegrade as cg

if __name__ == "__main__":
    L = json.load(open(sys.argv[1]))
    S = {r["symbol"]: r for r in json.load(open(sys.argv[2]))}
    days = collections.defaultdict(list)
    only = "dilution" in os.environ.get("CMD", "")      # "newsgrade dilution": the offering rows alone (about a minute)
    for e in L:
        if only and e.get("catalyst") not in ("Dilution / warning", "Offering / dilution"):
            continue
        days[e["date"]].append(e)
    out = {"days": len(days), "entries": len(L), "wire_items": 0, "own_releases": 0, "rows": [], "contracts": [], "errors": []}
    for day in sorted(days):
        t_from = cg.last_close_time(day)
        t_to = datetime.datetime.fromisoformat(day + "T09:25").replace(tzinfo=cg.NY)
        try:
            H = cg.alpaca_headlines([e["symbol"] for e in days[day]], t_from, t_to)
        except Exception as ex:
            out["errors"].append(day + " " + repr(ex)[:120])
            H = {}
        for e in days[day]:
            sym, d = e["symbol"], e["direction"]
            st = S.get(sym) or {}
            arts = H.get(sym) or []
            out["wire_items"] += sum(1 for n in arts if cg.is_wire(n))
            own = list(cg.own_release(sym, st.get("name"), arts))
            out["own_releases"] += bool(own)
            cat = e.get("catalyst") or ""
            weak = e.get("news") == "C" and (cat in cg.NO_NEWS or cat.endswith("(headline)") or cat.startswith(("Sector move", "Earlier news", "After earnings", "Filing, not classified", "Executive change")))
            if weak:
                nw, n = cg.release_news(sym, st.get("name"), arts, d, st.get("mcap_b"))
                if nw:
                    out["rows"].append({"date": day, "symbol": sym, "direction": d, "logged": [e.get("news"), cat, e.get("grade")], "claude": e.get("claude"),
                                        "new": [nw["news"], nw["catalyst"]], "reason": nw["reason"][:260], "title": n.get("headline"),
                                        "at": n.get("created_at"), "url": n.get("url"), "eligible": e.get("eligible"), "mcap_b": st.get("mcap_b")})
                elif own:
                    out["rows"].append({"date": day, "symbol": sym, "direction": d, "logged": [e.get("news"), cat, e.get("grade")], "claude": e.get("claude"),
                                        "new": None, "title": own[0].get("headline"), "url": own[0].get("url")})
            if cat in ("Dilution / warning", "Offering / dilution"):      # how much, at what price, what else (Dec 30 2026, SHAZ)
                try:
                    cl = cg.yahoo_bars(sym, day)[0][-1]
                    mc = st["mcap_b"] * cl / st["price"] if st.get("mcap_b") and st.get("price") else st.get("mcap_b")
                    nw, _ = cg.news_of(sym, d, mc, {}, t_from, t_to, day, cl)
                    one = {sym: dict(nw, direction=d)}
                    cg.use_headlines(one, H, S)
                    out.setdefault("dilution", []).append({"date": day, "symbol": sym, "direction": d, "close": cl, "logged": [e.get("news"), cat, e.get("grade")], "claude": e.get("claude"), "papers": {a: t[:700] for a, t in list(cg._od.items())[-3:]},
                                                           **{k: one[sym].get(k) for k in ("news", "catalyst", "reason", "flags", "dil", "also", "sources")}})
                except Exception as ex:
                    out["errors"].append(f"{day} {sym} {ex!r}"[:160])
            if "Contract" in cat or cat == "Filing, not classified":
                try:
                    nw, _ = cg.news_of(sym, d, st.get("mcap_b"), {}, t_from, t_to, day)
                    out["contracts"].append({"date": day, "symbol": sym, "direction": d, "logged": [e.get("news"), cat], "claude": e.get("claude"),
                                             "new": [nw["news"], nw["catalyst"]], "reason": nw["reason"][:300], "sources": nw["sources"][:1]})
                except Exception as ex:
                    out["errors"].append(f"{day} {sym} {ex!r}"[:160])
    json.dump(out, open(sys.argv[3], "w"), indent=1)
    print(json.dumps({k: (v if not isinstance(v, list) else len(v)) for k, v in out.items()}))
