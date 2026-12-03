#!/usr/bin/env python3
"""The 2-year check of the gap out of a gap-down base (scanner/launch.py vgap_base / vgap_day / vgap_walk; the user,
Dec 3 2026, ZS Nov 5-20 base under the Nov 5 gap down, the earnings gap of Nov 23 over it, the retest of Nov 25).

  python3 scanner/probe_vgap.py --bars BARS.json.gz --stocks radar-data/stocks.json --out OUT.json

Every liquid stock (the gap out of base minimums: ADR 4%+, 600K+ shares and $30M+ a day, market cap $700M+), every
session of the last 2 years:
  gap day   the gap out of a gap-down base (vgap_day). Scored two ways, as the gap study: from the open (stop under the
            day's low from the next day, else out on the first close under the 21 EMA) and from the close (out on the
            first close under the 21 EMA); ran 10% / 20% (the highest high before the exit), the close 20 sessions on
  retest    the first retest buy of its zone within 20 sessions (vgap_walk): bought at that close, the stop under that
            day's low; out on the stop or the first close under the 21 EMA: the R, ran 10% / 20% in 20 sessions,
            stopped in 5. Failed = a close under the base's highest close first; none = neither in 20 sessions
  baseline  the same gap day without the gap-down base: a 5%+ gap that opens over the 10-session high, closes over it,
            the 21 and the 50 EMA on 1x+ volume (the plain gap out of a range), to see what the vacuum adds
  nightly   how many "base" rows the watch list would carry a night (the last 60 sessions)
"""
import argparse, collections, datetime, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import launch  # noqa: E402


def from_open_close(a, i):
    c, o, h, lo = a.st.c, a.st.o, a.st.h, a.st.l
    n = c.size
    out = []
    for buy in (o[i], c[i]):
        k, px = None, None
        for j in range(i + 1, n):
            if buy == o[i] and lo[j] <= lo[i]:
                k, px = j, min(lo[i], o[j])
                break
            if c[j] < a.e21[j]:
                k, px = j, c[j]
                break
        if k is None:
            return None
        out.append(dict(ret=100 * (px / buy - 1), maxg=100 * (h[i:k + 1].max() / buy - 1), days=k - i,
                        r20=100 * (c[i + 20] / buy - 1) if i + 20 < n else None))
    return out


def retest_score(a, k):
    c, h, lo = a.st.c, a.st.h, a.st.l
    n = c.size
    buy, stop = c[k], lo[k]
    risk = buy - stop
    if risk <= 0:
        return None
    x, px = None, None
    for j in range(k + 1, n):
        if lo[j] <= stop:
            x, px = j, min(stop, a.st.o[j])
            break
        if c[j] < a.e21[j]:
            x, px = j, c[j]
            break
    if x is None:
        return None
    mg = 100 * (h[k + 1:min(k + 21, n)].max() / buy - 1) if k + 1 < n else 0.0
    return dict(r=(px - buy) / risk, ret=100 * (px / buy - 1), maxg20=mg, risk=100 * risk / buy, days=x - k,
                stopped5=bool(any(lo[j] <= stop for j in range(k + 1, min(k + 6, n)))),
                r20=100 * (c[k + 20] / buy - 1) if k + 20 < n else None)


def summ(rs, key):
    x = [r[key] for r in rs if r.get(key)]
    if not x:
        return None
    ret, mg = np.array([e["ret"] for e in x]), np.array([e["maxg"] for e in x])
    r20 = np.array([e["r20"] for e in x if e["r20"] is not None])
    return dict(n=len(x), win=round(100 * float(np.mean(ret > 0))), avg=round(float(ret.mean()), 1), med=round(float(np.median(ret)), 1),
                ran10=round(100 * float(np.mean(mg >= 10))), ran20=round(100 * float(np.mean(mg >= 20))),
                avg20d=round(float(r20.mean()), 1) if r20.size else None, days=round(float(np.mean([e["days"] for e in x])), 1))


