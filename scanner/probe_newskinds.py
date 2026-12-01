#!/usr/bin/env python3
"""How gaps on each kind of news held (the user, Dec 1 2026: "Isnt offering should be A for gao downs?"; "buybacks,
settlements should be some kind of grading or investment, u can run to see how it holds"). A study only: nothing reads it.

  python3 scanner/probe_newskinds.py --bars BARS.json.gz --stocks stocks.json --out OUT.json [--minutes 40]

Every gap of 5%+ up or down of the last ~14 months in the launch universe (as scanner/probe_codegrade.py: $10+, 20-day
$20M+ and 700K+ shares, market cap $0.7B+ then), with the feed's headlines (Alpaca's history) from the close before to
9:30 AM that morning. A headline counts when it is the stock's own (codegrade.mentions; no movers list, notice or
opinion). Kinds, by the title's words (a gap can be in several):
  offering     a public / registered direct offering, a private placement, convertible notes, an ATM, a secondary
  buyback      a repurchase program (size = its dollar figure vs the market cap then, when the title has one)
  settlement   a settlement of a lawsuit / claim / investigation
  investment   money put INTO the company (a strategic investment / stake taken by another), or BY the company (to invest,
               investment in a plant ...): "invest_in" / "invest_by"
  contract     an order / contract / agreement title with a dollar figure (the reference)
  earnings     a results title (the reference)
  none         no own headline at all
Then what happened: held = closed at or over the open (gap-downs: closed at or under the open = "fell on"), d0 = close vs
open, r5 / r20 = the close 5 / 20 sessions on vs the gap-day close, low5 / high5 = under the gap day's low / over its high
within 5 sessions."""
import argparse, collections, datetime, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request, zoneinfo
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "radar"))
import launch  # noqa: E402
import codegrade as G  # noqa: E402

NY = zoneinfo.ZoneInfo("America/New_York")
KINDS = [("offering", r"\b(?:public offering|registered direct|private placement|pric(?:es|ing) .{0,60}offering|offering of .{0,40}(?:shares|stock|notes|units)|"
                      r"convertible (?:senior )?notes|at-the-market|secondary offering|follow-on offering|proposed .{0,30}offering)\b"),
         ("buyback", r"\b(?:buyback|share repurchase|stock repurchase|repurchase (?:program|authorization|plan)|repurchase of (?:up to )?\$|to repurchase)\b"),
         ("settlement", r"\bsettle(?:s|d|ment)\b"),
         ("invest_in", r"\b(?:strategic investment (?:from|by)|investment from|(?:invests?|to invest|investing) .{0,40}\bin (?:the company|%NAME%)|takes? .{0,20}stake in|equity investment (?:from|by)|"
                       r"receives? .{0,40}investment)\b"),
         ("invest_by", r"\b(?:to invest|invests|investing|investment (?:in|of)|announces .{0,40}investment)\b"),
         ("contract", None),
         ("earnings", r"\b(?:results|earnings|quarter|Q[1-4])\b")]


def fetch(syms, t_from, t_to):
    hdr = {"APCA-API-KEY-ID": os.environ["ALPACA_KEY_ID"], "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET"]}
    z = lambda t: t.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    out = {}
    for i in range(0, len(syms), 60):
        chunk, tok = set(syms[i:i + 60]), None
        for _ in range(40):
            q = {"symbols": ",".join(sorted(chunk)), "start": z(t_from), "end": z(t_to), "limit": 50, "sort": "asc"}
            if tok:
                q["page_token"] = tok
            d = None
            for attempt in range(5):
                try:
                    with urllib.request.urlopen(urllib.request.Request("https://data.alpaca.markets/v1beta1/news?" + urllib.parse.urlencode(q), headers=hdr), timeout=40) as r:
                        d = json.load(r)
                    break
                except urllib.error.HTTPError as e:
                    if e.code == 429 or e.code >= 500:
                        time.sleep(4 * (attempt + 1))
                        continue
                    raise
                except Exception:
                    time.sleep(3)
            if d is None:
                break
            for n in d.get("news", []):
                for s in set(n.get("symbols") or []) & chunk:
                    out.setdefault(s, []).append(n)
            tok = d.get("next_page_token")
            time.sleep(0.31)
            if not tok:
                break
    return out


def kinds_of(sym, name, arts, mcap):
    """{kind: (title, share of the market cap or None)} from the stock's own headlines"""
    got, own = {}, 0
    first = re.escape((G.SUFFIX.sub(" ", re.sub(r"[,.()]", " ", name or "")).split() or [sym])[0])
    for n in arts:
        t = (n.get("headline") or "").strip()
        if not t or G.LIST_ART.search(t) or G.NOISE.search(t) or G.OPINION.search(t) or not G.mentions(t, sym, name):
            continue
        own += 1
        amt = G.money_first(t)
        share = round(amt / (mcap * 1e9), 4) if amt and mcap else None
        for k, rx in KINDS:
            if k == "contract":
                hit = bool(re.search(G.CONTRACT, t, re.I)) and amt > 0 and not G.NOT_SALE.search(t)
            else:
                hit = bool(re.search(rx.replace("%NAME%", first), t, re.I))
            if hit and k == "invest_by" and "invest_in" in got and got["invest_in"][0] == t:
                continue
            if hit and k not in got:
                got[k] = (t, share)
    if not own:
        got["none"] = ("", None)
    elif not got:
        got["other"] = ("", None)
    return got


