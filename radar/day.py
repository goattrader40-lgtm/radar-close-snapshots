#!/usr/bin/env python3
"""Theme & Group Radar: one GitHub job runs the whole market day.

  python3 radar/day.py day      # the full day (default): pre-market scans, 5-minute live prices, then the close
  python3 radar/day.py daily    # only the after-close refresh (pipeline + track record), now
  python3 radar/day.py live     # one live update, now (works any time)

Timeline (ET, trading days):
  8:25, 8:40   start the "Pre-market scan" workflow (if today's scan isn't saved yet)
  8:45, 8:55, 9:00, 9:10, 9:20   start the "Code grader" workflow after that update's pre-market prices (in by 9:05)
  9:30-4:10    every 5 minutes: live prices -> live.json on the radar-data branch
  9:31-11:00   every minute in between: the stocks up 2%+ re-read for the portal's tables, and their opening ranges
               (radar/movers.py, radar/levels.py) -> live.json with "fast_at", levels.json
  9:31-12:00, 3:00-4:00   every minute in between: the launch watch list and the followed launches (radar/fast.py),
               for the big gap-up alerts and the breakouts
               (catalyst gaps, power days, A+/A launches; 9:31-9:34 their early heads-ups, before the volume
               means anything); alerts.json is published when one is sent
  4:06         start the "Close snapshot" workflow (if today's isn't saved yet)
  after it     pipeline.py (themes, groups, gainers, 1W/1M/3M, ADR, 200-day SMA) + gradelog.py update
               -> stocks.json, themes.json, build.json, gradelog.json on radar-data, and the job ends.
A GitHub job can run 6 hours at most, so after about 5h40m the job starts a fresh copy of itself
and stops; the copy carries on. Started by the schedule, or by hand (Actions -> Radar day -> Run workflow).
"""
import datetime, json, os, re, subprocess, sys, time, zoneinfo

NY = zoneinfo.ZoneInfo("America/New_York")
REPO = os.environ.get("GITHUB_REPOSITORY", "goattrader40-lgtm/radar-close-snapshots")
HERE = os.path.dirname(os.path.abspath(__file__))
WORK, OUT = "/tmp/radar/work", "/tmp/radar/out"
HOLIDAYS = set("2026-11-26 2026-12-25 2027-01-01 2027-01-18 2027-02-15 2027-03-26 2027-05-31 2027-06-18 "
               "2027-07-05 2027-09-06 2027-11-25 2027-12-24".split())
BUDGET = 5 * 3600 + 40 * 60
T0 = time.monotonic()


def log(*a):
    print(datetime.datetime.now(NY).strftime("%H:%M:%S"), *a, flush=True)


def sh(*a, check=True, cwd=None):
    r = subprocess.run(a, capture_output=True, text=True, cwd=cwd)
    if check and r.returncode:
        raise RuntimeError(f"{' '.join(a)} failed ({r.returncode}): {r.stderr.strip()[-800:]}")
    return r


def now():
    return datetime.datetime.now(NY)


def hm(t):
    return (t.hour, t.minute)


def trading_day(d):
    return d.weekday() < 5 and d.isoformat() not in HOLIDAYS


def data_file(name):
    """a file from the radar-data branch, or None"""
    sh("git", "fetch", "-q", "--depth", "1", "origin", "+refs/heads/radar-data:refs/remotes/origin/radar-data", check=False)
    r = sh("git", "show", f"refs/remotes/origin/radar-data:{name}", check=False)
    return r.stdout if r.returncode == 0 else None


def main_file(path):
    sh("git", "fetch", "-q", "--depth", "1", "origin", "+refs/heads/main:refs/remotes/origin/main", check=False)
    r = sh("git", "show", f"refs/remotes/origin/main:{path}", check=False)
    return r.stdout if r.returncode == 0 else None


def dispatch(workflow, **inputs):
    args = ["gh", "workflow", "run", workflow, "--repo", REPO, "--ref", "main"]
    for k, v in inputs.items():
        args += ["-f", f"{k}={v}"]
    r = sh(*args, check=False)
    log(f"started {workflow}" if r.returncode == 0 else f"could not start {workflow}: {r.stderr.strip()[:300]}")
    return r.returncode == 0


def premarket_saved_today():
    txt = main_file("premarket/latest.json")
    try:
        return json.loads(txt)["date"] == now().date().isoformat()
    except Exception:
        return False


def close_saved_today():
    """main's close/latest.json holds TODAY's closes, saved after the 4 PM close. Until Dec 23 2026 only the file's save
    time was looked at: a save made in the morning (Dec 18 2026 9:13 AM, Thursday's closes saved late; Dec 23 6:36 AM,
    with Monday's rows) read as "today's close is saved", so the 4:06 PM step did not start the close job and the
    refresh ran without the day's close. Now: most of its rows are dated today and it was saved today at 4:00 PM or later."""
    txt = main_file("close/latest.json")
    try:
        d = json.loads(txt)
        today = now().date().isoformat()
        days = {}
        for r in d["rows"]:
            days[r.get("date")] = days.get(r.get("date"), 0) + 1
        return max(days, key=days.get) == today and d["saved_at"][:10] == today and d["saved_at"][11:16] >= "16:00"
    except Exception:
        return False


