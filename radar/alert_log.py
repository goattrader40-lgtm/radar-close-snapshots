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
import collections, json, os, re, sys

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
                    "text": msg, "key": key, "tv": it.get("tv") or ""})
    return out


def save_day(src, out_dir):
    day = json.load(open(src))
    date = day.get("date")
    if not date or not re.match(r"\d{4}-\d{2}-\d{2}$", date):
        sys.exit(f"{src}: no date")
    keep = {"date": date, "items": day.get("items") or [], "log": day.get("log") or []}
    path = os.path.join(out_dir, "days", date + ".json")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    old = json.load(open(path)) if os.path.exists(path) else None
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
    head = ["Date", "Time (ET)", "Symbol", "Alert type", "Heads-up / Trigger", "Back on?", "Price in the alert", "Alert title",
            "Full alert text", "Chart"]
    widths = [11, 9, 9, 34, 12, 9, 11, 60, 90, 9]
    ws.append(head)
    bold, fill = Font(bold=True), PatternFill("solid", fgColor="DDEBF7")
    for c in ws[1]:
        c.font, c.fill = bold, fill
    for r in rows:
        ws.append([r["date"], r["time"], r["symbol"], r["type"], r["kind"], "BACK ON" if r["back"] else "", r["price"],
                   r["title"], r["text"], "chart" if r["tv"] else ""])
        if r["tv"]:
            c = ws.cell(row=ws.max_row, column=10)
            c.hyperlink, c.font = "https://www.tradingview.com/chart/?symbol=" + r["tv"], Font(color="0563C1", underline="single")
        ws.cell(row=ws.max_row, column=7).number_format = "0.00"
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
        "Not in it: the portal's own alerts (they live in the browser only), the evening heads-ups sent after the close,",
        "and the batch lines ('12 more heads-ups'): each of their alerts has its own row.",
        "The saved day files (logs/alerts/days) keep each day's full log too."]:
        nt.append([line])
    nt.column_dimensions["A"].width = 130
    path = os.path.join(out_dir, "alerts_log.xlsx")
    wb.save(path)
    print(f"{path}: {len(rows)} alerts, {len(days)} days")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(HERE), "logs", "alerts")
    if save_day(sys.argv[1], out) or not os.path.exists(os.path.join(out, "alerts_log.xlsx")):
        build_xlsx(out)            # rebuilt only when a day changed (the file would differ only in its timestamp)