def mean(xs):
    xs = [x for x in xs if x is not None]
    return round(float(np.mean(xs)), 1) if xs else None


def med(xs):
    xs = [x for x in xs if x is not None]
    return round(float(np.median(xs)), 1) if xs else None


def pc(xs):
    xs = [bool(x) for x in xs if x is not None]
    return round(100 * sum(xs) / len(xs)) if xs else None


def stats(rs):
    return {"n": len(rs), "closed_over_open%": pc([r["held"] for r in rs]), "d0_avg": mean([r["d0"] for r in rs]), "d0_med": med([r["d0"] for r in rs]),
            "r5_avg": mean([r["r5"] for r in rs]), "r5_med": med([r["r5"] for r in rs]), "r20_avg": mean([r["r20"] for r in rs]), "r20_med": med([r["r20"] for r in rs]),
            "r20_up%": pc([(r["r20"] > 0) if r["r20"] is not None else None for r in rs]),
            "under_day_low_in5%": pc([r["low5"] for r in rs]), "over_day_high_in5%": pc([r["high5"] for r in rs])}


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
        c, o, h, l = st.c, st.o, st.h, st.l
        n, last = c.size, c[-1]
        for i in range(max(ar.start, 31), n):
            gp = float(ar.gap[i])
            if not (abs(gp) >= 5) or not ar.liq_noadr[i] or not (0.7 <= mcap.get(s, 0) * c[i] / last < 2000):
                continue
            ev.append(dict(sym=s, date=st.dates[i], dir="up" if gp > 0 else "down", gap=round(gp, 1), mcap=round(mcap.get(s, 0) * c[i - 1] / last, 2),
                           held=bool(c[i] >= o[i]), d0=round(100 * (c[i] / o[i] - 1), 1),
                           r5=round(100 * (c[i + 5] / c[i] - 1), 1) if i + 5 < n else None, r20=round(100 * (c[i + 20] / c[i] - 1), 1) if i + 20 < n else None,
                           low5=bool(any(l[j] < l[i] for j in range(i + 1, min(i + 6, n)))) if i + 1 < n else None,
                           high5=bool(any(h[j] > h[i] for j in range(i + 1, min(i + 6, n)))) if i + 1 < n else None,
                           e50=bool(c[i - 1] > ar.e50[i - 1]), s200=bool(c[i - 1] > ar.s200[i - 1])))
    print(len(ev), "gaps", collections.Counter(r["dir"] for r in ev))
    days = collections.defaultdict(list)
    for r in ev:
        days[r["date"]].append(r)
    done = 0
    for day in sorted(days, reverse=True):                 # newest first, if the time runs out
        if time.time() > t_end:
            break
        d = datetime.date.fromisoformat(day)
        p = datetime.date.fromisoformat(cal[pos[day] - 1]) if pos.get(day, 0) > 0 else d - datetime.timedelta(days=1)
        try:
            H = fetch(sorted({r["sym"] for r in days[day]}), datetime.datetime(p.year, p.month, p.day, 16, 0, tzinfo=NY), datetime.datetime(d.year, d.month, d.day, 9, 30, tzinfo=NY))
        except Exception as ex:
            print("news", day, repr(ex)[:120])
            continue
        for r in days[day]:
            r["kinds"] = kinds_of(r["sym"], (SJ.get(r["sym"]) or {}).get("name"), H.get(r["sym"]) or [], r["mcap"])
        done += 1
    rows = [r for r in ev if "kinds" in r]
    out = {"made_at": datetime.datetime.now(NY).isoformat(timespec="seconds"), "gaps": len(ev), "with_news_lookup": len(rows), "days": done,
           "first": min((r["date"] for r in rows), default=None), "last": max((r["date"] for r in rows), default=None), "by": {}}
    K = [k for k, _ in KINDS] + ["other", "none"]
    for d in ("up", "down"):
        T = out["by"][d] = {"all": stats([r for r in rows if r["dir"] == d])}
        for k in K:
            rs = [r for r in rows if r["dir"] == d and k in r["kinds"]]
            T[k] = stats(rs)
            if k == "buyback":
                T["buyback_5%+_of_mcap"] = stats([r for r in rs if (r["kinds"][k][1] or 0) >= 0.05])
                T["buyback_under_5%_or_no_amount"] = stats([r for r in rs if (r["kinds"][k][1] or 0) < 0.05])
            if k in ("offering", "buyback", "settlement", "invest_in", "invest_by"):
                T[k + "_alone"] = stats([r for r in rs if not (set(r["kinds"]) & {"earnings"})])
                T[k + "_over_50ema_200sma"] = stats([r for r in rs if r["e50"] and r["s200"]])
    out["examples"] = {f"{d} {k}": [[r["sym"], r["date"], r["gap"], r["kinds"][k][0][:120], r["kinds"][k][1], r["d0"], r["r5"], r["r20"]]
                                    for r in sorted(rows, key=lambda r: r["date"], reverse=True) if r["dir"] == d and k in r["kinds"]][:40]
                       for d in ("up", "down") for k in ("offering", "buyback", "settlement", "invest_in", "invest_by")}
    json.dump(out, open(a.out, "w"), separators=(",", ":"), default=str)
    print(json.dumps({d: {k: (v["n"], v["closed_over_open%"], v["r5_avg"], v["r20_avg"]) for k, v in T.items()} for d, T in out["by"].items()}))


if __name__ == "__main__":
    main()
