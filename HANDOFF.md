# Handoff: how to work on the Theme & Group Radar

New session: work in this repo (goattrader40-lgtm/radar-close-snapshots) with push access. Start the session with
the repo selected; if it is missing or read-only, tell the user at once (claude.ai/connect-github, or a new session
with the repo selected) before any other work.
Keep the sessions tidy (the user, Nov 3 2026): every session for this portal carries the tag `project:radar` and a
title starting "Radar: " (e.g. "Radar: work session (Nov 4)"). At the start, set them on your own session with the
claude-code-remote tools set_session_tags and set_session_title (get_session with no id gives your session id).
Other projects live in their own repo with their own HANDOFF.md, tag and title prefix.

Read first in every new session, in its short version (`python3 .claude/scripts/handoff_brief.py`, which prints each
recent session's status in short (its state and open points whole, the first line of its other points), The system,
Checking a change and the first line of each open item; grep the rest when a task needs it, or run it with --full). It is what earlier sessions agreed with the user; the code comments carry the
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


## Status at the end of the session "Radar: NTSK Sep 14 ascending triangle check (Dec 31)" (Thu Dec 31 2026; session_01PkbDamXY3ugXDVnPvnJFgj)

- **Asked**: "after our fix of ascnedint triangel and high zone flat area, would it ntsk alerted 14th september as a buy?" Answer:
  only "NTSK breakout: Base top" at about 11:16 AM at $16.59 (list stock: 1-UPDAY, 2-POOL), no triangle tag: the Dec 29 count
  reads the top of the base only, there the Aug 14 high $16.58 with 1 touch; the user's flat zone sat under it.
- **LIVE (the user: "yes build it", then "go live"; Thu Dec 31 about 7:50 PM ET; main 9ccf192, then picks.yml): the ASCENDING
  TRIANGLE BREAKOUT of a lower flat zone under an older, higher base high** (scanner/launch.py flat_shelf, a row field of
  Launches, 3-SETUPS and the list stocks; radar/alerts.py find_flat_shelf, key flattop):
  - the user's touches: "17/18th is 1st touch / 27-31st considered as 2nd touch, 3rd september 3rd touch, because between 3rd touch and
    2nd touch needs to make bases higher low which happened on 2nd september, 4th touch on 10th". So a new touch needs a real
    pullback (1 ADR+ under the zone's bottom: Claude's number, as on Dec 29) with a higher low; else the same touch. NTSK: zone
    $15.37-$15.64, lows $13.14 (Aug 26), $13.26 (Sep 2), $13.31 (Sep 8);
  - the alert: 3+ touches, over the zone and the 5-minute opening range high, 1x+ volume pace, ADR 4%+. NTSK Sep 14: 9:41 AM at
    $15.70 (real minute bars; the volume pace is an estimate). The base top's own alert still comes later;
  - where: 🎯 Pattern breakouts, tab "Triangle" (next point; a 1-EP/GAP name: ⚡, tab Breakout); a trigger: phone push, pop-up, voice
    "Ascending triangle breakout, 4 touches, N T S K, volume 1.5 times". No list, status or buy point column changes.
- **LIVE (the user: "its important trigger alert, i need to see somewhere important", "yes" to a tab of its own, then "Go live"; Thu Dec
  31 evening ET; page only, docs/index.html isTri): 🎯 Pattern breakouts has a first tab "Triangle"**: every ASCENDING TRIANGLE
  breakout, a lower flat zone's (NTSK Sep 14) and the base top's (FRVO Dec 15, before under "Breakout"). A gap out of base keeps
  its tab; ⚡ has no such tab. Checked in a browser with made-up NTSK / FRVO / PTRN / LFTO lines, no page error.
- **Checked live** (picks.yml, main 9c8532a): the 136 Launches rows kept every status and buy point; all carry flat_shelf; armed
  for Mon Jan 4: U over $55.34, AMPL over $20.24 (HLF $18.42 too, but its ADR 3.3% is under the 4% minimum).
- **Checked**: `--regress` the same output as main; 12 charts read (NTSK, TREX, HRMY right; PGY, NBIS, KNSA weaker: the first
  touch is the drop from the high). On 1-EP/GAP, 1-UPDAY and 2-POOL, Jul 31 - Oct 23 2026 (60 sessions, daily bars): 38
  breakouts on 1x+ volume, 0.6 a day (max 7), 61% closed over the zone; of 31 with 20 sessions after, 42% ran 10%+, 48%
  closed under the day's low within 5 sessions. The 2-year check was offered with the reason (a new buy point, a small
  sample); the user went live without it.
- **Not changed, the user's call**: the same touch rule on the top-of-base zone (the Dec 29 count) would take away QNT's Dec 17 touch
  (an agreed example) and make LFTO 3 touches instead of 4. No "3rd touch" heads-up for a lower zone (not asked).
