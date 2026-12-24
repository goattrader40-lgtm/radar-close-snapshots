#!/usr/bin/env python3
"""radar-tools "pmdry YYYY-MM-DD HH:MM [HH:MM ...]": the pre-market scans replayed on a morning, with and without
Yahoo's bars -> radar-data probe_pmdry.json (a test; the portal reads none of it). Made for Dec 24 2026, the morning
Yahoo's chart had no pre-market bars until the open. Run it the same day (Yahoo's 1-day chart only holds today).

For each time T:
  live scanner (radar/pmlive.py):  A  = Yahoo's bars + Alpaca, as of T          (what a normal morning saves)
                                   A' = the same as of T - 15 minutes           (Yahoo at Alpaca's cut-off)
                                   B  = no Yahoo bars: Alpaca's bars alone, as of T (the backup; no live quote in a replay)
  8:25 scan (radar/pmscan.py):     the same A and B on the close file's liquid stocks
and how B compares: the stocks it has, the pre-market change of each against A' (the same minutes: do the two
sources agree) and against A (what 15 minutes behind costs), and the 5%+ / 3%+ gappers of each.
"""
import datetime, json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)


def run(script, args, asof, no_yahoo):
    env = dict(os.environ, RADAR_TEST_ASOF=asof, GITHUB_EVENT_NAME="workflow_dispatch")
    env.pop("RADAR_TEST_NO_YAHOO_BARS", None)
    if no_yahoo:
        env["RADAR_TEST_NO_YAHOO_BARS"] = "1"
    r = subprocess.run([sys.executable, os.path.join(ROOT, "radar", script), *args], env=env, capture_output=True, text=True, cwd=ROOT)
    return r.returncode, (r.stdout.strip()[-400:] + (" | " + r.stderr.strip()[-300:] if r.stderr.strip() else ""))


def pct(xs, p):
    xs = sorted(xs)
    return round(xs[min(len(xs) - 1, int(p * len(xs)))], 2) if xs else None


def compare(a, b, big):
    """b (the backup) against a: {sym: change %} each"""
    both = [s for s in b if s in a]
    d = {s: round(b[s] - a[s], 2) for s in both}
    ad = [abs(x) for x in d.values()]
    ga, gb = {s for s in a if abs(a[s]) >= big}, {s for s in b if abs(b[s]) >= big}
    return {"in_both": len(both), "only_yahoo": len(a) - len(both), "only_backup": len(b) - len(both),
            "abs_diff_median": pct(ad, 0.5), "abs_diff_p90": pct(ad, 0.9), "abs_diff_p99": pct(ad, 0.99),
            "within_0.25": sum(1 for x in ad if x <= 0.25), "within_1": sum(1 for x in ad if x <= 1), "over_2": sum(1 for x in ad if x > 2),
            f"gappers_{big}_yahoo": len(ga), f"gappers_{big}_backup": len(gb), f"gappers_{big}_both": len(ga & gb),
            "gappers_missed_by_backup": {s: [a[s], b.get(s)] for s in sorted(ga - gb, key=lambda s: -abs(a[s]))[:25]},
            "gappers_only_in_backup": {s: [a.get(s), b[s]] for s in sorted(gb - ga, key=lambda s: -abs(b[s]))[:25]},
            "largest_diffs": {s: [a[s], b[s]] for s in sorted(d, key=lambda s: -abs(d[s]))[:15]}}