def live_once():
    os.makedirs(OUT, exist_ok=True)
    for name in ("stocks.json", "themes.json"):
        txt = data_file(name)
        if not txt:
            log(f"no {name} on radar-data yet: run the daily refresh first")
            return False
        open(os.path.join(OUT, "base_" + name), "w").write(txt)
    extra = []
    et = data_file("etfs.json")
    if et:
        open(os.path.join(OUT, "base_etfs.json"), "w").write(et)
        extra += ["--etfs", os.path.join(OUT, "base_etfs.json")]
    vp = data_file("volprofile.json")
    if vp:
        open(os.path.join(OUT, "base_volprofile.json"), "w").write(vp)
        extra += ["--profile", os.path.join(OUT, "base_volprofile.json"), "--sipcal", os.path.join(OUT, "sipcal.json")]
    load_opens()
    r = sh(sys.executable, os.path.join(HERE, "live.py"), os.path.join(OUT, "base_stocks.json"),
           os.path.join(OUT, "base_themes.json"), os.path.join(OUT, "live.json"), "--force", *extra, check=False)
    log("live:", (r.stdout or r.stderr).strip()[-300:])
    if r.returncode:
        return False
    files = [os.path.join(OUT, "live.json")]
    # the movers' 1- / 2- / 5-minute opening ranges, for the portal's + Filter "Above ORH" (radar/levels.py; the user,
    # Nov 9 2026; from 9:31 with the 1-minute range: Nov 17 2026)
    if (9, 31) <= hm(now()) < (16, 0):
        load_levels()
        r2 = sh(sys.executable, os.path.join(HERE, "levels.py"), os.path.join(OUT, "live.json"), os.path.join(OUT, "levels.json"), check=False)
        log((r2.stdout or r2.stderr).strip()[-200:])
        if r2.returncode == 0 and os.path.exists(os.path.join(OUT, "levels.json")):
            files.append(os.path.join(OUT, "levels.json"))
    if os.path.exists(os.path.join(OUT, "opens.json")):
        files.append(os.path.join(OUT, "opens.json"))      # the day's opens, for a fresh job after the handover
    # phone alerts: launches and breakouts as they happen (radar/alerts.py; sent when NTFY_TOPIC is set)
    lj = main_file("setups/launch.json")
    if lj:
        open(os.path.join(OUT, "launch.json"), "w").write(lj)
        # the morning record (9:30-11:00): what the live data showed for the watch list's movers (radar/livelog.py)
        hp = load_history()
        sh(sys.executable, os.path.join(HERE, "livelog.py"), os.path.join(OUT, "live.json"), os.path.join(OUT, "launch.json"), hp,
           os.path.join(OUT, "sipcal.json"), check=False)
        if os.path.exists(hp):
            files.append(hp)
        load_alert_state()
        r = sh(sys.executable, os.path.join(HERE, "alerts.py"), os.path.join(OUT, "live.json"), os.path.join(OUT, "launch.json"),
               os.path.join(OUT, "alerts.json"), *premarket_args(), *codenews_args(), *morning_args(), *lists_args(), *resistance_args(), *events_args(), *epp_args(), *para_args(), *hve_args(), *bflag_args(), check=False)
        log((r.stdout or r.stderr).strip()[-600:])
        if r.returncode == 0 and os.path.exists(os.path.join(OUT, "alerts.json")):
            files.append(os.path.join(OUT, "alerts.json"))
    sh(sys.executable, os.path.join(HERE, "publish.py"), "live " + now().strftime("%F %H:%M"), *files)
    shorts_once(os.path.join(OUT, "live.json"))
    return True


def load_alert_state():
    """what was alerted today: this job's own copy, else the radar-data branch's (a fresh job after a handover)"""
    p = os.path.join(OUT, "alerts.json")
    try:
        if json.load(open(p)).get("date") == now().date().isoformat():
            return
    except Exception:
        pass
    st = data_file("alerts.json")
    if st:
        open(p, "w").write(st)


