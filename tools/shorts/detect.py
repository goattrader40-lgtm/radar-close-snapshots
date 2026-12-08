"""Squeeze / Flag short detection, same rules as the Pine script (keep both in step)."""
P = dict(or_min=0.5, or_max=1.25, or_close_pos=0.30, lvl_tol=0.10, use_lvl=True,
         sq_high=0.50, sq_high_first=0.65, sq_high_rise=0.05, sq_close=0.25, sq_close_rise=0.10, sq_body=0.35,
         sq_wick=0.15, sq_min=2, fl_high=0.50, fl_min=2, last_trig="10:10")

def tmin(s): h, m = s.split(":"); return int(h) * 60 + int(m)

def detect(c, ctx, p=P):
    """c: list of 5-min candles dict(tm,o,h,l,c,vw) from 9:30; ctx: po,ph,pc,adr(%). Returns list of signals."""
    if len(c) < 4 or c[0]["tm"] != "9:30": return []
    o = c[0]; rng = o["h"] - o["l"]
    if rng <= 0 or not (o["c"] < o["o"]): return []
    adr_px = ctx["adr"] / 100 * ctx["pc"]
    if not (p["or_min"] * adr_px <= rng <= p["or_max"] * adr_px): return []
    if (o["c"] - o["l"]) / rng > p["or_close_pos"]: return []
    lv = []
    for name, L in (("PDH", ctx["ph"]), ("PDO", ctx["po"]), ("PDC", ctx["pc"])):
        if o["h"] >= L and o["c"] < L and o["o"] <= L + p["lvl_tol"] * adr_px: lv.append(name)
    if p["use_lvl"] and not lv: return []
    mid = o["l"] + 0.5 * rng
    out = []
    last = tmin(p["last_trig"])
    # ---- squeeze
    n = 0; lowest = o["l"]; ph = o["h"]; pcl = None
    for b in c[1:]:
        if tmin(b["tm"]) > last: break
        if n >= p["sq_min"] and b["l"] < lowest:
            if b["c"] < b["vw"]:
                out.append(dict(kind="SQUEEZE", tm=b["tm"], entry=round(min(lowest - 0.01, b["o"]), 2), n=n, levels="-".join(lv),
                                or_h=o["h"], or_l=o["l"], vwap=round(b["vw"], 2), close=b["c"]))
            break
        lim = p["sq_high_first"] if n == 0 else p["sq_high"]
        ok = (b["h"] <= o["l"] + lim * rng and b["h"] <= ph + p["sq_high_rise"] * rng
              and o["l"] <= b["c"] <= o["l"] + p["sq_close"] * rng
              and (pcl is None or b["c"] <= pcl + p["sq_close_rise"] * rng)
              and abs(b["c"] - b["o"]) <= p["sq_body"] * rng and b["l"] >= o["l"] - p["sq_wick"] * rng)
        if not ok: break
        n += 1; lowest = min(lowest, b["l"]); ph = b["h"]; pcl = b["c"]
    # ---- flag
    fl = []
    for b in c[1:]:
        if tmin(b["tm"]) > last: break
        if len(fl) >= p["fl_min"] and b["l"] < fl[-1]["l"]:
            if b["c"] < b["vw"]:
                out.append(dict(kind="FLAG", tm=b["tm"], entry=round(min(fl[-1]["l"] - 0.01, b["o"]), 2), n=len(fl), levels="-".join(lv),
                                or_h=o["h"], or_l=o["l"], vwap=round(b["vw"], 2), close=b["c"]))
            break
        if b["l"] < o["l"] or b["h"] > o["l"] + p["fl_high"] * rng or b["c"] >= b["vw"]: break
        if fl and not (b["h"] > fl[-1]["h"] and b["l"] > fl[-1]["l"]): break
        fl.append(b)
    return out

def outcome(c, sig):
    """Short at sig entry; out at the first 5-min close over VWAP (at that close), else at the day's last close."""
    i = next(k for k, b in enumerate(c) if b["tm"] == sig["tm"])
    e = sig["entry"]; risk = sig["vwap"] - e
    low = c[i]["l"]; ex = None; ext = None
    for b in c[i + 1:]:
        if b["c"] > b["vw"]:
            ex, ext = b["c"], b["tm"]; break
        low = min(low, b["l"])
    if ex is None: ex, ext = c[-1]["c"], c[-1]["tm"] + " (close)"
    return dict(exit=ex, exit_tm=ext, low=low, pnl_pct=round((e - ex) / e * 100, 2),
                best_r=round((e - low) / risk, 1) if risk > 0 else None,
                r=round((e - ex) / risk, 2) if risk > 0 else None, worked=ex < e)
