#!/usr/bin/env python3
"""Study (test only; the user, Dec 1 2026: "sub tab in ep list and alert inside ep box for hve stocks ... our stock liquidity
stays same"; "it doenst have to be gap day"; "hve/hv1/hvipo"; the off rule: "agree or maybe its bodys low ... you need run
tests see which is more durable"; example: SHAZ Nov 30 2026).

The volume tags, as published (TradingView "Highest Volume Ever"): an UP day whose volume is over every earlier day of
  HVE    the stock's whole history, the first day (the IPO day) included
  HVIPO  the whole history but the first day; only for a stock listed under a year (250 sessions); not when HVE
  HV1    the 250 sessions before; only for a stock listed a year or more; not when HVE
One tag a day, the strongest. The whole history comes from Yahoo (range=max, daily, split-adjusted like the scan's bars);
the liquidity, the EMAs and the ADR are the scan's own (launch.load on the 2-year bars), so only the 2 years are studied.

  counts     how many tagged days a year and a day, by tag and by the size of the up day
  outcomes   how they ran (20%+ within 10 / 20 sessions, failed = a close under the day's low within 5), by tag, by the size
             of the day, with / without the 1-EP/GAP shape, over / under the 50 EMA, next to plain 4%+ up days on 1x+ volume
  exits      the off rules side by side on the same days: a close under the day's low, under the body's low, under the
             close of the day before, 2 closes in a row under the 50 EMA (the 1-EP/GAP rule)
  ask        the asked stock-days with their numbers; latest = the newest tagged days, to check on the charts

  python3 scanner/probe_hve.py --bars BARS.json.gz --stocks stocks.json --out OUT.json
"""
import argparse, concurrent.futures as cf, datetime, json, os, sys, time, urllib.error, urllib.parse, urllib.request, zoneinfo
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import launch  # noqa: E402

NY = zoneinfo.ZoneInfo("America/New_York")
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"
YEAR = 250
ASK = [("SHAZ", "2026-11-30"), ("SHAZ", "2026-11-17")]
HOLD = 60                 # the exits are followed this many sessions


def history(sym):
    """(dates, volumes) of the stock's whole daily history, or None"""
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym.replace('/', '-').replace('.', '-'))}?period1=0&period2={int(time.time())}&interval=1d&includePrePost=false"   # range=max serves monthly bars for an old stock
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=40) as r:
                res = json.load(r)["chart"]["result"][0]
            q = res["indicators"]["quote"][0]
            ds, vs = [], []
            for t, c, v in zip(res.get("timestamp") or [], q.get("close") or [], q.get("volume") or []):
                if c is None:
                    continue
                d = datetime.datetime.fromtimestamp(t, NY).date().isoformat()
                if ds and ds[-1] == d:
                    vs[-1] = float(v or 0)
                else:
                    ds.append(d)
                    vs.append(float(v or 0))
            if len(ds) < 30:
                return sym, None
            gaps = sorted((datetime.date.fromisoformat(b) - datetime.date.fromisoformat(a_)).days for a_, b in zip(ds, ds[1:]))
            if gaps[int(0.9 * len(gaps))] > 5:           # not daily bars: don't judge a record on them
                return sym, None
            return sym, (ds, np.array(vs))
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return sym, None
            time.sleep(3 * (attempt + 1))
        except Exception:
            time.sleep(3 * (attempt + 1))
    return sym, None


def records(fv):
    """per bar j of the whole history: the highest volume before it (all, all but the first day, the 250 sessions before)"""
    n = fv.size
    cm = np.maximum.accumulate(fv)
    rec_all = np.concatenate(([np.inf], cm[:-1]))
    rec_ipo = np.full(n, np.inf)
    if n > 2:
        rec_ipo[2:] = np.maximum.accumulate(fv[1:])[:-1]
    rec_1y = np.full(n, np.inf)
    if n > YEAR:
        win = np.lib.stride_tricks.sliding_window_view(fv, YEAR).max(axis=1)      # win[k] = max(fv[k:k+250])
        rec_1y[YEAR:] = win[:n - YEAR]
    return rec_all, rec_ipo, rec_1y


def tag_of(j, v, rec):
    if j < 20 or v <= 0:
        return None
    if v > rec[0][j]:
        return "HVE"
    if j < YEAR:
        return "HVIPO" if v > rec[1][j] else None
    return "HV1" if v > rec[2][j] else None


def outcome(a, i):
    c, h, l = a.st.c, a.st.h, a.st.l
    if i + 20 >= c.size:
        return None
    c0 = c[i]
    return dict(w10=c[i + 10] > c0, r10_10=h[i + 1:i + 11].max() >= 1.1 * c0, r20_10=h[i + 1:i + 11].max() >= 1.2 * c0,
                r20_20=h[i + 1:i + 21].max() >= 1.2 * c0, f5=any(c[k] < l[i] for k in range(i + 1, i + 6)), ret20=100 * (c[i + 20] / c0 - 1))