def shorts_once(live_p, fast=False, pre=False):
    """the SHORT side (radar/shorts.py; the user, Jan 2 2027: apart from the buy side's alerts and boxes): after the buy side's
    alerts are sent and published, its own record radar-data shorts.json. Never at the cost of anything else: every error stops here"""
    try:
        p, dn = os.path.join(OUT, "shorts.json"), os.path.join(OUT, "downtrend.json")
        txt = None if os.path.exists(dn) else main_file("setups/downtrend.json")
        if txt:
            open(dn, "w").write(txt)
        if not os.path.exists(dn):
            return
        today = now().date().isoformat()
        try:
            st = json.load(open(p))
        except Exception:
            st = {}
        if st.get("date") != today:                    # a fresh job after a handover: the branch's record of today
            old = data_file("shorts.json")
            st = json.loads(old) if old else {}
            if st.get("date") == today:
                json.dump(st, open(p, "w"))
        args = [*premarket_args(), "--down", dn]
        if pre:
            r = sh(sys.executable, os.path.join(HERE, "shorts.py"), "--pre", live_p, os.path.join(OUT, "launch.json"), p, os.path.join(OUT, "codenews.json"),
                   os.path.join(OUT, "pm_themes.json"), os.path.join(OUT, "pm_stocks.json"), *args, check=False)
        else:
            if fast:                                    # its own quotes: every stock watched for a gap down to 9:35, then the names already moving
                d = json.load(open(dn))
                syms = sorted(set(d.get("gap") or {}) | {r["symbol"] for r in d["rows"] if (r.get("pl") or {}).get("gb")}) if hm(now()) < (9, 35) else \
                    sorted({k.split(":")[0] for k in st.get("sent") or [] if ":dn" in k} | set((st.get("dn") or {}).get("gapped") or []))
                if not syms:
                    return
                json.dump(syms, open(os.path.join(OUT, "shorts_syms.json"), "w"))
                live_p = os.path.join(OUT, "live_shorts.json")
                r = sh(sys.executable, os.path.join(HERE, "fast.py"), *[os.path.join(OUT, f) for f in ("launch.json", "base_stocks.json", "base_volprofile.json", "sipcal.json")],
                       live_p, "--shorts", os.path.join(OUT, "shorts_syms.json"), check=False)
                if r.returncode:
                    log("shorts, quotes:", (r.stderr or r.stdout).strip()[-200:])
                    return
            r = sh(sys.executable, os.path.join(HERE, "shorts.py"), live_p, os.path.join(OUT, "launch.json"), p, *(["--fast"] if fast else []), *codenews_args(), *args, check=False)
        txt = (r.stdout or r.stderr).strip()
        last = txt.splitlines()[-1] if txt else ""
        if r.returncode or not last.startswith("shorts: 0 new") or "changed" in last:
            log("shorts:", txt[-500:])
        if r.returncode == 0 and os.path.exists(p) and (not last.startswith("shorts: 0 new") or "changed" in last):
            sh(sys.executable, os.path.join(HERE, "publish.py"), "shorts " + now().strftime("%F %H:%M"), p)
    except Exception as e:
        log("shorts:", repr(e)[:300])


def load_levels():
    """today's opening ranges (radar/levels.py): this job's own copy, else the radar-data branch's (a fresh job after a handover)"""
    p = os.path.join(OUT, "levels.json")
    try:
        if json.load(open(p)).get("date") == now().date().isoformat():
            return
    except Exception:
        pass
    st = data_file("levels.json")
    try:
        if st and json.loads(st).get("date") == now().date().isoformat():
            open(p, "w").write(st)
    except Exception:
        pass


def load_opens():
    """the day's opens (radar/live.py fill_opens: the movers' opens from the first 1-minute bar, kept for the day): this
    job's own copy, else the radar-data branch's. A fresh job after the noon handover started with none and took Yahoo's
    quote open instead (EPAM Nov 5 2026: gap +14.9% in the 9:35 alerts, +13.7% in the afternoon's): one open all day"""
    p = os.path.join(OUT, "opens.json")
    try:
        if json.load(open(p)).get("date") == now().date().isoformat():
            return
    except Exception:
        pass
    st = data_file("opens.json")
    try:
        if st and json.loads(st).get("date") == now().date().isoformat():
            open(p, "w").write(st)
    except Exception:
        pass


def load_history():
    """the morning record's file (radar/livelog.py): this job's own copy, else the radar-data branch's (a fresh job after a handover)"""
    p = os.path.join(OUT, "live_history.json")
    try:
        if json.load(open(p)).get("date") == now().date().isoformat():
            return p
    except Exception:
        pass
    if (now().hour, now().minute) < (11, 0):
        st = data_file("live_history.json")
        if st:
            open(p, "w").write(st)
    return p


def morning_args():
    """the morning breakout settings (alerts/morning.json on main, saved by the portal; none = the defaults) and the
    Earnings tab (the alerts' news), as alerts.py arguments; re-read every 2 minutes (the user saves them before 9:25)"""
    p, p2, pe = os.path.join(OUT, "morning.json"), os.path.join(OUT, "morning2.json"), os.path.join(OUT, "earnings_now.json")
    if not (os.path.exists(p) and time.time() - os.path.getmtime(p) < 120):
        txt = main_file("alerts/morning.json")
        open(p, "w").write(txt if txt else "{}")
        # the second box, the stocks not in trend (the user, Nov 18 2026): alerts/morning2.json; none saved = "{}" = a copy
        # of the first box's settings with the trend boxes off (alerts.py load_morning2)
        txt = main_file("alerts/morning2.json")
        open(p2, "w").write(txt if txt else "{}")
    if not (os.path.exists(pe) and time.time() - os.path.getmtime(pe) < 600):
        txt = data_file("earnings.json")
        if txt:
            open(pe, "w").write(txt)
    return ["--morning", p, "--morning2", p2] + (["--earnings", pe] if os.path.exists(pe) else [])


def resistance_args():
    """the levels overhead at the last close (setups/resistance.json on main, the evening scan) for the morning boxes' level
    tick boxes, as fast.py / alerts.py arguments; read once a job"""
    p = os.path.join(OUT, "resistance.json")
    if not os.path.exists(p):
        txt = main_file("setups/resistance.json")
        if txt:
            open(p, "w").write(txt)
    return ["--resistance", p] if os.path.exists(p) else []


def lists_args():
    """the Watchlist's lists (setups/latest.json on main) for the 9:31-9:34 gap heads-up of the followed names, as fast.py /
    alerts.py arguments; read once a job (the evening scan writes it after the close)"""
    p = os.path.join(OUT, "setups_latest.json")
    if not os.path.exists(p):
        txt = main_file("setups/latest.json")
        if txt:
            open(p, "w").write(txt)
    return ["--lists", p] if os.path.exists(p) else []


