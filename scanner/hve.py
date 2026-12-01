#!/usr/bin/env python3
"""The HVE list (Watchlist tab) and tomorrow's record volumes for the "ON PACE FOR HVE" alert -> setups/hve.json.

The user, Dec 1 2026: "sub tab in ep list and alert inside ep box for hve stocks (high volume ever) but our stock liquidity
stays same"; "it doenst have to be gap day"; "i dotn want ep/list other reuqirmeents changes ... we do this as sub list";
"hve regardless it gets to list"; HV1: "agreed but still keep it in our hve"; a filter for the 4%+ days: "so i could see
the improtant ones in lsit if i chose to"; example SHAZ Nov 30 2026 (8.14M shares vs its record 7.01M of Nov 17).

The volume tags, as published (TradingView "Highest Volume Ever"), one a day, the strongest. An UP day (a close over the
close of the day before) whose volume is over every earlier day of
  HVE    the stock's whole history, the first day (the IPO day) included
  HVIPO  the whole history but the first day; only for a stock listed under a year (250 sessions)
  HV1    the 250 sessions before; only for a stock listed a year or more
The whole history: the scan's 2-year bars for a stock listed inside them; for an older stock radar-data hvol.json (radar/
hvol.py, Yahoo's whole daily history, every Saturday): its record before the cutoff day, then the bars since. An older stock
without a row there gets no HVE (never a 2-year record called the highest ever), only HV1.

On the list: a stock that is LIQUID on its tagged day (the Launches liquidity: price, 20-day shares and $ volume, ADR; the
same numbers as every list), the newest tagged day of the last `look` sessions. No gap, no 50 EMA, no 200 SMA rule.
Off the list: a close under the close of the day before the tagged day (the whole day given back; the study of Dec 1 2026,
scanner/probe_hve.py: the most durable of four off rules, 9% of the 20% runners lost against 18% for the day's low and 34%
for the body's low), a newer tagged day (the row moves to it), `look` sessions, your x on the page, or a collapsed ADR
(the user, Dec 1 2026, "agree": a buyout pins the stock, SGRY Oct 26 2026 +47.6%, BRZE Oct 20 +51.7%, PTC Oct 5 +33.5%): once
`off_adr_days` sessions have passed, the average daily range of the sessions after the tagged day under `off_adr` % (the
Launches list's 3.2%).

watch: for every stock liquid at this close, the records tomorrow's volume is read against (radar/alerts.py find_hve):
[record of the whole history or None, its day, record without the first day (a stock under a year) or None, its day,
the 20-day average volume, tv].

  python3 scanner/hve.py --bars BARS.json.gz --stocks stocks.json --hvol hvol.json --out hve.json [--days 60]
  (--days N also writes `tagged`: every tagged day of the last N sessions, on the list or not, for checking on charts)
"""
import argparse, datetime, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

YEAR = 250
P = dict(look=20,       # sessions on the list at most (the user, Dec 1 2026: "20 trading days enouhg for this kind of list")
          min_bars=20, split=0.02, off_adr=3.2, off_adr_days=5)


def settings():
    try:
        cfg = json.load(open(os.path.join(HERE, "settings.json")))
        P.update({k: v for k, v in (cfg.get("hve") or {}).items() if not k.startswith("_")})
    except Exception:
        pass
    return P


def hve_scale(st, rec):
    """the factor on hvol.json's volumes: 1, or the split since the file was read (its reference close vs the bars' close
    that day, as launch.ath_range: a 2-for-1 split halves the prices and doubles the adjusted volumes)"""
    ref_d, ref_c = rec.get("ref_date"), rec.get("ref_close")
    if ref_d and ref_c:
        k = int(np.searchsorted(st.dates, ref_d))
        if k < len(st.dates) and st.dates[k] == ref_d and st.c[k] > 0 and abs(st.c[k] / ref_c - 1) > P["split"]:
            return float(ref_c) / float(st.c[k])
    return 1.0


class Rec:
    """the record volumes of one stock at any bar of the scan"""

    def __init__(self, a, rec, cal):
        st = a.st
        self.st, self.v = st, np.asarray(st.v, dtype=float)
        self.young = bool(st.dates[0] > cal[5])          # listed inside the bars: they are its whole history
        self.k0, self.old, self.old_date = 0, 0.0, None
        self.known = self.young
        if not self.young and rec and rec.get("cutoff") and rec["cutoff"] >= st.dates[0]:
            self.k0 = int(np.searchsorted(st.dates, rec["cutoff"]))
            self.old, self.old_date = float(rec.get("old") or 0) * hve_scale(st, rec), rec.get("old_date")
            self.known = True

    def all_before(self, i):
        """(record, its day) of the whole history before bar i, or None when it isn't known"""
        if not self.known or i <= self.k0:
            return (self.old, self.old_date) if self.known and not self.young and i == self.k0 and self.old else None
        w = self.v[self.k0:i]
        j = self.k0 + int(np.argmax(w))
        return (float(self.v[j]), self.st.dates[j]) if self.v[j] >= self.old else (self.old, self.old_date)

    def span_before(self, lo, i):
        if i <= lo:
            return None
        j = lo + int(np.argmax(self.v[lo:i]))
        return float(self.v[j]), self.st.dates[j]

    def tag(self, i):
        """(tag, record before, its day) of bar i, or None"""
        v = self.v[i]
        if i < P["min_bars"] or not v > 0:
            return None
        r = self.all_before(i)
        if r and v > r[0]:
            return ("HVE",) + r
        if self.young and i < YEAR:
            r = self.span_before(1, i)
            return ("HVIPO",) + r if r and v > r[0] else None
        if i >= YEAR:
            r = self.span_before(i - YEAR, i)
            return ("HV1",) + r if r and v > r[0] else None
        return None