def summ(A, keys):
    rows = [r for r in (outcome(A[s], i) for s, i in keys) if r]
    n = len(rows)
    if not n:
        return dict(all=len(keys), n=0)
    pc = lambda k: round(100 * sum(r[k] for r in rows) / n)
    return dict(all=len(keys), n=n, higher_after10=pc("w10"), ran10_in10=pc("r10_10"), ran20_in10=pc("r20_10"), ran20_in20=pc("r20_20"),
                failed5=pc("f5"), avg20=round(float(np.mean([r["ret20"] for r in rows])), 1), med20=round(float(np.median([r["ret20"] for r in rows])), 1))


def exit_bar(a, i, rule):
    """the first bar after i that takes the stock off under the rule (None = still on after HOLD sessions / the data's end)"""
    st, c = a.st, a.st.c
    end = min(c.size, i + 1 + HOLD)
    lvl = dict(low=st.l[i], body=min(st.o[i], c[i]), prev=c[i - 1]).get(rule)
    for k in range(i + 1, end):
        if rule == "ema50x2":
            if c[k] < a.e50[k] and c[k - 1] < a.e50[k - 1]:        # the day itself counts as the first one
                return k
        elif c[k] < lvl:
            return k
    return None


def exits(A, keys):
    """the off rules on the same days (only days with HOLD sessions after them)"""
    keys = [(s, i) for s, i in keys if i + HOLD < A[s].st.c.size]
    out = dict(n=len(keys))
    for rule in ("low", "body", "prev", "ema50x2"):
        on, off5, off10, lost, runners, back, ret = [], 0, 0, 0, 0, 0, []
        for s, i in keys:
            a = A[s]
            c, h = a.st.c, a.st.h
            k = exit_bar(a, i, rule)
            on.append((k - i) if k else HOLD)
            off5 += bool(k and k - i <= 5)
            off10 += bool(k and k - i <= 10)
            ret.append(100 * (c[k if k else i + HOLD] / c[i] - 1))
            hit = next((m for m in range(i + 1, i + 21) if h[m] >= 1.2 * c[i]), None)     # the day it was up 20%
            if hit:
                runners += 1
                lost += bool(k and k < hit)
            if k and k - i <= 10:
                back += bool(c[k + 1:k + 11].max() > c[i]) if k + 1 < c.size else False
        n = len(keys) or 1
        out[rule] = dict(off_within5=round(100 * off5 / n), off_within10=round(100 * off10 / n), median_sessions_on=float(np.median(on)) if on else None,
                         still_on_after60=round(100 * sum(1 for x in on if x >= HOLD) / n), runners20=runners,
                         runners_taken_off_before_the_run=round(100 * lost / runners) if runners else None,
                         off_within10_then_closed_back_over_the_day=round(100 * back / max(off10, 1)),
                         avg_pct_at_exit=round(float(np.mean(ret)), 1) if ret else None, med_pct_at_exit=round(float(np.median(ret)), 1) if ret else None)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", required=True)
    ap.add_argument("--stocks", required=True)
    ap.add_argument("--out", required=True)
    a_ = ap.parse_args()
    A = launch.load(a_.bars, a_.stocks)[0]
    syms = sorted(A)
    H, t0 = {}, time.time()
    with cf.ThreadPoolExecutor(10) as ex:
        for s, r in ex.map(history, syms):
            if r:
                H[s] = r
    out = dict(first=min(a.st.dates[0] for a in A.values()), last=max(a.st.dates[-1] for a in A.values()), stocks=len(A), with_history=len(H),
               history_seconds=round(time.time() - t0), missing=[s for s in syms if s not in H][:200])
    ev, base, info, perday = [], [], {}, {}
    for s, a in A.items():
        if s not in H:
            continue
        ds, fv = H[s]
        pos = {d: j for j, d in enumerate(ds)}
        rec = records(fv)
        st, c = a.st, a.st.c
        for i in range(21, c.size):
            j = pos.get(st.dates[i])
            if j is None or not a.liquid[i] or not c[i] > c[i - 1]:
                continue
            t = tag_of(j, fv[j], rec)
            chg, adr = float(a.chg[i]), float(st.adr[i])
            if t:
                ev.append((s, i, t))
                r_ = rec[0][j] if t == "HVE" else rec[1][j] if t == "HVIPO" else rec[2][j]
                lo = 0 if t == "HVE" else 1 if t == "HVIPO" else j - YEAR
                jr = lo + int(np.argmax(fv[lo:j]))
                info[(s, i)] = dict(symbol=s, date=st.dates[i], tag=t, chg_pct=round(chg, 2), gap_pct=round(float(a.gap[i]), 2), rel_vol=round(float(a.rv[i]), 2),
                                    volume=int(fv[j]), record_before=int(r_), record_date=ds[jr], sessions_listed=j, close=float(c[i]), low=float(st.l[i]),
                                    open=float(st.o[i]), over_ema50=bool(c[i] > a.e50[i]), adr_pct=round(adr, 2), ep_shape=bool(a.gap[i] > 5 and a.rv[i] >= 2 and chg >= 5))
                if chg >= 4:
                    perday.setdefault(st.dates[i], []).append(t)
            elif chg >= 4 and a.rv[i] >= 1:
                base.append((s, i))
    years = len({d for a in A.values() for d in a.st.dates[21:]}) / 252
    out["years"] = round(years, 2)
    size = lambda k: info[k]["chg_pct"]
    K = lambda f: [(s, i) for s, i, t in ev if f(info[(s, i)])]
    out["counts"] = {}
    for t in ("HVE", "HVIPO", "HV1"):
        out["counts"][t] = {name: round(len(K(lambda r, t=t, f=f: r["tag"] == t and f(r))) / years)
                            for name, f in (("any_up_day_a_year", lambda r: True), ("up_2pct_a_year", lambda r: r["chg_pct"] >= 2),
                                            ("up_4pct_a_year", lambda r: r["chg_pct"] >= 4), ("up_4pct_not_ep_shape_a_year", lambda r: r["chg_pct"] >= 4 and not r["ep_shape"]),
                                            ("up_4pct_under_ema50_a_year", lambda r: r["chg_pct"] >= 4 and not r["over_ema50"]))}
    nd = [len(v) for v in perday.values()]
    alld = len({d for a in A.values() for d in a.st.dates[21:]})
    out["up_4pct_tagged_a_day"] = dict(average=round(sum(nd) / alld, 1), median_on_days_with_any=float(np.median(nd)) if nd else 0, most=max(nd) if nd else 0,
                                       days_with_10_or_more=sum(1 for x in nd if x >= 10), sessions=alld,
                                       hve_hvipo_only_average=round(sum(sum(1 for t in v if t != "HV1") for v in perday.values()) / alld, 1))
    out["outcomes"] = dict(plain_up_4pct_on_1x_no_tag=summ(A, base))
    for t in ("HVE", "HVIPO", "HV1"):
        o = {}
        for name, f in (("any_up_day", lambda r: True), ("up_under_2pct", lambda r: r["chg_pct"] < 2), ("up_2_to_4pct", lambda r: 2 <= r["chg_pct"] < 4),
                        ("up_4pct_plus", lambda r: r["chg_pct"] >= 4), ("up_1_adr_plus", lambda r: r["chg_pct"] >= r["adr_pct"]),
                        ("up_4pct_ep_shape", lambda r: r["chg_pct"] >= 4 and r["ep_shape"]), ("up_4pct_not_ep_shape", lambda r: r["chg_pct"] >= 4 and not r["ep_shape"]),
                        ("up_4pct_over_ema50", lambda r: r["chg_pct"] >= 4 and r["over_ema50"]), ("up_4pct_under_ema50", lambda r: r["chg_pct"] >= 4 and not r["over_ema50"])):
            o[name] = summ(A, K(lambda r, t=t, f=f: r["tag"] == t and f(r)))
        out["outcomes"][t] = o
    out["exits_up_4pct"] = {t: exits(A, K(lambda r, t=t: r["tag"] == t and r["chg_pct"] >= 4)) for t in ("HVE", "HVIPO", "HV1")}
    out["exits_up_4pct"]["HVE_HVIPO_not_ep_shape"] = exits(A, K(lambda r: r["tag"] != "HV1" and r["chg_pct"] >= 4 and not r["ep_shape"]))
    out["exits_up_4pct"]["all_tags_under_ema50"] = exits(A, K(lambda r: r["chg_pct"] >= 4 and not r["over_ema50"]))
    out["ask"] = {}
    for s, d in ASK:
        if s in A and d in A[s].st.pos and s in H:
            i = A[s].st.pos[d]
            ds, fv = H[s]
            j = ds.index(d) if d in ds else None
            out["ask"][f"{s} {d}"] = info.get((s, i)) or dict(tag=None, liquid=bool(A[s].liquid[i]), chg_pct=round(float(A[s].chg[i]), 2),
                                                               volume=int(fv[j]) if j is not None else None, record_before=int(fv[:j].max()) if j else None,
                                                               first_bar=ds[0], sessions_listed=j)
            if (s, i) in info:
                out["ask"][f"{s} {d}"]["first_bar"] = ds[0]
                out["ask"][f"{s} {d}"]["top5_volume_days"] = [[ds[k], int(fv[k])] for k in np.argsort(-fv)[:5]]
        else:
            out["ask"][f"{s} {d}"] = "no bar"
    rows = sorted((info[(s, i)] for s, i, t in ev if info[(s, i)]["chg_pct"] >= 4), key=lambda r: r["date"], reverse=True)
    out["latest"] = {t: [r for r in rows if r["tag"] == t][:25] for t in ("HVE", "HVIPO", "HV1")}
    json.dump(out, open(a_.out, "w"), separators=(",", ":"))
    print(json.dumps(out["counts"]), out["up_4pct_tagged_a_day"])


if __name__ == "__main__":
    main()
