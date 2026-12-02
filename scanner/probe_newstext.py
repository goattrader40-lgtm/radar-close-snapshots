#!/usr/bin/env python3
"""The news text of every gap-up, kept (the user, Dec 2 2026: the read-through has to depend on what the news or the earnings
release says: which themes, lines of business and companies). A study only: nothing live reads it. TEST BRANCH ONLY.

  python3 scanner/probe_newstext.py --bars BARS.json.gz --stocks stocks.json --out OUT.json.gz [--minutes 40]

Every gap UP of 5%+ in the launch universe (as scanner/probe_newskinds.py: $10+, 20-day $20M+ and 700K+ shares, market cap
$0.7B+ then), newest day first, with the feed's own headlines of the stock (Alpaca's history) from the close before to 9:30 AM
that morning: the title, the summary, the tickers the article is tagged with, the source and the time. A headline counts when
it is the stock's own (codegrade.mentions; no movers list, notice or opinion). tools/newschains reads the file."""
import argparse, collections, datetime, gzip, json, os, sys, time, zoneinfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "radar"))
import launch  # noqa: E402
import codegrade as G  # noqa: E402
import probe_newskinds as K  # noqa: E402

NY = zoneinfo.ZoneInfo("America/New_York")
KEEP = 6            # own headlines kept a gap


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", required=True)
    ap.add_argument("--stocks", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--minutes", type=float, default=40)
    a = ap.parse_args()
    t_end = time.time() + 60 * a.minutes
    A, groups, GS, cal, S = launch.load(a.bars, a.stocks)
    SJ = {s["symbol"]: s for s in json.load(open(a.stocks))}
    mcap = {k: v.get("mcap_b") or 0 for k, v in SJ.items()}
    pos = {d: k for k, d in enumerate(cal)}
    ev = []
    for s, ar in A.items():
        st = ar.st
        c, o = st.c, st.o
        n, last = c.size, c[-1]
        for i in range(max(ar.start, 31), n):
            gp = float(ar.gap[i])
            if not (gp >= 5) or not ar.liq_noadr[i] or not (0.7 <= mcap.get(s, 0) * c[i] / last < 2000):
                continue
            ev.append(dict(sym=s, date=st.dates[i], gap=round(gp, 1), d0=round(100 * (c[i] / o[i] - 1), 1), day=round(100 * (c[i] / c[i - 1] - 1), 1),
                           rv=round(float(ar.rv[i]), 1) if hasattr(ar, "rv") else None))
    days = collections.defaultdict(list)
    for r in ev:
        days[r["date"]].append(r)
    print(len(ev), "gap-ups on", len(days), "days")
    done = 0
    for day in sorted(days, reverse=True):                 # newest first, if the time runs out
        if time.time() > t_end:
            break
        d = datetime.date.fromisoformat(day)
        p = datetime.date.fromisoformat(cal[pos[day] - 1]) if pos.get(day, 0) > 0 else d - datetime.timedelta(days=1)
        try:
            H = K.fetch(sorted({r["sym"] for r in days[day]}), datetime.datetime(p.year, p.month, p.day, 16, 0, tzinfo=NY), datetime.datetime(d.year, d.month, d.day, 9, 30, tzinfo=NY))
        except Exception as ex:
            print("news", day, repr(ex)[:120])
            continue
        for r in days[day]:
            name, own, n_all = (SJ.get(r["sym"]) or {}).get("name"), [], 0
            for n in H.get(r["sym"]) or []:
                t = (n.get("headline") or "").strip()
                n_all += 1
                if not t or G.LIST_ART.search(t) or G.NOISE.search(t) or G.OPINION.search(t) or not G.mentions(t, r["sym"], name):
                    continue
                own.append([str(n.get("created_at") or "")[:16], t[:300], (n.get("summary") or "").strip()[:500],
                            sorted(set(n.get("symbols") or []))[:10], str(n.get("source") or "")[:30]])
            r["news"], r["n_all"] = own[:KEEP], n_all
        done += 1
    rows = [r for r in ev if "news" in r]
    out = {"made_at": datetime.datetime.now(NY).isoformat(timespec="seconds"), "gaps": len(ev), "with_news_lookup": len(rows), "days": done,
           "first": min((r["date"] for r in rows), default=None), "last": max((r["date"] for r in rows), default=None),
           "with_own_news": sum(1 for r in rows if r["news"]), "rows": rows}
    with gzip.open(a.out, "wt") as f:
        json.dump(out, f, separators=(",", ":"), default=str)
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}))


if __name__ == "__main__":
    main()
