#!/usr/bin/env python3
"""Does Yahoo give an earnings calendar by day to a GitHub job? (Dec 22 2026: Nasdaq's calendar is closed to the jobs.)
The same Yahoo login as the quotes (radar/live.py Yahoo), its calendar query by day.
  python3 tools/yahoocal_probe.py <out.json> YYYY-MM-DD [YYYY-MM-DD ...]"""
import datetime, json, os, sys, urllib.parse, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "radar"))
from live import Yahoo  # noqa: E402

FIELDS = ["ticker", "companyshortname", "eventname", "startdatetime", "startdatetimetype", "epsestimate", "epsactual", "epssurprisepct"]
WATCH = {"ACN", "HUBG", "MU", "KBH", "PAYX", "KMX", "GIS", "LEN", "NKE", "FDX", "CCL", "BB", "DRI", "CTAS", "JBL", "CAG", "LW"}


def ask(y, body):
    rq = urllib.request.Request("https://query1.finance.yahoo.com/v1/finance/visualization?lang=en-US&region=US&crumb="
                                + urllib.parse.quote(y.crumb), data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
    with y.op.open(rq, timeout=25) as r:
        res = json.load(r)["finance"]["result"][0]
    doc = (res.get("documents") or [{}])[0]
    return [c.get("id") for c in doc.get("columns") or []], res.get("total"), doc.get("rows") or []


def variants(day):
    nxt = (datetime.date.fromisoformat(day) + datetime.timedelta(days=1)).isoformat()
    rng = [{"operator": "gte", "operands": ["startdatetime", day]}, {"operator": "lt", "operands": ["startdatetime", nxt]}]
    rng2 = [{"operator": "gte", "operands": ["startdatetime", day]}, {"operator": "lte", "operands": ["startdatetime", nxt]}]
    us = {"operator": "eq", "operands": ["region", "us"]}
    ev = {"operator": "or", "operands": [{"operator": "eq", "operands": ["eventtype", "EAD"]}, {"operator": "eq", "operands": ["eventtype", "ERA"]}]}
    F2 = ["ticker", "companyshortname", "intradaymarketcap", "eventname", "startdatetime", "startdatetimetype", "epsestimate", "epsactual", "epssurprisepct"]
    mk = lambda ent, ops, fields=FIELDS: {"sortType": "ASC", "entityIdType": ent, "sortField": "startdatetime", "includeFields": fields,
                                          "query": {"operator": "and", "operands": ops}, "offset": 0, "size": 100}
    return {"earnings + region": mk("earnings", rng + [us]), "earnings no region": mk("earnings", rng),
            "sp_earnings + region": mk("sp_earnings", rng + [us], F2), "sp_earnings + region + eventtype": mk("sp_earnings", [us, ev] + rng2, F2),
            "sp_earnings no region": mk("sp_earnings", rng, F2), "earnings + eventtype": mk("earnings", [us, ev] + rng2)}


def day_rows(y, day, name):
    rows, off = [], 0
    while True:
        body = dict(variants(day)[name], offset=off)
        cols, total, got = ask(y, body)
        rows += got
        off += 100
        if len(got) < 100 or off >= 1000:
            return cols, total, rows


out = {"at": datetime.datetime.utcnow().isoformat(timespec="seconds") + "Z", "days": {}}
try:
    y = Yahoo()
    out["login"] = bool(y.login()); out["why"] = y.why
    best, out["variants"] = None, {}
    for name, body in variants(sys.argv[2]).items():
        try:
            cols, total, rows = ask(y, body)
            out["variants"][name] = {"total": total, "rows": len(rows), "first": rows[:2]}
            if rows and not best: best = name
        except Exception as e:
            out["variants"][name] = {"error": repr(e)[:200]}
    for tk in ("ACN", "MU"):                       # one stock's own report dates
        try:
            cols, total, rows = ask(y, {"sortType": "DESC", "entityIdType": "earnings", "sortField": "startdatetime",
                                        "includeFields": ["ticker", "startdatetime", "startdatetimetype", "epsestimate", "epsactual", "epssurprisepct", "eventtype"],
                                        "query": {"operator": "eq", "operands": ["ticker", tk]}, "offset": 0, "size": 6})
            out["variants"]["one stock " + tk] = {"total": total, "columns": cols, "rows": rows}
        except Exception as e:
            out["variants"]["one stock " + tk] = {"error": repr(e)[:200]}
    out["used"] = best
    for day in sys.argv[2:] if best else []:
        try:
            cols, total, rows = day_rows(y, day, best)
            i = cols.index("ticker") if cols and "ticker" in cols else 0
            out["days"][day] = {"total": total, "rows": len(rows), "columns": cols,
                                "watch": [r for r in rows if r[i] in WATCH], "sample": rows[:4]}
        except Exception as e:
            out["days"][day] = {"error": repr(e)[:300]}
except (Exception, SystemExit) as e:
    out["error"] = repr(e)[:300]
json.dump(out, open(sys.argv[1], "w"), indent=1)
print(json.dumps(out)[:2500])
