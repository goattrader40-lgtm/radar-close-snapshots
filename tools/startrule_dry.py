#!/usr/bin/env python3
"""radar-tools "startrule": the START DAYS list built with your two numbers of Dec 25 2026 changed, next to the list as it is
-> radar-data probe_startrule.json (a test; nothing on main changes, the portal reads none of it).

Each build is the Follow-picks build (scanner/launch.py with main's setups/picks.json; the bars are fetched once), with
start_rule's "hc" (over the highest close of N sessions) and "adr" set as each case says:
  base   picks.json as it is on main                     -> must equal main's setups/launch.json (nothing changes unasked)
  hc10 / hc21   the highest close of 10 / 21 sessions
  adr5 / adr3   ADR 5% / 3% in place of the 4%
For each: the start days (symbol, date, reclaim), who left and who came against base, the START DAY alert's watch list
and its highest-close level, and whether Launches, the laggards and 3-SETUPS are the same as base.
"""
import copy, json, subprocess, sys

CASES = [("base", {}), ("hc10", {"hc": 10}), ("hc21", {"hc": 21}), ("adr5", {"adr": 5}), ("adr3", {"adr": 3})]


def build(name, extra, picks0):
    p = copy.deepcopy(picks0)
    if extra:
        p["start_rule"] = dict(p.get("start_rule") or {"rv": 0.8, "low52": 30}, **extra)
    json.dump(p, open(f"/tmp/picks_{name}.json", "w"))
    subprocess.run(["cp", "setups/launch.json", f"/tmp/launch_{name}.json"], check=True)     # as picks.yml: the evening's file is there
    r = subprocess.run([sys.executable, "scanner/launch.py", "--bars", "/tmp/bars.json.gz", "--stocks", "/tmp/rd/stocks.json", "--out", f"/tmp/launch_{name}.json",
                        "--gradelog", "/tmp/rd/gradelog.json", "--live", "/tmp/rd/live.json", "--picks", f"/tmp/picks_{name}.json"], capture_output=True, text=True)
    line = next((x for x in r.stdout.splitlines() if x.startswith("START DAYS numbers")), "")
    if r.returncode:
        return None, f"EXIT {r.returncode}: {r.stderr.strip()[-600:]}"
    return json.load(open(f"/tmp/launch_{name}.json")), line


def key_rows(d, k, f=("symbol", "date")):
    return sorted(tuple(r.get(x) for x in f) for r in d.get(k) or [])


def main():
    out_p = sys.argv[1]
    picks0 = json.load(open("setups/picks.json"))
    live = json.load(open("setups/launch.json"))
    res = {"saved_rule": picks0.get("start_rule"), "live_file_date": live.get("date"), "cases": {}}
    docs = {}
    for name, extra in CASES:
        d, line = build(name, extra, picks0)
        docs[name] = d
        e = res["cases"][name] = {"run": line}
        if d is None:
            continue
        sd = {r["symbol"]: r for r in d["start_days"]}
        e.update(date=d.get("date"), start_days=len(sd), reclaim=sum(1 for r in sd.values() if r.get("reclaim")), start_watch=len(d.get("start_watch") or {}),
                 rules={k: d["rules"].get(k) for k in ("list_start_rv", "list_start_low52", "list_start_hc", "list_start_adr")},
                 hc_days_under_rule=sum(1 for r in sd.values() if extra.get("hc") and (r.get("date_hc_days") or 0) < extra["hc"]),
                 adr_under_rule=sum(1 for r in sd.values() if extra.get("adr") and (r.get("date_adr_pct") or 0) < extra["adr"]),
                 watch_with_level=sum(1 for w in (d.get("start_watch") or {}).values() if len(w) > 10 and w[10]),
                 watch_sample={s: w for s, w in list((d.get("start_watch") or {}).items())[:3]})
        if name == "base":
            same = lambda k, f=("symbol", "date"): key_rows(d, k, f) == key_rows(live, k, f)
            e["vs_live_file"] = {"start_days_same": same("start_days"), "launches_same": same("launches"), "laggards_same": same("laggards"),
                                 "undercut_same": same("ema50_undercut"),
                                 "start_watch_same": {s: w[:10] for s, w in (d.get("start_watch") or {}).items()} == {s: w[:10] for s, w in (live.get("start_watch") or {}).items()},
                                 "setups3_same": json.dumps(d.get("setups3"), sort_keys=True) == json.dumps(live.get("setups3"), sort_keys=True),
                                 "only_live": [x for x in key_rows(live, "start_days") if x not in key_rows(d, "start_days")][:20],
                                 "only_branch": [x for x in key_rows(d, "start_days") if x not in key_rows(live, "start_days")][:20]}
            # what the page will filter on: the two new numbers of every row
            e["hc_days_counts"] = {str(n): sum(1 for r in sd.values() if (r.get("date_hc_days") or 0) >= n) for n in (5, 10, 15, 21, 42)}
            e["adr_tested_counts"] = {str(x): sum(1 for r in sd.values() if (r.get("date_adr_pct") or 0) >= x) for x in (4, 5, 6, 8)}
            e["hc21_vs_column"] = sum(1 for r in sd.values() if ((r.get("date_hc_days") or 0) >= 21) == ((r.get("date_vs_hc21_pct") or -1) > 0))
            e["rows_sample"] = [{k: r.get(k) for k in ("symbol", "date", "date_hc_days", "date_vs_hc21_pct", "adr_pct", "date_adr_pct", "reclaim")} for r in d["start_days"][:8]]
        else:
            b = docs.get("base")
            if b:
                bs = {r["symbol"]: r for r in b["start_days"]}
                row = lambda r: [r["date"], r.get("date_hc_days"), r.get("date_adr_pct"), bool(r.get("reclaim"))]
                e["left"] = {s: row(bs[s]) for s in sorted(bs) if s not in sd}
                e["came"] = {s: row(sd[s]) for s in sorted(sd) if s not in bs}
                e["other_day"] = {s: [bs[s]["date"], row(sd[s])] for s in sorted(sd) if s in bs and bs[s]["date"] != sd[s]["date"]}
                e["launches_same_as_base"] = key_rows(d, "launches") == key_rows(b, "launches") and key_rows(d, "laggards") == key_rows(b, "laggards")
                e["setups3_same_as_base"] = json.dumps(d.get("setups3"), sort_keys=True) == json.dumps(b.get("setups3"), sort_keys=True)
                e["watch_left"] = sorted(set(b.get("start_watch") or {}) - set(d.get("start_watch") or {}))[:40]
                e["watch_came"] = sorted(set(d.get("start_watch") or {}) - set(b.get("start_watch") or {}))[:40]
        json.dump(res, open(out_p, "w"), indent=1)
    print(json.dumps({n: e.get("run") for n, e in res["cases"].items()}, indent=1))


if __name__ == "__main__":
    main()