def epp_args():
    """tonight's EP pullbacks (setups/ep_pullback.json on main, the evening scan) for the READY / BUY alerts, as fast.py /
    alerts.py arguments; read once a job"""
    p = os.path.join(OUT, "ep_pullback.json")
    if not os.path.exists(p):
        txt = main_file("setups/ep_pullback.json")
        if txt:
            open(p, "w").write(txt)
    return ["--epp", p] if os.path.exists(p) else []


def hve_args():
    """the record volumes (setups/hve.json on main, scanner/hve.py, the evening scan) for the ON PACE FOR HVE alert (radar/
    alerts.py find_hve), as alerts.py arguments; read once a job"""
    p = os.path.join(OUT, "hve.json")
    if not os.path.exists(p):
        txt = main_file("setups/hve.json")
        if txt:
            open(p, "w").write(txt)
    return ["--hve", p] if os.path.exists(p) else []


def bflag_args():
    """last night's BULL FLAG list (setups/bullflag.json on main, scanner/bullflag.py) for the BULL FLAG BREAKOUT alert (radar/
    alerts.py find_bullflag), as alerts.py arguments; read once a job"""
    p = os.path.join(OUT, "bullflag.json")
    if not os.path.exists(p):
        txt = main_file("setups/bullflag.json")
        if txt:
            open(p, "w").write(txt)
    return ["--bflag", p] if os.path.exists(p) else []


def para_args():
    """last night's parabolic shorts list (setups/parabolic.json on main, scanner/parabolic.py) for the GAP UP / SHORT /
    RE-ENTRY / COVER alerts (radar/alerts.py find_para), as alerts.py arguments; read once a job"""
    p = os.path.join(OUT, "parabolic.json")
    if not os.path.exists(p):
        txt = main_file("setups/parabolic.json")
        if txt:
            open(p, "w").write(txt)
    return ["--para", p] if os.path.exists(p) else []


def events_args():
    """the bellwether events (radar/event.py -> radar-data events.json) for the alerts' "why" line, as alerts.py arguments"""
    try:                                       # the switch: off = the Event card only, the alerts are left exactly as they are
        if not json.load(open(os.path.join(HERE, "bellwethers.json"))).get("alert_reasons"):
            return []
    except Exception:
        return []
    p = os.path.join(OUT, "events_now.json")
    if not (os.path.exists(p) and time.time() - os.path.getmtime(p) < 600):     # re-read every 10 minutes
        txt = data_file("events.json")
        if txt:
            open(p, "w").write(txt)
    return ["--events", p] if os.path.exists(p) else []


def premarket_args():
    """this morning's pre-market grades for the laggard launch alerts (news days), as alerts.py arguments"""
    p = os.path.join(OUT, "premarket_grades.json")
    if not (os.path.exists(p) and time.time() - os.path.getmtime(p) < 600):     # re-read every 10 minutes, not every check
        txt = data_file("premarket.json")
        if txt:
            open(p, "w").write(txt)
    return ["--premarket", p] if os.path.exists(p) else []


def codenews_args():
    """the code's news of the day (radar-data codegrade.json), for the early heads-up of a gap under the 50 EMA, as an
    alerts.py argument; read once it is today's (the last pre-market run is 9:20)"""
    p = os.path.join(OUT, "codenews.json")
    try:
        if json.load(open(p)).get("day") == now().date().isoformat() and time.time() - os.path.getmtime(p) < 3600:
            return ["--codenews", p]
    except Exception:
        pass
    txt = data_file("codegrade.json")
    if txt:
        open(p, "w").write(txt)
    return ["--codenews", p] if os.path.exists(p) else []


def newsgap_once():
    """the NEWS GAP heads-up before the open (radar/newsgap.py; the user, Dec 1 2026), after a pre-market scan from 9:20"""
    need = {"codenews.json": data_file("codegrade.json"), "launch.json": main_file("setups/launch.json")}
    if not all(need.values()) or not os.path.exists(os.path.join(OUT, "pm_themes.json")):
        return
    for n, txt in need.items():
        open(os.path.join(OUT, n), "w").write(txt)
    load_alert_state()
    r = sh(sys.executable, os.path.join(HERE, "newsgap.py"), os.path.join(OUT, "premarket_live.json"), os.path.join(OUT, "launch.json"),
           os.path.join(OUT, "alerts.json"), os.path.join(OUT, "codenews.json"), os.path.join(OUT, "pm_themes.json"),
           os.path.join(OUT, "pm_stocks.json"), *premarket_args(), check=False)     # + Claude's 8:45 grading (Dec 3 2026)
    txt = (r.stdout or r.stderr).strip()
    log("news gap:", txt[-600:])
    if r.returncode == 0 and " 0 new" not in txt and "newsgap: no " not in txt and os.path.exists(os.path.join(OUT, "alerts.json")):
        sh(sys.executable, os.path.join(HERE, "publish.py"), "alerts " + now().strftime("%F %H:%M"), os.path.join(OUT, "alerts.json"))
    shorts_once(os.path.join(OUT, "premarket_live.json"), pre=True)


