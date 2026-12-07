#!/usr/bin/env python3
"""The alert job's guard (the user, Dec 7 2026: "how we can fix this that this kind of stuff doesnt happen no more"; "I want
you to fix it", no phone message).

On Dec 7 2026 the day job (radar-day.yml) reached its time limit at 2:30 PM ET and started a fresh copy of itself, as every
day; GitHub never started that copy (it stayed "queued" with no job, as did every run made on the repo 2:22-2:30 PM), so no
live prices and no alerts came from 2:25 PM until it was started again by hand at 3:13 PM.

Every 10 minutes on trading days, 9:30 AM - 4:05 PM ET: when the live prices on radar-data (live.json) are more than STALE
minutes old and no day job is running or just starting, it starts the day job ("day" mode: the rest of today; it picks up
the day's alerts, opens and ranges from radar-data, as after the daily handover). A run stuck in GitHub's queue does not
count: Dec 7's stuck run never blocked the new one. It only starts the day job; nothing else, no message.

  python3 radar/watchdog.py            # check, start the day job if needed
  python3 radar/watchdog.py --dry      # check only, say what it would do
"""
import datetime, json, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import day  # noqa: E402  (the trading calendar, the radar-data file reader, the workflow starter)

STALE = 12                   # minutes: live prices are saved every 5 minutes
FROM, TO = (9, 35), (16, 5)  # ET: the live session (the close processing after 4:05 doesn't write live prices)
FRESH_START = 8              # minutes: a day job started or asked for this recently is given time to start


def runs():
    """the day job's latest runs: [(status, minutes since created)]"""
    r = subprocess.run(["gh", "api", f"repos/{day.REPO}/actions/workflows/radar-day.yml/runs?per_page=10",
                        "--jq", ".workflow_runs[] | [.status, .created_at] | @tsv"], capture_output=True, text=True)
    out, t = [], datetime.datetime.now(datetime.timezone.utc)
    for line in r.stdout.split("\n"):
        if "\t" in line:
            st, at = line.split("\t")
            out.append((st, (t - datetime.datetime.fromisoformat(at.replace("Z", "+00:00"))).total_seconds() / 60))
    return out


def main():
    dry, t = "--dry" in sys.argv, day.now()
    if not day.trading_day(t.date()) or not (FROM <= day.hm(t) < TO):
        print(f"watchdog: outside the live session ({t:%a %H:%M} ET)")
        return
    try:
        lv = json.loads(day.data_file("live.json") or "{}")
        age = (t - datetime.datetime.fromisoformat(lv["saved_at"])).total_seconds() / 60
    except Exception as e:
        print(f"watchdog: no live.json time ({e!r}): treated as stale")
        age = 999
    if age <= STALE:
        print(f"watchdog: live prices {age:.0f} minutes old: the alerts are running")
        return
    rs = runs()
    running = [m for st, m in rs if st == "in_progress"]
    starting = [m for st, m in rs if st in ("queued", "pending", "waiting", "requested") and m < FRESH_START]
    if running:
        # a running job with old prices: busy or slow (a fresh copy would only wait behind it)
        print(f"watchdog: live prices {age:.0f} minutes old, a day job is running ({min(running):.0f} minutes): left alone")
        return
    if starting:
        print(f"watchdog: live prices {age:.0f} minutes old, a day job asked for {min(starting):.0f} minutes ago: given time to start")
        return
    print(f"watchdog: live prices {age:.0f} minutes old and no day job running" + (" (stuck in GitHub's queue: "
          + ", ".join(f"{m:.0f} min" for st, m in rs if st != "completed") + ")" if any(st != "completed" for st, _ in rs) else "")
          + (": would start it (dry run)" if dry else ": starting it"))
    if not dry:
        day.dispatch("radar-day.yml", mode="day")


if __name__ == "__main__":
    main()
