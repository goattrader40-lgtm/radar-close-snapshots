#!/usr/bin/env python3
"""Does Yahoo give an earnings calendar by day to a GitHub job? (Dec 22 2026: Nasdaq's calendar is closed to the jobs.)
The same Yahoo login as the quotes (radar/live.py Yahoo), its calendar query by day.
  python3 tools/yahoocal_probe.py <out.json> YYYY-MM-DD [YYYY-MM-DD ...]"""
import datetime, json, os, sys, urllib.parse, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "radar"))
from live import Yahoo  # noqa: E402

FIELDS = ["ticker", "companyshortname", "eventname", "startdatetime", "startdatetimetype", "epsestimate", "epsactual", "epssurprisepct"]
WATCH = {"ACN", "HUBG", "MU", "KBH", "PAYX", "KMX", "GIS", "LEN", "NKE", "FDX", "CCL", "BB", "DRI", "CTAS", "JBL", "CAG", "LW"}


def day_rows(y, day):
    nxt = (datetime.date.fromisoformat(day) + datetime.timedelta(days=1)).isoformat()
    rows, cols, total, off = [], None, None, 0
    while True:
        body = {"sortType": "ASC", "entityIdType": "earnings", "sortField": "startdatetime", "includeFields": FIELDS,
                "query": {"operator": "and", "operands": [{"operator": "gte", "operands": ["startdatetime", day]},
                                                           {"operator": "lt", "operands": ["startdatetime", nxt]},
                                                           {"operator": "eq", "operands": ["region", "us"]}]},
                "offset": off, "size": 100}
        rq = urllib.request.Request("https://query1.finance.yahoo.com/v1/finance/visualization?lang=en-US&region=US&crumb="
                                    + urllib.parse.quote(y.crumb), data=json.dumps(body).encode(),
                                    headers={"Content-Type": "application/json"})
        with y.op.open(rq, timeout=25) as r:
            res = json.load(r)["finance"]["result"][0]
        total = res.get("total")
        doc = (res.get("documents") or [{}])[0]
        cols = [c.get("id") for c in doc.get("columns") or []]
        got = doc.get("rows") or []
        rows += got
        off += 100
        if len(got) < 100 or off >= 1000:
            return cols, total, rows


out = {"at": datetime.datetime.utcnow().isoformat(timespec="seconds") + "Z", "days": {}}
try:
    y = Yahoo()
    out["login"] = bool(y.login()); out["why"] = y.why
    for day in sys.argv[2:]:
        try:
            cols, total, rows = day_rows(y, day)
            i = cols.index("ticker") if cols and "ticker" in cols else 0
            out["days"][day] = {"total": total, "rows": len(rows), "columns": cols,
                                "watch": [r for r in rows if r[i] in WATCH], "sample": rows[:4]}
        except Exception as e:
            out["days"][day] = {"error": repr(e)[:300]}
except (Exception, SystemExit) as e:
    out["error"] = repr(e)[:300]
json.dump(out, open(sys.argv[1], "w"), indent=1)
print(json.dumps(out)[:2500])