def fast_window(x):
    """the 1-minute checks run in the morning and the last hour (the user's choice, Oct 29 2026)"""
    return (9, 31) <= x < (12, 0) or (15, 0) <= x < (16, 0)


def fast_once():
    """1-minute check between the live updates: the watch list and the followed launches, for the big gap-ups and breakouts"""
    need = [os.path.join(OUT, f) for f in ("launch.json", "base_stocks.json", "base_volprofile.json")]
    if not all(os.path.exists(f) for f in need):
        return                                        # the first live update writes these
    out = os.path.join(OUT, "live_fast.json")
    load_opens()
    mo = morning_args()
    r = sh(sys.executable, os.path.join(HERE, "fast.py"), *need[:3], os.path.join(OUT, "sipcal.json"), out, *mo, *lists_args(), *resistance_args(), check=False)   # mo: + the Earnings tab's rows (today's reporters, the earnings breakdown)
    if r.returncode:
        log("fast:", (r.stderr or r.stdout).strip()[-300:])
        return
    sh(sys.executable, os.path.join(HERE, "livelog.py"), out, need[0], load_history(), os.path.join(OUT, "sipcal.json"), check=False)   # the morning record
    load_alert_state()
    r = sh(sys.executable, os.path.join(HERE, "alerts.py"), out, need[0], os.path.join(OUT, "alerts.json"), "--fast", *premarket_args(), *codenews_args(), *mo, *lists_args(), *resistance_args(), *events_args(), *epp_args(), *para_args(), *hve_args(), *bflag_args(), check=False)
    txt = (r.stdout or r.stderr).strip()
    if r.returncode == 0 and " 0 new," not in txt:
        log("fast:", txt[-600:])
        sh(sys.executable, os.path.join(HERE, "publish.py"), "alerts " + now().strftime("%F %H:%M"), os.path.join(OUT, "alerts.json"))
    shorts_once(None, fast=True)


def movers_window(x):
    """the movers are re-read every minute from 9:31 to 11:00 (the user, Nov 16 2026: the Gainers tab with "Above ORH-5min"
    showed a 9:37 break at 9:40; Nov 17 2026: "start 931", for the 1- and 2-minute opening range highs; Nov 18 2026: to 11:00,
    the Cybersecurity move built after 10:00)"""
    return (9, 31) <= x < (11, 0)


def movers_once():
    """between the live updates: the stocks up 2%+ re-read (radar/movers.py) on top of the last full update, the new
    movers' opening ranges (radar/levels.py: the 1-minute ones at 9:31, the 2-minute at 9:32, the 5-minute at 9:36), both published for the
    portal's tables. The alerts don't read this file"""
    need = [os.path.join(OUT, f) for f in ("live.json", "base_stocks.json")]
    if not all(os.path.exists(f) for f in need):
        return
    pub = os.path.join(OUT, "pub")
    os.makedirs(pub, exist_ok=True)
    out = os.path.join(pub, "live.json")
    load_levels()
    r = sh(sys.executable, os.path.join(HERE, "movers.py"), need[0], os.path.join(OUT, "live_fast.json"), os.path.join(OUT, "levels.json"),
           os.path.join(OUT, "base_volprofile.json"), os.path.join(OUT, "sipcal.json"), need[1], out, check=False)
    if r.returncode:
        log("movers:", (r.stderr or r.stdout).strip()[-300:])
        return
    files = [out]
    r2 = sh(sys.executable, os.path.join(HERE, "levels.py"), out, os.path.join(OUT, "levels.json"), check=False)
    if r2.returncode == 0 and os.path.exists(os.path.join(OUT, "levels.json")):
        files.append(os.path.join(OUT, "levels.json"))
    log((r.stdout or "").strip()[-200:], "·", (r2.stdout or r2.stderr).strip()[-120:])
    sh(sys.executable, os.path.join(HERE, "publish.py"), "live movers " + now().strftime("%F %H:%M"), *files, check=False)


# A MORNING CATCH-UP IS QUICK (the user, Dec 21 2026: "Yes do it"; Dec 18 2026: the evening's refresh had not run, the job
# was started by hand at 8:47 and caught up until 9:03, and a second start at 9:19 had to be cancelled at 9:27 because the
# volume curves, 5-12 minutes, would have run past the open: "premarket scanner shows yetserdays info .you gotta fix it
# now"). From QUICK_FROM to the close a catch-up refresh leaves out what can wait for the after-close refresh of the same
# day: the volume curves (20-session averages: yesterday's curves read today's volume almost the same) and the weekly
# profiles. Before QUICK_FROM there is time for both before the 8:25 pre-market scan, as before
QUICK_FROM = (8, 15)


def quick_time(x):
    """a job start or catch-up at this time (hour, minute) must not spend minutes on what can wait"""
    return QUICK_FROM <= x < (16, 0)


