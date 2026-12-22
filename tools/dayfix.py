#!/usr/bin/env python3
"""Repair for a morning that was scanned on a stale close (Dec 22 2026: stocks.json was as of Dec 16 until 10:02 AM, so the
pre-market tab, its read-through and the 9:20 NEWS GAPS alerts measured every gap from last week's close).

  python3 tools/dayfix.py pm <dir>       re-measures <dir>/premarket_live.json from the closes in <dir>/stocks.json (the
                                         right ones now) and rebuilds its theme events and read-through cards
  python3 tools/dayfix.py alerts <dir>   takes the pre-market news-gap alerts and the group moves out of <dir>/alerts.json
                                         (items, log, and the group keys in "sent" so a real group move can still alert),
                                         then writes the real news gaps from the repaired premarket_live.json: logged, never
                                         sent to the phone
<dir> holds stocks.json, premarket_live.json, themes.json, codegrade.json, earnings.json, events.json, launch.json,
alerts.json, premarket.json (radar-tools.yml "dayfix ..." fetches them). Prices and volumes are not touched: only what a
price is compared with."""
import datetime, json, os, subprocess, sys, zoneinfo

HERE = os.path.dirname(os.path.abspath(__file__))
RADAR = os.path.join(os.path.dirname(HERE), "radar")
sys.path.insert(0, RADAR)
NY = zoneinfo.ZoneInfo("America/New_York")


def load(d, name, default=None):
    try:
        return json.load(open(os.path.join(d, name)))
    except Exception:
        return default


def pm(d):
    import theme_event, readthrough
    doc, stocks = load(d, "premarket_live.json"), load(d, "stocks.json")
    close = {r["symbol"]: r.get("price") for r in stocks}
    rows, n, gone = doc["rows"], 0, 0
    for s in list(rows):
        row, prev = rows[s], close.get(s)
        if not prev or not row[0] or row[1] is None or row[1] <= -99:
            del rows[s]; gone += 1
            continue
        old = row[0] / (1 + row[1] / 100)                      # the close it was measured from
        first = old * (1 + row[2] / 100) if row[2] is not None else None   # the first pre-market trade
        row[1] = round((row[0] / prev - 1) * 100, 2)
        row[2] = round((first / prev - 1) * 100, 2) if first else None
        n += abs(old / prev - 1) > 0.002
    themes = load(d, "themes.json")
    try:
        doc["events"] = theme_event.find(stocks, rows, themes)
    except Exception as e:
        print("theme events:", repr(e)); doc["events"] = []
    try:
        news = load(d, "codegrade.json")
        if not news or news.get("day") != doc.get("date"):
            news = None
        doc["readthrough"], doc["reports"] = readthrough.build(
            rows, news, themes.get("themes", []) if isinstance(themes, dict) else themes, load(d, "launch.json"), stocks,
            (load(d, "earnings.json") or {}).get("rows"), load(d, "events.json"), doc.get("date") or "")
    except Exception as e:
        print("read-through:", repr(e)); doc["readthrough"], doc["reports"] = [], {"rows": [], "mixed": []}
    doc["rebased"] = {"at": datetime.datetime.now(NY).isoformat(timespec="seconds"), "rows": n, "dropped": gone,
                      "why": "the gaps re-measured from the last close (the scan ran on a stale one)"}
    json.dump(doc, open(os.path.join(d, "premarket_live.json"), "w"), separators=(",", ":"))
    up = sum(1 for r in rows.values() if r[1] >= 5); dn = sum(1 for r in rows.values() if r[1] <= -5)
    print(json.dumps({"rows": len(rows), "re-measured": n, "dropped": gone, "up 5%+": up, "down 5%+": dn,
                      "events": len(doc["events"]), "read-through cards": len(doc["readthrough"])}))


def alerts(d):
    p = os.path.join(d, "alerts.json")
    st = json.load(open(p))
    bad = lambda k: k.endswith((":newsgap", ":rtdown")) or k.startswith(("summary:newsgap", "grp:", "thm:"))
    before = len(st.get("items", []))
    out_keys = {it["key"] for it in st.get("items", []) if bad(it["key"])}
    titles = {it["title"] for it in st.get("items", []) if bad(it["key"])}
    st["items"] = [it for it in st.get("items", []) if not bad(it["key"])]
    st["log"] = [x for x in st.get("log", []) if not any(x[6:].startswith(t + ":") for t in titles)]
    st["sent"] = sorted(k for k in st.get("sent", []) if not bad(k))
    json.dump(st, open(p, "w"), indent=1)
    print(f"alerts: {before - len(st['items'])} of {before} items out ({len(out_keys)} keys), {len(st['log'])} log lines left")
    # the real news gaps of the repaired scan: logged for the portal, never sent (no NTFY_TOPIC)
    env = {k: v for k, v in os.environ.items() if k != "NTFY_TOPIC"}
    a = [sys.executable, os.path.join(RADAR, "newsgap.py"), os.path.join(d, "premarket_live.json"), os.path.join(d, "launch.json"), p,
         os.path.join(d, "codegrade.json"), os.path.join(d, "themes.json"), os.path.join(d, "stocks.json"), "--force"]
    if os.path.exists(os.path.join(d, "premarket.json")):
        a += ["--premarket", os.path.join(d, "premarket.json")]
    n0 = len(st["items"])
    r = subprocess.run(a, capture_output=True, text=True, env=env)
    print((r.stdout or r.stderr).strip()[-400:])
    st = json.load(open(p))
    when = datetime.datetime.now(NY).strftime("%H:%M")
    for it in st["items"][n0:]:                 # as of the 9:25 scan, re-measured now
        old = f"{it['time']} {it['title']}: {it['msg']}"
        it["msg"] += f" \u00b7 re-measured at {when} from the last close (the 9:20 alert used a stale one)"
        it["grouped"] = True                    # a line in the log, no pop-up, no voice
        new = f"09:25 {it['title']}: {it['msg']}"
        st["log"] = [new if x == old else x for x in st["log"]]
        it["time"] = "09:25"
    st["items"] = st["items"][n0:] + st["items"][:n0]          # in their place in the day: before the open
    k = len(st["items"]) - n0
    st["log"] = st["log"][len(st["log"]) - k:] + st["log"][:len(st["log"]) - k] if k else st["log"]
    json.dump(st, open(p, "w"), indent=1)
    print(f"alerts: {k} real news-gap lines written, {len(st['items'])} items now")


if __name__ == "__main__":
    {"pm": pm, "alerts": alerts}[sys.argv[1]](sys.argv[2])