- **Open / first to check**: Mon Jan 4 2027: launch.json gob_watch and setups3 rows carry flat_shelf (they come from the evening scan,
  not from picks.yml; the scheduled scan of Fri Jan 1, a holiday, should rebuild them, else Mon evening's does); the first
  live alert, that it lands in the Triangle tab, and its voice line (never heard; the page itself opened in a browser with no error).
- **How the user wanted it told (this session)**: a column "The triangle you see" in the first answer confused them ("i thought thats what
  we fixed 2 days ago"); what worked: one table, FRVO (fixed) next to NTSK (not covered), and why.
- **Read from the live data at the wrap-up** (the Dec 31 close): SATL, SPIR, TSAT, YSS are in Space and BE in both its themes; 16 waited
  starts on START DAYS, UTI on 3-SETUPS (Setting up); the first live waited-start alerts: DDOG (turn Dec 15)
  and SNAP (turn Dec 17) on Dec 30, PBF (turn Dec 18) on Dec 31; no ASCENDING TRIANGLE alert on either day.
- **State at the wrap-up (Thu Dec 31 2026, evening ET, the market closed, Fri Jan 1 a holiday)**: the session branch
  claude/wonderful-hopper-605p5g = main. **Test only**: nothing. **No new agreed reads**: the touch count is an alert's, not a Launches
  status; tools/examples.txt (NTSK Sep 14 is in it) and tools/expected_reads.txt untouched.

## Status at the end of the session "Radar: SHAZ pre-market news missing (Dec 30)" (Wed Dec 30 2026; session_01PkbDanFBpH9EAsckg4uUfa)

- **Asked** (SHAZ +11.8% pre-market, the scanner's News column "Dilution / warning (code), F by rule: dilution: 8-K"): "it
  had a news but our platfordm doesnt show" (its $920M GPU contract, 7:00 AM). Cause: a $330M share sale came out at the same
  minute, its 8-K has item 3.02, and classify stopped at F; the contract headline was saved, never shown. Its own release was also
  not matched: the listing says "SharonAI", the release "Sharon AI".
- **LIVE (the user: "Agree with your proposal do it go live...but it should show how much its doing dilution"; Wed Dec 30
  about 8:35 AM ET; built on the session branch claude/fervent-rubin-tinndc)**: radar/codegrade.py (dilution_terms,
  also_news, classify, name_rx) and the News column (docs/index.html):
  - the size on every offering row: new shares, price vs the last close, money raised, about how many % more shares, warrants
    named (SHAZ: 8.65M at $38.14, 25% above the $30.51 close, $330M, about 23% more shares, warrants at $61.02);
  - a gap-up whose new shares are sold ABOVE the last close is no F: its other news is graded, the dilution stays as a ⚠
    (SHAZ: Contract / agreement, news A, 79% of the market cap); nothing else = "Share sale above the close", C. At / under the
    close, or no sale price found: F as before;
  - a dilution F also names the stock's other news ("Also: ...").
- **Checked**: radar-tools `pmnews 2026-12-30T08:33` on the branch (SHAZ as above, from the real filings); `newsgrade dilution`
  (new: only the offering rows of the code-grade log): the gap-up F's that replay stay F (FA, PANW, WOLF, DB, IONQ, SHAZ Dec
  22); KOD Dec 17 and ATEN Dec 9 can't be replayed (their releases came from Yahoo, which keeps no history).
- **Told**: with the A, SHAZ is still not eligible for a grade (35% under its 200 SMA at the close, the limit is 20%); the
  contract replaces ones ended by the export rules (total contract value $8.9B, $9.6B in November).
- **Open / first to check**: the 8:45-9:20 code grades of Dec 30 with the new rule. Noticed, not changed: DB Dec 22 read F
  "dilution" on a 424B2 that is the bank's own notes (debt, offer_kind reads it as shares). PANW Nov 19: code F, Claude A
  (results plus an acquisition, no sale price in the 8-K): it stays F, now with "Also: ... Reports Q1 ...".

## Status at the end of the session "Radar: flat zone breakout, FRVO Dec 15 (Dec 29)" (Tue Dec 29 2026; session_01PkbDanFn3kzATJACFqPtaj)

- **Asked** (a FRVO chart, the blue zone $12.94-$13.28): "Do we have in our portal that breakout of flat zone ... where it
  already touched the zone 3 times and when it does breakout it does mention it, as it was supposed to be on December
  15th?" Answer: yes, Dec 15 9:35 "FRVO C breakout: Inner base" ($13.24 over $13.20) and 9:45 "FRVO FLAT TOP BREAKOUT
  $13.36" (band $12.94-$13.28, 3 tries Nov 11, Dec 3, Dec 14, the Oct 12 wick $13.84 left out); but the 9:35 alert did not
  say flat base, and the FLAT TOP alert only exists for the lone-wick case.
- **LIVE (the user: "go live"; Tue Dec 29 about 9:35 PM ET; main a7ce1ac; built on the session branch
  claude/funny-wright-m1hwj7; picks.yml run after it). Words, voice and one new heads-up: no buy point, no list, no
  Launches read changes** (`tools/replay.py --regress` reads the same as main before it):
  1. **The zone and the touches, the user's rule** ("zone means highest close and highest high area", "zone needs to be
     formed then, 2 more touches in that zone area", "it means 3 touches to the zone"): scanner/launch.py flat_touches.
     The base = the last 45 sessions since the stock last traded more than 1.5% over its base high; the zone = the
     base's highest close up to its highest high; a touch = a high that reaches the zone, days in a row = one touch;
     3+ = FLAT BASE. Before, a touch was a high within 1.5% of the base high (QNT had none): that old count now lives
     only in flat_touches_near, for the status read "flat-top base (an ascending triangle)" (SIBN Dec 2), unchanged.
     FRVO Dec 14 close: zone $12.94-$13.28, Nov 11, Dec 3, Dec 14, broken Dec 15. LFTO Dec 11: $26.88-$27.49, Nov 27,
     Dec 2, Dec 9, Dec 11, broken Dec 14. QNT Dec 16: $56.15 (Dec 3 close) - $62.61 (Dec 4 high), Dec 3-4, Dec 9, Dec 15;
     at the Dec 17 close $58.24-$62.61 (Dec 4, Dec 15, Dec 17), broken Dec 18. COHR Nov 30 (the Dec 1 example): 4, the
     same days.
  2. **ASCENDING TRIANGLE = a flat base with higher lows** (the user: "engine would check low between two touches and if
     low in between them higher then before 1st touch it would count as higher low", "intermittent touches wouldnt be
     higher low, bigger pics should be"): the lowest low between two touches counts only after a real pullback, 1 ADR+
     under the zone's bottom (the 1 ADR is Claude's number, the user: "makes sense"; LFTO Dec 10 $25.70, 0.6 ADR, one
     day: not counted); each counted low higher than the one before, the first higher than the base's lowest low
     before the 1st touch. FRVO $7.64, $8.40, $11.28; LFTO $13.96, $22.99, $24.22; QNT $27.11, $46.26, $47.78; COHR
     Nov 30: not rising = FLAT BASE.
  3. **The tag in front of every breakout alert** (the user: "so i know its important alert"): radar/alerts.py flat_zone /
     flat_name / flat_text and the page's flatZone / flatName / flatTxt. "FRVO C breakout: ASCENDING TRIANGLE, flat
     base, 3 touches · Inner base (last 20 days)" (or "FLAT BASE, 3 touches"), text "flat base: 3 touches of
     $12.94-$13.28 (Nov 11, Dec 3, Dec 14), higher lows $7.64, $8.40, $11.28", and "the zone's top $13.28 not cleared
     yet" while the price is over the buy point but inside the zone (FRVO Dec 15 9:35 at $13.24). Only when the buy
     point is the base high the touches were counted on (not a flag line or a pop). The gap out of base and list-stock
     breakout alerts carry the same name and zone words. Voice: "Ascending triangle breakout, 3 touches, F R V O,
     volume 1.3 times"; inside the zone "Ascending triangle, 3 touches, top not cleared, ...".
  4. **New heads-up: "QNT ASCENDING TRIANGLE: 3rd touch"** (the user, QNT Dec 15 / 17: "i want that alert starting from
     3rd touch...its not falling range..its ascending triangle"; key ztouch, radar/alerts.py find_flat_touch; the
     evening build saves the zone from 2 touches on as flat_watch): the 3rd and every later touch, the last session no
     touch day, the price in the zone (over the top is the breakout), from 9:35, ADR 4%+, Launches / 3-SETUPS / list
     stocks, once a day, no volume or opening-range rule. **Only ascending triangles** (the user: "accept your
     proposal"): counted on the real December lists (the evening files Dec 1-28, 19 sessions, Yahoo daily bars): both
     kinds 175 = 9.2 a day (max 29 on Dec 18), triangles 64 = 3.4 a day, traded over the top within 5 sessions 70%
     (flat only 63%), closed over it 55% (43%). FRVO Dec 14 (3rd); LFTO Dec 4 (3rd) and Dec 8 (4th), the zone then
     $26.21-$27.10; QNT Dec 15 (3rd), Dec 17 (4th). Shown in Heads-ups; voice "Ascending triangle, 3rd touch, Q N T".
  rules/make_rules.py has two new rows (the count + tag, the touch alert); no 2-year check (words and a heads-up; the
  count above was the check).
- **LIVE (the user, on UTI: "The 'Also stocks with no theme' tick box on LEADERS ... fix it", then "go live with changes
  you jsut did"; Tue Dec 29 about 10:10 PM ET; main eb53090; page only, docs/index.html leadRows): LEADERS has the tick box "Also
  stocks with no theme"** (LEADV.notheme, off by default = the list as before). Ticked, after the themes it reads the
  industry groups (group_rank rows of kind ind), picked by the same Themes choice on their own rank and tier, and from
  each only the stocks no theme holds: the same boxes, the same number a group, the group's rank and leader tags; the
  Sub-theme column says "no theme · industry group". Checked (Playwright, the Dec 29 close, the boxes All themes, 3 a
  theme, max 5, RS 1W-1M 90, RS 1-3M 50, ADR 5): off 18 rows, on 23 = the same 18 + EQPT, SKYD, AMC, UTI (RS 78 / 99 /
  99, Education & Training Services #127/210, Follower), KODK; with "★ Top + Strong" no no-theme row; no page error.
  Legend and the workbook's LEADERS row updated. No picks.yml run (no build code changed).
- **LIVE (the user: "how come 14th december we missed.we need fix so we dont miss days like that", "we still have to
  volume", "yes build it and test it", "go live"; Tue Dec 29 about 11:15 PM ET; main e423aac, then picks.yml):
  the WAITED START.** The start-day rule asked for the turn and the strength on the same day; UTI turned on Dec 8 2026
  (+6.3% on 1.0x: under the user's 1.2x volume box, and 25% over its low, under the rule's own 30%) and by its strong
  day, Dec 14 (+13.3% on 1.46x), the day before was over both EMAs and only 5 of the 10 closes before under the 21 EMA:
  no start day ever, so no START DAY alert, no base-breakout alert, no START DAYS row, no way onto 3-SETUPS under its
  200 SMA. Now (scanner/launch.py Arr.start_turn / waiting_of / waited_start, L start_wait 10): the TURN = the close back
  over the 21 EMA after a downtrend (start_down, the day before under the 21 or the 50 EMA), whatever its strength; it
  waits up to 10 sessions while every close stays over the 21 EMA and no start day comes; the first day that passes
  every strength test (start_base without the day-before test: volume, move, top half, red candle, 52-week low; the
  user's START DAYS numbers on the list and in the alert) is the start day, and only as the first start of a move
  (TENB: its Nov 18 start holds, Dec 3 is no second one). Only the Start days table (newest_start; row fields waited /
  waited_of, the tag "Waited start"), the names it gives 3-SETUPS and the live START DAY alert (start_watch_of: a
  waiting stock is watched, [11] = the turn's day; radar/alerts.py find_start: "UTI START DAY: the strong day after its
  turn of Dec 8"); Launches and the "start <date>" under a launch read start_day alone (as the reclaim start).
  - **Tested**: `tools/replay.py --regress` = main. UTI with the user's boxes: waiting Dec 8-11, start day Dec 14, on the
    table through Dec 29; the alert replay fires once the pace reaches 1.2x (Claude's estimate about 2:30 PM, $24.70;
    the paces are estimates). A simulation with UTI as a 3-SETUPS row from Dec 14: Dec 15 no alert (closed at its low
    $23.72), Dec 16 3:50 PM "RETEST HOLDING into the close + 10 EMA" (not run through the real 3-SETUPS build).
  - **The count** (history/bars_2y.json.gz, 3,740 stocks, about 277 sessions to Oct 23 2026; before the first-of-a-move
    tightening): the user's boxes, wait 10: 1,004 start days (3.6 a day) + 524 waited (1.9 a day, +52%); ran 10%+ in 20
    sessions 56% (now 57%), 20%+ 28% (31%), closed under the start day's low within 5 sessions 32% (33%). The rule's
    numbers: 2,345 + 820 (+35%), 52% / 25% / 34% against 55% / 28% / 35%. Wait 5 / 20 sessions: +42% / +57%.
  - **Dry build** (radar-tools `groupsdry` on the branch, the Dec 29 close, the user's boxes, before the tightening):
    START DAYS 56 -> 75 rows, none gone, 20 waited (after the tightening 18: YOU, REAL, RBRK, KRMN, ECHO, QMCO, RMBS, TXG,
    UTI, SHOP, LIFE, AKAM, S Dec 4, FTNT Dec 3, BB, QNT Dec 2, NTSK Nov 23, HROW; TENB and PANW out); the START DAY watch
    list 216 -> 278 (77 waiting); Launches the same 167 rows with no read changed.
  - **Live checked** (picks.yml run 52676930053, main 5ed7f90, launch.json of the Dec 29 close): START DAYS 56 -> 74
    rows, none gone, no start date moved, 18 waited (UTI Dec 14, turn Dec 8, +13.3% on 1.5x, +15.8% since); the START DAY
    watch list 216 -> 278 (77 waiting on a turn); Launches the same 167 rows, no read changed; 3-SETUPS keeps the
    evening's 90 rows (the waited starts reach it at Wed Dec 30's evening build).
  rules/make_rules.py: the row "Waited start"; the page's Start days note says it.
- **Asked, no change: "why uti wasnt in our wl since december 14th"**: it was: 1-UPDAY Dec 14-24 (+13.3%, rel vol 1.4;
  off Dec 25 with the user's new 1-UPDAY numbers; on again Dec 29, +6.6%), 2-POOL since Dec 18; 3-SETUPS only the Dec
  24 build (a start day); never Launches (under its 200 SMA, $30.59 against $28.79) and not on LEADERS (no theme).
  **"wasnt we supposed to get retest of breakout level on 15th and 16th"**: the lows $23.65 / $23.72 did come back to
  the level $23.62-$23.88 (the Nov 11 base top), the user's read; no alert because retest alerts read Launches /
  3-SETUPS rows only (UTI had none), and followed it would still have needed a low of $23.18 (1.5 ADRs off the $26.32
  high at the 20-day ADR of that day, 8.0%; the drop was 10.1% = 1.27 ADRs). The user: "its easily 1.5adr", "adr is
  for 20 or 30 day average not that days average" (it is the 20-day average, 8.0% on Dec 15, 5.9% on Dec 29: told).
  Nothing changed in the retest rule. Claude first blamed the 30% rule alone and offered the user's own words (21-day
  high, EMAs stacked) as a fix: "you taking my words and pretending like its the way to get there"; the real cause, the
  turn and the strength on one day, came out when the test read the user's own START DAYS boxes.
- **Answered with no change**: S since Dec 21 is not this type (2 touches at most: its highs sat in the zone day after
  day; the engine read a base top $34.19, then a Tight flag, the breakout Dec 29 9:39 at $35.28). LFTO had no alert on Dec 14 = the END OF CYCLE hold-back fixed Dec 26. QNT's breakout
  day by the zone rule is Dec 18 (over $62.61), not Dec 17 (high $58.47, closed $58.24 inside the zone). The count can
  drop when a new highest close lifts the zone's bottom (QNT: 4 touches on Dec 17, "3 touches" in the Dec 18 alert):
  asked "do you want a touch to stay counted", no answer. The "BREAKOUT of its falling range" alerts QNT got Dec 15 /
  17 (line from the Aug 12 high $72.40) are a separate rule, not touched; the user: "its not falling range".
- **How the user wanted it told (this session)**: the code's own measures (1.5%, quarter ADR, the wick) next to their
  definition confused them ("you confusing me", "I was clear"): answer with their zone first, the code's difference in
  one line after.
- **Checked after the go live** (picks.yml run 52663829212, main 06452cb, launch.json of the Dec 29 close): the 168
  Launches rows carry the new fields: 65 with a zone (2+ touches), 27 with the flat tag (3+), 15 of them ascending
  triangles; 12 armed for a triangle touch alert on Dec 30 (ENOV, AVAV, CHWY, MBX, NAVN, MRNA, SYRE, ERAS, GH, KD...).
  The picks rebuild keeps the evening's list rows (gob_watch, 279) and 3-SETUPS rows (90): those still have the old
  count and words and no zone until Wed Dec 30's evening build (their first touch alerts: Thu Dec 31).
- **NOTED, nothing built (the user, on QNT's "BREAKOUT of its falling range" alerts of Dec 15 and Dec 17: "thats non
  sense.doesnt make sense at all", "keep this noted")**: the falling line ran from the Aug 12 2026 high $72.40 through
  the Dec 9 high $56.68, a swing high only 4 sessions old inside the new base (scanner/launch.py range_line: the top of
  the last 90 sessions through the latest lower swing high no close has cleared), $55.92 on Dec 15 (high $58.73, closed
  $54.40: not confirmed), $55.54 on Dec 17 (closed $58.24: the rule's breakout). By then QNT had run from $27.11 (Nov 20)
  to $62.61 (Dec 4, 9% over the line) with higher lows: the user's ascending triangle, not a falling range. Claude's
  view, told: the falling-range alert should stay quiet once the stock has left the range; before any change, check
  how many past falling-range alerts were like QNT so INTC / OKTA / COHR keep theirs. Offered, no go yet.
- **Asked, no change: "was $qmco anywhere in our lsits that it does get alerted on its buy points?"** On no list until
  Dec 18 (2-POOL, momentum; 1-UPDAY Dec 29), so its Dec 17 breakout (+17.4% on 1.5x, $15.94 -> $18.71) had no alert;
  never on Launches or 3-SETUPS. As a list stock its only buy point in the engine is the base top $35.65 (Oct 5), 60%
  over the price ("In the base, day 59, 43% under the top"): no nearer level (Dec 21 high $20.48, Dec 24 high $21.80),
  so no buy-point alert could fire. Its one alert: Dec 29 10:04 MORNING BREAKOUT +8.7% at $22.00 (cleared its 1-month
  $20.86-$21.80). Since the waited start it is on START DAYS (start day Dec 17, turn Dec 11).
- **Open / first to check (the waited start)**: Wed Dec 30: the first "START DAY: the strong day after its turn of ..."
  alerts (77 stocks waiting; how many fire, and whether 62 more watched stocks make it noisy); Wed evening's build:
  which waited starts come onto 3-SETUPS (UTI, under its 200 SMA) and whether UTI's retest alerts then read as in the
  simulation. start_wait 10 is Claude's number (5 and 20 counted too).
- **Open / first to check**: Wed Dec 30: the first "ASCENDING TRIANGLE: Nth touch" heads-ups (Launches rows only that
  day) and whether the page reads them out (the voice line was not tested live); the first breakout alert with the
  tag. Wed evening's build: flat_watch on the list rows and the 3-SETUPS rows. Not checked: POWL (the other Dec 1 example; its bars did not load). tools/expected_reads.txt differs from main
  on 43 lines already before this session ("Tight at the base top" wording and others; the user: "tight at the base
  is good thing"): to rewrite once the user agrees the reads. A cap on the zone's width (QNT's was 10%) was mentioned,
  not asked for.
- **State** (Tue Dec 29 2026, about 11:25 PM ET, the market closed): main 5ed7f90 + this note; the session branch
  claude/funny-wright-m1hwj7 = main. Test only: nothing. No new agreed reads: tools/examples.txt and
  tools/expected_reads.txt untouched.

## Status at the end of the session "Radar: missing space stocks (Dec 29)" (Tue Dec 29 2026; session_01PkbDamepM6aXvm6xTEeq4E)

- **Asked**: "Some of space stocks missing from the theme", "One example bksy". Cause: BKSY was in Space all along; a theme's
  list hid every stock under its floors ($0.7B, $20M a day, 700K shares or 500K at $50M+): BKSY at $19.1M a day on the Dec 28
  close. 129 stocks were hidden that way.
- **LIVE (the user: "Got it..Ok do it." = the test, then "Fix it.do live"; Tue Dec 29 about 8:32 PM ET; main 4b291b2)**:
  1. **docs/index.html, every theme's list**: the stocks under the floors come last, in every order, under their own line "Below
     the volume limit". Shown only: not in the theme's count or moves, no level tag there, not in the TradingView download.
  2. **Space**: SATL, SPIR, TSAT, YSS by business (radar/theme_adds.json "own", each checked on Finviz; lines in
     radar/theme_lines.json); IRDM off (Rocket Lab bought it, closed Dec 17 2026, delisted). GSAT stays out (Amazon is buying
     it at up to $90; it does not reach 0.6 with Space and stays on the waiting list).
  3. **A sort on an added column** (Group rank ...) piled a theme's section headers on top of the list: now it sorts inside each
     section, like the built-in columns.
- **Checked** (`groupsdry` on main and on the branch, both the Dec 28 close): no theme / group rank, tier or leader moved (Space
  #87/124), the same 172 launches. Side effects: TSAT counts among the satellite stocks for the tags, ASTS Mid level ->
  Laggard; RKLB's launch-day group rank #82 -> #89, MPWR and ARXS one place. Playwright on all 125 themes, main's page vs the
  new one: the same lists above the new line, 0 page errors. No replay and no 2-year check (no pattern, buy point or alert).
- **Checked live (Tue Dec 29 about 8:55 PM ET)**: radar-day `daily` (build of the Dec 29 close) and picks.yml succeeded; the live
  page's code on the live data: Space with "Below the volume limit · 5 stocks" (BKSY TSAT YSS SPIR SATL), IRDM gone, the
  headers over their own stocks on a Group rank sort, 125 themes, 0 page errors.
- **radar-tools queue**: this session's dispatch cancelled another session's waiting job (`launchdry FRVO`, branch
  claude/funny-wright-m1hwj7): it needs a rerun there. Check that nothing is waiting before a dispatch (gh api
  actions/workflows/radar-tools.yml/runs), above all when two sessions work the same day.
- **Open / first to check**: Wed Dec 30's evening build keeps the four names in Space.

## Status at the end of the session "Radar: LEADERS EMA filters (Dec 26)" (Sat Dec 26 - Sun Dec 27 2026; session_01PkbDakxSyeMBKwWSVRgTtf)

- **Asked** (on the LEADERS bar, a screenshot of the boxes): "i wan tyou add above 50 ema filter,i can click,we already
  have dont make antyhing form scratch we should have something from fitler.. plus ema stacking (10 over 21 21 over
  50)"; then "any option for 50 ema rising?" and "and i can delete those filter as well".
- **LIVE (the user: "Go live"; Sat Dec 26 about 9:40 PM ET; main 3cf9773; built on the session branch, checked on the
  page before the push): the portal's own + Filter on LEADERS.** A set of its own (radar-filters: `lead.x`; no RS /
  Trend dropdowns there, the bar has its RS boxes), the catalog criteria only (no "In this table" columns), checked
  inside leadRows BEFORE the per-theme pick, so the next stock of the theme that passes takes a freed place. As on
  the other tabs: live in the session, and a stock without a value is left out while one is set (AGLT, too new for a
  50 EMA). What the user picks: "vs 50 EMA" at least 0 = over the 50 EMA; "EMA stack (live)" = 10 over 21 / 21 over
  50 / 10 > 21 > 50; **"50 EMA rising" Yes / No, the one new choice** (catalog id `e50up`: the 50 EMA higher than the
  day before, the Nov 12 rule FULL TREND reads; also a column and a + Filter on every other tab). The list's note
  names the filters that are on. Legend ("What this list is") and the workbook's LEADERS row updated.
- **Checked** (Playwright on the page with the user's boxes: All themes, 3 a theme, max 5, RS 1W-1M 90, RS 1-3M 50,
  ADR 5; the Dec 24 close): no filter 40 stocks, the same 40 as main; "vs 50 EMA" at least 0 -> 36 (out: DELL 369.71
  under 372.44, VOYG 23.05 under 23.59, LBRT 13.54 under 13.78, AGLT no 50 EMA); "50 EMA rising" Yes -> the same 36
  (a 50 EMA only rises on a close over it); "21 over 50" and "10 > 21 > 50" -> 23 (also out: KRMN, PRIM, CLF, QMCO,
  GENI, EROC, CSQR, ALM, MP, RUN, BLSH, XE, CRWV: the fresh turn-ups the RS 1W-1M box finds). Add, set, reload,
  delete with the x all work; every other tab's tables have the same row counts as main's page; no page error.
- **Asked: "this leaders wl ... does scan all name sin every indsutry and theme we have correct based on my filters?"**
  Answered: LEADERS reads the themes only (all 121 with "All themes"), each stock that passes the page's liquidity
  ($700M+, $20M+ a day, 700K+ shares or 500K+ at $50M+) AND has an RS. Dec 24 close: 1,674 liquid stocks; 1,091 in a
  theme with an RS (read); 70 in a theme without an RS (cannot show: 53 ADR under 3.5%, AMZN CAT UBER; 10 under $10,
  CIFR ONDS; 7 other); 513 in no theme, an industry group only (never read: 347 of them ADR under 3.5%, AAPL MSFT
  GOOGL META NFLX; TSLA 3.6%), 6 of which pass the user's boxes (KODK, LUMN, AMPX, RIVN, MFP, UTI). Claude first said
  "inside the themes it is complete" and corrected it. **Why a stock has no RS**: group_rank only ranks the stocks
  that count in a group (a group with 4+ tradable stocks is ranked on those; a thin one on all its stocks), so the RS
  map is uneven: JPM (ADR 1.9%) and LLY have one through a thin theme, AAPL and AMZN do not.
- **LIVE (the user: "if price less than $10 volume of 70million averag can be put to the theme..rs and tank should
  get it anything over 70m for stocks under 10$", then "Test it", "you tell me", "Ok go"; Sun Dec 27 about 2:35 PM
  ET; tested on test/rank-under10): UNDER $10 ON $70M+ A DAY COUNTS IN THE GROUP RANKS AND GETS AN RS.**
  scanner/launch.py Arr.rank_ok = the old tradable test (liquid20) or: under min_price, 700K+ shares, $70M+ a day
  (20-day), today's ADR 3.5%+ (settings.json launch `rank_low_price_min_dollar_vol_20d_millions` 70); group_rank's two
  tradable lines read it. The ranks only: Launches, the lists and the alerts keep their minimums; START DAYS and
  1-EP/GAP keep $100M (two numbers on purpose: told to the user). rank_history (the History test) has no tradable
  test, so `launchbt` cannot measure it.
  - **Tested** (radar-tools `launchbt` on main and on the branch, the Dec 24 close): no theme or industry group gains
    or loses ★ Top / Strong; Launches the same 175 rows, no grade changes (the rank number in group_rank_now on 92
    rows, rs_now by 1 on 9). RS: 1,963 -> 1,967 stocks; new: AMC 98, SNAP 92, PURR 43, ONDS 32 (RS 1W-1M 99, RS 1-3M
    53: on LEADERS with the user's boxes, Defense Tech & Drones / Drones, Mid level), CIFR 23 (RS 1W-1M 47), RDW 16,
    PATH 6, CTVA 4, STLA 3, AUR 2; lost: RXRX, QUBT, SVM, HSLV, NEWP, GENB (not tradable, in a theme that now has 4+
    tradable stocks); 181 others move by 1. Themes moving 5+: Alt Asset Managers #53 -> #33 (OWL counts: ranked on its
    4 tradable stocks instead of all 12), Enterprise SaaS #71 -> #87 (PATH), Crypto & Digital Assets #106 -> #93
    (PURR), Defense Tech & Drones #27 -> #38 (ONDS's weak 3 and 6 months), Rare Earths & Critical Minerals #102 -> #94,
    Silver Miners #95 -> #90 (EXK), Optics & CPO #96 -> #101; the other 114 move 0-4. Leader tags, 9 change: UEC Top
    leader of Uranium miners (CCJ Leader), EXK of Silver producers (AYA Mid level), PURR of Crypto Treasuries (BMNR
    Mid level), **PPTA of Critical minerals over ALM** (ALM +38% on the month but 9.35 on $58.7M a day: under the
    $70M, not counted; told to the user as the one tag that gets worse: the fix would be a lower number).
  - **Live checked** (main 328ed61, then picks.yml: launch.json made Dec 27 2:43 PM ET): the same numbers as the test
    (RS map 1,967; ONDS 32 / 99 / 53, CIFR 23 / 47, AMC 98, SNAP 92; Defense Tech & Drones #38 on 6 of 8, Alt Asset
    Managers #33 on 4 of 12; the seven ★ Top / Strong themes unchanged; 175 launches).
  - Not done, told: the low-ADR names (AAPL, MSFT, AMZN) stay without an RS (Claude's advice: they never pass the
    user's ADR box); an "Also stocks with no theme" tick box on LEADERS was offered (the 6 names above), no answer.
- **How the user wanted it told (this session)**: Claude first offered four new tick boxes and kept saying "test
  branch"; the user: "why you saying test we already ahev these filters already in other parts of portal dont we",
  "im not following ti ,i already have thee filters,all you doing making sure those filters available there as well.is
  it live/.". When the user asks for a filter "we already have", reuse + Filter and say so in one line; ask for the go
  once.
- **Open / first to check**: Mon Dec 28 in the session: the EMA filters on LEADERS move with the live price (the
  ranks stay the last close's). Mon Dec 28's evening build: ONDS and CIFR keep an RS, the leader tags of the under-$10
  names (UEC, EXK, PURR, PPTA) and whether ALM reaches $70M a day. No answer yet: the "Also stocks with no theme" tick
  box on LEADERS (TSLA, NFLX and the six that pass the user's boxes: KODK, LUMN, AMPX, RIVN, MFP, UTI). Not built,
  offered: an RS for every liquid stock whatever its ADR (AAPL, MSFT, AMZN; Claude's advice: leave it); a slower "50
  EMA rising" (against 5 or 10 sessions ago), which needs the evening build to save one more number.
- **State at the wrap-up (Sun Dec 27 2026, about 10:20 PM ET, the market closed)**: main 8882a1b + this wrap-up; the
  session branch claude/magical-ptolemy-eyzxoj = main. **Live**: + Filter on LEADERS with the "50 EMA rising" choice
  (a column and a + Filter on every tab), and the under-$10 on $70M+ rule for the group ranks and the RS. **Test
  only**: nothing (test/rank-under10 is merged: it equals main before the HANDOFF commits). **No new agreed reads**:
  tools/examples.txt and tools/expected_reads.txt untouched; no 2-year check run (not needed: no pattern, buy point
  or new rule; the rank change was checked with `launchbt` on main and on the branch). The session's scratch files
  (the page drivers, the two launch_dry copies, the screenshot sent to the user) were not kept.

## Status at the end of the session "Radar: portal privacy (Dec 26)" (Sat Dec 26 2026; session_01PkbDajYEfRB4xAdPsDniWS)

- **Asked**: "should we go private on our portal so not everybody can see? can you see ... anybody was checking our
  portal?" Told: GitHub's traffic for the repo Dec 12-25: 0 views, 0 visitors, no referring sites, 0 stars / forks;
  14,074 clones = our own jobs (a stranger's clone can't be told apart); the page carries noindex; GitHub Pages keeps
  no visitor log, so visits to the portal itself can't be seen. **The user's aim, said later: "down the road this
  portal i want to sell it, or make it subscription based".**
- **LIVE (the user: "lets do step 1" = the test, then "go live"; Sat Dec 26 evening ET): the portal has a second home
  behind a login.** `.github/workflows/portal.yml` ("Portal upload") copies docs/ to the user's Cloudflare Pages
  project on every push to main that touches docs/ (and by hand). **The address is not written in this repo, a commit
  or a log**: it is the secret `PORTAL_PROJECT` + `.pages.dev` (the name was free, no letters added); the two other
  secrets are `CLOUDFLARE_ACCOUNT_ID` and `CLOUDFLARE_API_TOKEN` (permission Cloudflare Pages: Edit only). The login is
  Cloudflare Access in the user's own Cloudflare account (Zero Trust, Free plan): one application "<project> -
  Cloudflare Pages" with two public hostnames (`*.` for the upload copies and the bare address), the policy
  "Cloudflare Pages Preview URLs" (Allow, 1 rule); the user logs in with their email and a code Cloudflare emails.
  The NEWS GAP alert's tap (radar/newsgap.py PORTAL) opens the new address (radar-day.yml hands it PORTAL_PROJECT;
  without the secret it falls back to the old one). The page itself is unchanged (it reads its data from
  raw.githubusercontent.com as before).
- **How a session checks an upload** (the run logs are not readable, and the secrets list and the Pages settings are
  blocked for sessions): each check in portal.yml is a step of its own, read with
  `gh api repos/<repo>/actions/runs/<id>/jobs --jq '.jobs[].steps[] | "\(.conclusion)\t\(.name)"'`: "Missing secret:
  ..." and "The name was taken: ..." are steps that only run when that is true (skipped = fine); "The login is in front
  of the portal" fails the run when a stranger would get the page instead of Cloudflare's sign-in. A step with
  continue-on-error reads "success" from outside even when it failed: the first name check did, and the user was told
  "the name was free" when Cloudflare had added letters (corrected, that project deleted by the user).
  `gh api -X POST .../actions/runs/<id>/rerun` works (used to upload again after the user changed the name).
- **The old address is OFF (the user: "ok lets turn off"; Sat Dec 26 about 8:05 PM ET)**:
  goattrader40-lgtm.github.io/radar-close-snapshots answers 404 and the repo reads has_pages false (checked from the
  session: that host is reachable now). The user set Settings > Pages > Branch to None and saved. **To turn it back
  on** (the backup if Cloudflare or its code email fails; the user asked): the same page, Source "Deploy from a
  branch", Branch main, folder /docs, Save, then GitHub needs some minutes (told: up to about 10, not measured). Not
  the red "Unpublish site" button: the next push would publish again. The last "pages build and deployment" run
  failed as Pages went off: expected, GitHub may mail the user about it.
- **Open (the user's clicks, not done yet)**: (1) done, see above; (2) DONE: only the
  user's email gets a code (the policy's one rule, read from the user's screenshot: Include, Emails, the user's own
  address; action Allow); (3) DONE: the login's length is one month (the user set the
  application's Session Duration from 24 hours to 1 month, Dec 26 evening; Cloudflare notes that a policy or the
  global session can override it: if it still asks about daily, that is the next setting to look at). To open the
  Applications page the user had to choose a Zero Trust plan: Free, $0 a seat, 50 seats, shown as "Current plan" (the
  user saw a line about usage over the free limits and went on before it was read: check the Cloudflare billing page
  once); (4) on the new
  address the browser keeps nothing from the old one: the GitHub key is entered once per device (done on the user's
  computer: a second key "Radar portal 2"; Follow AAPL and Follow TSLA saved from the new address Dec 26 evening,
  maybe only as a test), desktop alerts allowed again. The user wants to check everything before the old address goes
  off ("i have to make sure everything good before turning this off"): Watchlist, Launches, login and Follow checked
  with them; Monday Dec 28's open on the new page is the next check.
- **The user expected a username and a password** ("you told me it would have username and password"; "whole point was
  to have log in with email and pass. anybody now can put email and log in"): Claude had first offered a login screen
  built into the page (username + password), then moved to Cloudflare, whose login is email + code; that was said once
  in a long message and missed. Offered: keep email + code (fits subscribers: one email per person), or a username +
  password screen built into the page (two more secrets). The user: "now tell me what i have to do" -> email + code
  kept. Not settled for good: answer the worry first next time (a stranger can type an email, but only an allowed
  email is sent a code).
- **Told, nothing built** (the three steps): 1 = the new address + login (this, live); 2 = scramble the list files in
  the repo so they are unreadable without the key (free, a rebuild of every job: needed before a first paying
  customer); 3 = the repo private, which hides the code, the rules and these notes: the jobs then cost money (about 900
  job minutes a trading day, Dec 23: Radar day alone 828; about 19,000 a month against 2,000-3,000 free = roughly $100 a
  month at list price) or run on the user's own server (they have two at DigitalOcean, 2 CPUs / 4 GB+: one for a
  practice trading bot, one for real money with the IBKR gateway: use the practice one, never the real one; our need
  is about 2 CPUs / 4 GB / 50 GB, to be measured). Before selling: one user's picks and settings today (a build), a
  data licence (Yahoo / Finviz / Alpaca are for personal use; Alpaca business = a quote, list prices found for others
  $50-$400 a month, not confirmed), a lawyer on selling alerts.
- **Asked, no change: live volume and price "not accurate 1st 10-15 mins"**: the live volume is Yahoo's (ahead of the
  true volume, radar/sipcal.py) and Alpaca's exact numbers come 15 minutes late on the free plan, so the first
  correction lands about 9:55. The fix is Alpaca's paid plan (list $99 a month, a price tracker says the page changed
  in late Nov 2026: the user checks the price in their Alpaca account), then a small change (no wait in sipcal). The
  user has not decided.
- **How the user wanted it told (this session)**: tables and "three steps" were not followed ("didnt really undertsnad
  tbh", "you really confusing me", "you making simple things confusing"); what worked: one click at a time, from their
  screenshot, naming the exact words on the screen. Cloudflare's screens differ from what Claude knew (ask for a
  screenshot before describing a screen). "About 5 minutes" was said for the account; the whole setup took over an
  hour ("you told me 5mins its been over an hr now"): give the whole time, not one step's.

## Status at the end of the session "Radar: themes / groups / sub-themes review (Dec 26)" (Sat Dec 26 2026; session_01PkbDajhbEBpWHcsFKHvUN1)

- **Asked: "how is portal review my portalt themes industry group and sub themes"** (after the day's theme work went
  live). Read on the Dec 24 close: in good shape; 412 of 442 tradable stocks in a theme (the same 30 loners), 7 themes
  with a tier. Three fixes offered as one table: 1) BE has no ranked theme (LIVE, below); 2) the sub-theme lines of the
  23 themes still split automatically by industry name are wrong or leftover: Silver Miners has a line "Gold" (CDE PAAS
  SSRM), Crude & Product Tankers reads "Marine Shipping" / "Oil & Gas Midstream", Medtech "Medical Devices" (18 stocks)
  / "Medical Instruments & Supplies", 47 stocks in "Other lines" over 19 themes (CHKP CVLT, TWLO, AVGO CLS PENG, GLW
  TTMI AXTI TSEM, TEM TXG, CSQR GDS, 7 in Homebuilders): hand lines in radar/theme_lines.json offered for Medtech,
  Tankers, Silver, Genomics, Optics, AI Networking, Semi Test, Enterprise SaaS (sub-theme sections and LEADERS only);
  3) wrong members by business in automatic groups, none tradable: CTAS (top leader) and VLTO in Waste Management, ECL
  and SMG in Paints & Coatings, the dry bulk SBLK GNK SB in Crude & Product Tankers. **2 and 3: no answer, not built.**
  Told with no change: Medtech's Top #4 is ranked on its 5 tradable names (ATRC PRCT ENOV BBNX TNDM: 1 month +6.0%, 3
  months +22.5%; all of Medtech +0.9% / +10.4%), by the Nov 10 rule; 261 of the 442 tradable stocks have no tight
  industry group (the theme is their rank), only 2 industry groups carry a tier; the semis themes are all at the bottom.
- **LIVE (the user: "yes do be thing..." = the test, "this is only for be right ?" -> yes, then "go live"; Sat Dec 26
  about 6:00 PM ET; main 8565bf3; tested first on the session branch claude/nice-rubin-0fwfo1): BE ALSO IN DATA CENTER
  POWER & COOLING, by business.** Its own theme Fuel Cells & On-site Power (BE PLUG FCEL) has only 2 stocks that count
  (FCEL is under the floors), so it has no rank; BE's row read its industry group ("On-site Power & Fuel Cells #144/213
  · #1 of 3 in it"). radar/theme_adds.json "own": "Data Center Power & Cooling": "BE"; radar/theme_lines.json: BE on the
  line "On-site power & engines" (BE INIO EROC GNRC GEV CMI CAT). **The Fuel Cells theme is kept as it is** (first
  offered: drop it; not done because the Dec 1 news read-through, news_chains.json / newsread.py / theme_words.json /
  bellwethers.json, reads that theme); PLUG and FCEL stay there only. Workbook: a sentence on the row "Theme members by
  business".
  - **Tested** (radar-tools `groupsdry` from the branch against the live files): only BE's themes change in stocks.json;
    groups.json identical; Data Center Power & Cooling #81 -> #78/121, 22 -> 23 members, 8 -> 9 tradable, top leader INIO
    -> BE (by the agreed score: 1 month +36.4%, 3.4% over its 50 EMA; its RS is 45, 3 months -27%), INIO a leader; nine
    other themes one place up or down, no tier; Launches the same 174 rows and grades (6 rows another rank number);
    3-SETUPS 109, the start days (BE's group name only), every RS, the industry groups identical. tools/replay.py
    --regress: the same output on the branch as on main. No 2-year check (which theme a stock is in).
  - **Checked live** (about 6:20 PM ET): radar-day `daily` (stocks.json 23:05 UTC): BE "Fuel Cells & On-site Power |
    Data Center Power & Cooling"; picks.yml (launch.json 23:16 UTC) = the dry run's rank rows and 174 launch rows field
    for field; BE's row "Data Center Power & Cooling #78/121 · #1 of 9 in it"; the real portal's ticker search shows both
    themes, no page errors.
- **LIVE (the user, on the 47 "Other lines" stocks: "TTMI, GLW, AXTI, TSEMtheya re optics and cpo where you get your
  stuff from?" -> they stay in Optics & CPO, the question was their line inside it; "so sub theme them correctly please"
  = the test, then "Go live Optics"; Sat Dec 26 about 8:45 PM ET; main a468c07; tested first on the session branch):
  OPTICS & CPO SUB-THEMES BY BUSINESS.** radar/theme_lines.json "Optics & CPO", each company checked on Finviz: Lasers &
  optical modules (COHR LITE AAOI FN POET, and LWLG LASR the weeks they are in the theme), Optical networks & test
  (CIEN VIAV), Optical chips (MTSI SMTC MXL), Fiber, materials & foundry (GLW AXTI TSEM TTMI). It was the automatic
  split: Optical Networking & Photonics (COHR LITE VIAV FN CIEN AAOI) / Semis: AI Connectivity & Interconnect (SMTC MTSI
  MXL) / Other lines (TTMI GLW AXTI TSEM, no top leader). Workbook: a sentence on the row "Business lines by hand".
  Claude's calls, told to the user, not answered: FN with the lasers and modules (it builds them for others), VIAV with
  CIEN, TTMI (circuit boards) a loose fit on its line; the line's name is Claude's wording (the user was asked what to
  call it and said "sub theme them correctly").
  - **Tested** (radar-tools `groupsdry` from the branch against the live files): stocks.json, themes.json, groups.json
    identical; in launch.json only the theme's sub-theme sections change (top leaders COHR / VIAV / SMTC / TTMI); its rank
    #96/121, top leader COHR and leaders as before; Launches, 3-SETUPS, the start days, RS identical (RS 1W-1M and RS
    1-3M 1 point apart on 24 stocks between two builds half an hour apart: not this change). No 2-year check.
  - **Checked live** (about 8:50 PM ET): picks.yml (launch.json 01:49 UTC Dec 27) = the dry run's rank rows and launch
    rows field for field, the four lines with their top leaders. The portal page itself was not opened (it moved to the
    user's Cloudflare address with a login the same evening).
  - **Only Optics & CPO was done at that point** (the rest followed, below): the other 43 "Other lines" stocks are untouched (the table with a line offered for
    each was shown to the user: Homebuilders RKT COMP SITE AOS SGI POOL WHR; Vertical & Financial Software WAY FDS MORN
    PHR OTEX PRGS; Enterprise SaaS BL WIX WK PATH; Genomics TXG TEM ALMR HTFL; AI Networking AVGO CLS PENG;
    Cybersecurity CHKP CVLT; Data Center Builders CSQR GDS ...; those lines are Claude's own wording, not checked on
    Finviz yet).
- **LIVE (the user: "The other themes' sub-themes (43 stocks in "Other lines") not started: waiting for your go tell me do
  it" = the test, then "go live"; Sat Dec 26 about 9:40 PM ET; main a899331; tested first on the session branch): THE
  STOCKS LEFT IN "OTHER LINES", nine themes.** radar/theme_lines.json, each company checked on Finviz; 30 of the 43
  now have a line. The eight themes that were split automatically are now hand themes with the lines the automatic
  split had, plus a line for the leftovers (a hand line needs 2 stocks, the automatic split 3):
  - Cybersecurity (already by hand): CHKP to Network & SASE, CVLT to Data & software security.
  - Homebuilders & Housing: AOS to Building Products & Equipment; Mortgage & real estate services (RKT COMP), Home
    furnishings & appliances (SGI WHR), Landscape & pool supplies (SITE POOL).
  - Vertical & Financial Software: Healthcare software (WAY PHR), Financial data & research (FDS MORN), Software:
    Infrastructure & IT Management (OTEX PRGS).
  - Enterprise SaaS: Software: Finance & Banking (BL WK), PATH to Collaboration & Work Management (with APPN, PEGA), WIX
    alone on Software: Web Presence & Domains (a 1-stock line: its own section, no top leader).
  - Genomics & Diagnostics: TXG and ALMR to Bio Tools & Services, AI diagnostics (TEM HTFL).
  - AI Networking: AVGO to Semis: AI Connectivity & Interconnect, Systems & contract manufacturing (CLS PENG).
  - Data Center Builders & REITs: Data center operators (EQIX DLR IRM CSQR GDS; the line was "REIT - Specialty").
  - Silver Miners: Producers (PAAS AG HL CDE EXK SSRM FSM SVM AYA), Developers & explorers (VZLA NEWP HSLV SA HYMC, and
    SSMR when it is in); it was the split by Finviz's industry label "Silver" / "Gold". Claude's calls, told to the user,
    not answered: AYA a producer (Finviz's text is vague; its Zgounder mine), HYMC a developer (its mine is not producing).
  - Semi Test & Packaging: ESI to Semi Materials & Subsystems.
  - "_fallback" for these themes: a new member takes its line from the repo's industry lists where the line is one of
    them (the Software lists, Bio Tools & Services, Networking Equipment, Semis: AI Connectivity & Interconnect, the three
    Semi lists, China Data Centers -> Data center operators); where the line is a Finviz name (Homebuilders' lines,
    Diagnostics & Research, Engineering & Construction, Silver's two) a new member waits in "Other lines" until it is
    added to theme_lines.json.
  - **Left in "Other lines" (13, no peer inside their theme; their themes untouched)**: IDXX (Medtech), MRNA RPRX
    (Biotech), BEKE TCOM (China Internet), TWLO (AI Software & Data), CPRI (Apparel & Luxury Goods), HIMX (Analog & Auto
    Semis), DEO (Beverages), IRT FRT (Net Lease & Diversified REITs), FNF AXS (P&C Insurance & Brokers: no tradable
    stock, an automatic group whose members change).
  - Workbook: the row "Business lines by hand".
  - **Tested** (radar-tools `groupsdry` from the branch against the live files): stocks.json, themes.json, groups.json
    identical; in launch.json only the "subs" of these nine themes change, no rank, tier or theme-level leader; Launches
    (175 rows), 3-SETUPS, the start days, RS identical. New top leaders of a line: CSQR (Data center operators), AVGO
    (AI connectivity), TXG (Bio Tools), HYMC (Developers & explorers), WAY, FDS, PRGS, WK, TEM, CLS, RKT, WHR, SITE. No
    2-year check.
  - **Checked live** (about 9:50 PM ET): picks.yml (launch.json 02:46 UTC Dec 27) = the dry run's rank rows and 175
    launch rows field for field; 13 stocks left in "Other lines". The portal page itself was not opened (Cloudflare login).
- **Answered with no change**: "what theme is grnd": Internet Platforms #15/121, sub-theme Consumer apps (its top
  leader), #2 of 12, RS 95. "why when i search filter columns in group themes and wl- rs 1m-3m doenst pull up?": the
  column is named "RS 1-3M" and the ⚙ search matches the letters as typed ("rs 1m-3m", "rs 1m", "1m-3m" find nothing;
  "rs 1-3m" or "rs" find it; tried on the live page); the theme and industry tables list groups, so they have no
  add-a-column search (the stock list under a theme has). Offered, no go: a forgiving search ("1m-3m", "1m 3m"). The
  user then: "it shows now".
- **Open / next**: fix 2's two names not done (Medtech's "Medical Devices" / "Medical Instruments & Supplies" lines,
  Crude & Product Tankers' "Marine Shipping" / "Oil & Gas Midstream"): offered at the start, not asked again; the user's
  answer on fix 3 above and on the forgiving column search; point 4 of the session
  before (the 3-month / 1-month group rank: Claude's advice is to leave it) still has no yes or no. First to check: Mon
  Dec 28's evening build keeps BE in both themes and on its line, Optics & CPO's four lines and the nine themes' new lines (a new
  member of a hand theme shows in "Other lines" until it is added).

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
| Portal | docs/index.html, uploaded by portal.yml to the user's Cloudflare Pages address behind a Cloudflare Access login (the address = the secret PORTAL_PROJECT + .pages.dev: never write it in a file, a commit or a log). The old open address https://goattrader40-lgtm.github.io/radar-close-snapshots/ (GitHub Pages) is switched off since Dec 26 2026 (back on: Settings > Pages > Branch main, /docs, Save) |
| Watchlist (nightly) | scanner/run.py → setups/latest.json (1-EP/GAP, 1-UPDAY, 2-POOL; GOB = gap out of base under its own key `gap_base`, Dec 19 2026: no other list or alert reads it); 3-SETUPS right after by scanner/launch.py --watchlist (scanner.yml only; a Follow-button rebuild keeps the evening's setups3) |
| Launches (nightly + picks) | scanner/launch.py → setups/launch.json; the user's picks: setups/picks.json |
| Live alerts (phone, ntfy) | radar/alerts.py (every 5 min, 1 min at the open/close via radar/fast.py), radar/eod_alerts.py (after the close; also the 3-SETUPS Ready list as one text file) |
| Desktop alerts | the portal (docs/index.html) while it is open: launches, breakouts, and every 3-SETUPS trigger |
| 📈 Morning breakouts (portal only) | radar/alerts.py check_morning (any stock, 9:35-10:30 by default); the user's settings and + Filters: alerts/morning.json on main (Alerts tab, Save); the level ticks read setups/resistance.json (evening scan) and radar-data ath.json (ath.yml, Saturdays); replay: radar-tools `morning` |
| Opening ranges (+ Filter "Above ORH" 1min / 2min / 5min) | radar/levels.py from day.py's live updates and minute reads, 9:31 on -> radar-data levels.json (stocks up 2%+) |
| Parabolic shorts (list + alerts, 🔻 Shorts box) | scanner/parabolic.py (a step of scanner.yml, Alpaca, every US stock) → setups/parabolic.json; radar/alerts.py find_para on each list stock's 1-minute chart; the rule: radar/para.py; dry run: radar-tools `paradry` |
| Themes, industry groups and LEADERS | radar/pipeline.py (the themes' own lists T, the co-movement test) with the hand lists radar/theme_adds.json (adds / keep / own = by business), radar/theme_lines.json (sub-themes), radar/industry_groups.json (business lines; keep_ranked), radar/share_classes.json (one company, one count), radar/bought_out.json (cash takeovers); the ranks, tiers and leader tags: scanner/launch.py group_rank → launch.json group_rank; the LEADERS list: the portal only (Watchlist tab) |
| Data branch | `radar-data`: stocks.json, long_bars.json, probe_catalyst.json, alerts.json, gradelog.json |

GitHub jobs: `scanner.yml` (4:40 PM ET: Watchlist + Launches), `picks.yml` "Follow picks" (rebuilds Launches; run it
after a change goes live), `radar-day.yml` (live alerts), `premarket.yml`, `radar-tools.yml` (cmd `catalyst` = the
2-year check → radar-data probe_catalyst.json; cmd `setups3` = the 3-SETUPS check, incl. the Ready opening-range trades →
radar-data probe_setups3.json; cmd `setupsdry` = tonight's 3-SETUPS without saving → radar-data setups_dry.json;
cmd `launchdry SYM ...` = the Launches build with test picks; cmd `long SYM ...` = daily history → radar-data
long_bars.json; cmd `gapbasedry` = the GOB list as a first run would build it → radar-data gapbase_dry.json; cmd
`groupsdry` = the portal build and the launch build of a branch, not published live → radar-data stocks_dry.json,
themes_dry.json, groups_dry.json, launch_dry.json: the test of a theme / group change; cmd `launchbt` = the launch build
and the History test of a branch → launch_dry.json + launch_bt_dry.json, by_tier = launches in a ★ Top / Strong group). The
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
  status bar"). **Dec 26 2026 (LFTO)**: a failed breakout's warning ends on a close back over the top it failed at (LFTO
  Nov 27 over 25.96, failed Dec 1 at 23.97, repaired Dec 2 at 26.21: "lfto never even went below 21 ema or 50 ema how it
  could be end of cycle"), and a stock that still carries the warning rings its breakout over the buy point, tagged.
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

- The ASCENDING TRIANGLE BREAKOUT of a lower flat zone (live Dec 31 2026, NTSK Sep 14): first live alert, the flat_shelf
  field on the list rows from Mon Jan 4, and whether the new touch rule also goes on the top-of-base zone (QNT Dec 17).
- NOTED (the user, Dec 30 2026, QNT Dec 15 / 17: "thats non sense", "keep this noted"): the falling-range alert on a stock
  that has already left its range (the line through a swing high 4 sessions old); check the past alerts first, no go
  yet ["Radar: flat zone breakout, FRVO Dec 15 (Dec 29)", above].
- The WAITED START (live Dec 29 2026: a quiet turn waits up to 10 sessions for its strong day; UTI Dec 14): first live
  alerts Wed Dec 30, the names it gives 3-SETUPS from Wed's evening build, the wait's length (10, Claude's number)
  ["Radar: flat zone breakout, FRVO Dec 15 (Dec 29)", above].
- The flat zone the user's way, ASCENDING TRIANGLE, the tag on every breakout alert and the "3rd touch" heads-up (live Dec 29
  2026): first live alerts Wed Dec 30 and the voice; a touch that stays counted when the zone's bottom rises (no answer);
  POWL; expected_reads.txt 43 lines behind main ["Radar: flat zone breakout, FRVO Dec 15 (Dec 29)", above].
- + Filter on LEADERS, "50 EMA rising", and under $10 on $70M+ a day in the group ranks and the RS (live Dec 26-27):
  first live session and first evening build Mon Dec 28 (ONDS and CIFR keep an RS; the leader tags UEC, EXK, PURR,
  PPTA; ALM at $58.7M a day misses the $70M); open: the user's yes or no on an "Also stocks with no theme" tick box on
  LEADERS (513 liquid stocks are in an industry group only: TSLA, NFLX, KODK ...); offered, not asked for: an RS for
  every liquid stock (AAPL, MSFT, AMZN have none: ADR under 3.5%), a slower "50 EMA rising" ["Radar: LEADERS EMA
  filters (Dec 26)", above].
- Themes by business, the industry lists, one company one count, the LEADERS list, the bought-out list (all live Dec
  26): first evening build Mon Dec 28 (the 122 themes, the "own" names, the 25 second share classes, cable's rank on 4
  companies, the nine bought_out names) and the first live session's follower alerts (they now read real peers); open:
  the user's yes or no on the group rank on 3 months / 1 month (History test a tie, Claude's advice: leave it); Claude's
  own theme calls not confirmed (FRVO in AI Power, ORCL in Neoclouds, AXON in Defense Tech, ANT in AI Software & Data);
  the Ad Tech top leader (LFTO by the rule, the user reads APP); 30 tradable stocks left without a theme; the bought-out
  list is by hand (nothing adds a new deal); thin names (PUBM, APPS under $20M a day) on LEADERS offered, not asked for;
  a quantstats report on a 2-year check offered on Dec 19 and again today, not asked for ["Radar: ready-made GitHub
  tools (Dec 26)", above].
- From the full review (Dec 26): #1 quiet leg 2+ and breakout BACK ON alerts (2-year check first), #3 the news grade, #6 the
  news read-through; Claude's grade track record (gradelog.py) does not adjust for splits (SNDK 8-for-1 reads -87%; gap-down
  C after 20 days shows -5.2%, really -1.1%); the code grade results on the portal; the contract-size test (deal vs
  revenue / market cap) and the buyout labels; headline-only "20-year deal" and foreign-currency amounts in newsread.py;
  offered, not answered: the count of what a $15M a day minimum would add (HSAI Dec 15 / 17), a start day for "a big
  move the day after a small reclaim" (CBRS Dec 16), an "Above 21-day EMA" tick box on the Pre-market scanner; first
  checks Mon Dec 28: a gob3 alert over its high, a warned stock's breakout with the ⚠ tag, news_seen-2026-12-28.json,
  the evening's codegrade_results.json ["Radar: full review (Dec 26)", above].
- Telecom Services split into six business lines, the Telecom theme with CHTR, BCE, RCI and its sub-themes Carriers /
  Cable & broadband, and a group's list with its unranked stocks last as "not ranked" (live Dec 25-26): first evening
  build Mon Dec 28; open: a group's own rank for every stock of its list (the two share classes counting twice: done
  Dec 26, "one company, one count"), the Liberty names in a theme (TSAT: in Space since Dec 29),
  Cruise Lines #13 -> #18 in the dry run not looked into ["Radar: why the Telecom list mixes groups (Dec 25)", above].
- TREND's two boxes (10 / 21 / 50 stacked, Early trend) and its new feeders GOB and Start days (live Dec 26): first live
  session Mon Dec 28; view only, no alerts on the early names.
- GOB (live Dec 25): the gap of the day after the breakout counts (CHTR Dec 8), and a GOB day closes up 5%+ on volume
  over 1x: first evening scan Mon Dec 28 (the 43 held names, CHTR's row, Resistance back on the GOB rows); no gap size.
- The pre-market scans' Alpaca backup (live Dec 24): first real use Mon Dec 28 7:00 AM; the START DAYS numbers (highest
  close of N days, ADR, day change) and 1-UPDAY's five numbers (live Dec 25): the first Save of each to check; open:
  reclaim starts under the highest-close number, Yahoo refusing every request, the stale-day line on the Pre-market tab
  ["Radar: premarket scanner acting up (Dec 24)", above].
- 1-EP/GAP's first 5 sessions for an EP out of a correction, and under $10 on $100M+ a day for 1-EP/GAP, START DAYS and
  the EP / START DAY alerts (both live Dec 25); the Rare Earths & Critical Minerals theme (live Dec 23): first checks Mon
  Dec 28 after the close (two check-ins set); open: XE back on the list by the user's hand add, XE's Dec 18 start day at
  $70M, no lower price limit, the under-50 EP, XE's zone against the user's chart ["Radar: portal health check (Dec 23)",
  above].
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
- Moved to the archive on Dec 26, afternoon (check there before raising one; the "above" in the Telecom Services item
  near the top of this list now means the archive; the TREND boxes item and the GOB (live Dec 25) item under it are from
  "Radar: CHTR missing from EP list (Dec 25)"):
  - BCE 0.70, RCI 0.67, CMCSA 0.61 sit near 0.6 in their groups and can drop out of the rank at an evening build; the
    user has not yet said whether they saw the six Telecom lists ["Radar: why the Telecom list mixes groups (Dec 25)"].
  - GOB: a gap 2+ days after the breakout does not count; the rule behind the GOB tag on the user's TradingView chart was
    not found; no GOB row has its Resistance until the next evening scan ["Radar: CHTR missing from EP list (Dec 25)"].
- Moved to the archive on Dec 26 (check there before raising one; the "above" in the pre-market Alpaca backup item and
  in the 1-EP/GAP first-5-sessions item at the top of this list now means the archive):
  - Seen, not looked into: the RS numbers in launch.json group_rank differ between two builds of the same code on the
    same bars; to propose: stop asking Yahoo after the first failures, a stale-day line on the Pre-market tab ["Radar:
    premarket scanner acting up (Dec 24)"].
  - Two check-ins set in that session for Mon Dec 28 4:55 PM and 4:58 PM ET (the evening scan's 1-EP/GAP rows, the
    under-$10 names); COMP's launch lost its Nov 6 "start" label; CRML, NB, UAMY have no leader tag ["Radar: portal
    health check (Dec 23)"].
  - Seen, not changed: a "touched its buy point" alert a minute after the same stock's breakout alert (XE Dec 24 9:47 /
    9:48); the falling-range rule's 8-ADR depth cap and its skipped 200-day test for a young stock; the pipeline's and
    snapshot.yml's daily-bar readers have no missing-close guard; XE's falling line 10.87 can fire a "BREAKOUT of its
    falling range" on Dec 28 ["Radar: XE alert accuracy check (Dec 24)"; that session was still in progress].
- Moved to the archive on Dec 25 (the "above" in the second-price-source item at the top of this list now means the
  archive):
  - Not pushed, the user's decision: the Nasdaq calls through a browser-like request; to propose: keep the dayfix /
    seconddry / yahoocal test tools, a fuller stock universe (Alpaca's assets + Yahoo's market caps); the CSCO replay
    offered, not answered ["Radar: premarket showing yesterday (Dec 22)"].
- Moved to the archive on Dec 23 (check there before raising one; the "above" in the Yahoo login / QQQ light item
  at the top of this list now means the archive):
  - Start days "Vol" box and the saved start-day numbers (live Dec 21): two choices told to the user, not answered (the
    START DAY alert follows the saved numbers; a saved number re-reads every start day since Nov 1), the "½ day" mark
    ["Radar: start-day RVOL filter (Dec 21)"].
  - tools/replay.py --regress differs from tools/expected_reads.txt (43 lines, from three go-lives of Dec 2-7): the
    doubtful reads to chart-check (DOCU Sep 17-24, Sep 28, Oct 8, Aug 24; VEEV Aug 21) and the user's ruling before
    --regress --write; the chart fallback for radar/movers.py; 5 or 3 read-outs in a packed check ["Radar: weekend
    portal changes + CBRS / GOB list (Dec 20)"].
  - Not built, to propose: the morning catch-up without the volume curves, the Earnings tab's "Today's reactions" day
    from the clock, an early gap at 3% for list names and a 9:21 "possible gap out of base" heads-up, the weekly
    re-run of the edge study ["Radar: MU earnings reaction missing on list (Dec 18)"].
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