def daily(quick=False):
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(WORK, exist_ok=True)
    # each stock's Yahoo industry for the industry groups (radar/profiles.py), refreshed weekly (new listings)
    pf = data_file("profiles.json")
    if pf:
        open(os.path.join(WORK, "profiles.json"), "w").write(pf)
    r = sh(sys.executable, "-I", os.path.join(HERE, "pipeline.py"), WORK, OUT, REPO, check=False)
    log("pipeline:", r.stdout.strip()[-600:])
    if r.returncode:
        log(r.stderr[-2000:])
        raise RuntimeError("pipeline failed")
    stocks = json.load(open(os.path.join(OUT, "stocks.json")))
    if len(stocks) < 2000:
        raise RuntimeError(f"only {len(stocks)} stocks, not publishing")
    files = [os.path.join(OUT, f) for f in ("stocks.json", "themes.json", "build.json")]
    if os.path.exists(os.path.join(OUT, "groups.json")):
        files.append(os.path.join(OUT, "groups.json"))
    try:
        age = (now() - datetime.datetime.fromisoformat(json.loads(pf)["built_at"])).days if pf else 99
    except Exception:
        age = 99
    if age >= 7 and not quick:                         # next evening's groups use the refreshed profiles (not in a morning catch-up)
        # last week's file: a stock Yahoo does not answer for keeps its profile (the user, Dec 11 2026: SLGN-SNPS lost Dec 5)
        r = sh(sys.executable, os.path.join(HERE, "profiles.py"), os.path.join(OUT, "stocks.json"), os.path.join(OUT, "profiles.json"),
               os.path.join(WORK, "profiles.json"), check=False)
        log("profiles:", (r.stdout or r.stderr).strip()[-200:])
        if r.returncode == 0:
            files.append(os.path.join(OUT, "profiles.json"))
    r = sh(sys.executable, os.path.join(HERE, "etfs.py"), os.path.join(OUT, "themes.json"), os.path.join(OUT, "etfs.json"), check=False)
    log("etfs:", (r.stdout or r.stderr).strip()[-300:])
    if r.returncode == 0:
        files.append(os.path.join(OUT, "etfs.json"))
    gl = data_file("gradelog.json")
    if gl:
        p = os.path.join(OUT, "gradelog.json")
        open(p, "w").write(gl)
        r = sh(sys.executable, "-I", os.path.join(HERE, "gradelog.py"), "update", p,
               os.path.join(OUT, "stocks.json"), os.path.join(OUT, "build.json"), check=False)
        log("gradelog:", (r.stdout or r.stderr).strip()[-300:])
        if r.returncode == 0:
            files.append(p)
    cl = data_file("codegrade_log.json")               # what the code grades did afterwards (the user, Dec 26 2026)
    if cl:
        lp, rp = os.path.join(WORK, "codegrade_log.json"), os.path.join(OUT, "codegrade_results.json")
        open(lp, "w").write(cl)
        open(rp, "w").write(data_file("codegrade_results.json") or "{}")
        try:
            r = sh(sys.executable, os.path.join(HERE, "coderesults.py"), "update", lp, rp, os.path.join(OUT, "stocks.json"),
                   os.path.join(OUT, "build.json"), check=False)
            log("code grade results:", (r.stdout or r.stderr).strip()[-300:])
            if r.returncode == 0:
                files.append(rp)
        except Exception as e:                         # never in the way of the evening's data
            log("code grade results failed:", e)
    r = sh(sys.executable, os.path.join(HERE, "revenue.py"), os.path.join(OUT, "themes.json"), os.path.join(OUT, "revenue.json"), check=False)
    log("revenue:", (r.stdout or r.stderr).strip()[-200:])
    if r.returncode == 0:
        files.append(os.path.join(OUT, "revenue.json"))
    sh(sys.executable, os.path.join(HERE, "publish.py"), "daily " + now().strftime("%F %H:%M"), *files)
    if gl and os.path.join(OUT, "gradelog.json") in files:   # dated copy of the track record, kept with history
        bk = os.path.join(OUT, "backup")
        os.makedirs(bk, exist_ok=True)
        dst = os.path.join(bk, f"gradelog-{now().date().isoformat()}.json")
        open(dst, "w").write(open(os.path.join(OUT, "gradelog.json")).read())
        r = sh(sys.executable, os.path.join(HERE, "publish.py"), "--branch", "radar-backup", "--keep-history",
               "gradelog backup " + now().strftime("%F"), dst, check=False)
        log("backup:", (r.stdout or r.stderr).strip()[-200:])
    log("daily refresh published" + (" (a morning catch-up: the volume curves and the weekly profiles wait for the after-close refresh)" if quick else ""))
    if quick:
        return
    try:
        volprofile()
    except Exception as e:
        log("volume curves failed:", e)


def rt_file(name, secs=280):
    """a radar-data file for the News read-through, kept in this job's folder as rt_<name> and read again after `secs`
    seconds -> its path, or None"""
    p = os.path.join(OUT, "rt_" + name)
    if not (os.path.exists(p) and time.time() - os.path.getmtime(p) < secs):
        txt = data_file(name)
        if txt:
            open(p, "w").write(txt)
    return p if os.path.exists(p) else None


