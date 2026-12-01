#!/usr/bin/env python3
"""What the news code sees for a few stocks: the SEC filings since the last close (every document, the one picked,
the start of each exhibit's text) and every headline the feed tags with the stock.
  python3 radar/probe_newsraw.py <stocks.json> <out.json> [--asof=YYYY-MM-DDTHH:MM] SYM ...   -> radar-data probe_newsraw.json"""
import datetime, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import codegrade as cg

if __name__ == "__main__":
    asof = next((x.split("=", 1)[1] for x in sys.argv if x.startswith("--asof=")), None)
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    S = {r["symbol"]: r for r in json.load(open(a[0]))}
    now = datetime.datetime.fromisoformat(asof).replace(tzinfo=cg.NY) if asof else datetime.datetime.now(cg.NY)
    day = now.date().isoformat()
    t_from = cg.last_close_time(day)
    syms = a[2:]
    try:
        H = cg.headlines(syms, t_from - datetime.timedelta(days=1), now)
    except Exception as ex:
        H = {"_error": repr(ex)[:200]}
    out = {"asof": now.isoformat(timespec="minutes"), "from": t_from.isoformat(timespec="minutes"), "stocks": {}}
    for sym in syms:
        st = S.get(sym) or {}
        o = {"name": st.get("name"), "mcap_b": st.get("mcap_b"), "themes": st.get("themes"), "group": st.get("group"),
             "industry": st.get("industry"), "filings": [], "headlines": []}
        try:
            fs = cg.filings(sym, t_from, now)
        except Exception as ex:
            fs, o["sec_error"] = [], repr(ex)[:200]
        for f in fs or []:
            row = {"form": f["form"], "items": f.get("items"), "at": f["at"].isoformat(timespec="minutes"), "base": f["base"],
                   "primary": f["primary"], "worth_reading": cg.worth_reading(f), "docs": []}
            try:
                docs = [d["name"] for d in cg.sec_get(f["base"] + "index.json")["directory"]["item"]]
            except Exception as ex:
                docs, row["index_error"] = [f["primary"]], repr(ex)[:120]
            for d in docs:
                if not d.lower().endswith((".htm", ".html", ".txt")) or "index" in d.lower():
                    continue
                try:
                    t = cg.clean(cg.sec_get(f["base"] + d, raw=True).decode("utf-8", "replace"))
                except Exception as ex:
                    t = "ERROR " + repr(ex)[:100]
                row["docs"].append({"name": d, "chars": len(t), "start": cg.tidy(t)[:1500],
                                    "money": [m.group(0) + " @" + str(m.start()) for m in re.finditer(cg.MONEY, t[:6000], re.I)][:25]})
            if cg.worth_reading(f):
                row["picked"] = cg.release_text(f)[0]
            o["filings"].append(row)
        for n in (H.get(sym) or []):
            t = n.get("headline") or ""
            o["headlines"].append({"at": n.get("created_at"), "title": t, "source": n.get("source"), "symbols": n.get("symbols"),
                                   "url": n.get("url"), "mentions": cg.mentions(t, sym, st.get("name")),
                                   "list": bool(cg.LIST_ART.search(t)), "noise": bool(cg.NOISE.search(t)),
                                   "kind": next((k for k, rx in cg.KINDS if re.search(rx, t, re.I)), "In the news")})
        if "_error" in H:
            o["headline_error"] = H["_error"]
        out["stocks"][sym] = o
    # --find=Word: every headline of the window, whatever its tags, that has the word (is the news in the feed at all?)
    word = next((x.split("=", 1)[1] for x in sys.argv if x.startswith("--find=")), None)
    if word:
        import urllib.parse, urllib.request
        hdr = {"APCA-API-KEY-ID": os.environ.get("ALPACA_KEY_ID", ""), "APCA-API-SECRET-KEY": os.environ.get("ALPACA_SECRET", "")}
        z = lambda t: t.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        tok, seen, hits = None, 0, []
        try:
            for _ in range(80):
                q = {"start": z(t_from), "end": z(now), "limit": 50, "sort": "asc", "include_content": "false"}
                if tok:
                    q["page_token"] = tok
                with urllib.request.urlopen(urllib.request.Request("https://data.alpaca.markets/v1beta1/news?" + urllib.parse.urlencode(q), headers=hdr), timeout=30) as r:
                    d = json.load(r)
                for n in d.get("news", []):
                    seen += 1
                    if re.search(word, (n.get("headline") or "") + " " + (n.get("summary") or ""), re.I):
                        hits.append({"at": n.get("created_at"), "title": n.get("headline"), "summary": (n.get("summary") or "")[:300],
                                     "source": n.get("source"), "symbols": n.get("symbols"), "url": n.get("url")})
                tok = d.get("next_page_token")
                if not tok:
                    break
        except Exception as ex:
            out["find_error"] = repr(ex)[:200]
        out["find"] = {"word": word, "headlines_read": seen, "hits": hits}
    json.dump(out, open(a[1], "w"), indent=1)
    print(json.dumps(out)[:3000])
