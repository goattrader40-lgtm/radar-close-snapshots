# Handoff: how to work on the Theme & Group Radar

New session: work in this repo (goattrader40-lgtm/radar-close-snapshots) with push access. Start the session with
the repo selected; if it is missing or read-only, tell the user at once (claude.ai/connect-github, or a new session
with the repo selected) before any other work.
Keep the sessions tidy (the user, Nov 3 2026): every session for this portal carries the tag `project:radar` and a
title starting "Radar: " (e.g. "Radar: work session (Nov 4)"). At the start, set them on your own session with the
claude-code-remote tools set_session_tags and set_session_title (get_session with no id gives your session id).
Other projects live in their own repo with their own HANDOFF.md, tag and title prefix.

Read this first in every new session. It is what earlier sessions agreed with the user; the code comments carry the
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

## Status at the end of the session "Radar: SIBN coil alert and pennant read (Dec 2)" (Wed Dec 2 2026 ~11:25 AM - ~4:15 PM ET; session_01PkbDaj8KFA6s37vBYsP1pY)

- **LIVE (the user's "go live", Wed Dec 2 2026 ~3:40 PM ET; branch test/flat-top-pennant merged onto main with the GMAB
  session's tight-at-the-base-top rule; Launches rebuilt by picks.yml). First run: tonight's 4:40 PM scan.**
  1. **Bull pennant = the user's definition** ("A pennant needs two converging trendlines: lower highs and higher lows
     squeezing into a point, usually over just one to three weeks"; given several times, never written down before):
     scanner/launch.py flag_shape, L pennant_max_days 15, pennant_drop_adr 1.0, pennant_squeeze 0.5 (the 1 ADR and the half
     are Claude's numbers, told to the user). SIBN Dec 1 2026 is NO pennant (the line 25.53 only 0.3 ADR under its 25.92
     top, 18 sessions): "flat-top base after a gap up, an ascending-triangle-shaped consolidation". ARM Apr 13 2026 still is
     (2.2 ADRs, squeeze 0.13). `--regress` changed only DOCU Aug 26 2026 (pennant 61.86 -> base top 65.25) and ALAB Oct 5
     2026 (no pennant attempt; Oct 6 adds the double breakout tag): both flat boxes on the bars. NOT yet written into
     tools/expected_reads.txt (ask "add it to the examples"; that file also lacks the GMAB tight wording). Bull flags are
     unchanged: the same 1-ADR test broke TTAN Oct 30, AEHR Mar 31 / Apr 2, APLD May 21; measuring the pole from the run's
     start broke SMCI Jun 28 2023 and VEEV Sep 23 (both dropped). No 2-year check (the user: "go live" after being asked).
  2. **Flat-top base read** (status only, the buy stays the base top): "flat-top base (after a gap up) (an ascending
     triangle): the top touched N times since ..., higher lows ...; the buy is over ..." (flat_touches 3+, a higher swing low,
     the gap = a 2+ ADR day on 1.5x within 3 sessions before the top). Shows only in an "In the base" status.
  3. **3-SETUPS reads a feeder stock from its launch-size day** (s3_launch_day: in the 30 sessions before its list day, up
     5%+ on 1.5x+, top half, over its 1-month high and 200 SMA, or the reversal rule; the first day of that move), like a
     launch, even under the liquidity floor; if that read has it off, the list-day read as before. The user: "thats the issue
     that it missed those 2 days", "engine has to read all wls ... and catch from the beggining". SIBN Nov 3 2026 (+17.6% on
     5x, $16.8M a day < the $20M floor, never on Launches): Nov 17-18 now "Triggered today: Retest held" (22.41-22.95 + 21
     EMA). Dec 1 dry run: 10 of 122 rows changed, none lost (EVER, BOBS retest held; INSM tight flag; FISV, FTDR near the
     retest zone; SIBN, U, ACHC, ADPT, CSQR from the pennant rule). probe_setups3.py still reads from the list day.
  4. **COIL ready for tomorrow** (radar/eod_alerts.py coil_rows / coil_file): after the scan, one text file to the phone with
     every Watchlist stock whose coil is set at the close (buy, stop, risk, ADRs away, lists); text only, no voice, no
     intraday alert. Nov 30: SIBN 25.08 / 23.87, ACN, EPAM, SRRK, TGTX, KYMR; Dec 1: MMYT, TGTX, SRRK, KYMR, CNH.
  Rules workbook rows: "Bull pennant (trendline)", "Flat-top base (ascending triangle) read", "3-SETUPS: read from the
  launch day", "After the close: COIL ready for tomorrow".