def pm_once():
    """one live pre-market scan -> premarket_live.json on radar-data"""
    os.makedirs(OUT, exist_ok=True)
    txt = data_file("stocks.json")
    if not txt:
        return False
    p = os.path.join(OUT, "pm_stocks.json")
    open(p, "w").write(txt)
    th = data_file("themes.json")                                  # for the theme events (radar/theme_event.py)
    extra = []
    if th:
        open(os.path.join(OUT, "pm_themes.json"), "w").write(th)
        extra = [os.path.join(OUT, "pm_themes.json")]
        # the news read-through (radar/readthrough.py): the code's news of today, the 8:45-9:20 file first, else the 8:05 / 8:35 one
        day = now().date().isoformat()
        nw = next((t for t in (data_file(n) for n in ("codegrade.json", "pmnews.json")) if t and re.search(r'"day":\s*"%s"' % day, t[:400])), None)
        if nw:
            open(os.path.join(OUT, "pm_news.json"), "w").write(nw)
        la = main_file("setups/launch.json")
        if la:
            open(os.path.join(OUT, "pm_launch.json"), "w").write(la)
        # the reports since the last close, each with its read, on a card or listed under them (the user, Dec 18 2026:
        # "it has to be premarket"): the Earnings tab's rows and the bellwethers' events; no news yet = the reports alone
        extra += [os.path.join(OUT, "pm_news.json") if nw else "-", os.path.join(OUT, "pm_launch.json") if la else "-",
                  rt_file("earnings.json") or "-", rt_file("events.json") or "-"]
    r = sh(sys.executable, os.path.join(HERE, "pmlive.py"), p, os.path.join(OUT, "premarket_live.json"), *extra, check=False)
    log("pre-market:", (r.stdout or r.stderr).strip()[-300:])
    if r.returncode:
        return False
    sh(sys.executable, os.path.join(HERE, "publish.py"), "pre-market " + now().strftime("%F %H:%M"),
       os.path.join(OUT, "premarket_live.json"))
    return True


def volprofile():
    """20-session intraday volume curves for relative volume at time (about 5-10 minutes)"""
    os.makedirs(OUT, exist_ok=True)
    txt = data_file("stocks.json")
    if not txt:
        return
    p = os.path.join(OUT, "vp_stocks.json")
    open(p, "w").write(txt)
    r = sh(sys.executable, os.path.join(HERE, "volprofile.py"), p, os.path.join(OUT, "volprofile.json"), check=False)
    log("volume curves:", (r.stdout or r.stderr).strip()[-300:])
    if r.returncode == 0:
        sh(sys.executable, os.path.join(HERE, "publish.py"), "volume curves " + now().strftime("%F %H:%M"),
           os.path.join(OUT, "volprofile.json"))


def volprofile_date():
    """the last session in the published curves, or None when there are none"""
    try:
        return json.loads(data_file("volprofile.json"))["date"]
    except Exception:
        return None


def volprofile_current():
    """True when the curves already include the last complete session"""
    d = volprofile_date()
    if not d:
        return False
    prev = now().date() - datetime.timedelta(days=1)
    while not trading_day(prev):
        prev -= datetime.timedelta(days=1)
    return d >= prev.isoformat()


def day_done():
    try:
        b = json.loads(data_file("build.json"))[0]
        return b["asof"] == now().date().isoformat()
    except Exception:
        return False


def sleep_until(t):
    s = (t - now()).total_seconds()
    if s > 0:
        time.sleep(min(s, 300))