def adr_after(st, k, i):
    """the average daily range (high / low - 1, %) of the sessions after bar k up to bar i, or None before off_adr_days of them"""
    if i - k < P["off_adr_days"]:
        return None
    return float(100 * (st.h[k + 1:i + 1] / st.l[k + 1:i + 1] - 1).mean())


def fnum(x, nd=2):
    return None if x is None or not np.isfinite(x) else round(float(x), nd)


def row_of(s, a, R, k, i, t, tv):
    st, c = a.st, a.st.c
    return dict(symbol=s, tv=tv, tag=t[0], date=st.dates[k], sessions=i - k, chg_pct=fnum(100 * (c[k] / c[k - 1] - 1), 1),
                gap_pct=fnum(100 * (st.o[k] / c[k - 1] - 1), 1), rel_vol=fnum(a.rv[k], 1), volume=int(R.v[k]), record=int(t[1]), record_date=t[2],
                day_close=fnum(c[k]), off_under=fnum(c[k - 1]), price=fnum(c[i]), since_pct=fnum(100 * (c[i] / c[k] - 1), 1),
                adr_pct=fnum(st.adr[i], 1), over_ema50=bool(c[i] > a.e50[i]), listed=(k if R.young else None))


def build(A, cal, hvol, days=0):
    import run
    settings()
    today, rows, watch, tagged = cal[-1], [], {}, []
    HR = (hvol or {}).get("rows") or {}
    for s, a in A.items():
        st, c = a.st, a.st.c
        i = len(st.dates) - 1
        if st.dates[i] != today or i < P["min_bars"] + 1:
            continue
        R = Rec(a, HR.get(s), cal)
        tv = run.tv_symbol(s, st.exchange)
        if a.liquid[i]:                                   # tomorrow's records, today's bar included
            ra, ri = R.all_before(i + 1), (R.span_before(1, i + 1) if R.young and i + 1 < YEAR else None)
            if ra or ri:
                watch[s] = [int(ra[0]) if ra else None, ra[1] if ra else None, int(ri[0]) if ri else None, ri[1] if ri else None,
                            int(R.v[i - 19:i + 1].mean()), tv]
        newest = None
        for k in range(i, max(i - max(P["look"], days), P["min_bars"]), -1):
            if not (a.liquid[k] and c[k] > c[k - 1]):
                continue
            t = R.tag(k)
            if not t:
                continue
            on = bool((c[k + 1:i + 1] >= c[k - 1]).all()) if k < i else True
            ad = adr_after(st, k, i)
            flat = ad is not None and ad < P["off_adr"]          # pinned (a buyout): off
            on = on and not flat
            if newest is None:
                newest = k
                if on and i - k < P["look"]:
                    rows.append(row_of(s, a, R, k, i, t, tv))
            if days and i - k < days:
                d = row_of(s, a, R, k, i, t, tv)
                d.update(on_list=bool(on and newest == k and i - k < P["look"]), newest=bool(newest == k), adr_after=fnum(ad, 1), flat=bool(flat))
                tagged.append(d)
            elif not days:
                break
    rows.sort(key=lambda r: (r["date"], r["chg_pct"] or 0), reverse=True)
    doc = dict(date=today, made_at=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
               rules=dict(P, year=YEAR, off="a close under the close of the day before the tagged day; or the average daily range after it under off_adr % (off_adr_days+ sessions)"),
               hvol_saved_at=(hvol or {}).get("saved_at"), rows=rows, watch_fields=["record_all", "record_all_date", "record_ex_first_day", "record_ex_first_day_date", "avg_vol_20", "tv"],
               watch=watch)
    if days:
        doc["tagged"] = sorted(tagged, key=lambda r: (r["date"], r["symbol"]), reverse=True)
    return doc


def write(path, A, cal, hvol_path, days=0):
    try:
        hvol = json.load(open(hvol_path)) if hvol_path and os.path.exists(hvol_path) else {}
    except Exception:
        hvol = {}
    doc = build(A, cal, hvol, days)
    with open(path, "w") as f:
        json.dump(doc, f, separators=(",", ":"))
    n = {t: sum(1 for r in doc["rows"] if r["tag"] == t) for t in ("HVE", "HVIPO", "HV1")}
    print(f"hve: {len(doc['rows'])} on the list {n}, {len(doc['watch'])} records for tomorrow, hvol.json {'rows ' + str(len(hvol.get('rows') or {})) if hvol else 'missing'}")
    return doc


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", required=True)
    ap.add_argument("--stocks", required=True)
    ap.add_argument("--hvol")
    ap.add_argument("--out", required=True)
    ap.add_argument("--days", type=int, default=0)
    a_ = ap.parse_args()
    import launch
    A, _, _, cal, _ = launch.load(a_.bars, a_.stocks)
    write(a_.out, A, cal, a_.hvol, a_.days)