- **Answered**: SIBN got no coil alert Dec 1 (the coil was display only); the live "C breakout" Dec 2 11:20 at 25.57 was on
  the false pennant line. The retest alert: portal pop-up from 3:45 PM and "Triggered today" on 3-SETUPS; the phone gets
  only the Ready / COIL files (unchanged).
- **First checks (Thu Dec 3)**: the COIL file on the phone after tonight's scan; 3-SETUPS rows "(from ...)" read from launch
  days; no "Bull pennant" on a flat top.
- **SIBN after the merge with the GMAB tight rule** (live): Nov 17-18 retest of 22.41-22.95 + 21 EMA; from Nov 27 "Tight at
  the base top" (highest close 25.60), buy over the tight high (25.50 Nov 30, 25.55 Dec 1), then the base high 25.92.
- **Open, the user's call**: "add it to the examples" (SIBN Nov 17 retest / Dec 1 flat top not a pennant, DOCU Aug 26, ALAB
  Oct 5; tools/expected_reads.txt also lacks the GMAB tight wording, so `--regress` shows those diffs until rewritten);
  Nov 20-27 SIBN still reads "Bull flag (trendline)" 25.15-25.52 (flags kept as agreed); the 2-year check for the pennant rule
  (skipped at the go live); the "Triggered today" names in the end-of-day phone file (asked; the user: the portal and the
  status are enough, no change); probe_setups3.py (the 3-SETUPS check) still reads from the list day; the user asked why
  "over 100k files" show when they type in a session: not this repo (about 240 files), not explained yet.
