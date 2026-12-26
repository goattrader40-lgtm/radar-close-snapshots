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


## Status at the end of the session "Radar: why the Telecom list mixes groups (Dec 25)" (Fri Dec 25 2026; session_01PkbDakpdv5NotFDv7gQCfY; in progress)

- **Asked (two screenshots of the Groups list "Telecom Services · 41 stocks", sorted by 1M)**: "why they ar emixed up all?why
  they are not incely in different industry and themes?", then "they shows telecom #4.then others shows something
  else....then all in one", then "do it in a right way..... tehy should be in right theme and sub theme if ther eis any..and
  correct indsutry group".
- **Cause**: "Telecom Services" is Yahoo's one industry for cable, the carriers of every country, satellite and spectrum.
  10 of the 41 moved together (the group ranked #4/211: CMCSA BCE VZ CHTR LILAK LILA T LBTYK LBTYA RCI); the other 31 were
  listed there greyed ("not moving with it") while their Group rank cell named the leftover bucket they are ranked in
  ("Fixed & Integrated Telecom · other" #62, "Entertainment · other", "Networking & Communications Equipment · other").
- **LIVE (the user's "do it in a right way" = the test, then "Go live", Fri Dec 25 about 1:20 PM ET; tested first on the
  session branch claude/keen-thompson-kj1ypz; main a20f761)**:
  1. **radar/industry_groups.json** (each of the 41 checked on Finviz): Telecom: US & Canada Carriers (VZ T TMUS BCE RCI
     TU), Telecom: Cable & Broadband (CHTR CMCSA LBTYA LBTYK LBTYB LILA LILAK GLIBA GLIBK), Telecom: Latin America (AMX VIV
     TIMB TEO TIGO TV), Telecom: Europe, Asia & Emerging Markets (VOD CHT SKM KT TLK PHI TKC VEON KYIV SIFY), Telecom: US
     Regional & Fiber (LUMN TDS AD SHEN ATNI IDT ATEX); ECHO GSAT GOGO to Satellite Communications. Claude's own calls,
     told to the user: the Liberty companies with cable (0.66-0.73 with CHTR / CMCSA), GOGO with satellite, LUMN with the
     regional names.
  2. **Themes**: radar/theme_lines.json Telecom = Carriers (T VZ TMUS BCE RCI TU) / Cable & broadband (CMCSA CHTR); Space's
     Satellite communications also lists GSAT. radar/theme_adds.json: Telecom RCI BCE TU CMCSA CHTR (CMCSA was an automatic
     add while cable and the carriers shared one industry group: the business-line rule would have dropped it), Space GSAT:
     each joins the weeks it tracks the theme at 0.6+.
  3. **docs/index.html, a group's own list (every group)**: the stocks outside its rank come last under their own line
     ("Not moving with the group lately · N stocks"), in every order (a column, an added column, Biggest move); their Group
     rank / Heating up cells (the columns the user added) read "not ranked" + the list's name and "—", not the "· other"
     bucket (a stock with a ranked theme keeps the theme's: ECHO, ASTS Space); a business line with no ranked group is not
     greyed row by row, one line says "Not ranked". Every other table keeps the "· other" rank (stockRow _off, offTd,
     DR_ALLOFF, applyLay).
  - **Tested** (radar-tools `groupsdry` from the branch against the live files, both the Dec 24 close): exactly the 41
    stocks changed, no other group's members, no theme's members. Cable & Broadband #3/212 (LILAK 0.73 LBTYA 0.72 LILA 0.71
    LBTYK 0.70 CHTR 0.66 CMCSA 0.61; top leader CHTR; LBTYB, GLIBA, GLIBK outside), US & Canada Carriers #39/212 (VZ 0.78
    T 0.77 BCE 0.70 TMUS 0.68 RCI 0.67; top leader RCI; TU outside); the other four lines no rank (under 3 stocks at 0.6+:
    country and single-stock stories). Grey rows 31 -> 4. Telecom theme: the same members (T VZ TMUS + CMCSA), #20/115, now
    with the sub-themes Carriers (VZ T TMUS, leader VZ) and Cable & broadband (CMCSA); BCE, RCI, TU, CHTR, GSAT under 0.6
    with their theme, waiting. 170 other groups move 1-2 places (one group became two), no other tier changed. Launches:
    the same 174 names; one tier: CHTR's Dec 8 launch "Strong #8/212 Telecom: Cable & Broadband" for "#27/211 Telecom
    Services"; start days, 3-SETUPS, the 50 EMA undercut rows identical. The score rebuilt in the session on Yahoo's
    prices gave the same members before the dry run. Playwright on the live data and on the page merged with main's GOB
    change: the old Telecom list 10 ranked + the line + 31; Satellite Communications "Not ranked · 4 stocks"; Space keeps
    its 4 sections; the other tabs draw; no page errors. tools/replay.py --regress: the same output on the branch as on
    main (main's own output differs from expected_reads.txt in 43 lines: not this change, not looked into). No pattern,
    buy point or alert rule: no 2-year check. Workbook: the Industry groups, Loose stocks and Business lines rows.
  - **Checked live (about 1:35 PM ET)**: radar-day `daily` (stocks.json built 18:21 UTC: the six lines, 6 + 5 ranked) and
    picks.yml (launch.json 18:30 UTC, 174 launches) both succeeded; the numbers are the dry run's. Playwright on the real
    portal (github.io): Cable & Broadband 6 ranked + the line + 3, US & Canada Carriers 5 + TU, Latin America / Europe, Asia
    & Emerging Markets / US Regional & Fiber / Satellite Communications each "Not ranked · N stocks", no "Telecom Services"
    row, no page errors. In the Carriers list the Group rank of VZ, T, TMUS reads "#20/115 Telecom" (their theme, their
    best group: 83.3 vs the group's 82.0), RCI and BCE read the group: the column's own "best group" rule, told to the user.
- **LIVE (the user, after searching CHTR: "i put charter it doesnt show under any theme at all"; A / B offered; "no you can
  have sub theme as we do have for others so we can closely watch" = the test; "Go live", Sat Dec 26 about 8:05 AM ET;
  main 5878e5e): BCE, RCI, CMCSA, CHTR on the Telecom theme's own list** (radar/pipeline.py T: T VZ TMUS BCE RCI CMCSA
  CHTR; radar/theme_adds.json Telecom keeps TU only). CHTR had been on the waiting list (0.43 with T VZ TMUS, 0.6 needed).
  - **Tested** (groupsdry from the branch against live, the Dec 24 close): only CHTR, RCI, BCE get a theme; no industry
    group changes; Telecom T 0.73 VZ 0.77 TMUS 0.66 BCE 0.73 RCI 0.68 CMCSA 0.76 CHTR 0.57 (on the list, not held to 0.6),
    strength 0.63 -> 0.55, rank #20 -> #10/115, top leader CHTR (was CMCSA); sub-themes Cable & broadband (CHTR leader,
    CMCSA) and Carriers (RCI leader, VZ T TMUS, BCE laggard). Seven other themes move, most by one place; Cruise Lines
    #13 -> #18 not looked into; no tier changed. Launches the same 174, start days, 3-SETUPS, the 50 EMA undercut rows
    identical. No replay (no scanner or alert file), no 2-year check. Workbook: the Business lines by hand row.
  - **Checked live**: radar-day `daily` (stocks.json 13:09 UTC) and picks.yml (launch.json 13:15 UTC) succeeded with the
    dry run's numbers; the real portal's Telecom theme shows the two sections with 2 + 5 stocks, no page errors.
  - Not added (told to the user): the Liberty names (strength would go to 0.47), TU (0.35).
  - **Not done / open**: LBTYA + LBTYK, LILA + LILAK and GLIBA + GLIBK are two share classes of one company each and count
    as two stocks in the co-movement test (they hold each other up: 6 ranked cable stocks are 4 companies); TSAT (0.66
    with Space, 213K shares a day) not offered to the Space theme; the user has not yet seen the lists on their portal.

## Status at the end of the session "Radar: CHTR missing from EP list (Dec 25)" (Fri Dec 25 - Sat Dec 26 2026; session_01PkbDaiB1wXfRv6MSD64jHn)

- **Asked (Fri Dec 25, about 12:10 PM ET)**: "why chtr not in ep list?", then "why its not on gob either?". Answered:
  CHTR's closest day, Tue Dec 8 2026, gapped +4.6% (open 167.39 on a close of 160.02; the EP needs over 5%) on 1.77x (2x
  needed), closed +11.5% at 178.39. Its other big days were no gaps (Nov 10 +10.6%, Nov 25 +8.4%, Dec 18 +6.2%). It is on
  1-UPDAY (Dec 18) and 2-POOL (Dec 11). GOB: every test passed but "the base high set 5+ sessions ago": the 20-day high on
  Dec 8 was Dec 7's own high 161.67 (Dec 7 opened 150.61 and traded through the Nov 27 high 156.56).
