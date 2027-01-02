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


## Status at the end of the session "Radar: EP/GAP list 1-month high filter, IONW Dec 29 (Jan 1)" (Fri Jan 1 2027; session_01PkbDanMMerwgLAUsQprdGF)

- **Asked**: is there an option on 1-EP/GAP to show only the EPs whose EP day closed over the 21-day highest close or high ("i thoughts
  thats stanart"), and why "IONW" (read as IONQ) Dec 29 2026 shows as an EP. Answer: no option, and no rule of the list: it asks for
  a 5%+ gap, 2x+ and a close up 5%+ (IONQ: +8.2%, 2.1x, +8.4%); only a gap day closing under the 50 EMA must clear the 21-day
  highest close. IONQ closed 32.05 under 36.72, so it has the tag UNDER 21D HIGH (a tag, not a rule: the user's Nov 21 choice).
- **LIVE (the user: "yes do it i can have option to chose ep day closed over 21 day high/close", then "Go live"; Fri Jan 1 2027,
  evening ET): the box "EP day closed over" over the 1-EP/GAP table**: no filter (default) / 21-day highest close / 21-day
  highest high (the wick). Main ec6349e. docs/index.html epOver, epRowOk, drawEpBar; kept in the browser (radar-ep-over). A view filter only:
  the list's rule, alerts, 3-SETUPS, TREND and the Scan buttons are unchanged. New row field ep_day.high_21 (scanner/run.py
  ep_day); the 66 rows of the Dec 31 close got it by hand from long_bars (no scan run), the evening scan writes it from now on.
  Also: the Added picker's "All (n)" follows a box over the table. picks.yml not run: nothing in Launches reads this.
- **Checked** (Dec 31 close, in a browser): 66 rows; highest close 54 (hides IONQ, MRNA, NET, ORKA, DNTH, SAIL, PD, NEO, ANF, ZS,
  FROG, CHYM), highest high 53 (also XE, Dec 21: 10.39 under 10.69); `--regress` the same output as main.
- **LIVE (the user: "Build 200 SMA box", then "Go live"; Fri Jan 1 2027, evening ET): the tick box "EP day closed over 200 SMA"**
  (main 1a4e13b) next to it (off by default; both apply together): the EP day's close against the 200 SMA of that day. docs/index.html ep200,
  ep200Ok (kept in the browser, radar-ep-200); new row field ep_day.sma200 (scanner/run.py details), put on the 66 rows by hand
  as above. A stock too new for a 200 SMA stays shown (XE, FRVO, QNT, HAWK, LFTO). A view filter only. Alone it shows 58 of 66 (hides
  IONQ, HSAI, WOLF, JBL, AVAV, TMDX, APP, WING), with the highest close 47, with the highest high 46.
- **Answered, no change** ("or it has to close over 50 ema anyways?"): the EP day must close over the 50 EMA, except a gap of 8%+ that
  closes over its 21-day highest close (or a stock added by hand); the 200 SMA is not required. All 66 closed over the 50 EMA.
- **Open / first to check**: Mon Jan 4 2027: the evening scan's rows carry ep_day.high_21 and sma200 (else the box says "without this
  number"). On Fri Jan 1 (after the other sessions' scan runs) all 66 rows still had both. **Test only**: nothing. **No new
  agreed reads** (tools/examples.txt and tools/expected_reads.txt untouched). radar-data long_bars.json now holds the 25 example stocks.

## Status at the end of the session "Radar: downtrend watchlist, mirror of TREND for shorts (Dec 31)" (Thu Dec 31 2026 - Fri Jan 1 2027; session_01PkbDajNK7tgH9FnUkY96fP)

- **Asked**: "i have wl for trend, i need exact same for downtrend.mirror of that ... then we will have buy points of those stocks
  as a short, and short sell alerts"; then "i want those ema boucne fails only for ep/gob (mirror ones) ... everything else is
  mirro of ep buys sell side.. and resistance zones,and brekaoutmirros", "plus chart patterns", "Build all of it"; then a
  short alerts tab with EP / Gap and Patterns, the 9:20 and 9:31 gap alerts mirrored for gap-downs, a short watchlist with
  its own sub-lists; "dont add anything else"; "no need 2 year check".
- **LIVE (the user: "Go live"; Fri Jan 1 2027 about 5:45 PM ET, a holiday; main b036728, then scanner.yml lists_only=1,
  81b5343): the short side.** Charts are turned upside down (a price p = K / p) and read by the buys' own code.
  1. Watchlist > **SHORTS** (setups/downtrend.json, scanner/downtrend.py, a step of the evening scan): the mirror of TREND;
     sub-lists GAP DOWN, GAP DOWN BASE, DOWN DAY, 50 EMA LOST, DOWN MOMENTUM. The x = picks.json removed_down.
  2. (Replaced by part 3: the shorts are out of the buy side's alerts and boxes.)
  3. radar/dnshort.py (run by radar/shorts.py since part 3): bounce fails at the 10 / 21 / 50 EMA and the gap zone, only the mirrored EP / GOB
     names (row epm; the 50 EMA is an addition, no buy of this kind exists); resistance zone, bear flag, flat bottom,
     descending triangle (3rd touch a heads-up) and the drop out of the consolidation, every DOWNTREND name. Keys dnr... =
     READY, dns... = SHORT. The portal only, no phone.
  4. **NEWS GAP DOWN** 9:20 (shorts.py find_newsdown, key newsdn) and **EARLY GAP DOWN** 9:31-9:34 (dnshort.early, key earlydn): any liquid
     4%+ ADR stock; phone and portal, several in one check = one alert.
- **LIVE, part 2 (the user: "My main thing is to have ep/gap mirror starts day where we catch new downtrend days...and watch them
  after those and our short/sell points", "Add step 1 and 4..i dont really use portla for trad emanagement", "Go live"; Fri Jan 1
  2027 about 7:35 PM ET; main f489a5b, then scanner.yml lists_only=1, 3a0b1ac): the cycle up to the entry.** No cover alerts.
  5. SHORTS > **START DAYS** (downtrend.py starts_of, row sd): START DAYS mirrored on the user's saved numbers (4%+, 1.2x, 9-day
     close, ADR 5%+, 20%), until the start fails; resistance / pattern / base low shorts also over the 200 SMA. Live **START DAY
     DOWN** (dnshort.start, key startdn, the file's "sw"): Short > Start day, phone and portal. Dec 31 close: 42 names.
  6. SHORTS > **SETUPS** (downtrend.py setups_of, row s3): 3-SETUPS mirrored; a break of its own short point = SHORT (key dnss3,
     Short > Patterns, portal only). Dec 31 close: 90 names (46 Ready, 24 Setting up, 20 Triggered today).
  Replay Dec 3-31: 53 START DAY DOWN alerts, 22 of the 31 start days that held at the close (7 of the 9 missed: the replay's
  minute bars lack the auctions' volume). The 59 other alerts of Dec 31 12:52 PM: the same.
- **Checked**: replay of Dec 3-31 on 1-minute bars (part 1): 325 shorts (about 16 a day, base low breaks not counted), each re-read on
  the plain candles; 56% went 1R+, 58% stopped within 5 sessions (one month, no costs: no proof). GWRE Dec 8: 10 EMA 146.47,
  short 144.45 at 11:00, stop 147.81. Dec 31 12:52 PM old code against new: the 46 other alerts the same; the other
  Watchlist views and the log the same in a browser. **Not run**: a live session, --regress (no buy code changed), the 2-year check.
- **Told to the user**: BLLN Dec 21 (an early example) gives no alert, it is no EP / GOB mirror name; biotech counts here, the EP
  pullback buys leave it out; a short whose candle closed 30+ minutes ago is not sent.
- **LIVE, part 3 (the user: "Fix all of them what you misisng ,i dont want you mess antyhing in this current alert and alert boxes..i
  thought you are creating new tabs for alert for short,and their tabs", "Go live"; Fri Jan 1 2027 about 10:15 PM ET; main d8e2143,
  then scanner.yml lists_only=1, 30e2565): the SHORT SIDE APART.** The rule from now on: nothing short goes into the buy side's
  alerts, boxes, voice or files.
  7. Alerts tab: **Buy alerts | Short alerts**. Buy = the page as it was before any shorts. Short = its own sub-tabs (Start day, EP /
     Gap, Patterns), boxes, mute buttons, pop-ups and voice (docs/index.html, "SHORT ALERTS": SH_BOXES, runShorts, drawShorts).
  8. Its own job **radar/shorts.py** (day.py shorts_once, after the buy side's has sent and published; its own quotes, fast.py
     --shorts) and record, radar-data **shorts.json**. alerts.py and newsgap.py hold no short code any more.
  9. New, the gap day itself (dnshort.gapday): GAP DOWN OUT OF BASE and its 3-minute low (dnsgb, dnsg3), POWER DOWN DAY / EPISODIC
     PIVOT DOWN (dnspw, dnsep), GAP DAY RETEST (dnrgd, dnsgd); the base low moved to the job and waits for the 5-minute
     opening range low (dnsbl); several pattern shorts in one check = one pop-up. The gap-down alerts got the gap-ups' words:
     the 1-month word a ticker, RS / theme / rank, base low, 5% and 3-5% theme split. EARNINGS BREAKDOWN shows in both views.
  Checked: before the shorts against the live page: every tab and every alert filter the same text but the SHORTS button and the two
  new buttons; a played morning: the same buy pop-ups, voice and log. Replay Dec 3-31: 31 EP / power down alerts on 23 stock-days,
  20 closed lower than the alert, -1.8% on average (one month, no costs: no proof).
- **LIVE, part 4 (the user: "i did checked your short watchlsit its not really mirror of ep/gap one.. it has to show its added dates and
  etc..it has to be mirror. ep/gap wl+start day", "Build on test branch", "Go live"; Fri Jan 1 2027 about 11:15 PM ET; main a174011,
  then scanner.yml lists_only=1, 7dd1944): each buy list mirrored in its OWN table with its OWN days.** In the order a stock goes
  through them: START DAYS DOWN (42), EP/GAP DOWN (89), GOB DOWN (21), DOWN DAY (119), POOL DOWN (302), SETUPS DOWN (90), TREND DOWN
  (275 stacked) at the Dec 31 close. Was: one shared table, a stock with the day and reason of the first list it came on (MSTR
  "Oct 30 down momentum", its gap day is Dec 3; BHF Dec 11, its gap day is Dec 7).
  10. downtrend.json row "on" = {START, EP, GOB, DAY, POOL, SETUPS: that list's added day, why, day numbers} (downtrend.py lists_of,
      day_of, nums_of), "support" = the Resistance column mirrored. What the alerts read did not change.
  11. As on the buy side: a stock on EP/GAP DOWN is not shown on DOWN DAY / GOB DOWN, GOB DOWN 4%+ ADR only, every name of a list
      shows (downtrend now or not); the two TREND boxes are on TREND DOWN only. The x takes a stock off that list only (picks.json
      removed_shorts), on TREND DOWN off all (removed_down). The number boxes are view only (the lists use the user's saved buy
      numbers, mirrored); separate saved numbers for shorts: offered, no answer.
  Checked: 274 days on the real candles, 0 wrong; the buy lists and alerts the same. The part 3 replay in full: 32 EP / power down alerts
  on 24 stock-days, 20 closed lower, -1.7% on average.
- lists_only leaves the GOB rows without their Resistance column (the Launches step fills it): put back by hand, each time (parts 2, 3 and 4 too).
- **Open / first to check**: Mon Jan 4 2027: the 9:20 and 9:31 gap-down alerts, the first START DAY DOWN / READY / SHORT, the voice lines, the run time
  with up to 60 more charts a check. **Offered, no answer**: hide under $10 (23 of 270) and ADR under 4% (90 of 270), 1x+ volume on
  base low breaks, a 3:45 PM resistance short, the shorts on the phone. **Test only**: nothing.
  **No new agreed reads.**

## Status at the end of the session "Radar: Watchlist 21 EMA vs 200 SMA filter (Jan 1)" (Fri Jan 1 2027; session_01PkbDamojNVH69mgv7S6YNg)

- **Asked** (on TREND, the + Filter "vs 200 SMA" open): "do we have option hear i can filter 21 ema wheter abvoe 200 sma or others or not?"
  Answer: no. "vs 200 SMA" is the price, "EMA stack" has only the 50 EMA against the 200. Then: "ifwe dont have that
  option 21 ema vs 200 sma build it now".
- **LIVE (the user: "Go live"; Fri Jan 1 2027, main 66c9ce5): + Filter "21 EMA over 200 SMA": Yes / No**, also a column
  (Over / Under): docs/index.html e21s200. Both averages move with the live price in the session; a stock without a 200
  SMA (a new issue) is left out of both. Offered wherever the portal's + Filter is (Watchlist, LEADERS, Launches,
  Gainers, Pre-market, Earnings), not in the morning breakout alert's own filters (MBO_X / alerts.py MORNING_X). A view
  filter only: no list, alert, grade or Launches design reads it. Rules workbook: one line in the LEADERS row.
- **Checked** (the Dec 31 close, against a separate calculation, none wrong or missing): TREND 153 = Yes 131, No 14, no 200 SMA 8;
  2-POOL 218 = 184 / 25 / 9; 1-UPDAY 28 = 21 / 4 / 3. A simulated live session: PWR pushed up 15% went from No to Yes.
- **Open / first to check**: Mon Jan 4 2027: the filter in a real live session. **Test only**: nothing. **No new agreed reads.**

## Status at the end of the session "Radar: NTSK Sep 14 ascending triangle check (Dec 31)" (Thu Dec 31 2026 - Fri Jan 1 2027; session_01PkbDamXY3ugXDVnPvnJFgj)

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
- **LIVE (the user's own rule, checked and read back first: "Go, build triangle rule", then "Go live"; Fri Jan 1 2027 evening ET; then
  picks.yml): the TOP-OF-BASE triangle rule** (scanner/launch.py flat_touches: the FLAT BASE / ASCENDING TRIANGLE tag and the "3rd
  touch" heads-up):
  - "The 1st and 2nd touch, with a real pullback between them (1 ADR+ under the zone), form the zone. After that the zone is formed. Its
    bottom is locked and does not move. Every low between touches must be higher than the one before ... The last low, between the last
    touch and the breakout, counts too." The bottom = the highest close up to the 2nd touch, locked once the base traded within 1.5% of
    its top.
  - BB Dec 1: lows 7.96, 7.99, then 7.71 (Nov 20) = FLAT BASE, no triangle. BB Dec 17: triangle, 11.12-11.59, Dec 3, Dec 8-9, Dec 15-16,
    lows 10.19, 10.30 (before: no tag). Still triangles: FRVO Dec 15, LFTO Dec 14 (zone now 26.21-27.49), QNT Dec 18 (56.15-62.61, now 4
    touches). COHR Nov 30: 5 touches, 239.59-247.36. flat_shelf (NTSK) untouched.
  - Kept, told: the low before the 1st touch is still the first of the lows (LFTO needs it: one real pullback only, 22.99); from the 3rd
    touch on a visit counts without a real pullback (QNT Dec 17; it lets in weak ones, RBLX Nov 27); the 45-session window can still move
    the bottom (65 day-to-day moves, 386 before).
  - Counted (the three lists, about 60 sessions to Oct 23 2026, daily bars, no volume test): touch heads-ups 3.2 -> 2.3 a day, breakouts
    tagged triangle 1.4 -> 1.7, FLAT BASE only 3.1 -> 4.5. `--regress` the same as main. No 2-year check (no buy point).
  - The DOWNTREND short list reads the same function on flipped charts (told after the build, the user's "Go live" was for both): 3rd-touch
    short heads-ups 15 -> 9 (Oct 23) and 16 -> 14 (Sep 25), flat tag 25 -> 30 and 18 -> 25; its rows and other short points the same.
- No "3rd touch" heads-up for a lower zone (not asked).
- **Open / first to check**: Mon Jan 4 2027: launch.json gob_watch and setups3 rows carry flat_shelf (they come from the evening scan,
  not from picks.yml; 0 of 250 had it on Fri Jan 1: Mon evening's scan brings both it and the new touch rule to them); the first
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

- The boxes "EP day closed over" (21-day highest close / high) and "EP day closed over 200 SMA" on 1-EP/GAP (live Jan 1 2027): Mon Jan 4's
  evening scan has to write ep_day.high_21 and sma200 ["Radar: EP/GAP list 1-month high filter, IONW Dec 29 (Jan 1)", above].
- The short side (live Jan 1 2027): first live session Mon Jan 4, and the six ideas offered with no answer yet (under $10, ADR under 4%,
  volume on base low breaks, a bounce column, a 3:45 PM short, the phone) ["Radar: downtrend watchlist ... (Dec 31)", above].
- The ASCENDING TRIANGLE BREAKOUT of a lower flat zone (live Dec 31 2026, NTSK Sep 14) and the locked zone / last-low rule at the top of
  the base (live Jan 1 2027, BB Dec 1 / Dec 17): first live alerts; both reach the list rows and DOWNTREND with the first full evening scan.
- NOTED (the user, Dec 30 2026, QNT Dec 15 / 17: "thats non sense", "keep this noted"): the falling-range alert on a stock
  that has already left its range (the line through a swing high 4 sessions old); check the past alerts first, no go
  yet ["Radar: flat zone breakout, FRVO Dec 15 (Dec 29)", above].
- The WAITED START (live Dec 29 2026: a quiet turn waits up to 10 sessions for its strong day; UTI Dec 14): first live
  alerts Wed Dec 30, the names it gives 3-SETUPS from Wed's evening build, the wait's length (10, Claude's number)
  ["Radar: flat zone breakout, FRVO Dec 15 (Dec 29)", above].
- The flat zone the user's way, ASCENDING TRIANGLE, the tag on every breakout alert and the "3rd touch" heads-up (live Dec 29
  2026): first live alerts Wed Dec 30 and the voice; a touch that stays counted when the zone's bottom rises (no answer);
  POWL; expected_reads.txt 43 lines behind main ["Radar: flat zone breakout, FRVO Dec 15 (Dec 29)", above].
- The portal behind the Cloudflare login (live Dec 26): undecided: scrambling the list files, the repo private (about $100 a month or
  the user's practice server), Alpaca's paid plan for an exact live volume in the first 15 minutes, a login by username and
  password; the Cloudflare billing page to look at once ["Radar: portal privacy (Dec 26)", archive].
- Sub-themes: Medtech's "Medical Devices" / "Medical Instruments & Supplies" and Crude & Product Tankers' "Marine Shipping" /
  "Oil & Gas Midstream" lines, a forgiving column search ("1m 3m") ["Radar: themes / groups / sub-themes review (Dec 26)", archive].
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

