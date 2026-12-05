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

## Status at the end of the session "Radar: gap-day pullback to 1M high trigger (Dec 5)" (Sat Dec 5 2026; session_01PkbDajKnKHTYa7mKH6c63B)

- **LIVE (the user's "go live", Sat Dec 5 2026; main 76c8ca2, from test/gapday-retest): the gap-day retest (new) and the
  after-EP gap retest (changed) share one rule set** (radar/epp.py base_zone / touch_line / check_zone5; radar/alerts.py
  find_gapday, eppgr_items; scanner/launch.py write_ep_pullback row pgr and launch.json watch_gapdowns).
  - Zone = the 1-month base (highest close - highest high of the 21 sessions before) when the open cleared its high; else the
    highest unfilled gap-down area of those 21 sessions under the open (the gap-down day's open or close, the higher, up to
    the day before's low: PD Dec 4 $15.52-15.72, ZS Nov 23 $216.62-220.07); else no play. The user: "lowest is 1 month
    base; anything lower than that has to have this kind of setup: clear gap zone as in PD/ZS". The plain 10-day zone is gone.
  - Touch = a low within 0.25 ADR, at most 1%, over the zone's top (ZS: 6% ADR made it 1.5%); the 9:30 candle only after its
    high. BUY = the first 5-minute candle closing above the previous candle's high, the last touch candle's high and the
    zone's top. Gap day: by 11:15 (ZS Nov 23 "11:15 is the buy time": 11:10 candle $221.21), stop the day's low, off under
    yesterday's close, the title says UNDER VWAP when under it. After the EP: any time, 5 minutes (the user chose 5 over
    15), the next-morning 9:30 continuation, off on a close under the zone / an open under it / used / 30 sessions.
  - Titles name the zone: "· 1 MONTH" or "· gap-down zone" ("so i know its more important"). READY and BUY only, no
    trade-management text. One alert when a base-breakout retest BUY on the same level came first that day (same_retest).
  - 2-year check (scanner/probe_gapretest6.py, radar-data probe_gapretest6.json; 1/3 at 3R, breakeven, rest under the 21
    EMA): after the EP 401 buys +0.53R a trade, +212R (old 10-day zone 464, +0.33R, +154R; 15-minute with the new zone
    +0.06R); gap day 183 buys +0.77R (old 209, +0.76R; over VWAP +1.14R, under -0.02R). Tried and dropped: skipping a BUY
    within 0.3 ADR of the day's high (+0.22R vs +0.33R). Rules workbook rows and the EP pullbacks legend updated.
  - The portal reads them aloud (the user's words): the EP day "E P retest buy, 1 month, Z S, volume 3.1 times" (no VWAP
    words: "ep days busy days"; before this it fell back to "Episodic pivot"), after it "E P pullback retest buy, 1 month,
    Z S" (no volume); READY says "ready", a gap-down zone "gap-down". After going live the close scan (scanner.yml) was
    re-run by hand for Dec 4 so setups/ep_pullback.json has the new zones (44 "1 month", 7 gap-down: IONQ Nov 13 waiting,
    touched Dec 4; ZS / BOX used; GTLB / PD out: the EP day closed under the zone top).
  - The read-out went live later the same day (the user's "go live"; main dee8c9a). Main commits: 76c8ca2 (the rules),
    dee8c9a (the read-out). Test only: nothing left on test/gapday-retest (all merged). Study tools (nothing live reads
    them): scanner/probe_gapretest5.py / probe_gapretest6.py (radar/study.sh "raw gapretest5" / "raw gapretest6"), and
    radar/probe_minbars.py: radar-tools.yml "bars DATE SYM ..." (its own step; the run block is at GitHub's limit) puts a
    past day's 1-minute bars in radar-data probe_bars.json for replays.
  - Answered, no change: PD Dec 4 (the user's "2nd level base", Nov 17): counting Nov 17 doesn't move the zone top; under
    the new rule PD's zone is the Nov 20 gap-down $15.52-15.72 and it never touched (low $15.90, touch line $15.89). BOX
    Dec 3: the buy clears the LAST touch candle's high (11:05 $48.17 under the first touch candle's $48.18): the code is
    right. A 1- or 2-minute buy trigger on the gap day: a few cents on the examples, the user "a- we keep 5min".
  - FIRST CHECKS Mon Dec 7: launch.json has watch_gapdowns; setups/ep_pullback.json pgr zones named "1 month" or "Nov 5
    gap-down"; any GAP DAY RETEST / GAP RETEST alert reads as agreed.
- **New open items (the user's order):** 1) a short alert for GTLB-type gaps (opened over the 1-month base, fell through it
  and never reclaimed: GTLB Dec 2 $58.51 open, zone $52.37-54.24, low $49.29); 2) the 10 EMA / 21 EMA EP plays (the
  archived session's proposals: 10 EMA 5-minute with VWAP, 21 EMA add VWAP). On watch: the gap-down area is few trades (24
  gap day, 32 after the EP: +0.14R) - review after a month live; 5-minute after-EP buys 9:45-10:30 were the weakest slice
  (ZS Nov 25 9:50 $223.53 stopped), needs a better idea than the dropped skip. Parked: zone = "the base the gap cleared"
  beyond 21 sessions (PD's 2nd-level base).

## Status of the session "Radar: FFIV alert check (Dec 5)" (Sat Dec 5 2026; session_01PkbDam8SzPBkCEqJ9bSaSb)

- **Answered, no change**: FFIV Dec 4: no alert (not in the 187 of the day log); its buy point was the base top $483.30
  (Oct 12), Dec 4 high $397.93 under Dec 3's $399.48. FFIV Dec 3 (EP day: gap +7.3%, +18.1%, 3.5x, opened $356.01 over its
  21-day closing high $333.29): by the rules the job's EPISODIC PIVOT fires once over the 50 EMA $364.70 (not a power day:
  gap under 8%, 3.5x under 4x), but not confirmable: Dec 3's day log was overwritten. Dec 4 was no retest: low $366.42,
  retest zone $312.87-$338.34. The user wants short direct answers to exactly what was asked (no extra offers).
- **LIVE (the user's "go live", Sat Dec 5 2026; main 3bf9f8f, merge of test/alert-log): the alert log, every day's alerts
  in one Excel file.** The user: "in 5 days i want to be able to see every alerts, type in excel ... not only that day";
  "would it be in portal, i just click opens excel". New job .github/workflows/alertlog.yml (8:30 / 9:30 PM ET Mon-Fri and
  6:00 AM ET as a backup; workflow_dispatch) runs radar/alert_log.sh -> radar/alert_log.py: copies radar-data alerts.json
  to logs/alerts/days/YYYY-MM-DD.json on main (its own date; a copy with fewer items never replaces a saved one) and
  rebuilds logs/alerts/alerts_log.xlsx from every saved day (All alerts: date, time, symbol, type from alerts.py
  KIND_WORDS + MORE_WORDS, heads-up / trigger, BACK ON, the price in the text, title, full text, chart link; Count by
  type; Notes). Not in it: the page's own alerts, eod_alerts.py's evening heads-ups, the summary batch lines. Seeded with
  Fri Dec 4 (185 alerts). Alerts tab: button "📥 Alert log (Excel)" (raw.githubusercontent main link, served as a
  download). radar-tools.yml is unchanged: its run block is at GitHub's 21,000-character expression limit (one more line
  fails to parse), so new tool commands need a script file. Tested: the job on the test branch built the file; Playwright
  on the page; on main the job ran (no change, Dec 4 saved) and the link downloads. Rules workbook row "Alert log". FIRST
  REAL DAY: Mon Dec 7 evening (check logs/alerts/days/2026-12-07.json and the Excel's 2 days).

## Status of the session "Radar: PD earnings/pre-market + blank Gainers (Dec 5)" (Sat Dec 5 2026; session_01PkbDaiwkjphQ2Kbz3th1ZR)

- **Answered, no change**: PD Dec 4 was on the Pre-market list (8:55, Claude B); not on the Earnings tab because its
  20-day $ volume was $21-23M (Earnings tab rule $30M+; the Pre-market list's is $20M: offered to align, no answer);
  the job's POWER DAY fired 9:53 $17.26 (the user: "good that it sent alert"). Gainers & losers blank after the close
  with "Above PDH: Yes": after the close stocks.json high_1d is the last session's own high, so close > it never passes;
  fix offered, the user: "no need ... it shows now" (no change). ACM never on 1-EP/GAP: its EP day Nov 17 2026 (gap +9.7%,
  +11.1%, ~2.9x) had ADR 3.31% (20 days incl. the day), under the 3.5% standard rule; every other test passed.
- **LIVE (the user's "go live", Sat Dec 5 2026; main 8afb350, merge of test/grade-under-hi21): a gap-up under its
  21-day closing high still gets its code grade, stated** (the user: "we still have to grade it, under its 21-day closing
  high, but it could stated it so i know"). radar/codegrade.py: only when that is the one failed test (it is the last
  one): the news grade straight (event "trend", or "laggard" -> W under the 200; no ⤴ reversal A+), the usual 5-8% gap /
  extended rules; row field `under_hi21`, flag "under the 21-day closing high $x (graded, no alert)"; it stays
  eligible false, so no grade alert (Claude's A/B okCode and the page's Code grade pop-up skip it). Pre-market tab Code
  column: "under 21-day high $17.00" in place of "not eligible"; newsgap's text "code grade B (news B), under 21-day
  high". Replayed from PD's stored Dec 4 numbers: "—" -> B; Playwright on the merged page: PD row "B · under 21-day high
  $17.00", no page errors. The other Dec 4 case: CGAU (news C) -> C. Not replayed live (SEC / Yahoo blocked here);
  replay.py --regress not run (no numba here; no scanner code touched). Rules workbook row "Code grade". NOT SEEN ON A
  LIVE MORNING (first: Mon Dec 7 8:52).

## Status of the session "Radar: CALY base breakout (Dec 4)" (Fri Dec 4 2026 ~6:40 PM ET - Sat Dec 5; session_01PkbDajQtPxMABUE9YSiE9n)

- **Answered, no change**: CALY Dec 4 (+5.4% to $18.22 on 2.1x, over its 1m/3m top $17.78) had no alert: last night it
  was only on the Launches watch list (no Launches / 3-SETUPS / list row, so no base-breakout or list-breakout alert); the
  watch list's launch alert needs a gap up and grade A (it opened -0.5%, crossed $17.78 at ~1:30 PM at +3%, +5% only in
  the last 5 minutes). The evening scan put it on Launches (Launch day, cleared its 3-month base, C). Offered, no answer:
  a rule for slow intraday breakouts of watch-list names (explain first).
- **Review file (not code)**: review/alerts_2026-12-04.xlsx (+ the raw day log) on branch claude/eloquent-fermi-0tzlmx:
  the 187 alerts of Dec 4 with what each stock did after (1-minute Yahoo bars). The day log (radar-data alerts.json) is
  overwritten on the next trading day's first alerts run; the portal shows only today's. A nightly file was offered, no answer.
- **LIVE (the user's "go live", Sat Dec 5 2026; main c882fc1, merge of test/dropped-ep): docs/index.html only.**
  1. **↓ Dropped out: the chip names the box the alert fell out of** (⚡ EP, 🚀 Launch, 🎯 Pattern, ↩️ Pullback, 🔻 Short,
     📈 Morning ...; was the tab, "Launches"). The user: "if pd was alerted inside ep box, if it drops it has to show from
     which box its dropped from".
  2. **The page sends no CATALYST GAP / A launch of its own for a stock that meets the job's power day / EP rules or had
     that alert today** (jobEp; the log also hides such lines). PD Dec 4: opened $16.82 under its 21-day closing high
     $17.00, so the page's old rule (gapOk: open over it) missed the power day and sent CATALYST GAP + A launch at 9:36
     (and would again at 3:46 PM, $15.59); the job sent POWER DAY (out 9:53 $17.26); both dropped out. Replayed with
     Playwright on the merged page: Dropped out has one PD line "⚡ EP · PD POWER DAY · out 9:53 AM at $17.26"; the page's
     own alerts for PD: none (basebreak only, shown only after a catalyst alert). The page's own power / EP test (gapOk,
     EPIV 3x / 6%) is unchanged. Rules workbook rows: Catalyst gap, Alert boxes. NOT SEEN ON A LIVE SESSION.
- **LIVE (the user's "go live...", Sat Dec 5 2026; main 26377d7, merge of test/month-high; picks.yml rebuilt): the 1-month
  word in the NEWS GAP (9:20), EARLY power-day / EP gap (9:31) and POWER DAY / EPISODIC PIVOT alerts and their BACK ON, and
  their voice.** The user: "priority is at 920 or 931 to know if stocks opening above 1 month high"; "yes 1 month high!!!"
  (PD Dec 4: highest close $17.00 and highest point $17.40, both Nov 4; the code's 20-session high $17.09 left Nov 4 out);
  "we are only doing these dont touch anything else". Both levels over the last 21 sessions: scanner/launch.py writes
  launch.json `watch_high_21d` next to `watch_close_high_21d` (a launch.json without it: max(20-session high, close high)).
  Title tag (radar/alerts.py m1_tag): ABOVE 1M HIGH / ABOVE 1M CLOSE / BELOW 1M on the pre-market price (newsgap.py, the
  batch title "NEWS GAPS (2): PD BELOW 1M, S ABOVE 1M HIGH"), the opening price (EARLY: "OPENED ..."), the alert's price;
  the text adds "1 month (21 sessions): closing high $x, high $y". Voice (docs/index.html m1Say, epMoreSay), short for the
  busy 9:31 / 9:35 ("we trying make voice shorter", "volume is for 935"): "News gap, S, up 9.5 percent, above 1 month
  high"; "Power gap, S, above 1 month high" (9:31, no volume); from 9:35 ("after 935 voice can says ... rs, and
  leader/laggard and top theme or whatever the theme ranking"): "Power day, S, above 1 month high, volume 16 times, R S 96,
  laggard, top theme Cybersecurity, number 1" (theme_tag: the stock's top leader / leader / follower / laggard tag in the
  group its alert names, from the group rank rows). The page's own POWER DAY / EP lines carry the same tag and theme text.
  Replayed (Dec 3 evening launch.json + 21-session highs from Yahoo): PD 9:20 / 9:31 BELOW 1M, 9:36 $17.41 ABOVE 1M HIGH
  (1 cent), 9:53 $17.26 ABOVE 1M CLOSE; S ABOVE 1M HIGH all day, "laggard". launchdry on the branch: watch_high_21d for
  all 989 names (Dec 4 close: PD 16.23 / 17.49, S 31.89 / 32.30). Other alerts' text and voice unchanged (KD breakout
  checked); the 20-session 1-month high of the other rules unchanged. Rules workbook row "1-month word". NOT SEEN ON A
  LIVE SESSION: first real check Mon Dec 7 9:20 / 9:31.

## Status of the session "Radar: CBRS base-high rule review (Dec 4)" (Fri Dec 4 2026 ~8 AM ET - ; session_01PkbDajidjj5PYMVJw1NFWS)

- **LIVE (the user's "rule1 go live", Fri Dec 4 2026 ~8:40 AM ET; main ea12c14, merge of test/attempt-top-off; picks.yml
  re-run by hand 8:44): rule 1 of Dec 3 OFF (L attempt_top 0): a try that stays inside keeps the base top.** Rule 2 (the
  half-ADR test only under a NEAR higher high, inner_far 25) stays. The user: "cbrs december 1st shouldnt have raised base
  high ... the day before yesterday would have been breakout"; ANF Nov 24 "shouldnt have raised highest point of base,
  following days were breakouts, and coming back to 172 again would be the retest"; "if smth pokes above highest high we
  need give 2 or 3 days see the action". The old wait is back: a close over the old top in the next 3 sessions is the
  breakout over the OLD top, its retest level stays that top; only without a breakout the poke's high becomes the base high
  (5 sessions old + a 1.25 ADR pullback: APPN Nov 5 2026 56.38). Replayed on real bars (CBRS, NEO added to radar-data
  long_bars.json, all 35 old symbols kept, refreshed to Dec 3): ANF Nov 25 breakout over 172.00, retest 171.09-172.00 (zone
  155.96-173.61; was 178.38); CBRS Dec 2 base breakout over 120.44 (0.91x), next base high 222.50 (Sep 8); NEO Dec 2 base
  breakout over 17.67, next buy point 20.15. `--regress`: 13 differences (the 13 old tight-days ones; APPN Nov 5 back to
  expected_reads). Launches 195 rows, none added / removed: NEO buy 18.29 -> 20.15 + retest 17.67; retest levels ANF wick
  178.38 -> 172.00, TRAX 43.37 -> 38.17, VVV 36.84 -> 36.60, XMTR 111.29 -> 111.07; ACHC leg 0 -> 1. **3-SETUPS keeps last
  night's rows today** (CBRS Ready 128.17, NEO Ready 18.29); tonight's scan drops CBRS and NEO (dry run: their next base highs
  are far; CBRS is on no other alert list: no 200 SMA, not on Launches) and adds OKTA (Ready 235.00, cause not checked).
  No 2-year check (the rule before Dec 3 is back). Legend (Launches "Base high") and rules workbook row updated.
- **Agreed, no change**: CBRS Dec 3 (low 120.55 at 120.44 the day after the breakout) is no retest: "it has to go up in
  order to count as retest later, i was wrong". CBRS goes quiet until it builds a new base ("if it doesnt then its what it is").
- **LIVE (the user's "go live", Fri Dec 4 2026 ~10 AM ET; main 3865a14, merge of test/retest-15m): the 15-minute BUY of a
  breakout's retest and of the breakout undercut & reclaim** (the user: "15 mins buy i agree", "has to be above vwap as well,
  if not then 345 regular backup end of day one"). radar/epp.py check_level15 + radar/alerts.py find_retest15, like the EP
  21 EMA play: after the low touched the retest zone (as the pullback's new low; a low under the zone first = off today) or,
  for the reclaim, traded under the level, the first 15-minute candle that closes above the previous candle's high, the last
  touch candle's close, the level (bodies' top) and VWAP; not the 3:45 candle; stop the low since the touch. Same keys as the
  3:45 PM alerts (:retest, :reclaimbo2): one buy a day, the 3:45 PM one is the backup. Charts read for names within 3% over
  the zone top (the 1-minute check: only names that touched). Replayed on stored 1-minute bars: AZTA Nov 12 10:45 $46.18
  (stop 43.82 hit, closed 43.86), Nov 13 12:30 $43.81, Nov 16 10:00 $45.36, SPOT Oct 29 10:00 $554.29, NTSK Oct 20 10:15
  $19.46, DOCU Oct 7 12:00 $68.74, DOCU Oct 6 10:45 $70.08 (stop hit, no retest that evening); CAI Oct 6-8, ZS Oct 16
  touched, no buy. Undercut & reclaim version not replayed (no such day in the data). Legend, rules workbook, alerts.py doc.
  **NOT SEEN ON A LIVE SESSION.**
- **Zone and ADR rules: no change** (the user: "band is my only point ... rest you keep the way it is"). The retest level is
  the band (highest close -> highest wick); the zone 1.5 ADR under it to a quarter ADR over; breakout failed = a close 1 ADR
  under the level.
- **The VWAP study (for the 3:45 PM backup)**: 14 "retest held" days Sep 28 - Nov 20 with stored 1-minute bars (launches
  rebuilt from radar-study bars_6y, a.candidate days since Jul 1): closed over VWAP 8 (next day 5 up / 3 down), under 6
  (1 up / 5 down: FSLY Oct 6 & 13, VSH, WOLF, MSTR; LSCC Oct 8 up). At 3:45 PM under VWAP 7 (2 up / 5 down). Proposed: the
  3:45 PM backup also over VWAP.
- **LIVE (the user's "agree with your proposal 1 and 2. go live", Fri Dec 4 2026 ~10:30 AM ET; main 8529103, merge of
  test/retest-345-vwap): the 3:45 PM retest / breakout undercut & reclaim alert says VWAP** (the user: "i still want 345 pm
  alert even its below vwap but it can stated that"): always sent; over VWAP "· over VWAP $x" (high priority as before);
  under VWAP the title "· UNDER VWAP (weaker)", normal priority (quieter). The evening "retest held" has no VWAP rule (the
  user: "keep end of day / after the market close without vwap"). radar/alerts.py main's check on today's 1-minute chart.
  On the 5 study days with no 15-minute buy: TEVA Sep 28 over (next day up), FSLY Oct 6, LSCC Oct 8, VSH, WOLF under (3 of
  4 lower). NOT SEEN ON A LIVE SESSION.
- **Later session (the user)**: names over the 50 / 21 EMA like CBRS on neither Launches nor 3-SETUPS after a breakout.

## Status of the session "Radar: FFIV missing from themes (Dec 3)", day 2 (Fri Dec 4 2026, from ~8 AM ET; session_01PkbDamdzF1AC1bvnjAvu4s; day 1 is in the archive)

- **LIVE (the user's "go live others you mentioned", Fri Dec 4 2026 ~8:25 AM ET; main f567632, branch test/theme-map2):
  theme review against outside sources** (thematic ETFs, theme screeners; tested on our data, 120 sessions to Dec 1):
  Neoclouds & AI Hosting lines by hand (Neoclouds CRWV NBIS SHAZ; Miners turned AI hosts IREN CIFR WULF HUT CORZ APLD
  CLSK MARA RIOT BTDR GLXY KEEL); new theme Aluminum (AA CENX CSTM KALU; AA out of Copper & Base Metals); new theme
  Government IT & Defense Services (LDOS BAH CACI SAIC KBR PSN); BWXT hand add from Nuclear & Uranium (0.49) to Power &
  Grid Contractors (0.66). Dry run: exactly these 11 stocks changed. The radar-day `daily` dispatch is queued behind the
  day job: it takes effect with the Dec 4 after-close refresh. Not themes (no tight pack): US humanoid names, megacap
  tech, ad tech, video games, energy storage, sports betting.
- **Network**: the user approved a new environment "radar-close-snapshots" (Dec 4) allowing finviz.com,
  stockanalysis.com, sec.gov, ETF issuer sites, Yahoo and the portal page: start Radar sessions with it selected.
  Finviz's 40 themes / 268 sub-themes and 106 thematic ETFs' holdings were tested on our data: they match our themes
  almost everywhere. The gaps left are names under the 700K-share floor (25 of 33 ETF-pack names with no theme: MHO SSD
  SKY IBP CVCO EXP CSL, regional banks CATY WTFC NIC BANF CUBI ABCB WSFS AX, TDW WHD, CPAY WEX, RBC AIT ENS, CACI RS MSCI).
- **LIVE (the user's "go live", Fri Dec 4 2026 evening; main 3f6195f, branch test/theme-map3; in the Dec 4 after-close data)**: new theme Data &
  Ratings Providers (EFX TRU VRSK RELX TRI MCO SPGI MSCI; the auto group "Info Services & Staffing" had no staffing stock),
  the auto label renamed Staffing & HR Services; hand adds ALGT Airlines, ACI Retail, RHP Hotel REITs, TRMB Enterprise
  SaaS; EFX VRSK TRI RELX into the Financial Data & Stock Exchanges industry group (the first dry run let CPRT / LZ into
  the theme through the Specialty Business Services line and the Waste Management auto group fell apart). ACI stayed out of Retail (under 0.6).
- **LIVE (the user's "go live", Sat Dec 5 2026; main 40f44bf, branch test/theme-lines)**: (a) themes / groups only: a stock at $50M+ a day counts with 500K+ shares (20-day averages; the user: "they wont be leader anyways"); launches, Watchlist, alerts, group ranks and leader tags keep 700K; (b) NOW out of AI Software & Data (stays in Enterprise SaaS); (c) lines by hand for Analog & Auto Semis, AI Software & Data, Small-cap Chips & Chip IP, Nuclear & Uranium, Defense Tech & Drones. Deepvue (themes in the paid app, login) and Zacks (bot block) can't be read automatically. Dry run: 28 names joined themes through (a) (new automatic theme Gas Utilities ATO NI SR OGS SWX; Packaging AVY CCK ATR; P&C Insurance WTW CINF AXS; Regional Banks BPOP SSB UMBF; Homebuilders SKY AWI POOL; Data Center Power AEIS ENS; AMP CM ESS ARW IDA CWST CHH LEA BFH); UPWK fell out of the Online Marketplaces industry group (borderline, 0.59; groups don't read the floor, a newer data snapshot).

## Status at the end of the session "Radar: EP/GAP missing names (Dec 4)" (Fri Dec 4 2026 ~7 AM - ~9 AM ET; session_01PkbDakSWQATjVmPPioCX4K)

- **LIVE (the user's "go live", Fri Dec 4 2026 morning; main c854d4c, branch test/wl-added-sort): the Added column sorts on
  tap** on 1-EP/GAP and 1-UPDAY (the user: "change added column in a way it acts as other columns so i can sort it by
  clicking it"): the second column's header is a sort button (first tap newest first, second oldest); the day filter stays
  in the Added picker above the table; 3-SETUPS / 2-POOL keep their Section dropdown header. Portal only.
- Answered: QNT, LSCC, LFTO were on 1-EP/GAP on the Dec 3 scan (60 names; a fresh phone browser shows 60 of 60): the
  user's phone showed 5 (a filter saved in that browser); SN is not (Dec 2 +6.5% on 1.2x, traded under the prior close).
- **LIVE (the user's "go live", Fri Dec 4 2026 morning; main 2ed72b5, merge of test/ep-follow): the EP/GAP follow**
  (the user: "go do it ... whatever the buy is and how it works"): launch.json `ep_follow` = every 1-EP/GAP name not on
  3-SETUPS, followed from its EP day (s3_read ep=True: no ADR / 200 SMA / 50 EMA / 62-session test; "Following" when no
  section fits), into alerts.py s3_rows (one row a stock: Launches, 3-SETUPS, then this; no 200 SMA filter for them) and the
  portal's s3Live / eodList. Merged with the other session's START DAYS under-200 change (s3free = u200_ok or ep). Rules
  workbook row "1-EP/GAP entries". setupsdry on main (Dec 3 close): 35 rows, **every one already on Launches**: no new alert
  today; a safety net for an EP name that leaves Launches but stays on 1-EP/GAP. Shows from tonight's evening scan (picks.yml
  keeps the old ep_follow). `--regress` identical. The gaps the user saw: LSCC / BIIB / NTSK / SAIL no buy point yet (a
  launch attempt, no base); LFTO's END OF CYCLE WARNING mutes its buy alerts.
- **Dropped (the user, Dec 4 2026: "drop this suggestion"): the EP day low reclaim** (the user's idea: a touch of / dip under
  the EP day's low, the first 1-hour candle closing back over it and VWAP that day or by 10:30 the next day). 2-year check
  (scanner/probe_eplow.py on test/ep-low-reclaim, radar-tools "raw eplow", radar-data probe_eplow.json; not merged): 649
  buys, 30% won, +0.13R a trade (median -1R), worst drop 54R, 64% stopped in 5 days, 2026 -0.02R; 30-minute candles
  +0.15R. vs the live EP plays: 10 EMA +0.70R, 21 EMA +0.62R, gap retest +0.26R. Slices (gap under 10% +0.44R, first touch
  6-30 sessions after +0.39R) found after the fact: not trusted. Don't raise it again.
- Answered, no change: EP PULLBACKS already has the gap retest, 10 EMA and 21 EMA plays (the user: "i think thats enough
  for ep"). The rule before the CBRS change, explained to the user: the base high is the highest intraday high (the wick),
  a breakout is a close 0.5%+ over it; a wick over the top that closed under it became the new top only once 5 sessions
  old with a pullback (APPN: top 54.12 Nov 5-9, 56.38 from Nov 10; with the CBRS rule 56.38 from Nov 5).
- Left for a new session (the user: "ill ponder it"): the APPN Nov 5 read (56.38) for tools/expected_reads.txt, and START
  DAYS under the 200 SMA (another session put START DAYS breakouts under the 200 SMA on 3-SETUPS live this morning, main
  07d7ad7; told to the user).
- Test branches: test/wl-added-sort and test/ep-follow merged; test/ep-low-reclaim not merged (the dropped study).
- **First things to check**: the Dec 4 evening scan writes launch.json `ep_follow` (about 35 rows, "EP/GAP follow: N names"
  in the log); an EP name alerting from it says "1-EP/GAP, followed from its EP day"; the Added column on the user's phone
  (their saved filter showed 5 of 60 names on 1-EP/GAP: not found, they did not send a screenshot).

## Status of the session "Radar: CBRS breakout question (Dec 3)" (Thu Dec 3 2026 ~11:10 AM ET - ; session_01PkbDamiVMgZMJRD37JH5jx)

- **LIVE (the user's "Goblive" = go live, Thu Dec 3 2026 ~2:30 PM ET, without the 2-year check: asked, the user chose go live;
  branch test/base-top-attempt merged into main; picks.yml re-run by hand). NOT SEEN ON A LIVE SESSION.** Two rules of the
  Launches engine (scanner/launch.py), from the user's CBRS and COHR reads:
  1. **A big try that stays inside raises the base high at once** (base_ok / tried / base_first; L attempt_top 1,
     attempt_big 1, attempt_min_adr 0.5). The user, CBRS: "it didnt creat new base it tried to break and it stayed inside",
     "its highest point becomes the base high"; the 5 sessions are for a new base after a breakout. A day up 5%+ on 1.5x+
     volume that trades half an ADR+ over the base top and closes back under it (no close over that top before it) makes
     its high the top of the same base; the base keeps its age (Base day counts on) until the top is a base top of its own.
     CBRS: top 120.44 (Nov 13); Dec 1 +17.3% on 2.6x up to 128.13, closed 116.77 -> top 128.13; Dec 2 (close 122.29)
     3-SETUPS Ready, buy point 128.13 (before: Dec 2's close over 120.44 was no breakout, the top went to 222.50, CBRS
     dropped off 3-SETUPS with no line, no alert Dec 3 over 128.13). The narrowing is Claude's, told to the user: with
     every wick over the top 229 of the 1,127 days of the agreed examples changed (21 of 27 examples; RPD Oct 9, ARM May 6
     pokes); with a close over / under the base's highest close 165 / 80 days; with the two tests only APPN Nov 5-10 2026
     (top 54.12 -> 56.38: Nov 5 +8.5% on 1.9x up to 56.38, closed 54.03).
  2. **The half-ADR + 1x volume test only under a NEAR higher high** (base_breakout; L inner_far 25). A base top with a
     higher 3-month high (20+ sessions old) under 25% over it keeps the test (APPN Oct 9 2026); at 25%+ over it (the high
     from before a drop) a close over the top is the breakout, whatever the volume. The user: "wasnt cohr brekaout deceber
     1st that was clear one". COHR Dec 1: 265.86 over 245.73 on 0.93x, its Oct 5 high 341.76 39% over the top -> base
     breakout, retest level 245.73 (before: "22% under the top 341.76", no retest level). In the agreed examples the
     closes the test held back have that high 4-13% over the top: no agreed read changes.
  Tested: every day of the 27 agreed examples (rule 1: APPN Nov 5-10 only; rule 2: none); CBRS Dec 1-2 on bars rebuilt
  from the close snapshots (CBRS is not in long_bars.json), Dec 3 with a stand-in close (129.52: base breakout of 128.13,
  retest zone 116.77-128.13; a close under 128.13: still in the base). Legend (Launches, "Base high") and rules workbook
  rows. `tools/replay.py --regress` shows 14 differences from tools/expected_reads.txt: 13 were there on main before this
  session (the tight-days wording of Dec 2), 1 is APPN Nov 5; expected_reads.txt NOT rewritten (the user did not rule on
  the APPN read).
- **Fixed right after the go live (same afternoon, main)**: the raised top lost the base's age when the 1-month window
  had moved between the try's day and the next (NEO: Dec 1 2026 tried 17.67, but on Dec 1 itself the 1-month top was
  still 18.15, Oct 30): Base day restarted at 1 and the stock fell off 3-SETUPS instead of Ready. Now _base_try carries
  the first top's day (base_first(a, j, k)). Examples: identical to the go-live commit.
- **What the go live changes on the Dec 2 close, real bars** (radar-tools `setupsdry` on main, radar-data launch_dry.json,
  before the fix above): 3-SETUPS + CBRS (Ready, buy point 128.17, Yahoo's Dec 1 high), + LQDA (Triggered: Dec 2 closed
  60.85 over its 4-touch top 59.50, under its 74.74 high 26% over it: rule 2), - NEO (rule 1: Dec 1 +5.4% on 2.2x up to
  18.29 over 17.67, closed 17.23 -> top 18.29; Dec 2's close 18.14, a "Base breakout" alert and Triggered row on the old
  code, is inside the base: with the fix Ready, buy point 18.29; **tell the user: that Dec 2 alert would not have come**);
  VVV / XMTR get a retest level (rule 2 counts their Nov 25 / Nov 9 breakouts); of 498 other list stocks only CBRS's
  base high changed (222.50 -> 128.17). COHR is on no alert list (under its 200 SMA 296.67: not on 3-SETUPS), so its
  new retest level 245.73 alerts nowhere. **picks.yml keeps last night's 3-SETUPS: the rules show from the Dec 3
  evening scan; scanner.yml was NOT run by hand in the session (run.py would process today's unfinished day and set
  asof).**
- **Correction (~2:40 PM ET): the Launches rows DID change at the 2:13 PM picks.yml rebuild** (launch.json before the go
  live, made Dec 3 05:25 UTC, vs main; Claude first told the user "no row added, removed or with a changed buy point":
  wrong, told to the user). 185 -> 187 rows: **RIOT and TVTX back on Launches** (rule 2: RIOT's Dec 1 breakout over
  19.79 under its 25.39 high, retest level 19.42, zone 16.69-19.88; TVTX's Nov 25 breakout over 53.30 under 68.73,
  zone 49.35-53.96). **NEO** (rule 1): buy point 20.15 -> 18.29, Dec 2's "Base breakout over 17.67" and its retest
  zone 16.28-17.90 gone. Retest levels moved: ANF zone top 173.63 -> 178.38, VVV 36.60 -> 36.84 (zone top 37.00 ->
  38.00), XMTR 111.07 -> 111.29 (zone top 113.03 -> 117.50), TRAX 38.17 -> 43.37; ACHC leg label 1 -> 0. No other row's
  buy point, pattern or stage changed. That rebuild ran on the go-live commit, before the base-age fix: NEO's Launches
  row reads "In the base, day 2" until the Dec 3 evening scan.
- **NEO and COHR, the user's answers (no change)**: NEO "is the fix we did yesterday ... gap out of base things ... zs
  example": NEO's Dec 1 was an EP gap day; it is on EP PULLBACKS with the gap retest play (level 16.46, Nov 30's high,
  the highest of the 10 sessions before the EP day; 10 EMA 16.23, 21 EMA 16.21; all waiting) and on Launches with the
  buy point 18.29. COHR ("why cohr is not ... in our list to be alerted for buys?"): on START DAYS, 1-UPDAY and 2-POOL,
  which alert only at the base high (gob_watch 341.76); no Launch (Nov 27 +14.1% on 0.7x, Nov 30 +8.4% on 1.2x, Dec 1
  +9.6% on 0.9x: none at 1.5x); not on 3-SETUPS (260.64, 12% under its 200 SMA 296.67). It is the open item "START DAYS
  names under the 200 SMA into 3-SETUPS (let in or wait)": put to the user again, no answer yet.
- **Answered, no change**: how a base breakout counts (live alert: the price over last night's buy point, any volume;
  evening: the close; the strict test above); 1-EP/GAP sends no buy alerts of its own (Dec 2: 33 of its 51 names on
  Launches, 17 on 3-SETUPS, REZI nowhere); EP pullback alerts come from the EP pullbacks list; CBRS Dec 1 was no launch
  (no 200 SMA yet, closed under the 50 EMA) and got POWER DAY + START DAY alerts.
- **LIVE (the user's "Ok.makes sense go love" = go live, Fri Dec 4 2026 ~7:30 AM ET; branch test/start-under200 merged
  into main; no 2-year check: no buy point changes, said to the user). NOT SEEN ON A LIVE SESSION.** **START DAYS stocks
  under the 200 SMA on 3-SETUPS** (the user, COHR: "how we cna do so stocks like cohrs gets into our engine ...
  beautiful breakoit above 50 ema 21 ema and above 1 month higj"; "I ditn want mess up logic of our engine buy points":
  none is touched, follow() is unchanged). scanner/launch.py start_breakout + s3_read (L s3_start_u200 1, s3_start_stay 1):
  1. **In**: a stock whose newest start day still holds (the Start days list's rule) and that closed over its 21 EMA,
     50 EMA and 1-month high (the previous 20 sessions' highest high) since that start day comes onto 3-SETUPS under its
     200 SMA too (before: only after a close over the 200 SMA, Nov 21) and the 2-closes-under-the-200-SMA rule leaves it.
  2. **Stays**: while it is under the 200 SMA it stays on the list between its buy points as "Setting up: After the
     breakout" (the why names the breakout, the retest zone and the next buy point); a setup of the day in the list
     day's read comes first. Off: 2 closes in a row under the 50 EMA, the start day fails or goes stale (start_listed),
     ADR under 3.2%, the user's x (the user asked: "how it will go off the list 2 closes below 50 correct?": yes).
  3. **Live alerts**: the setups3 row's live `u200_ok` lifts the "3-SETUPS triggers only over the 200 SMA" block for
     these names (radar/alerts.py main, docs/index.html runAlerts over200).
  COHR replayed (long_bars): Nov 27 / 30 not on; Dec 1 (265.86 over 245.73) Triggered: Base breakout; Dec 2 Setting
  up: After the breakout. Dry runs on the Dec 3 close (radar-tools setupsdry, main vs the branch): 3-SETUPS 107 -> 116,
  none removed or changed: COHR, POWL, HUT, KGS (After the breakout), FUN (Ready 12.31) new to the engine; APP, INFQ,
  NAMS, PRKS also shown (already on Launches: no new alerts); Launches 195 rows, Start days and gob_watch identical;
  `--regress` the same as main. **Told to the user: COHR has no alert right now** (its retest 206.03-252.35 is not
  armed until a close over ~279, 1.25 ADR over the level; next base high 341.76). A first build kept names over the 200
  SMA on the list too: +29 names, 19 already on Launches: narrowed (Claude's choice, told to the user). Claude first
  told the user COHR "would be followed" before replaying it; part 1 alone took it off again on Dec 2 (the user:
  "basiclalu you wasted our time"): replay before promising a read. Dropped, not built: a buy over the breakout day's
  high (COHR Dec 3 over 271.11): a new buy point, the user did not want the buy points touched. Legend (3-SETUPS) and
  rules workbook row updated.
- **Checked after the Dec 4 go live** (scanner.yml re-run by hand 7:30 AM ET, pre-market; lists still dated Dec 3, state
  asof Dec 3, no phone push: eod_alerts only sends for today's close): 3-SETUPS 107 -> 115: + COHR, POWL, HUT, KGS
  (After the breakout), FUN (Ready 12.31), APP, INFQ, NAMS, PRKS (on Launches already), each with live u200_ok; CBRS
  Ready 128.17 and NEO Ready 18.29 unchanged; Launches 195 rows, no buy point or pattern changed. - ANF (still on
  Launches): not the rule (both dry runs of Dec 3 evening kept it): Yahoo's Dec 3 bars were revised by this morning
  (zones and ADRs moved by 0.01 on 15 Launches rows) and ANF's "Retest held" of Dec 3 no longer reads; not told to the
  user as a problem to fix. **First check on a live session**: an alert of one of these names fires with the price
  under its 200 SMA (FUN over 12.31; POWL in its retest zone 149.16-168.26).
- **Checked Dec 3 evening scan**: CBRS 3-SETUPS Ready, buy point 128.17 (closed 128.03, also on 2-POOL and START DAYS
  confirmed); NEO Ready 18.29 (Launches row "In the base, day 18").
- **Open, the user's call**: (a) **EP/GAP follow, agreed, NOT built** (the user: "ep/gap o want it to send alerts as
  well", "ok. but if name in both list then it jsut does one"): a 1-EP/GAP name followed like a Launch from its EP day,
  every buy point alerting once; today an EP under its 50 EMA leaves 3-SETUPS after 2 closes in a row under the 50 EMA
  (CBRS would, on a Dec 3 close under ~124.4). (b) The 2-year check of the two rules was not run. (c) Why no live
  "breakout" alert on Dec 2 when CBRS traded over 120.44 (3-SETUPS Ready that morning): not found, Dec 2's alerts.json
  was overwritten and the runs kept no logs; offered: keep each day's alert record, and a "removed: why" line when a
  name leaves 3-SETUPS. (d) The APPN Nov 5 read (top 56.38) for tools/expected_reads.txt.
- **First things to check**: the Dec 3 evening scan: CBRS on 3-SETUPS (Triggered: base breakout of 128.13 on a close
  over it; else Ready 128.13) and COHR's row with the retest level 245.73.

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
| Watchlist (nightly) | scanner/run.py → setups/latest.json (1-EP/GAP, 1-UPDAY, 2-POOL); 3-SETUPS right after by scanner/launch.py --watchlist (scanner.yml only; a Follow-button rebuild keeps the evening's setups3) |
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
long_bars.json). The evening scan can be re-run by hand (scanner.yml, workflow_dispatch) to rebuild 3-SETUPS. A new
dispatch cancels a pending one in the same group. The run logs are not readable from a session (403): errors go into
the published JSON.

The 8:45 AM pre-market grading is a scheduled task (trig_01EhkhyMeC5yC4H4sFxsqUVQ) that runs in its own session
(session_01PkbDanMRsWYc9PUezGyf1N);
nothing else uses Claude.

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

- NEXT (the user, Dec 5 2026, "put gtlb in notes"): a SHORT alert for GTLB-type gaps: a gap that opened over its 1-month
  base, fell through the zone and never reclaimed it (GTLB Dec 2: opened $58.51 over $52.37-54.24, low $49.29 by 10:20,
  back only to $53.30 by 11:05; the gap retest then off). Then the 10 / 21 EMA EP plays. ["Radar: gap-day pullback to 1M
  high trigger (Dec 5)"]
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