- **Branches**: test/flat-top-pennant merged into main (b76d2e9); nothing waiting for a go.
- **How it went**: the user was angry that the pennant definition they had given several times was never coded ("i have
  literally provided to engine few times definition of pennant"); the fix: write the user's definition word for word into
  the code, the workbook and here, and add a NOT-example to the replay set. A merge slip (git checkout --theirs on the
  conflicted files, caught before commit, merge redone) nearly dropped the GMAB tight rule: resolve conflicts by hand only.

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
- **Open**: a new member of these 9 themes lands in "Other lines" until it is added to theme_lines.json. The automatic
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

## Status of the session "Radar: LFTO Nov 25 10-EMA pullback (Dec 2)" (Wed Dec 2 2026; session_01PkbDanPMD8QPDdNqQHJtDx; in progress)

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
- **Test only**: test/ep-pullback-adr also carries history/lfto_nov25.json (the minute-bar request): never for main.

## Status at the end of the session "Radar: theme tightness and leader detection (Dec 1)" (Tue Dec 1 2026 ~4:45 PM ET - Wed Dec 2 ~9:15 AM ET; session_01PkbDaiSDjEa2bPYzbwVtG4)

- **LIVE (two go-lives on Wed Dec 2 2026: "Go live...." ~8:25 AM ET, branch test/theme-leaders; "Just go live. Just go live.
  Just go live." ~8:50 AM ET, branch test/theme-leaders-relative, which replaced the first one's rule; both merged with main,
  Launches rebuilt by picks.yml each time). NOT SEEN BY THE USER ON THE PORTAL YET (a session can't open github.io): the live
  launch.json carries the tags (checked: 100 themes, 100 with a top leader, 30 split by line).** The user: "the way you tied this
  some of themes not accurate.. inside optics&cpo .. some really making very similar moves, charts look alike and some laggard
  ... cohr is leader - it has to detect top dog for the theme ... some really laggard example aaoi" (the fit score only says
  the stocks move on the same days: AAOI 0.82 next to COHR 0.91).
  1. **Top leader / Leader / Follower / Mid level / Laggard inside each theme and tight industry group; the levels are the
     group's own** (scanner/launch.py group_rank: moves / tiers / tagged, GR_NEAR 0.25, GR_SMALL_B 2.0; launch.json group_rank
     rows `lead`, `leaders`, `followers`, `lag`, `order_all`, `subs`). The user: "groups its own levels determines, in group we
     have to have leader, and then the ones closely following ... even they are down.. (we already have rs, ranking etc to
     decide if theme itself worth to trade)"; "if ETN, GEV, and CMI ... are the weakest of their line, then they are the weakest
     in the group.. if you put something as a mid-level, but at the same time you say it is the weakest in the group, doesn't
     make sense"; "even the whole group is bad.. if COHR is still the least bad, it's still the leader of the group". No test
     on the stock itself. **Score** = its 1-month return + its 1-week return + the average of its % over / under its 21 EMA
     and its 50 EMA ("we determined leader by 1month then 1 week weight, then adding 50 ema and 21 ema as a gauge"; "1 month
     advance, then 7 day advance, then their market cap to decide leaders then followers and mid level and laggards"). **Top
     leader** = the best score among the group's tradable stocks with a market cap of $2B+ ("bw is very small dog.. powl needs
     to be leaders"; "we added market cap bcs tiny company cant be leader": BW $0.7B, POWL $6.7B); every group has one.
     **Leader** = at least a quarter of the way from the group's middle stock (the median score) up to the top leader.
     **Follower** = the same, or a score over the top leader's, with a market cap under $2B (a label, not a weaker trade).
     **Laggard** = at least a quarter of the way from the middle stock down to the group's worst. **Mid level** = the rest.
     Every stock of the group is tagged, the ones under the liquidity floors too.
  2. **A theme's business lines apart** ("those belongs to different industry sub group.. electric equipment, industrial
     machinery needs to be separated or sub category inside themes"): a theme with 2+ lines of 3+ stocks (a stock's line = the
     Industry chip, ind_key) is read line by line, its own levels and top leader; the stocks of smaller lines together as
     "Other lines" (their level in the whole theme, no top leader). 30 of 100 themes split.
  3. **The page** (docs/index.html drawDrill / symbolCell / stockRow, Groups & Themes, a theme's or tight group's stock list):
     the five tags next to the ticker, sorted "Leaders first" by default (new button; "Tightest first" and "Biggest move"
     kept), laggards greyed out, a section header per business line with its top leader (only in the Leaders-first order); the
     legend "About this list". A launch.json without the tags shows the list as before.
  4. **The place "#2 of 14" and the Pre-market "#1 in group" tag follow the new order** (leaders, followers, mid level,
     laggards, each by score; was the 1-, 3- and 6-month return): the #1 changed in ~140 of 299 groups. The legend says the 61%
     leader figure was measured on the old order. Group ranks, Top / Strong tiers and RS are unchanged (compared with main's
     code on the same bars). No alert, grade or list reads the tags.
  Dec 1's closes (the live launch.json): Specialty Industrial Machinery: GNRC top leader, ITT leader; RRX, INIO mid; GEV, ETN,
  CMI laggards. Electrical Equipment & Parts: POWL, AEIS; HUBB mid; FPS, NVT, VRT laggards. BW's small line: AMSC top leader,
  BW follower. Optical Networking: COHR; FN, VIAV; CIEN, POET mid; LITE, AAOI laggards; the chip line MTSI. AI Cloud &
  Data-Center Hosting: HUT top leader, WULF leader, SHAZ follower; CRWV, CIFR, CORZ, APLD mid ("putting crwv apld into same
  category as hut wulf not right.. hut wulf, shaz already been at 21 ema yesterday": Nov 30 HUT 0.0%, WULF +2.9%, SHAZ -2.1% vs
  their 21 EMA, CRWV -4.4%, APLD -8.5%); GLXY, NBIS, IREN laggards. Bitcoin Miners: RIOT; MARA mid; BTDR, CLSK laggards.
  294 leaders, 30 followers, 295 laggards of 998.
  Tested: `--regress` every agreed example the same (before and after each merge with main); radar-tools launchdry on each
  test branch; the merged page in Chromium with the dry run's real file, desktop and phone, 0 errors, and with a launch.json
  without the tags. No 2-year check (a tag; offered as "not needed", the user did not ask). Rules workbook: the rows "Place in
  its group", "Top leader / Leader / Follower / Mid level / Laggard", "Business lines inside a theme".
