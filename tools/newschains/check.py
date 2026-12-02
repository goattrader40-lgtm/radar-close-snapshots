#!/usr/bin/env python3
"""Check the DRAFT chains on history (the user, Dec 2 2026: "Go"; test only, nothing live reads this).

  python3 tools/newschains/check.py <dip_bars.json.gz> <themes.json> <chains_draft.json> <out.json>

A LEADER = a stock that opens 5%+ over the day before's close, $5+, on 1.5x+ its 20-day volume that day (a news / earnings gap).
An EVENT DAY of chain X = a day a stock of X is a leader. One line a day, so a big day counts once.
The RESPONSE of chain Y on X's event days = the equal-weight average of Y's stocks that are NOT leaders themselves that day
and not in the leader's own theme, after taking out the market by each chain's own beta (market = every stock, equal weight):
gap (open vs the close before), o2c (close vs open), day. "own theme" = the leader's own theme without the leader.
Also, the trade: Y's stocks that opened up 1-5% on those days, their close vs open minus the market's, against the same stocks'
gap-up 1-5% days in general (base).
"""
import gzip, json, sys
import numpy as np

GAP, PRICE, RV = 5.0, 5.0, 1.5


def stat(e):
    e = np.array([x for x in e if x is not None and not np.isnan(x)])
    if len(e) < 8:
        return None
    return {"n": int(len(e)), "mean": round(float(e.mean()), 2), "t": round(float(e.mean() / (e.std(ddof=1) / np.sqrt(len(e)))), 1),
            "up": round(float((e > 0).mean() * 100))}


def main():
    bars_p, themes_p, chains_p, out_p = sys.argv[1:5]
    d = json.load(gzip.open(bars_p))
    themes = json.load(open(themes_p))
    themes = themes.get("themes", themes) if isinstance(themes, dict) else themes
    chains = json.load(open(chains_p))["chains"]
    dates = sorted({b[0] for v in d["bars"].values() for b in v})
    di = {x: i for i, x in enumerate(dates)}
    syms = sorted(d["bars"])
    si = {s: i for i, s in enumerate(syms)}
    T, N = len(dates), len(syms)
    O, C, V = (np.full((T, N), np.nan) for _ in range(3))
    for s, v in d["bars"].items():
        for b in v:
            O[di[b[0]], si[s]], C[di[b[0]], si[s]], V[di[b[0]], si[s]] = b[1] or np.nan, b[4] or np.nan, b[5] or np.nan
    pc = np.vstack([np.full((1, N), np.nan), C[:-1]])
    R = {"gap": (O / pc - 1) * 100, "o2c": (C / O - 1) * 100, "day": (C / pc - 1) * 100}
    for m in R.values():
        m[np.abs(m) > 80] = np.nan
    av = np.full((T, N), np.nan)
    with np.errstate(all="ignore"):
        for i in range(20, T):
            av[i] = np.nanmean(V[i - 20:i], axis=0)
        mk = {k: np.nanmean(m, axis=1) for k, m in R.items()}
    lead = (R["gap"] >= GAP) & (pc >= PRICE) & (V / av >= RV)
    lead[:21] = False
    mem = {t["theme"]: [si[x] for x in (t.get("members") or "").split() if x in si] for t in themes if t.get("theme")}
    th_of = {}
    for t, v in mem.items():
        for j in v:
            th_of.setdefault(j, set()).add(t)
    cidx = {c: sorted({j for t in ts for j in mem.get(t, [])}) for c, ts in chains.items()}
    cidx = {c: v for c, v in cidx.items() if len(v) >= 3}
    names = list(cidx)

    def beta(idx, k):
        with np.errstate(all="ignore"):
            y = np.nanmean(R[k][:, idx], axis=1)
        ok = ~np.isnan(y) & ~np.isnan(mk[k])
        return float(np.cov(y[ok], mk[k][ok])[0, 1] / np.var(mk[k][ok]))
    B = {c: {k: beta(np.array(cidx[c]), k) for k in R} for c in names}
    half = 21 + (T - 21) // 2
    out = {"period": [dates[21], dates[-1]], "sessions": T - 21, "rules": {"gap": GAP, "price": PRICE, "rel_vol": RV},
           "chains": {c: {"themes": chains[c], "stocks": len(cidx[c]), "beta_day": round(B[c]["day"], 2)} for c in names}, "rows": []}
    # the base of the trade: a stock of the chain opening up 1-5% on any day, its close vs open minus the market's
    base = {}
    for c in names:
        idx = np.array(cidx[c])
        g, x = R["gap"][21:, idx], R["o2c"][21:, idx] - mk["o2c"][21:, None]
        base[c] = stat(x[(g >= 1) & (g < 5)].tolist())
    for x_ in names:
        xi = np.array(cidx[x_])
        days = [i for i in range(21, T) if lead[i, xi].any()]
        out["chains"][x_]["event_days"] = len(days)
        if len(days) < 12:
            continue
        for y_ in names:
            yi = np.array(cidx[y_])
            res = {k: [] for k in R}
            own = {k: [] for k in R}
            tr = []
            for i in days:
                L = [j for j in xi if lead[i, j]]
                top = max(L, key=lambda j: R["gap"][i, j])
                lt = set().union(*(th_of.get(j, set()) for j in L))               # the leaders' own themes
                rest = [j for j in yi if not lead[i, j] and not (th_of.get(j, set()) & lt)]
                same = [j for j in xi if not lead[i, j] and (th_of.get(j, set()) & th_of.get(top, set()))]
                for k in R:
                    with np.errstate(all="ignore"):
                        res[k].append(float(np.nanmean(R[k][i, rest]) - B[y_][k] * mk[k][i]) if len(rest) >= 2 else None)
                        if y_ == x_:
                            own[k].append(float(np.nanmean(R[k][i, same]) - B[x_][k] * mk[k][i]) if same else None)
                for j in rest:
                    if 1 <= R["gap"][i, j] < 5 and not np.isnan(R["o2c"][i, j]):
                        tr.append(float(R["o2c"][i, j] - mk["o2c"][i]))
            row = {"x": x_, "y": y_, "days": len(days), "trade": stat(tr), "trade_base": base[y_]}
            for k in R:
                row[k] = stat(res[k])
            h1 = [v for i, v in zip(days, res["day"]) if i < half]
            h2 = [v for i, v in zip(days, res["day"]) if i >= half]
            row["day_h1"], row["day_h2"] = stat(h1), stat(h2)
            if y_ == x_:
                row["own"] = {k: stat(own[k]) for k in R}
            out["rows"].append(row)
    json.dump(out, open(out_p, "w"))
    print(out["period"], len(out["rows"]), "rows")


if __name__ == "__main__":
    main()
