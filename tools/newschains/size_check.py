#!/usr/bin/env python3
"""Two checks asked by the user (Dec 2 2026: "its all about the data, what the data backs up"). Test only.
A. Does the leader's SIZE matter? Leader gap days (5%+ gap, $5+, 1.5x volume) of the AI build-out themes, split: a heavyweight
   (one of its theme's 3 largest by market cap then, or $25B+ then) vs a small one. Response: its own theme's other stocks,
   and the themes news_follow.json lists as its followers.
B. Is optics following a POWER gap, or is it just an AI-wide day? Power-chain leader days split: no other AI-block stock is a
   leader that day ("power alone") vs some are ("AI-wide").
All responses: equal-weight, the leaders themselves left out, minus beta x the market (all stocks, equal weight)."""
import gzip, json, sys
import numpy as np

bars_p, themes_p, follow_p = sys.argv[1:4]
d = json.load(gzip.open(bars_p)); th = json.load(open(themes_p)); FOL = json.load(open(follow_p))
B = d["bars"]; MC = d["market_cap"]
dates = sorted({b[0] for v in B.values() for b in v}); di = {x: i for i, x in enumerate(dates)}
syms = sorted(B); si = {s: i for i, s in enumerate(syms)}; T, N = len(dates), len(syms)
O = np.full((T, N), np.nan); C = O.copy(); V = O.copy()
for s, v in B.items():
    for b in v:
        O[di[b[0]], si[s]], C[di[b[0]], si[s]], V[di[b[0]], si[s]] = b[1] or np.nan, b[4] or np.nan, b[5] or np.nan
pc = np.vstack([np.full((1, N), np.nan), C[:-1]])
R = {"gap": (O / pc - 1) * 100, "o2c": (C / O - 1) * 100, "day": (C / pc - 1) * 100}
for m in R.values():
    m[np.abs(m) > 80] = np.nan
with np.errstate(all="ignore"):
    av = np.full((T, N), np.nan)
    for i in range(20, T):
        av[i] = np.nanmean(V[i - 20:i], axis=0)
    mk = {k: np.nanmean(m, axis=1) for k, m in R.items()}
lead = (R["gap"] >= 5) & (pc >= 5) & (V / av >= 1.5); lead[:21] = False
last = np.array([next((x for x in C[::-1, j] if not np.isnan(x)), np.nan) for j in range(N)])
mcap_now = np.array([(MC.get(s) or np.nan) / 1e9 for s in syms])
mcap = mcap_now[None, :] * pc / last[None, :]              # $B then
mem = {t["theme"]: [si[x] for x in (t.get("members") or "").split() if x in si] for t in th if t.get("theme")}
th_of = {}
for t, v in mem.items():
    for j in v:
        th_of.setdefault(j, set()).add(t)


def beta(idx, k):
    with np.errstate(all="ignore"):
        y = np.nanmean(R[k][:, idx], axis=1)
    ok = ~np.isnan(y) & ~np.isnan(mk[k])
    return float(np.cov(y[ok], mk[k][ok])[0, 1] / np.var(mk[k][ok]))


def stat(e):
    e = np.array([x for x in e if x is not None and not np.isnan(x)])
    if len(e) < 6:
        return f"n {len(e)}"
    return f"{e.mean():+.2f}% (up {100 * (e > 0).mean():.0f}% of {len(e)} days, t {e.mean() / (e.std(ddof=1) / np.sqrt(len(e))):+.1f})"


def resp(i, idx, k, bt):
    with np.errstate(all="ignore"):
        return float(np.nanmean(R[k][i, idx]) - bt * mk[k][i]) if len(idx) >= 2 else None


BLOCK = FOL["blocks"]["AI build-out"]
BT = {t: {k: beta(np.array(mem[t]), k) for k in R} for t in mem if len(mem[t]) >= 3}
print("A. SIZE OF THE LEADER (AI build-out themes, Dec 2023 - Nov 2026)")
acc = {(h, w, k): [] for h in (True, False) for w in ("own", "fol") for k in R}
for a in BLOCK:
    if a not in mem or a not in BT:
        continue
    idx = mem[a]
    for i in range(21, T):
        L = [j for j in idx if lead[i, j]]
        if not L:
            continue
        top = max(L, key=lambda j: R["gap"][i, j])
        rank = sorted(idx, key=lambda j: -(mcap[i, j] if not np.isnan(mcap[i, j]) else 0)).index(top) + 1
        heavy = rank <= 3 or (mcap[i, top] >= 25)
        rest = [j for j in idx if not lead[i, j]]
        fset = [e["theme"] for e in FOL["follow"].get(a, []) if e.get("proven") and e["theme"] in BT]
        for k in R:
            acc[(heavy, "own", k)].append(resp(i, rest, k, BT[a][k]))
            vals = [resp(i, [j for j in mem[y] if not lead[i, j] and a not in th_of.get(j, ())], k, BT[y][k]) for y in fset]
            vals = [v for v in vals if v is not None]
            acc[(heavy, "fol", k)].append(float(np.mean(vals)) if vals else None)
for h in (True, False):
    print("  heavyweight leader (top 3 of its theme or $25B+):" if h else "  small leader:")
    for w, lab in (("own", "its own theme's other stocks"), ("fol", "the follower themes")):
        print(f"     {lab:30} gap {stat(acc[(h, w, 'gap')])} | after the open {stat(acc[(h, w, 'o2c')])} | day {stat(acc[(h, w, 'day')])}")