def day():
    t = now()
    if not trading_day(t.date()):
        log("not a trading day")
        return
    if day_done():
        log("today's close is already processed")
        return
    # catch up first if the last after-close refresh didn't happen (e.g. yesterday's job never started)
    try:
        asof = json.loads(data_file("build.json"))[0]["asof"]
    except Exception:
        asof = ""
    prev = t.date() - datetime.timedelta(days=1)
    while not trading_day(prev):
        prev -= datetime.timedelta(days=1)
    if asof < prev.isoformat() and hm(t) < (16, 0):
        log(f"data is as of {asof}, older than {prev}: refreshing first")
        try:
            daily(quick=quick_time(hm(now())))
        except Exception as e:
            log("catch-up refresh failed:", e)
    if not volprofile_current() and hm(now()) < (16, 0):
        vd = volprofile_date()
        if vd and quick_time(hm(now())):       # no curves at all: built whatever the time (no relative volume without them)
            log(f"volume curves are as of {vd}: not rebuilt now (5-12 minutes, too close to the open); the after-close refresh rebuilds them")
        else:
            try:
                volprofile()
            except Exception as e:
                log("volume curves failed:", e)
    pm_started, snap_started, last_live, last_pm, cg_started = set(), None, None, None, set()
    news_started, er_started = set(), set()
    while True:
        t = now()
        if time.monotonic() - T0 > BUDGET:
            log("time limit reached: handing over to a fresh run")
            dispatch("radar-day.yml", mode="day")
            return
        # pre-market scans at 8:25 and 8:40
        for slot in ((8, 25), (8, 40)):
            if hm(t) >= slot and hm(t) < (9, 25) and slot not in pm_started:
                pm_started.add(slot)
                if not premarket_saved_today():           # a job restarted mid-morning doesn't redo today's scan
                    dispatch("premarket.yml")
        # live pre-market scanner every 5 minutes, 7:00-9:29
        if (7, 0) <= hm(t) < (9, 30) and (last_pm is None or (t - last_pm).total_seconds() >= 290):
            last_pm = t
            try:
                pm_once()
            except Exception as e:
                log("pre-market scan failed:", e)
            if (9, 20) <= hm(now()) < (9, 30):          # the gaps with their own news, before the open (about 9:21 and 9:26)
                try:
                    newsgap_once()
                except Exception as e:
                    log("news gap failed:", e)
        # the code grader (radar/codegrade.py) at 8:45, 8:55 and 9:00, right after that update's pre-market prices, so its
        # grades are in by 9:05 for the user's picks (the user, Nov 4 2026: each run takes about 40 seconds), then 9:10 and
        # 9:20 (the user: "pre-market is 8:45 to 9:25": a grade that changes until then still alerts); GitHub's own
        # schedule for it (8:52 / 9:05 / 9:18) often starts 5-20 minutes late and stays as a backup. A job that starts
        # later starts it once, for the latest slot that's due.
        due = [slot for slot in ((8, 45), (8, 55), (9, 0), (9, 10), (9, 20)) if slot <= hm(t) < (9, 30)]
        if due and due[-1] not in cg_started:
            cg_started.update(due)
            dispatch("codegrade.yml")
        # the news at 8:05 and 8:35 (the user, Nov 6 2026: "805, 835 and 905"), right after that update's pre-market
        # prices: codegrade.yml started before 8:45 runs in its news mode (every 5%+ gapper's news -> pmnews.json, no
        # grades, so the 8:45-9:25 code-grade pop-ups don't change); 9:05's news comes with the code runs above. GitHub's
        # own schedule for it (8:05 / 8:35) stays as a backup. A job that starts later starts it once, for the latest slot.
        due = [slot for slot in ((8, 5), (8, 35)) if slot <= hm(t) < (8, 45)]
        if due and due[-1] not in news_started:
            news_started.update(due)
            dispatch("codegrade.yml")
        # the Earnings tab (earnings.yml) at 7:05, 7:35, 8:35, 8:50 and 9:05 (the user's times, Nov 12 2026: "705 735 835
        # 850 905"; GitHub's own schedule ran once a morning Nov 5-12, 8:10-8:57; one run takes about a minute). GitHub's
        # schedule stays as a backup. A job that starts later starts it once, for the latest slot that's due.
        due = [slot for slot in ((7, 5), (7, 35), (8, 35), (8, 50), (9, 5)) if slot <= hm(t) < (9, 30)]
        if due and due[-1] not in er_started:
            er_started.update(due)
            dispatch("earnings.yml")
        # live prices every 5 minutes, 9:30-4:10
        if (9, 30) <= hm(t) <= (16, 10):
            due = last_live is None or (t - last_live).total_seconds() >= 290
            if due:
                last_live = t
                try:
                    live_once()
                except Exception as e:
                    log("live update failed:", e)
            elif fast_window(hm(t)):
                try:
                    fast_once()                           # 9:31-9:34 the early heads-ups, then the big gap-ups and breakouts
                except Exception as e:
                    log("1-minute check failed:", e)
                if movers_window(hm(t)):
                    try:
                        movers_once()                     # the Gainers tab's movers, every minute to 11:00
                    except Exception as e:
                        log("movers check failed:", e)
        # close snapshot at 4:06, then the daily refresh
        if hm(t) >= (16, 6) and snap_started is None:
            snap_started = t
            if not close_saved_today():
                dispatch("snapshot.yml")
        if hm(t) > (16, 10):
            while not close_saved_today() and (now() - snap_started).total_seconds() < 40 * 60:
                time.sleep(60)
            if not close_saved_today():
                log("close snapshot not saved after 40 minutes: refreshing with the public files only")
            daily()
            # the evening scan (Watchlist, Launches, tomorrow's watch list) at 4:25 PM ET, after this refresh it reads
            # (stocks / themes on radar-data; published about 4:18 PM), or at once when the refresh ends later (the
            # user, Nov 5 2026: "4:25"; it waited for GitHub's 4:40 schedule, which often starts late, so ~4:50 results).
            # The 4:40 schedule stays as the backup: it skips a day already scanned
            while hm(now()) < (16, 25):
                time.sleep(15)
            dispatch("scanner.yml", auto="1")
            return
        # next tick: the next minute during the session (live update on the 5-minute marks), else the next event
        nxt = t.replace(second=20, microsecond=0) + datetime.timedelta(minutes=5 - t.minute % 5)
        if (9, 30) <= hm(t) < (16, 0) and (fast_window(hm(t)) or hm(t) < (9, 31)):
            nxt = t.replace(second=20, microsecond=0) + datetime.timedelta(minutes=1)
        if hm(t) < (7, 0):
            nxt = min(nxt, t.replace(hour=7, minute=0, second=5, microsecond=0))
        sleep_until(nxt)


if __name__ == "__main__":
    mode = (sys.argv[1] if len(sys.argv) > 1 else "day") or "day"
    os.chdir(os.path.dirname(HERE))
    if mode == "daily":
        daily()
    elif mode == "volprofile":
        volprofile()
    elif mode == "premarket":
        pm_once()
    elif mode == "etfs":
        os.makedirs(OUT, exist_ok=True)
        open(os.path.join(OUT, "e_themes.json"), "w").write(data_file("themes.json"))
        sh(sys.executable, os.path.join(HERE, "etfs.py"), os.path.join(OUT, "e_themes.json"), os.path.join(OUT, "etfs.json"))
        sh(sys.executable, os.path.join(HERE, "publish.py"), "etfs " + now().strftime("%F %H:%M"), os.path.join(OUT, "etfs.json"))
    elif mode == "live":
        live_once()
    else:
        day()
