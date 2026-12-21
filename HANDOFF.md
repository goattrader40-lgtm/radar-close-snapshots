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

## Status at the end of the session "Radar: event & news read-through flaws - BB, MU (Dec 18)" (Fri Dec 18 - Sat Dec 19 2026; session_01PkbDajNktymAs8d1a86CvM)

- **Asked (Fri Dec 18, ~5 PM ET)**: "Some isues flaws i see event and news read through..1#bb is no where,2#mu readung
  is wrong". After the explanation and 6 proposals: "Yes,agreed.. i wanted at least reading of bearish or bullish ...
  earning page code needs to be adjusted too for mu", "Ok do it". After the first test build (cards after the open):
  "1#agter open i dont need it it has to be premarket 2#sndk weakness should have been in news read through come on
  its simple mapping china inventory pc and excess chinese inventory anan etc....i only check premarket arnd 845".
  Then "go live" (~6:15 PM ET).
- **The facts**: BB reported Thu Dec 17 5:13 PM (revenue $164M vs $150M, +9.1%; EPS $0.09 vs $0.05; outlook raised);
  $11.70, -0.1%, at 9:27 AM; in no theme (best co-movement App Delivery & Edge 0.45, Cybersecurity 0.40, under the
  0.6 rule) and no bellwether, so no card anywhere; closed $12.73, +8.7%. MU reported Dec 17 after the close (revenue
  +2.3%, EPS +3.9% vs the street, guide $68.0B = +0.9%): Event card "Bullish" 5 with Memory & Storage, AI Chips,
  Servers, Networking and Optics as winners; four target cuts 8:15-8:19 AM (KeyBanc $1,750 -> $1,000, Needham $1,650
  -> $1,100, Raymond James $1,500 -> $990, Morgan Stanley $1,080 -> $1,000); MU -7.0% pre-market, closed -6.2%, SNDK
  -4.4%, SKHY -3.3%. The call counted 4 strong / 1 weak = "strong"; the CEO had named near-term demand headwinds,
  "certainly more so in NAND versus DRAM".