print("\nA2. THE SAME, EVERY THEME OF THE MARKET (own theme's other stocks only)")
acc2 = {(h, k): [] for h in (True, False) for k in R}
for a in BT:
    idx = mem[a]
    for i in range(21, T):
        L = [j for j in idx if lead[i, j]]
        if not L:
            continue
        top = max(L, key=lambda j: R["gap"][i, j])
        rank = sorted(idx, key=lambda j: -(mcap[i, j] if not np.isnan(mcap[i, j]) else 0)).index(top) + 1
        heavy = rank <= 3 or (mcap[i, top] >= 25)
        rest = [j for j in idx if not lead[i, j]]
        for k in R:
            acc2[(heavy, k)].append(resp(i, rest, k, BT[a][k]))
for h in (True, False):
    print(f"  {'heavyweight' if h else 'small':12} gap {stat(acc2[(h, 'gap')])} | after the open {stat(acc2[(h, 'o2c')])} | day {stat(acc2[(h, 'day')])}")

print("\nB. A POWER-CHAIN GAP: POWER ALONE vs AN AI-WIDE DAY")
POWER = ["Fuel Cells & On-site Power", "Data Center Power & Cooling", "Power Generation (AI Power)", "Data Center Builders & REITs"]
pidx = sorted({j for t in POWER for j in mem.get(t, [])})
oth = sorted({j for t in BLOCK if t not in POWER for j in mem.get(t, [])} - set(pidx))
G = {"the other power themes": None, "Optics & CPO": mem["Optics & CPO"], "Memory & Storage": mem["Memory & Storage"], "AI Networking": mem["AI Networking"],
     "AI Servers & ODMs": mem["AI Servers & ODMs"], "AI Chips & CPUs": mem["AI Chips & CPUs"]}
BG = {g: {k: beta(np.array(v if v else pidx), k) for k in R} for g, v in G.items()}
res = {(alone, g, k): [] for alone in (True, False) for g in G for k in R}
ndays = {True: 0, False: 0}
for i in range(21, T):
    L = [j for j in pidx if lead[i, j]]
    if not L:
        continue
    n_oth = sum(1 for j in oth if lead[i, j])
    alone = n_oth == 0
    ndays[alone] += 1
    lt = set().union(*(th_of.get(j, set()) for j in L))
    for g, v in G.items():
        idx = [j for j in (v if v else pidx) if not lead[i, j] and not (th_of.get(j, set()) & lt)]
        for k in R:
            res[(alone, g, k)].append(resp(i, idx, k, BG[g][k]))
for alone in (True, False):
    print(f"  {'power alone: no other AI-block stock gapped 5%+ that day' if alone else 'AI-wide: other AI-block stocks gapped 5%+ too'} ({ndays[alone]} days)")
    for g in G:
        print(f"     {g:24} gap {stat(res[(alone, g, 'gap')])} | after the open {stat(res[(alone, g, 'o2c')])} | day {stat(res[(alone, g, 'day')])}")

print("\nC. EVERY AI-BLOCK THEME, THE LEADER'S THEME ALONE (no stock of another block theme gapped 5%+ that day) vs AI-WIDE")
allb = sorted({j for t in BLOCK for j in mem.get(t, [])})
pool = {(alone, heavy, w, k): [] for alone in (True, False) for heavy in (True, False) for w in ("own", "block") for k in R}
BB = {k: beta(np.array(allb), k) for k in R}
pair = {}
for a in BLOCK:
    if a not in BT:
        continue
    idx = mem[a]
    for i in range(21, T):
        L = [j for j in idx if lead[i, j]]
        if not L:
            continue
        others = [j for j in allb if lead[i, j] and a not in th_of.get(j, ())]
        alone = not others
        top = max(L, key=lambda j: R["gap"][i, j])
        rank = sorted(idx, key=lambda j: -(mcap[i, j] if not np.isnan(mcap[i, j]) else 0)).index(top) + 1
        heavy = rank <= 3 or (mcap[i, top] >= 25)
        rest = [j for j in idx if not lead[i, j]]
        blk = [j for j in allb if not lead[i, j] and a not in th_of.get(j, ())]
        for k in R:
            pool[(alone, heavy, "own", k)].append(resp(i, rest, k, BT[a][k]))
            pool[(alone, heavy, "block", k)].append(resp(i, blk, k, BB[k]))
        if alone:
            for y in BLOCK:
                if y != a and y in BT:
                    pair.setdefault((a, y), []).append(resp(i, [j for j in mem[y] if a not in th_of.get(j, ())], "day", BT[y]["day"]))
for alone in (True, False):
    for heavy in (True, False):
        print(f"  {'ALONE' if alone else 'AI-WIDE'}, {'heavyweight' if heavy else 'small'} leader:")
        for w, lab in (("own", "its own theme's other stocks"), ("block", "the rest of the AI block")):
            print(f"     {lab:30} gap {stat(pool[(alone, heavy, w, 'gap')])} | after the open {stat(pool[(alone, heavy, w, 'o2c')])} | day {stat(pool[(alone, heavy, w, 'day')])}")
print("\n  pairs that still hold when the leader's theme is alone (12+ days, +0.3%+, t 2+):")
for (a, y), e in sorted(pair.items()):
    e = np.array([x for x in e if x is not None and not np.isnan(x)])
    if len(e) >= 12 and e.mean() >= 0.3 and e.mean() / (e.std(ddof=1) / np.sqrt(len(e))) >= 2:
        print(f"     {a} -> {y}: {stat(e)}")
print("  alone days per leader theme:", {a: len(next(iter([v for (x, y), v in pair.items() if x == a]), [])) for a in BLOCK if a in BT})