def main():
    out_p, day, times = sys.argv[1], sys.argv[2], sys.argv[3:]
    stocks, themes = "/tmp/rd/stocks.json", "/tmp/rd/themes.json"
    res = {"day": day, "built_at": datetime.datetime.now().isoformat(timespec="seconds"), "times": {}}
    for t in times:
        T = datetime.datetime.fromisoformat(f"{day}T{t}")
        lag = (T - datetime.timedelta(minutes=15)).strftime("%Y-%m-%dT%H:%M")
        asof = T.strftime("%Y-%m-%dT%H:%M")
        e = res["times"][t] = {}
        # the live scanner
        files = {}
        for key, at, noy in (("A", asof, False), ("A_lag", lag, False), ("B", asof, True)):
            p = f"/tmp/pmdry_live_{key}_{t.replace(':', '')}.json"
            if os.path.exists(p):
                os.remove(p)
            rc, msg = run("pmlive.py", [stocks, p, themes], at, noy)
            e[f"live_{key}_run"] = msg if rc == 0 else f"EXIT {rc}: {msg}"
            files[key] = json.load(open(p)) if os.path.exists(p) else None
        A, AL, B = files["A"], files["A_lag"], files["B"]
        if B:
            e["live_backup"] = {"rows": len(B["rows"]), "scanned": B["scanned"], "yahoo_bars": B.get("yahoo_bars"),
                                "vol_asof": B.get("vol_asof"), "events": len(B.get("events") or []),
                                "with_gap": sum(1 for r in B["rows"].values() if r[2] is not None)}
        if A:
            e["live_yahoo"] = {"rows": len(A["rows"]), "yahoo_bars": A.get("yahoo_bars"), "events": len(A.get("events") or [])}
        chg = lambda f: {s: r[1] for s, r in f["rows"].items()}
        if B and AL:
            e["live_backup_vs_yahoo_same_minutes"] = compare(chg(AL), chg(B), 5)
        if B and A:
            e["live_backup_vs_yahoo_now"] = compare(chg(A), chg(B), 5)
            hl = [(abs(B["rows"][s][5] / A["rows"][s][5] - 1) * 100, abs(B["rows"][s][6] / A["rows"][s][6] - 1) * 100)
                  for s in B["rows"] if s in A["rows"] and A["rows"][s][5] and A["rows"][s][6] and B["rows"][s][5] and B["rows"][s][6]]
            e["live_high_low_pct_apart"] = {"high_median": pct([x[0] for x in hl], 0.5), "high_p90": pct([x[0] for x in hl], 0.9),
                                            "low_median": pct([x[1] for x in hl], 0.5), "low_p90": pct([x[1] for x in hl], 0.9)}
            ev = lambda f: [f"{x['dir']} {x['n']}: " + ", ".join(f"{a['name']} {a['n']}/{a['of']}" for a in x["areas"]) for x in f.get("events") or []]
            e["live_events"] = {"yahoo": ev(A), "backup": ev(B)}
        # the 8:25 scan
        files = {}
        for key, noy in (("A", False), ("B", True)):
            p = f"/tmp/pmdry_scan_{key}_{t.replace(':', '')}.json"
            if os.path.exists(p):
                os.remove(p)
            rc, msg = run("pmscan.py", [p], asof, noy)
            e[f"scan_{key}_run"] = msg if rc == 0 else f"EXIT {rc}: {msg}"
            files[key] = json.load(open(p)) if os.path.exists(p) else None
        A, B = files["A"], files["B"]
        if B:
            e["scan_backup"] = {"scanned": B["scanned"], "rows_3pct": len(B["rows"]), "source": B.get("source")}
        if A:
            e["scan_yahoo"] = {"scanned": A["scanned"], "rows_3pct": len(A["rows"])}
        if A and B:
            ga, gb = {r["symbol"]: r["gap_pct"] for r in A["rows"]}, {r["symbol"]: r["gap_pct"] for r in B["rows"]}
            e["scan_3pct"] = {"both": len(set(ga) & set(gb)),
                              "yahoo_only": {s: ga[s] for s in sorted(set(ga) - set(gb), key=lambda s: -abs(ga[s]))[:30]},
                              "backup_only": {s: gb[s] for s in sorted(set(gb) - set(ga), key=lambda s: -abs(gb[s]))[:30]}}
        json.dump(res, open(out_p, "w"), indent=1)
    print(json.dumps({t: {k: v for k, v in e.items() if k.endswith("_run")} for t, e in res["times"].items()}, indent=1))


if __name__ == "__main__":
    main()