- **The user's read**: "you got the logic wrong.gob is same as ep its requirement is less than that.. so it was supposed
  to be", "it is clear gob", "gob is simply smaller ep stocks that they dont fit ep but fits gob", a TradingView screenshot
  with a GOB tag on the Dec 8 bar (that tag's rule is not in the script version on branch ccr-c2794d3f-0uvpif: not
  found, the portal was matched to CHTR, not to the script). The session asked "A or B?" several times and the user did
  not follow the wording ("what fix wha tyou talking", "you didnt tell me wha tyou fixing.show in table"): say the fix in
  one before / after table with the stock's dates and prices, first.
- **LIVE (the user's "come on gob is something doesnt fit ep very simple" = the test, then "go live", Fri Dec 25 12:46 PM
  ET; main e34ca4d; tested first on the session branch claude/keen-hypatia-jac8uu): GOB also takes the gap of THE DAY
  AFTER THE BREAKOUT.** scanner/settings.json "GAP OUT OF BASE" day_after_breakout true; scanner/screens.py gap_base:
  when the 20-day high is the day before's own high (1 session old), the gap day still counts if the day before is the
  day that traded through a base high set 5+ sessions before IT, from an open at or under it (a gap that day was that
  day's GOB), and the day before that closed at or under it. The gap day still opens and closes over the day before's
  high and its low stays over it (the real-gap rule, unchanged: the user asked "what if decmeber 8th was withing range of
  decmeber 7th" -> no GOB, now or before). The row's base high is the base's (CHTR: 156.56 of Nov 27), Why ends "the day
  after it broke it" (scanner/run.py), the line to hold stays the low of the day before the gap (146.96). No gap size, no
  volume rule, the exits and every other list, Launches and the alerts unchanged. docs/index.html: the button tooltip,
  the rules box and the list note. Workbook: the GOB row.
  - **Tested** (the session's own download of the bars, 2,679 stocks, the Dec 24 close; gap_base_dry three ways): the
    switch off = the live list (the same 10 shown, 33 held, the same text). On: 22 shown (+ CHTR Dec 8, ANET FLEX ILMN P
    WDC Dec 17, AXON Dec 18, FTAI PRIM RBRK TEM Dec 21, OLLI Sep 22), 54 held, none leaves, no row of the 33 changed; 182
    adds in 120 sessions for 125 (57 more, all "the day after"); 5 more hidden on 1-EP/GAP (FRVO LSCC QNT RBLX VCEL).
    Charts drawn and read (the 12 + 12 older ones): clean gaps over a base CHTR, ANET, ILMN, P, WDC, RBRK, OLLI, LSCC,
    MANH, ZS; weak AXON, FTAI, PRIM (gaps of 1-2%), TEM (closed 66.57, back under its base high 67); failed since PENG,
    COIN, VOYG. Without the 5-session test at all (not built): 35 shown, 399 adds. tools/replay.py --regress: the same
    output as main's. A rehearsal of the list run on a copy: only GOB's files change.
  - **Checked after the rebuild** (scanner.yml lists_only=1 by hand, run 51824119987, main 5b0b78f, 12:51 PM ET):
    latest.json GOB 22 with CHTR ("gap +4.6%, opened +6.9% over its 20-day base high 156.56 (Nov 27), the day after it
    broke it; off under 146.96"), the 10 old rows unchanged, 1-EP/GAP 71, 1-UPDAY 159, 2-POOL 279, 3-SETUPS 121
    identical; state.json 54 held; the TradingView file has CHTR. Page with Playwright on the live files: "GOB (22)",
    CHTR's row, 12 rows "the day after it broke it", the rules box sentence, no page errors.
  - No 2-year check (a list rule), no Launches rebuild.
- **The user after that go live: "tem not a gob at all", "same ftai.not enouhg close above..come on you know rules of
  GOB... SHOW ME GOB RULES", "YOU LOOK LIKE CHANGED SETTINGS WITHOUT MY APPROVAL", "YOU MISSING A LOT,YOU CHANGED IT..GOB
  DAY HAS OT HAVE ENOUGH VOLUME + GAP +PLUST PERCENTAGE CLOSE".** Answered with the rules as a table: GOB never had a
  volume, gap-size or close-% number (Dec 19: "1#no volume requirement", any close over the base high); the day-after
  case let more names reach those loose rules (TEM Dec 21: gap +3.3%, closed +5.2% on 0.93x, back at 66.57 under its base
  high 67; FTAI Dec 21: gap +1.1%, +1.8% on 0.76x). A "shelf under the high" test was offered for TEM (not the user's
  reason, not built). The user sees a GOB day as a smaller EP.
- **LIVE (the user: "if you do 5% change would that help?", "and do volume over 1x", "ok tell me wha tyou doing before
  anything" -> the plan -> "what test?do the change"; Fri Dec 25 1:14 PM ET; main 81fcbbc; built on the session branch,
  rehearsed on a copy, then pushed): a GOB day closes UP 5%+ on VOLUME OVER 1x.** scanner/settings.json "GAP OUT OF BASE"
  close_chg_pct 5, rel_vol_over 1; scanner/screens.py gap_base: the gap day's close vs the day before at or over 5%, its
  volume over 1x the 20-day average (relvol, the 1-EP/GAP measure; a half day is not scaled). Both GOB cases (the first
  day, the day after the breakout). No gap size. Rows carry day_chg_pct / day_rel_vol and Why reads "gap +4.6%, closed
  +11.5% on 1.8x, opened ..." (scanner/run.py). docs/index.html: the tooltip, the rules box (from the settings), the list
  note. Workbook: the GOB row.
  - **Checked** (the rehearsal of the list run on a copy, then the real run: scanner.yml lists_only=1, run 51827562040,
    main b144c51, 1:20 PM ET): GOB 22 -> 14 shown (CHTR, CDNA, KOD, SHAZ, SITM, VIAV, RMBS, WDC, FLEX, MTSI, ANET, ANRO,
    AXON, RBRK), 54 -> 43 held. Off for the close: FTAI +1.8%, PRIM +2.6%, ILMN +2.9%, ATEN +3.4%, OLLI +3.5%, P +4.8%;
    for the volume: TEM 0.93x, SANM 0.86x; held and hidden names off: CDW, MIR, NRG. The four lists identical row for
    row (71 / 159 / 279 / 121), state.json's other keys the same. CSCO Dec 3 (+7.5% on 1.45x) passes both numbers.
  - Small gaps stay with a strong close: AXON +1.7% (+6.3% on 2.2x), RBRK +2.1%, ANRO +2.5%: no gap size (a 3% gap
    minimum was offered with 1.2x and 4%: the user chose 5% and over 1x, no gap number).
  - No 2-year check (a list rule), no Launches rebuild, tools/replay.py --regress not run again (no launch.py change).
- **Asked (Dec 25): "chtr 1st went to which wl in our portal?", "since what they its been on trend wl?", "whats
  requrieemtn for trend wl?". Answered, no change**: CHTR first on 1-UPDAY at the Nov 10 close (+10.6% on 1.4x), 2-POOL
  Nov 13, Launches Dec 8, 3-SETUPS Dec 17-23; on TREND since Nov 17 (the first close with 10 > 21 > 50 EMA: 21 EMA 124.06
  over the 50 EMA 123.33; recomputed, the portal keeps no date), "Up 22d" from Nov 24; the TREND rules as tables.
- **LIVE (the user: "1#add start day there as well,gob as well.. .. for trend wl i need you make box- where i clikc 5 ema
  over 10 10 ema over 21 and 10ema and 21 ema rising, and 50 ema rising as well.it shows stock that not 10/21/50 stacked
  up ,only thing missing is 50 ema not stacked up alignment yet...it would basically shows early trend ones", "when i
  tick i want it to show only those names. then i need you do 2nd box for full trend.so if i tick both it shows all,if i
  tick one of them only shows those", then "Go live... early tren(5/10/21 and 10 21 rising and 50 rising correct)"; Sat
  Dec 26 8:07 AM ET; main e1b95df; tested first on the session branch): the TREND list takes GOB and Start days, and has
  two boxes.** docs/index.html only (no scan, no build, no alert file):
  - trendSrc: GOB (latest.json gap_base) and the Start days table (launch.json start_days, less the user's ✕) feed TREND
    after the five lists (sections GOB, START DAYS; a name on an earlier list keeps that section).
  - Two tick boxes over the table (wl-tr-bar; kept in the browser, radar-trend-view; "10 / 21 / 50 stacked" ticked at
    first; unticking the last one ticks the other): stacked = the list as it was (Up, Turn up, Reclaim, Resting); Early
    trend (earlyOf) = 5 EMA > 10 EMA > 21 EMA, the 10, 21 and 50 EMA rising, the 21 EMA NOT over the 50 EMA; its Trend
    cell reads "Early" on the TREND list only. An EMA rises exactly when the price is over it, so stocks.json's tr (the
    last close's EMAs) is enough: no pipeline change. Live in the session through trendOf, as the Trend.
  - **For viewing only**: the TREND triggers keep their own feeders (2-POOL, 1-UPDAY, 1-EP/GAP with a stacked trend);
    no alert, list rule or Launches change. The other readers of the list (the alert tabs, the list filters) read the
    stacked list, with the two new feeders. Workbook: the TREND list row.
  - **Tested** (Playwright on the Dec 24 close, the branch against main's page): stacked 234 for main's 231 (AAON, EEFT,
    MMED from Start days; no GOB name is new: all 14 are on another list), early 59, both 293, no stock in both, the ticks
    kept over a reload; 2-POOL and GOB read as on main (no "Early" there); no page errors. After the merge with main (the
    user's saved 1-UPDAY rule had been applied meanwhile: 1-UPDAY 159 -> 22, 3-SETUPS 121 -> 109) and on the public
    page (github.io, reachable from this session): stacked 217, early 58, both 275, no page errors.
  - Not tested: the boxes with live prices in a session (the market was closed). CHTR's example (early Nov 10-16) was
    recomputed from the closes, not seen on the page.
- **Not covered / open**:
  - The TREND boxes: first live session Mon Dec 28 (the Early names move with the live price); the early and Start days
    names are view only (the user was told; alerts on them were not asked for).
  - No GOB row has its Resistance until the next evening scan (Mon Dec 28): a run by hand does not add it (the 10 old
    rows had already lost it in the morning's runs by hand of the other sessions).
  - GOB has no gap size: AXON +1.7%, RBRK +2.1%, ANRO +2.5% are on with a 5%+ close on volume over 1x; told the user.
  - Only the day right after the breakout counts (a gap 2+ days after it does not); a base high 1-4 sessions old with
    no breakout day before it stays out (QLYS Dec 3, RPD Dec 3, TENB Dec 3 in the "no 5-session test" run).
  - The rule behind the GOB tag on the user's TradingView chart was not found.
- **First thing to check (Mon Dec 28 evening)**: the scan keeps the 43 held names by the rules (GOB count, CHTR's row,
  Resistance on the new rows), and the day's new GOB rows read right ("the day after it broke it" where it applies).
- **How the user wants a fix told (this session)**: the first "A or B?" replies were not followed ("what fix wha tyou
  talking", "not following you", "you didnt tell me wha tyou fixing.show in table"); one before / after table with the
  stock's dates and prices was. "ok tell me wha tyou doing before anything" = the plan first; "what test?do the change"
  = build it, check it, put it live (the checks were run before the push, not asked about). A first test build was
  started on "come on gob is something doesnt fit ep very simple", which was not a clear go: the user later wrote "YOU
  LOOK LIKE CHANGED SETTINGS WITHOUT MY APPROVAL" (the push itself had waited for "go live"). Read back and wait for a
  plain go, as with the TREND boxes ("do you read it right?" -> the table -> "Go live").
- **State at the wrap-up (Sat Dec 26, about 8:30 AM ET, the market closed)**: main = the session branch
  claude/keen-hypatia-jac8uu but for this wrap-up; nothing is only on the test branch. Live: GOB with the day after the
  breakout, close up 5%+ and volume over 1x (14 shown, 43 held, CHTR Dec 8 on; settings.json "GAP OUT OF BASE"
  day_after_breakout, close_chg_pct 5, rel_vol_over 1); the TREND list's two boxes and its feeders GOB and Start days
  (the public page: stacked 217, early 58). No new agreed reads: tools/examples.txt and tools/expected_reads.txt are
  unchanged. No 2-year check, no Launches rebuild in this session. The session's own bars download and its test
  scripts (three GOB runs, the charts, the page drivers) were in its scratch folder only: not kept.

## Status at the end of the session "Radar: premarket scanner acting up (Dec 24)" (Thu Dec 24 - Fri Dec 25 2026; session_01PkbDai1GoQooQ9EtiJfgTA)

- **Asked (Thu Dec 24, 9:27 AM ET, a half day)**: "premarket scanner acting up again".
- **Cause**: Yahoo's 5-minute chart had no bars of Dec 24 until the 9:30 open (at 9:29 it still ended Dec 23 7:55 PM;
  at 9:32 the day's bars from 4:00 AM were there). Both scans stop when Yahoo's bars are empty: the live scanner logged
  "only 0 of 2619 had pre-market data, not saving" at every run from 7:00, premarket.yml ended "only 0 of 2239 came
  back, not saving" at 8:25, 8:40 and 8:47. premarket_live.json stayed the Dec 23 9:25 scan and the graded list Dec 23's
  names (NUAI, MP, KOS). The jobs were on time (the night start worked: the day job began 1:58 AM ET), the closes right
  (Dec 23); live prices 9:30, movers 9:31. Not checked: whether Yahoo's quote had pre-market prices (its login is refused
  from a session), what the 8:45 grading session reported.
- **LIVE (the user's "do it" = the test, then "Go live", Thu Dec 24 about 11:10 AM ET; tested first on the session branch
  claude/peaceful-dirac-2o6824)**: the pre-market scans run without Yahoo's bars.
  - radar/pmlive.py: the "not saving" check comes after all three sources (Yahoo's bars, Alpaca's bars, Yahoo's quote),
    not after Yahoo's bars alone; a stock without Yahoo bars takes its first trade, high, low and volume from Alpaca's bars
    (alpaca_pm_volume returns high and low too). "yahoo_bars" in premarket_live.json = the stocks with Yahoo's bars.
  - radar/pmscan.py (new): the 8:25 / 8:40 scan, moved out of premarket.yml unchanged, plus: under 30% back from Yahoo ->
    the other stocks from Alpaca's bars; "source" in premarket/latest.json says which. premarket.yml calls it and gets
    the Alpaca keys.
  - Test tools: tools/pmdry.py and radar-tools `pmdry DAY HH:MM ...` (its own step: the Run step is at GitHub's 21,000
    character limit, nothing more fits in it) -> radar-data probe_pmdry.json; RADAR_TEST_ASOF / RADAR_TEST_NO_YAHOO_BARS
    in both scripts. Run it the same day (Yahoo's 1-day chart only holds today).
  - **Tested** (`pmdry 2026-12-24 07:00 08:25 09:25`, Yahoo's bars left out, no live quote in a replay = the worst case):
    stocks saved, normal / backup: 745 / 693 at 7:00, 1,144 / 1,077 at 8:25, 1,322 / 1,278 at 9:25 (the save line is 524).
    Same minutes, both sources: the change % identical for 9 of 10, 99% within 0.75 points. 5%+ gappers normal / backup
    / both: 14 / 15 / 14, 14 / 11 / 11, 15 / 14 / 12: Alpaca's price is 15 minutes behind (9:25: NB -4.49% for -5.78%,
    UUUU -4.90% for -5.04%, ASST +4.89% for +5.12%) and thin prints differ (TRVI -8.9% on one trade for Yahoo's +0.4%;
    Yahoo's own BSY +7.6% at 8:20, opened +1.3%). The 8:25 file: 921 stocks for Yahoo's 924, 25 of the 3%+ movers on
    both lists (30 / 27). premarket.yml run by hand from the branch at 11:07: success, source "yahoo", 28 rows (saved on
    the branch only; main's premarket/latest.json is still Dec 23's).
  - No rule, threshold, alert or Launches change: no 2-year check, no Launches rebuild, the agreed examples not
    replayed (no scanner or alert file changed). Workbook: the P1 "Prices" row.
- **Asked (Dec 24 11:45 AM, "and?")**: the two proposals under "Not covered / open" (stop asking Yahoo after the first
  failures; a stale-day line on the Pre-market tab) were offered again: no answer, not built.
- **Asked (Fri Dec 25): "why asts/xe/onds didnt qualify for ep recently". Answered, no change.** ASTS and XE did come on
  1-EP/GAP on Mon Dec 21. ASTS: gap +15.5%, 3.5x, closed 32.83 under its 50 EMA 34.20 by the under-50 rule (over its
  1-month closing high 30.39); off Dec 24 on a close of 27.83 under the pre-gap close 28.12 (the gap given back). XE: gap
  +11.1%, 2.9x, closed 10.39; off Dec 23 on 2 closes under the 50 EMA (9.84, 10.01 for 10.35); back on 2-POOL and
  3-SETUPS Ready Dec 24 (10.75; inner base 11.32). ONDS Dec 21: gap +10.5%, closed 5.15: under $10 and 1.8x for 2x.
  Offered: say which exit was too early; no answer.
- **LIVE (the user's "ok" = the test, then "go live", Fri Dec 25; tested first on the session branch): view-only filters
  on the Start days table.** The user: "i want to be able to filter start day wl. by their rvol that start day, their
  advancement percentage that dya and etc". docs/index.html: a second row "View only" under the two numbers of Dec 21:
  Start day % >= (date_chg_pct), Gap >= %, ADR >= %, tick boxes Over 21D high (date_vs_hc21_pct > 0) and Over the 200 SMA
  (date_vs_200_pct > 0), Clear; kept in the browser (radar-sd-flt); the count and the TradingView download follow. No
  Save, no rule: the list, 3-SETUPS and the START DAY alert are unchanged.
  - **Tested** (Playwright on the Dec 24 list, 142 rows; each count = the count from launch.json): % >= 8 80, % >= 10 50,
    gap >= 5 44, ADR >= 8 11, over 21D high 32, over the 200 SMA 57, with % >= 6 43, with Vol >= 1.5x 23 (the download
    23 tickers); Clear back to 142; a reload keeps the numbers; boxes empty = main's table (142 rows, the same order); a
    390 px screen; 1-EP/GAP still draws; no page errors. Workbook: the Start days view filters row. No scan, alert or
    Launches change: no 2-year check, no Launches rebuild.
  - Not asked: making one of them the list's saved rule (as Vol and the 52-week low are) would touch 3-SETUPS and the
    START DAY alert: explain first.
- **LIVE (the user's "do you follow it?" -> explained -> "and add tee adr% above as well so i can decide myself" = the
  test, then "go live", Fri Dec 25 about 9:45 AM ET; tested first on the session branch): two more numbers of the START
  DAYS list, saved with Vol and the 52-week low (picks.json start_rule {rv, low52, hc, adr}).** The user: "add box where i
  can choose over how many days highest closing.(if i choose 10 day,means it has to close or be at that time above 10 day
  highest closing),if i choose 21 day highest closing then it has to be true that time for liver alert,and endf day tog et
  to wl".
  - scanner/launch.py: list_start_hc (0 = off): the start day closes over the highest close of the N sessions before it
    (start_base, so a reclaim start too); list_start_adr (None = the launch 4%): your ADR number in place of the 4%, on
    the same highest 20-day ADR of the last 63 sessions (list_liquid; a $1T+ company keeps 3.5% unless your number is
    lower). Only while the START DAYS list is read (list_rule), as the two numbers of Dec 21. Rows: date_hc_days (how many
    sessions back the start day's close is the highest close), date_adr_pct (the ADR the rule tests). start_watch [10] =
    the highest close of the last N sessions. radar/alerts.py find_start: the live price over that level, "over its
    10-day highest close $x" in the text. docs/index.html: the two boxes in the top row; the view-only ADR box of the
    morning is gone (moved up); the ADR cell's tooltip shows the tested number.
  - **Tested** (radar-tools `startrule` from the branch, the Dec 24 list, the saved rule then 1x / 20%): as it is 142 rows
    (20 reclaim starts); highest close 10 days 78 (5 reclaim; 64 leave: TSLA, MU, CRWD, COHR, PANW, TREX; 7 stay with a
    later start day: ARM, STX, ALGM, STM, LGN Dec 16 -> Dec 17, WOLF Dec 15 -> Dec 17, ADEA Dec 11 -> Dec 17); 21 days 40
    (0 reclaim); ADR 5% 126 (CALX, CHWY, KMX, IBKR, TREX leave; TSLA stays, $1T+); ADR 3% 159 (17 come: CSCO, IBM, TMO,
    NUE). Typing 10 shows 73 at once (saving: 78, the later days). `startrule same`: main's code and the branch's on the
    same bars = the same launch.json but for the new fields; group_rank's rs / rs_week differ between two runs of the SAME
    code too (run-to-run, not this change; not looked into). tools/replay.py --regress: the same output on the branch as
    on main. The alert with a made-up row: silent at 20.80 under a 21.00 level, fires at 21.10. Playwright on the dry
    list: 131 / 73 / 33 rows for 5 / 10 / 21 days, 127 / 93 for ADR 5 / 6, the Save dialog names all four numbers.
  - Not tested: 3-SETUPS in the dry run (a Follow-picks build keeps the evening's): a name that leaves START DAYS leaves
    3-SETUPS at the next evening scan when it came from it (Dec 24: EYE at 21 days, CALX at ADR 5%). No 2-year check (the
    user's own dial, off until saved; offered, not asked for).
  - Open: reclaim starts follow the highest-close number (at 21 days all 20 go): the user was asked twice whether to
    leave them out, no answer. The user saved Vol 1.2x from the portal at 9:39 AM (20% kept), before this went live.
- **LIVE (the user's screenshot of the START DAYS boxes: "you see these in start days,i want you do same for up days wl",
  "read back before doing anything" -> the read-back -> "a.. ... after doing it show me in table format start days vs
  updays" = the test, "go live as soon as one fix done", "add day change as well... day change %"; Fri Dec 25 about
  10:50 AM ET; tested first on the session branch): your five numbers for 1-UPDAY.** picks.json upday_rule {chg, rv,
  low52, hc, adr}: the up day's % change (4), its volume (1x), its close's % over the 52-week low (30), a close over the
  highest close of N sessions (0 = none), the ADR minimum (4, on the up day's 20-day ADR; a $1T+ company keeps 3.5 unless
  the number is lower).
  - scanner/screens.py upday (the HOTTEST STOCKS test with the numbers; standard() takes adr / low52 next to main's
    low_price of the same day); scanner/run.py: upday_rule_of reads them at each scan; when they changed, upday_recheck
    reads the rows already on the list again (option A): a row's up day becomes its newest day since it came on that meets
    the numbers (an EP gap day does not count, as in the scan), with none it leaves ("under your 1-UPDAY numbers");
    history is read with today's rule, so a few rows move to a slightly later day (ACHC Nov 6 -> Nov 9). Rows carry up_day
    {date, chg_pct, rel_vol, vs_low52_pct, hc_days, adr_pct}; latest.json upday_rule; state.json upday_rule. A run by hand
    on a scanned close writes the 1-UPDAY rows again (upday_patch). docs/index.html: the five boxes over the 1-UPDAY
    table (wl-up-bar), typing filters at once, Save stores the rule. picks.yml: an upday_rule alone rebuilds no Launches.
  - **It applies at the next evening scan, not in minutes** (no live up-day alert; the list is kept day by day). A lower
    number brings no past up day back. 3-SETUPS follows at that scan.
  - **Tested** (radar-tools `updaydry` from the branch, after the merge with main's under-$10 rule; the Dec 24 list, 159
    rows): no number = main's code on a 15-session rebuild (the four lists identical). Saved, rows left / of them moved
    to an earlier up day: day change 6% 102 / 20; highest close 10 days 114 / 10; 21 days 107 / 11; ADR 5% 107 / 10; Vol
    1.5x 78 / 20; "1.2x, 20%, 9 days, ADR 5%" (the numbers on the user's START DAYS screenshot) 77 / 14; no row under its
    numbers but TSLA ($1T+: ADR 4.3% for 5%). Typing shows fewer than saving (68 for 77): saving keeps a row on an
    earlier up day that passes. 3-SETUPS names that came from 1-UPDAY and would leave it: 17 / 19 / 21 / 12 / 36 / 29.
    Playwright on the dry list: 5% 120, 6% 95, 8% 40; Vol 1.5x 70; 10 days 121; ADR 5% 104; the Save dialog names all
    five; the bar only on 1-UPDAY; no page errors. tools/replay.py --regress: the same on the branch as on main.
  - Not done: a 2-year check (the user's own dial; offered). Not tested: a real evening scan with a saved rule (first one:
    the evening after the user's first Save).
- **LIVE (the user: "add that to start days as well", then "come on do 6# as well"; Fri Dec 25 about 11:10 AM ET; tested
  first on the session branch): a saved day-change number for START DAYS.** "Start day % ≥" in the top row, saved with
  the other four (picks.json start_rule chg; 0 = off): scanner/launch.py list_start_chg in start_base (on top of the start
  day's own move test; a reclaim start too), radar/alerts.py find_start (the live change at or over it), docs/index.html
  (the view-only box of the morning moved up; the view row keeps Gap, Over 21D high, Over the 200 SMA).
  - **Tested** (radar-tools `startrule`, the list after the under-$10 rule: 105 rows, the saved rule 1.2x / 20%): no number
    = the live file (start days, launches, laggards, the alert's watch list, 3-SETUPS all the same); 6% saved 87 rows (18
    leave; typing shows 88), 8% saved 59 (46 leave; typing 63); Launches the same. The alert with a made-up row: 8% saved,
    silent at +6.7%, fires at +8.7%. Playwright: 6 / 8 / 10% show 88 / 63 / 38 of 105; the Save dialog names it.
    tools/replay.py --regress: the same on the branch as on main. No 2-year check (the user's own dial, off until saved).
- **Asked (Dec 25): "whats requirement to be considered as start day show in table", then "told you show in table
  format". Answered, no change**: the start-day requirements as a table (the tables in the session; rules/SCANNER_RULES.md
  has them). The user wants such answers as tables.
- **State at the wrap-up (Fri Dec 25 about 11:15 AM ET, the market closed)**: main d6bb85d. START DAYS: 105 rows, the
  saved rule Vol 1.2x and 20% over the 52-week low (the user's Save of 9:39 AM); nothing saved in its three new boxes
  (highest close, ADR, day change). 1-UPDAY: 159 rows, each with its up_day numbers; no upday_rule saved (4%, 1x, 30%,
  no highest-close test, ADR 4%). Checked on the live page with Playwright: START DAYS 6% shows 88 of 105; 1-UPDAY 6%
  shows 95 of 159, 10 days 121 of 159; no page errors. The session's own scan by hand (scanner.yml lists_only=1,
  10:48 AM) ran next to the other session's Watchlist replay of Dec 23-24; the rows on main carry the numbers.
- **On the session branch claude/peaceful-dirac-2o6824 only (NOT on main)**: premarket/latest.json of the 11:07 AM test
  run of Dec 24 (a data file; main's is the scan's own). Every code file is on main.
- **Test tools now on main** (radar-tools, each its own step; they publish to radar-data, the portal reads none):
  `pmdry DAY HH:MM ...` (tools/pmdry.py), `startrule` and `startrule same` (tools/startrule_dry.py -> probe_startrule.json,
  launch_dry.json, probe_startrule_same.json), `updaydry` (tools/upday_dry.py -> probe_upday.json, latest_dry.json).
- **Seen, not this session's**: the RS numbers inside launch.json group_rank (rs, rs_week) differ between two builds of the
  same code on the same bars (sets); a run of scanner.yml by hand on a scanned close writes GOB's rows without the
  "resistance" the evening's launch.py adds (gap_base_patch), until the next evening scan.
- **First things to check**:
  - **Mon Dec 28 from 7:00 AM**: the first pre-market with the Alpaca backup in place (premarket_live.json saved, its
    "yahoo_bars"; premarket/latest.json "source" after 8:25).
  - **The evening after the user's first Save of a 1-UPDAY rule**: the scan's line "1-UPDAY read again with your
    numbers: N left, M moved", latest.json upday_rule, the rows against the numbers, what left 3-SETUPS with them.
  - **The first Save of a START DAYS highest-close / ADR / day-change number**: the Follow picks rebuild (launch.json
    rules list_start_hc / list_start_adr / list_start_chg), the rows against it, the first START DAY alert's text
    ("over its N-day highest close $x").
- **Not covered / open**:
  - Reclaim starts follow the START DAYS highest-close number (at 21 days all of them go): asked twice whether to leave
    them out, no answer.
  - A saved 1-UPDAY rule applies at the next evening scan, not in minutes (told the user); a run of the list step after
    a Save from the portal is not built.
  - The 2-year check of the new START DAYS / 1-UPDAY numbers: offered twice, not asked for.
  - Yahoo refusing every request (errors, not an answer without bars): each stock is retried for 20 seconds, the scan
    would be too slow to help. To propose: stop asking Yahoo after the first failures.
  - The portal does not say that the Pre-market tab shows another day's scan: to propose.
  - First real use: Mon Dec 28 from 7:00 AM (the first scan saved, its "yahoo_bars"; the 8:25 file's "source").

## Status at the end of the session "Radar: portal health check (Dec 23)" (Wed Dec 23 - Fri Dec 25 2026; session_01PkbDai7GiJqxRnKdajEvUM)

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
- **LIVE (the user's "go live", Wed Dec 23 ~12:30 PM ET; tested first on the session branch): the theme Rare Earths becomes
  "Rare Earths & Critical Minerals" with two lines.** The user: "so many supposed to be in rare earth but missing example
  alm", "you can make sub theme there as well for critical minerals and rare earth alm,usar,mp,crml and the one you
  mentioned", "ok. 3 names" (UUUU, UAMY, ALM).
  - radar/pipeline.py T: MP USAR CRML NB UUUU ALM UAMY TMC (UUUU stays in Nuclear & Uranium too); THEME_SMALL_OK NB, UAMY.
    radar/theme_lines.json: Rare earths (MP USAR CRML NB UUUU), Critical minerals (ALM UAMY TMC). radar/theme_words.json:
    the two "Rare Earths" keys renamed. Workbook: the business-lines row.
  - **Tested** (groupsdry on the branch against groupsdry on main, both as of Dec 21): fits MP 0.79 NB 0.77 USAR 0.75 UUUU
    0.74 CRML 0.62 UAMY 0.62 TMC 0.52 ALM 0.43 (the user's pick, not held to 0.6); strength 0.55 -> 0.49; the theme's rank
    112 -> 104 of 116, still thin (1 tradable stock), no tier. 31 of 328 group ranks move 1-2 places; no Top / Strong
    change, no launch added, removed or regraded. The leftover "Mining & Metals" group loses "Turning up" without ALM (it was
    at exactly 50% over the 21 EMA): ALM, BVN, PPTA, SBSW read group not trending. Playwright: Pre-market button (8) with
    the boxes cleared; Groups tab: both lines, 5 of 8 stocks shown (TMC, NB, UAMY not; CRML, NB, UAMY get no leader tag:
    no bars in the scanner). tools/replay.py --regress: no scanner file changed; it prints differences from
    expected_reads.txt that are on main too (not looked into). Alerts not replayed. No 2-year check.
  - **Checked after the Dec 23 evening build (4:50 PM ET)**: the day job handed over at 12:30 PM from the commit with the
    change (a1ff37e), so the build carried it by itself: build.json asof Dec 23; themes.json has the theme with its 8 stocks
    (no "Rare Earths" left); stocks.json: NB, ALM, UAMY and the others read the theme, UUUU both themes; launch.json (Dec 23):
    rank 93 of 116, thin, no tier, lines Critical minerals (ALM, TMC) and Rare earths (MP, UUUU, USAR). Page with
    Playwright on the live files: Pre-market button (8) on the morning's scan, Groups tab both lines (4 stocks shown), no
    errors. Seen, not this session's: build.json "second source (Alpaca) not read this time".
  - **Open**: the first real pre-market with the new theme (Thu Dec 24); CRML, NB, UAMY have no leader tag (no bars in the
    scanner); the alerts were not replayed.

- **Answered Fri Dec 25, no change**: XE's start day Dec 21 not Dec 18 (Dec 18 closed 9.51, under the $10 minimum; a $7
  start-day minimum was looked at on a copy: START DAYS 142 -> 153, 151 more start days May 2025 - Dec 2026, no worse than
  the rest; NOT built: replaced the same day by the under-$10 rule below); CALX Dec 18 (+2.7%, 13.1% over its low: the move and the 52-week-low
  tests); RDDT (no alert Dec 18: the rule was 30% then, 109.97 needed, high 109.10; the table shows Dec 18 since the user's
  20% of Dec 23); KMX was on EP Dec 17 (alert 9:50, list that evening).
- **LIVE (the user's "go live", Fri Dec 25 ~9:55 AM ET; tested first on the session branch): 1-EP/GAP, an EP OUT OF A
  CORRECTION is not taken off by the 50 EMA rule in its first 5 sessions.** The user, XE (EP Dec 21 closed 10.39, 2 cents
  over its 50 EMA; Dec 22 / 23 closed 9.84 / 10.01 under it, over the pre-gap close 9.51; off Dec 23; Dec 24 +7.4%):
  "stocks coming out of correction could act like that", "isnt making zone it broke out of is better criteria", "not more
  than 3 closes under 50 ema even that period", "we are only interested in moves happened right after ep.. after that
  period everything goes by rule".
  - scanner/run.py ep_correction / ep_protected / ep_exit; settings.json lists ep_correction_sessions 5,
    ep_correction_max_closes_below_ema50 3. Out of a correction = the day before the gap closed under its 50 EMA, the gap
    day closes over it. In the 5 sessions after the gap day "2 closes in a row below the 50 EMA" does not take it off while
    every close since the gap day holds the bottom of the zone it broke out of (radar/epp.py base_zone: the 1-month base or
    the gap-down area; none: nothing more to hold) and it has at most 3 closes under the 50 EMA. Nothing leaves sooner than
    before; from session 6 the usual rules. New row fields corr / zone_low / zone_top / zone (latest.json:
    out_of_correction, zone_*), read once for the rows already on the list. The under-50 EP (Dec 2) is unchanged.
  - **A first build went further and was corrected before the go live** (the zone as a lasting exit, the 50 EMA rule
    waiting for 3 closes over it, no time limit: 30 stays ended sooner): the user, "what did you do?".
  - **Tested**: the real step() replayed Jan 13 - Dec 24 2026 (240 sessions, 2,666 stocks), main's code against the
    branch: 577 stays on the list, 29 longer (XE still on; ICLR, FTAI 10 more sessions; the other 26 off 1-5 sessions later,
    about 2% lower, SMCI -14%), 0 sooner; 71.0 -> 71.3 names a day. The evening scan of Dec 24 run on a copy from Dec 23's
    state: the live list + XE, no other difference. tools/replay.py --regress not affected (no launch.py change). No 2-year
    check (a list rule). Workbook: the 1-EP/GAP row.
  - **From the next evening scan (Mon Dec 28)**. XE is off the live list since Dec 23 and does not come back by itself:
    told the user to add it with "Add to 1-EP/GAP", EP date Dec 21. **To check Mon Dec 28 evening**: the scan runs, the
    1-EP/GAP rows carry corr, no row leaves that main's rule would have kept.

- **LIVE (the user's "go live", Fri Dec 25 ~10:20 AM ET; tested first on the session branch): a stock UNDER $10 ON $100M+ A
  DAY counts for 1-EP/GAP, START DAYS and the EP / START DAY alerts.** The user (ONDS Dec 21 2026: the same EP day as XE at
  $5.15; XE Dec 18 at $9.51): "for stocks below $10 maybe we put requirement of $70m daily or $100m daily", "all of them"
  (the list, the table, the alerts), "100 m".
  - scanner/screens.py standard(low_price=True) for the two EP screens only (settings.json standard
    low_price_min_dollar_vol_20d_millions 100); scanner/launch.py heavy_noadr / heavy_low, read by list_liquid (start_base,
    start_watch_of) and ep_watch (at any price; launch.json ep_low_price = its names); radar/alerts.py ep_min_price: the EP /
    POWER DAY, EARLY and gap-day retest alerts skip their live $10 test for those names. Launches, the watch list, 3-SETUPS,
    1-UPDAY, 2-POOL, GOB, EP pullbacks and the pre-market NEWS GAP keep $10. No lower price limit (PLUG 2.23, AMC 2.46 came
    on in the replay): told the user.
  - **XE's Dec 18 start day is still out**: XE trades about $82M a day; told the user, who chose $100M over $70M.
  - **Tested**: step() replayed Jan 13 - Dec 24 2026 against main: 13 more 1-EP/GAP adds (10 stocks, all under $10), nothing
    else. launch.py on the Dec 24 close against main: START DAYS 101 -> 105 (ONDS Dec 18, RIG Dec 18, SKYD Dec 14, BTG Nov
    27), start watch 328 -> 338, ep_watch 116 -> 128, launches the same 174 rows (trend_start: BB, RGTI gain one, COMP loses
    Nov 6), latest.json / ep_pullback.json / ep_days.json identical. alerts.find / find_early on a made-up ONDS row (gap
    +10.5%, 3x): POWER DAY + EARLY with the flag, nothing without it or on main; a $12 stock the same on both.
    tools/replay.py --regress: identical to main's. No 2-year check (a liquidity number). Workbook: two rows.
  - **Checked after the picks.yml rebuild (Dec 25 10:28 AM ET)**: launch.json (Dec 24 close) = the tested build: START DAYS
    105 (ONDS Dec 18 4.68, RIG Dec 18 4.87, SKYD Dec 14 7.74, BTG Nov 27 4.85), start watch 338, ep_watch 128, ep_low_price 18
    names, launches the same 174.
  - **To check Mon Dec 28**: the day's EP / START DAY alerts on the under-$10 names; the evening scan (1-EP/GAP).
- **Also answered Fri Dec 25, no change**: XE on EP (POWER DAY alert Dec 21 9:35 at $10.96, on 1-EP/GAP Dec 21-23, off by
  the 2-closes rule; on EP pullbacks, 2-POOL and 3-SETUPS at the Dec 24 close); ONDS (in a test table as its May 14 2026
  EP at $11.21; on no list now at about $5; Dec 21: gap +10.5%, close 5.15 +10.0% on 1.8x: under $10 and under the 2x
  volume rule, so no EP either way).
- **Live / test only**: everything above is on main; nothing is only on the session branch (claude/bold-mayer-8ld4pq =
  main at the wrap-up). No new agreed reads: tools/examples.txt and tools/expected_reads.txt unchanged.
- **Open**:
  - XE comes back on 1-EP/GAP only by the user's "Add to 1-EP/GAP" with EP date Dec 21 (told twice; not done by Claude).
  - XE's Dec 18 start day stays out at $100M (XE trades about $82M a day; $70M would take it; the user chose $100M).
  - The under-$10 rule has no lower price limit; a 1-EP/GAP name under $10 is read by EP pullbacks like any list name
    (no such name on the list at the Dec 24 close: not seen on a real case).
  - The first-5-sessions rule is not given to the under-50 EP (Dec 2 rule): not asked.
  - The zone of XE's Dec 21 EP: the portal has none (it counts the Nov 24 gap-down area as filled by the Dec 3 high 9.90);
    the user's TradingView chart still draws it ($9.58-9.89). Not looked into.
  - COMP's launch loses its Nov 6 "start" label (an earlier under-$10 start day that failed makes Nov 6 a reclaim start).
  - Rare Earths & Critical Minerals: the first real pre-market with the theme was not checked; CRML, NB, UAMY have no
    leader tag; the alerts were not replayed.
- **After the wrap-up (Fri Dec 25 ~10:50 AM ET; the user: "with new fix it was supposed to be on ep both xe and onds that was
  whole point", "do it come on")**: the two rules went live after the Dec 24 evening scan, so the lists did not show them.
  The user had added XE and ONDS with "Add to 1-EP/GAP" (EP date Dec 21, picks.json 10:46 AM). **Data only, no code**:
  scanner/state.json put back to the Dec 22 evening version (b7c0d51; main 7f14160) and scanner.yml started by hand, so it
  replays Dec 23 and Dec 24 with the live rules and reads the two adds. Dry run on a copy first (run.py with that state):
  1-EP/GAP 69 -> 71 (XE kept from Dec 21 by the first-5-sessions rule; ONDS by the user's add, zone_low 4.68), 1-UPDAY 214,
  2-POOL 281 and GOB 33 unchanged. eod_alerts.py sends nothing (the scan is not today's close).
  **Result (scanner.yml 51809825533, main 9ba45ec, 11:00 AM ET)**: latest.json 1-EP/GAP 71 with XE (from Dec 21, pre-gap
  close 9.51) and ONDS (added by you, zone_low 4.68), both in the TradingView file; 1-UPDAY 159, 2-POOL 279, GOB 10 shown as
  before; launches 174, START DAYS 105, ep_watch 128 as before. **3-SETUPS 128 -> 121**, not from the EP rules: AXON, FSLY,
  KRMN, RMBS, SMCI and UTI were fed by start days that the user's own "Vol 1.2x" save of 9:39 AM took off START DAYS (142
  -> 105; 3-SETUPS had not been rebuilt since); XE is read from its EP day again (Dec 21, no setup yet) in place of its
  2-POOL day (it stays on Launches with its buy point 11.32). Another session's scanner run by hand (1-UPDAY numbers,
  15:48 UTC) ran just before; both finished, the lists above are the final files.
- **First things to check (Mon Dec 28)**: two check-ins are set in this session, 4:55 PM ET (trig_012DB3xr1C8BLnMhTLPJoTJZ:
  the evening scan, the 1-EP/GAP rows' corr, XE) and 4:58 PM ET (trig_01KXYABvSKTUp8jun13f1Ce3: the day's alerts on the
  under-$10 names, the 1-EP/GAP adds "under $10 on $NNNM a day", START DAYS rows under $10).

## Status at the end of the session "Radar: XE alert accuracy check (Dec 24)" (Thu Dec 24 2026; session_01PkbDamLdDzVGfH3b661Quu; in progress)

- **Asked (Thu Dec 24, 10:30 AM ET, a screenshot of 3 XE alerts)**: "see you think these are accurate alerts?", then "fix it now!!!!!
  dont mess antyhing up".
- **Found: the Dec 23 evening scan read EVERY stock's daily bars without Dec 22.** Yahoo served the Dec 22 bar without its
  close from the evening of Dec 22 (the Dec 23 section's open point) and scanner/fetch.py drops a bar without a close. Proof:
  the Launches code on XE's bars without Dec 22 gives the alerts' numbers exactly (base top 10.46 set Nov 23, "22 sessions",
  falling line 11.07 from the Aug 17 high 22.28, EMAs 9.10 / 10.36, ADR 8.65); with Dec 22: buy point **11.32** (inner base,
  the Dec 21 launch day's high), falling line **14.80** (from the Aug 18 high 20.59 through Sep 8's 19.69), EMAs 9.17 / 10.34.
  Every launch was one session short (the Dec 21 launches "1 session"). So XE's 9:47 breakout, 9:48 touch and 10:28
  falling-range breakout had true prices and wrong levels: none should have fired.
- **Repaired on main (data only, no code)**:
  1. **Launches rebuilt on complete bars** (picks.yml by hand, 11:09-11:15 AM ET, main 757bf4e; Yahoo has Dec 22's close
     again): the session counts are right, 49 of 173 launches got another buy point (XE 10.46 -> 11.32, CHYM 34.04 -> 36.94,
     OLLI 99.92 -> 101.10, GNRC 237.99 -> 238.92, ILMN 309.35 -> 241.14, TEM 89.09 -> 73.21 ...), 8 launches went off, 6 came
     on (AMD, APH, BAND, ELMT, HRI, RGTI), 60 of 64 falling lines moved (most by cents; XE 11.07 -> 14.80).
  2. **scanner/state.json put back to the Dec 22 evening version (b7c0d51; main 146637f)**, so the Dec 24 evening scan
     processes Dec 23 AND Dec 24 on complete bars. Tested in the session first: with only that file put back, the replay
     of Dec 23 equals a clean replay on complete bars (1-EP/GAP 71, 1-UPDAY 158, 2-POOL 276 shown) and a two-day run works.
     What the missing day did to the Dec 23 Watchlist: 1-UPDAY 6 wrongly on (ADEA CORT ENTG FLY RKLB ZLAB), 3 missed (FTAI
     IMVT POWI); 2-POOL 25 wrongly on, 5 missed (EWTX GDDY INGM RIOT TNDM); 1-EP/GAP XE wrongly kept. Only scanner.yml's
     gate and scanner/run.py read that file: nothing on the page changes until the evening scan.
  - **Not repaired, right again by themselves with the Dec 24 evening builds**: the Watchlist lists and 3-SETUPS on the page
    (setups/latest.json, launch.json setups3), resistance.json, dip.json, bullflag.json, hve.json, ep_pullback.json,
    ep_days.json (all written by the evening scan only; a mid-day run of scanner.yml would take today's unfinished bar as a
    new day: don't), and the ADR in stocks.json / the close snapshot (XE 8.65 for 8.38).
  - **Left as they are**: this morning's alerts sent on wrong levels (in alerts.json and on the phone). Their keys are used
    for the day: a real breakout of XE over 11.32, OLLI 101.10, CHYM 36.94, GNRC 238.92 or GKOS 279.67 on Dec 24 sends no
    breakout alert. Clearing them (the day job stopped about a minute, as on Dec 22) was offered, not done.
- **LIVE (the user's "Go live", Thu Dec 24 11:44 AM ET; main ddd858f; tested first on the session branch
  claude/confident-fermi-7t9kin, 61acf46)**:
  scanner/fetch.py keeps a bar that has its open, high and low but no close, fills the close from Alpaca's daily bars
  (fill_holes; only a close inside Yahoo's own low-high of the day is taken) and STOPS when a finished session stays without
  a close for more than 5% of the stocks (no list is built on a chart with a day missing; the early-morning safety run
  tries again). scanner.yml's "Download bars" step and picks.yml get the Alpaca keys. Tests: 7 cases in the session on the
  day's real bars (a normal day = main's download for 2,681 of 2,681 stocks; Dec 22 taken away and filled = the full bars;
  no second source = stops; 3 stocks only = left out as before; today's unfinished bar = no stop; a wrong close from the
  source = not used); radar-tools `holetest 2026-12-22` from the branch with the real keys: 2,681 of 2,681 closes filled,
  1 over 0.5% apart (SID $0.53 for $0.5255). No rule, threshold or alert changes: no workbook row, no 2-year check.
  After the go live: picks.yml run by hand through the new reader (11:44-11:50 AM, main 3bcaa8d): 179 launches, no row
  and no falling line different from the 11:15 build (no bar without a close today, so the guard changed nothing).
  radar-tools `holetest DATE` stays as a tool (-> radar-data hole_test.json, nothing reads it). The radar-tools steps that
  download bars without the Alpaca keys stop on a missing session instead of running on it.
- **Seen, not changed**: a "touched its buy point, back under ... not a breakout yet" alert can go out a minute after the
  breakout alert of the same stock (XE 9:47 / 9:48; nothing stops a touch after a breakout the same day). The falling-range
  rule's 8-ADR depth cap lets a 69% drop through when the ADR is 10% (XE 22.28 -> 6.91), and its 200-day test is skipped for
  a stock with under 200 sessions (XE listed Apr 24 2026). The pipeline's and snapshot.yml's own readers of Yahoo's daily
  bars (ADR, 200-day SMA) have the same hole and no guard yet.
- **Checked Fri Dec 25, 8:25 AM ET (the user: "Check tonight's scan"): the Dec 24 evening scan is right.** scanner.yml
  started by the day job 4:30 PM ET through the new reader, saved 4:36 PM (main 668f6a7); scanner/state.json asof Dec 24
  with both days in its log (Dec 23: 44 entries, Dec 24: 17). 1-UPDAY: the 6 wrongly-on names are off, FTAI IMVT POWI on;
  2-POOL: 23 of the 25 off, EWTX GDDY INGM RIOT TNDM on; XE and BRKR were taken off on Dec 23 ("2 closes in a row below
  the 50 EMA") and came back on Dec 24 by the rule ("first close back above the 50 EMA"). Launches: the Dec 21 launches
  "3 sessions"; XE closed 10.75, buy point 11.32 (inner base), 3-SETUPS Ready at 11.32; resistance.json dated Dec 24.
  Yahoo's XE bars: no bar without a close.
- **Seen in that check, told the user, not changed**: XE's falling line for Mon Dec 28 is 10.87 (from the Aug 26 high 20.37
  through the Dec 21 high 11.32; no close over it since), after 14.80 the day before (from the Aug 18 high 20.59 through
  Sep 8): the 90-session window moved one day, Aug 18 fell out and the top became Aug 26. A "BREAKOUT of its falling
  range" alert for XE over 10.87 can fire on Dec 28 by the code as it is.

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

