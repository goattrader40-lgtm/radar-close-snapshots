#!/usr/bin/env python3
"""A study only (the user, Nov 30 2026, BE 3:52 PM: "how we can catch this kind of intraday fast tickup moves"): every sudden
1- to 3-minute jump on volume of the liquid stocks over the last ~60 sessions, from Alpaca's 1-minute bars (SIP), with what
the price did after. Nothing live reads this.

  python3 radar/probe_spike.py <stocks.json> <out.json.gz> [start YYYY-MM-DD]

Loose on purpose (a jump of 1%+ and 0.2 ADR+ within 1-3 minutes, the minute's volume 3x+ the 30 minutes before): the rules
are compared afterwards on the saved rows. One row per qualifying minute, 9:35-15:55 New York time."""
import concurrent.futures as cf, datetime, gzip, json, os, sys, time, urllib.error, urllib.parse, urllib.request, zoneinfo

NY = zoneinfo.ZoneInfo("America/New_York")
HDR = {"APCA-API-KEY-ID": os.environ["ALPACA_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET"]}
COLS = ["sym", "date", "hm", "c", "nxo", "r1", "r2", "r3", "r5", "adr", "v", "vm30", "vday", "vnorm", "v2", "chg", "hod", "vwap",
        "rng30", "stop", "mfe5", "mae5", "c5", "mfe15", "mae15", "c15", "mfe30", "mae30", "c30", "mfe60", "mae60", "c60",
        "mfeC", "maeC", "cC", "stopped", "maxR", "endR", "gapn"]


def get(url):
    for attempt in range(8):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HDR), timeout=60) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 429 or e.code >= 500:
                time.sleep(4 * (attempt + 1)); continue
            raise
        except Exception:
            time.sleep(4 * (attempt + 1))
    raise RuntimeError("alpaca kept failing")


def bars(sym, start):
    q = {"timeframe": "1Min", "feed": "sip", "adjustment": "split", "limit": 10000, "start": start + "T00:00:00Z"}
    days = {}
    while True:
        res = get(f"https://data.alpaca.markets/v2/stocks/{sym}/bars?" + urllib.parse.urlencode(q))
        for b in res.get("bars") or []:
            t = datetime.datetime.fromisoformat(b["t"][:19] + "+00:00").astimezone(NY)
            m = t.hour * 60 + t.minute - 570
            if 0 <= m < 390:
                days.setdefault(t.date().isoformat(), {})[m] = (b["o"], b["h"], b["l"], b["c"], b["v"])
        if not res.get("next_page_token"):
            return days
        q["page_token"] = res["next_page_token"]


def study(sym, adr0, start):
    days = bars(sym, start)
    ds = sorted(days)
    rows, hist, vols = [], [], []
    for d in ds:
        vols.append(sum(x[4] for x in days[d].values()))
    vnorm = (sum(vols) / len(vols) / 390) if vols else 0
    prev_close = None
    for k, d in enumerate(ds):
        D = days[d]
        if len(D) < 200:
            prev_close = D[max(D)][3] if D else prev_close
            continue
        adr = (sum(hist[-20:]) / len(hist[-20:])) if len(hist) >= 10 else adr0
        O, H, L, C, V = [None] * 390, [None] * 390, [None] * 390, [None] * 390, [0] * 390
        last = None
        for m in range(390):
            if m in D:
                O[m], H[m], L[m], C[m], V[m] = D[m]; last = C[m]
            elif last is not None:
                O[m] = H[m] = L[m] = C[m] = last
        nxt_open = None
        if k + 1 < len(ds) and days[ds[k + 1]]:
            nxt_open = days[ds[k + 1]][min(days[ds[k + 1]])][0]
        hod, pv, vv, cumv = None, 0.0, 0, 0
        for m in range(390):
            if C[m] is None:
                continue
            if 5 <= m <= 385 and C[m - 3] if m >= 3 else None:
                c = C[m]
                r1, r2, r3 = c / C[m - 1] - 1, c / C[m - 2] - 1, c / C[m - 3] - 1
                lo = max(0, m - 30)
                vm30 = sum(V[lo:m]) / (m - lo)
                if max(r1, r2, r3) >= max(0.01, 0.2 * adr) and V[m] >= 3 * vm30 and V[m] > 0 and c >= O[m]:
                    r5 = c / C[m - 5] - 1 if C[m - 5] else None
                    hi30, lo30 = max(H[lo:m]), min(L[lo:m])
                    stop = min(L[m - 1], L[m])
                    out = []
                    for n in (5, 15, 30, 60, 400):
                        e = min(389, m + n)
                        if e > m:
                            out += [max(H[m + 1:e + 1]) / c - 1, min(L[m + 1:e + 1]) / c - 1, C[e] / c - 1]
                        else:
                            out += [0, 0, 0]
                    R = c - stop
                    stopped, maxR, endR = 0, 0.0, None
                    if R > 0:
                        for j in range(m + 1, 390):
                            if L[j] < stop:
                                stopped = 1; break
                            maxR = max(maxR, (H[j] - c) / R)
                        endR = -1.0 if stopped else (C[389] - c) / R
                    rows.append([sym, d, f"{(m + 570) // 60:02d}:{(m + 570) % 60:02d}", c, O[m + 1], r1, r2, r3, r5, adr, V[m], vm30,
                                 (cumv / m) if m else 0, vnorm, V[m] + V[m - 1], (c / prev_close - 1) if prev_close else None,
                                 (c / hod - 1) if hod else None, (c / (pv / vv) - 1) if vv else None, (hi30 - lo30) / c, stop]
                                + out + [stopped, maxR, endR, (nxt_open / c - 1) if nxt_open else None])
            hod = H[m] if hod is None else max(hod, H[m])
            pv += (H[m] + L[m] + C[m]) / 3 * V[m]; vv += V[m]; cumv += V[m]
        hist.append(max(x for x in H if x) / min(x for x in L if x) - 1)
        prev_close = C[389]
    rnd = lambda x: round(x, 5) if isinstance(x, float) else x
    return [[rnd(x) for x in r] for r in rows], len(ds)


def main():
    S = json.load(open(sys.argv[1]))
    start = sys.argv[3] if len(sys.argv) > 3 else "2026-09-03"
    U = {r["symbol"]: (r.get("adr_20") or 0) / 100 for r in S
         if (r.get("price") or 0) >= 10 and (r.get("dvol_20_m") or 0) >= 20 and (r.get("adr_20") or 0) >= 3 and "/" not in r["symbol"] and "." not in r["symbol"]}
    rows, err, ndays, t0 = [], {}, 0, time.time()

    def one(s):
        try:
            return s, study(s, U[s], start)
        except Exception as e:
            return s, repr(e)[:200]
    with cf.ThreadPoolExecutor(4) as ex:
        for i, (s, r) in enumerate(ex.map(one, sorted(U))):
            if isinstance(r, str):
                err[s] = r
            else:
                rows += r[0]; ndays = max(ndays, r[1])
            if i % 100 == 0:
                print(i, len(rows), int(time.time() - t0), flush=True)
            if time.time() - t0 > 48 * 60:
                err["_stopped_at"] = s; break
    json.dump({"start": start, "symbols": len(U), "sessions": ndays, "cols": COLS, "rows": rows, "errors": err},
              gzip.open(sys.argv[2], "wt"), separators=(",", ":"))
    print("rows", len(rows), "errors", len(err))


if __name__ == "__main__":
    main()