- **LIVE (the user's "go live.i want that to show everytwher ein wl and etc..", Wed Dec 2 2026 ~1:30 PM ET; branch
  test/gainer-tags merged with main; the page only, no scan change, no Launches rebuild): the tag under the ticker on the other
  tabs.** The user, on Today's gainers with Neoclouds picked: "all i need to show their tag, top leader laggard leader,
  follower so i decide which one to trade" (not a new sort: I had first read it as "order the rows by level": no). docs/index.html
  rolesOf / roleAny / roleSpan / roleTag / addRole: Today's gainers (stockRow), every Watchlist list (wl-table, START DAYS, HVE,
  DIP, EP PULLBACKS, PARABOLIC, TREND), Launches and its tables (tkCell), Pre-market (graded gappers, the live scanner, the ★
  launch watch). The tag = the stock's level in the theme picked on Gainers, else in its first theme (its business line where
  the theme is split), else in its tight industry group; hover names the group; a stock in neither has no tag (about 1 in 3
  rows has one); rows are not greyed out outside Groups & themes. The two small log tables (EP pullback buys, parabolic
  events), the theme-event tables and the Changes table carry none. A loose "· other" bucket has no tags any more (also in
  the Groups list's drill: it is no group). From the last close: the tags don't move during the day. Tested: every tab and
  every Watchlist list in Chromium on the live data, desktop and phone, 0 errors, no row with two tags, a column sort on
  Launches; `--regress` the same. Launches design: one pill under the ticker, nothing else (the user asked for it there).
- **The first rule, live ~8:25 - ~8:50 AM Dec 2, replaced**: a test on the stock itself (leader = up on the month and the week,
  over its 21 EMA, advance in the top half, $2B+; laggard = under its 21 EMA or 10%+ under its 50 EMA): a group with nothing up
  on the month had no leader (29 of 100 themes), and ETN / GEV / CMI, the weakest of their line, read "mid level".
- **Dropped on the way (the user's corrections)**: the 50 EMA as the laggard line and the 3-month return in the order (first
  build); "over its 10, 21 and 50 EMA" for the top leader: my misreading of "obviously stock above all is the one leading"
  ("i never said leader has to be above all").
- **My studies, on the FIRST rule's tags, not the live levels (daily bars Jun 2024 - Oct 2026, today's theme members, 5,201
  breakout days = up 4%+ on 1.5x+ volume, $10+, ADR 3.5%+, tagged the close before; the scripts were in the session's
  scratchpad, not in the repo)**: over the 21 EMA and over the 50 EMA did the same (ran 20%+ in 20 sessions 37% / 37%, under
  26% / 26%); month up 37% vs month down 26%; month down and week up (a bounce) averaged -1.0% and failed 37% in 5 sessions; a
  leader's advance 37.5% with or without the EMAs; no leader's advance over / under the 21 EMA 35% / 25%; a leader's advance
  with a cap under $2B 54% (173 cases); the #1 by any measure ran like the other leaders and failed more (35% vs 31%); ranking
  by month + week vs the old 1 / 3 / 6 months: top half vs bottom half 4.1 vs 5.3 points; with 3 months added 5.6; month down
  but 3 months up 33%, down on both 23%. Without a breakout day the tags predicted nothing. Told to the user: the absolute
  state (month up, over the 21 EMA) mattered more than the place in the group; the user: the theme's own strength is the rank
  and RS columns' job.