- **LIVE (the user's "go live", Dec 18 ~6:17 PM ET; main fee4c60; tested first on claude/fervent-sagan-yw89c1)**:
  1. **Call reader** (radar/calltext.py, CV 3): near-term headwinds to demand count as weak ("affecting / impacting /
     weighing on demand", "demand getting impacted", a headwind to demand / orders / bookings / spending, a weak
     consumer / China / PC / end market). **Strong = 1+ strong and NO weak statement (+1); both kinds in one call =
     mixed, 0**; weak = 2+ weak and no strong (-1). A call stored under the old rule reads the same way (earnings.py
     call_side). Not weak: a headwind in a prior-year / basis-points / currency comparison (Nike), "near-term
     pressure" without the word demand (Oracle: margins). A mixed call no longer lifts a gap-up's code grade C -> B.
  2. **Analysts' price targets** (new radar/targets.py, a step of earnings.yml after the calls): firms that changed
     their target between the report and 8 PM of the day that prices it, from the headlines (Alpaca, Yahoo, the kept
     headlines). **3+ cuts and no raise = -2 on the read** (earnings.py PT_CUTS). Earnings tab "🎯 4 target cuts",
     Event card "Analysts after the report", the code grade's reason (text only).
  3. **Weak on the call** (calltext.py soft_of; radar/theme_words.json "products", written by hand): a weak-demand
     sentence with no strong statement that names a product within 140 characters marks it weak; the product after
     "versus" / "than" is not meant. Its sellers, the purest first, show with their moves on the reporter's Event card
     and its read-through card / report line. Written so far, memory only: NAND flash = SNDK, SIMO, SKHY, MU; DRAM
     and HBM = MU, SKHY; hard drives = STX, WDC. The user was asked to correct any name.
  4. **News read-through, all before the open** (readthrough.py build, called by pmlive.py at every pre-market scan;
     day.py pm_once passes earnings.json and events.json): every card of a stock that has just reported carries its
     report read (facts only, no price); **the reports with no card are listed under the cards** ("Reported since
     the last close, no card": a line each for a clear read or a weak product, most bullish first; Mixed reads as one
     line of tickers); it needs no news run. premarket_live.json has a new key "reports". **Nothing after the open**
     (the first build's after-open cards and re-read at the open were taken out again: the day job's live step is as
     before).
  5. **Another company's report is not the stock's own earnings news** (codegrade.py others_report): SNDK read
     "Earnings (headline): Micron's disappointing guidance drags down Nvidia, Sandisk..."; now "In the news", so its
     row reads "Sector move: Memory & Storage" and it gets no card of its own as if it had reported.
  Rules workbook re-run (rows "Read points", "Earnings call", "Analysts' price targets after a report", "Event card",
  "News read-through before the open", "A headline about another company's report"); the page's three legends.
  radar-tools has a new test command `targets SYM=YYYY-MM-DDTHH:MM ...` (-> probe_targets.json), as its own step:
  **the Run step's script is at GitHub's 21,000-character limit, a new command there breaks the whole workflow**.
- **Checked**: radar-tools on the test branch: `calltext` on the real transcripts of the week's 8 calls: only MU
  changes (strong 4/1 -> mixed 4/4, NAND flash 2 sentences, DRAM not marked); JBL, LEN, NKE, ORCL strong, RH weak, PL
  mixed, BB none. `targets`: MU 4 cuts 0 raises, BB 1 raise, CCL / NKE / JBL / LEN none. `codelive
  2026-12-18T09:28`: only SNDK changes. Replay of the 9:27:38 scan: cards DRI and MU (red, "Weak on the call: NAND
  flash: SNDK -7.2%, SIMO -2.0%, SKHY -5.3%"); reports BB -0.1% Bullish 4, NKE -2.3% Somewhat bearish; Mixed: CCL.
  pmlive.py run end to end locally. Playwright, 1300 and 390 px, 0 errors, test data and after the go-live the public
  page on the live data. After the push: Earnings job run 50409141683 on main: MU Bullish 3 -> Mixed 0 (Event card
  Bullish 5 -> Mixed 2, no winners, 4 cuts, NAND line). `tools/replay.py --regress` not run (no scanner code
  touched), no 2-year check (no pattern or buy point), no Launches rebuild.
- **Told to the user**: the mixed call alone leaves MU at Bullish 4; the target cuts make it Mixed, so the card turns
  with the 8:35 AM Earnings run, not the evening before. BB's theme: none fits, left out. Dec 18 morning nothing
  could show at 8:45: the day job only started at 9:27 (the open item on GitHub's schedules). Not built: the guide's
  slowdown quarter on quarter; products for the other themes.
- **FIRST CHECK (Mon Dec 21, pre-market, the user looks around 8:45)**: the News read-through card shows "Reported
  since the last close, no card" when a stock reported (premarket_live.json "reports"); the pre-market log line
  "read-through, the reports:" = an error in that part (the cards are kept). The first evening with a big report: the
  targets step's line in the Earnings job ("targets: N reports in their window").
- **Asked (Sat Dec 19, ~7 AM ET), the second topic: Cisco's gap of Dec 3**: "Did we get csco alert for ep/power for
  december 3rd or 4th gap day?" (no: it opened +4.90%, the EP needs 5%; pace about 2.1x, never 3x), "Do we have any
  alert that could have been alerted that as a gap out of base?" (the GAP OUT OF BASE alert; on Dec 3 its ADR rule
  was still a flat 4% and CSCO had 3.67%; with today's 3.5% for a $100B+ company it rings at 9:40), then "Do we have
  any watchlist that compiles this kind of stocks,stocks that gapped out of base at least(20 day base)and closed
  above it.." (no). After the proposal: "it would be 1st day of breaking 20 day base with gap", "1#no volume
  requirement.2#no it doesnt leave,it only leaves when it closes below the prior days low,or 2 closes below 50 ema",
  "higher wins meaning if name on ep it stays there ... price at keast 30%above 52w low...above 200 sma....". After
  the test report with two questions (keep the 200 SMA rule? a new line on a second gap?): **"As its call it GOB..go
  live"** (~8:10 AM ET).
- **LIVE (the user's "go live", Sat Dec 19 ~8:15 AM ET; main bae7a64; tested first on test/gap-base): the Watchlist
  list GOB (gap out of base)**, the first day a stock breaks its 20-day base, on a gap:
  1. **Gets on** (scanner/screens.py Stock.gap_base; scanner/settings.json "GAP OUT OF BASE"): the base high = the
     highest high of the last 20 sessions, set 5+ sessions ago (a stock that made that high in the last days already
     broke out then: that is what makes the gap day the first day); the day before closed at or under it; the day
     OPENS over it and over last night's 50 EMA, and CLOSES over it and above the 200 SMA; the standard list rules at
     that close ($10+, $700M+, 700K+ shares and $20M+ a day, ADR 4%+ or 3.5%+ for a $100B+ company, over the 50 EMA,
     30%+ over the 52-week low). **No volume rule, no gap size.** CSCO Dec 3: base high 105.08 (Nov 4), closed 101.44
     on Dec 2, opened 106.41, closed 109.06.
  2. **Leaves ONLY** on a close below the low of the day before the gap (CSCO: 100.63, the low of Dec 2), or 2 closes
     in a row below the 50 EMA. No time limit; a close back under the base high does not take it off (ANRO, KOD on
     Dec 18). A second gap out of a new base moves the stock to that day's section; **the line stays the first one**
     (KOD: 31 from Sep 28, after its Dec 15 gap whose own line would be 116.98): asked, the user kept it ("As its").
  3. **Higher wins**: a stock on 1-EP/GAP is shown there only (16 names on Dec 18) and shows on GOB when it leaves
     1-EP/GAP while it still holds GOB's lines. It can be on 1-UPDAY and GOB at once (CSCO): told, left so.
  4. **Its own key, on purpose** (scanner/run.py gap_base_step / gap_base_rows; GB = "GOB", not in LISTS):
     scanner/state.json "gap_base", setups/latest.json "gap_base" + counts["GOB"], history files "gap_base",
     setups/tradingview/GOB.txt. So 3-SETUPS, TREND, the alerts, the + Filters and "Scan: your lists" do not read it:
     **Launches and every alert are as before.** scanner/launch.py write_watchlist only adds the Resistance column to
     its rows. The page (docs/index.html): the button GOB between 1-EP/GAP and START DAYS, its rules box, the note;
     `wlDay()` = the lists whose section is the day a stock came on (the "1-" lists and GOB). No ✕ and no Add on it.
  5. **The first run** replayed the last 120 sessions (Jul 1 on; run.py gap_base_seed / gap_base_patch) into the files
     of the Dec 18 close: scanner.yml by hand with the new input **`lists_only=1`** (the list step only: no Launches
     rebuild, no parabolic list, no phone heads-ups, no 5-minute bars; run 50491850604, commit 07beebb). 13 names shown:
     ANRO, AVGO (Dec 17), KOD (Dec 15), CSCO (Dec 3), LIND, BBIO, ATEN, MIR, SLN, TENB, ARX, CDNA, KNSA.
  6. **Only names that move** (the user, Sat Dec 19 ~3:15 PM ET, looking at the live list: "Btw i only need4%adr names
     there for wl"; tested, then "is it live?" -> asked -> "yes", ~3:55 PM ET; main 7ba2293): GOB SHOWS a name only
     while its 20-day ADR at the latest close is at the standard minimum (4%+, a $100B+ company 3.5%+, the Dec 12
     rule; settings "GAP OUT OF BASE" show_min_adr; run.py gap_base_rows). **Hidden, not removed**: the name stays in
     state.json "gap_base" and shows again when its ADR is back while it holds its two lines (the leaving rule stays
     the user's two lines). At the Dec 18 close: 8 shown (ANRO 8.1%, KOD 6.9%, TENB 6.3%, ATEN 6.2%, CDNA 5.5%, AVGO
     5.0%, MIR 4.5%, CSCO 4.1%), 5 hidden (LIND 1.6%, SLN 0.3%, ARX 0.2%: buyout gaps, flat since; BBIO 3.3%; KNSA a
     hair under 4%, the page rounds it to 4.0%). Told: both choices (hidden not removed; 3.5% for $100B+, without
     which CSCO at 3.67% would not have shown on Dec 3) can be changed on the user's word; no answer yet = kept.
     **A run by hand on a scanned close now writes GOB's rows again from state.json** (run.py main, "nothing new to
     process" -> gap_base_patch), so a change of what the list shows is on the page the same day: scanner.yml with
     `lists_only=1` (run 50538464854, commit 7298d03). Only safe while Yahoo has no bar after state.json "asof" (a
     weekend, or before the open): during a session a run by hand would scan the unfinished day.
  7. **A real gap only** (the user, Sat Dec 19 ~4:40 PM ET: "you did something wrong... you have avgo there.. its low
     literally touching high of pevious day of 16th decemer not a real gap. low cant touch previous days high", then
     "go live", ~5:45 PM ET; main de3c330): settings "GAP OUT OF BASE" **gap_holds**: the gap day's LOW stays over the
     high of the day before (screens.py gap_base). AVGO Dec 17 2026 opened 369.91, low 368.00 under Dec 16's high
     368.52: off. Also off: MIR (Oct 29, low 16.75 vs 16.78), TENB (Oct 6, low 38.55 vs 38.73), VCEL (on 1-EP/GAP).
     KOD's Dec 15 re-gap filled (low 118.10 vs 121.39): it stays from its Sep 28 gap (low 60.49 vs 33.71), line 31.
     CSCO Dec 3: low 104.93 over Dec 2's high 101.95. **When the rules that put a stock on change, the list is built
     again from the last 120 sessions** (run.py gap_base_rules, state.json "gap_base_rules"; show_min_adr does not count):
     the scanner.yml lists_only run 50544409155 did it (commit 09dc170): **GOB = ANRO, CSCO, ATEN, KOD, CDNA**. Over 120
     sessions 136 names came on under the old rule, 109 under the new (about 1 in 5 was a filled gap). The rebuild ran
     BEFORE the ADR change below on purpose, so CSCO (on since Dec 3 at 3.67% under the $100B+ rule) keeps its place.
     Asked mid-run "and you understand that it has ot be gap out of base correct": yes: the open over the 20-day base
     high (set 5+ sessions ago), the day before closed at or under it, the low over the day before's high, the close
     over the base high. The low may dip under the base high itself (CSCO 104.93 vs 105.08, ANRO 33.72 vs 33.74):
     told the user, to change on their word. The GAP OUT OF BASE phone alert is unchanged (it rings before the day's
     low is known).
  Rules workbook re-run (row "GOB = gap out of base" in W1 Watchlist lists). radar-tools has a new test command
  `gapbasedry` (its own step -> radar-data gapbase_dry.json: the list as a first run would build it, with every add
  and removal of the 120 sessions, the names on 1-EP/GAP marked on_ep).
- **Checked**: `gapbasedry` on the test branch with current prices (run 50489435085): 29 names hold, 13 shown, 16 on
  1-EP/GAP; Jul 1 -> Dec 18: 136 came on, 107 left (60 by the 50 EMA rule, 47 under the pre-gap low); 14 new names
  since Nov 23. The first run rehearsed in a copy (the rest of latest.json unchanged, a second run does nothing, the
  next day's normal run adds and removes). Playwright at 1300 and 390 px on the test data and, after the go live, on
  the public page with the live data: "GOB (13)" (after the ADR rule "GOB (8)", `gapbasedry` run 50536130588 first:
  8 shown, 5 hidden for their ADR, 16 on 1-EP/GAP), the rules box, CSCO's row, 0 errors; 1-EP/GAP 68, 1-UPDAY 183,
  3-SETUPS 109 as before; the four lists and changes_today in latest.json identical before and after the run.
  `tools/replay.py --regress`: the same output on main and on the branch (**it already differs from
  tools/expected_reads.txt on main itself: not from this work, not looked into**). No 2-year check (a list, not a
  pattern or buy point).
- **LIVE (the user, Sat Dec 19 ~5:45 PM ET: "go live... you can only do exception for 1t+ companies for 3.5% adr..but
  do live now"; main fe9d52d / e7df039, page wording 711db50): ADR 4%+ for every stock, 3.5% only for a $1T+ company**
  (it was every $100B+ company since Dec 12; asked first: "to get any watchlist it has to be 4% adr even big
  companies... im talking about the wl we have and in launches as well", "yes 4% adr.."). big_mcap_b 100 -> 1000 in
  scanner/settings.json standard + launch, scanner/launch.py LIQ (Launches, Start days, 3-SETUPS, the gap out of base
  watch), radar/alerts.py BIG_MCAP_B (group move, flat top), the page's group-move count (capOfG >= 1000) and legends
  ("$1T+"), the rules workbook. Kept: the 3.2% off line, the test on the 3-month high ADR, names already on a list (the
  lists test ADR the day a stock comes on), BULL FLAG 5%. The first test (no exception at all, test/adr-4-all, not
  merged) showed META (Launches, $1.8T, 3.64%) and TSM (gob_watch, $1.8T, 3.78%) leaving: with $1T+ both stay.
  **After the go live (checked)**: picks.yml run 50544960092 (commit 9a0fe59): launch.json liquidity big_mcap_b 1000;
  Start days lose CSCO's Dec 3 row (3.67% that day; DHT came in from the rebuild); the launch alerts' watch loses ABNB,
  CVS, DE, EQIX, IBM, NEM, PBR, REGN, SPOT, TMUS, UBER, UNH; the start watch CVS, DE, NEM, PBR, UBER, UNH; Launches 178
  -> 180 (AGLT, VIA: the rebuild on Friday's bars, not the ADR rule: the main-branch dry run before the change had 180
  too). gob_watch (428) is rebuilt only by the evening scan: SCCO ($120B, 3.54%) leaves it Mon Dec 21. A scanner.yml
  lists_only run (50544961629) put the new standard rules into latest.json for the Watchlist's rules box (run.py
  gap_base_patch now writes settings.standard too). Public page: GOB (5), "$1T+" in every legend, 0 errors.
- **Asked in between**: "This gob wl not only will scan our watchlisted we created plus the market wl ?" -> yes, the
  whole market: every US stock over $700M of the evening scan (about 3,000), on no other list needed.
- **Told to the user**: the 200 SMA rule keeps the Dec 17 chip names off although they rang as gap out of base that
  day (FN 387 vs a 200 SMA of 495, MTSI 272 vs 282, RMBS 97.5 vs 103.7, VIAV 36.2 vs 39.6, WOLF 30.3 vs 30.9); ANET
  and FLEX (Dec 17) had made their 20-day high the day before, so the gap day was not the first day; the gap out of
  base ALERT uses the Launches engine's base high, the list a plain 20-session high, so the two do not always agree.
  Estimates on 3,740 stocks, 12 months to Oct 23 2026, before the 200 SMA rule: about 1.4 new names a day, the list
  holds about 45, a median stay of 20 sessions.
- **Answered at the end, no change**: "hwocome only 5 names?" -> since Jul 1 (120 sessions) 109 came on (about 1 a
  day), 52 left on 2 closes under the 50 EMA and 32 under their line, 25 hold: 15 of them show on 1-EP/GAP (higher
  wins: KMX, RLAY, CHWY, DOCU, AMTM, DLTR, ENR, CGON, AZTA, XERS, PRCH, UPBD, AXGN, XNCR, IRON), 5 are hidden for an ADR
  now under 4% (LIND, BBIO, SLN, ARX, KNSA), 5 shown. On the saved bars (May 5 - Oct 23 2026, 120 sessions) the gap-day
  funnel: 9,593 opened over a 20-day high with the day before under it -> 1,521 with that high set 5+ sessions ago ->
  978 closed over it -> 757 real gaps -> 721 opened over the 50 EMA -> 569 over the 200 SMA -> 531 $10+ / market cap
  -> 361 volume -> 139 ADR 4%+ = on the list (the 50 EMA close and 52-week low rules removed none). "whast
  requirement to get to that wl?" -> the rules listed in plain words. "left:closed under lines#waht lines?" -> the low
  of the day before the gap, fixed on the gap day ("off under ..." in Why): ANRO 31.57, CSCO 100.63, ATEN 26.57, KOD 31,
  CDNA 28.86; DXC left Dec 14 under 14.50, DNLI Dec 18 under 22.73. Offered, no answer: show the 1-EP/GAP names on GOB
  too (the biggest lever: 15 of 25).
- **Test only, not merged**: test/adr-4-all (no big-company exception at all: replaced by the $1T+ rule the user chose).
  test/gap-base, test/gob-real-gap and test/adr-1t are merged into main.
- **OPEN (each needs the user's go)**: (1) the gap day's low may dip under the base high itself as long as it stays over
  the day before's high (CSCO Dec 3 104.93 vs 105.08, ANRO Dec 17 33.72 vs 33.74): the user to say if the low must stay
  over the base high too (both would leave); (2) show the 1-EP/GAP names on GOB as well (offered); (3) KOD's line stays
  31 at a $121 price (the user kept the first line, "As its"); (4) the Watchlist table is wider than a 1300 px window on
  GOB and 1-UPDAY because of the long Why text (1-UPDAY on main before this work too), not raised as a change; (5) the
  examples replay already differs from tools/expected_reads.txt on main (also in the Dec 11 groups session); (6) a rule
  change of GOB rebuilds it from the last 120 sessions only: a name that came on earlier would drop at such a rebuild
  (none today: the oldest, CDNA Jul 31, is inside the window). From the BB / MU part: the guide's quarter-on-quarter
  slowdown and the products for the other themes, not built.
- **FIRST CHECK (Mon Dec 21, the evening scan ~4:30 PM ET)**: SCCO leaves gob_watch, no $100B-$1T company under 4%
  comes on a list or Launches; the first normal run with GOB (no rebuild: state.json "gap_base_rules" matches): the scan's count line
  and setups/latest.json counts carry "GOB", its adds and removals show in the Watchlist's changes table, and its rows
  get the Resistance column (the first run's rows have none: launch.py was skipped on purpose).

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

