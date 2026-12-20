#!/usr/bin/env python3
"""Each stock's Yahoo profile: its finer industry (e.g. "Banks - Regional", "Software - Infrastructure") and the start of
its business description, for building sub-groups by what the companies do (the user, Nov 3 2026).

  python3 radar/profiles.py <stocks.json> <out profiles.json> [<last week's profiles.json>] [--fill]

A stock Yahoo does not answer for keeps last week's profile (the user, Dec 11 2026: the Dec 5 refresh lost SLGN-SNPS, 36
stocks in a row, so each sat alone in a 1-stock row on the Groups list under its broad industry). The failed ones are
asked once more, one at a time, after a pause: only when 150 or fewer failed, one try each (a bigger failure is Yahoo
blocking the whole download: asking 3,000 stocks again would hold the nightly build for hours, so they keep last week's
at once). A blank industry from Yahoo keeps last week's too. Share classes go as Yahoo writes them (LEN.B -> LEN-B; before, every
LEN.B / UHAL.B / GEF.B had no profile). --fill: fetch only the stocks last week's file lacks (a quick repair).
"""
import concurrent.futures as cf, datetime, json, sys, time, urllib.parse, zoneinfo
sys.path.insert(0, __file__.rsplit("/", 1)[0])
from live import Yahoo

NY = zoneinfo.ZoneInfo("America/New_York")
RETRY_MAX = 150        # the second pass asks again only when this many stocks or fewer failed


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    fill = "--fill" in sys.argv
    syms = sorted({r["symbol"] for r in json.load(open(args[0]))})
    prev = {}
    if len(args) > 2:
        try:
            prev = json.load(open(args[2]))["rows"]
        except Exception:
            prev = {}
    y = Yahoo()
    if not y.login():
        sys.exit("could not get a Yahoo crumb")

    def one(s, tries=3):
        url = (f"https://query2.finance.yahoo.com/v10/finance/quoteSummary/{urllib.parse.quote(s.replace('/', '-').replace('.', '-'))}"
               f"?modules=assetProfile&crumb={urllib.parse.quote(y.crumb)}")
        for attempt in range(tries):
            try:
                p = json.loads(y.get(url))["quoteSummary"]["result"][0].get("assetProfile") or {}
                return s, {"industry": p.get("industry"), "sector": p.get("sector"), "about": (p.get("longBusinessSummary") or "")[:700]}
            except Exception:
                if attempt + 1 < tries: time.sleep(2 * (attempt + 1))
        return s, None

    ask = [s for s in syms if not (fill and (prev.get(s) or {}).get("industry"))]
    rows = {s: prev[s] for s in syms if fill and (prev.get(s) or {}).get("industry")}
    with cf.ThreadPoolExecutor(6) as pool:
        rows.update({s: v for s, v in pool.map(one, ask) if v})
    failed = [s for s in ask if s not in rows]
    retried = 0
    if failed and len(failed) <= RETRY_MAX:           # a burst of failures (rate limit, expired crumb): once more, slowly
        time.sleep(30)
        y.fresh()                                     # a new login, not the day's saved one (radar/live.py Yahoo)
        for s in failed:
            _, v = one(s, tries=1); retried += 1
            if v: rows[s] = v
    kept = 0
    for s in syms:                                    # still nothing, or a blank industry: last week's profile
        if (prev.get(s) or {}).get("industry") and not (rows.get(s) or {}).get("industry"):
            rows[s] = prev[s]; kept += 1
        elif s not in rows and prev.get(s):
            rows[s] = prev[s]; kept += 1
    json.dump({"built_at": datetime.datetime.now(NY).isoformat(timespec="seconds"), "rows": rows}, open(args[1], "w"), separators=(",", ":"))
    print(json.dumps({"symbols": len(syms), "asked": len(ask), "failed_first_pass": len(failed), "asked_again": retried, "kept_last_week": kept,
                      "with_profile": len(rows), "with_industry": sum(1 for v in rows.values() if v["industry"])}))


if __name__ == "__main__":
    main()
