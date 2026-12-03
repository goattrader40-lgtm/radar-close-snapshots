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

## Status at the end of the session "Radar: RNG theme & industry group check (Dec 3)" (Wed Dec 2 ~9:30 PM - Thu Dec 3 2026 ~12:30 AM ET; session_01PkbDaiLsGFpoXJ3B1rdxDA)

- **LIVE (the user's "go live", Thu Dec 3 2026 ~12 AM ET; branch test/business-lines merged into main; radar-day `daily`
  and picks.yml re-run by hand): business lines in themes, RNG's own group, leader at half way.** The user (screenshot of
  Enterprise SaaS, Collaboration & Communications line): "dbx ... not leader.. look 3m/1m/1w"; on RNG "you said it doesnt
  belong there"; "fix whatever is right".
  1. **radar/industry_groups.json**: Software: Collaboration & Communications split by business into Communications &
     Contact Center (RNG ZM FIVN NICE EGHT OOMA) and Collaboration & Work Management (BOX DBX DOCU APPN MNDY ASAN FRSH
     PEGA). **radar/theme_adds.json**: ZM, NICE hand adds to Enterprise SaaS (dry run: NICE joined 0.73, ZM under 0.6, out).
  2. **scanner/launch.py group_rank line_of**: a theme's lines use the stock's tight group, else stocks.json group_home
     (its business line), never "<industry> · other" (was in 14 themes: Enterprise SaaS WIX BSY OTEX FIG, AI Software &
     Data, Fintech & Payments, Medtech ...). Lines still need 3+ stocks (hand lines 2), else "Other lines".
  3. **GR_LEAD = 0.5**: a Leader is at least half the way from the line's middle stock up to the top leader (was a quarter,
     GR_NEAR, still used for laggards). DBX (+1.1% / +4.0% / +7.4% 1W/1M/3M) and DOCU drop to Mid level; BOX top leader,
     APPN leader. Dry run (Dec 2 close): Leaders 712 -> 535, Followers 120 -> 87; HUT/WULF/SHAZ, BE/POWL, GNRC/ITT unchanged.
  Tested: `--regress` identical to main; groupsdry on the test branch (radar-data launch_dry.json); legend and rules
  workbook updated. No 2-year check (a tag).
