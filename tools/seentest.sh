#!/bin/bash
# radar-tools "seentest": the kept headlines (news_seen) end to end, on test files only -> radar-data codegrade_test.json + news_seen_test.json
# run 1: the grading as now, saving what Yahoo shows to a test file; run 2: Yahoo silent, the kept headlines alone
set -e
git fetch -q --depth 1 origin +refs/heads/radar-data:refs/remotes/origin/radar-data
mkdir -p /tmp/rd /tmp/pm && for f in stocks earnings themes trend; do git show origin/radar-data:$f.json > /tmp/rd/$f.json; done
git show origin/radar-data:premarket_live.json > /tmp/rd/pmlive.json 2>/dev/null || true
echo '[]' > /tmp/pm/claude_premarket.json
python3 radar/premarket_build.py prepare premarket/latest.json /tmp/rd/stocks.json /tmp/pm 8 4 --live=/tmp/rd/pmlive.json
echo '{}' > /tmp/empty_seen.json
NEWS_SEEN=/tmp/empty_seen.json NEWS_SEEN_OUT=/tmp/news_seen_test.json python3 radar/codegrade.py live /tmp/pm/rows.json /tmp/rd/stocks.json /tmp/rd/earnings.json /tmp/run1.json ${1:+--asof=$1}
YAHOO_OFF=1 NEWS_SEEN=/tmp/news_seen_test.json python3 radar/codegrade.py live /tmp/pm/rows.json /tmp/rd/stocks.json /tmp/rd/earnings.json /tmp/run2.json ${1:+--asof=$1}
YAHOO_OFF=1 NEWS_SEEN=/tmp/empty_seen.json python3 radar/codegrade.py live /tmp/pm/rows.json /tmp/rd/stocks.json /tmp/rd/earnings.json /tmp/run3.json ${1:+--asof=$1}
python3 - <<'PY'
import json
r1, r2, r3 = (json.load(open(f"/tmp/run{i}.json")) for i in (1, 2, 3))
al = lambda x: {**x["news"], **x["rows"]}
A, B, C = al(r1), al(r2), al(r3)
pick = lambda r: [r["news"], r.get("grade"), r["catalyst"], r["reason"][:200], (r.get("headline") or {}).get("source")]
json.dump({"built_at": r1["built_at"], "stocks": len(A),
           "with_yahoo_now": {s: pick(r) for s, r in A.items()},
           "kept_only_differs_from_run1": {s: [pick(A[s]), pick(B[s])] for s in A if s in B and pick(A[s])[:3] != pick(B[s])[:3]},
           "no_yahoo_no_kept_differs_from_run1": {s: [pick(A[s]), pick(C[s])] for s in A if s in C and pick(A[s])[:3] != pick(C[s])[:3]}},
          open("/tmp/codegrade_test.json", "w"), indent=1)
s = json.load(open("/tmp/news_seen_test.json"))
print("kept:", s["day"], sum(len(v) for v in s["seen"].values()), "items", len(s["seen"]), "stocks; most:", sorted(((len(v), k) for k, v in s["seen"].items()), reverse=True)[:6])
PY
python3 radar/publish.py "kept headlines test" /tmp/codegrade_test.json /tmp/news_seen_test.json
