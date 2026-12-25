#!/usr/bin/env python3
"""radar-tools "updaydry": the 1-UPDAY list with your numbers (the boxes over that table, Dec 25 2026), dry -> radar-data
probe_upday.json + latest_dry.json (a test: nothing on main changes; the job's own checkout is written and thrown away).

  same     no number saved: a 15-session rebuild (run.py --backfill 15) with main's code and with this branch's, on the
           same bars: the four lists must be the same
  base     no number saved, a run on the scanned close: the 1-UPDAY rows get their up day's numbers, nothing else changes
  cases    your numbers saved, a run on the scanned close (option A): who leaves, who moves to another up day, who stays
  rebuild  the 15-session rebuild with the last case's numbers: every row it lists meets them
"""
import copy, json, os, subprocess, sys

CASES = [("chg6", {"chg": 6}), ("hc10", {"hc": 10}), ("hc21", {"hc": 21}), ("adr5", {"adr": 5}), ("vol1.5", {"rv": 1.5}),
         ("yours", {"rv": 1.2, "low52": 20, "hc": 9, "adr": 5})]          # "yours": the numbers on the user's START DAYS screenshot
J = lambda x: json.dumps(x, sort_keys=True)


def sh(*a, cwd=None):
    return subprocess.run(a, capture_output=True, text=True, cwd=cwd)


def reset():
    sh("git", "checkout", "--", "scanner/state.json", "setups")


def run(root, rule, *extra):
    p = os.path.join(root, "setups", "picks.json")
    d = json.load(open(p))
    d.pop("upday_rule", None)
    if rule:
        d["upday_rule"] = dict({"chg": 4, "rv": 1, "low52": 30, "hc": 0, "adr": 4}, **rule)
    json.dump(d, open(p, "w"))
    r = sh(sys.executable, os.path.join(root, "scanner", "run.py"), "--bars", "/tmp/bars.json.gz", *extra)
    out = (r.stdout.strip().splitlines() or [""])
    return r.returncode, " | ".join(x for x in out if "1-UPDAY" in x or "nothing new" in x)[-500:] + (" || " + r.stderr.strip()[-400:] if r.returncode else "")


def lists_of(root):
    st = json.load(open(os.path.join(root, "scanner", "state.json")))
    doc = json.load(open(os.path.join(root, "setups", "latest.json")))
    return st, doc


