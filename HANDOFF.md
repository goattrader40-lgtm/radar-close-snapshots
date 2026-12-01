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

## Status at the end of the session "Radar: why only BE as a heads up (Dec 1)" (Tue Dec 1 2026 ~1:25 PM - ~5 PM ET; session_01PkbDahhbBXmScmCcHeQjQA)

- **LIVE (the user's "looks good ..go live", Tue Dec 1 2026 afternoon; branch test/early-under50 merged with main). NOT SEEN ON
  A LIVE SESSION: first run Wed Dec 2, 9:20-9:29 (the NEWS GAP alert) and 9:31 (the EARLY under the 50 EMA).** The user: "why
  it only shows $be as a heads up today.. there were so many names out there such as $hut, $cbrs" (Dec 1: the 9:31 EARLY
  heads-up needs the price over the 50 EMA, the Nov 21 rule; only BE was; CBRS, HUT, VICR, AEHR first alerted 9:35-9:46 as a
  📊 breakout / START DAY).
  1. **NEWS GAP before the open** (new: radar/newsgap.py, called by radar/day.py newsgap_once after each pre-market scan from
     9:20, so about 9:21 and 9:26; "these main heads up with news need alert even at 9:28 and read out"): a stock of launch.json
     watch / ep_watch up 5%+ pre-market (premarket_live.json pm_chg) with company news of its own today in the code's news
     (radar-data codegrade.json news + rows; alerts.own_news: not "No company news", "Sector move", "Earlier news"; "it will
     pull the news from premarket correct?": yes), over or under its 50 EMA. Under $10 only with its news and a pre-market
     volume of 10%+ of its average day (LOW_PRICE_VOL, my number; "$10 min, if news real we should see it as well.. and volume
     high"; INFQ $8.15, 28%). A $10+ gap of 8%+ with no news of its own is alerted too, titled "GAP +9.2% pre-market, NO NEWS"
     ("even with 8% has to have news, if no news, need to stated it"). Each line: the news, the code's grading ("code news A";
     "code grade B (news A)" for the few graded in full; "can you add their code grading as well there.. its kind of summary of
     premarket gappers.. one spot for all"), the pre-market volume vs its average day, the 50 EMA / 200 SMA / base high, and the
     stocks of its theme (themes.json members, any price) gapping with it, "up 5%+" and "up 3-5%" (the user: sympathy names
     tagged inside the leader's alert, "show which ones above 5 which ones above 3"). Several in one scan = ONE alert, key
     summary:newsgapHHMM, "NEWS GAPS (8): VICR, CBRS, ...", a line a stock with its grading, news and theme tickers ("all at
     once ... no need one by one"; "i want it to show news ... and theme up would have tickers name there"): one phone push, one
     pop-up (it fades; a single stock's own alert stays), the START DAY chime, the voice "News gaps, 8 stocks. V I C R, ...";
     each stock keeps its own line (key SYM:newsgap, grouped) in 👀 Heads-ups, type tab "News gap". The page picks them up
     9:15-9:30 in its own block (runAlerts; the job-alert block starts at 9:30).
  2. **The 9:31 EARLY for a gap under the 50 EMA** (radar/alerts.py find_early, under50): $10+, a gap of 5%+ with its own news
     or 8%+ without (title ends ", NO NEWS"); "CBRS EARLY: big gap under its 50 EMA", "a start-day candidate"; quiet; the
     confirmation at the real open, the news not repeated after a NEWS GAP alert. day.py passes --codenews (codenews_args).
     The EP / power-day / catalyst / launch EARLY heads-ups, every 9:35 alert and gap out of base are unchanged (COHR: "it
     would still be alerted 9:31 gap out of base correct?": yes).
  Tested: Dec 1's real 9:25 pre-market scan, 9:21 news file and themes: 8 (VICR +18.3%, CBRS +16.6%, INFQ +11.8%, AEHR
  +10.3%, HUT +8.9% code news A with GLXY, KEEL, BTDR, MARA, CIFR 5%+, BE +7.5% with PLUG, FCEL, ADEA +6.3%, FIVN +5.2%);
  a made-up 8%+ no-news stock; the 9:31 line on Dec 1's 9:31 prices (CBRS, VICR, AEHR, ADEA, HUT); the merged page in
  Chromium at 9:26 with those alerts, desktop and phone (one pop-up, the voice line, 8 lines in 👀 under News gap, 0 page
  errors); `--regress` the same. No 2-year check (heads-ups), no Launches rebuild (no Launches change). Rules workbook: the
  rows "NEWS GAP heads-up before the open" and "EARLY gap heads-up for a big gap under the 50 EMA".
- **LIVE (the user's "go live", Tue Dec 1 2026 ~4:30 PM ET; branch test/newsgap-low merged with main): the LOW PRIORITY block
  and the news shown without a click.** The user: "with no premarket volume and small gap as fivn and adea, you can list at
  bottom of this whole message, meaning low priority!!!"; "you can look at history yourself to come up with idea"; "when i
  click it would show all in one place right with their news? ... or i have to click one by one?".
  1. **Low priority** (radar/newsgap.py LOW_GAP 8, LOW_VOL 3): its own news, a gap under 8% and a pre-market volume under 3% of
     its average day (ADEA +6.3% on 2%, FIVN +5.2% on 0.3%): at the bottom of the combined alert under "LOW PRIORITY (a small
     gap on almost no pre-market volume):", the title "NEWS GAPS (6): VICR, ... + 2 low priority", the voice "... And 2 low
     priority"; its own 👀 line says "Low priority"; only low-priority ones in a scan = one quiet alert "LOW-PRIORITY NEWS GAPS
     (2): ..." (default priority, no chime or voice). The history behind 3% (radar-tools `pmvolhist`, radar/probe_pmvolhist.py,
     tools/pmvolhist.sh -> radar-data probe_pmvolhist.json; branch test/pmvol-hist only, never meant for main; the code-grade
     log's gap-ups Nov 4 - Nov 30 2026, 15 days, 171, Alpaca's 4:00-9:25 volume vs the 20-day average): gap-ups of 5-8% with
     their own news: under 3% (14) closed over the open 36%, average -2.3% from the open; 3%+ (8) 62%, +1.2%. All 5%+ with
     news: 3-5% (11) 73%, +4.3%; 5-10% (11) 82%, +2.7%; 10%+ (21) 52%, -1.0%. Small samples: told to the user.
  2. **All in one place** (docs/index.html lineEl): a NEWS GAP line in 👀 shows its news, the code's grading and its theme's
     gappers under its title without a click; the lines are saved smallest first so the box reads biggest gap first, the
     low-priority ones last. The combined phone alert's tap opens the portal (was a TradingView chart of SPY).
  Tested: Dec 1's real 9:25 scan (6 + ADEA, FIVN low); the page in Chromium at 9:26, desktop and phone (one pop-up, the voice
  line, 8 lines each with its news, the order VICR ... BE, ADEA, FIVN, 0 page errors); `--regress` the same. Rules workbook:
  the "NEWS GAP heads-up before the open" row.
- **Decided by the user (Dec 1)**: the code's news letter stays as it is ("low priority for now enough for grading/trading");
  I had explained that BE's SpaceX order is "code news C" because a headline alone is C at most, and offered (A) ranking by
  the kind of news or (B) changing the letters: don't raise again unless the user does. 10% of an average day stays the
  under-$10 volume rule ("10% is good").
- **Not tested**: day.py's new pre-open step on GitHub (the files it needs: pm_themes.json, pm_stocks.json, codegrade.json),
  the phone push (a multi-line body), the chime and voice on a real device.
- **For reference**: the estimate for the no-news 9:31 line at 8%+: 109
  in 60 sessions, none on 38 days (daily bars, Aug 28 - Nov 20).
- **First checks (Wed Dec 2)**: alerts.json items with keys ending :newsgap (and summary:newsgap09xx) timed 09:2x; the day
  job's log line "news gap: newsgap: N new"; at 9:31 an :early item titled "... EARLY: big gap under its 50 EMA". Ask the user:
  did the combined alert reach the phone with its lines, did its tap open the portal, did the 👀 box hold every stock with
  its news at 9:28 (the user: "wouldnt it be inside heads up box at 928 when i want to look at it?": yes, the lines stay all
  day; only the combined pop-up fades), and how the voice sounded.
- **Test only: nothing waiting for a go.** test/early-under50 and test/newsgap-low are merged into main. test/pmvol-hist (the
  study tool: radar/probe_pmvolhist.py, tools/pmvolhist.sh, the radar-tools line `case $CMD in newsgrade|pmvolhist)`) is never
  meant for main: the tools job's step is at GitHub's size limit (main was within 4 characters of it; a new command has to
  share an existing line or the workflow stops parsing).
- **Open, the user's call**: the pop-up of the combined alert fades (make it stay?); the sympathy names come from themes.json
  only, so a stock with no theme of its own shows none (CBRS) and a stock outside the theme is never tied (SHAZ with HUT); a
  news gap counts as "alerting today" for a GROUP MOVE like any heads-up (not discussed); the 30%-over-the-52-week-low rule
  is not applied to the NEWS GAP alert (not discussed).
- **How it went**: I told the user the combined alert would show "all in one place" before checking that the 👀 lines were
  collapsed on the page; they had to ask three times. Check on the page what a click really shows before saying yes.

## Status at the end of the session "Radar: EP list HVE sub-tab and alert (Dec 1)" (Tue Dec 1 2026 ~10:20 AM - ~2 PM ET; session_01PkbDamA6hmyGhP93HkCjcZ)

- **LIVE (the user's "go live", Tue Dec 1 2026 ~12:30 PM ET; branch test/hve merged with main): the HVE list (Watchlist tab) and the
  ⚡ ON PACE FOR HVE alert. NOT SEEN ON A LIVE SESSION: the first evening scan with it is tonight's, the first possible alert Wed
  Dec 2 from 9:45.** The user: "sub tab in ep list and alert inside ep box for hve stocks (high volume ver) but our stock liquidity
  stays same"; "it doenst have to be gap day"; "i dotn want ep/list other reuqirmeents changes ... we do this as sub list"; "hve
  regardless it gets to list"; HV1 "agreed but still keep it in our hve"; "agree with projections so i can position right"; "for
  alert we can add 4%+"; "945 is good"; "20 trading days enouhg for this kind of list"; buyouts off: "agree"; example SHAZ Nov 30
  2026 (8.14M shares vs its record 7.01M of Nov 17, +25.1%, under its 50 EMA so not on 1-EP/GAP).
  1. **The tags** (published: TradingView "Highest Volume Ever"), an UP day (close over the close before), one a day, the
     strongest: HVE = volume over every earlier day of the whole history; HVIPO = a stock listed under 250 sessions, over every
     day but its first; HV1 = over the 250 sessions before (a stock listed a year+).
  2. **The records**: radar/hvol.py -> radar-data hvol.json (Yahoo's whole DAILY history: period1=0&interval=1d; range=max
     serves weekly / monthly bars for an old stock, which broke the first study run), every Saturday in ath.yml, by hand radar-tools
     `hvol`. A row holds the record before a cutoff ~18 months back; the scan's own bars give every day since, so Tuesday is read
     against Monday without waiting for Saturday. A split since the read is rescaled from ref_close. An old stock without a row:
     HV1 only.
  3. **The list** (scanner/hve.py, called by launch.py in the evening scan only -> setups/hve.json; the 1-EP/GAP rules untouched,
     Launches untouched): on = liquid on its tagged day (the Launches liquidity), the newest tagged day; no gap / 50 EMA / 200 SMA
     rule, any up day. Off = a close under the close of the day before the tagged day ("Off under"), a newer tagged day, 20
     sessions (settings "hve" look), your x (picks.json removed_hve, hidden by the page), or pinned: 5+ sessions after the day
     with an average daily range under 3.2% (SGRY Oct 26, BRZE Oct 20, PTC Oct 5 2026). The page: list button HVE between START
     DAYS and TREND, buttons All / HVE / HVIPO / HV1, the box "Up 4%+ days only", Download for TradingView, the tag next to the
     ticker on the other lists' rows (hveTag).
  4. **The alert** (radar/alerts.py find_hve, key SYM:hve, a TRIGGER, box ⚡, tab Watchlist; day.py passes --hve setups/hve.json
     `watch`): from 9:45, up 4%+, relative volume for the time of day x the 20-day average volume > the record of the whole
     history (HVIPO: the record without the first day, a stock under a year); no HV1 alert. True state: out to ↓ Dropped out
     while it no longer projects a record or is under +4%, back silently. The every-alert rule 30% over the 52-week low applies
     (the user: "ok for now"); the 3-SETUPS 200 SMA filter does not. Voice: "On pace for highest volume ever, S H A Z, volume
     2.6 times".
  5. **Study** (scanner/probe_hve.py, radar-tools `hve` -> probe_hve.json; liquid stocks, Dec 2024 - Nov 2026): HVE up 4%+ (224)
     ran 20%+ in 10 / 20 sessions 27% / 36%, failed in 5 33% (plain 4%+ up days on 1x: 14% / 27%, 32%); HVE up under 4% (84) failed
     49%; HVIPO up 4%+ (21) 29% / 48%; HV1 up 4%+ (476) 11% / 21%: no edge (told the user; kept on the list by their choice). Off
     rules on HVE up 4%+ (202, 74 runners): body's low lost 34% of the runners (median 6 sessions on), day's low 18% (14), the
     close of the day before 9% (35), 50 EMA twice 18% (24). "After 3:30 PM" vs the close not tested (needs minute bars).
  Tested: 109 tagged days of 60 sessions vs our own saved bars, all match; six read on charts (CGON, HAWK, VVV, SHAZ, GMAB,
  CRWV); find_hve with stand-in quotes; the page in Chromium, desktop and phone, before and after the merge with main (list,
  buttons, 4%+ box, search, download, APP's HV1 tag on 1-EP/GAP, a stand-in SHAZ:hve in ⚡ and a lost LIND:hve in ↓ Dropped
  out), 0 page errors; `--regress`: every agreed example the same. No 2-year catalyst check (a new list beside the engine; its
  own study above, asked first). setups/hve.json on main now = the dry run of the Nov 30 close on this code (27 names: 8 HVE, 2
  HVIPO, 17 HV1; SHAZ, LIND, SMMT of Nov 30), so the list shows before tonight's scan. Rules workbook: the rows "HVE: record
  volume days" and "ON PACE FOR HVE". New radar-tools commands (radar/study.sh): `hve`, `hvol`, `hvedry` (-> hve_dry.json).
- **LIVE (the user's "go live", Tue Dec 1 2026 ~1:15 PM ET; branch test/hve-orh merged with main): the HVE alert fires on the
  5-minute opening range breakout, and the ⚡ box has type tabs.** The user: "hve alerts would in in episodic box and sub type and
  alert once a day with read out?"; "945 change to 5min breakout time, whenever its breaking out ouf 5min orh thats when we check
  volume"; "1# do it"; "no need for todays low ... my bot does low of day"; on my warning that the pace is rough 9:35-9:45:
  "thats why i places breakout of openign range high 5min".
  1. radar/alerts.py find_hve: from 9:35 (was 9:45): up 4%+, the price over its 5-minute opening range high (opening_range_high,
     read once a run), and then the pace projecting a record. Out of the box also when back under that high. The text says the
     opening range high, no stop. This replaces point 4's "from 9:45" above.
  2. docs/index.html: type tabs in ⚡ (All / Power day / EP / EP pullback / HVE, key radar-alerts-eptype), like 👀, ↓ and 🎯.
     Not built (offered, not chosen): an HVE tab of its own in ↓ Dropped out (a failed one counts under "⚡ EP").
  Tested: find_hve with stand-in quotes (fires 9:36 over the high, nothing 9:34, nothing back under it); the page in Chromium
  on Dec 1's real alerts + a stand-in SHAZ:hve, desktop and phone (All 6, Power day 1, EP 1, EP pullback 3, HVE 1; the HVE tab
  shows only SHAZ), 0 page errors; `--regress` the same. No 2-year check, no Launches rebuild (an alert's timing and a page
  tab). Rules workbook: the "ON PACE FOR HVE" row.
- **LIVE (the user's "go live and wrap up", Tue Dec 1 2026 ~2 PM ET; branch test/hve950 merged with main): the 9:50 check of an
  ON PACE FOR HVE alert.** The user: "you can have another confirmaiton lets say around 945-950 to verify that todays it hve
  day", "agreed do it" (my picks: 9:50, confirmed loud, faded quiet). radar/alerts.py hve_check (key SYM:hve950; inside
  find_hve, fed state items): each stock whose ON PACE alert came before 9:50 gets one line at the first check from 9:50 that
  has its quote (a stock on no list: the next 5-minute check, the text still says "at 9:50"); only the volume pace is read
  again. Over the record: "SHAZ HVE CONFIRMED at 9:50 +8.7%" (a trigger by its title, is_trigger; voice "H V E confirmed, S H
  A Z, volume 2.7 times"; stays in ⚡, the HVE tab; left out of update_holding). Not: "LIND HVE pace faded at 9:50: OUT"
  (quiet; the page files it in ↓ Dropped out). An alert from 9:50 on gets none. Tested: stand-in quotes (nothing 9:49; 9:50
  one confirmed, one faded; no repeat; a 9:52 alert none); the page in Chromium on Dec 1's real alerts + stand-in lines,
  desktop and phone, 0 page errors; `--regress` the same. No 2-year check, no Launches rebuild. Rules workbook: the row "HVE:
  the 9:50 check".
- **Test only: nothing** (test/hve, test/hve-orh and test/hve950 are all merged into main).
- **Offered, not chosen**: an HVE tab of its own in ↓ Dropped out; "after 3:30 PM" vs the close for the off rule (needs minute
  bars). **Kept by the user's choice against the numbers**: HV1 on the list (no edge in the study), HVE days up under 4% on the
  list (failed 49%), the alert from 9:35 (the pace is rough before 9:45: the opening range breakout is the user's filter).
- **Not tested live**: the alert and its 9:50 check on real prices; the x saving to GitHub; the Saturday hvol step; a split rescale.
- **First checks**: Wed Dec 2 at 9:50, an alerts.json item with key ending :hve950 for each :hve item timed before 09:50; tonight's scan log line "hve: N on the list" and setups/hve.json dated Dec 1; Wed Dec 2 from 9:35 an
  alerts.json item with key ending :hve, in ⚡, read out; Sat Dec 5 hvol.json saved_at.
- **How it went**: I skipped the user's questions once while building ("you dint answer my questiosn"): answer every question
  of a message first, then build.


## Status at the end of the session "Radar: HUT contract news missing in pre-market table (Dec 1)" (Tue Dec 1 2026 ~8:15 AM - ~11:30 AM ET; session_01PkbDakeBNt5wzkBVxXsZho)

- **LIVE (the user's "1#go live", Tue Dec 1 2026 ~8:50 AM ET; branch test/pmnews-deal merged with main): the pre-market News
  text for contracts, and the Sector move label.** The user: "hut had a news this morning for new contract deal its not sowing
  her"; "infq shows as software gapping up, howver infq had nvda deal....and infq is quantum its not software". radar/codegrade.py
  only (the news part: classify, best_headline, sector_moves); no grade rule, no Launches, no alert rule.
  1. **Contract / agreement** (HUT Dec 1: the row read "IN THE UNITED STATES DISTRICT COURT ... ($35,400M = 524% of the market
     cap)", the 📰 link a court notice): the text, the link and the amount come from the release that holds the deal; the amount
     is that release's first dollar figure, the title's (money_first: "Hut 8 Signs 18-Year, $7.2 Billion Lease ..." = $7,200M,
     107% of the market cap; $35.4 billion was all of Hut 8's leases together, further down the same release), not the biggest
     figure of every filing. A court paper filed as an exhibit (LEGAL: a settlement notice, a stipulation) is never the text.
     This can change a contract's A / B / C on other stocks (the amount vs the market cap); HUT stays A.
  2. **Headlines**: a deal with a dollar amount comes before sale talk; a "master ... agreement" is a deal, not sale talk (HUT:
     "Hut 8 Signs $7.2 Billion Data Center Lease Agreement", not "... Master Buyout Agreement with American Bitcoin ...").
  3. **Sector move, the order**: 3+ gappers of its theme, then 3+ of its group (stocks.json `group`), then 5+ of its themes'
     family (themes.json `category`: AI & Semis, AI Infrastructure ...; FAMILY_MIN); the old industry tag only for a stock with
     no theme and no group, counting only such stocks. INFQ (alone in Quantum Computing) reads "No company news", not "Sector
     move: Software" (the crypto miners MSTR, CLSK, BTDR, SHAZ carry the Software tag; HUT's tag is "Consumer Lending").
  Tested: radar-tools `pmnews 2026-12-01T08:06` and `codelive` on the test branch vs the live files (56 gappers): HUT and INFQ
  as above; 11 labels change, no news grade changes (AEHR / ICHR "AI & Semis", BE / STRL "AI Infrastructure", SBET "Crypto
  Treasuries"; BRUN, RELY, SECZ lose a junk industry label). Confirmed on the live 8:56 AM run (HUT the lease text and link, INFQ
  "No company news"). **Known loss, told to the user, who went live as it is**: the
  miners USAS / EMAT lose "Sector move: Mining & Metals" (their themes and groups had under 3 gappers); offered: allow the
  industry tag when a stock's whole group shares it. No `--regress` (nothing under scanner/), no 2-year check, no Launches
  rebuild. Rules workbook: the "News for every 5%+ gapper" row.
- **New test tool**: radar-tools `newsraw [--find=Word] SYM ...` (tools/newsraw.sh, radar/probe_newsraw.py -> radar-data
  probe_newsraw.json): what the news code sees for a stock (each filing's documents, the one picked, their first words and
  dollar figures; every headline the feed tags with it and how it was read); `--find` searches every headline of the window.
  The tools job's step is at GitHub's size limit: new commands go in their own script under tools/.
- **LIVE (the user's "go test it and then go live", Tue Dec 1 2026 ~9:00 AM ET; branch test/yahoo-news merged with main):
  Yahoo as a second headline source.** INFQ gapped 17% on its NVIDIA news (the user's screenshot: "Infleqtion $INFQ plans to
  install the first neutral-atom quantum computer at NVIDIA's quantum research center ..."): none of the 926 headlines Alpaca
  carried from the Nov 30 close to 8:35 AM names Infleqtion or INFQ, no SEC filing; Yahoo had Business Wire 5:00 AM and MT
  Newswires 5:58 AM. The user: "2b#yes cand be as 2nd source". radar/codegrade.py: headlines(..., yahoo_from=) adds
  yahoo_headlines (Yahoo's search, the newest 12 items a stock, 8 at a time, 25 seconds a run at most: YAHOO_BUDGET; published
  since the last close, tagged with the stock, not from the opinion / after-the-move sites: YAHOO_SKIP) to Alpaca's for the
  news runs and the grading (live()) and for the morning alerts' news line (stock_news, today's part); earlier_news (the last
  2 sessions) stays Alpaca only. Both sources go through best_headline as before (the biggest kind of event, the earliest of
  that kind); a headline alone stays news C. Yahoo not answering = Alpaca's only (a print, no error).
  Tested: the saved Yahoo answers through the filter (INFQ, HUT, BE, CBRS), then radar-tools `codelive` on the test branch
  next to the live 8:56 AM run (57 gappers): no news grade and no grade changes; Yahoo answered from GitHub; 8 labels gain
  their own news (INFQ "Deal / contract (headline): Infleqtion, Nvidia to Collaborate on Quantum Error Correction ... (MT
  Newswires 5:58 AM ET)"; BE the SpaceX order, IBD 8:24 AM; AEHR an order, FAC, OPTX, ADEA a buyback, SNDX, REAX), HUT's and
  CBRS's headlines an hour or two earlier (PR Newswire 6:30, GlobeNewswire 5:00). The portal legend (News) and the rules
  workbook ("News for every 5%+ gapper") say it. No `--regress`, no 2-year check, no Launches rebuild.
  **To watch**: Yahoo's newest 12 items only: on a very busy stock the morning's release can roll off later in the day (the
  alerts' news line after the open); headline picks of after-the-move pieces (BE: "Bloom Energy Rockets On Huge SpaceX AI Data
  Center Order" at 8:24 AM, not the 4:19 AM "Market Chatter: SpaceX to Deploy Bloom Energy Systems ...", which has no deal
  word); Yahoo refusing GitHub's servers some day (the job's print "yahoo headlines: ... not answered").
- **LIVE (the user's "1#agreed.. 2#agreed..think deeply figure it out correctly...combine them come up something
  dependable", then "gp live", Tue Dec 1 2026 ~9:40 AM ET; branch test/news-grade merged with main): one evidence ladder for
  the news grade, and the code's news handed to the 8:45 grading.** Asked by the user: "these updated news and sources would
  it help premarket grading?".
  1. **The ladder** (radar/codegrade.py; each row carries `evidence`): filing (an SEC filing or its release) / release (the
     company's own release on a newswire: is_wire = Yahoo's publisher Business Wire, PR Newswire, GlobeNewswire, ACCESS
     Newswire, Newsfile, or a feed item whose link is an article on those sites; own_title = the company's name or ticker
     starts within the first 25 characters, OWN_WITHIN) / headline (a report: news C at most, as before) / none. The safety
     lock on Claude's A / B (Nov 4) already accepts the same newswires as a primary source. A company release is read by
     classify() on its title only (release_news, in use_headlines, weak rows only): an offering F, "to be acquired by ... for
     $ / per share / in cash" (no talks / report words) or an FDA approval A, positive trial data B, a customer contract by
     its amount; a results / product title stays a headline. The graded rows are graded again after it (`_cmb`, combine).
  2. **The contract reader** (contract_read; filings and releases): the first dollar figure; NOT_SALE words around it (credit
     agreement / facility, loan, notes, offering, repurchase, buyback, dividend, settlement, a securities / asset purchase,
     to acquire, merger, invest...) = "Financing / other agreement", news C; NOT_FIRM before it ("up to", potential, IDIQ) =
     B at most.
  3. **The 8:45 grading's input** (radar/premarket_build.py code_news, in prepare): each to_grade.json row gets `code_news`
     from radar-data codegrade.json / pmnews.json of the day (what the code found, its words, what it rests on, the links,
     the earliest headline and its time, warnings, a note that it is a lead, not a fact or a grade). **The scheduled task's
     prompt (trig_01EhkhyMeC5yC4H4sFxsqUVQ) is NOT changed**: update_trigger refused it from this session ("a routine's
     instructions can be changed only from the conversation the routine posts into"), not worked around. The paragraph the
     user agreed to ("CODE LEADS (the user, Dec 1 2026): a row of to_grade.json may carry code_news: what the repo's code
     found for that stock before you (the SEC filing or company release it read, the amount, the earliest headline with its
     time, and their links). It is a lead, not a fact and never a grade. Open its links first and confirm what they say
     yourself; still run searches a and b. If your searches find nothing but code_news names a filing or a company release,
     read that before writing "No company news found". If what you read disagrees with code_news, go by what you read.", to
     go at the start of step 5) has to be added from the grading's own session (session_01PkbDanMRsWYc9PUezGyf1N): the user
     was told. Until then the grader sees code_news in to_grade.json as data with its own note, and may or may not use it.
     First real use: Wed Dec 2, 8:45 (not test-run: a daytime run would publish grades).
  Tested: radar-tools `newsgrade` (tools/newsgrade.sh, radar/probe_newsgrade.py -> probe_newsgrade.json), the code-grade log
  Nov 4 - Dec 1 (650 gappers, 18 days, the feed's history only: Yahoo keeps none): 84 with a company release, 1 news grade
  changed (SMMT Nov 30 "Positive Topline Results from Phase III HARMONi-3": C -> B; Claude C; not eligible, grade "—"), no
  new A; no SEC contract with a dollar figure in the month. `codelive` on the test branch vs the live run (Dec 1): no grade
  changed (AEHR / FAC / OPTX releases name no amount: C). Made-up titles through the real step: a $300M order on $1B = A, a
  priced offering = F, a $500M credit agreement = C, a "sources say" report = C. The first test run failed on my bug (the
  article variable overwrote a counter): fixed, re-run passed. No `--regress`, no 2-year check, no Launches rebuild.
  Told the user: of 17 code / Claude disagreements on gap-ups in the log, 13 are earnings reads, 4 headline-only (TLN, SITE,
  CGON, INSM: the new rule lifts none): the earnings reader is where agreement would be gained.
- **LIVE (the user's "im accepting your recommendation", then "go live", Tue Dec 1 2026 ~10:25 AM ET; branch
  test/news-labels merged with main): a buyback, a settlement and an investment in the company are named, not graded.** The
  user: "Isnt offering should be A for gao downs?"; "buybacks, settlements should be some kind of grading or investment, u
  can run to see how it holds". The study (scanner/probe_newskinds.py, radar-tools `newskinds` -> probe_newskinds.json; 9,329
  gaps of 5%+, Jun 6 2025 - Nov 30 2026, the feed's own headlines; 76% of the gap-ups had none, so the counts are low):
  gap-downs on an offering (53) closed over the open 49% vs 53% for all, -1.3% after 5 sessions vs +0.6%, +1.3% after 20 vs
  -0.2%: an ordinary gap-down, **stays B**; gap-ups on an offering (11): 73% closed over the open, -11.7% after 20, 22% up:
  **stays F**; buyback gap-ups (34): 62% closed over the open vs 46%, -1.9% after 5, -0.7% after 20, 5%+ of the market cap
  no better; settlements 5 cases (LQDA Oct 14 2026: +33% gap, +62.7% after 20), investments 17, mixed. So (radar/codegrade.py
  named_news, BUYBACK / SETTLED / INVESTED, in classify after the contract branch, and inside it when the amount is no
  customer contract): "Buyback", "Settlement", "Investment in the company", news C, with the amount vs the market cap; a
  customer contract in the same title comes first (contract_read reads the clause that holds the amount). Headline kinds
  "Settlement" and "Investment" added (reports: "... (headline)", C). An offering release on a gap-down now says what it is
  in the reason. Tested: sample and real titles (ADEA, LQDA, SMMT, MRVL, a credit agreement, a contract + buyback title);
  `codelive` on the test branch vs the live run: no grade changed, ADEA "Buyback ... (GlobeNewswire 8:05 AM ET, the company's
  release) ($150M = 9% of the market cap)". No `--regress`, no 2-year check, no Launches rebuild. Rules workbook: the same
  row.
- **LIVE (the user's "fix the issue in a way that it doenst miss its important news !!!!", then "go live", Tue Dec 1 2026
  ~11 AM ET; branch test/news-seen merged with main): the day's headlines are kept.** BE read "Deal / contract (headline)"
  at 9:21 and "Sector move: Fuel Cells & On-site Power" at 10:13: Yahoo lists only a stock's newest items, the SpaceX order's
  headlines had rolled off, and the pick was a Barron's round-up. radar/codegrade.py: every Yahoo item a run sees is saved
  for the day in radar-data **news_seen.json** ({day, saved_at, seen: {SYM: [items]}}; seen_load / seen_merge / seen_save;
  up to SEEN_KEEP 60 a stock, the oldest first); headlines(yahoo_from=) reads it (NEWS_SEEN = the file the job fetched, else
  radar-data's copy over raw.githubusercontent.com), adds what Yahoo lists now (YAHOO_COUNT 40 items asked, was 12) and
  saves it where the job asks (NEWS_SEEN_OUT: only codegrade.yml sets it, so test runs and the alerts never write it); the
  alerts' news line (stock_news) reads it too. A new day starts empty. LIST_ART: round-ups ("... and More Stocks That
  Explain Today's Market", "Social Buzz", "In Focus", "a, b, c and more") are no headline; deal words + "taps", "deploys",
  "selects", "chosen". .github/workflows/codegrade.yml: fetches news_seen.json, exports the two variables, publishes it with
  pmnews.json / codegrade.json.
  Tested: the logic locally on BE's case; radar-tools `seentest` (tools/seentest.sh -> codegrade_test.json +
  news_seen_test.json; 52 gappers, 10:22 AM): 115 items kept for 26 stocks (Yahoo honoured 40: up to 14 usable a stock);
  Yahoo silent + the kept file = every row as with Yahoo; Yahoo silent + nothing kept = 4 lost their news (INFQ, OPTX, VICR,
  MLTX). BE: "Market Chatter: SpaceX to Deploy Bloom Energy Systems to Power AI Data Center in Texas (MT Newswires 4:19 AM
  ET)". **Not run: codegrade.yml itself with the file** (a manual run publishes to the portal): first real run Wed Dec 2's
  8:05 news run: check radar-data news_seen.json exists with day 2026-12-02 and the job's "kept headlines: ..." print path
  worked (pmnews.json built as usual). Limits told to the user: the file is filled by the pre-market runs (8:05-9:20) for
  the 5%+ gappers only; a stock first looked up after the open reads Yahoo fresh. No `--regress`, no 2-year check, no
  Launches rebuild. Rules workbook: the "News for every 5%+ gapper" row.
- **Explained to the user (Dec 1)**: there are two graders. The code's grade (radar/codegrade.py, no Claude) is what all of
  today's changes are in; Claude's 8:45 grade (the scheduled task) is the official one the alerts and Launch laggards use.
  The CODE LEADS paragraph is for the second: it lets Claude's grading start from what the code found.
- **The 8:45 task's paragraph**: the user pasted it into the grading's conversation (10:09 AM); it answered it will follow it
  from the next run, but the stored instructions are unchanged (get_trigger: no "CODE LEADS", updated Nov 2). Told the user
  to ask that chat to save it in the task's own instructions.
- **First checks**: Wed Dec 2's 8:05 news run: pmnews.json rows with a headline from a wire (Business Wire, PR Newswire,
  GlobeNewswire, MT Newswires); a contract row's text and amount; "Sector move: <theme family>" rows.
- **Test only (never meant for main)**: branch test/news-kinds: the study tool (scanner/probe_newskinds.py, tools/newskinds.sh,
  the radar-tools `newskinds` line) and its result on radar-data (probe_newskinds.json). The five other branches of this
  session (test/pmnews-deal, test/yahoo-news, test/news-grade, test/news-labels, test/news-seen) are all merged into main.
- **Known gaps, told to the user, no go asked**: the miners (USAS, EMAT) lose "Sector move: Mining & Metals" when under 3 of
  their own theme / group gap (offered: allow the industry tag when a stock's whole group shares it); the contract reader
  can't tell which side of a lease or deal the company is on; a results or product release title is never graded (AEHR / FAC /
  OPTX Dec 1: orders with no dollar figure stay C); an index addition (SITE Nov 17, Claude B) has no code rule.
- **Open for the user**: one message to the 8:45 chat ("Add that CODE LEADS paragraph to this scheduled task's own stored
  instructions, at the start of step 5, and confirm when it is saved"): until then the rule lives only in that
  conversation's memory. Not raised again unless asked: offering = A on gap-downs (the study: keep B, accepted).
- **First things to check (Wed Dec 2)**: 8:05 AM: radar-data news_seen.json exists, day 2026-12-02, and pmnews.json came out
  as usual (codegrade.yml never ran with the file: if the news run failed, the two `news_seen` lines in codegrade.yml are
  the first suspects); pmnews.json / codegrade.json rows carry `evidence`, a wire headline (Business Wire, PR Newswire,
  GlobeNewswire, MT Newswires) where the feed had none, a "Buyback" / "Settlement" / "Investment in the company" label if
  one gaps, a company-release grade (`evidence`: release) if a deal with a dollar figure gaps; 8:45: the grading's
  to_grade.json rows carry `code_news` and its reply shows it opened the code's links (get_trigger: whether "CODE LEADS" is
  now in the stored prompt).
- **How it went**: two test runs caught my own mistakes before main (my new probe had overwritten the older
  radar/probe_news.py: restored; the release step reused a counter's name: the full run failed, fixed). The user asked "?"
  after a long silence and "why $hut still shows old": say when a push lands between two runs and when the page will show
  it. A plain "Ok" / "Do it" after "say test it" was taken as the go to test, never to go live.

## Status of the session "Radar: COHR gap out of base — no alert (Dec 1)" (Tue Dec 1 2026 ~10 AM ET -; session_01PkbDanPyQUWFp8Dzxw4eZW; in progress)

- **LIVE (the user's "go live", Tue Dec 1 2026 midday; branch test/gob-lists merged with main). NOT SEEN ON A LIVE SESSION: the
  list of base highs is first built by tonight's evening scan, first real check Wed Dec 2 at 9:31.** The user: "why cohr didnt
  alert as gap out of base improtant one" (COHR Dec 1: opened 250.16 over its Nov 11 base top 245.73, the user's blue line; on
  1-UPDAY, 2-POOL and START DAYS, 18% under its 200 SMA 296.22, so no 3-SETUPS row; find_gob read Launches and 3-SETUPS only).
  1. **Gap out of base checks every list** ("make sure it checks all of my wl not only launches and seutps"): scanner/launch.py
     gob_watch (the evening scan only, --watchlist; a Follow-button rebuild keeps it) reads every stock on 1-EP/GAP, 1-UPDAY,
     2-POOL and START DAYS with the Launches engine, like a pick from the day it came on its list, for its base high only
     (gap_base_level, with gap_base_ok: ADR 4%+, 600K+ shares, $30M+ a day, market cap $700M+) -> launch.json
     `gob_watch` {date, rows}. No 200 SMA rule (the alert says "closed under its 200 SMA $..."). radar/alerts.py gob_rows /
     find_gob / row_of / since and the page's own check read it. Nov 30's close (radar-tools setupsdry on the test branch):
     185 rows, 83 stocks not already covered by a Launches / 3-SETUPS row (31 under their 200 SMA). Dec 1 would have added COHR
     and POWL (Start days: opened 169.75 over 166.44).
  2. **The open over the 50 EMA** ("gap out of base add 50 ema rule.it has to be above 50 ema"; "as long as today alert day
     its above 50 ema thats all matters"): gob_of, for every stock (Launches and 3-SETUPS rows too), last night's 50 EMA. The
     Launches row's "gap out of base" tag and the scan's gap_out_today do NOT use it (told to the user, no answer).
  3. **The gap alert at any volume until 9:50** ("agree with a and b"; COHR 0.58x at 9:55): the :gapbase alert rings at 9:31
     with the pace and "volume under 1x: the 1- / 5-minute entry alerts wait for 1x"; the 1- / 5-minute entries and the 9:50
     check keep 1x (Nov 16); from 9:50 the gap line holds in 🎯 only at 1x+ (else ↓ Dropped out, as before).
  4. **Type tabs in 🎯 Pattern breakouts** ("we have added types for heds up and dropped out, i wan tyou do same for patterns
     box"): Breakout, Breakout confirmed, Gap out of base, Pop, 3-SETUPS, TREND, Other (docs/index.html PK, `radar-alerts-pattype`).
  Tested: `--regress` every agreed example the same; find_gob on Dec 1's live file with the dry build (COHR, POWL, AZTA);
  the merged page in Chromium on Dec 1's alerts, desktop and phone (tabs, a click, 0 page errors). Not seen: the page's own
  desktop pop-up for a list stock's gap. No 2-year check (offered twice, the user went live). No Launches rebuild (picks.yml
  does not build gob_watch). Rules workbook: the "Gap out of base" row, the "Alert boxes hold what holds" row.
- **LIVE (the user's "go live", Tue Dec 1 2026 ~1 PM ET; branch test/gob-flat merged with main). NOT SEEN ON A LIVE SESSION:
  first check Wed Dec 2 (the flat-base tag needs tonight's evening scan).**
  1. **The exchange's opening print corrects a wrong gap** (AZTA Dec 1: the job's open 50.42 = Yahoo's, an early small trade;
     Nasdaq's opening auction 50.00, 6,853 shares at 9:30:01, the user's chart; base high 50.06: "azta isnt gap ut of base",
     then "but i still want to see alert at 931 am so i dont miss them"; radar-tools `opencheck SYM ...`, tools/opencheck.sh,
     radar/probe_open.py -> probe_open.json: COHR's official open 250.00 vs the job's 250.16, POWL 169.75 both). Alpaca's free
     plan is 15 minutes late, so the 9:31 alert still goes by Yahoo's open; from 9:47 radar/alerts.py gob_open_check reads the
     opening print once a stock (official_open: the biggest trade of 9:30-9:31 with condition O or Q, 100+ shares; state
     gob_open / gob_bad) and an open at or under the base high sends "AZTA NOT a gap out of base: opened $50.00" (key
     `:gobopen`, filed in ↓ Dropped out, its 🎯 Pattern tab; the voice "Gap out of base cancelled, A Z T A, it opened under
     its base high"); gob_of then returns nothing for it: the gap lines leave 🎯, the plain breakout alert is free again.
     The user had dropped "the official open from Alpaca" on Nov 10: told twice, they agreed to this narrow use.
  2. **Flat base in the gap alert** ("both cohr and powl is flat base", "cohrs 29th 11th and yesterdya was the touch same
     range high zone", "cohr base is since ocotber 16th", "powl is aorudn 18-19 bars"): scanner/launch.py flat_touches: the
     highs of the last 45 sessions within 1.5% of the base high, 3+ separate times, none trading through the zone, the way
     down through it no touch -> follow()'s `gap_base_flat` {n, lo, hi, since} (Launches rows, 3-SETUPS live, gob_watch). COHR
     4 (Oct 21 243.64, Oct 29 246.90, Nov 11 245.73, Nov 30 247.36; the user named the last 3, asked whether Oct 21 counts:
     no answer), POWL 4 (Nov 3, 19, 23, 30), AZTA 3. The title "COHR GAP OUT OF BASE · FLAT BASE, 4 touches", the text
     "flat base: 4 touches of $243.64-$247.36 since 2026-10-21", the voice "..., gap out of base, flat base, 4 touches, ...".
     A tag only: no buy point, list or pattern name changes (the engine's own "Flat base" pattern, 25+ sessions and 15% deep
     at most, is untouched). About 3% of the example stocks' days with a base top over the close carry it.
  Tested: `--regress` the same; gob_open_check with Dec 1's real prints fed in (AZTA cancelled at 9:48, COHR / POWL kept, the
  state read back on the next run); the merged page in Chromium with a COHR flat-base line and an AZTA correction line
  added to Dec 1's alerts, desktop and phone, 0 page errors. Not tested: the Alpaca read from inside the live job; the voice
  heard. No 2-year check (a tag and a correction). Rules workbook: the "Gap out of base" row.
- **LIVE (the user's "go live...", Tue Dec 1 2026 ~2:30 PM ET; branch test/list-breakout merged with main). NOT SEEN ON A LIVE
  SESSION: the base highs are built by tonight's evening scan, first check Wed Dec 2 from 9:35.** The user: "$hut i meant
  breakout base breakout alert..why not?!!!!im talking about patterns engine breakout why not???" (HUT Dec 1: START DAY 9:36
  at 63.26, on no list the night before, 23% under its 200 SMA; through its base high 64.58 later with no 🎯 alert: the
  breakout alert reads Launches, laggards and 3-SETUPS rows only). "agree a +b"; "only new a+b stocks and lets see how does it".
  1. **The 🎯 breakout alert for more stocks** (radar/alerts.py find_list_breakout, key `:breakout`, title "HUT breakout:
     Base top"): **A** a stock on 1-EP/GAP, 1-UPDAY, 2-POOL or START DAYS without a Launches / 3-SETUPS row; **B** a stock
     whose START DAY alert fired today (launch.json gob_watch rows marked `sw`: scanner/launch.py gob_watch now also reads
     every start_watch_of candidate, 357 on Nov 30; the alerts read an sw row only once `SYM:start` is in sent:
     doc["_started"]; such a stock can then get the gap out of base alerts too). The level = the same gob_watch base high.
  2. **Its own three rules, for these stocks only** (Launches / 3-SETUPS breakouts unchanged): the price over the base high
     AND over the 5-minute opening range high (opening_range_high, kept in state lb_orh), a volume pace of 1x+ (LB_RV; under
     it no alert: "we need volume 1x+ so it gets to alerts we dont want everything get there"), read out loud all day ("i
     need it loud read out even after 945 am..if volume low the. Quiet"; a first build was silent after 9:45 under 2x:
     dropped). No 50 EMA and no 200 SMA rule ("no need 50 ema here!!!"): the text says "still under its 200 SMA / 50 EMA".
     Not on a gap-out-of-base day.
  3. **A bigger high right above is the level** (the user, ARXS: "been range bound and 3mon 1month hgih too clsoe,it
     shouldnt haev triggered"): in gob_watch a 3-, 6- or 12-month high within half an ADR over the level lifts it (ARXS
     54.99, its 20-day inner base, -> 56.00); 56 of 541 rows on Nov 30. gob_watch rows only: it moves their gap-out-of-base
     level too (told to the user before the go); Launches rows untouched (the engine still rings an inner base there: ZS
     Nov 30 "Inner base, 250.00").
  Tested: `--regress` the same; radar-tools setupsdry on the test branch (Nov 30's close) + Dec 1's live file at 1:55 PM: HUT
  (65.82, 1.3x) and BE (229.42 over 220.50, 2.5x) ring, ARXS not (56.00), RIOT / FIGR / EQPT / SOLS not (0.5-0.8x). The page
  after the merge with main: 0 errors (the alert reuses the breakout line; not seen with a list breakout line in it). Not
  tested: the minute each would have fired; opening_range_high inside the live job for these. No 2-year check (offered
  three times, the user went live). Rules workbook: the "Base breakout of a list stock" row.
  **If the same three rules applied to every 🎯 breakout** (shown to the user, no decision): of Dec 1's 30 Launches / 3-SETUPS
  breakout alerts 20 were under 1x when they rang, 3 not yet over the 5-minute range high (GRND, TRVI, EL).
- **LIVE (the user's "test it then go live", Tue Dec 1 2026 ~3 PM ET; branch test/gob3 merged with main). NOT SEEN ON A LIVE
  SESSION: first check Wed Dec 2.** **Gap out of base: one entry alert, the 3-minute opening range high** (key `:gob3`, "COHR
  gap out of base: 3-min high broke", from 9:33, 1x+, the stop the range's low), in place of the 1-minute and the 5-minute
  ones (`:gob1` / `:gob5`, no longer sent; the page still knows them for old lines). The user: "lets just do only one 3 alerts
  too much for this kind of move.. 931 good..and maybe we just do 2min/3min orh breakout... instead of 1min and 5min what you
  recommend?so we have 2 alerts instead of 3" (AZTA Dec 1 rang 9:31, 9:31, 9:37); Claude recommended the 3-minute (the ⚡ EP
  alerts and the 📊 box use it) and told the user their own entry is the 5-minute high. The 9:31 gap alert, the 9:47 official
  open check, the 9:50 volume check and the 2x notice are unchanged. radar/alerts.py find_gob / still_holds / main, the page
  (voice "gap out of base, 3-minute high", box, tab, end-of-day names), the legend, the rules workbook. Tested: `--regress`
  the same; find_gob at 9:31-9:40 (gapbase from 9:31, gob3 from 9:33), gob_range on a made-up first 5 minutes, still_holds
  before / after the break; the page with a COHR gob3 line, desktop and phone, 0 errors. No 2-year check (an alert's timing).
- **Answered, no change**: the engine's "Flat base" pattern (25+ sessions, 15% deep at most) does not read COHR / POWL as
  one, on a list or not; the user's flat base = the new touch tag. Offered: the engine's pattern following the user's
  definition (a main pattern change, the 2-year check first). C (the base breakout for all 902 launch-watch stocks): 44 were
  over their 1-month high on Dec 1; the count with the engine's base rule not run.
- **Offered, no answer**: the 9:50 line read out as "Gap out of base, C O H R, out, volume 0.6 times" (today "Heads up, C O H
  R"; an OUT line is filed in the silent ↓ box); Launch laggards and the 50 EMA undercut tab
  are not checked for gap out of base.
- **First checks (Wed Dec 2)**: launch.json `gob_watch` dated Dec 1 after tonight's scan; a `:gapbase` alert of a list stock
  at 9:31 in 🎯 under its "Gap out of base" tab, read out; a low-volume one moving to ↓ Dropped out at 9:50; `gap_base_flat` on
  launch.json rows after tonight's scan; alerts.json state `gob_open` filled about 9:47 for each stock with a `:gapbase`.

## Status of the session "Radar: EP watchlist & alert box rules (Dec 1)" (Tue Dec 1 2026 ~8 AM ET -; session_01PkbDaivJS1WpWZc7thMQmh; in progress)

- **LIVE (the user's "1#go live", Tue Dec 1 2026 ~8:45 AM ET; branch test/start-early merged with main): a half day's volume
  counts for a full day in the start day's 1x volume test.** The user: "fix it for half days so we dont miss stuff like
  cohr!!!!" (COHR Nov 27 2026, +14.07% over its 21 EMA on 0.67x, the 1:00 PM close after Thanksgiving). scanner/launch.py
  half_day() (the day after Thanksgiving, Dec 24 on a weekday, Jul 3 when Jul 4 is Tue-Fri), Arr.rv_start = rv x 6.5 / 3.5 on
  those days, used by start_raw only: launches, power days and every other volume rule keep the plain number; the row's Rel
  vol stays the plain one (COHR 0.7). 2 years: +7 start days, none lost (COHR, PLTR, QCOM, NXPI, HYMC Nov 27 2026; RIOT,
  STNE Nov 28 2025, both failed). `--regress`: every agreed example the same. Launches rebuilt (picks.yml): START DAYS 66 ->
  71, the 5 names of Nov 27 on it. No 2-year check (a threshold on 3 days a year; the study below is its test). Rules
  workbook: the row "Start day: a half day's volume"; the note under the START DAYS table says it.
- **Studies (test only, scanner/probe_start2.py, radar-tools `start2` -> radar-data probe_start2.json; Dec 2024 - Nov 2026,
  2,900 stocks). Nothing built from them: the user to decide.**
  - Why not a start day: **WULF Nov 30** only the volume, 0.94x of the 20 sessions before (50.2M vs 53.2M; vs the 50
    sessions before 1.16x: the user's TradingView line is the 50-day average, screenshot "Simple Volume": Volume Average
    Lookback 50, Relative Volume Lookback 20); its live START DAY alert rang 9:57 at $11.79 (pace 1.0x). **NET Nov 27**: the
    move +4.76% = 0.69 ADR (0.8 needed = +5.49%) and the volume 0.35x (0.65x as a full day); a start day Nov 30 (331.75).
  - Volume 0.8-1x start days: 496 in the period, ran 20%+ in 10 / 20 days 12% / 25% (live 13% / 25%), failed in 10 days 50%
    (46%). The 50-day average in place of the 20-day one: 1,833 start days vs 1,978, +157 / -302; the ones only the 20-day
    rule has ran 20%+ in 20 days 30%, the ones only the 50-day has 27%: no gain.
  - EARLY START tag (the user: "3# good option", "ok"; not built, the floor not chosen): every start test passed but the
    volume and / or the move. Move 4%+ and 0.6 ADR, any volume: ~575 rows a year, ran 20%+ in 20 days 28%, failed in 5 days
    39% (live start days 25% / 34%), catches NET, COHR, WULF; 1 in 10 becomes a real start day within 5 sessions, a median
    5.8% higher.
  - RSI divergence (RSI 14, a lower low in price with a higher RSI low within 40 sessions): no edge on the live start days
    (350 with: ran 20%+ in 10 / 20 days 14% / 25%, without 13% / 25%); RSI under 30 at the low is worse (19% in 20 days).
- **Answered, no change**: the 1-EP/GAP list vs the ⚡ EP alert side by side; ZS Nov 23 - 30 (no ⚡: it opened 238.01 under
  its 21-day closing high 260.45 and peaked 247.90; CrowdStrike's all-stock deal); where the Nov 30 start-day studies were
  (the OKTA session: volume; the short box session: the 30% rule).
- **Seen, not fixed**: the 1-EP/GAP row of the rules workbook does not name the 50 EMA and 30%-over-the-low rules the code
  applies (offered). My note text with an apostrophe broke the page's script on the test branch: caught before the go live.

## Status of the session "Radar: SNDK 1W/3M display + TradingView export in Groups (Dec 1)" (Tue Dec 1 2026 ~8 AM ET -; session_01PkbDakCN74XTGXSU338Tw2; in progress)

- **LIVE (the user's "2#go live", Tue Dec 1 2026): Download for TradingView in Groups & Themes.** The user: "i want
  tradingview download option in 'groups&themes' when i click to themes or industry names", "its exactly like other optiosn".
  docs/index.html only: button `drill-dl` on the right of the picked theme / industry list's header (under the filter on a
  phone); saves the rows on screen (the filter box, the column filters, the sort) as one `###<theme or industry name>`
  section of EXCHANGE:SYMBOL lines, file "<name> <date>.txt" (S.drShown, set by drawDrill). Tested in Chromium on
  Neoclouds & AI Hosting (15 rows, table order), with a filter, and an empty filter ("No rows to save."), desktop and phone,
  0 page errors. No rule: no workbook change, no `--regress`, no 2-year check, no Launches rebuild.
- **LIVE (the user's "ok go live", Tue Dec 1 2026): 1D's previous close when Yahoo skipped days.** SNDK showed -4.84% 1D
  for Nov 30, really +5.24% (89.83 vs Nov 27's 85.36): Yahoo's daily history for SNDK has no bars since Nov 20 (maybe a
  split then: Yahoo's Nov 19 prices look like old prices / 4; not confirmed), so the close snapshot's prev_close was Nov
  19's 94.395, and the evening re-runs drop SNDK's row. radar/pipeline.py: snapc = every after-close snapshot's close per
  day (an evening re-run that lost a row doesn't hide the 4:10 PM one); when the newest snapshot's prev_close differs from
  our own snapshot's close of the session before by more than 0.5% and less than 40% (40%+ = a split: Yahoo's adjusted
  prev stays), ours wins. A first version used our own Nasdaq last sale instead: it moved ~1,600 stocks a little
  (Nasdaq's last sale is not the official close, TSM Nov 27 353.34): dropped. groupsdry test vs main (Nov 30 data): only
  SNDK changed (1D -4.84 -> 5.24, 1W 0.54 -> 11.18, 1M -52.18 -> -47.12, 3M -59.40 -> -55.10, 50 EMA 156.16 -> 141.55;
  its whole adjusted history is chained from each day's %). The user asked whether Alpaca feeds these columns: no (Nasdaq
  files + the Yahoo close snapshot). No rule: no workbook change, no `--regress`, no 2-year check, no Launches rebuild.
  **Check after tonight's build**: SNDK's 1D / 1W in Groups & Themes.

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