- **Answered, no change (#5, the user: "should leader determination include 3m advance as well")**: tested on branch
  test/leader-3m (1M + 1W + 0.5 x 3M + the EMA gauge; groupsdry, Dec 2 close): 321 tag changes in 159 lists, 33 new top
  leaders. Good: bounces in 3-month downtrends lose Leader (OKLO +18.1 / -2.4 / -41.9 1W/1M/3M, CDE, MOD, ONTO, NVTS,
  RCUS); bad for tech: one big runner raises the bar (Cybersecurity group: NTSK +101% on 3M, so ZS +51.9% and RPD +59.8%
  drop to Mid; KVYO the same) and VFC (-2.9% on the week, +54.6% on 3M) top of Apparel. The user ("i mainly trade tech
  related names"; "ok agreed"): **not added**; the rule stays 1M + 1W + the 21/50 EMA gauge. Branch test/leader-3m left
  unmerged (not to go live).
- **Not done**: ZM failed the 0.6 test for Enterprise SaaS and its new group (greyed "not moving with it"); EGHT is not
  in the stock list. Only names that pass the test join.
- **First things to check**: tonight's (Dec 3) evening scan: Enterprise SaaS shows the Communications & Contact Center
  line (RNG NICE FIVN) and no "· other" line in any theme; the tags on Launches and the Watchlist follow the half-way
  Leader rule.

## Status at the end of the session "Radar: DIP list empty question (Dec 2)" (Wed Dec 2 ~9:15 PM - Thu Dec 3 2026 ~12 AM ET; session_01PkbDan9ndrFqnF1np7aZq9)

- **Nothing went live.** Questions only, plus one test branch (below). The user: "dont change anything im asking you
  simple questions" (answer in tables, no proposals unless asked).
- **Answered, no change** (Dec 2 close): DIP empty because nothing passed (13 had the dip shape, 4 also in trend, all
  under ADR 4%: TU 3.47, HGV 3.35, JJSF 3.52, CHT); no 1-EP/GAP stock in DIP (DLTR PRCH PGNY FROG ENR in the 5-9 day
  window); 13 EP/GAP stocks also on START DAYS (allowed); an EP/GAP stock is never shown on 1-UPDAY (Nov 21 rule);
  CERT was DIP Nov 13 and 16, REPL Nov 19 and 20 (before the list existed), SG never (its 7-day low came on day 10).
  EP pullbacks as if today's rules then (table to the user): LFTO Nov 25 10 EMA ✓ (READY 9:36, BUY $22.78), EPAM
  Nov 19 21 EMA touch ✓ (buy not proven), PCOR Nov 25 ✓ / Nov 20 ✗ (3 cents), XNCR Nov 20 ✓, KVYO Nov 10 ✓, ENOV
  Nov 20 ✓, AXGN Nov 10 ✗ (never touched the 10 EMA), ZS Nov 25 ✗ (no touch; NEAR only), SLS Nov 25 21 EMA ✗ by 1
  cent (11.91 vs 11.90) but the evening scan's "retest held + 21 EMA" ✓. Label nit (not fixed): the EP pullback file
  says "used" for a 10 EMA touch that came after the play was out / late (SLS, XNCR).
- **The user's read of ZS (agreed, not built): the EP gap retest.** ZS: base Nov 5-20 under the Nov 5 gap down (Nov 4
  low 220.08 / body 223.80 -> Nov 5 high 217.00), top **218.10** (Nov 19); earnings gap Nov 23 (open 238.01, close
  229.24, 8.2x); Nov 25 low 214.54, close 230.86 = the retest of the gap = the buy. The engine missed it: Launches
  read Nov 23 as a "Launch attempt" (14% under the Oct 27 high 267.87, so no retest zone; launched Nov 30); the gap
  out of base alert measured from 267.87 (ZS was on 2-POOL); the EP pullback gap zone is the day before the EP (Nov
  20: 206.20 / 202.73). **Next: the gap retest as a third EP PULLBACKS play** (the user's proposal: "retest of gap ...
  218.11"): level = the highest high of the 10 sessions before the EP day (ZS 218.10), READY on a low back to it (1%),
  BUY on the reclaim, off when the gap fills; a new buy point = the 2-year check first. The user asked whether the
  Nov 25 11:00 15-minute candle is the buy: **not checked** (no intraday bars here; pull ZS Nov 25 1-minute bars).
- **Test only, not for main: branch test/gapdown-base** (the user's "do it" + "ok" to the 2-year check): the gap out
  of a gap-DOWN base (a gap down 10+ sessions back, every high since under it; the gap opens over the gap zone; the
  retest zone base top - gap zone; alerts vgap / vgapz / vgapr; scanner/probe_vgap.py, radar-tools `vgapstudy`;
  its radar-tools.yml swaps 12 `${{ inputs.cmd }}` for `$CMD`: main's file is at GitHub's 21,000-character
  expression limit, a new case needs room). **2-year check (radar-data probe_vgap.json): weak, not recommended**:
  78 gaps (3.2 a month), from the open 14% winners, avg -0.4%, 20 days on -3.4%, vs plain gaps out of a 10-day range
  950, 25%, +2.8%, +3.7%; retest buys 26: 8% winners, median -1R, 81% stopped in 5 days; ~190 base rows a night.
  `--regress` identical to main.
- **Note**: radar-tools `long` replaces long_bars.json's stocks (not a merge); the examples were fetched back (35
  stocks). Every alert job log says "no NTFY_TOPIC: logged, not sent" (phone pushes off; the portal boxes work).
- **Open, the user's call**: the EP gap retest play (above; first ZS Nov 25's 15-minute candles, then "test it" and
  the 2-year check); test/gapdown-base: drop, tighten (10%+ gaps on 3x+, stop under the base top) or heads-up only.

## Status at the end of the session "Radar: LFTO Nov 25 10-EMA pullback (Dec 2)" (Wed Dec 2 2026 ~11 AM - ~9 PM ET; session_01PkbDanPMD8QPDdNqQHJtDx)

- **LIVE (the user's "go live...", Wed Dec 2 2026 ~12 PM ET; branch test/ep-pullback-adr, cherry-picked onto main without its
  test-only file; Launches rebuilt by picks.yml). NOT SEEN ON A LIVE SESSION: first evening list tonight (setups/ep_pullback.json
  rules `e10_floor_adr`, `max_gap_pct` null, rows `adr0`).** **EP pullbacks, three changes** (the user: "did lfto had wedn 25th 10
  ema touch pullback for ep?" ... "we need to fix it"; "1# accepted.. 2# accepted"; "ok add it"; 1.25 ADR: "ok.."):
  1. **No gap cap** for the 10 / 21 EMA pullback plays (was 20%, copied from the morning EP buy, which keeps its own cap).
  2. **The 10 EMA floor = 1.25 ADR under the EP day's close, the ADR = the 20-day ADR on the EP day, fixed** (was a flat 5%):
     no daily close under it since the EP, no buy under it. 1 ADR on the EP day's ADR would still have taken LFTO off (22.77 vs
     its Nov 17 close 22.68); each evening's ADR was rejected (a sliding line): told to the user, they chose 1.25.
  3. **The EP low rule on the 10 EMA play too**: never a trade under the EP day's low since the EP (the evening list: `out`;
     live: radar/epp.py check `off` for both plays; before only the 21 EMA play had it).
  LFTO: EP Nov 13 (18.71 -> open 23.78, +27.1%, low 21.19, close 24.44, ADR 6.84%); Nov 24 evening list: 10 EMA 22.12, floor
  22.35 (main's rules: not on the list); Nov 25 on its 1-minute bars (radar-study raw_lfto_nov25.json.gz): READY 9:36, BUY on the
  9:45-10:00 candle 22.78 (VWAP 22.34), stop 21.90 (4.0%), close 23.76. `--regress` identical to main. Rules workbook rows "EP
  PULLBACKS", "EP pullback BUY"; the page legend of the Watchlist's EP PULLBACKS.
- **NOT DONE: the 2-year study** of the new rules (the user went live before it; offered, ~1 hour): the old study's scripts were
  not kept; its 1-minute data is on radar-study (raw_orh_touch*, raw_epbig = big-gap EP days, raw_eptol), branch
  claude/gifted-mendel-civxei has probe_orh.py / probe_raw.py / history. The +0.70R / +0.62R figures are for the OLD rules.
- **LIVE (the user's "go live", Wed Dec 2 2026 ~6:35 PM ET; main 4c7417f, applied onto main without the test-only history/
  files; Launches rebuilt by picks.yml, then the evening scan re-run by hand: setups/ep_pullback.json made 23:36 UTC). NOT SEEN
  ON A LIVE SESSION: first live morning Thu Dec 3 (PGNY: first touch Dec 2, its continuation morning).** **The 21 EMA EP
  pullback play rebuilt** (the user, from their TradingView charts of HAWK Nov 25 and DLTR Dec 1-2: "as long as gap was intact
  (its only for 21 ema touch)"; "ready- means it touched 21 ema ... 5min candle"; "15min candle i described is buy trigger";
  "lets just apply it throughout the day so we have one rule"; "930 candle itself is buy as well, bcs its kind of continuation
  ... its only for this kind of moves"; "we do only ... 1st touch 21 ema"; "we dont need 2 year check"):
  1. **Gap intact instead of the EP low**: off only on a trade under the close before the EP day (the gap filled). HAWK / DLTR
     had been dropped by the EP-low rule (HAWK Nov 20, DLTR Nov 27).
  2. **In range = a low within 1% over the 21 EMA** (its value at the last close, `epp.TOL21`) **or in the gap zone** (the high
     of the day before the EP day down to its body top, capped at the EP day's low; rows `pc`, `gt`, `gb`).
  3. **READY = the 5-minute candle that touches; BUY = the first 15-minute candle with a higher high than the one before it
     that closes above the last touch candle's close**, at any time of day (a 10:30 cut-off / end-of-day note was built on the
     test branch and dropped). Not the 3:45-4:00 candle. Stop = the lowest low since the first touch (row `tlow`).
  4. **First touch only**: the play = the first touch day and its next morning (row `cont` {date, level}), then `used`. The
     next morning the 9:30-9:45 15-minute candle is a BUY when it is back in the touch zone, makes a higher high than
     yesterday's last 15-minute candle and closes above yesterday's last touch close (`epp.carry21`, yesterday's bars from
     Yahoo `range=5d`, read once a day: alerts.chart_bars_day); otherwise the normal rule that morning.
  Replays (1-minute SIP bars, radar-study raw_dltr_dec1.json.gz): HAWK Nov 25 READY 9:45 (9:40 candle, low 15.87), BUY 10:45
  $16.14 (10:30 candle: 16.23 > 16.02, close > 15.98), stop 15.77; DLTR Dec 1 READY 2:55 PM, BUY 3:45 PM $143.07 stop 141.61;
  DLTR Dec 2 READY 9:35, BUY 9:45 $143.35 (high 143.41 > Dec 1's 3:45 candle 143.09, close > 142.11), stop 141.52. Alerts in the
  ⚡ box's "EP pullback" tab; NEAR (3%) on the Watchlist. No 2-year study (the user). `--regress` identical to main. Rules
  workbook rows "EP PULLBACKS", "EP pullback READY / BUY"; the page legend of the Watchlist's EP PULLBACKS.
- **LIVE (the user's "ok do it go", Wed Dec 2 2026 ~7:30 PM ET; main a2abc13; the evening scan re-run by hand). NOT SEEN ON A
  LIVE SESSION.** **EP pullbacks: (1) every stock on tonight's 1-EP/GAP is checked too** (its EP day there = the row's
  `added`, a stock added by hand with its chosen date included; the newer of that and the whole-market rule's EP day counts;
  row `src` "1-EP/GAP" / "scan"; the scan's log prints what it took and why each 1-EP/GAP stock was not taken). The user: "do
  ep pullback scans ep/gap list? it has to, it doesnt mean it has to take any, it has its own rules". Dry run of the Dec 2
  close: all 51 checked, the same 19 rows as before (no hand adds yet); not taken: 20 with both plays used, 12 biotech, KVYO
  past 30 sessions. **(2) Biotech / pharma included** (`skip_industries` []; the user: "this should be on its scan as well";
  the study had left them out, so its +0.70R / +0.62R hold no biotech). SGRY (a buyout: HealthSpan, Oct 26) stays on the
  list: the user "just ignore sgry ... its not really liquid".
- **LIVE (the user's "go live", Wed Dec 2 2026 ~8:30 PM ET; main 857e865; the evening scan re-run by hand). NOT SEEN ON A LIVE
  SESSION.** **EP pullbacks, three changes** (from the user's reads of ADMA Dec 1-2, PGNY Dec 2, REZI Nov 20):
  1. **21 EMA BUY = the first 15-minute candle that CLOSES above the previous candle's high** ("clear") and above the last
     touch candle's close; a close equal to it is no buy. The next-morning 9:30 candle: a close above yesterday's last 15-minute
     candle's high (was a higher high). ADMA Dec 1: 13:00 closed 13.11 under 12:45's high 13.12 (no; was our BUY), 13:45
     closed 13.05 = 13:30's high (no), 14:00 closed 13.18 over 13.11: BUY at 2:15 PM. ADMA Dec 2: 10:45 candle $13.21. PGNY Dec 2:
     READY 9:50 (the 9:45 15-minute candle), BUY 10:30 candle $35.72 (10:15 only equalled 10:00's high 35.57: the user agreed).
     HAWK / DLTR unchanged. VWAP was offered as a BUY condition and refused ("it still buys without vwap").
  2. **21 EMA + gap confluence**: the 21 EMA and the gap top within 1% (row p21 `conf`): the READY title "... READY - 21 EMA +
     GAP" and the Watchlist's play "21 EMA + gap" (REZI Nov 20: 21 EMA 20.19, gap top 19.99; no buy that day, play done).
  3. **NEAR = within 0.75 ADR** (the EP day's ADR, row `adr0`) over the EMA, both plays (`near_adr`; `near_pct` 3 only without an
     ADR). Study (scanner/probe_near.py on the test branch, radar-tools `raw nearstudy`, radar-data probe_near.json; Aug 18 -
     Dec 2 2026, 165 EP days), 21 EMA: 3% flagged 70 evenings, 49% touched next day, warned 26% of touches; 0.5 ADR 42 / 55% /
     17%; 0.75 ADR 118 / 46% / 41%; 1 ADR 220 / 36% / 60%. 10 EMA: 0.75 ADR warned 49% vs 39% at the same accuracy.
  **Warning, found doing this:** the evening scan re-run by hand at ~8:30 PM ET (01:29 UTC) read bars only to Dec 1 (the log's
  "last": "2026-12-01"; BOX / GTLB "EP day not in the bars") and its push failed (a race), so nothing stale was saved. Don't
  re-run scanner.yml by hand late in the evening; tonight's setups/ep_pullback.json (the 7:15 PM build) got `near_adr` and the
  `conf` flags by hand (e4996c1; GTLB: 21 EMA 47.78, gap top 47.83).
  The user's ADMA Dec 2 "10:30 candle" was their 10:45 (agreed). REZI's next morning (Nov 23, +7%) got no buy: its 9:30 candle
  stayed over the zone (the user: "after 20 november its done").
- **Open**: ENR (EP Nov 17 on the list; the user: "not even ep stock ... it was down day ... maybe yahoo reads wrong";
  Alpaca SIP: Nov 17 open 26.47, close 27.40, +12.4%, 2.8M shares; asked for their screenshot). BSP: the user agrees Nov 24
  invalidated it.
- **Answered, no change**: VWAP as a 21 EMA BUY condition (refused: "it still buys without vwap"); a close equal to the
  previous high is no buy (the user: "i did by my eye so it was equals"); SGRY ignored (a buyout, the user: "ill figure smth
  later"); the next-morning 9:30 rule (the user asked where "close above yesterday's last candle's high" came from: it is the
  same clear rule as the day before, the user: "the way you said makes sense"); PGNY Dec 2 ran away after the 10:30 BUY (the
  user: "went to high"); NEAR is measured from the price (live on the Watchlist, the close in the evening scan and the study),
  not from the day's low (the user asked at the wrap-up; the low only counts for the touch).
- **Test only**: test/ep-pullback-adr also carries history/lfto_nov25.json, dltr_dec1.json, enr_check.json, epp3.json (the
  minute-bar requests), scanner/probe_near.py and the radar/study.sh `raw nearstudy` case (the NEAR study): never for main.
- **Open, the user's call**: ENR (above, waiting for the screenshot); a buyout filter for the EP pullbacks (SGRY; the user:
  later); the 2-year study of the new EP pullback rules (above, not done). No new reads for tools/expected_reads.txt.
- **Answered Thu Dec 3, no change: NEAR from the day's low is worse; keep 0.75 ADR from the close** (the user: "check see .75
  adr from low is better?", then asked my recommendation: keep). The study (probe_near.py "... low" lines on the test branch,
  radar-data probe_near.json; Aug 17 - Dec 1 2026, 167 EP days), 21 EMA: from the close 119 evenings flagged, 46% READY next
  day, 41% of touches warned; from the low 303 / 30% / 67%; at the same catch (0.5 ADR from the low, 43%) still 35% vs 46%.
  10 EMA: close 93 / 30% / 49%, low 265 / 18% / 84%. If more catches are ever wanted: 1 ADR from the close (225 / 36% / 60%),
  not the low.
- **First checks (Thu Dec 3)**: PGNY's continuation morning (9:30-9:45 candle back in the zone, closing over Dec 2's last
  15-minute high and last touch close); GTLB READY titled "21 EMA + GAP"; the Watchlist's NEAR at 0.75 ADR; the first live
  READY / BUY on the clear rule; tonight's evening scan writes `near_adr`, `conf` and `src` itself (Dec 2's file was patched
  by hand); the scan log lists the 1-EP/GAP stocks not taken and why.
- **How it went**: long (one working day); the user corrected me several times for not answering the question asked first
  ("answer my question"; biotech "i told you already"; "you didn't even read my adma dec2"). Answer the question in the first
  line, then the details. A late hand re-run of scanner.yml read stale bars (above).

## Status of the session "Radar: context size question (Dec 2)" (Wed Dec 2 2026 ~5:15 PM ET -; session_01PkbDakKbfo6AXi2m2e2FPw; in progress)

- **LIVE (the user's "go test it and go live...", Wed Dec 2 2026 ~6:40 PM ET; branch test/software-groups merged into main;
  radar-day `daily` re-run by hand so tonight's stocks.json carries it). No "Software · other" catch-all on the Groups list.**
  The user: "is there even a name software other industry group ... they should belong to real industry group or sub group
  ... check classification business line ... come up with real solutions". Why 131 stocks sat there: 89 already had a hand
  line but fail the co-movement test (0.6, 120 sessions; Nov 3 rule, kept), 42 had none.
  1. **radar/industry_groups.json** (all 131 checked online: business, filings, Yahoo / Finviz industry; IBD unreachable):
     moved U -> Ad Tech (ads ~71% of revenue), TDC -> Cloud & Data, MTLS -> 3D Printing, YMM -> China Internet, VIA, IIIV ->
     Vertical, RXT -> IT Consulting, BRUN, IOND -> AI Cloud hosting, DCBO -> HR & Payroll; listed APP TTD LFTO (Ad Tech), AUR
     KDK PONY (Robotaxi), GLBE PTRN (E-commerce), ANT CRNC (AI Apps), ARQQ (Cyber), BTQ (Quantum), DLB, KC, OCTV, OPFI, OPRA
     RUM, BMBL, ASUR, DJCO SMRT TUYA, BRAI RMNI; new lines Software: Infrastructure & IT Management (OTEX PRGS NABL), ATMs &
     Retail Checkout Tech (DBD NATL VYX), Travel Tech & Online Travel (NAVN BKNG EXPE ABNB TRIP MMYT); a hand list named like
     a Yahoo industry adds to it (Electronics & Computer Distribution: INGM PLUS CDW NSIT CNXN SCSC; Financial Data & Stock
     Exchanges: NIQ RDVT). Left out of the hand lists: MGRT, MTC (they take their Yahoo industry), PAYO (cash buyout).
  2. **stocks.json `group_home`** (radar/pipeline.py home_of / home_line): the business line even when the stock is not in
     the tight group (also under $500M or short history). **Portal** (docs/index.html): r.grp = group || group_home (the
     Groups list, the drill, the Industry column); r.grk = the old key for ranks / tiers / roles. In its group's list such a
     stock is greyed and tagged "not moving with it", outside Strength, Rank and levels. Ranks, tiers, alerts, Launches
     unchanged (dry run: 0 tight-group changes; none of the new names passes the test yet).
  Tested: dry run (radar-tools groupsdry): Software stocks with no line 131 -> 1 (PAYO); all stocks in a "· other" row 1,978
  -> 108; page with the dry data: Cybersecurity list 26 stocks (13 greyed "not moving with it"), 0 page errors (the usual
  pm_event.json 404 only); `--regress` identical to main. Rules workbook row "Loose stocks". Themes untouched (membership is
  the co-movement test; not asked to force names in).
- **LIVE (the user's "go live...", Thu Dec 3 2026 ~1 AM ET; branch test/new-themes merged into main; radar-day `daily` and
  picks.yml re-run by hand): 3 new themes** (radar/pipeline.py T). The user: "maybe these 130 needs to have their own themes,
  maybe we havent covered all in our themes"; "do it all". Found by a pack search among the stocks with no theme (dip_bars to
  Nov 20, 120 sessions, market removed, each 0.6+ with the rest), the business checked: **Small-cap Chips & Chip IP** (XSD;
  AIP PDFS ACLS AMBQ AOSL ASX ADEA; BHE, HLIT moved with it, left out), **Vertical & Financial Software** (IGV; FDS MORN APPF
  QTWO BLKB VEEV PRGS AGYS PHR SSNC), **Future Mobility (Robotaxi & Air Taxi)** (ARKQ; JOBY ACHR WRD PONY; QS, SOUN left
  out). Dry run (groupsdry, full data): chips strength 0.64, #66/103, AMBA auto-added 0.62, ACLS top leader; vertical
  software 0.54, #39, 10 auto-adds (VERX TYL NCNO INTA LSPD WAY MCO SPGI ACIW BILL), VERX top leader; mobility 0.51, #103,
  all four 0.60-0.65, ACHR top leader. Rejected as coincidence: LII WSO DBD; TOWN EG OTIS ATR ...; FDS with CNA RNR GDDY.
  `--regress` identical to main. Every other theme is now ranked of 103 (was 100).
- **LIVE (the user's "go live", Thu Dec 3 2026 ~2 AM ET; branch test/more-themes merged into main; radar-day `daily` and
  picks.yml re-run by hand, but its GUARD kept the list: the evening bars read the Dec 1 close, so Launches carries the new
  themes' ranks and tags from the Dec 3 evening scan; the Groups & Themes tab has them now): 9 more themes and hand adds** (radar/pipeline.py T, radar/theme_adds.json). The user: "check other
  industries ... good adr ones, see what we have missed"; "all do it". Pack search on the 561 tradable stocks with no theme and
  no tight group (ADR 3.5%+, $700M+, $20M+ a day, banks skipped; dip_bars to Nov 20), the business checked. Dry run (full
  data, groupsdry): Coal (CNR BTU HCC) 0.70 #99/112, HCC top leader; RVs & Boats (THO PATK BC + WGO auto) 0.66 #33, PATK;
  Power & Grid Contractors (IESC FLR TPC CTRI MWH AGX + ECG LGN PRIM auto) 0.62 #60, TPC; Aerospace Supply Chain (CRS ATI
  VSEC HXL WWD HWM LOAR AIR GE HEI SARO) 0.47 #23, WWD; AI Drug Discovery (RXRX ABSI SDGR ABCL GENB) 0.48 #31, SDGR; Dental
  (ALGN NVST XRAY) 0.57 #51; Meat & Protein (PPC JBS TSN SFD + CAG auto) 0.54 #54, TSN; Senior Care & Post-acute (BKD SNDA
  PNTG ENSG) 0.50 #62, ENSG; Fintech Lenders & BNPL (UPST SOFI PGY AFRM) 0.47 #97, AFRM (kept on the user's "do it you tell
  me": same medium band as the others; my quick search gave 0.68-0.79, the build's test is stricter). Hand adds: Gold Miners
  OGC RGLD TFPM DRD SKE AAUC joined (+ CGAU NG AUGO auto); did not pass 0.6, left in their groups: EGO, BWXT MIR (Nuclear),
  SITM DIOD CEVA (Small-cap Chips), LASR (Optics; LWLG auto-joined). `--regress` identical; themes ranked of 112.
- **Answered, no change**: the start-of-session context (~107K of 400K): ~83K is the built-in tools, connectors and system
  prompt of every cloud session; the repo's share is ~2K (CLAUDE.md). Claude Docs is built in, not a connector the user can
  turn off. An earlier "~70K" figure given to the user was wrong.

## Status of the session "Radar: add ticker to EP/GAP by hand? (Dec 2)" (Wed Dec 2 2026 ~5:15 PM ET -; session_01PkbDaiFxqRZ1Wo8EVTy3dH)

- **LIVE (the user's "go live. a", Wed Dec 2 2026 ~5:30 PM ET; branch test/ep-add-by-hand, commit 10e568f). First run:
  the next evening scan.** **Add on 1-EP/GAP by hand.** The user: "i thoguht i have option to add ticker to ep/gap
  manually" (there was none: only the x since Nov 14, and Follow on Launches), then "all rules applys to it, after i add i
  would choose the date of ep as well". docs/index.html: an Add box (ticker + EP day) shown on 1-EP/GAP only; saves
  setups/picks.json `added_lists` {"1-EP/GAP": {symbol: {date, at}}} with the Follow key; a note under it "Your adds: X
  from <day>: waiting for the evening scan" until the scan, then "not added: why" on the scan that refused it. picks.yml
  gate: such a save rebuilds nothing. scanner/run.py `hand_adds` (after the evening's days, once per Add: state
  `hand_done` keyed symbol|at, written to latest.json `hand_adds`): the chosen day is the gap day (low, pre-gap close,
  under50 when it closed under the 50 EMA), NO test to get on (read: "all rules" = the rules to stay on; told the user,
  not contradicted), the stay-on rules replayed day by day (`ep_exit`, the same function the scan's own EPs now use);
  not added when one fires, already on the list, out of range, or no bar that day; a date after the last close waits.
  The x still removes it; an Add after an earlier x puts it back (hand_at later than the x's at). Not in the EP pullback
  list (launch.py reads the scan's EP hits only). Tested on dip_bars (to Nov 20): main vs branch identical lists and
  state over 25 days; AAON Nov 10 added (gap +13.9%), AAOI Nov 6 not added (closed under 46.89 on Nov 16), ACHC already
  on, a Saturday refused, an x after the add removed AAON. Page: desktop / phone, stand-in GitHub save, 0 errors.
  Rules workbook row "Add on 1-EP/GAP by hand". No Launches rebuild needed (Launches untouched).
- **First check (Thu Dec 3)**: the user's first real Add shows in picks.json added_lists and in latest.json hand_adds.

## Status at the end of the session "Radar: CBRS not in EP list (Dec 2)" (Wed Dec 2 2026 ~4 PM - ~4:45 PM ET; session_01PkbDajTWPrem4g6tanpvpc)

- **LIVE (the user's "go live...", Wed Dec 2 2026 evening; branch test/ep-under-50 merged into main). First run: tonight's
  4:40 PM scan (or the next one).** **1-EP/GAP takes an EP under its 50 EMA when it closes over its 1-month closing high**
  (scanner/screens.py hit `EP-UNDER-50`, settings EP-GAPUP-BREAKOUT `under_ema50_close_high_days` 21; scanner/run.py). The
  user: "if it opens up and closes above 21day ... even its belwo 50 ema still goes to ep/gap"; a) by closes, not wicks
  ("your pick is accurate"); b) it stays on while the gap holds ("as long as its gap hold"). Rules: gap 5%+, 2x+, close up
  5%+, every other standard rule, close over the highest close of the previous 21 sessions; a stock with no 50 EMA yet does
  not count (my call, told to the user). On the list: no 50 EMA removal until its first close over the 50 EMA (row
  `under50`); the pre-gap close still takes it off. Its own hit name, so the EP pullbacks (launch.py reads
  EP-GAPUP-BREAKOUT) are unchanged. CBRS Dec 1: gap +16.0%, 2.6x, close 116.77 = its 21-session closing high, 7% under the
  50 EMA 124.5 (its wick high 120.44 Nov 13 stays the 3-SETUPS buy point). Why it was missing: the standard 50 EMA rule.
  1-year check (dip_bars to Nov 21 2026, told to the user before the go): 7 would have joined (LIF, OUST, TTD, HIMS, ORCL,
  VRDN, KTOS); 6 of 7 gave the gap back within 20 sessions, none ran 20%+ (regular EPs 811: 36% / 30%). `--regress`
  identical to main; page 0 errors. Rules workbook row "1-EP/GAP" (now also names the 50 EMA and 30%-over-the-low rules,
  the Dec 1 open item); the list legend shows the new line once a scan writes the setting into latest.json.
- **LIVE (the user's "ok go live...", Wed Dec 2 2026 evening; branch test/ep-under-50-gap8): that EP under the 50 EMA needs a
  gap of 8%+** (settings `under_ema50_gap_pct` 8; the close up 5%+ as any EP). The user first asked a 10%+ close and a close
  over the 21 EMA; told: the 10% close cut HIMS / OUST (the only two of the 7 that ran 15%+), the 21 EMA changes nothing (all 7
  closed over it); the user: "its gotta gap at least 8% ... 21 ema doesnt make sense", my recommendation 8% gap, normal close.
  The same 7 past cases pass (all gapped 8.3%+); 811 regular EPs unchanged; page 0 errors.
- **Answered, no change**: "why cbrs not in ep list?": Dec 1 passed every 1-EP/GAP test but the close over the 50 EMA (it was
  on 3-SETUPS Ready from START DAYS, base top 120.44; the NEWS GAP and EARLY heads-ups had it). CBRS is NOT added back for
  Dec 1 (the rule reads each new gap day; no back-fill).
- **Test only: nothing waiting for a go.** test/ep-under-50 and test/ep-under-50-gap8 are both on main.
- **Open, the user's call**: nothing asked. The 1-year check is small (7 cases); the replay script was in the session's
  scratchpad, not in the repo. No new reads for tools/expected_reads.txt.
- **First check (Thu Dec 3)**: latest.json settings carry `under_ema50_close_high_days` and `under_ema50_gap_pct`; the
  1-EP/GAP legend names the 8% gap under the 50 EMA; an `EP-UNDER-50` row reads "under the 50 EMA, closed over its 1-month
  closing high" with `under50` true.
- **How it went**: short and clean; the user changed the add-on twice (10% close + 21 EMA -> 8% gap) after seeing the 7
  cases; going live without a separate "test it" step each time (tested on a branch first, told in the reply).

## Status of the session "Radar: theme business lines, Cybersecurity (Dec 2)" (Wed Dec 2 2026; session_01PkbDamVgBqvv6jdi2RyQ77; in progress)

- **LIVE (the user's "test go live", Wed Dec 2 2026 ~4 PM ET; branch test/theme-hand-lines merged into main; Launches rebuilt
  by picks.yml). NOT SEEN BY THE USER ON THE PORTAL YET.** **Business lines by hand for Cybersecurity and Space**
  (radar/theme_lines.json, scanner/launch.py group_rank GR_LINES). The user: "some themes you have done good separating and
  leaders inside the theme based on industry, some you missed example theme cybersecurity"; "you gotta do same for space";
  "what you mean other lines.. whatever the types ... if they have types as you explained 1-2-3-4 then go like that".
  Why it was missed: 12 of Cybersecurity's 15 stocks sit in one industry group (Software: Cybersecurity) and Space's launch,
  lunar and imaging stocks all in Aerospace & Defense, so the automatic split (2+ industry groups of 3+) saw one line.
  Each hand line is its own: the five tags and its own top leader, 2 stocks are enough, no "Other lines" (a new theme member
  not listed yet goes there until added). Industry ranks, tiers, RS, alerts, Launches untouched.
  Dec 1 closes (dry run): Network & SASE: NET top leader, NTSK leader, ZS mid, PANW FTNT laggards; Endpoint & Identity: SAIL,
  S; CRWD OKTA laggards; Vulnerability / exposure: TENB top leader, RPD follower ($1.2B), QLYS laggard; Data & software
  security: FROG; AVPT mid; RBRK laggard. Space: Launch FLY; RKLB mid; SPCX laggard; Spacecraft & lunar MDA, LUNR; RDW VOYG
  laggards; Satellite communications VSAT; IRDM ECHO mid; ASTS laggard; Earth imaging PL top leader, BKSY follower ($0.8B).
  Tested: `--regress` identical to main; launchdry on the test branch (31 themes split, was 30). No 2-year check (a tag).
  Rules workbook row "Business lines by hand: Cybersecurity, Space"; portal legend "About this list".
- **LIVE (the user's "yes do it" then "go live", Wed Dec 2 2026 ~4:20 PM ET; branch test/theme-hand-lines-2 merged into main;
  Launches rebuilt): the same hand lines for 7 more themes** (radar/theme_lines.json only, no code change). Aerospace &
  Defense: Defense primes (LMT NOC GD HII), Defense electronics (LHX DRS), Commercial aerospace (RTX TDG). Pipelines &
  Midstream: Gas pipelines (WMB KMI DTM), Canadian pipelines (ENB TRP PBA), NGL, gathering & processing (EPD TRGP OKE KNTK
  AM HESM), LNG export (LNG VG NEXT). Small & Mid-cap Biotech: Oncology (COGT RLAY RCUS KURA CGEM CRVS), Immunology &
  infectious (IMVT DNTH CLDX JBIO VIR), Neuro & neuromuscular (PRAX STOK TRVI DYN EWTX). Restaurants: Fast food (MCD YUM QSR
  DPZ), Coffee & fast casual (SBUX CMG). Life Science Tools & CROs: Tools & instruments (TMO DHR A WAT RVTY RGEN BIO), CROs
  (IQV CRL ICLR FTRE). Internet Platforms: Online travel (BKNG ABNB EXPE), Ride-hailing & delivery (UBER DASH LYFT). IT
  Services & Consulting: IT consulting (ACN INFY CTSH), Digital engineering (EPAM GLOB), Business process & CX (G EXLS CNXC),
  IT infrastructure (KD DXC). Dry run Dec 1 top leaders: GD, LHX, TDG; WMB, TRP, KNTK, VG; COGT, IMVT, STOK; DPZ, CMG; RVTY,
  ICLR; ABNB, LYFT; CTSH, EPAM, CNXC, KD. My calls, told to the user: VIR in Immunology & infectious, CRVS in Oncology (the
  repo's biotech list), HII in Defense primes; a 2-stock line of two $2B+ stocks reads top leader + laggard (the rule).
  Merged with the SIBN session's go-live (rules workbook regenerated from the merged make_rules.py).
- **LIVE (the user's "go do it" then "Go live", Wed Dec 2 2026 evening; branch test/theme-hand-lines-3 merged into main;
  Launches rebuilt): Small & Mid-cap Biotech kept whole.** Its members change with the co-movement test (Dec 2: OLMA, IRON,
  DNLI, PTCT in; COGT, EWTX, CRVS, VIR out) and the 4 new ones landed in "Other lines". Added OLMA to Oncology, DNLI to Neuro &
  neuromuscular, a new line Rare disease & hematology (IRON PTCT); and a fallback (theme_lines.json "_fallback", read in
  group_rank): a member not listed takes its line from the repo's biotech lists (radar/industry_groups.json "hand": Oncology;
  Immunology & Inflammation and Vaccines & Infectious -> Immunology & infectious; Neuro & Psychiatry; Rare Disease &
  Hematology), the theme's own list first (EWTX stays Neuro). Dry run Dec 2: 16 of 16 in a line: Neuro STOK top leader, PRAX;
  Immunology IMVT, JBIO follower; Oncology RCUS, OLMA follower; Rare disease IRON, PTCT laggard. Note: the 4:00 PM picks.yml
  rebuild of the first go-live ran at the close with half-filled Dec 2 bars (Cybersecurity 9 of 15 stocks): rebuilt 4:28 PM,
  all complete; don't rebuild Launches exactly at 4:00 PM.
- **Open**: a new member of the other 8 themes lands in "Other lines" until it is added to theme_lines.json. The automatic
  split's "Other lines" (Neoclouds, Data Center Power ...) is kept as it was. Casual Dining left alone (one type).

## Status of the session "Radar: GMAB buy points and alerts since Oct 28 (Dec 2)" (Wed Dec 2 2026; session_01PkbDakMeTZEaPAUFQqFQrp; in progress)

- **LIVE (the user's "go live..", Wed Dec 2 2026 evening; branch test/tight-close-high fast-forwarded onto main; Launches
  rebuilt by picks.yml). NOT SEEN ON A LIVE EVENING YET.** **Tight at the base top** (scanner/launch.py follow(), the tight
  block; radar/eod_alerts.py; radar/alerts.py). The user, on GMAB: "dont i get a heads up/or status for 30nov and dec1st that
  its tightening up at base high"; "whatever the day is highest close, and on right side either 1 or 2 or 3 days start
  tightening up at base top"; "tight means literally tightening on price and plus near at base high!!!! it advanced until nov
  27th, then 2 days tightening"; "i need at least 2 days"; "whenever it breaks base high then its another buy point".
  1. **Tight days are measured against the base's HIGHEST CLOSE** (from the base top's day to today; whichever day made it),
     not the wick high: closes within 0.85 ADR under it (tight_near), bodies 0.5 ADR or less, the day's move under half an
     ADR, stacked as before. **The evening's close within half an ADR of the highest close** (L tight_close_last 0.5; the
     user: "cai too far from highest closing ... almost 1adr away", "rpd october 6 choppy plus base high way above": CAI Oct 20
     2026 0.54 ADR, RPD Oct 6 0.63: no). Without a base top (a pattern pivot only) the old rule as before.
  2. **The count starts after the advance**: a day with a higher high, low and close right after another such day is still
     advancing (GMAB Nov 25 -> 27). MY reading, told to the user: one such day after a flat day stays tight, which keeps the
     agreed RPD Oct 21, SMCI Jul 27 2023, ARM Apr 16.
  3. **2+ days**; the "no drifting down" check (VEEV Aug 20-25) from 3 tight days when measured on the highest close (GMAB
     Dec 1 closed 1.2% under Nov 30 and is tight); with no highest close, from 2 as before.
  4. **Buy point = the tight days' high** when the next buy point is the base top (GMAB Dec 1: 58.04), then the base high
     (59.97) is the next one; a lower flag line or pattern pivot stays the buy point (pattern "Tight days' high (N days)";
     launch.json rows `tight_high`, `tight_close_high`; `tight_level` = the base high as before). Status "Tight at the base
     top: 2 days stacked near its highest close 57.89, buy over the tight high 58.04, then the base high 59.97".
  5. **End-of-day alert** "GMAB tight at the base top: 2 tight days stacked near its highest close $57.89: buy over the tight
     high $58.04, then the base high $59.97 ...". **Live**: the break of the tight high is "an entry in the base (still leg N),
     the base top is next", like a flag line.
  GMAB (the case): Dec 1 evening tight 2 days, buy 58.04; Dec 2 traded to 59.39 (the 2:45 PM falling-range alert fired too).
  `--regress`: every agreed tight day still tight (new wording; ATRC Sep 1 buy 49.25, CAI Oct 23/26 32.61 instead of the base
  high); new tight days on the examples, checked on charts: ACN Oct 14, SMCI Jul 5 2023, DOCU Oct 12, ARM Apr 15 (good);
  **DOCU Aug 24 and VEEV Aug 21: asked the user, no answer yet**. tools/expected_reads.txt NOT rewritten (the user has not
  agreed the new reads with "add it to the examples"): `--regress` shows these differences until then.
  **NOT DONE: the 2-year check** (a buy point change; offered, the user went live before it). Not changed: the 3-SETUPS ADR
  4% minimum (GMAB 3.45% stays off 3-SETUPS; the user: "its all about having right triggers alert, adr can be fixed anytime").
  Rules workbook: the "tight x2" rows, "Status: others", "After the close".
- **The GMAB read (Oct 28 - Dec 2), for reference**: 1-UPDAY Oct 28 (+28.3%, 5.7x); not on Launches Oct 28 - Nov 11 (first
  on Nov 12 under its Oct 23 launch: why not checked); 3-SETUPS Ready on a bull flag line redrawn lower each night Nov 11 -
  Nov 20 (54.76 -> 51.45), triggered Nov 23 (51.45, close 53.17); flat tops 56.95 / 57.02 (Nov 25 by 6 cents, Nov 27 yes);
  Dec 2 2:45 PM "BREAKOUT of its falling range" $59.41 over 57.96. The alert log keeps only today (no history of past alerts).

## Status of the session "Radar: sortable Gainers tables (Dec 2)" (Wed Dec 2 2026; session_01PkbDaicrCtCjVrxLU3mngj; in progress)

- **LIVE (the user's "go live", Wed Dec 2 2026 afternoon; docs/index.html only, no Launches rebuild needed).** Gainers & losers
  tab: "Gainers by theme" and "Gainers by industry" sort by a click on a column header (the user: "if i want to click in avg
  move i want it to be sort it out ... do it same for both part"): Avg move, Names, Tight up (themes), the theme / industry
  name; first click biggest first (names A-Z), second click reverses; Tickers doesn't sort. No click = the old order (group
  moves, tight up, names, avg move); the "Group moves today" chips unchanged. The headers keep their old column keys (data-ck),
  so saved ⚙ column layouts are kept. Tested in Chromium on Dec 2's data, 0 errors.
- **LIVE (the user's "go live", Wed Dec 2 2026 afternoon; radar/live.py; takes effect from the next Radar day run, the one
  running keeps its code).** The live prices' Yahoo chart fallback now reads today's open from the same daily chart call
  (chart_open: the last daily bar's open, only if that bar is the quote's own day). Why: on Dec 2 around noon Yahoo's quote
  endpoint failed, the 12:10 live.json came from the fallback ("source": "yahoo chart") with no open for any of 2,419 stocks,
  so the Gainers tab's Gap filter (a stock without an open is left out) showed 0 names with the user's gap 0.5% + Above PDH
  (the user: "i putted any gap over .5% and price above pdh ... why it doesnt show anything"). By 2:45 PM the quote endpoint
  was back (3,360 of 3,360 with an open; 85 names). Tested with a fake chart answer and on the page with a simulated
  live.json; a real Yahoo call couldn't be made from the session. The 1-minute opens cache (fill_opens) still runs only on
  the quote endpoint.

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

- The EP gap retest play (the user's ZS read: retest of the gap top 218.10 on Nov 25): check ZS Nov 25's 15-minute candles
  (11:00 the buy?), then "test it" + the 2-year check; and test/gapdown-base (weak 2-year check): drop / tighten /
  heads-up only ["Radar: DIP list empty question (Dec 2)"].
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