def main():
    out_p = sys.argv[1]
    res = {}
    live = json.loads(sh("git", "show", "HEAD:setups/latest.json").stdout)
    live_state = json.loads(sh("git", "show", "HEAD:scanner/state.json").stdout)
    # same: main's code vs the branch's, a 15-session rebuild without numbers
    e = res["same"] = {}
    rc, e["main_run"] = run("/tmp/mainsrc", None, "--backfill", "15")
    ms, md = lists_of("/tmp/mainsrc") if rc == 0 else (None, None)
    rc, e["branch_run"] = run(".", None, "--backfill", "15")
    bs, bd = lists_of(".") if rc == 0 else (None, None)
    if ms and bs:
        strip = lambda rows: [{k: v for k, v in r.items() if k != "up_day"} for r in rows]
        e["state_lists_same"] = J(ms["lists"]) == J(bs["lists"])
        e["latest_lists_same"] = {n: J(strip(md["lists"][n])) == J(strip(bd["lists"][n])) for n in md["lists"]}
        e["counts"] = bd.get("counts")
    json.dump(res, open(out_p, "w"), indent=1)
    reset()
    # base: no number saved, a run on the scanned close
    e = res["base"] = {}
    rc, e["run"] = run(".", None)
    if rc == 0:
        st, doc = lists_of(".")
        rows = doc["lists"]["1-UPDAY"]
        e.update(date=doc.get("date"), rows=len(rows), with_up_day=sum(1 for r in rows if r.get("up_day")), upday_rule=doc.get("upday_rule"),
                 state_lists_same=J(st["lists"]) == J(live_state["lists"]),
                 other_lists_same={n: J(doc["lists"][n]) == J(live["lists"][n]) for n in doc["lists"] if n != "1-UPDAY"},
                 rows_same_but_up_day=J([{k: v for k, v in r.items() if k != "up_day"} for r in rows]) == J(live["lists"]["1-UPDAY"]),
                 other_keys_differ=[k for k in live if k not in ("lists", "upday_rule", "made_at") and J(live[k]) != J(doc.get(k))],
                 counts={k: {str(n): sum(1 for r in rows if (r["up_day"].get(k) or 0) >= n) for n in ns}
                         for k, ns in (("chg_pct", (4, 5, 6, 8, 10)), ("rel_vol", (1.2, 1.5, 2, 3)), ("vs_low52_pct", (30, 50, 100)), ("hc_days", (5, 9, 10, 21, 42)), ("adr_pct", (4, 5, 6, 8)))},
                 sample=[dict(symbol=r["symbol"], section=r.get("section"), why=r.get("why"), up_day=r.get("up_day")) for r in rows[:6]])
        subprocess.run(["cp", "setups/latest.json", "/tmp/latest_dry.json"], check=True)
    json.dump(res, open(out_p, "w"), indent=1)
    base_rows = {r["symbol"]: r for r in (json.load(open("/tmp/latest_dry.json"))["lists"]["1-UPDAY"] if os.path.exists("/tmp/latest_dry.json") else [])}
    s3 = {r["symbol"]: r.get("source", "") + " " + str(r.get("why", "")) for r in live["lists"]["3-SETUPS"]}
    for name, rule in CASES:
        reset()
        e = res[name] = {"rule": rule}
        rc, e["run"] = run(".", rule)
        if rc:
            continue
        st, doc = lists_of(".")
        rows = {r["symbol"]: r for r in doc["lists"]["1-UPDAY"]}
        R = dict({"chg": 4, "rv": 1, "low52": 30, "hc": 0, "adr": 4}, **rule)
        ok = lambda u: (u["chg_pct"] or 0) >= R["chg"] - 0.05 and (u["rel_vol"] or 0) >= R["rv"] - 0.005 and (u["vs_low52_pct"] or 0) >= R["low52"] and (u["hc_days"] or 0) >= R["hc"]
        e.update(rows=len(rows), upday_rule=doc.get("upday_rule"), state_rule=st.get("upday_rule"),
                 left=sorted(s for s in base_rows if s not in rows), came=sorted(s for s in rows if s not in base_rows),
                 moved={s: [base_rows[s]["section"], rows[s]["section"], rows[s].get("why")] for s in sorted(rows) if s in base_rows and rows[s]["section"] != base_rows[s]["section"]},
                 rows_not_meeting_rule=[s for s, r in rows.items() if not ok(r["up_day"])][:15],
                 typing_would_show=sum(1 for r in base_rows.values() if ok(r["up_day"]) and (r["up_day"]["adr_pct"] or 0) >= R["adr"]),
                 other_lists_same={n: J(st["lists"][n]) == J(live_state["lists"][n]) for n in st["lists"] if n != "1-UPDAY"},
                 on_3setups_from_upday=sorted(s for s in base_rows if s not in rows and s in s3 and "1-UPDAY" in s3[s]),
                 changes_today=[x for x in doc.get("changes_today", []) if x["list"] == "1-UPDAY" and x["action"] == "removed" and "your 1-UPDAY numbers" in x.get("why", "")][:3])
        json.dump(res, open(out_p, "w"), indent=1)
    # rebuild: 15 sessions with the last case's numbers
    reset()
    name, rule = CASES[-1]
    e = res["rebuild_" + name] = {"rule": rule}
    rc, e["run"] = run(".", rule, "--backfill", "15")
    if rc == 0:
        st, doc = lists_of(".")
        rows = doc["lists"]["1-UPDAY"]
        R = dict({"chg": 4, "rv": 1, "low52": 30, "hc": 0, "adr": 4}, **rule)
        e.update(rows=len(rows), rows_without_numbers=res["same"].get("counts", {}).get("1-UPDAY"),
                 rows_not_meeting_rule=[[r["symbol"], r["up_day"]] for r in rows if not ((r["up_day"]["rel_vol"] or 0) >= R["rv"] and (r["up_day"]["vs_low52_pct"] or 0) >= R["low52"]
                                                                                       and (r["up_day"]["hc_days"] or 0) >= R["hc"] and ((r["up_day"]["adr_pct"] or 0) >= R["adr"]))][:15])
    reset()
    json.dump(res, open(out_p, "w"), indent=1)
    print(json.dumps({k: (v.get("run") or v.get("branch_run")) for k, v in res.items()}, indent=1))


if __name__ == "__main__":
    main()
