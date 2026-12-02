#!/usr/bin/env python3
"""Study for the news read-through chains (the user, Dec 2 2026: "Go" on steps 1 and 2 of the plan: draft the chains from the
theme list, prove each on history before it goes in). Test only: nothing live reads this.

  python3 tools/newschains/study.py <dip_bars.json.gz> <themes.json> <out.json>

An EVENT = a day a theme A has a leader: its biggest gapper opened 5%+ over the day before's close ($5+, volume that day 1.5x+
its 20-day average, so a real news / earnings gap, not a thin print). One event per (day, theme).
The RESPONSE of every other theme B that day (its stocks not in A, equal weight), each after taking out the market by B's own
beta (the market = every stock of the file, equal weight; beta over the whole period: the AI themes move 1.5-2x the market,
so a plain "beat the market" would flatter them on every up day):
  gap   B's open vs the day before's close      (what the pre-market shows)
  o2c   B's close vs its open                   (what is left to trade after the open: the user enters on the opening range)
  day   B's close vs the day before's close
For each (A, B): n events, the mean of each, the share of events with o2c > 0 and day > 0, and t = mean / (sd / sqrt(n)).
Membership is today's themes (hindsight: a stock that joined a theme this year counts for all 3 years).
"""
import gzip, json, sys
import numpy as np

GAP, PRICE, RV, MIN_N = 5.0, 5.0, 1.5, 3


def main():
    bars_p, themes_p, out_p = sys.argv[1:4]
    d = json.load(gzip.open(bars_p))
    themes = json.load(open(themes_p))
    themes = themes.get("themes", themes) if isinstance(themes, dict) else themes
    dates = sorted({b[0] for v in d["bars"].values() for b in v})
    di = {x: i for i, x in enumerate(dates)}
    syms = sorted(d["bars"])
    si = {s: i for i, s in enumerate(syms)}
    T, N = len(dates), len(syms)
    O, C, V = (np.full((T, N), np.nan) for _ in range(3))
    for s, v in d["bars"].items():
        j = si[s]
        for b in v:
            i = di[b[0]]
            O[i, j], C[i, j], V[i, j] = b[1] or np.nan, b[4] or np.nan, b[5] or np.nan
    pc = np.vstack([np.full((1, N), np.nan), C[:-1]])
    gap, o2c, day = (O / pc - 1) * 100, (C / O - 1) * 100, (C / pc - 1) * 100
    for m in (gap, o2c, day):
        m[np.abs(m) > 80] = np.nan                       # a split or a bad print
    av = np.full((T, N), np.nan)
    for i in range(20, T):
        av[i] = np.nanmean(V[i - 20:i], axis=0)
    rv = V / av
    mk = {k: np.nanmean(m, axis=1) for k, m in (("gap", gap), ("o2c", o2c), ("day", day))}
    mem = {t["theme"]: [si[x] for x in (t.get("members") or "").split() if x in si] for t in themes if t.get("theme")}
    mem = {k: v for k, v in mem.items() if len(v) >= MIN_N}
    cat = {t["theme"]: t.get("category") for t in themes}
    names = sorted(mem)

    def series(idx, m):
        return np.nanmean(m[:, idx], axis=1)

    def beta_of(y, x):
        ok = ~np.isnan(y) & ~np.isnan(x)
        return float(np.cov(y[ok], x[ok])[0, 1] / np.var(x[ok])) if ok.sum() > 50 else 1.0
    out = {"period": [dates[21], dates[-1]], "sessions": T - 21, "stocks": N, "rules": {"gap": GAP, "price": PRICE, "rel_vol": RV},
           "themes": {n: {"category": cat.get(n), "members": len(mem[n])} for n in names}, "pairs": [], "events": {}}
    # the events of each theme: day -> the leader
    ev = {}
    for a in names:
        idx = np.array(mem[a])
        g = np.where((pc[:, idx] >= PRICE) & (rv[:, idx] >= RV), gap[:, idx], np.nan)
        best = np.nanmax(np.where(np.isnan(g), -99, g), axis=1)
        days = [i for i in range(21, T) if best[i] >= GAP]
        ev[a] = {i: syms[idx[int(np.nanargmax(np.where(np.isnan(g[i]), -99, g[i])))]] for i in days}
        out["events"][a] = len(days)
    for a in names:
        days = np.array(sorted(ev[a]))
        if len(days) < 15:
            continue
        aset = set(mem[a])
        for b in names:
            idx = np.array([j for j in mem[b] if j not in aset])
            if b == a:
                continue
            if len(idx) < 2:
                continue
            row = {"a": a, "b": b, "n": int(len(days))}
            for k, m in (("gap", gap), ("o2c", o2c), ("day", day)):
                y = series(idx, m)
                ex = y - beta_of(y, mk[k]) * mk[k]
                e = ex[days]
                e = e[~np.isnan(e)]
                row[k] = round(float(e.mean()), 3)
                row[k + "_t"] = round(float(e.mean() / (e.std(ddof=1) / np.sqrt(len(e)))), 2)
                row[k + "_up"] = round(float((e > 0).mean() * 100), 1)
                row[k + "_base"] = round(float(np.nanmean(ex[21:])), 3)
            out["pairs"].append(row)
        # the theme's own other stocks (the peers), the leader left out
        idx = np.array(mem[a])
        row = {"a": a, "b": a, "n": int(len(days))}
        for k, m in (("gap", gap), ("o2c", o2c), ("day", day)):
            e = []
            for i in days:
                rest = [j for j in idx if syms[j] != ev[a][i]]
                y = np.nanmean(m[i, rest])
                yb = np.nanmean(m[:, rest], axis=1)
                e.append(y - beta_of(yb, mk[k]) * mk[k][i])
            e = np.array([x for x in e if not np.isnan(x)])
            row[k] = round(float(e.mean()), 3)
            row[k + "_t"] = round(float(e.mean() / (e.std(ddof=1) / np.sqrt(len(e)))), 2)
            row[k + "_up"] = round(float((e > 0).mean() * 100), 1)
        out["pairs"].append(row)
    json.dump(out, open(out_p, "w"))
    print(json.dumps({k: out[k] for k in ("period", "sessions", "stocks")}), len(out["pairs"]), "pairs")


if __name__ == "__main__":
    main()
