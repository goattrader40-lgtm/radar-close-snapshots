#!/usr/bin/env python3
"""The alert log: every alert of every day in one Excel file (the user, Dec 5 2026: "if i got lets day in 5 days i want to
be able to see every alerts, type in excel since december 5th not only that day"; "would it be in portal, i just click
opens excel").

  python3 radar/alert_log.py <alerts.json> [<out dir>]      (out dir: logs/alerts)

The day log (radar-data alerts.json) is overwritten by the next trading day's first alerts run. Each evening (and once
more early the next morning, in case the evening run failed) the Alert log job (.github/workflows/alertlog.yml) runs
this: it keeps a copy of that day's file as <out dir>/days/YYYY-MM-DD.json (its own date; a later copy of the same day
replaces it), then rebuilds <out dir>/alerts_log.xlsx from every saved day. The portal's Alerts tab links to that file.

The Excel file: "All alerts" (one row an alert, oldest day first, filter on every column), "Count by type" (each alert
type a row, each day a column) and "Notes". The type is the alert's own kind (alerts.py KIND_WORDS); a BACK ON alert
keeps its kind and says BACK ON. Not in it: the portal's own alerts (they live in the browser only) and the evening
heads-ups (eod_alerts.py, sent after the close, not kept in alerts.json); the batch lines ("12 more heads-ups") are left
out because each of their alerts has its own row.
"""
import collections, datetime, json, os, re, subprocess, sys
from zoneinfo import ZoneInfo

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from alerts import KIND_WORDS  # noqa: E402

# kinds that KIND_WORDS (the group-move lines' words) does not name
MORE_WORDS = {"newsgap": "news gap (pre-market)", "start": "start day", "rangebo": "breakout of its falling range",
              "ema21strong": "21 EMA reclaim on a strong day", "gob950": "gap out of base: the 9:50 check",
              "gob2": "gap out of base", "reclaimstart": "reclaim start", "w200": "W crossing the 200 SMA"}


def kind_of(key):
    """(symbol, base kind, back on?) of an alert key: 'ARXS:confirmback0939' -> ('ARXS', 'confirm', True)"""
    sym, _, kind = key.partition(":")
    m = re.match(r"(.*?)(back)?(\d{4})?$", kind)
    return sym, m.group(1), bool(m.group(2))


def type_words(key, title):
    sym, base, back = kind_of(key)
    if sym == "grp":
        return "group move"
    if base == "ema21" and "UNDERCUT" in (title or ""):
        words = "21 EMA undercut & reclaim"
    else:
        words = KIND_WORDS.get(base) or MORE_WORDS.get(base)
    if not words:                                   # an unnamed kind: the title without the ticker and the numbers
        words = re.sub(r"[+-]?\$?\d[\d.,:%]*", "", (title or base).replace(sym, "", 1)).strip(" ·:-").lower() or base
    return words + (" · BACK ON" if back else "")


def price_of(msg, title):
    """the price the alert was sent at, as its text gives it: 'now $x', 'trades $x', '... at $x ·' (DPC Dec 4 2026: 'back over
    the 21 EMA $33.55 (the last close's) at $34.62'), else the first $ amount"""
    for pat in (r"\bnow \$([\d,]+\.?\d*)", r"\btrades \$([\d,]+\.?\d*)", r"\bat \$([\d,]+\.?\d*) ·", r"\$([\d,]+\.?\d*)"):
        m = re.search(pat, msg or "") or (re.search(pat, title or "") if pat == r"\$([\d,]+\.?\d*)" else None)
        if m:
            try:
                return float(m.group(1).replace(",", ""))
            except ValueError:
                pass
    return None


REPO = os.path.dirname(HERE)