def summ_rt(rs):
    x = [r["rt"] for r in rs if r.get("rt")]
    if not x:
        return None
    R, mg = np.array([e["r"] for e in x]), np.array([e["maxg20"] for e in x])
    r20 = np.array([e["r20"] for e in x if e["r20"] is not None])
    return dict(n=len(x), win=round(100 * float(np.mean(R > 0))), avg_r=round(float(R.mean()), 2), med_r=round(float(np.median(R)), 2),
                avg_ret=round(float(np.mean([e["ret"] for e in x])), 1), risk=round(float(np.median([e["risk"] for e in x])), 1),
                ran10=round(100 * float(np.mean(mg >= 10))), ran20=round(100 * float(np.mean(mg >= 20))),
                stopped5=round(100 * float(np.mean([e["stopped5"] for e in x]))), avg20d=round(float(r20.mean()), 1) if r20.size else None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", required=True)
    ap.add_argument("--stocks", required=True)
    ap.add_argument("--out", required=True)
    a_ = ap.parse_args()
    A, groups, GS, cal, S = launch.load(a_.bars, a_.stocks)
    first = cal[max(0, len(cal) - 504)]
    ev, base_ev, nightly = [], [], collections.Counter()
    last60 = set(cal[-60:])
    for sym, a in A.items():
        st = a.st
        n = st.c.size
        for j in range(max(a.start, 62), n):
            d = st.dates[j]
            if d < first:
                continue
            ok = None
            if d in last60:
                ok = launch.gap_base_fields(a, j).get("gap_base_ok")
                if ok and launch.vgap_base(a, j):
                    nightly[d] += 1
            gap = 100 * (st.o[j] / st.c[j - 1] - 1)
            if gap <= 0:
                continue
            b = launch.vgap_day(a, j)
            plain = (gap >= 5 and st.o[j] > st.h[j - 10:j].max() and st.c[j] > st.h[j - 10:j].max() and st.c[j] > a.e21[j]
                     and st.c[j] > a.e50[j] and a.rv[j] >= 1)
            if not (b or plain):
                continue
            if ok is None:
                ok = launch.gap_base_fields(a, j).get("gap_base_ok")
            if not ok:
                continue
            sc = from_open_close(a, j)
            r = dict(sym=sym, date=d, gap=round(float(gap), 1), rv=round(float(a.rv[j]), 1),
                     open=sc[0] if sc else None, close=sc[1] if sc else None)
            if b:
                what, k = launch.vgap_walk(a, j, b, n - 1)
                r.update(n=b["n"], zone=[round(b["zone_lo"], 2), round(b["zone_body"], 2)], top=[round(b["top_close"], 2), round(b["top_hi"], 2)],
                         retest=what, retest_day=st.dates[k] if k is not None else None,
                         rt=retest_score(a, k) if what == "buy" else None)
                ev.append(r)
            else:
                base_ev.append(r)
    months = 24
    out = {"made_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "first": first, "last": cal[-1],
           "gap_days": dict(n=len(ev), per_month=round(len(ev) / months, 1), from_open=summ(ev, "open"), from_close=summ(ev, "close"),
                            gap5=dict(n=sum(1 for r in ev if r["gap"] >= 5), from_open=summ([r for r in ev if r["gap"] >= 5], "open"))),
           "retests": dict(buys=sum(1 for r in ev if r["retest"] == "buy"), failed=sum(1 for r in ev if r["retest"] == "fail"),
                           none=sum(1 for r in ev if r["retest"] is None), score=summ_rt(ev)),
           "baseline_plain_gap_out": dict(n=len(base_ev), per_month=round(len(base_ev) / months, 1), from_open=summ(base_ev, "open"),
                                          from_close=summ(base_ev, "close")),
           "nightly_base_rows": dict(avg=round(float(np.mean(list(nightly.values()))), 1) if nightly else 0, max=max(nightly.values()) if nightly else 0),
           "examples": [dict(sym=r["sym"], date=r["date"], gap=r["gap"], rv=r["rv"], base=r["n"], zone=r["zone"], top=r["top"],
                             open_ret=round(r["open"]["ret"], 1) if r["open"] else None, open_maxg=round(r["open"]["maxg"], 1) if r["open"] else None,
                             retest=r["retest"], retest_day=r["retest_day"], retest_r=round(r["rt"]["r"], 2) if r.get("rt") else None,
                             retest_maxg20=round(r["rt"]["maxg20"], 1) if r.get("rt") else None)
                        for r in sorted(ev, key=lambda r: r["date"])]}
    print(json.dumps({k: v for k, v in out.items() if k != "examples"}, indent=1))
    print("last 25:", json.dumps(out["examples"][-25:], indent=0)[:6000])
    json.dump(out, open(a_.out, "w"), indent=1)


if __name__ == "__main__":
    main()
