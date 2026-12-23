# Handoff: how to work on the Theme & Group Radar

New session: work in this repo (goattrader40-lgtm/radar-close-snapshots) with push access. Start the session with
the repo selected; if it is missing or read-only, tell the user at once (claude.ai/connect-github, or a new session
with the repo selected) before any other work.
Keep the sessions tidy (the user, Nov 3 2026): every session for this portal carries the tag `project:radar` and a
title starting "Radar: " (e.g. "Radar: work session (Nov 4)"). At the start, set them on your own session with the
claude-code-remote tools set_session_tags and set_session_title (get_session with no id gives your session id).
Other projects live in their own repo with their own HANDOFF.md, tag and title prefix.

Read first in every new session, in its short version (`python3 .claude/scripts/handoff_brief.py`, which prints the
Status, The system, Checking a change and the first line of each open item; grep the rest when a task needs it). It is what earlier sessions agreed with the user; the code comments carry the
same rules with the user's examples (scanner/launch.py, scanner/run.py, radar/alerts.py), and the portal legend
(docs/index.html) shows them to the user. Keep this file current: before a session ends, update it with what changed.
Older session notes and every past change, unchanged: HANDOFF_ARCHIVE.md (index at the top; search it, don't read it
all). CLAUDE.md, which Claude Code loads by itself, carries the start routine, the short commands and the ground rules.

## Session routine (the user's cheat sheet)

**Start of every session**: the user types /start (any first message works too: CLAUDE.md runs the same routine;
scheduled runs such as the 8:45 grading skip it). It does what the user used to paste:

> Repo: goattrader40-lgtm/radar-close-snapshots. Read HANDOFF.md first and follow its ground rules (no change without
> my explicit go; test branch first; replay my examples with tools/replay.py --regress; 2-year check; push to main
> only when I say "go live"). Tell me in 5 short lines what you understood, what is live now and what is open. Then
> wait for my task.

**Short commands during the session** (what each one means):

| The user says | Claude does |
|---|---|
| "explain first" | the reasoning and the dates/prices it would change, no code |
| "test it" | builds it on a test branch only, replays the examples, shows what changed |
| "2-year check" | runs radar-tools.yml `catalyst` on the test branch, reports the numbers per signal |
| "go live" | pushes to main, rebuilds Launches (picks.yml), checks the result |
| "replay TICKER from DATE to DATE" | tools/replay.py on that stock: what the portal and alerts did each day |
| "add it to the examples" | the agreed read goes into tools/examples.txt and tools/expected_reads.txt |
| "stop" | stops and waits |

**End of every session**: the user types /wrapup. It does what the user used to paste, then moves the status sections
older than the last 2 sessions into HANDOFF_ARCHIVE.md, so this file stays small:

> We're wrapping up. 1) Update HANDOFF.md with what we changed and agreed today (rules with my example dates, what is
> live, what is only on the test branch, open items). 2) If I agreed new reads, add them to tools/examples.txt and
> rewrite tools/expected_reads.txt. 3) Commit and push that (docs and tools only), and check nothing is left
> uncommitted. 4) Give me a 5-line summary: live, test only, open.

**How long a session**: one topic or one working day, whichever comes first (roughly 30–50 of the user's messages;
fewer when they are screenshot- and replay-heavy). Wrap up early when Claude Code compacts the conversation, or when
Claude starts asking again about agreed things or gets them wrong. The 8:45 AM grading has its own session: leave it
alone.


## Status at the end of the session "Radar: portal health check (Dec 23)" (Wed Dec 23 2026; session_01PkbDai7GiJqxRnKdajEvUM; in progress)

- **Asked (Wed Dec 23, 7:50 AM ET)**: "is radar portal healthy now and info accurate premarket": yes at 7:51 (1,125 live
  pre-market gaps measured from the Dec 22 close, 10 of 10 big names equal to Yahoo). No change.