def morning_launch(date):
    """the evening scan's launch.json the alerts of that date used: the last version committed before 9:25 AM ET that day
    (git history of setups/launch.json; the job fetches a few days of it), else the file on disk, else None"""
    at = datetime.datetime.fromisoformat(date + "T09:25").replace(tzinfo=ZoneInfo("America/New_York")).isoformat()
    try:
        sha = subprocess.run(["git", "-C", REPO, "log", "-1", "--format=%H", f"--before={at}", "--", "setups/launch.json"],
                             capture_output=True, text=True, check=True).stdout.strip()
        if sha:
            return json.loads(subprocess.run(["git", "-C", REPO, "show", f"{sha}:setups/launch.json"],
                                             capture_output=True, text=True, check=True).stdout)
    except (subprocess.CalledProcessError, ValueError, OSError):
        pass
    path = os.path.join(REPO, "setups", "launch.json")
    if os.path.exists(path):
        print(f"{date}: no launch.json from before that morning in the git history: the ranks are from the file on disk")
        return json.load(open(path))
    return None


def ranks_of(doc, syms):
    """{symbol: [theme or group, its rank text, RS]} as the alerts saw them (the user, Dec 6 2026: "tickers theme as a column,
    and rs of ticker, and rating of group"). The group: the best-ranked of the stock's themes and its industry group, as the
    portal's Group rank column; an industry's '· other' leftover group only for a stock with no ranked theme (as the Earnings
    tab, Dec 6 2026); an industry group that is the same pack as a theme shows the theme"""
    gr = (doc or {}).get("group_rank") or {}
    rows, rs = gr.get("rows") or [], gr.get("rs") or {}
    themes = {r["group"]: r for r in rows if r.get("kind") == "theme"}
    member = collections.defaultdict(list)
    for r in rows:
        for s in set(str(r.get("order_all") or r.get("order") or "").split()):
            member[s].append(themes.get(r.get("same_as")) or r if r.get("kind") == "ind" and r.get("same_as") else r)
    eff = lambda g: min(g["pct"], 89.9) if g.get("loose") else g["pct"]
    out = {}
    for s in syms:
        c = sorted(member.get(s, []), key=lambda g: (-eff(g), g["rank"]))
        g = c[0] if c else None
        if g and g.get("loose"):
            g = next((x for x in c if x.get("kind") == "theme"), g)
        txt = ""
        if g:
            txt = ("★ Top " if g.get("tier") == "Top" else "Strong " if g.get("tier") == "Strong" else "") + f"#{g['rank']}/{g['of']}"
        out[s] = [g["group"] if g else "", txt, rs.get(s)]
    return out


def end_of_day(day, key, kind, title):
    """('Dropped', 'h:mm AM', price) / ('Held', '', None) / ('heads-up', '', None) / ('', '', None): where a trigger stood at
    the close, from the job's own check (alerts.json lost / hold; the portal's ↓ Dropped out box shows the same). VERX Dec 4
    2026: breakout 9:35 $19.14, back under its buy point $18.66 at 3:14 PM ($18.64): Dropped"""
    sym, base, back = kind_of(key)
    if sym in ("grp", "thm") or back:
        return ("", "", None)
    # a failed try: the portal files it under ↓ Dropped out ("touched its buy point, back under", a gap out of base OUT at
    # 9:50 or under the base high at the opening print, an HVE pace faded at 9:50); an HVE CONFIRMED at 9:50 stays in ⚡
    if base in ("touch", "gobopen") or (base == "gob950" and " gap out of base: OUT" in title) or (base == "hve950" and "faded" in title):
        return ("Dropped", "", None)
    if base == "hve950":
        return ("Held", "", None)
    # the 21 EMA heads-up that closed under its 21 EMA (the user, Dec 7 2026, ADMA Dec 4 2026 closed $12.97 under $13.06):
    # the job moves it to ↓ Dropped out at the close (alerts.py ema21_close: lost, why close21)
    l21 = (day.get("lost") or {}).get(key) if base == "ema21zone" else None
    if isinstance(l21, dict) and l21.get("why") == "close21":
        return ("Dropped", "", l21.get("price"))
    if kind != "trigger":
        return ("heads-up", "", None)
    if "lost" not in day:                           # a day saved before Dec 6 2026: the state wasn't kept
        return ("", "", None)
    lost = (day.get("lost") or {}).get(key) or ((day.get("ebd_stopped") or {}).get(key) if base.startswith("ebd") else None)
    if lost:
        at = lost.get("at", "") if isinstance(lost, dict) else ""
        hm = ""
        if at:
            h, m = map(int, at.split(":")[:2])
            hm = f"{(h % 12) or 12}:{m:02d} {'AM' if h < 12 else 'PM'}"
        return ("Dropped", hm, lost.get("price") if isinstance(lost, dict) else None)
    return ("Held", "", None)