- **Open, the user's call**: the 3-month return (asked "including 3month does it help?": a little; not built); "a quarter of
  the way", $2B and month + week added are my numbers (told to the user); no study of the live group-relative levels; a
  screenshot from the user's portal was never seen after the go-lives.
- **First checks**: the user's portal: Groups & Themes, a theme's list shows the tags and the sections; launch.json group_rank
  rows still carry `leaders` / `subs` and `near` after the 4:40 PM scan; Pre-market "#1 in group" on the new order.
- **Branches**: test/theme-leaders and test/theme-leaders-relative are merged into main (nothing waiting for a go).
- **How it went**: I rebuilt the rule six times in one night: I took "above all" as "above all its EMAs", put CRWV / APLD
  with HUT / WULF, tested each stock on its own when the user meant its place in its group, and went silent for long stretches
  ("you there?"). What worked: the user's own tickers checked on the numbers (the 21 EMA the day before, the month + week
  advance) before building; one table of their names with the new tags.

## Status at the end of the session "Radar: news mapping for sympathy plays (Dec 1)", its second day: the news map for other news (Wed Dec 2 2026 ~7:30 AM - ~1:30 PM ET; session_01PkbDakrRajyaVwo1CnKpbo)

- **LIVE (the user's "Go live", Wed Dec 2 2026 morning; branch test/news-golive = main + this change; test/news-read is the
  same build on an older main: don't merge that one, see "How it went"). NOT SEEN ON A LIVE SESSION: first run with the next
  pre-market scans, the alert line Thu Dec 3 9:20-9:29.** **The news map for other news: the news read, the big-deal rule,
  four chains.** The user: "come on..do that in a way it does for others as well..any news and gappers big ones"; "its about
  mapping as well and depending on the news or earnings release ... that effects what themes, lines of business"; "spacex
  deal, bloom energy deal, its a whole industry change ... if AEHR takes some kind of contract ... $50 million deal, its
  totally different than what the spacex and bloom energy had, or ... hut deal had"; "its all about mapping it ... you mapped
  the news. you mapped the chain ... either do it or leave it".
  1. **The read** (new: radar/newsread.py): the kind of news from the code's own label (the News column: "Deal / contract",
     "Contract / agreement" = a deal; "In the news" / an unclassified filing only with deal words), what is being bought or
     built (TOPICS, the first that fits: nuclear power; AI data-center capacity; power for an AI data center; optics supply;
     memory supply; chip packaging and test; AI chips; an order or a deal for an AI data center; government money; a tariff or a
     rule), the biggest dollar figure in the text, the buyer named (NVIDIA, Microsoft, Google, SpaceX, "a hyperscaler", "an AI
     lab" ...). Shown as "What the news is" on the News read-through card and "news read: ..." in the NEWS GAP alert and its 👀
     line (BE: "an order or a deal for an AI data center, buyer named: SpaceX"; HUT: "AI data-center capacity (a lease or a
     capacity deal), $7.2B, buyer named: an AI lab"; AEHR: "optics supply (not a big deal: its own theme only)").
  2. **The big-deal rule** (the user's AEHR point): other themes show only for a big firm deal = an order, a contract, a lease, a
     supply or purchase agreement (ORDER; not a partnership or a collaboration) of $1B+ or 10%+ of the company's market cap
     when the news gives a figure; with no figure, the company has to be one of its theme's 3 largest stocks or $25B+
     (readthrough BIG_CAP, TOP_N; newsread BIG_AMOUNT, BIG_SHARE). It gates the Dec 1 chain too (a small power stock's deal no
     longer reads through). Everything else: its own theme's peers, as before.
  3. **Four chains written out** (radar/news_chains.json; the leader's theme in the chain and the chain's words in its news):
     AI data-center power (as Dec 1); **AI hardware** (AI Chips & CPUs, AI Servers & ODMs, AI Networking, Optics & CPO, Memory
     & Storage); **Chip making** (Wafer Fab Equipment, Semi Subsystems, Semi Test & Packaging); **Nuclear power** (Nuclear &
     Uranium, Power Generation). Plus the themes the news itself is about (a topic's "about": power for an AI data center ->
     the 4 power themes, optics supply -> Optics & CPO ...). Neoclouds & AI Hosting and every other theme: no chain, own peers
     ("hut separate"). Oil, metals, banks, travel, housing, drugs, software: no chain (my call: they move on prices and rates,
     not on one company's deal; told to the user as "everything else shows its own group").
  Dec 1 replay (the real 9:25 scan, the 9:21 news): BE -> VRT, POWL / VST, CEG / STRL, FIX exactly as live before; HUT -> its 12
  peers; AEHR and INFQ -> own peers; VICR, CBRS -> nothing (a licence, a collaboration). Tested: that replay (card data and
  the whole alert text, 1,643 bytes); the merged page in Chromium, desktop and phone, the card and a BE / HUT / AEHR alert line
  (0 page errors); this morning's real scan (no card, as live). Not tested: the phone push, the voice, the day job on GitHub
  with newsread.py. No `--regress` (launch.py untouched by this change), no 2-year check, no Launches rebuild. Rules workbook:
  the row "News read-through for other news".
- **LIVE (the user's "go live", Wed Dec 2 2026 afternoon; branch test/news-earn merged with main). NOT SEEN ON A LIVE
  SESSION: first run Thu Dec 3.** The user, on the wrap-up's open list: "4#open my call... earnings gap #i thought its part of
  it isnt it? its news?" then "4#test it"; "4b#top2 agreed leaders/or tops 3-4 names....top3#makes sense".
  1. **A heavyweight's earnings gap reads through its chain** (radar/newsread.py read: kind "earnings" = the code's label starts
     "Earnings", not a miss or a guide cut; big when the company is one of its theme's 3 largest stocks or $25B+;
     radar/readthrough.py: the chain fires without the chain's words): "What the news is: its earnings report, from one of its
     theme's largest stocks", then the chain's other themes. A smaller company's results: its own theme only (ASAN Dec 2).
     Tested on a made-up case only (Dec 1's scan with VRT +8% "Earnings beat + raise": Fuel Cells, Power Generation, Builders;
     POWL $6.7B on a beat: own theme): no real morning with such a gap was at hand.
  2. **The stars are the theme's leaders** (readthrough.leaders_of: launch.json group_rank rows of kind theme, `lead` then
     `leaders`; ranked(): leaders first in the group's own order, 4 at most (STAR_MAX), then the biggest move first; on the own
     theme's line too). The alert names 4 a theme (NAMES): its leaders with ★, then its biggest movers. Without launch.json the 2
     biggest movers keep the ★. Dec 1 replay, BE: Power & Cooling ★ POWL, ★ MOD, VRT, ETN (VRT is a laggard of its group in
     the leaders session's levels: no star, still shown); Power Generation ★ TLN, ★ NRG, VST, CEG; Builders ★ PWR, ★ MTZ,
     STRL, FIX; HUT's own theme ★ RIOT, ★ WULF. **Followers get no star** (asked: "would it star follower (smaller cap but
     move as leader) just asking dont change anything": no; `followers` is not read).
  Tested: the Dec 1 replay (card data, alert text 1,733 bytes) and the merged page in Chromium, desktop and phone, 0 page
  errors. Not tested: the phone push, the voice, the day job on GitHub. No `--regress`, no 2-year check, no Launches rebuild.
  Rules workbook: the row "News read-through: earnings of a heavyweight, and the stars = the theme's leaders".
- **LIVE (the user's "test it then go live", Wed Dec 2 2026 ~1 PM ET; branch test/event-wider, fast-forward onto main): the
  Event card for a theme's 4 largest core stocks and any core stock of $50B+** (radar/event.py all_bellwethers: BW_TOP 4,
  BW_CAP 50; was the 2 largest, Nov 18). The user: "6#why it didnt show mrvl reported yesterdya improtant one?" (MRVL, $135B,
  reported Dec 1 after the close, -6.5% pre-market; the 4th of AI Networking after AVGO, CSCO, ANET). 150 -> 306 bellwethers
  (156 new: AMD, ANET, MRVL, INTC, ARM, ADBE, NOW, INTU, VRT, ETN, LRCX, KLAC, COHR, CIEN, WDC, SNDK ...; none lost). The card's
  line says "the fourth-largest stock of your AI Networking theme. Its report is a reading of that business ..." ("the first
  reading" stays for the 2 largest). Tested: the list before / after; build() on Dec 2's earnings.json from the container
  (events NTAP and MRVL "out", CRM, SNOW, AEO "due"; MRVL's line "revenue $3.2B vs $3.2B est (+0.1%), +52% y/y ... guide
  $3.9B (+3.4% vs the street)", 10 AI Networking stocks linked; Yahoo and the SEC are blocked from a session, so no moves
  and no quoted sentences there); the page loads, desktop and phone, 0 errors. Then earnings.yml run by hand on main: see
  the next bullet. No `--regress`, no 2-year check, no Launches rebuild. Rules workbook: the two Event links rows; the card's
  legend. **To watch**: twice as many bellwethers = more buttons on a busy earnings day and a longer Earnings job (each one
  in its window reads its filing and quotes its linked stocks; the job's limit is 20 minutes): check the job's run time in
  the next earnings season; the alert "why" (alert_reasons) is still OFF.
- **Checked live right after that go (earnings.yml run by hand on main, 12:58 PM ET, 48 seconds, no errors)**: events.json
  with 306 bellwethers and six events: NTAP and MRVL (out, Dec 1 reports, on the card until 8 PM ET Dec 2), TCOM (out), CRM,
  SNOW, AEO (due tonight). MRVL: its result line, 10 AI Networking stocks (ALAB -10.8%, CRDO -4.0%, ANET +1.7% at that time)
  and 6 Optics & CPO stocks as "its theme is in the report" (the filing's sentence on its agreement to acquire Lumentum).
  Its only quoted sentence for the peers is the guide ("Net revenue is expected to be $3.900 billion +/- 5%"): thin, as the
  Nov 18 notes say of reports without a per-business sentence. Not seen: the card itself in the user's browser.
- **The studies behind it (test only, branch test/news-chains; tools/newschains/results_2026-12-02.txt has every number; none
  of it is on main):**
  - 3 years of daily bars (radar-data dip_bars.json.gz, 2,175 stocks): the day a stock gaps 5%+ on 1.5x volume, which themes
    follow. Mixed days said "the AI block moves as one, optics follows a power gap"; **split into ALONE (no stock of another AI
    theme gapped 5%+) and AI-WIDE days it does not hold**: power alone (31 days) -> the other power themes +0.42% (up 61%, a
    lean), optics -0.26%. Alone, a heavyweight leader moves its own theme +0.94% (up 68% of 91 days), a small one +0.38% and
    the other AI groups -0.31%. AI-wide days: everything follows whoever leads (+0.9-1.0%, up 75-77%) = the Theme event.
    Most of any follow-through is in the gap; after the open about +0.1%.
  - The news text (new tool on that branch: scanner/probe_newstext.py, radar-tools `newstext` -> radar-data
    probe_newstext.json.gz; the workflow line there replaces `newsgrade`: never merge that branch): Alpaca's feed has text only
    from late April 2026; 1,285 gap-ups with own news (earnings 551, deal-type 190, analyst 160). The first reader was right
    on the area in 45 of the 49 it read, missed about 25 real deals; the old theme_words.json reader on headlines: BE -> Space
    (from "Rockets").
  - Built and dropped before the go: "followed it before" themes with their history figures (radar/news_follow.json) and an
    optics ring on the power chain. Don't bring them back without the alone-day test.
- **How it went**: two days for what the user saw as one mapping. I ran three studies and changed the design each time they
  commented ("I don't want you to keep changing your reasoning because I just added some feedback"; "you wasted really 2
  days. Either do it or leave it"). They want: the map written out the way the first build was, one decision, done. **A branch
  mistake caught at the go live**: test/news-read took docs/index.html and the rules files from a branch based on an older
  main and so silently undid the leaders session's page and rules changes; the merge conflicts showed it. Fixed by applying
  only this session's diff onto the current main (test/news-golive). When copying files between branches, diff against the
  common base, never check a whole file out of an older branch.
- **Depends on the leaders session** (themes split by business line, "top leader in every group", live Dec 2): the chains and
  the "about" lists name themes of themes.json; a renamed or split theme drops out silently (the card just shows fewer
  groups). ★ top 2 is still the two biggest pre-market movers: read launch.json group_rank's leaders instead (not built).
- **Open, the user's call**: earnings gaps get no read-through (the Event card covers 150 bellwethers; extending it was "the
  second step", not asked again); more chains (defense / space, oil services ...) on the user's word; ★ from the real leaders;
  a "previous session" view (yesterday's card and News lines are overwritten each morning: the user noticed); the article
  summary into the reader (codegrade.py not touched: promised).
- **Answered at the wrap-up**: "how it would be shown now in premarket tab?": a picture of the live page's card with Dec 1's
  9:25 scan (BE with its "What the news is" line and the three power groups, INFQ, AEHR "not a big deal", HUT "$7.2B ... an AI
  lab" with its 12 peers). On a day without such news the card stays hidden (Dec 2: hidden).
- **Test only: nothing waiting for a go.** Branches: test/news-golive = main; test/news-read = the same build on an older main
  (stale: don't merge); test/news-chains = the studies and the `newstext` tool, never for main (its radar-tools line replaces
  `newsgrade`); test/news-readthrough = the Dec 1 build, merged.
  After the first wrap-up, the same day: test/news-earn (earnings of a heavyweight, the stars) and test/event-wider (the
  Event card's 4 largest / $50B+) are both merged into main. Three go-lives this day, all in the bullets above.
- **Summary of the session (Dec 1 evening - Dec 2 ~1:30 PM ET), all on main**: the News read-through card and the NEWS GAP
  line read a leader's news ("What the news is": the deal, its size, the buyer); other themes show only for a big firm deal
  or a heavyweight's earnings gap; four chains are written out; ★ = the theme's leaders; the Event card covers 306 companies.
- **SEEN LIVE Wed Dec 2 (the Dec 1 build; the day job still ran last night's code: the card has no `kind` / `what` keys)**: the
  user's screenshot at ~11:50 AM, "was todays premarket asan from your code?": the card held ASAN (+7.55% pre-market at 9:25,
  "Earnings + raise") with its theme Enterprise SaaS: BOX +4.2% pre-market. Shown with LIVE prices it read "ASAN +1.6% ...
  Its theme, Enterprise SaaS (up 3%+): BOX +8.7%": the pick is the pre-market's, the numbers are the session's, and the card
  does not say so (told to the user; offered: "pre-market +7.6%, now +1.6%"). The code has no news row for BOX (under 5%
  pre-market), so it cannot say whether BOX moved on its own news.
- **First checks (Thu Dec 3)**: premarket_live.json `readthrough` cards carry `what` / `big`; a NEWS GAP item with "news read:";
  the day job's "pre-market:" line still every 5 minutes.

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