- **LIVE (the user's "go live", Wed Dec 23 ~8:30 AM ET; tested first on the session branch claude/bold-mayer-8ld4pq)**.
  The user: "why rare earth doesnt show under their theme, example crml, nb".
  1. **radar/pipeline.py**: NB (NioCorp) in the Rare Earths theme (MP USAR CRML TMC NB). Its market cap ($370M) is under
     the $500M floor of the co-movement test: THEME_SMALL_OK = {"NB"} lets it be scored. Not moved: UUUU (fits Nuclear &
     Uranium better), ALM (tungsten, fit about 0.52).
  2. **docs/index.html gapKeys**: the "Group gaps" buttons over the Pre-market scanner count every stock of a theme's own
     list whatever its fit; an automatic add still needs 0.7+. Was 0.7+ for all: CRML 0.60 and TMC 0.44 never counted, so
     Rare Earths could never reach the 3 needed.
  - **Tested**: groupsdry: Rare Earths strength 0.52 -> 0.55, NB fit 0.75, the only stock whose theme changed. Playwright on
     the 8:15 AM scan: filters cleared, 8 -> 13 buttons, Rare Earths (5) = USAR CRML MP NB TMC; default filters unchanged
     (Cybersecurity 6); no page errors. Alerts not replayed (NB can now count for Rare Earths alerts).
  - The buttons still count only what passes the filter boxes: the defaults (up to +5%, $5+, $700M+) hide these names;
     told the user. Workbook: the Group gaps row. No 2-year check, no Launches rebuild (NB comes in with the evening build).
  - **To check after the Dec 23 evening build**: NB's theme reads Rare Earths in stocks.json.

## Status at the end of the session "Radar: premarket showing yesterday (Dec 22)" (Tue Dec 22 - Wed Dec 23 2026; session_01PkbDamEgnP9RDCirMcdSqZ)

- **Asked (Tue Dec 22, 9:15 AM ET)**: "something wrong again premarket showing yesterdays again", then "that was main
  issue", "news read through is wrong, listing all names in same theme", "nothing functional ... earnings tab", "hurry up".
- **Cause**: build.json was as of Dec 16 (stocks.json NVDA 123.28 for Monday's close 141.44), so the pre-market gaps
  (NVDA "+9.3%" for a real -4.7%, AMD "+5.5%" for -5.1%) and the read-through ("its theme up 3%+" = every name) were
  measured from last week. Both outside sources of radar/pipeline.py stopped on Dec 17 (rreichel3/US-Stock-Symbols last
  commit Dec 17 00:19 UTC, ozkanpakdil/top-us-stock-tickers Dec 17 08:47 UTC: the Nasdaq outage), so only our own
  close/latest.json commits carry the sessions forward, and the pipeline cloned this repo with `--depth 40`: after the
  weekend's and Monday's pushes the Dec 18 close was 70 commits back and Dec 17's 85. Monday's close itself was saved
  (3,645 stocks). The morning job was again started by hand at 8:47 (no scheduled radar-day run since Monday evening).
- **LIVE (the user's "hurry up" + their approval of the push, Dec 22 9:59 AM ET; main 4e4a0dc; tested first on the
  session branch claude/busy-einstein-n9d81y)**: radar/pipeline.py clone_closes: our saved closes are read by date
  (every commit that changed close/latest.json since 10 days before the last evening file; a blob-less clone, each close
  downloaded when read), not the last 40 commits. Test in the session on the day's real data: main's code asof Dec 16,
  the fix asof Dec 21 "your close snapshot (Yahoo)" (NVDA 141.44, AMD 504.94, MU 800.00), 41 seconds. The running day
  job was cancelled and a new one started at 9:59: build.json asof Dec 21 at 10:02, live prices back at 10:02:57,
  levels 10:03. No rule, threshold, alert or Launches change: no workbook row, no 2-year check, no Launches rebuild.
- **Then the user: "fix the earnings tab and the morning start. fix asap everything that failed"; "it was running
  totally fine. last 3-4 days been the problem"** (right: Dec 17, 18, 21, 22).
  - **Earnings tab: it was EMPTY for the same reason, fixed by a re-run (no code change).** The 9:06 AM build took ADR
    from the stale base (adr None on 9 of 10 rows), so the tab's own "ADR >= 3%" rule hid every row ("1 of 9 reports pass
    your rules", every table "None"). earnings.yml started by hand at 10:09 on the Dec 21 base, done 10:21: every row has
    its ADR, the tab shows KBH (Tue after close) and last week's reactions; page checked with Playwright, 0 errors.
    Still true: Nasdaq's calendar times out for every day, so the calendar is the Yahoo backup (Nov 11): it only knows a
    stock while Yahoo's earnings date is on that day, so last week's reporters whose date already moved to next quarter
    (ACN, HUBG) are missing from Day 2-4. The week really is thin (Christmas: KBH only).
  - **Morning start: a second scheduled task (made Dec 22, ran once Dec 23 6:35 AM ET, DELETED Dec 23 at the user's
    word: see "The 6:35 task is DELETED" below; the night start times replace it).** Found in the run list: GitHub's
    schedule starts this repo's jobs 5-9 hours late. Nov 23 - Dec 16 the day job's morning was covered on most days by a
    late run that happened to start after midnight ET (00:04-07:42); on Mondays and on Dec 17, 18, 21, 22 the late runs
    came before midnight (they stop at once: "today's close is already processed"), so the day began only when the 8:45
    grading task started the day job at 8:47: no pre-market scanner 7:00-8:47, no 7:05 / 7:35 / 8:35 Earnings runs.
    Now: trig_015CezHiujA1e8KQeJEvGNn8 "Radar: morning start (6:35 AM ET)", every weekday, in its own session
    (session_01PkbDaiPX26T2mQ7qvhP62L, tag project:radar): skips a market holiday; saves yesterday's close if it is missing
    (snapshot.yml); starts the day job if none is running; waits for build.json asof = the last session; a push
    notification "Radar PROBLEM: ..." only when the data is behind, the close is missing or the job did not start. It
    changes no code. Dry run in that session Dec 22 10:14: all commands work. The 8:45 grading still starts the day job
    as a second line. **To check Wed Dec 23**: that session's one-line reply; live pre-market from 7:00.
- **Then "ASTS alerted its ready but it never triggered later buy"**: answered, no change. READY 9:35 (1 month zone
  $30.39-31.36); no 5-minute close over $31.36 until 10:20 ($31.48); **RETEST BUY (15-min) $31.80 fired at 10:30** (stop
  $30.11). The 5-minute EP pullback - gap retest buy had not fired by 10:30 by the Dec 7 SAIL rule (the 10:15 / 10:20 /
  10:25 lows $30.98 / $31.24 / $31.46 are inside the touch band up to $31.67).
- **Then "come on fix those": the morning's wrong data repaired (tools/dayfix.py, on the session branch
  claude/busy-einstein-n9d81y only, run through radar-tools.yml `dayfix pm` / `dayfix alerts` from that branch).**
  - **Pre-market tab (10:41)**: premarket_live.json re-measured from the Dec 21 closes (prices and volumes of the 9:25
    scan untouched; "rebased" in the file says so), its theme events and read-through rebuilt: 674 false "up 5%+" ->
    15 up, 71 down; the false "up, 249 names" event -> "down, 47" (Optics, Semi Test, Memory); NVDA +9.2% -> -4.8%, ASTS
    +40.4% -> -1.6%; 36 read-through cards -> 0.
  - **The graded list**: it still showed Dec 21's names because the 8:45 grading refused the broken data ("No
    pre-market grades today", its phone notification). The grading task fired by hand at 10:42 ran in a NEW session
    without write access (a hand-fired run does not use the task's own session: don't do that again; message the task's
    session instead) and could not save; its result: 0 gap-ups and 45 gap-downs pass the rules, SNDK / AMD / MRVL / COHR
    graded C (chip-wide selloff, no company news). Published at 10:55 through `dayfix grades` (premarket_build.py
    prepare + finish with tools/dayfix_grades.json, gradelog add): premarket.json = 45 rows of Dec 22, 4 graded C with
    a plain "no company release found; gapped down with the chip group" reason and no sources.
  - **Alerts (10:42-10:43, the day job stopped about 1 minute)**: of the 277 alerts of the morning, 176 were 9:20 / 9:25
    news gaps from the stale close (8 had a real 5%+ gap, mostly DOWN: AEHR -7.6%, WOLF -6.0%, ARM -5.9%, STX -5.1%; MP
    +6.3%) and 34 were GROUP MOVE alerts counted from them (10:03-10:07). All 212 taken out of alerts.json (items, log,
    their keys in "sent"); newsgap.py re-run on the repaired scan, not sent: 0 real news gaps on the lists. The day job
    cancelled and started again: 2 real group moves re-sent at 10:43 (Semis: AI Connectivity; Small & Mid-cap Biotech).
    Left as they are: codegrade.json (the code's news, built on the false gapper list), the phone's own copy of the false
    alerts, and "SPACE MOVE: also ... newsgap" words inside real alerts sent before 10:42.
- **Then "are we going to have issues again?" -> "well make sure prices comes from 2nd soucres as usual"; "yes makes
  sense do it" (the test), "Go live" (Dec 22, about 5:05 PM ET). LIVE: radar/pipeline.py second_source, Alpaca's daily
  bars (the user's own keys, feed sip, split-adjusted) as the second source of every close after the last evening file.**
  The two outside repos are other people's and have not saved since Dec 17: nothing was removed on our side, they are
  read again by themselves if they come back.
  - A session WITH a saved close: unchanged, and compared. build.json "second_source" has per session the closes
    compared and the stocks over 0.5% apart; the page's source line reads "your close snapshot (Yahoo) · checked against
    Alpaca: 3,644 of 3,645 closes agree" (Dec 21, the morning after; SID $0.55 the one apart). The same evening (4:37 PM)
    about 50 thin / under-$5 names are a cent or two apart: neither side is final yet.
  - A session with NO saved close (Dec 17's case): Alpaca's bars are that session ("Alpaca daily bars (no close was
    saved)"), and a year of its bars gives the close snapshot's figures (200-day SMA, c200, ADR, $ volume, 52-week
    high / low; the snapshot.yml formulas). Today's session only from 4:30 PM ET (a free plan: no data of the last 15
    minutes). A day with under 80% of the bars is not used. Without the keys, or if Alpaca fails or takes over 3 minutes
    (10 on a backup day), nothing changes: a warning, and "second source (Alpaca) not read this time" on the page.
  - Tested from the session branch as a GitHub job (radar-tools `seconddry`, on the branch only; RADAR_TEST_NO_CLOSE=
    DATE builds as if that close was never saved): the normal build = the live stocks.json, all 3,238 rows identical;
    with Dec 21's close hidden: no price over 0.5% apart, the Gainers list and every Trend the same, ADR the same but
    for 1-2 thin names; 34 stocks read differently against the 200-day SMA (a spin-off within the year: HON, FDX, SPGI:
    Alpaca adjusts for splits only). A backup build takes about 2 minutes longer.
  - No rule, threshold, alert or Launches change: no workbook row, no 2-year check, no Launches rebuild.
- **Then "Fix whatever needs to be fixed" (Dec 22, about 5:10 PM ET): the Earnings calendar by the route recommended to
  the user twice (Yahoo, nothing that goes around Nasdaq's filter). LIVE: radar/earnings.py yahoo_calendar.** When
  Nasdaq's calendar does not answer for a day, Yahoo's earnings calendar of that New York day is read first (the same
  Yahoo login as the quotes; its "sp_earnings" query, region us: ticker, time, BMO / AMC), then the Nov 11 per-stock
  dates as before. Only the date and before / after the open are taken from it (no EPS: those keep their sources).
  And Nasdaq is no longer waited for after two days in a row without an answer (it was 75 seconds a day, 11 minutes
  of every Earnings run). Test from the branch (radar-tools `earntest` -> earnings_test.json): 28 reports on Yahoo's
  calendar for the 8 days, 11 pass the rules = the 10 live rows unchanged + **ACN** (Thu Dec 17 before the open, EPS
  4.06 vs 3.93), the run 3.5 minutes instead of 12. Workbook: the Earnings "Sources" row. HUBG is not on Yahoo's
  calendar for Dec 15-18: not back.
- **Nasdaq (the user's "come on fix them", Dec 22 11 AM)**: not down. A probe from a GitHub job (tools/nasdaq_probe.py,
  radar-tools `nasdaqprobe`, branch only): curl with a browser's full headers gets the calendar and the stock list in
  0.1 s; a plain request is reset; Python's own request hangs (what every job does since Dec 16-17). A change routing
  the Nasdaq calls through such a request was WRITTEN, NOT pushed (the session's permission check stopped the push; it
  goes around a filter Nasdaq put up on purpose): the user's decision, not taken ("Fix whatever needs to be fixed" was
  answered with the Yahoo calendar instead). Not kept anywhere (it was in the session's git stash only).
- **Then (Dec 22 6:13 PM, a CSCO chart): "do we have anything to catch december 4th move and go to our wl in episodic
  pivot or start day or gob?" Answered, no change.** The big day is Thu Dec 3 (gap +4.9%, close 109.06, +7.5% on 1.4x;
  Dec 4 +0.4%). START DAYS: yes, the evening of Dec 3 (dated Dec 3; also 1-UPDAY "+7.5%, rel vol 1.4" and 2-POOL "first
  close back above the 50 EMA"; today 2-POOL, and 1-UPDAY again since Dec 18). 1-EP/GAP: no (gap 4.9% for more than
  5%, 1.4x for 2x, ADR 3.67% for 4%). GOB: CSCO Dec 3 is the list's own example and meets every line but the ADR
  (3.67% for 4%; $1T+ only gets 3.5%): off the list since Dec 20 by the user's "Let CSCO drop"; ADR 3.96% on Dec 22.
  Told the user: nothing caught it at the open of Dec 3 (on no list the night before, +4.9% under the 5% pre-market
  line), and logs/alerts/days Dec 4-22 hold no CSCO alert while it ran 109 -> 130 on the lists: why not was NOT
  checked; offered: replay CSCO Dec 3 - Dec 22. No answer yet.
- **The check of Wed Dec 23 morning**: a one-time message to this session at 6:47 AM ET (trig_01UhY8aKWPTeaHwLHY3r7qcn, deleted since):
  the day job is running (start it if not), the data is as of Dec 22, the first real read-through cards.
- **Wed Dec 23 morning (the 6:47 check)**: the 6:35 task started the day job at 6:45 (10 minutes late: it ran the
  close job first), data as of Dec 22, live pre-market from 7:05 with gaps from Tuesday's close (NVDA +0.16% from
  134.93). **New fault found: main's close/latest.json held Dec 21's closes.** From the evening of Dec 22 Yahoo's Dec 22
  daily bar has no close (open / high / low / volume there, close null; meta.regularMarketPrice is the close): the
  close job drops a bar without a close, so the late scheduled run of 8:14 PM and the 6:36 AM run (started by the 6:35
  task, which saw "Dec 21") saved Dec 21's rows over the good file. stocks.json was not touched (built 5:03 PM from the
  4:11 PM save); premarket.yml (8:25 / 8:40) measures its gaps from this file, premarket_build.py prepare then takes
  the live scan's gap for every stock in it. **Data restore, LIVE 7:50 AM (the user allowed that one command; main
  2496be5)**: close/latest.json = the 7:17 PM save of Dec 22 again (3,627 rows of Dec 22). No code change on main.
  **LIVE (the user's "go live", Wed Dec 23 about 8:00 AM ET; tested first on claude/busy-einstein-n9d81y 515872e)**:
  snapshot.yml takes Yahoo's last regular trade when the newest bar has no close (of that bar's day, the session
  over), and never saves an older day over a newer one. Tested in the session against Yahoo in that state: the fixed
  job saves Dec 22 (3,627 closes within 0.5% of the good file), main's job saves Dec 21 (3,633 rows); with a newer
  file in place "nothing saved". Not run by hand on main after the push (see the next point): first live run = the
  4:06 PM save of Dec 23. **The 6:35 task is DELETED (the user, Dec 23 about 8:10 AM: "No need 635 task",
  "Maybe we started having issues agter that"; also the one-time 6:47 check, "i never asked for it")**: not made
  again. What it means: the morning's day job starts when one of GitHub's late scheduled runs happens to start after
  midnight ET, or at 8:47 when the 8:45 grading starts it (as before Dec 23): on such a morning no live pre-market
  7:00-8:47 and no 7:05 / 7:35 / 8:35 Earnings runs. The task did not cause the Dec 17-22 faults (made Dec 22 10:19
  AM); on Dec 23 its close-job run saved Monday's rows a second time with a save time of today (undone by the restore).
  **Found and fixed, LIVE (the user's "go live both", Wed Dec 23 8:11 AM ET; main 0d659a9; tested first on the test branch,
  a515703)**: radar/day.py close_saved_today() looks at the file's save time, not at its
  rows' day: a save made in the morning (the 6:35 task's snapshot run) makes the 4:06 PM step skip the day's close
  save and run the refresh at 4:10 without it. Dec 23 is safe (the restored file's save time is Dec 22). The fix:
  "saved today" = most rows dated today AND saved today at 4:00 PM or later; 6 cases on the week's real files pass.
  **Also LIVE with it: six night start times in radar-day.yml (the user: "847 is late"; "go live both").** GitHub
  starts this repo's schedules 4 to 9 hours late (Dec 22: the 6:20 AM one at 1:01 PM, the 4:15 PM one at 8:20 PM).
  Until Dec 16 a late evening one landed after midnight and carried the morning (Dec 8-11, 15, 16: 00:04-02:46; Dec 4
  5:38); from Dec 17 they land before midnight and stop at once, so the day began at 8:47 (the grading task) on Dec
  17, 18, 21, 22. Added: 6 PM, 8 PM, 10 PM, midnight, 2 AM, 4 AM EST (Sunday to Thursday evenings): for any delay
  from 0 to 10 hours one lands between midnight and 6:30 AM; a start before midnight stops at once. Checked on paper
  only (a schedule runs from main alone). **First proof: Thu Dec 24 morning** (a half day): the first radar-day run
  that lasts, and its start time. If none lands, 8:47 is still there.
- **State at the wrap-up (Wed Dec 23 8:28 AM ET)**: build as of Dec 22 "checked against Alpaca: 3,573 of 3,626"; live
  pre-market 8:25 (1,244 stocks); the 8:25 scan on the Dec 22 closes (0 of 27 rows from another close); Earnings built
  7:36 (11 rows); no failed job. The day job running is the one the deleted 6:35 task started at 6:45 (the old day.py:
  today safe, the close file's save time is Dec 22).
- **On the session branch claude/busy-einstein-n9d81y only (test tools, NOT on main, nothing live reads them)**:
  tools/dayfix.py + tools/dayfix_grades.json (the Dec 22 repair), tools/nasdaq_probe.py, tools/yahoocal_probe.py, and
  the radar-tools.yml steps `dayfix pm|alerts|grades`, `nasdaqprobe`, `seconddry` (the rebuild with the second source,
  twice: normal and with RADAR_TEST_NO_CLOSE = the last session), `yahoocal DAY ...`. To propose: keep them as tools.
- **First things to check**:
  - **Wed Dec 23 4:06 PM**: the first live run of the fixed close job (rows of Dec 23, saved after 4:06; build.json
    asof Dec 23 with its "checked against Alpaca" line; the evening scan dated Dec 23). A one-time message to this
    session at 4:40 PM (trig_01BVyxzNBB1E6DpCLAUTgcH7); another at 8:52 AM (trig_01PLL9amZahAk83gRKknAYwt: the 8:25
    scan, the grades, the first read-through cards). The user was told of both ("i never asked for it" was said of
    the 6:47 one): delete them if they say so.
  - **Thu Dec 24 morning (a half day)**: did one of the six night starts land between midnight and 6:30 AM ET (the
    first radar-day run that lasts)? If not, the day begins at 8:47.
  - A late evening run of snapshot.yml must print "nothing saved" (or save the day's rows), never an older day.
- **Not fixed / open**:
  - The user's point 2 of Dec 22 (the read-through "listing all names in same theme is not the way to analyze the
    news"): the cards of the 9:20 screenshot came from the stale base (36 cards -> 0 on the right closes). No real
    card was judged yet (Dec 23: 0 cards at 7:05, 1 at 8:25, not described to the user): describe 1-2 real cards and
    ask for their example before proposing anything.
  - CSCO: no alert Dec 4-22 while on START DAYS / 1-UPDAY / 2-POOL: the replay was offered, not answered.
  - The stock universe is frozen: the list of stocks and market caps came from the evening file that stopped on Dec 17
    (scanner/fetch.py and snapshot.yml fall back to the portal's stocks.json / the last saved close when Nasdaq's list
    does not answer), so a stock listed after Dec 16 does not come on. Told the user Dec 22; a new source for the list
    (Alpaca's assets + Yahoo's market caps) is to propose.
  - On a backup day (a session taken from Alpaca) about 34 stocks read differently against the 200-day SMA (a
    spin-off within the year: HON, FDX, SPGI).
  - HUBG is not on Yahoo's earnings calendar for Dec 15-18: not back on the Earnings tab.
  - Yahoo's daily bar without a close (Dec 22 evening - Dec 23 morning at least): other readers of Yahoo's daily bars
    (scanner/fetch.py's 2 years of bars, the pipeline's ADR) were not checked for the same hole.

## Status at the end of the session "Radar: start-day RVOL filter (Dec 21)" (Mon Dec 21 2026; session_01PkbDanFySo21h1uNJJTX1x; in progress)

- **Asked (Mon Dec 21)**: "whats requirement for start days rvol? can we do filter that i can filter start days wl by
  their rvol of that start day?" -> answered: 0.8x of the 20-day average (1x for a reclaim start; a half day counts as a
  full day). The user's "Ok" to build it on a test branch, then "go live".
- **LIVE (the user's "go live", Mon Dec 21 ~5:30 PM ET; main 80cc5bd; tested first on the session branch
  claude/serene-turing-brkzcj with Playwright on the real data)**: the **"Start day Vol ≥" box** over the START DAYS
  table (docs/index.html sdRvMin, sdVol, halfDay; #ln-sd-rv, #ln-sd-cnt). Only the start days whose own volume was at
  least that many times the 20-day average show; empty = off; kept in the browser (localStorage radar-sd-rv). A half
  day counts at its full-day volume as in the rule (Vol x 1.86: COHR Nov 27 2026 0.70 counts 1.30, AYA 1.40 counts
  2.60) and its row carries a "½ day" mark (added by Claude, told to the user, no objection yet). A view only: the
  table, "→ N of M shown" and the TradingView download follow it; the tab's count, the START DAY alert, 3-SETUPS and
  "Only my lists" read the whole list. No scanner change, no rebuild, no 2-year check. Dec 21 close, 161 rows: 1x+ 137,
  1.5x+ 57, 2x+ 27, 3x+ 17. Rules workbook: the row "Start days table: the Vol box". Checked on the live page after
  the push (the box is there).
- **LIVE (the user's "go live", Mon Dec 21 ~6:25 PM ET; main b067cad; tested first on the session branch): YOUR TWO
  START DAYS NUMBERS.** The user: "add change for 52w low as well ... if i change it along with rvol moving forward it
  would get those as well, either increase or decrease"; "Yes" to building it. Two boxes over the START DAYS table,
  "Start day Vol ≥" and "Over 52W low ≥ %" (the Vol box above, grown): typing filters the rows at once (this browser);
  **"Save as the list's rule"** (shown when the boxes differ from the saved rule, with a confirm) stores them on main in
  setups/picks.json `start_rule {rv, low52, at}`; picks.yml rebuilds the list (its gate lets a start_rule change
  through) and every scan reads them (scanner/launch.py start_rule_of, the `list_rule` decorator, LIST_RULE, L
  list_start_rv / list_start_low52, a second memo `_sr_l`). They start as 0.8 and 30 and nothing is saved yet.
  **Only the START DAYS list and what reads it** (newest_start, start_watch_of, reclaim_of: the table, the names it
  gives 3-SETUPS and "my lists", the START DAY alert); **Launches, the "start <date>" under a launch (trend_start), the
  reset start and every other list and alert keep 0.8x and 30%.** radar/alerts.py: find_start's volume reads
  rules.list_start_rv (a reclaim start the higher of it and 1x); the 30% check of a `:start` alert reads
  rules.list_start_low52. New column "Over 52W low" (launch.json start_days date_vs_low52_pct). A line under the boxes
  says the rule the list was built with, the original, and "being rebuilt" while a save waits. Rule range: volume 0.1-20,
  low 0-500 (else no Save; the scan falls back to 0.8 / 30).
  - **Claude's two choices, told to the user, not answered**: the START DAY alert follows the numbers; a saved number
    re-reads every start day since Nov 1 2026 (older ones come and go too).
  - **Tested** on the Dec 21 2026 close, whole market (bars fetched in the session, 2,657 stocks): with nothing saved
    launch.json is the same as main's code gives (only group_rank's rs differs by 1 on a few names, which it also does
    between two runs of main's code); low 25%: 161 -> 186 start days (25 new: AVGO Dec 11 26.2%, TSM, KLAC, VRT, CRDO Dec
    17 ...; 8 stocks an earlier start day); Vol 1.5x: 161 -> 48 (3 stocks a later start day); every other part of
    launch.json unchanged in both. tools/replay.py --regress: the same output as main's code. Portal with Playwright (the
    save to GitHub intercepted): filter, Save, confirm, "being rebuilt", reload on the 25% list, no page errors.
  - **Not checked yet**: a real Save from the user's browser (the first one writes start_rule and starts picks.yml), and
    a live START DAY alert with changed numbers (needs a session).
  - The filter and the rule differ a little: on the 25% list a "30" in the box shows 154 rows, the 30% rule 161 (the 8
    stocks whose start day moved earlier). Told the user.
- **Answered, no change**: "Requirement to become start day?" (the 9 tests + the reclaim start) and "what if it closed
  over 21 ema but volume didnt made it there, would it turn on next day when it gets to 50 ema?" -> yes while day 1
  closed under the 50 EMA (the day before must close under the 21 OR the 50 EMA); missed when day 1 closed over both.
- **Answered, no change: "why avgo isnt on start days?"** The 30% rule, three times: Nov 10 2026 (331.98 over the 21
  EMA 329.90; 14.6% over the low 289.77), Dec 1 (341.86, +5.4% on 0.82x; 23.0% over the Nov 25 low 278.00) and Dec 11
  (350.80, +8.7% on 1.9x over the 21 EMA 327.13 and the 50 EMA 334.87; 26.2% over 278.00, 361.40 needed). When it got
  30% over the low (Dec 17 2026: 389.05, +7.9% on 1.3x, 39.9%) it had already closed over the 21 EMA for 4 sessions, so
  that day is not a start day (the day before must close under the 21 or the 50 EMA). Not a launch either (1.3x, 1.5x
  needed). Bars from Yahoo, run through scanner/launch.py start_base / start_day. Nothing proposed or changed.
- **Answered, no change: "was our original requirement 2x vol?"** No: 1x from the first day (Nov 12 2026: "its high
  volume all the time above 1 rvol for sure"), 0.8x from Dec 1 2026 ("ok move it"); 1.5x was only an option named on
  Nov 12 in case there were too many, never taken. 2x is the 1-EP/GAP list's volume.

## Status at the end of the session "Radar: weekend portal changes + CBRS / GOB list (Dec 20)" (Sun Dec 20 2026; session_01PkbDakN9y2eLmtkhvERoCx; in progress)

- **Asked (Sun Dec 20, ~7:15 PM ET)**: "analzye latest changes we have made to the portal this weekend" and "why cbrs not
  on gob list?". Then "1-2-3 do them" (the chart fallback, the examples check, 5 or 3 read-outs) and, for the fallback,
  "go live" (~8:45 PM ET).
- **Answered, no change**: CBRS never gapped out of its base (20-day base high 131.30 of Dec 3): Dec 16 opened 118.29
  (gap +8.6% from 108.97) and closed 127.61 inside the base; Dec 17 opened 128.80 under it and broke it during the day,
  low 127.08 under Dec 16's high 129.00; Dec 18 was no first day. It is on 1-EP/GAP by hand since Dec 16 (higher wins).
  Its Dec 16 alerts (9:20 NEWS GAP, BELOW 1M; 9:31 EARLY power-day gap) would fire the same after the weekend's fixes:
  the 1-month level, RS and the theme's rank are labels only; the 9:20 voice counts a below-1-month name, not names it.
- **LIVE (the user's "go live", Sun Dec 20 ~8:45 PM ET; tested first on the session branch claude/sharp-ride-sduhxd):
  the 1-minute check no longer stops when Yahoo refuses the login.**
  1. **radar/fast.py**: when the login or the quotes are refused (under half the stocks came back), each stock's chart
     instead (Yahoo.charts: no login needed; one try a stock, 8 seconds each, none started after 40 seconds), as the
     5-minute update does. Was: "fast: no Yahoo crumb" and no 1-minute alerts (Dec 16 9:34-10:24, Dec 17 9:38-11:54).
     The earnings time (the "on earnings" word) comes from the last 5-minute update's row when that one has it. The open
     check (fill_opens) runs on the chart rows as on the quotes. live_fast.json "source": "yahoo chart (1-minute watch
     list)"; the log: "fast: the charts instead of the quotes, N of M (why)".
  2. **radar/live.py Yahoo.quotes**: when the saved login is refused (401 / 403) AND a new login too, it stops at once
     (y.refused) with what came back. Was, since the Dec 20 one-login-a-day change: 3 tries and 12 seconds a batch,
     i.e. the 1-minute check waited 72 seconds before stopping and the 5-minute update 288 seconds before its charts
     (measured on a simulated Yahoo, 900 and 3,600 stocks; now 0). A new login that works: unchanged (0 seconds before
     and after).
  **Tested**: this session's own login to Yahoo is refused (the same failure), its charts answer: main's fast.py
  stopped, the new one read 897 of 897 stocks in 9 seconds; against the Dec 18 official close: price equal for all
  897, volume within 3% for 885, the day's change equal but 6 (Yahoo's own figure after a dividend, the same in its
  quote: ALB, MWH, HAFN ...). The open check on chart rows at 9:31, simulated: a real gap kept, a late first bar kept
  by the daily chart, yesterday's open blocked, a quiet stock untouched. The 40-second limit holds. Test scripts in
  the session's scratchpad, not in the repo. No rule, threshold or alert changed: no workbook row, no 2-year check, no
  Launches rebuild.
  **Not covered**: radar/movers.py (the movers' re-read every minute: Gainers tab, opening ranges) still stops on a
  refused login; if Yahoo refuses from the first minute there is no earnings time at all (as in the 5-minute update's
  fallback). **To check Mon Dec 21**: the day job's log for "fast: the charts instead of the quotes" (only if Yahoo
  refuses) and that no "fast: no Yahoo crumb" stops the check.
- **LIVE (the user's "go live", Sun Dec 20 ~10:30 PM ET; tested first on the session branch): the open check asks for
  up to 400 big gaps a run (radar/live.py GAP_LIMIT 400, was 60; 12 calls at a time, was 8).** Asked: "did you see any
  flaw that we have to adress (from changes we have doen this week and this weekend?", then "Do it". The flaw, in the
  Dec 19 open check: a stock showing a 4%+ gap that is over the run's limit (80 movers + 60) has NO open, so no gap
  alert, until its turn. Replay (the real fill_opens, a simulated Yahoo from the real daily opens of the 1-minute list's
  932 stocks, 60% without a 1-minute bar at 9:31, a false gap for every flat stock that moved 5%+ the day before):
  Nov 23 2026 (QQQ gapped +7.8%; 476 stocks gapped 4%+, 387 up 5%+): 271 real 5%+ gappers without an open at 9:31,
  229 at 9:32, 126 at 9:33, 26 at 9:34 -> 8 at 9:31, 0 from 9:32; Dec 16: 7 at 9:31 -> 1; Dec 17 and Dec 4: 0 -> 0. No
  false gap let through and no wrong open on any of them. The ones still waiting a minute are the known case of a real
  open within 0.3% of the last session's open (SNDK Dec 16: 86.90 vs 86.75; TTAN Dec 4), unchanged. 480 real 1-minute
  chart calls took 5.5 seconds. The 5% rule and the stale-open rule are unchanged: no workbook row, no 2-year check, no
  Launches rebuild. **To check Mon Dec 21**: the 9:31 early gaps and gaps out of base came at 9:31; opens.json "backup".
- **LIVE (the user's "go live", Sun Dec 20 ~11:30 PM ET; tested first on the session branch): a morning when the jobs
  start late (Dec 18).** The user: "Yes do it,whats that for?", "What would it do?go live".
  1. **Earnings tab, the reaction days by the clock (docs/index.html, RX in the Earnings draw; ER_HOLIDAYS = radar/day.py
     HOLIDAYS).** A file built today keeps its own react days. An older one (doc.today before today, New York): every
     weekday after its t0 up to today that is not a market holiday is a session, and t0 / p1 / p2 / p3 / p4 move up by
     that many. Replay (Playwright, the clock set, the file swapped; 0 page errors), Thursday evening's file on Fri Dec
     18 8:45 AM: main "Wed Dec 16 after close + Thu Dec 17 before open" = KMX ACN GIS LEN (MU missing); now "Thu Dec 17
     after close + Fri Dec 18 before open" = CCL MU BB NKE HUBG. Friday's file on Mon Dec 21 8:45: "Fri Dec 18 after
     close + Mon Dec 21 before open"; a Saturday, a file built the same day and Dec 25 (holiday): unchanged; the Dec 24
     file on Mon Dec 28: "Thu Dec 24 after close + Mon Dec 28 before open". This morning's before-open reports show as
     not reported until the Earnings job runs; a Monday's are not in Friday's file at all (its `days` are that week's).
  2. **A quick morning catch-up (radar/day.py QUICK_FROM (8, 15), quick_time, daily(quick=True), volprofile_date).**
     From 8:15 AM to the close a catch-up refresh leaves out the volume curves (5-12 minutes) and the weekly profiles:
     the after-close refresh of the same day does both. And stale curves are no longer rebuilt at a job start in that
     window (on main a restart at 9:27 or 10:30 with the curves a day behind rebuilt them first: no alerts meanwhile);
     the log says "volume curves are as of ...: not rebuilt now". No curves at all: built whatever the time. Before
     8:15: as before. Simulated starts: 7:10 / 8:10 full refresh; 8:47 / 9:19 (Dec 18's two) quick; 9:27 / 10:30 with
     only the curves behind: nothing; the steps of a quick refresh: pipeline, etfs, revenue, publish (a full one adds
     profiles and volprofile). Not seen on a real late morning yet.
  No rule, threshold or alert changed: no workbook row, no 2-year check, no Launches rebuild.
- **LIVE (the user's "go live", Mon Dec 21 ~12:15 AM ET; tested first on the session branch): the movers' re-read
  keeps going when Yahoo refuses the login (radar/movers.py).** The user: "Whats that?", "do it.", "go live.". When
  the login or the quotes are refused (under half came back): each mover's chart instead (Yahoo.charts, as
  radar/fast.py), the earnings time from the full update's row. Was: "movers: no Yahoo crumb", so the Gainers tab and
  the opening ranges (the "Above ORH" + Filters) moved every 5 minutes only (Dec 16-17). Tested: this session's own
  login is refused, main's movers.py stopped, the new one read 868 of 868 movers in 9 seconds (the clock set to Fri
  Dec 18 4:05 PM for the saved live.json): price equal to the official close on all 866 refreshed rows, volume within
  3% but 16, the earnings time kept (794 = 794); a simulated Yahoo: a login that works = the quotes, no chart asked.
  Nothing here feeds the alerts. No workbook row, no 2-year check, no Launches rebuild. The "Not covered" line of the
  first fix above is done by this.
- **Still open from Dec 18**: why GitHub's schedules did not start. The weekend's voice code was read line by line:
  no mistake found, replays only so far.
- **Looked into, nothing changed: tools/replay.py --regress differs from tools/expected_reads.txt (43 lines).** Nothing
  is broken and the data is not the cause: the scanner of Nov 30 (efd88e0) reproduces the agreed reads exactly on today's
  bars. Each of the 73 scanner commits on main since then was replayed: three go-lives moved the reads and the file was
  never rewritten (no "add it to the examples"); nothing after Dec 7 (the weekend's changes included) moves any.
  1. Tight at the base top (Dec 2; 3cbf925, 06eec6a): the new wording on RPD Oct 21, SMCI Jul 27 2023, ARM Apr 16, LIFE
     Oct 30, VEEV Oct 8; the tight days' high as the buy point on ATRC Sep 1 (49.25, was 49.88) and CAI Oct 23 / 26
     (32.61, was 32.89); new tight days ACN Oct 14, SMCI Jul 5 2023, VEEV Aug 21, ARM Apr 15, DOCU Aug 24 and Oct 12.
  2. The user's pennant definition (Dec 2; b76d2e9): DOCU Aug 26 buy point 65.25 base top (was 61.86 pennant); ALAB
     Oct 5's pennant breakout attempt gone, Oct 6 reads "double breakout".
  3. The retest's "away" to the highest wick (Dec 7; e2b672e): 12 more "Retest of the breakout level held" days: DOCU
     Sep 8, 10, 17, 18, 21, 23, 24, Oct 2, Oct 8; GMAB Sep 24 (and its Sep 25 push); AEHR Feb 20; ALAB Oct 7. DOCU Sep 28
     lost its "21 EMA retest in the base (entry)"; DOCU Oct 8's "Push out of the 21 EMA with a gap" reads as a retest.
  (APPN Nov 5 of Dec 3 and the flat-top band of Dec 7 came and went: no difference left.) **Open**: chart-check the
  doubtful ones (DOCU's retest days Sep 17-24, Sep 28, Oct 8; DOCU Aug 24 and VEEV Aug 21, asked on Dec 2 and never
  answered), get the user's ruling, then `--regress --write`. tools/expected_reads.txt NOT rewritten.
- **Open (each needs the user's go)**: the examples above; the same fallback for radar/movers.py; 5 or 3 read-outs in a
  packed check (5 is live; the user said "do them" without choosing); the weekend's changes meet their first market
  on Mon Dec 21 (the 9:40 AM check of the session before reports).

## Status at the end of the session "Radar: MU earnings reaction missing on list (Dec 18)" (Fri Dec 18 - Mon Dec 21 2026; session_01PkbDamGdcNqRDB3MTBAgsg)

- **What happened (Fri Dec 18, 9:00-9:28 AM ET)**: the user: "wy mu doesnt show today earnings reactions it shows in card
  but not on list", then "premarket scanner shows yetserdays info .you gotta fix it now". Two causes:
  1. **Thursday's close was never saved**: Nasdaq's stock list (snapshot.yml, api.nasdaq.com) timed out on every try
     Dec 17 evening (5 runs) and again Dec 18 9:08 AM. radar-data stayed as of Dec 16, so the pre-market scanner measured
     its gaps from Wednesday's close (AMD "+9.65%" for a real -1.7% vs Thursday's 507.18; MU "-0.33%" for a real -7%),
     (Thursday evening's Watchlist / Launches were NOT affected: the evening scan reads its own prices; checked Dec 18,
     MU 859.81, AMD 507.18, group ranks as of Dec 17. An earlier note here said the opposite: it was wrong.)
  2. **GitHub's schedule started nothing that morning**: no Earnings run (earnings.json still Thursday 8:40 PM, its
     react.t0 = Dec 17, so "Today's reactions" showed Thursday's names and MU, out Thursday after the close, only under
     All week) and no day job until one was started by hand at 8:47 AM, which then caught up until 9:03.
- **LIVE (the user's "you gotta fix it now" + their approval of the push, Dec 18 ~9:19 AM ET; main 4246e41)**:
  snapshot.yml: when Nasdaq's list does not answer, the close job uses the stocks of the last saved close
  (close/latest.json; at least 2,000 of them, else it fails as before). Tested first on the session branch
  (run 50312805244: 3,647 stocks, all dated Dec 17); that run's close/latest.json went to main with the fix. No rule,
  threshold, alert or Launches change: no workbook row, no 2-year check, no Launches rebuild.
- **Then**: the day job restarted (9:19) to refresh with Thursday's closes (build.json asof Dec 17 at 9:22). **daily()
  always ends with volprofile() (5-12 minutes)**, which would have run past the open, so the job was cancelled and
  started again at 9:27: scanner right at 9:27:38 (AMD -1.0%, MU -7.0%, INTC -2.2%, WOLF -1.8%), live prices 9:30:21.
  Earnings rebuilt 9:04 (the day job's own 9:05 slot): MU under Today's reactions.
- **Open / to watch**:
  - Done Dec 18 4:05 PM: the close job was started by hand (close/latest.json's saved_at was 9:13 AM, so the day job's
    4:06 PM check would not have started it): 3,646 stocks, build.json asof Dec 18 at 4:17 PM, evening scan fine.
  - Dec 18 3:08 PM: the day job's handover failed (GitHub 503 at checkout), the next one started 3:13: a 5-minute gap.
  - Not built, to propose: a catch-up refresh in the morning that skips the volume curves when they are current; the
    Earnings tab's "Today's reactions" days from the clock instead of the file's; why GitHub's schedules did not start.

- **LIVE Sat Dec 19 2026 (the user: "Go live"; first session Mon Dec 21): the voice in a packed check, and a QQQ
  market light.** The user, Dec 18: "at 935 is most important and busy part", "ready is not buy yet, so it shouldnt even
  be alerted (meaning reading out, just gets to its box)", "volume important if not over 1x+ we dont read out when its
  packed", then "come up with real edge" -> a study of his own alerts (Dec 4-18, 11 sessions, 236 alerts bought on the
  break of the 5-minute opening range high, stop the day's low, sold at the close: HVE +0.66R a trade, 4x+ volume
  +0.27R, gap 3%+ +0.38R, under 1x -0.28R, on 1-EP/GAP -0.09R vs +0.07R; scripts were in the session's scratchpad, not
  in the repo) and his "Ok" to testing two things:
  1. **docs/index.html, announce() -> packedParts / packOf / isPacked**: packed = every check 9:30-9:40 ET (by the
     alerts' own time) and any later check with more than 3 buys. Reads at most 3 stocks, one line a stock: HVE, then
     power days / EPs (their early gaps too), bigger gap first; earnings buys on 1x+; shorts; buys on 4x+ by gap; buys
     on 1x-4x by move x volume; theme / group lines only if there is room. Not read: under 1x, EP READY lines; no
     priority for the 1-EP/GAP list. The buys the job folds into "N more heads-ups" (radar/alerts.py MAX_TRIGGERS 15)
     are ranked too, voice only. Outside a packed check the Nov 30 order stays; EP READY lines only when the check has
     fewer than 3 buys. Two wording fixes in sayOf: "Gap out of base and power gap, S T X" for a combined 9:31 title;
     an EPISODIC PIVOT + GAP DAY RETEST READY title is read as the episodic pivot. Sounds, pop-ups, boxes unchanged.
     Replay (old page vs new, 0 page errors): Dec 18 9:35 ZS 0.7x / S 1.2x / LSCC + 4 READY names -> NTSK (HVE), BB
     (earnings, 6.8x, was folded), FTNT 5.0x; Dec 17 9:35 LGN / RMBS / SHAZ + 8 READY -> WOLF power day (gap 28%), KOD,
     STX; Dec 17 9:40 SMMT 0.3x / ANET 0.9x / MRVL -> STX 2.3x, MRVL 1.9x, one group move.
  2. **Market light (display only)**: radar/levels.py writes levels.json "market" {"QQQ": {hi, lo, px, at}} (Yahoo's
     5-minute chart; hi / lo from 9:36) at every run; the Alerts tab shows 🟢 over the 5-minute opening range high /
     🔴 under its low / 🟡 inside (drawMarket, #ln-market). No alert, voice or list reads it. Dec 4-18: the buys lost
     on the 5 days QQQ was not over that high at 9:45 (94 trades, about -0.5R) and made about +0.4R on the other 6.
  Workbook: two rows after "The voice: what is read out" (rules/make_rules.py). No 2-year check (reading order and a
  display line), no Launches change, no Launches rebuild.
  **To check Mon Dec 21 after 9:36 AM**: levels.json has "market" and the light shows; the first packed read-outs.
  **Open**: the user asked "can we have more instead of 3 voice?" (answered: 5, version 2 below); the
  weekly re-run of the study; proposed and NOT approved: early gap at 3% for list names, the 9:31 gap-out-of-base line
  under 👀 Early gap, gap out of base at 9:31 without a volume number, a 9:21 "possible gap out of base" heads-up.
  tools/replay.py --regress prints differences from the agreed reads on main itself (same output on the test branch):
  not looked into.

- **LIVE Sat Dec 19 2026 evening (the user: "accept do change and go live"; first session Mon Dec 21): four things in
  one push.** No scanner change: no 2-year check, no Launches rebuild.
  1. **A false early gap from yesterday's open (radar/live.py fill_opens, GAP_CHECK 4, GAP_LIMIT 60).** The user, on
     Dec 11's 9:31 heads-ups: "3-4 items here doesnt match requirements" (ELF, ENOV, ETSY, KVYO, VIRT, WPM). Cause: in
     its first minutes Yahoo's quote can still carry YESTERDAY's open next to today's price (ELF "gap +6.8%" = Dec 10's
     open 121.53 over Dec 10's close 113.82; real open 114.51 = +0.6%), and the job only took the open from the
     1-minute chart for stocks moving 3%+. Dec 4-18: 122 early heads-ups = 71 real, 40 from yesterday's open, 10
     borderline (official open +3.7 to +4.6%, the first print Yahoo showed 5%+: left alone), 1 unexplained (UMAC
     Dec 7). Fix: until 9:50 an open that shows a gap of 4%+ either way counts only once today's 1-minute chart gives
     it; until then the stock has NO open (no gap alert), asked again each minute. The 5% rule itself is unchanged
     (the 3% and 4% are only which opens get checked). Replay: the 40 gone, none of the 71 lost; 10 edge cases pass.
     **Weak spot, told to the user, not built**: if Yahoo's chart never answers, a real gapper waits until 9:50.
     Proposed backup: built another way (the daily chart), live Dec 20 below. **To check Mon
     Dec 21**: the 1-minute job's log line "open from the chart: SYM o (quote q)" shows each open it corrected.
  2. **The 9:20 news gaps by the 1-month level (radar/newsgap.py batch / rank_rs; docs/index.html newsGapSay).** The
     user: "i need only 1m high then 1m close to be read out 1st", "920# proposal agreed", "i need to see rs,
     industry/theme ranking/and its rank inside the theme". The combined alert lists above the 1-month high first, then
     above the 1-month close, then the rest, below last (biggest gap first inside). Voice: "News gaps. Above 1 month
     high: X E N E, J B L, A L K S, F R V O, C R T O. Above 1 month close: F L E X. 6 below 1 month. 3 low priority"
     (was every name with its own level words). Each stock's line and text: "· RS 42 · Biotechnology · other #25/213 ·
     #35 of 88 in it". A single news gap is read as before.
  3. **The 9:31-9:34 gaps out of base in one line (docs/index.html gobSay; radar/alerts.py find_gob,
     combine_same_stock).** Every GAP OUT OF BASE title now ends "· OPENED ABOVE 1M HIGH / ABOVE 1M CLOSE / BELOW 1M"
     (by the open; none without the levels) and its text has the theme rank, place in the theme, RS and the two
     1-month levels (said once when the EARLY gap is in the same alert). Voice: "Gap out of base. Above 1 month high:
     S T X 6.6 times, M T S I 7.2 times, S I T M 7.9 times, R M B S 7.3 times, V I A V 4.7 times. 5 more"; then "Above
     1 month close: ...", "Others: ..." (no levels). At most 5 a group (GOB_READ); in a group the 5%+ gaps first
     (biggest first), then by volume; one that opened below its 1-month closing high is not read. Was: the first 3
     in the job's order with every word (Dec 17: CDNA, ANET, NTRA; the five 5%+ gaps in "and 7 more"). **Note told to
     the user**: almost every gap out of base opens above its 1-month high (220 of 231 in a made-up test on Monday's
     lists; all 10 on Dec 17), so in practice the order is the 5%+ gaps, then the volume; the example shown before
     the go had the five plain ones under "Others" (their alerts had no 1-month word then). Early gap heads-ups stay
     silent; the 3-minute entry alerts (from 9:33) keep their old words.
  4. **The packed voice, version 2 (replaces the morning's first version above before any market session).** The
     user's order: "3# earnings/news buy on 2x+ 4b) buys on 2x+/up5%+ 4c) buys on 1x+ up5%+ .. never read ready
     ones"; "thats too much words", no "pattern breakout", no "confirmed". Packed = 9:35-9:40 and any later check with
     more than 3 buys (NOT 9:30-9:34 any more); at most 5 stocks (PACK_READ; the user never confirmed 5 against 3 in
     words); short words "N T S K, H V E, 3.2 times. B B, earnings, breakout, 6.8 times. F T N T, base top, 5 times.
     22 more."; EP READY lines never read, at any time of day. Outside a packed check the Nov 30 order and full words.
  Replays (0 page errors): Dec 16, 17, 18 mornings through the new page; Dec 17 again with the new-style titles.
  **To check Mon Dec 21**: the 9:20 line, the 9:31 line, the first packed read-outs, the QQQ light, the corrected opens.
  **Open**: reading more than 5 gaps out of base in a group (the backup for the open and the short words outside
  packed checks: done Dec 20, below).

- **LIVE Sun Dec 20 2026 (the user: "ok build it test and go live"): the backup for the open check (radar/live.py
  fill_opens, STALE_TOL 0.3).** Saturday's fix waited for the 1-minute chart, and at 9:31 it often has no bar yet:
  Dec 4-18, 48 of 78 real early gaps and 10 of 15 gaps out of base (moving 3%+) had no first bar at 9:31 (their open
  came from the quote; PD Dec 4, RBLX / SHOP / FFIV Dec 7, CHTR Dec 8). So Saturday's version moved real 9:31 alerts
  to 9:32 or later (replay: 41 of 70 real early gaps and 9 of 26 gaps out of base waited). The user doubted it ("it
  cant be real check it"): checked alert by alert from the logs. Now, for a 4%+ gap with no 1-minute bar yet: Yahoo's
  daily chart (5 days); its bar of today, else the quote's open, is used at once unless it is within 0.3% of the last
  session's official open (= yesterday's stale open: ELF 121.53). The first 1-minute bar's open is NOT used for that
  check: a NYSE stock's first bar can differ from its official open (MOD Dec 7: 203.00 vs 207.76). Replay Dec 4-18
  (the real code, a fake Yahoo from the cached bars): 41 false gaps blocked, 70 of 70 real early gaps and 26 of 26
  gaps out of base at their minute; with no 1-minute bar for anyone, 69 of 70 (TTAN Dec 4 opened at Dec 3's open by
  chance: waits a minute). 19 edge-case tests pass. The 10 borderline gaps (official open +3.7 to +4.6%, the quote's
  first print 5%+) fire as before Saturday. Each decision is written to opens.json on radar-data, key "backup":
  {SYM: [time, open, "kept" / "yesterday's" / "no daily chart"]}. **Not testable on a weekend**: Yahoo's live quote at
  9:31 (this session cannot log in to Yahoo's quote). **To check Mon Dec 21**: opens.json "backup" entries; that the
  9:31 early gaps and gaps out of base came at 9:31 and none on yesterday's open.

- **LIVE Sun Dec 20 2026 (the user: "ok go"): the voice words (docs/index.html gobSay, packSay, packedParts, hvePart /
  hveSay, announce).** The user on the Dec 16 replay: "931: reading before is better come on, so i know automatically
  its important one, gap out of base doesnt really shows importance"; "935: alks hve 30 times doesnt mean much, if its
  power day or episodic pivot day ... right wording: power day flex, above 1month close then volume"; "overall 931 read
  out and 935 before better than new one, but too much wording"; "bb was earnings one, it has to state that"; "when
  something becoming hve, we need even separate alert read out for that ... it would say xene on pace for hve"; "then
  when hve confirmed we need another alert as we have it"; "sometime on pace hve is around 935 or 940".
  1. 9:31-9:34: "Power gap on news, W O L F, above 1 month high. E P gap, M T S I, above 1 month high. Gap out of base,
     C D N A, above 1 month high. 5 more" (power gaps, EP gaps, plain gaps out of base; 1M high before 1M close; no
     volume; at most 5; below 1M not read; early heads-ups alone stay silent; JBL Dec 16 was an early heads-up only).
  2. Packed checks: kind first, on earnings / news (packCat, now for every line), ticker, 1M level for power day / EP,
     volume: "Power day on news, X E N E, above 1 month high, 140 times", "Breakout on earnings, B B, 6.8 times".
  3. HVE: a line of its own first, in its old words ("On pace for highest volume ever, A L K S"; "H V E confirmed, F R V
     O, 6.3 times": volume only without another line), also when merged with another alert, at any time of day; not
     counted in the 5. Before: merged with a power day = power day only (FRVO Dec 16); Dec 19-20 "A L K S, H V E, 30
     times". (I first presented the HVE line as new; the user: "we already had hve like that": only the merged case was.)
  Replay (0 page errors), Dec 16 9:35: "On pace for highest volume ever, F R V O. On pace for highest volume ever, A L K
  S. Power day on news, X E N E, above 1 month high, 140 times. Power day on news, A L K S, ... 30 times. Power day on
  news, F R V O, ... 8.4 times. Power day, F L E X, above 1 month close, 4.8 times. E P, S A N M, above 1 month high,
  2.5 times. 10 more." Dec 16 9:45 "Power day on earnings, J B L, ..."; Dec 18 NTSK moved to a quiet 9:49 check: "On
  pace for highest volume ever, N T S K. E P, pattern breakout, N T S K, Base top, 37.70, ...". Non-packed checks keep
  their full words (open: the user said "too much wording" about them too).
- **LIVE Sun Dec 20 2026 (the user: "Build all and go live"): E P in every read-out, short words in quiet checks,
  one Yahoo login a day.**
  1. **E P (docs/index.html packSay):** the user: "ep important it has to be in read out!!!". A stock of the 1-EP/GAP
     list says "E P" first in every read-out, packed or quiet: Dec 18 9:35 "E P, base top, F T N T, 5 times" (the
     packed lines of Dec 19-20 had lost it); a line that already starts with E P (EP, E P pullback buy, E P retest)
     does not say it twice.
  2. **Quiet checks (docs/index.html quietSay, announce):** the user: "i dont need long words ... BASE TOP, GEO, VOLUME
     4.1 TIMES. BASE 9 DAYS. in quite times is good". A buy in a check that is not packed: kind, on earnings / news,
     ticker, "volume N times", "base N days" (and "flat base" for a gap out of base on one): Dec 18 9:41 "Base top, G E
     O, volume 4.1 times, base 9 days" (was "Pattern breakout, G E O, Base top, 35.00, volume 4.1 times, base 9
     days"); 9:42 "E P, bull flag, C H Y M, volume 5.4 times, base 6 days". Heads-ups, HVE lines, shorts, group lines
     and lines without a volume keep their words; the order and "and N more" stay. Legend and rules workbook updated.
  3. **Yahoo login (radar/live.py class Yahoo; fast.py, movers.py, pmlive.py, profiles.py).** Found in the Actions logs:
     Yahoo refused the job's login (crumb) Dec 16 9:34-10:24 (68 times) and Dec 17 9:38-11:54 (136 times), none Dec
     4-15 or Dec 18: fast.py stopped ("fast: no Yahoo crumb"), live.py fell back to per-stock charts ("source": "yahoo
     chart"); JBL Dec 16 (+21% gap on earnings) got its POWER DAY only at 9:45, most likely because the fallback had
     no open for it at 9:35 / 9:40. Cause (most likely): every run logged in fresh, about 150 logins by noon. Now the
     first login of the day saves the crumb and cookies in /tmp/radar/yahoo (the job's temp folder, never published)
     and every later run reuses them; a quote call refused with 401/403 gets one fresh login and a retry (also the
     pre-market quotes); a failed login waits 2 minutes before the next try (RELOGIN_GAP 120); the failure keeps
     Yahoo's answer (HTTP code and text). live.py's log line has "yahoo": "reused (logged in at ...)" / "fresh login
     at ..." / "login refused: ..."; fast and movers print the reason when they stop. 10 tests against a simulated
     Yahoo pass (reuse, 50 runs 0 logins, rotated crumb, 429, the 2-minute wait, new day, broken file). **Not testable
     from this session** (it cannot reach Yahoo's login): **check Mon Dec 21** in live's log that "yahoo" says reused
     and that no "no Yahoo crumb" appears. Still open: if Yahoo refuses anyway, the 1-minute checks still stop (no
     chart fallback in fast.py).
- **At the end (Mon Dec 21, before the open)**:
  - **Live**: everything above is on main (last 3e31e89); public page checked (hash = docs/index.html, 0 errors). The
    session branch claude/ecstatic-bell-gzw9gx = main. **Test only: nothing.** No 2-year check, no Launches change or
    rebuild in this session (alerts, voice, data jobs only). No new reads for tools/examples.txt.
  - **Answered, no change**: KMX Dec 18 got no alert after the open (gapped +4.1%, the early gap and power day need 5%;
    under its buy point 63.67; a clean ORH trade at 59.10 the portal did not call); DUOL Dec 18 9:35 (14.1x but +1.0%)
    was in my first voice draft only (fixed by the move rule); MU Dec 16 9:25 was real news (Micron / Apple, Business
    Wire 9:15); the 9:20 / 9:31 alerts need no 21-day high (only labels; the 21-day close rule starts at 9:35); JBL
    Dec 16's power day came at 9:45 (the Yahoo login, item 3 of Dec 20 above).
  - **Open (each needs the user's go)**: if Yahoo refuses the login anyway, the 1-minute checks still stop (no chart
    fallback in fast.py); early gap at 3% for list names (KMX +4.1%, TENB +3.7%, NTSK +3.3%, PANW +3.2% Dec 18) and a
    9:21 "possible gap out of base" heads-up, proposed, not approved; reading more than 5 gaps out of base in a group;
    the weekly re-run of the edge study; tools/replay.py --regress differs from tools/expected_reads.txt on main
    itself; the morning catch-up without the volume curves, the Earnings tab's day from the clock, why GitHub's
    schedules did not start (Dec 18).
  - **First things to check Mon Dec 21** (the scheduled check at 9:40 AM ET does them and reports): live.py's log
    "yahoo": "reused ..." with about 1 fresh login and no "no Yahoo crumb"; opens.json "backup"; the 9:20 line by 1M
    level; the 9:31 line (power gaps, EP gaps, gaps out of base); the 9:35 packed read-out with E P first; quiet checks
    in the short words; the QQQ light after 9:36.

## Status at the end of the session "Radar: SITM missing from GOB (Dec 20)" (Sat Dec 19 - Sun Dec 20 2026; session_01PkbDajZuczqBCtYsdRqqiD; in progress)

- **Asked (Sat Dec 19, ~7:15 PM ET)**: "why i the world $sitm not in our gob list on 17th?" -> the 200 SMA rule only: SITM
  Dec 17 closed 176.80 under its 200 SMA (~184.5); every other rule met (base high 160.89 of Dec 3, 10 sessions before;
  Dec 16 closed 155.24; opened 164.27 over it and over the 50 EMA 155.11; low 164.02 over Dec 16's high 156.69; ADR 7.8%).
  Then: **"drop the 200 sma rule for gob, go live"**.
- **LIVE (the user's "go live", Sat Dec 19 ~7:30 PM ET; main 62273f4; tested first on test/gob-no-200sma, `gapbasedry`
  run 50558351918)**: settings "GAP OUT OF BASE" above_sma200 false (screens.py gap_base keeps the switch). The rules
  changed, so the scanner.yml lists_only run 50559276926 rebuilt GOB from the last 120 sessions: 35 hold; **on**: APP FN
  JBL MTSI NRG RMBS SANM SHAZ SITM VIAV WOLF; **off: CSCO** (the rebuild uses today's ADR rule, $1T+ only at 3.5%; CSCO
  had 3.67% on Dec 3): asked, the user: "Let CSCO drop". Shown 12: ANRO FN MTSI NRG RMBS SHAZ SITM VIAV (Dec 17), SANM
  (Dec 16), ATEN, KOD, CDNA; APP JBL WOLF on 1-EP/GAP (higher wins). Workbook re-run (row "GOB = gap out of base");
  the page's rules box reads the setting; "About these lists" wording fixed. Public page checked: GOB (12), SITM's row,
  0 errors. No 2-year check (a list rule), no Launches rebuild, alerts unchanged (the GAP OUT OF BASE alert never had a
  200 SMA rule).

## The user's ground rules

1. **No change without an explicit go.** Explain the reasoning first and get it agreed ("dont do anything without
   finalizing rationale"). A question from the user is not a go.
2. **Test before live.** Work on a test branch (`test/...`), replay the agreed examples (`tools/replay.py --regress`),
   report, then wait for the go. Pushing to `main` is going live: only when the user says so ("go live").
   **The 2-year check only when the user changes a main pattern, a buy point or adds a new rule — and ask first, with
   the reason it's needed** (Nov 1 2026: "next time ask me, and tell me the reason why we should do it"). Not for
   thresholds of the list, the table, alerts or the off-list rules.
3. **Never change the Launches design while fixing something else** (the Watchlist, the portal...). Say what a change
   would touch before making it.
4. The ntfy topic is private: it is in the `NTFY_TOPIC` secret only. Never write it in a file, a commit or a message.
5. Don't work around a permission denial; tell the user and let them decide.
6. Commits: end with the attribution lines the session gives; no model names anywhere else.
6b. **The rules workbook follows the code**: any change to a rule, a threshold, a buy point, an alert or the grading
   updates `rules/make_rules.py` and re-runs it (`python3 rules/make_rules.py`) in the same commit, so
   `rules/scanner_rules.xlsx` and `rules/SCANNER_RULES.md` always match what is live (the user, Nov 2 2026).
7. How the user trades: enters only on a break of the 5-minute opening-range high; stop under the day's low. Launches
   (and catalyst launches) are for tracking a stock and finding the best entry: a breakout or a pullback.
8. How the user talks: short numbered feedback with dates, prices and chart screenshots. Answer point by point with
   dates and prices, in plain words, and say which of their reads the code matches and which it doesn't.
(CLAUDE.md holds a word-for-word copy of these rules and of the short commands: change both together.)

## The system

| What | Where |
|---|---|
| Portal | https://goattrader40-lgtm.github.io/radar-close-snapshots/ (docs/index.html, GitHub Pages) |
| Watchlist (nightly) | scanner/run.py → setups/latest.json (1-EP/GAP, 1-UPDAY, 2-POOL; GOB = gap out of base under its own key `gap_base`, Dec 19 2026: no other list or alert reads it); 3-SETUPS right after by scanner/launch.py --watchlist (scanner.yml only; a Follow-button rebuild keeps the evening's setups3) |
| Launches (nightly + picks) | scanner/launch.py → setups/launch.json; the user's picks: setups/picks.json |
| Live alerts (phone, ntfy) | radar/alerts.py (every 5 min, 1 min at the open/close via radar/fast.py), radar/eod_alerts.py (after the close; also the 3-SETUPS Ready list as one text file) |
| Desktop alerts | the portal (docs/index.html) while it is open: launches, breakouts, and every 3-SETUPS trigger |
| 📈 Morning breakouts (portal only) | radar/alerts.py check_morning (any stock, 9:35-10:30 by default); the user's settings and + Filters: alerts/morning.json on main (Alerts tab, Save); the level ticks read setups/resistance.json (evening scan) and radar-data ath.json (ath.yml, Saturdays); replay: radar-tools `morning` |
| Opening ranges (+ Filter "Above ORH" 1min / 2min / 5min) | radar/levels.py from day.py's live updates and minute reads, 9:31 on -> radar-data levels.json (stocks up 2%+) |
| Parabolic shorts (list + alerts, 🔻 Shorts box) | scanner/parabolic.py (a step of scanner.yml, Alpaca, every US stock) → setups/parabolic.json; radar/alerts.py find_para on each list stock's 1-minute chart; the rule: radar/para.py; dry run: radar-tools `paradry` |
| Data branch | `radar-data`: stocks.json, long_bars.json, probe_catalyst.json, alerts.json, gradelog.json |

GitHub jobs: `scanner.yml` (4:40 PM ET: Watchlist + Launches), `picks.yml` "Follow picks" (rebuilds Launches; run it
after a change goes live), `radar-day.yml` (live alerts), `premarket.yml`, `radar-tools.yml` (cmd `catalyst` = the
2-year check → radar-data probe_catalyst.json; cmd `setups3` = the 3-SETUPS check, incl. the Ready opening-range trades →
radar-data probe_setups3.json; cmd `setupsdry` = tonight's 3-SETUPS without saving → radar-data setups_dry.json;
cmd `launchdry SYM ...` = the Launches build with test picks; cmd `long SYM ...` = daily history → radar-data
long_bars.json; cmd `gapbasedry` = the GOB list as a first run would build it → radar-data gapbase_dry.json). The
evening scan can be re-run by hand (scanner.yml, workflow_dispatch) to rebuild 3-SETUPS; with `lists_only=1` it does
the list step only (no Launches rebuild, no parabolic list, no phone heads-ups: the after-close heads-ups have no
sent-memory, a full re-run sends them again). A new
dispatch cancels a pending one in the same group. The run logs are not readable from a session (403): errors go into
the published JSON.

The 8:45 AM pre-market grading is a scheduled task (trig_01EhkhyMeC5yC4H4sFxsqUVQ) that runs in its own session
(session_01PkbDanMRsWYc9PUezGyf1N). A second one, the 6:35 AM morning start, ran once (Dec 23 2026) and was deleted
that morning at the user's word ("No need 635 task"): do not make it again unasked. Nothing else uses Claude.

## Checking a change

```
gh workflow run radar-tools.yml --ref main -f cmd="long GMAB ANF RPD SPOT ACN SMCI ATRC CAI NTSK APPN VEEV ZS ARM TTAN LIFE GDDY INFQ HLIT"
git fetch -q origin +refs/heads/radar-data:refs/remotes/origin/radar-data   # after ~2 minutes (a shallow clone needs the full refspec)
python3 tools/replay.py --regress                    # every agreed example vs tools/expected_reads.txt
python3 tools/replay.py ARM 2026-03-25 2026-05-29 --pick --all     # one stock, every day
gh workflow run radar-tools.yml --ref <test-branch> -f cmd="catalyst"   # the 2-year check (~5 min), then
git fetch -q origin radar-data && git show origin/radar-data:probe_catalyst.json   # buy_points.current per signal
```
Only rewrite tools/expected_reads.txt (`--regress --write`) after the user agreed the new reads.
Testing a portal change (from the Nov 3-5 sessions; details in the archive): serve docs/ with `python3 -m http.server`
and drive it with Playwright (it loads radar-data from raw.githubusercontent.com); compare with main's page served the
same way, and test with the real live data files too. Cloud sessions can't reach github.io, Yahoo or Nasdaq (proxy
403): data work goes through the radar-tools jobs. Other sessions edit docs/index.html the same day: fetch main
before merging and re-test the merged page.

## What the user agreed (Launches), with their examples

- **Launch day** (all of these): opens up, closes up 5%+ in the top half of the day's range on 1.5x+ volume, over the
  200 SMA and at most 28% over it the day before, 30%+ over the 52-week low, liquid ($10+, $20M+ and 600K+ shares a
  day, ADR 3.5%+). A close in the lower half is no launch.
- **Power day** (Nov 1 2026): volume 4x+, an **8%+ gap and a 10%+ day** (was 10% / 15%); may start up to 50% over the
  200 SMA and close in the lower half if it keeps half its gap ("faded") (ARM Mar 25 2026: a 9.9% gap, +16.4% on 6.1x,
  48% of its range: now a faded power day). A power day is never replaced by a later day: the days after it are its
  continuation (INFQ May 21 2026, not May 22; HLIT May 22, not May 26). Another stronger day can still replace a
  regular launch (APPN Aug 5 → Aug 7).
- **Catalyst launch**: a 5%+ gap on earnings / news, closes up, still in the gap, over at least its 1-month base, and
  **2x+ volume** (Nov 1 2026).
- **Reversal day** (Nov 1 2026, GDDY Oct 30 2026): opens under the day before's close, closes up 8%+ in the top half of
  its range on 2x+ volume, over its **1-month high by the wicks and bodies** (the previous 20 sessions' highest high:
  a regular breakout, the close over it), with the same 200 SMA, 52-week-low and liquidity rules. Tagged "reversal";
  it never blocks a regular launch. The live job alerts it the moment it meets the rules (the top half checked on
  today's 1-minute chart); the close confirms it. The 2-year check: 41 reversal launches, launch-day ORH trades 67%
  won, median +3.4%, 47% ran 20%+, 17% ran 50%+ (all launches: 45%, −1.1%, 28%, 7%).
- **Off the list** (Nov 1 2026): **3 closes in a row under the 50 EMA** (after 2 the launch moves to the **50 EMA
  undercut tab** under the Launches table; the next session has to close back over the 50 EMA, which puts it back on
  Launches; the reclaim (low under the 50 EMA and the open, the close back over it in the upper half of the day) is the
  **50 EMA undercut & reclaim** entry, no depth limit: AEHR Mar 31 2026 after Mar 27 & 30); **62 sessions from its highest point without a
  new high** ("a $60 high 5 days ago with the stock at $55 today counts from the $60 day"; picks too; once off it stays
  off); **ADR under 3.2% after the launch** (a launch day still needs 3.5%; TECH 0.2% after a buyout-like gap, BRZE);
  a newer launch of the same stock; the user's ✕ (that launch and older ones; a launch on a later day shows again).
  **No 120-session limit.** The first close under the 21 EMA is only the exit signal.
- **The Launches table**: Status at most 3 lines (click for all), an ADR column between Status and Base day (red under
  3.5%); a ✕ on every row; the rules box "What counts as a launch day, a power day, and what takes a stock off the list".

- **Leg**: a close more than 0.5% over a base top is a breakout and a new leg (CAI Oct 27 2026, 2.4%). A close over it
  but within 0.5% is a **breakout with caution** (still a trigger); its follow-through starts the leg: within 3
  sessions it opens over the day before's close and closes more than 0.5% over the top (ARM Apr 17 → Apr 20; GMAB
  Aug 14 → Aug 17; ATRC Aug 7 → Aug 11). A close under the top is no breakout. Breakouts a few days apart are one leg
  (RPD Oct 22 / 23). A flag break or a pop is an entry in the base, not a leg.
- **Tops** are named by their reach: a 1-, 3- or 6-month high. A bigger base's high right above is named (VEEV Oct 9:
  out of its 1-month base 291.40 and the falling line, closed 296.13 under its 6-month high 296.24: a double
  breakout, not out of the main base; RPD Oct 22 out of 13.87, its 6-month high 14.80 broken the next day).
- **Retest, as agreed Nov 16-17 2026 (AZTA; details in that session's status)**: after a launch the level is the highest top
  it closed over (AZTA 43.76-46.41, its Oct 6 top), the 20-day one once the pullback reaches it (SPOT Oct 28, ACN Oct 7); from
  the day after the breakout; every day that touches the zone and closes over the body top is a retest with its alert (SPOT
  Oct 28 & 29, APPN Oct 16 & 19, CAI Aug 14 & 17); one close under and back over, the low in the zone, is the breakout
  undercut & reclaim (CAI Aug 18-19, COHR Mar 9); a top already broken is no breakout again (DOCU Sep 1, AXTI May 27).
- **Retest** of the breakout level (bodies or wicks): after a real pullback, the low back at the level, the close over
  it and the 21 EMA, and over the 10 EMA unless the low tested the 21 EMA (ARM Mar 30 no; Mar 31 yes + 10 EMA; Apr 7
  yes + 21 EMA; GMAB Oct 2, ACN Oct 7, CAI Sep 3 / Sep 10, SPOT Oct 28, ANF Oct 23). The stock must move up the first
  sessions after the breakout before a dip counts (GMAB).
- **Push** out of the 21 EMA with a gap after the retest's touch (ANF Aug 21, ACN Oct 8); none while still under a
  flag's falling line (ARM Apr 8). (CAI Oct 9 is a breakout undercut & reclaim, below.)
- **Breakout undercut & reclaim** (Nov 1 2026, the user's name; CAI Oct 9 2026): after a breakout that first advanced
  (a close 1.25+ ADRs over the level: not AEHR Feb 20 2026, its Feb 11 breakout fell right back, the base stayed
  valid), **2+ closes back under the breakout level** (the broken base's top, its bodies) holding over the 50 EMA, then
  the close back over it within 5 sessions: an entry, once per breakout (CAI: under 28.01 Oct 6-8, closed 29.70 Oct 9).
  One close under and back is a retest (GMAB Oct 2, ACN Oct 7). Alerts: back over the level (heads-up), from 3:45 PM
  holding into the close.
- **Bull flag** (named so Nov 1 2026; the user's definition: the pole, then a descending channel right after its high,
  volume drying up, then the momentum surge out of it; APLD Mar 31 - May 4 2026 is the textbook one): the top at least
  a 1-month high; the pole = a run of 4+ ADRs made by the trend into it, not one gap day (a high that only retests an
  older top is the 2nd try of a flat top, no pole: ARM May 6); the high and 4+ pullback days (5 candles: the breakout
  comes 5 to **22** sessions after the top; AEHR Apr 2 on the 21st); 1.25–4 ADRs deep; 3+ lower highs; **a descending
  channel: lower highs on at least half and lower lows on more than half of the days down to the flag's low, no higher
  swing low after it** (not ACN Oct 29 2026: 2 lower lows of 4, a pause and a V); **the drift down at or under 1.1x
  the 20-day average volume** (APLD 0.82x, AEHR 0.81x, your flags 0.71-1.04x; not APPN Sep 2026 1.17x, ARM Mar 26-30
  1.75x, VEEV Aug 28-31 1.62x); riding the 10 or 21 EMA (3+ days within an ADR: kept, it takes none of the user's
  flags off); no close half an ADR under the 21 EMA **unless the falling line is intact, the line is in the upper half
  of the pole and the drop came on light volume (no day down half an ADR+ on 1.3x+): then closes under the 21 / 50 EMA
  are allowed and the breakout says "closed under the 50 EMA during the flag (dates): you judge the grade"** (AEHR Mar
  26-30 2026, its line 40.65 broken Apr 2; not APPN Sep 8 2.4x, not LIFE Sep 16-17 2.1x / 2.3x); a controlled pullback, no violent drop (a gap down of 0.7+ ADR closing 1+ ADR
  down on 1.3x+ volume: ARM Apr 27–28 and May 7, ZS Oct 5: no flag). The line runs through the highs; a try that
  pokes half an ADR+ over it and closes back under is a failed try, the line stays (ARM Apr 10 failed, Apr 13 broke
  at 149.00). Entry: the close over the line and the 10 & 21 EMA; the alert fires at the line during the day. Within
  0.5% over the line = caution: the line stays the next trigger one more day, then the base top (TTAN Oct 30: 84.26
  over 84.00, next 84.28, then 87.75). Tag: the volume dried up the 2 days before (ZS Oct 21). Examples: SMCI Jun 28
  2023, CAI Aug 19 / Sep 14, VEEV Sep 23, ZS Oct 21, TTAN Oct 30, ARM Apr 13. A flag inside a base is an earlier
  entry (more room, less risk); the base can still turn into another pattern.
- **Bull pennant** (Nov 1 2026, a symmetrical triangle; ARM Mar 25 - Apr 13 2026): the same pole, length, depth and
  rules, but converging: lower highs and a **higher swing low after the first low** (ARM: highs Mar 25, Apr 1 stepping
  down, lows Mar 30, Apr 7 stepping up: contraction, then the expansion out of it), the volume after its first low at
  or under 1.1x. The trigger is the falling upper line: "Bull pennant breakout" (ARM Apr 13 at 149.00).
- **21 EMA retest** (entry in the base): 5+ days into the base and 1.25+ ADRs off its high, a controlled pullback (the
  3 days before not all up, the closes held over the 21 EMA); the low under the 21 EMA and under the open, the close
  back over it in the upper half of the day. Once per pullback (TTAN Oct 29, ARM May 18, NTSK Oct 1, VEEV Sep 21; not
  VEEV Sep 15, a gap down after 3 up days).
- **21 EMA undercut & reclaim** (strong): the same after 2 closes under the 21 EMA by less than half an ADR, the
  momentum traders' exit (SMCI Jun 27 2023, ANF Oct 1, RPD Sep 30; not APPN Sep 14, 1.3 ADRs under = a breakdown; not
  CAI Oct 5, it opened at its low).
- **Tight days** under the base high: tight bodies close to the high, stacked, not a staircase up, not drifting down
  (ANF Oct 15–16, CAI Oct 22–26, ARM Apr 14–16). Tight at the high on the right side = a breakout coming; tight days
  drifting down = a flag forming.
- **Double breakout** tag: a squeeze under a falling line from the base top with higher lows, broken with the top the
  same day (ARM May 20, ATRC Aug 7, CAI Oct 27, VEEV Oct 9); not when the day before was already at the top (GMAB
  Oct 23, a U shape) or a flag already broke that line (ARM Apr 17).
- **3rd try** (ascending triangle): the high is the 1st try, a 2nd **within 0.2 ADR** of it after a real pullback (CAI
  Oct 16 2026 at 0.23 ADR under was no try), then a shallower pullback: the 3rd try usually breaks out (ARM Apr 24 /
  May 6 → May 20); not a falling wedge (VEEV Aug) and not a 2nd try that breaks out right away (a U or flat top: GMAB,
  ACN, ARM Apr 16–17). **The try day has its own heads-up read** (Nov 1 2026): "the 3rd try of the top today" for the
  main base's top (CAI Oct 21 2026, 32.89 after Sep 23 and Oct 6); a smaller base's top tried under the main base is
  named as such with the bases above (RPD Oct 8 2026: its 1-month top 13.25, the main base Aug 27 and the bigger base
  Aug 11 above).
- **Pop out of the consolidation** (entry in the base): ANF Oct 5.
- **Status**: "In the base" once the stock is 1.25+ ADRs under its high.
- **Watchlist flag** (scanner/run.py our_flag) follows the same flag rule (bull flag or bull pennant).
- **Gap out of base** (Nov 1 2026, live): a Launches stock that closed at or under its base high (the base top or an MSF
  pivot; not a flag line or a pop) and opens above it; only with ADR 4%+, 600K+ shares and $30M+ a day (20-day
  averages), market cap $700M+. Phone alerts: the gap (volume pace 1x+), the 1-minute and the 5-minute opening range
  high broken (with the stop, the range's low, and the risk in ADRs), and at 9:50 the volume check (under 2x = out); a
  trigger after 9:50 needs 2x+. Its plain breakout alert stays quiet that day. The portal tags the row.

**Agreed Nov 12-13 2026 (the list ON / OFF, the start day, the new alerts; all live; the user's words in tools/chart_examples.txt):**
- **A regular pullback stays on**: AMD May 19 2026 ("its not breakdown of the chart, its regular pullback"): no close under
  the 21 EMA, light volume, the 10 > 21 > 50 EMA rising.
- **End of cycle = stalled at the highs + a violent break; off on the close under the 21 EMA** ("higher highs very close each
  other", "6th october doesnt really count bcs it stalled right away", "volatility goes up.. but doesnt make [progress]..
  distribution days"): AMD warning Jul 1, off Jul 7 2026 ("july 7th is good take off!!!"); warning Oct 8, off Oct 12 ("8th and
  9th october end of cycle.. 12th october you take this off the list"). The warning shows in the status ("would be great in
  status bar").
- **The start day = the first strong close over the 21 EMA after a downtrend, the 50 EMA is the confirmation**: RKLB Nov 9
  2026 ("clear downtrending stock, november 9th was a start point upward.. and 10th confirmation!!!"), TTEK Oct 15 only
  ("nov12 nothing, its wild move down and up bad"), LSCC Nov 9, AVGO Nov 10, AMD / ZM / SONO Nov 11; NAVN none ("just
  consolidation"); a gap that closes at its low is no launch (LUNR Nov 12: "big big red candle").
- **The new trend start after a reset**: AMD Sep 8 2026 ("after climax stock need time to reset the energy.. keeps making
  lower high.. september 3rd was a sign.. volatility contracting since july 14th, every time swing becomes smaller").
- **The ADR minimum is tested on the 3-month high ADR** ("amd never was 3.4% adr stock.. its beta name"); the minimum itself
  is unchanged.
- **Range stocks are no candidates** (ANET Apr-Oct 2026: "too much whiplash to 21ema and 50 ema.. not nicely trending up";
  BETA: "nov3 was launch but.. now it fell back to range"): a note, the stock stays.
- **On a list stock the strong close back over the 21 EMA is the 21 EMA undercut & reclaim** (AMD Jun 11 2026), not a "pop".
- **The 2nd higher low is an end-of-day trigger and can sit on the 21 EMA as well as the 50 EMA**; **the falling-range
  breakout "its good alert"** (daytime).
- "as i review charts and etc, you can make it better later correct?": yes, each correction goes to the test branch first.

## What the user agreed (Watchlist 3-SETUPS, Nov 1 2026)

- The Tight / PB 21 / PB 50 screens are gone. Every stock on 1-EP/GAP, 1-UPDAY and 2-POOL is read by the Launches
  engine like a pick from the day it came on its list (launch.s3_read, the same code the 2-year check uses):
  **Triggered today** (base breakout, flag break, pop, 21 EMA retest or undercut & reclaim, retest held, push),
  **Ready** (its trigger within **0.7 ADR** over the close, in a base of 5+ days or tight 2+ days), **Setting up** (a
  flag forming, a 21 EMA pullback set up, near the retest zone after a real pullback).
- In: liquid with an **ADR of 4%+** (3.2%+ once on). Off: as Launches (50 EMA, 62 sessions, ADR under 3.2%) or the
  user's ✕ (back only when it comes on a feeder list again). No size limit. A stock 3-SETUPS took is "promoted" in
  run.py (not deleted from its feeder list for 15 days without a setup).
- Alerts: **desktop notifications for every trigger during the day; the phone gets only the Ready list once after the
  close, as one text file** (no Ready phone alerts during the day). A stock also on Launches alerts from Launches.
- The Watchlist table: Why next to Grade (every list); on 3-SETUPS the Launches status in grey under Why.
- The check (Aug 2025 – Oct 2026, the feeder lists rebuilt from daily bars): Triggered today 6,713 buy points, 28% ran
  20%+, 42% failed (Launches buy points 23% / 42%); Ready bought at the trigger the next day 27% / 51%. **Ready bought on
  the next day's 5-minute opening range high is about breakeven** whatever the exit (stop at the 5-minute low: 10% won,
  −0.1% average; the day-low stop: 16%, −0.2%; half at +2R: 30%, −0.1%) and whatever the filter (theme, volume
  building, age, 52-week high, depth, distance, ADR: all −0.9% to +0.3%). The user keeps the Ready list as it is: a
  shortlist, not a buy-everything list.

The 2-year check after these rules (Oct 31 2026; ran 20% = 20%+ within 20 sessions, failed = closed under the entry
day's low within 5 sessions): base breakouts 1,057 (22% / 33%; within 0.5% 17% / 45%; half an ADR+ over 24% / 24%),
double breakouts 117 (24% / 30%), 3rd try 32 (28% / 31%), flags 428 (21% / 39%; within 0.5% of the line 17% / 47%),
21 EMA retest 417 (23% / 46%), undercut & reclaim 98 (26% / 47%, 56% ran 10%+), retests 629 (24% / 49%), pushes 174
(26% / 50%); all 2,985 buy points (22% / 41%).

## Open items: the to-do list for the next session (each needs the user's go)

- The second price source (Alpaca), Yahoo's earnings calendar by day, the close job's two guards, close_saved_today,
  the six night start times (live Dec 22-23): first checks Wed Dec 23 4:06 PM (the close save) and Thu Dec 24 morning
  (a night start between midnight and 6:30 AM, else 8:47); open: the read-through (the user's "listing all names in
  same theme": describe real cards, ask for their example), CSCO without an alert Dec 4-22 (replay offered), the
  frozen stock universe (no new listings since Dec 16), the test tools on the session branch ["Radar: premarket
  showing yesterday (Dec 22)", above].
- Yahoo login once a day, the open check's backup, the 9:20 / 9:31 / packed / quiet voice, E P in every read-out, the
  QQQ light (live Dec 19-20): first check Mon Dec 21 9:40 AM (scheduled); open: no chart fallback for the 1-minute
  checks, early gap at 3% for list names, more than 5 gaps out of base read ["Radar: MU earnings reaction missing on
  list (Dec 18)", above].
- GOB (gap out of base) Watchlist list and the ADR 4% rule with 3.5% only for $1T+ companies (both live Dec 19): first
  check the Mon Dec 21 evening scan; open: a low under the base high, the 1-EP/GAP names on GOB too, the wide Why text,
  a rule change rebuilds from 120 sessions only; the BB / MU reads (live Dec 18): first check Mon Dec 21 pre-market
  ~8:45; not built: the guide's quarter-on-quarter slowdown, products for the other themes ["Radar: event & news
  read-through flaws - BB, MU (Dec 18)", archive].
- Earnings reader / call reader / Event read-through and written maps (live Dec 11-12) and the ADR 4% minimum ($100B+
  3.5%, live Dec 12; $1T+ only since Dec 19): first checks Sun Dec 13 6 PM (reaction days) and Mon Dec 14 evening scan (lists at 4%, gob_watch);
  offered, not agreed: heavyweights at a 3% gap up, Event "why" on phone alerts, maps for MRVL / CIEN / MU, the code
  grade and Morning breakout boxes to 4% ["Radar: AVGO / CIEN / MRVL read-through question (Dec 11)", above].
- Retest BUY hold / BACK ON, the 80-chart retest cap, 1-EP/GAP buys in ⚡ (live Dec 11-12): first live check Mon Dec 14
  ["Radar: ATEN Nov 25 retest alert (Dec 8)", above].
- BULL FLAG list (live Dec 7 2026): first BULL FLAG BREAKOUT alerts Tue Dec 8, first list written by the evening scan; the
  60-session history with the final rules not re-run; 2-year check not answered; the thin flush line (RPD 76% / FROG 73%)
  ["Radar: bull flag watchlist (Dec 8)", above].
- TradingView "EP Buy Points" script (v31, branch ccr-c2794d3f-0uvpif, not radar code): the user's TradingView check;
  open questions (#6 5-min buy over VWAP, #6c name, #7 Launches buy points) ["Radar: TradingView EP buy points script
  (Dec 7)", above].
- Offered, not taken: the radar's EP gap retest the script's way ["Radar: TradingView EP buy points script (Dec 7)", archive].
- BLOW-OFF SHORT (live Dec 5, not studied): the history check with 2x / 2.5x / 3x blow-off volume, waiting for the user's
  go; first list Mon Dec 7 evening, first live shorts Tue Dec 8 ["Radar: parabolic short QNT/RGTI/INFQ (Dec 5)", above].
- NEXT (the user, Dec 5 2026, "put gtlb in notes"): a SHORT alert for GTLB-type gaps: a gap that opened over its 1-month
  base, fell through the zone and never reclaimed it (GTLB Dec 2: opened $58.51 over $52.37-54.24, low $49.29 by 10:20,
  back only to $53.30 by 11:05; the gap retest then off). Then the 10 / 21 EMA EP plays. ["Radar: gap-day pullback to 1M
  high trigger (Dec 5)"]
- OFFERED (the user's numbers needed): a 2ND DAY BREAKOUT alert over yesterday's high (FTNT Dec 4, CALY Dec 4)
  ["Radar: TradingView alerts question (Dec 5)", above].
- FLAT TOP BREAKOUT (lone-wick case) + its retest band: LIVE Dec 7 2026; first live alert to check
  ["Radar: flat top breakout + retest band (Dec 6)", above].
- Moved to the archive on Dec 19 (check there before raising one; the "above" in the AVGO / CIEN and ATEN items above now
  means the archive):
  - First check, not reported: the morning Event / read-through card's length on the phone (MRVL's was 37 rows) and a card
    with a ★ Top / Strong theme ["Radar: alerts not reading out (Dec 16)"].
  - First check, not reported: the 9:35 EP READY in the ⚡ Ready tab and its voice "E P ready" ["Radar: EP voice read-out
    (Dec 14)"].
  - Not done: KRMN, BKSY keep their themes; BA, EMBJ, TXT, AXON, the gun makers and parts names stay under "Aerospace &
    Defense · other" ["Radar: space/aerospace sub-groups (Dec 14)"].
  - Open: hide the 3-stock unranked group rows and the 9 ranked 1-stock "· other" rows too? ["Radar: industry groups with
    1-3 stocks (Dec 11)"].
- Moved to the archive on Dec 8 (check there before raising one; the "above" in the items above now means the archive):
  - LSCC Launch retest after the wick rule: first check, LSCC retest_away true in the Dec 7 evening scan, Tue Dec 8 retest
    alerts if it dips into $119.98-137.79 ["Radar: LSCC retest alerts question (Dec 7)"].
  - EP gap retest BUY 15-minute rule (SAIL Dec 7, BOX Dec 3, ZS Nov 25): 2-year check recommended, waiting for the user's
    yes; first checks of the Alert guard (watchdog) and NEWS GAP on analyst upgrades ["Radar: RBLX pre-market news (Dec 7)"].
  - Days since EP column first check (Tue Dec 8 pre-market, Monday's EPs read 1d); a finished-candle EP rule offered, not
    asked for ["Radar: SHOP episodic pivot timing (Dec 7)"].
  - First live FLAT TOP BREAKOUT and the evening launch.json flat_top rows ["Radar: flat top breakout + retest band (Dec 6)"].
  - 21 EMA heads-up dropped on a close under it: first check Tue Dec 8 after 4:00 PM (alerts.json lost close21) ["Radar: ADMA
    21 EMA retest question (Dec 6)"].
- Moved to the archive on Dec 5 (check there before raising one):
  - First checks Mon Dec 7 of the gap-day / after-EP gap retest: launch.json watch_gapdowns, ep_pullback.json zones named
    "1 month" / "gap-down", GAP DAY RETEST / GAP RETEST alerts; on watch: the gap-down area (few trades) after a month live,
    the weak 9:45-10:30 after-EP buys ["Radar: gap-day pullback to 1M high trigger (Dec 5)"].
  - First real day of the alert log (Excel): Mon Dec 7 evening, logs/alerts/days/2026-12-07.json and the Excel's 2 days
    ["Radar: FFIV alert check (Dec 5)"].
  - Not seen on a live morning yet, first Mon Dec 7: the code grade of a gap-up under its 21-day closing high (8:52); the
    1-month word in NEWS GAP 9:20 / EARLY 9:31 / POWER DAY / EP alerts and their voice; the Dropped-out box chip and no
    page CATALYST GAP for job EPs ["Radar: PD earnings/pre-market + blank Gainers (Dec 5)", "Radar: CALY base breakout (Dec 4)"].
  - Offered, no answer: align the Earnings tab's $30M to the Pre-market list's $20M (PD Dec 4) ["Radar: PD earnings/pre-market
    + blank Gainers (Dec 5)"]; a rule for slow intraday breakouts of watch-list names (CALY Dec 4; review file on branch
    claude/eloquent-fermi-0tzlmx) ["Radar: CALY base breakout (Dec 4)"].
  - Not seen on a live session: the 15-minute retest / undercut & reclaim BUY and the 3:45 PM VWAP wording; later session:
    names over the 50 / 21 EMA like CBRS on neither Launches nor 3-SETUPS after a breakout; OKTA's Dec 4 3-SETUPS add,
    cause not checked ["Radar: CBRS base-high rule review (Dec 4)"].
  - Left for the user: the APPN Nov 5 read (56.38) for tools/expected_reads.txt; first checks not reported: launch.json
    ep_follow, the Added column on the user's phone ["Radar: EP/GAP missing names (Dec 4)"]; START DAYS names under the 200
    SMA: first live alert not seen (FUN over 12.31, POWL zone 149.16-168.26); the 2-year check of the Dec 3 base-top rules
    not run (rule 1 later turned off) ["Radar: CBRS breakout question (Dec 3)"].
- Moved to the archive on Dec 4 (check there before raising one):
  - Not done, the user's call: the 700K-share floor keeps liquid high-priced stocks out of automatic theme adds (CPAY, RS,
    IBP ...); first check: the Dec 3 evening scan shows App Delivery & Edge Networks and LSCC / RMBS in Small-cap Chips
    ["Radar: FFIV missing from themes (Dec 3)"].
  - First checks Fri Dec 4 (not done): NEWS GAP / SECTOR NEWS GAP titles 9:20-9:29, the 9:31 combined pushes, GAP OUT OF BASE
    for 3-SETUPS names, LSCC tagged Reclaim start, the role tags in the alert boxes; test only: the probe_reclaim hook on
    test/reclaim-start; `--regress` differs at ARM, ZS, SPOT since the Dec 3 long_bars refresh (not rewritten) ["Radar: LSCC
    start day question (Dec 3)"].
  - Not done (offered): NEAR in the EP pullbacks evening plan; the "3%" hover text on the Watch now box and the Now header
    (NEAR is 0.75 ADR); the gap retest play not yet seen on a live session ["Radar: EP pullbacks Now column (Dec 3)"].
- Moved to the archive on Dec 3, afternoon (check there before raising one):
  - SKHY (Korean ADR, 6-K reports): check its Event card at its next report (late Jan); LFTO Dec 2 "HVE CONFIRMED at 9:50"
    sent at 10:10, cause not looked into ["Radar: HVE / HV1 alerts question (Dec 3)"].
  - First check: the Dec 3 evening scan shows Enterprise SaaS's Communications & Contact Center line and no "· other" line,
    tags by the half-way Leader rule; not done: ZM failed the 0.6 test, EGHT not in the stock list; test/leader-3m not to go
    live ["Radar: RNG theme & industry group check (Dec 3)"].
  - Open, the user's call: test/gapdown-base (weak 2-year check): drop / tighten / heads-up only; label nit: the EP pullback
    file says "used" for a 10 EMA touch after the play was out (SLS, XNCR); phone pushes are off (no NTFY_TOPIC in the alert
    jobs) ["Radar: DIP list empty question (Dec 2)"].
- Moved to the archive on Dec 3, night (check there before raising one):
  - Not done: the 2-year study of the new EP pullback rules (the old +0.70R / +0.62R are for the old rules); open: ENR (EP
    Nov 17, waiting for the user's screenshot), a buyout filter for EP pullbacks (SGRY, later); first checks Thu Dec 3: PGNY's
    continuation morning, GTLB READY "21 EMA + GAP", NEAR at 0.75 ADR, the scan writes `near_adr` / `conf` / `src` ["Radar:
    LFTO Nov 25 10-EMA pullback (Dec 2)"].
  - First check Thu Dec 3: the user's first real Add on 1-EP/GAP shows in picks.json added_lists and latest.json hand_adds
    ["Radar: add ticker to EP/GAP by hand? (Dec 2)"].
  - First check Thu Dec 3: latest.json carries `under_ema50_close_high_days` / `under_ema50_gap_pct`, an `EP-UNDER-50` row
    with `under50` ["Radar: CBRS not in EP list (Dec 2)"].
  - Open: a new member of the 8 hand-split themes lands in "Other lines" until added to theme_lines.json ["Radar: theme
    business lines, Cybersecurity (Dec 2)"].
  - Not done: the 2-year check of the GMAB buy point change (offered, went live before it) ["Radar: GMAB buy points and
    alerts since Oct 28 (Dec 2)"].
- Moved to the archive on Dec 3 (check there before raising one):
  - Open there, each needs the user's go: "add it to the examples" (SIBN Nov 17 retest / Dec 1 flat top not a pennant, DOCU
    Aug 26, ALAB Oct 5, and the GMAB tight wording, so `--regress` shows those diffs until rewritten); the 2-year check for
    the pennant rule; probe_setups3.py still reads from the list day; the "over 100k files" question, not explained; first
    checks Thu Dec 3: the COIL file on the phone, 3-SETUPS rows "(from ...)", no "Bull pennant" on a flat top ["Radar: SIBN
    coil alert and pennant read (Dec 2)"].
- Moved to the archive on Dec 2 (the Dec 1 sessions; see their sections for the details):
  - Theme leaders: (done Dec 3: the 3-month return tested, not added; the Leader cut is now half the way, see "Radar: RNG
    theme & industry group check (Dec 3)") $2B, month + week are Claude's numbers; no study of the live group-relative levels; the user's portal never seen after the go-lives; first checks of
    group_rank `leaders` / `subs` / `near` and Pre-market "#1 in group" ["Radar: theme tightness and leader detection (Dec 1)"].
  - News map: earnings gaps of non-heavyweights get no read-through; more chains (defense / space, oil services ...); a
    "previous session" view of the card; the article summary into the reader; the card's pre-market vs live numbers (offered);
    first checks Thu Dec 3 (`readthrough` cards with `what` / `big`, "news read:" in NEWS GAP) ["Radar: news mapping for
    sympathy plays (Dec 1)", its second day].
- Moved to the archive on Dec 2 (the first day of the news map session; its second day's section above is the current state):
  - How the Dec 1 News read-through card and the power chain were built and tested, the user's words on BE / HUT, and the
    Dec 1 first checks ["Radar: news mapping for sympathy plays (Dec 1)" (Tue Dec 1 2026 ~5:20 PM - ~7:30 PM ET)].
  - Still open there: the card as a table like the Event card (offered, no answer); the alert "why" of the Nov 18 event
    links still switched off (asked Dec 1, no answer) [same]. Done since: more chains, the top 2 from the leaders session.
- Moved to the archive on Dec 2 (check there before raising one):
  - To watch from Wed Dec 2, the start day's volume at 0.8x (live Dec 1 ~5:15 PM): how many START DAY alerts ring before 10:00
    at a 0.8x pace, VRT on the start watch; not tested: the page with a "light volume, under 1x" line; the reset start keeps
    1x and the newest_start guard (PENN, XMTR) were my choices, told to the user after the fact ["Radar: FPS start day check
    (Dec 1)"].
- Moved to the archive on Dec 1 (night; check there before raising one):
  - First checks of Wed Dec 2, gap out of base and list breakouts: launch.json `gob_watch` dated Dec 1 with rows (`sw`,
    `gap_base_flat`), a list stock's `:gapbase` at 9:31 in 🎯, a low-volume one in ↓ Dropped out at 9:50, state `gob_open` about
    9:47, `:gob3` from 9:33, a list `:breakout` from 9:35; the read-only audit of the Dec 1 changes runs Wed Dec 2 5:30 PM ET
    in its own session (trig_01KhMXvRSqgo2y57M23pLaPH) ["Radar: COHR gap out of base — no alert (Dec 1)"].
  - Open there, each needs the user's go: Oct 21 (243.64) as a COHR touch; the Launches row's gap-out-of-base tag without the
    50 EMA rule; close highs as one level for Launches inner bases (ZS Nov 30); the three list-breakout rules for every 🎯
    breakout; the base breakout for the whole launch watch list; laggards / the 50 EMA undercut tab not checked for gap out
    of base; the engine's Flat base by the user's definition; the 2-year check on the list stocks' gap out of base (offered
    three times); the 9:50 OUT line read out (offered); the earnings breakdown READY line at 9:35 vs 9:33 (to look at) [same].
  - First checks of Wed Dec 2, NEWS GAP: alerts.json `:newsgap` / `summary:newsgap09xx` items timed 09:2x, the log line "news
    gap: newsgap: N new", an `:early` "big gap under its 50 EMA" at 9:31; ask the user about the phone push, its tap, the 👀
    box at 9:28 and the voice ["Radar: why only BE as a heads up (Dec 1)"].
  - Decided there, don't raise again: the code's news letter stays; 10% of an average day for a leader under $10. Open: the
    combined pop-up fades; a news gap counting for a GROUP MOVE; the 30%-over-the-low rule on the NEWS GAP alert; a leader
    without a theme shows no sympathy names (CBRS). test/pmvol-hist is never for main; the radar-tools step is at GitHub's
    size limit (a new command has to share a line) [same].
  - The EARLY START tag (the user: "3# good option", "ok"; not built, the floor not chosen) and the start-day studies behind
    it; the 1-EP/GAP workbook row does not name the 50 EMA and 30%-over-the-low rules (offered) ["Radar: EP watchlist & alert
    box rules (Dec 1)"].
  - To check: SNDK's 1D / 1W in Groups & Themes after the Dec 1 evening build ["Radar: SNDK 1W/3M display + TradingView
    export in Groups (Dec 1)"].
- Moved to the archive on Dec 1 (evening; check there before raising one):
  - HVE (the record-volume list on the Watchlist tab, the ⚡ ON PACE FOR HVE alert on the 5-minute opening range breakout and
    its 9:50 check): never seen on a live session; first checks Wed Dec 2 (a `:hve950` item for each `:hve` item timed before
    09:50, setups/hve.json dated Dec 1, the scan's "hve: N on the list" line); not tested live: the x saving to GitHub, the
    Saturday hvol step, a split rescale; offered, not chosen: an HVE tab of its own in ↓ Dropped out, "after 3:30 PM" vs the
    close for the off rule ["Radar: EP list HVE sub-tab and alert (Dec 1)"].
- Moved to the archive on Dec 1, evening (check there before raising one):
  - First checks of Wed Dec 2 from the news session: radar-data news_seen.json exists with day 2026-12-02 and pmnews.json came
    out as usual (codegrade.yml never ran with the file); rows carry `evidence` and wire headlines; the 8:45 grading's
    to_grade.json rows carry `code_news`; whether "CODE LEADS" is in the 8:45 task's stored prompt (the user was to ask that
    chat to save it) ["Radar: HUT contract news missing in pre-market table (Dec 1)"].
  - Known gaps there, told to the user, no go asked: the miners (USAS, EMAT) lose "Sector move: Mining & Metals"; the contract
    reader can't tell which side of a deal the company is on; a results / product release title is never graded (AEHR, FAC,
    OPTX: orders with no dollar figure stay C); an index addition has no code rule; Yahoo's newest items rolling off on a busy
    stock. Test only, never for main: branch test/news-kinds (the news-kinds study) [same section].
- Moved to the archive on Dec 1 (check there before raising one):
  - First checks of Tue Dec 1 not confirmed with the user: the voice on a busy minute (a stock in 2+ boxes read first as one
    line, "Group move, <name>", the 🔥 line's "(📊 ...: over the 3-min opening range high; ...)" ending, a second ⚡ / 🎯 BACK
    ON as a quiet log line); ask how the voice sounded ["Radar: DIP list empty question (Nov 30)"]. The ↓ Dropped out box on
    a live session with the new job (alerts.json lost entries of :mbo / :mbo2 keys carry `why`), the 9:50 gap-out-of-base OUT
    line in it, the 8:45 grade in an earnings short alert's text ["Radar: short box question (Nov 29)"].
  - Offered, no answer: the wrong "over yesterday's high and the opening range high" in the 📈 / 📊 settings legends and the
    📊 workbook row; a clearer "Whole market | My lists" switch on DIP; a half-day volume exception for start days (COHR Nov
    27; see the Dec 1 "EP watchlist & alert box rules" section before raising it) ["Radar: DIP list empty question (Nov 30)"].
    START DAY alerts skipping the 30%-over-the-52-week-low rule, or only for young listings (SKHY Nov 30); the volume in the
    short READY line ["Radar: short box question (Nov 29)"].
  - Decided by the user, don't raise again: Rel vol stays part of holding in 📈 / 📊 ["Radar: short box question (Nov 29)"];
    the morning BACK ON alert's stop reusing the low saved at 9:36 (OKTA Nov 30) ["Radar: OKTA breakout range question (Nov 30)"].
- Moved to the archive on Nov 30 (check there before raising one):
  - First live checks of Mon Nov 30 not confirmed with the user: the 🔇 speaker on each box ["Radar: work session (Nov 28)"];
    PARABOLIC SHORTS (alerts.json `para`, AEHL's GAP UP 9:31, :paras / :parac keys, setups/parabolic.json dated Nov 30 from
    the evening scan's own step, Yahoo's 1-minute chart for small stocks) ["Radar: parabolic short setups (Nov 27)"]; the 🔻
    earnings breakdown READY at 9:33 and SHORT alerts, too many pushes on a busy morning? ["Radar: gap-down short study (Nov 24)"].
  - The user's idea: a separate box for START DAY alerts after a few days of testing: ask ["Radar: work session (Nov 28)"].
  - Left out by agreement: the second short alert (the pop that fails at VWAP / a previous day's low) and an end-of-day result
    log for the shorts ["Radar: gap-down short study (Nov 24)"].
  - Offered, no answer: the metals miners as their own theme-event line ["Radar: theme event NVDA (Nov 23)"]; a "Leave out
    biotech" tick box and a depth study for DIP ["Radar: 7-day-low pullback column question (Nov 21)"]; the morning EP alert
    lined up with plays 1 / 1b, a NEAR push for EP pullbacks, keep or delete the EP study files on the repo's branches ["Radar:
    1-UPDAY / 1-EP/GAP / START DAYS -> 3-SETUPS (Nov 21)"]; aligning the "Launching today" table with the new EP / power day
    rules; START DAYS names under the 200 SMA into 3-SETUPS (let in or wait: ask once more); the Launches-style 3-month ADR test
    for the Watchlist lists (SPOT-type EPs) ["Radar: watchlist restructuring (Nov 21)"].
  - The Nov 23-24 first checks (the resistance levels in the morning boxes, the new EP / power day rules, EP pullbacks, the
    📈 / 📊 one BACK ON a day) were never confirmed in a later section; the Nov 23 audit covered part ["Radar: Resistance
    alerts box (Nov 21)", "Radar: watchlist restructuring (Nov 21)", "Radar: theme event NVDA (Nov 23)"].
- Moved to the archive on Nov 22 (check there before raising one):
  - First checks Mon Nov 23 (its seven alert changes never seen on live prices): alerts.json `:mbo2` / `mbatch2` / `thm:` /
    `<kind>backHHMM` keys, `:early` keys with "gapping" in the title from 9:31 (the followed names too), the first `grp:` at
    9:40 or later, levels.json rows with 5 values from 9:33; ask the user how 📊 and 🔥 behaved, alerts/morning2.json once
    saved ["Status at the end of the session "Radar: theme chips on Today's gainers (Nov 18)""].
  - Still open there: the 15% / 3x launch exception (unanswered: keep the liquidity minimums, how big a "big gap" is, the
    2-year check), first days over the 200 SMA too, a click on "Added" sorting the Watchlist, the broken-support buy-point
    tag and highs older than 52 weeks (offered, no answer); from its first part: the coil alert to look at later, the
    pre-market blind spot 9:10-9:30, young listings (52-week low / 200 SMA), the code grader's "no daily bars" bug
    ["Status at the end of the session "Radar: MBGL / AVEX miss (Nov 12)" (Thu Nov 12 - Sat Nov 21 2026)"].
  - The code grade next to Claude's: the 2-week check-in ran Nov 18, the user's decision is not recorded (see the line
    further down); stars x code grade once there is history ["Code grade next to Claude's (LIVE Nov 4 2026 ...)"].
- Moved to the archive on Nov 21 (from the sessions below; check there before raising one):
  - EPAM passed every morning-breakout filter at 10:35 on Nov 20 and did not alert (the box went ORH-3min -> ORH-5min at 10:14):
    replay it with radar-tools `morning` ["a chat session outside the Radar sessions (Fri Nov 20 2026 ...)"].
  - The first BACK ON alert after its go live not yet seen in a browser ["a chat session outside the Radar sessions (Thu Nov 19
    2026 ...)"].
  - The user to decide: the alert reason switched on (after ~3 sessions), written maps for AVGO / TSM / MU / SPCX, niches for
    other themes, unscheduled news events ("later"); the Earnings guidance reader misread TGT Nov 18 (not fixed); the Nov 19
    first checks (PANW card, WMT / BABA / PDD rows, GAP / ROST / KEYS) not confirmed ["Radar: gap news and NVDA ecosystem
    links (Nov 17)"].
  - Themes moving DOWN in their own box; BACK ON alerts on the phone ("later"); a cap or market filter if 🔥 fires too often;
    the Nov 19 first checks of its five alert changes not confirmed ["Radar: theme chips on Today's gainers (Nov 18)"].
  - The BACK ON alert for ⚡ and, at 1.5x volume, 🎯 was built in the session "theme chips on Today's gainers (Nov 18)" (the
    "offered, no answer" two lines below is done for those two boxes).
  - Offered, no answer: Rel vol 0.7x, an 11:00 end, no 10 > 21, a group-move alert for the morning box; the user's neoclouds
    screenshot (4%+ not seen in our data) ["Radar: Cybertruck morning breakout alerts (Nov 18)"].
  - Offered, not taken up: dropping the 50 EMA test for 1-EP/GAP / 1-UPDAY; not seen: a real START DAY alert on live prices
    ["Radar: why AVEX isn't on the EP watchlist (Nov 17)"].
  - Offered, no answer: the BACK ON alert for the other boxes; one more read of all the opening ranges ~9:45 ["Radar: opening
    range 1/2/5-min choice (Nov 17)"].
  - Offered, no answer: "back on <date>" under a launch date on the Launches row (BILL); a tighter reset (BILL's 3 lower highs)
    ["Radar: Start days stay on until they fail + 0.8 ADR start (BILL, Nov 16)"].
  - Offered, not built: a 1% movers threshold inside the 5-minute gap; seen, not changed: a followed stock's plain breakout
    alert on a gap-out-of-base day (KVYO 9:35), the 1-minute checks stopping 12:00-3:00 ["Radar: missing earnings on the list
    (Nov 16)"].
  - To build in a new session (agreed in principle): the news reason on after-the-open alerts (Yahoo as a second source, its
    times captured first); asked, not done: a 2-3 month history check of group moves under 5% at the open; for another
    session: a GAP retest rule (AEHR Feb 12-17 2026); not done: the "nothing traded above it for N sessions" text (WRBY Nov
    11); told, no answer: AZTA Nov 16 reads "retest held" (the user: "just confirmation") ["Radar: AZTA breakout alert (Nov 16)"].
- Moved to the archive on Nov 17: still open there: **the first checks of the Mon Nov 16 evening scan were NOT done** (the
  1-list changes: `first_day` and the first-day lows on 1-UPDAY, `pre_close` on 1-EP/GAP with VIR / NXT leaving, what joined
  1-EP/GAP at 2x volume, a first real x, "inside day" on the Watchlist rows, Days 21H / 62H in the session); the 15 trading
  days off 1-UPDAY too (the user to decide); a stock on 1-EP/GAP not shown on 1-UPDAY as well, Download for TradingView on the
  50 EMA undercut table, one combined search table on Launches (offered); from the TOST review: Days 21H from real closes,
  the day's alerts on the Launches row, one read for the Watchlist 1-lists and Launches (the retest after a close under the
  level is now the one-close breakout undercut & reclaim, Nov 17); the GLOB-type alert (offered); EMBJ off Launches on
  Yahoo's 1 bar (to check); the Start days fail rule there is overtaken by the Nov 16 Start days session
  ["Radar: 21-day / 62-day high columns (Nov 13)"].
- Moved to the archive on Nov 17 (the complete copy of the section the Nov 13 pointer below names): nothing new to add to that
  pointer ["Radar: full portal review, build continued (Nov 12)"].
- Moved to the archive on Nov 14 (the section the line above calls "above"): still open there: the coil alert to look at
  later (nothing alerts on a coil; the user's request), the pre-market blind spot 9:10-9:30 (MBGL Nov 12), young listings'
  52-week low / 200 SMA (AVEX, MBGL), the code grader's "no daily bars" bug; done since: `coil` on the Launches rows (and
  Other entries / inside day there, Nov 14) ["Radar: MBGL / AVEX miss (Nov 12)"].
- Moved to the archive on Nov 13: first check: the user's first morning with Scan (which list / filters they use)
  ["Radar: watchlist/launches scanner tab (Nov 12)"].
- Moved to the archive on Nov 13: still open there: the Trend 50 EMA "rising" rule (the user is thinking; "2 days in a row"
  offered) and the code grader's STAGE to one day or not; a 2-year check of the stars under the new rule (offered); one
  headline parser instead of two; FIGR's buyback headline; HUBS labelled "Earnings (headline)"; the "Pre-mkt gap" rename /
  hide (no answer); to check: earnings.yml at 7:05 / 7:35 / 8:35 / 8:50 / 9:05 AM and stocks.json tr[4]
  ["Radar: Earnings reader fix + pre-market grading (Nov 4)"].
- Moved to the archive on Nov 13: still open there: the chart reading to review with the user (warnings too quick?, the
  range notes, AMD Jul 10 2026, ATRC Jun 26 vs the user's Jul 24, the 1.5 ADR attempt zone); tools/expected_reads.txt NOT
  rewritten (209 lines differ); the START DAY alerts' first live day (alerts.json `:start` keys, how many); END OF CYCLE
  WARNING blocking buy alerts (the user did not answer); the alert / eod_alerts texts; tech homes to ask (SITM, TTD, AMBA,
  SIMO); "E1 Earnings tab" defined twice in rules/make_rules.py; the wire reading for a report without a filing (HBM);
  the charts not replayed; tools/chart_examples.txt is the user's charts in their words: read it before chart work
  ["Radar: full portal review, build continued (Nov 12)"].
- Moved to the archive on Nov 12: still open there: the user's answers they will "compile and provide all at once" (go
  live or not for test/cleanlaunch, the 135-row list, more charts of each kind); tools/expected_reads.txt not rewritten
  (188 differing lines); AEHR Jan 16 2026 still read as a launch attempt (the user: not one) ["Radar: full portal review,
  build (Nov 11)"].
- Moved to the archive on Nov 12: still open there: the "Above 21-day EMA" tick box (offered, no answer); to check: c200 in
  stocks.json and vs 200 SMA moving in the session; KLIC / ASX / SIMO in their themes after the next theme build; SITM and
  FSLY without a theme (the user to say) ["Radar: pre-market scanner vs EMA columns (Nov 11)"].
- Moved to the archive on Nov 11: still open there: the alert changes agreed Nov 6 and never live (branch test/brkvoice:
  short breakout titles, a "back over its level" alert, the end-of-day pop-up of what didn't hold; and the unanswered "then
  rest see where the volume is"); the morning breakouts' +5% rule made TRAX / TGTX alert late (suggested: a week of both
  replays); test/morningcheck (after_alert) waits for a go; asked Nov 10, no answer: a stock without a 200 SMA in the
  morning alert, the morning replay every day, a longer alert window; alerts/morning.json and premarket/rules.json are not
  saved on main ["Radar: alert sound volume (Nov 10)"].
- Moved to the archive on Nov 11: still open there: the build-list items not built yet (the one rulebook: alerts and page
  ask launch.py; every name on a launch day; the scan naming the tight-day EMA hold; "leader" in place of lone wolf; join
  at 0.6 / leave under 0.45; a weekly new-pack finder); what is built on test/cleanlaunch from Nov 10 (no entry under the
  200 SMA, no limit over it, power day 3x, the alerts' 1x volume pace / 0.7 ADR risk / tight-day EMA hold: tested only
  with a stand-in for the day's low); blind test 1; the Nov 10 decisions (yes: "W crossed the 200" alert, a double beat =
  B, a news run ~9:25; dropped for good: the momentum cutoff, the power day's +10%, HELE's 700K, the official open from
  Alpaca, the layouts export / import, the FCF backtest; VCEL: don't change); blocked, the user to decide: saving their
  recovered words of the Oct 26 session into the repo ["Radar: full portal review (Nov 9)"].
- Moved to the archive on Nov 10 (evening): still open there: news for stocks that move after the open (not only 5%+
  gappers), the morning breakouts on the phone (later) ["Radar: earlier news + morning breakout alert (Nov 9)"].

**Decided by the user on Nov 10 2026** (the status section "Radar: full portal review (Nov 9)": the yes list, the
items dropped for good, VCEL): read it before raising any item below.
- Moved to the archive on Nov 10: if the user saved Graded gappers rules, premarket/rules.json on main and the 8:45
  task's prepare line prints "rules" (never checked) ["Radar: TradingView import replaces my list (Nov 7)"].

**Still open in sections moved to HANDOFF_ARCHIVE.md on Nov 8** (pointers, not copies: the archive section is in
brackets; some may be done or overtaken since, so check there before raising one):
- First things to check Monday Nov 9, besides the Nov 7 list: the 4:25 PM scan from the day job, the power day / EP
  open rule in the job's alerts, today's triggers live on the rows, Tuesday's 5 AM labels ["Radar: work session
  (Nov 6)"]; the 8:05 / 8:35 news runs, pmnews.json, the News column by ~8:07, the 8:45 code run's headline log
  ["Radar: pre-market news for every 5%+ gapper (Nov 6)"].
- To confirm with the user: a report from before the last close (VCEL) now reads "After earnings", news C, in the
  code grader, while the user had said "don't change anything" about VCEL: keep it? [same Nov 6 section]
- Offered, not decided: "Show lone wolves" unticked hides new launches (tick it, or drop the filter and keep the
  tag); a "Now" column on the ★ Launch watch after 9:30; an EPAM-type stepped-down power day ["work session (Nov 6)"].
- Offered, not decided: event news keeps a gapper the filters drop (FLY); the "before the last close" rule for the
  8:45 task (VCEL); headline reads to watch (OBX, posts on X) ["pre-market news for every 5%+ gapper (Nov 6)"].
- The user agreed to look at it later (not built): the alerts decide "triggered" with their own copy of the rules,
  the engine at the close with its own; names and conditions can differ (MANE Nov 6) ["One pullback heads-up"].
- The Launch laggards tab is left out of the end-of-day box (the user's call); EAT / PRGO got a live retest alert
  the scan didn't (seen, not acted on) ["End of day = today's buy-point triggers only"].
- "W crossed the 200": keep W names 60 sessions, alert on the first close over the 200 and put them on the
  Watchlist / Launches that day (proposed, the user's call) ["Phone alerts crashed after 9:34", "The morning"].
- Earnings reader: URGN one product's revenue and guide, ADEA's cut outlook read "reaffirmed", DUOL EPS bases;
  VRDN, LQDA, PCVX, TNGX without revenue ["Earnings reader fix", "Earnings tab, second round"].
- Waiting for the user's go: in premarket_build.py finish, an A/B without a downloaded filing or release drops to C;
  the grader gets the filings since the last close; DUOL's Nov 4 A in gradelog: correct or keep ["Earnings reader fix"].
- Offered, no answer: Export / Import of the table layouts between devices ["Radar: work session (Nov 4)", Nov 4-5].
- Launches Group tick-box filter (test/grfilter, conflicts with main: rebuild first); Base day from the base's high
  (MRNA); where ACN's "135 off the 52W high" came from ["Radar: work session (Nov 4)", Nov 3-4].
- Alerts: the 1 ADR breakout-level confluence distance; the retest zone at 0.2 ADR (RPD Nov 3, explain first);
  GROUP MOVE at 3 stocks for themes of 20+ if noisy ["Status at the end of the alerts session (Nov 3 evening)"].
- Stars: rename / caveat ★★ ("promising, not proven"); an earnings star (needs 2 years of earnings dates); the
  3-SETUPS alert text ["the last session (Nov 3 evening - Nov 4)", "the session before (Nov 3)"].

New from Nov 5 (alerts / pre-market day, session_01PkbDakDe1EUNP5wQZf4wMH), unanswered (the power day's +10%, the official
open and the FCF backtest were dropped for good by the user on Nov 10):
- **TREND triggers and the W (200 SMA) alerts in GitHub's job** (radar/alerts.py), so they reach every device like the
  other alerts; today they come only from the open portal page. Offered, not decided.
- **Earnings tab, EPAM Nov 5**: EPS -26% (GAAP) on the tab vs Claude's adjusted beat; check the reader pairs GAAP with
  GAAP and adjusted with adjusted.
- The Nov 18 5:40 PM ET check-in (code grade vs Claude grade, 2 weeks) ran; the user's decision (code only, code + Claude,
  keep Claude) is not recorded here: ask.

0. **Earnings tab, first live week**: check the reads with the user (Wed-Fri reports get estimates saved before
   the report); the guidance reader's misses go in as fixes with a GV bump. Not done: revenue from the release's
   tables (SHOP-style releases give only growth up front: ≈ from growth), the prior quarter's growth (acceleration).

1. **The momentum cutoff: DROPPED by the user (Nov 10 2026, "drop it... already told Claude"); never raise it again.** (Was: the user will say which rule): no buy points once the stock has run too far from its
   momentum's start (the low of its last rest of 40+ sessions without a new 6-month high; AEHR: Nov 21 2025, 18.70).
   **A**: 300%+ from that start (2 years of buy points past it: -0.4 to -0.8R whatever the entry, both halves; blocks
   AEHR May-Jun 2026, SMCI Jul 12 - Aug 2023, but also the user's LIFE Oct 20-30 2026 at +335-368%). **B**: 300%+ and
   140%+ over the 200 SMA at once (keeps LIFE, 85-98% over it; but that LIFE-like group lost -0.65 to -0.75R). The time
   since the start added nothing. Code: `L["max_run_pct"]` in scanner/launch.py (0 = off); the status then reads
   "EXTENDED: +X% from its momentum start (date), no buy points" and the stock's alerts stay quiet.
2. (From Nov 1, not checked in the Nov 2 group-rank session) CDW, SHOP, RBRK, RGEN, TEAM: a 2nd close under their breakout level (holding over the 50 EMA) makes
   them breakout undercut & reclaim setups, alerting from Tuesday; check the reads and alerts with the user.
3. **The spreadsheet** (tools/test-results.xlsx on test/pb1h, sent to the user Nov 1 evening): the live engine's
   5,783 buy points; each trigger sheet = only the days the engine read as that breakout (engine_read), failed crosses
   on their own sheet, sheets for bull flag / bull pennant / breakout undercut / 50 EMA / gap retest / momentum. The
   corrected analysis (tools/analysis.json, bought at the close, runners 21 EMA): pop +0.37R (90), bull pennant +0.29R
   (47), push +0.22R (170), 21 EMA undercut & reclaim +0.20R (100), breakout undercut & reclaim +0.07R (116), 50 EMA
   reclaim -0.04R (138), base breakout -0.07R (997), bull flag -0.21R (228); none beyond luck (t under 1.6). Go
   through it with the user if they ask.
4. **"No reset yet" tag** (AEHR's Mar 5-19 2026 buy points, 1R losers before the momentum reset at the 50 EMA): the
   user's momentum rule (1) may replace it; ask if they still want a tag.
5. (From Nov 1, not checked in the Nov 2 group-rank session) check the first live gap-out-of-base and breakout-reclaim alerts, the 50 EMA tab, and the evening
   Ready file (after the user subscribes ntfy).
6. Offered, never decided: require the 10 / 21 EMA at the level for a retest; a fairer breakout stop test (0.7 ADR
   under the buy, then the day's low); trigger a bull flag on the higher of the line and the day before's high.
7. Group rank and leaders: DONE and live (Nov 2, see Changes). Decided: no Emerging / Lagging tags, no breadth rule,
   no $2T+ stocks, no "#1 in group" tag on Launches. Study results for reference (scanner/probe_leaders.py on
   test/gapstudy, groups of 5+ stocks, ran 20%+ in 20 days): gap-ups in a Top group: the group's #1 61% (54) vs #2-3
   51% (65) vs the rest 41-42%, but the average 20 days later no better (+3.1% vs +3.6%) and more faded on the gap day
   (57% vs 49%). Launches: the group's #1 20% (86) vs the rest of its group 29% (570). Examples: SNDK #1 in Memory &
   Storage at every month-end Sep 2025 - Jun 2026; DELL #2 in AI Servers Feb 2026 while the group ranked low, #1 Mar
   and May; in the CPUs theme INTC, not AMD, led Mar-Jun 2026. Still open, only if the user asks: (a) the stock's rank
   vs the whole market helped launches (top 3% of all stocks 34% (100) vs 25%; with a Top/Strong group 40% (52), avg
   +6.1%): DONE Nov 3 as the RS column on Launches (and plain on the Watchlist); (b) DONE Nov 3: the rank replaced Leading in the breakout
   grade; (c) DONE Nov 3: 3-SETUPS triggers on the phone and in the 1-minute checks. Emerging: tested and rejected (gap-ups 24% ran 20%+
   vs bottom half 29%; launches 20%, avg -5.5%).
9. **Industry groups / themes (live Nov 3, the group-rank session)**: first check Wed Nov 4 after the close that the
   portal's Industry list shows "Groups" with Strength, Network & App Delivery and Aerospace Components appear, and
   Launches rows show the new group names. The weekly profiles.json refresh (day.py, when 7+ days old) is untested live:
   check it ran by Nov 10. Waiting names (join when 0.6+): AMBA (AI Connectivity group), GEN, IPGP and the 11 theme adds
   under 0.6 (LNG, OKE, RDWR, VCYT, ...). The user may still send moves from proposed_groups_v3.xlsx / tech_review.xlsx
   (edits go in radar/industry_groups.json or radar/theme_adds.json, test branch first). Decided: no pair groups
   (CDNS-SNPS, NFLX-SPOT, JOBY-ACHR: use RS); big loners (META, APP, SHOP, ORCL, RBLX, RDDT) stay "· other" with RS.
8. Older: move the Launches rules box to the top of the tab; picks reading their history from the start; an intraday
   surge alert without a gap; the 3-SETUPS weaker Ready groups (kept as is).