def rows_of(day):
    out = []
    for it in day.get("items") or []:
        key = it.get("key") or ""
        sym, base, back = kind_of(key)
        if sym == "summary" or it.get("kind") == "summary":
            continue
        title, msg = it.get("title") or "", it.get("msg") or ""
        out.append({"date": day.get("date"), "time": it.get("time") or "", "symbol": "" if sym == "grp" else sym,
                    "type": type_words(key, title), "kind": it.get("kind") or "",
                    "back": back, "title": title, "price": None if sym == "grp" else price_of(msg, title),
                    "text": msg, "key": key, "tv": it.get("tv") or "",
                    "rank": (day.get("ranks") or {}).get(sym) or ["", "", None],
                    "eod": end_of_day(day, key, it.get("kind") or "", title)})
    return out


def save_day(src, out_dir):
    day = json.load(open(src))
    date = day.get("date")
    if not date or not re.match(r"\d{4}-\d{2}-\d{2}$", date):
        sys.exit(f"{src}: no date")
    keep = {"date": date, "items": day.get("items") or [], "log": day.get("log") or []}
    # where each trigger stood at the close (the job's hold check; Dec 6 2026) and the ranks the alerts saw
    for k in ("lost", "back", "hold", "ebd_stopped"):
        keep[k] = day.get(k) or {}
    path = os.path.join(out_dir, "days", date + ".json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    old = json.load(open(path)) if os.path.exists(path) else None
    syms = sorted({kind_of(it.get("key") or "")[0] for it in keep["items"]} - {"grp", "thm", "summary", ""})
    keep["ranks"] = (old or {}).get("ranks") or ranks_of(morning_launch(date), syms)
    if old and len(old.get("items") or []) > len(keep["items"]):
        print(f"{date}: the saved copy has more alerts ({len(old['items'])} vs {len(keep['items'])}): kept")
        return False
    if old == keep:
        print(f"{date}: already saved, no change")
        return False
    json.dump(keep, open(path, "w"), indent=1)
    print(f"{date}: saved {len(keep['items'])} alerts")
    return True


def build_xlsx(out_dir):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font, PatternFill
    from openpyxl.utils import get_column_letter
    ddir = os.path.join(out_dir, "days")
    days = sorted(f[:-5] for f in os.listdir(ddir) if re.match(r"\d{4}-\d{2}-\d{2}\.json$", f))
    rows = []
    for d in days:
        rows += sorted(rows_of(json.load(open(os.path.join(ddir, d + ".json")))), key=lambda r: r["time"])
    wb = Workbook()
    ws = wb.active
    ws.title = "All alerts"
    head = ["Date", "Time (ET)", "Symbol", "Alert type", "Heads-up / Trigger", "Back on?", "Price in the alert",
            "End of day", "Theme / group", "Group rank", "RS", "Alert title", "Full alert text", "Chart"]
    widths = [11, 9, 9, 34, 12, 9, 11, 10, 30, 14, 6, 60, 90, 9]
    ws.append(head)
    bold, fill = Font(bold=True), PatternFill("solid", fgColor="DDEBF7")
    for c in ws[1]:
        c.font, c.fill = bold, fill
    for r in rows:
        eod, rk = r["eod"], r["rank"]
        ws.append([r["date"], r["time"], r["symbol"], r["type"], r["kind"], "BACK ON" if r["back"] else "", r["price"],
                   eod[0], rk[0], rk[1], rk[2], r["title"], r["text"], "chart" if r["tv"] else ""])
        n = ws.max_row
        if r["tv"]:
            c = ws.cell(row=n, column=14)
            c.hyperlink, c.font = "https://www.tradingview.com/chart/?symbol=" + r["tv"], Font(color="0563C1", underline="single")
        ws.cell(row=n, column=7).number_format = "0.00"
        if eod[0] in ("Dropped", "Held"):
            ws.cell(row=n, column=8).font = Font(bold=True, color="C00000" if eod[0] == "Dropped" else "2E7D32")
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[get_column_letter(i)].width = w
    ws.freeze_panes = "D2"
    ws.auto_filter.ref = f"A1:{get_column_letter(len(head))}{max(ws.max_row, 2)}"

    ct = wb.create_sheet("Count by type")
    count = collections.Counter((r["type"], r["date"]) for r in rows)
    types = sorted({r["type"] for r in rows}, key=lambda t: (-sum(v for (tt, _), v in count.items() if tt == t), t))
    ct.append(["Alert type", "All days"] + days)
    for c in ct[1]:
        c.font, c.fill = bold, fill
    for t in types:
        ct.append([t, sum(count[(t, d)] for d in days)] + [count[(t, d)] or None for d in days])
    ct.append(["All alerts", len(rows)] + [sum(1 for r in rows if r["date"] == d) for d in days])
    for c in ct[ct.max_row]:
        c.font = bold
    ct.column_dimensions["A"].width = 38
    for i in range(2, len(days) + 3):
        ct.column_dimensions[get_column_letter(i)].width = 11
    ct.freeze_panes = "B2"

    nt = wb.create_sheet("Notes")
    for line in [
        "Every alert of every saved day, one row each (the GitHub job's alerts: phone and portal). Added each evening; nothing is overwritten.",
        f"Days in this file: {days[0]} to {days[-1]} ({len(days)} trading days, {len(rows)} alerts)." if days else "No days yet.",
        "Filter: the arrows on the header row (e.g. Symbol = FFIV, or Alert type = episodic pivot).",
        "Price in the alert: the price its text gives (the 'now' price when it says one); empty for group moves.",
        "BACK ON: the alert met its rules again later that day (its first alert has its own row).",
        "End of day: where a trigger stood at the close (the job's own check, the same as the portal's boxes): Dropped = out of its",
        "box, Held = still meeting its rules; heads-up = not tracked. A failed",
        "try ('touched its buy point, back under', a gap out of base OUT) is Dropped, and so is a 21 EMA heads-up",
        "('at its 21 EMA') that closed under its 21 EMA (from Dec 7 2026). Days saved before Dec 7 2026 have it only from Dec 4 on.",
        "Theme / group, Group rank, RS: as the alerts saw them (the evening scan before that morning): the best-ranked of the",
        "stock's themes and its industry group (an industry's '· other' leftover group only with no ranked theme); ★ Top = top 3%,",
        "Strong = 3-10%. RS = market rank 1-99.",
        "Not in it: the portal's own alerts (they live in the browser only), the evening heads-ups sent after the close,",
        "and the batch lines ('12 more heads-ups'): each of their alerts has its own row.",
        "The saved day files (logs/alerts/days) keep each day's full log too."]:
        nt.append([line])
    nt.column_dimensions["A"].width = 130
    # the portal's voice order (the user, Dec 6 2026: "put that into excel in new sheet so i dont ask next time"); from
    # docs/index.html announce() / BOX_RANK: keep in step when the read-out order changes
    ro = wb.create_sheet("Read-out order")
    ro.append(["Order", "What is read", "Example"])
    for c in ro[1]:
        c.font, c.fill = bold, fill
    for line in [
        (1, "⚡ Power day / Episodic pivot / HVE (on pace, confirmed) / EP pullback", "Power day, S, above 1 month high, volume 16 times, R S 96"),
        (2, "A stock with 2+ triggers in different boxes in the same check, volume 1x+: ONE line naming them (highest volume first)",
         "A B C, episodic pivot and pattern breakout, Base top, 151.25, volume 4.1 times (a power day is named 'episodic pivot' here)"),
        (3, "Start days", "Start day, W K, volume 1.8 times"),
        (4, "Theme moving up (3+ morning breakouts in one theme)", "Theme moving up, Cybersecurity, 3 breakouts"),
        (5, "🔻 Earnings breakdown shorts, then 🔻 parabolic / blow-off shorts", "Blow-off short, I O N Q, lost previous day high"),
        (6, "📈 Morning breakouts, then breakouts not in trend", "Morning breakout, A R M, above 1 month, volume 1.8 times"),
        (7, "🚀 Launching now", "Launching now, two stars, K D, volume 3.1 times"),
        (8, "🎯 Pattern breakouts (the FLAT TOP BREAKOUT is one of them, read in the same step)", "Pattern breakout, M H K, Base top, 151.25, volume 4.1 times, base 5 days / Flat top breakout, P T R N, volume 0.7 times"),
        (9, "↩️ Pullback entries (retests)", "Pullback entry, P T R N"),
        (10, "👥 Group moves", "Group move, Cybersecurity"),
        (11, "👀 Heads-ups", "News gap, S, up 9.5 percent, above 1 month high"),
        (12, "⏰ Pre-market", "Pre-market. Claude B grades are in ..."),
    ]:
        ro.append(list(line))
    ro.append([])
    for line in ["Inside the same step: more stars first, then the order above.",
                 "Only the first 3 lines of one check are read, then 'And N more'. The sounds play first (at most 3 kinds), then the voice.",
                 "The phone push (GitHub's job) is separate: one push a stock a check, its loudest alert first (a trigger before a heads-up),",
                 "e.g. 'PD POWER DAY on earnings + START DAY'.",
                 "A stock gets a power day OR an episodic pivot in one check, never both; an EP can be followed later by a power day, not the reverse."]:
        ro.append(["", line])
    ro.column_dimensions["A"].width, ro.column_dimensions["B"].width, ro.column_dimensions["C"].width = 7, 95, 90
    # the base breakout and its retest, with PTRN Dec 2-4 2026 (the user, Dec 6 2026: "base breakout retest explain, add to
    # excel, so i dont ask again, with your example it was clear"); from scanner/launch.py (rlv, retest zone, retest_try) and
    # radar/epp.py check_level15: keep in step when those rules change
    br = wb.create_sheet("Breakout & retest")
    br.append(["Step", "Rule", "PTRN example (the engine's read before Dec 7 2026: broke out Dec 2, retest Dec 4; ADR 7%; from Dec 7 the flat top read below)"])
    for c in br[1]:
        c.font, c.fill = bold, fill
    for line in [
        ("Base high: bodies' top", "The highest candle body of the base (each day the higher of its open and close). THIS is the breakout level every retest rule uses", "$21.36"),
        ("Base high: wick high", "The highest point of the base. Only the top of the band / zone", "$22.19"),
        ("Breakout", "A CLOSE over the wick high (within 0.5% over it = a breakout with caution). A close over the bodies' top but under the wick high is NOT a breakout: the level does not change", "Dec 2: closed over $22.19"),
        ("Band (the level)", "Bodies' top to wick high", "$21.36 - $22.19"),
        ("Retest zone (where a touch counts)", "From 1.5 ADR under the bodies' top up to the wick high: the band plus room for a dip a bit under the base (an undercut)", "$19.12 - $22.19"),
        ("Pullback candidate", "After the breakout its highest WICK got 1.25 ADR or more over the bodies' top (since Dec 7 2026; was a close, LSCC), then the pullback's low is 1.5 ADR or more under the highest high since the breakout; from the day after the breakout", "Met: the zone was armed for Dec 4"),
        ("Touch", "A low into the zone (at or under the wick high)", "9:30 candle low $20.96"),
        ("Off for the day", "A low under the zone's bottom before a buy", "Low $20.71 stayed over $19.12: still on"),
        ("Heads-up", "The price in the zone: 'pulling back to its breakout level' (+ the 10 / 21 / 50 EMA when they sit at the level)", "9:35 $21.48: + 10 EMA & 21 EMA"),
        ("15-minute BUY (from 10:00)", "The first 15-minute candle after a touch candle that CLOSES over: the previous candle's high, the last touch candle's close, the bodies' top and VWAP. Stop = the lowest low since the touch", "10:00 candle closed $21.75 over $21.50 (9:45 high), $21.24 (last touch close), $21.36, VWAP: BUY, stop $20.71"),
        ("3:45 PM backup", "No 15-minute BUY that day: the price holding over the bodies' top and the 21 EMA into the close (says over or UNDER VWAP)", "Not needed: the 15-minute BUY came first (one buy a day)"),
        ("Retest held (evening scan)", "The day CLOSES back over the bodies' top and the 21 EMA (over the 10 EMA, unless the low tested the 21 EMA and reclaimed it)", "Dec 4 closed $22.74, over $21.36"),
        ("Only the highest CLOSE counts for holding", "Holding = closes over the bodies' top ($21.36); a close over the wick high ($22.19) is not needed", ""),
        ("", "", ""),
        ("FLAT TOP UNDER A LONE WICK (live Dec 7 2026)", "The extra case: the engine waits for a close over the wick (PTRN Dec 2); the flat top under it breaks first. Then the band below replaces the bodies' top / wick high for the retest", "PTRN Dec 1 - Dec 4 2026"),
        ("Flat top", "3+ tries of the same ceiling INSIDE the base (from the base's high, not the advance before it); a try = a high within 0.25 ADR of it; days in a row = one try", "Nov 13-16, Nov 18-19, Nov 23-24 (ceiling $21.00)"),
        ("Lone wick (left out whole)", "The base's high day poked more than 0.25 ADR over every later high, closed back at or under them, never tried again", "Nov 12: H $22.19, O $21.09, C $20.95"),
        ("Flat-top band (the retest level)", "The tries' highest close (bottom: the level the BUY / held closes over) to their highest high (top: where a touch starts)", "$20.71 (Nov 23 close) - $21.00 (Nov 13)"),
        ("FLAT TOP BREAKOUT (the alert)", "The price trades over the band top, from a close at or under it; no gap, no opening range, no volume minimum (the pace in the text); ADR 4%+; read out in the 🎯 step", "Dec 1: first trade over $21.00 at 12:45 PM, closed $21.36 on 0.7x"),
        ("Becomes the retest level", "A close over the band top, then the launch / base breakout within 5 sessions with every close held over the band top", "Dec 1 closed $21.36, Dec 2 launched: level $20.71-21.00 from Dec 1"),
        ("Touch zone", "The band top down to 1.5 ADR under the band bottom (nothing over the band top counts); the other retest rules as above", "$21.00 down to $18.54"),
        ("Touch / BUY", "As above, on the band", "9:33 low $20.96 (touch), 9:53 low $20.71; 10:00 candle closed $21.75 = BUY, stop $20.71"),
    ]:
        br.append(list(line))
    for row in br.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    br.column_dimensions["A"].width, br.column_dimensions["B"].width, br.column_dimensions["C"].width = 30, 90, 60
    path = os.path.join(out_dir, "alerts_log.xlsx")
    wb.save(path)
    print(f"{path}: {len(rows)} alerts, {len(days)} days")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(HERE), "logs", "alerts")
    if save_day(sys.argv[1], out) or not os.path.exists(os.path.join(out, "alerts_log.xlsx")):
        build_xlsx(out)            # rebuilt only when a day changed (the file would differ only in its timestamp)
