"""Trend launches: the first day of a new trend, the group it belongs to, and the bases that follow.

Launch day (from your examples: DELL Feb 27 2026, TEAM and APPN Aug 7 2026, the cyber names Sep 14 2026, AMD 2016):
  must have   opened up (any gap), closed up 5%+ in the top half of the day's range (a power day may close lower
              if it holds half its gap: FSLR Jul 28 2022; tagged "faded", since in 2 years such days bought at the
              open with a stop under the day's low were stopped out 9 times in 10, though 13% ran 50%+), volume 1.5x+ the
              previous 20 days' average, closed above the 200 SMA, and was still near it the day before (at most
              28% above it: a neglected stock or one coming out of a correction, not a trend already running;
              your launches were -6% to +25% from it, the continuation days of MU / DELL / APPN +30% to +77%),
              and closed at least 30% above its 52-week low (your standard filter; your launches were 57-166% above).
              A power day (an episodic pivot: volume 4x+, an 8%+ gap, a 10%+ day; your Nov 1 2026 rule, was a 10%+ gap and
              a 15%+ day: ARM Mar 25 2026, a 9.9% gap, +16.4% on 6.1x; since Nov 2 2026 it must also close over its 1-month
              high, the previous 20 sessions' highest high) may start up to 50% above the 200 SMA: SMCI May 3
              2023 launched at an all-time high 32% over it
  earnings    tagged when the stock reported that day or the evening before (Yahoo's earnings date, from the live job)
  ingredients volume 3x+ · gap 3%+ · base breakout (closed above the previous 20 days' high) ·
              its group is trending · within 30% of the 52-week high · neglected (40+ days since its high,
              or a 25%+ correction)
  grade       the launch itself, from 4 ingredients: volume 3x+, gap 3%+, base breakout (closed above the previous
              20 days' high), a 10%+ day.
              A+ = volume 3x+, a 6%+ gap and a base breakout, jumping from under the 200 SMA to above it (your
                   "go day"; 2 years: 65% of these ran 20%+ when the theme confirmed, vs 52% for other A's)
              A = volume 3x+ and a base breakout, with a 3%+ gap or a 10%+ day · B = two of the four · C = the rest
  news        tagged when the 8:47 pre-market grading gave the stock an A or B gap-up grade that morning
  catalyst    a launch on earnings or meaningful news (the two tags above) that gapped 5%+, closed net positive and
              still in the gap (over the day before's high) on 2x+ volume and cleared at least its 1-month base, though up less
              than 5% or not in the top half of its range (GMAB Aug 7 2026: earnings, a 5.4% gap, +4.8%). Kept
              night to night in launch.json's catalyst_days
  reversal    opened under the day before's close, closed up 8%+ in the top half of its range on 2x+ volume and over its
              1-month high (the previous 20 sessions' highest high, wicks and bodies), with the same 200 SMA, 52-week-low and liquidity rules (GDDY Oct 30 2026). Like a
              catalyst launch it comes on top of the regular ones and never blocks one
  legs        the launch is leg 1; each later leg = a close out of a base: above the base top (the highest high of
              the last ~6 months, at least 5 sessions old, with a pullback of 1.25+ of the stock's own ADRs from it)
              on 1x+ volume, from under it the day before; or a close above the falling trendline of a flag that formed at the highs. One leg per
              base (the next needs a new high first). RPD Oct 23 2026: a close of 14.91 over its Aug high of 14.80
              on 2.1x volume = leg 2 (Oct 26, +20% on 3.3x, confirmed it); its pokes inside the base are not legs. Depths are in each stock's own ADR: every ticker has its own character. One leg per pullback. A
              breakout after a rest of 40+ sessions without a new high starts a new run at leg 1 (SMCI rested
              about 114 sessions before its Jan 19 2024 launch).
              Flag = after a 25%+ rise, a 5-20 session pullback 1.25-4 ADRs deep that stays above the 50 EMA; its trendline
              runs from the top along the lower highs, and its buy point is tomorrow's value of that line (SMCI 2023:
              launch May 3, leg 2 May 16, leg 3 the flag breakout at the end of June). Breakouts got worse leg by leg (ran 20%+: leg 2 26%, leg 3 17%, leg 4 17%, leg 5+ 7%), so
              leg 4+ is flagged late; most launches never made a second leg
  new listings a stock listed less than 200 sessions ago uses its average close since listing in place of the 200
              SMA, once it has 60+ sessions (RDDT Oct 30 2024, its 155th day: a 28% gap, +42% on 7.9x volume to a new
              all-time high, +72% by the end of January)
  delayed     a gap of 3%+ on 3x+ volume above the 200 SMA that was not a launch itself (it faded, or failed a
              filter such as ADR 4%+) is remembered for 10 sessions; if the stock holds its old base (no close more than 3%
              under the lower of the base top and the 200 SMA) and then launches, that launch gets the gap day's
              volume and gap, and its breakout is measured against the base before the gap (ACN: earnings gap
              Oct 1 2026 on 5.4x volume faded, held the base 4 days, launched Oct 8 and trended)
  follower    a breakout in the leader's wake: within 10 sessions of an A or B launch by another member of one
              of its themes, the stock closes up 2%+ above its previous 20 days' high on 2x+ volume, in the top half
              of the range, above the 200 SMA and still near it (DXC Oct 8 2026 after ACN's earnings launch)
  laggard     a launch that closed UNDER the 200 SMA (the portal's Launch Laggards tab; your rule, Nov 2 2026): the same
              launch day otherwise (opened up, up 5%+ in the top half of the range, 30%+ over the 52-week low, liquid),
              on 2x+ volume, closing over its 1-month high (the previous 20 sessions' highest high), and only on a catalyst: earnings that day or the evening before, or company news the 8:47
              pre-market grading gave an A or B (a confirmed fundamental change). Followed like a launch (legs, buy points);
              after 5 closes in a row over the 200 SMA it moves to the launch list, marked "promoted" with that day
  theme       shown beside the grade, not in it: its group's status on the launch day, now, and the day it
              turned up. A leader launches before its theme (DELL Feb 27 2026 while semis were still
              correcting; its group led by April). "Lone wolf" = no group of it trending, then or since.
Group = each of its themes on the portal (or its industry when it has none), and one level up its area
  (AI & Semis, Software, Energy... or its sector), since a theme's leader launches before the rest of the
  theme follows (DELL led AI servers by weeks). A group or area is
  Leading     when 60%+ of its members close above their 50 EMA and its median 1-month change is +8% or more
  Turning up  when half or more close above their 21 EMA and its median 1-week change is positive
Exit signal = the first close below the 21 EMA after the launch. A launch is followed until 2 closes in a
row below the 50 EMA, 62 sessions from its highest point without a new high (your picks too), or its ADR under
3.2% (TECH 2026: 0.2% after a buyout-like gap; a launch day needs 3.5%+), with your MSF patterns (flags, pennants, triangles, flat bases,
breakouts) and their buy points as they form.

  python3 scanner/launch.py --bars BARS.json.gz --stocks radar-data/stocks.json [--out setups/launch.json]
                            [--backtest setups/launch_backtest.json] [--entry open|close]
  (themes.json from the same folder as stocks.json gives each theme's area)
"""
import argparse
import collections
import datetime
import json
import math
import os
import re
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import msf  # noqa: E402
import run  # noqa: E402
from screens import roll_mean  # noqa: E402

L = dict(off_200=2, bo_adr=0, bo_rv=1, leg_adr=1.25, flag_adr_min=1.25, flag_adr_max=4, min_sessions=60, rest_days=40, power_rv=3, power_gap=8, power_chg=10, power_ext200=10 ** 6, aplus_gap=6, leg_pause=5, late_leg=4, min_chg=5, min_clpos=0.5, min_rv=1.5, max_ext200=10 ** 6, min_above_low52=30, rv_big=3, gap_big=3, chg_big=10, base_days=20,
         near_high=70, neglect_days=40, neglect_depth=25, follow_days=120, dedupe_days=20, ep_gap=5, ep_watch_min_price=7, watch_under200=25,
         near_gap=2, near_rv=1.2, flag_run_adr=4, flag_max_days=22, flag_relax_rv=1.3, flag_relax_drop=0.5, flag_vol_avg=1.1, try_adr=0.2, max_run_pct=0, pennant_low=0.0, pennant_max_days=15, pennant_drop_adr=1.0, pennant_squeeze=0.5, flag_legs=1, flag_surf=3, flag_down_days=3, flag_days=4, caution_pct=0.5, tight_near=0.85, tight_close_last=0.5, inner_span=20, inner_big=20, inner_far=25, base_spans=(63, 21), attempt_top=0, attempt_min_adr=0.5, attempt_big=1, retest_days=20, retest_first=1, flat_try_adr=0.25, flat_need=3, flat_look=45, flat_zone_adr=1.5, flat_join=5, retest_need_ema=0, bo_decisive=0, catalyst_launch=1, cat_rv=2, reversal_launch=1, rev_rv=2, rev_chg=8, off_days=62, off_adr=3.2, s3_ready_adr=0.7, s3_min_adr=4, s3_min_adr_big=3.5, s3_start_u200=1, s3_start_stay=1, gob_min_adr=4, gob_min_adr_big=3.5, gob_min_shares=600000, gob_min_dv=30, gob_min_mcap=700, gob_rv=1, gob_rv20=2, leg_decisive=0.5, dry_max=0.85, pop_tight=0.8, tight_body=0.5, rest_body=0.5,
         lag_rv=2, lag_under200=60,
         # max_ext200 / power_ext200 = no limit (the user, Nov 10 2026: "it can be a launch.. I don't have any rule like that",
         # "stocks can keep going up"; XNCR Nov 4 2026, 79% over its 200 SMA the day before; was 28% / 50% for a power day)
         # power_rv 3 (the user, Nov 10 2026: "make it 3x"; THC Jul 24 2026, an 18% gap, +17% on 3.8x, was missed; was 4)
         # the blind test (the user, Nov 10 2026): no entry on a close under the 200 SMA; a 50 EMA reclaim only with the 50 EMA
         # rising; a base (and tight days under it) needs 5 bars after its high
         no_entry_under200=1, reclaim50_rising=1, tight_base_bars=5, tight_adv_closes=4,
         # the chart-reading review (the user, Nov 10-11 2026; tools/chart_examples.txt, tools/user_answers_2026-11-10.txt):
         # launch attempt: a launch-size day closing under a higher high (RHI Oct 23 2026: +21.7%, closed 45.87 under its
         #   6-month high 46.70; RPD Sep 14, ATRC Jul 24 2026 under their 1-month high); attempt_near = how close under a
         #   3- / 6-month high, in ADRs ("right at resistance")
         # list rules: off after 2 closes under the 50 EMA (was 3), on the list only while the 21 or the 50 EMA rises (vs 5
         #   sessions ago), back on when that holds again and it breaks out (AMD Apr 8 / Apr 16 2026; "it has to break out of
         #   box or up down moving area to a new price point")
         # long falling range: a falling line from a high 23-70 sessions old (longer than a flag), broken with the 21 & 50 EMA
         #   reclaimed (INTC Apr 1 2026: the line from its Jan 22 high, 48 sessions); 35-90 sessions: a flag ends at 22, and a
         #   line a flag or a pop already covers is not read twice (VEEV Sep 30, APPN Oct 8, LIFE Oct 20 2026: 23-30 sessions)
         # failed breakout: within 2 sessions a close back under the broken top AND under the breakout day's low, where your
         #   stop is (SNDK Mar 18 2026 over 725.00, low 715.50; Mar 20 closed 709.71: "FAILED"; PGY Aug 27 -> 28: "failed next
         #   day"). A quiet close just under the top is not one (CAI Sep 16 2026: 28.21 under 28.32, over the day's low; it ran)
         # flag_fail_adr: a high that pokes this far over a flag's line and closes back under is a failed try and the line
         #   stays (ARM Apr 10 2026, 1.0 ADR over); less redraws the line (PGY Aug 11 2026, 0.57 ADR over: its line then runs
         #   through that high, the break is Aug 21, not Aug 13; was 0.5)
         attempt=1, attempt_near=1.5, attempt_pop_pct=1, off50_closes=2, ema_rising=1, ema_rise_days=1, ema_grace=2, ema_grace_under=5, range_min=23, range_max=90, range_depth=8, range_after_launch=5, hold_days=10, off_failed_bo=1,
         fail_days=2, flag_fail_adr=0.75, flag_twin=0.05, base_look=756,
         # one close under is enough for the 50 EMA undercut & reclaim (the user, Nov 11 2026: "change it, one
         # close is ok for undercut reclaim"; COHR Mar 31 2026: Mar 30 closed 219.65 under its 50 EMA 235.59, Mar 31 down to
         # 220.20 and closed 238.21 back over it; was 2 closes)
         # tested Nov 11 2026 (the user: "you can test things"), from the would-not-trade charts:
         # range_min 23 (was 35): a falling line 23-34 sessions old was read by nothing, a flag ends at 22 (COHR Apr 8 2026, the
         #   line from its Mar 4 high, 24 sessions); range_after_launch: no falling-range breakout in the 5 sessions after a
         #   launch day (NBIS Aug 14 2026, two sessions after its Aug 12 launch, which failed)
         # hold_days: in the 10 sessions after a launch or an attempt the status names the hold (pulled back, every close over
         #   the 21 EMA, the 10 > 21 > 50 EMA all rising: AEHR Feb 12-19 2026) and the day it did not hold (the first close
         #   under the 21 EMA: NBIS Aug 20 2026)
         # off_failed_bo: a failed breakout takes the stock off the list that day (ALAB Oct 8 2026: "October 8th - now not
         #   tradable"), back by the usual way back
         # the 2nd higher low in the base (the user, Nov 11 2026, APPN: "it violently dropped to 50 ema 10th September, held it
         #   back.. usually it means it would try to make 2nd higher low, which it did Sept 28th 29th... another buy point..
         #   you can add this as a buy point in base, very strong one"): hl2_drop = how deep the 1st low is under the base's
         #   high, in ADRs; hl2_gap = sessions between the two lows; hl2_bounce = the bounce between them, in ADRs
         hl2=1, hl2_drop=2.5, hl2_gap=5, hl2_bounce=1.25,
         undercut_closes=1,
         # the 21 EMA undercut & reclaim stays at 2 closes for now: with 1 the agreed ANF Oct 1 2026 read moves to Sep 25 (to
         # ask the user)
         undercut21_closes=2,
         # tested Nov 12 2026 (the user's 11 charts of Nov 11 evening, "test all a-d"; tools/chart_examples.txt):
         # a. range_day_adr / range_gap: a falling-range breakout needs a day up 1 ADR+ or a 2%+ gap (see range_break)
         range_day_adr=1, range_gap=2,
         # b. first_day: the launch is the FIRST day of the new move, also under the 200 SMA ("very first day gap up over 21ema
         #   50 ema is the launch, or very strong move up"; GLOB Oct 1 2026, FLY Nov 6 2026, APP Nov 5 2026: see Arr.first_day);
         #   first_gap = the gap that lets it close in the lower half (GLOB faded to the bottom of its day, still over both EMAs)
         #   follow_thru: a later launch-size day is a follow-through day of that launch, not a new launch, until the move ends
         #   (see move_ended; "over 200 sma is just a follow through": GLOB Oct 22, PGNY Nov 5, BETA Nov 4 / 6, MGNI Nov 9 2026)
         # c. climax_ext: a power-size gap day 90%+ over the 200 SMA that closes in the lower half is tagged CLIMAX RISK (APP and
         #   HOOD Feb 13 2025, 114% and 97% over it the day before, closed at 0.30 / 0.46 of the day). A tag, not a rule: of the
         #   12 such days in 2 years 6 still ran 20%+
         # d. pop21: a pop back over the 21 EMA, the close over the 50 EMA too, on a 2%+ gap that opens over the 21 EMA or a day
         #   up 1 ADR+ in its top half: a short swing entry (MRVL Sep 4 and Sep 16 2026: "pop above 21 ema.. while emas aligning
         #   upwards again")
         # THE TEST (Nov 12 2026, tools/chart_examples.txt): all four are ON on the test branch. a: VEEV Sep 30 and APPN Oct 8
         # 2026 gone, no agreed read lost. b, narrowed twice: a first day needs a 5%+ gap (not ATRC Jun 18 2026, a 1.3% gap inside
         # its range: "range bound day"), and only a first day turns later launch-size days into follow-through; regular launches
         # keep their rule, so every agreed launch day is unchanged except CAI Aug 7 -> Aug 6 2026 (the user's date). 2 years:
         # 2,200 -> 2,337 launches, 200 new first days (127 under the 200 SMA: 32% ran 20%+, 38% failed; 73 over it: 29% / 51%),
         # 63 dropped. d: the user on its 8 extra reads on the agreed charts (Nov 12 2026): "yes they look good"
         # also Nov 12 2026: a first day only under the 200 SMA (WRBY Nov 5 2026, a range stock over its flat 200 SMA: "only buy
         # point"), and without a gap when it closes over its 1-month high on 1.3x+ (REAL Oct 15 2026). attempt_near 1.5 (was
         # 0.5): a launch-size day inside a range, within 1.5 ADRs under its 3- / 6-month high, is an attempt (WRBY, ITT, RLAY Nov
         # 9 2026: "its range stock... still in box... maybe if it breakout of this range then its a launch day"); it also
         # relabels NBIS Aug 12 2026 an attempt. OPEN: the no-gap first day takes ATRC Jun 26 2026, so the agreed Jul 24 reads
         # as its follow-through
         # the start day, shown next to the launch and in its own list (not a launch rule): up start_adr ADRs, or start_pct % and start_pct_adr ADRs, on start_rv x volume
         # through the 21 & 50 EMA, or a start_gap % gap opening over both; start_look = how far back a launch's trend start is
         # looked for; start_list_days = how long a start day stays on the Start days list (0 = no age limit: it stays until the
         # start fails or its move ends, like a launch; the user, Nov 16 2026: "take this rule off, so they will stay alive!!!";
         # was 5 sessions, "getting old agreed" Nov 15)
         # start_off_adr: off the Start days table on a close that many ADRs under the start day's close (Nov 17 2026); start_from: the
         # table shows no start day before this date (the user, Nov 17 2026: "i want to start it fresh and see how it does")
         # start_rv 0.8 (the user, Dec 1 2026: "ok move it", the volume only: "dont touch adr or percent change"; was 1; FPS, GLW,
         # CIEN, VRT Dec 1 2026 sat at 0.75-0.97x most of the day; CIEN's start is then Nov 30 2026 at 276.41 on 0.91x, WULF's Nov 30
         # at 11.91 on 0.94x. 2 years, 2,900 stocks: 502 start days on 0.8-1x next to 1,989 on 1x+, ran 20%+ in 20 days 25% / 25%,
         # failed in 5 days 39% / 34%). reset_rv: the new trend start after a reset, which puts a stock back on Launches, keeps 1x
         start_adr=1, start_pct=4, start_pct_adr=0.8, start_rv=0.8, reset_rv=1, start_gap=5, start_look=40, start_list_days=0, start_off_adr=1, start_from="2026-11-01",
         # start_look_fail: how far back a RECLAIM START looks for the stock's newest start day that failed (failed_start; the
         # failure itself within start_first sessions; Dec 3 2026, LSCC)
         start_look_fail=80,
         # start_late_adv / start_late_adr: once the start has run start_late_adv ADRs, a close start_late_adr ADRs under the 21 EMA
         # takes it off the table (Nov 17 2026)
         start_late_adv=2, start_late_adr=1,
         # start_stale_days: off the Start days table after that many sessions without a new high (Launches keep off_days = 62;
         # the user, Nov 17 2026: "do that 43 sessions, 62 sessions is like 3 months"; on 570 start days 62 removed 0, 43 removed 4)
         start_stale_days=43,
         first_day=1, first_gap=5, first_rv=1.3, first_adr_nogap=1.8, follow_thru=1, climax_ext=90, pop21=1, pop21_gap=2,
         # the list ON / OFF read from the user's AMD 2026 charts (Nov 13 2026: "i can visually know when stock will go down"):
         # adr_look: the ADR minimum is tested on the highest 20-day ADR of the last 63 sessions, not on today's alone: the
         #   quiet weeks before a new trend are when the 20-day ADR is lowest (AMD Sep 8 2026: 3.5% after 6.3% in July: "amd
         #   never was 3.4% adr stock.. its beta name"). The minimum itself: 4%, a $1T+ company 3.5% (Dec 19 2026; LIQ)
         # stall: the END OF CYCLE warning: a high less than stall_adr ADRs over (or under) the peak before it, with a pullback of
         #   stall_pull ADRs+ between the two ("higher highs very close each other.. 6th october doesnt really count bcs it
         #   stalled right away"), then within stall_look sessions a 1 ADR+ down day and a close back under that earlier peak and
         #   under the 10 EMA ("stalling at highs and violent breakdown"). AMD Oct 8 2026 (highs 639.00 Sep 25, 658.52 Oct 6);
         #   Jul 2 2026 (562.99 Jun 22, 584.73 Jun 30). OFF the list on the first close under the 21 EMA after it (Oct 12 2026:
         #   "12th october you take this off the list"; Jul 7: "july 7th is good take off!!!"). A failed breakout that still
         #   closes over the 21 EMA is this warning too and goes off the same way (the user chose A, Nov 13 2026)
         # churn: the top read, a status note only: in churn_days sessions churn_n+ up days and churn_n+ down days of 1 ADR+,
         #   a net change under 1 ADR, at a stalled high ("volatility goes up.. but doesnt make [progress].. distribution days")
         # reset: the NEW TREND START after a top: reset_highs+ lower swing highs since the top (60 sessions), the 5-day daily
         #   range down to reset_range of its widest since the top, the last low over the lowest low of the decline, and a start
         #   day that closes over the last lower high: a way back onto the list (AMD Sep 8 2026: "new trend start day, pop gap up
         #   above 21 and 50 ema and breaking out of downtrending [line]"; "volatility contracting since july 14th, every time
         #   swing becomes smaller and smaller"). Not a launch rule
         # whip: a status note: the close crossed the 50 EMA whip_n+ times in 60 sessions = a range, not a trend (the user,
         #   ANET Apr-Oct 2026: "too much whiplash to 21ema and 50 ema.. not nicely trending up"; WRBY 13, VSAT 12, ITT 14, RLAY 14
         #   on Nov 11 2026; clean trends 0-3)
         # the start day = the trend-change pop (the user, Nov 13 2026, RKLB: "clear downtrending stock, november 9th was a start
         #   point upward.. and 10th confirmation!!!"): the FIRST strong close over the 21 EMA after a downtrend, the 50 EMA not
         #   needed. start_down of the start_down_look closes before it under the 21 EMA, the 21 EMA lower than that many
         #   sessions before; no earlier start in start_first sessions whose move still holds (TTEK: "start is 15th october after
         #   downtrend 1st day start!!!! nov12 nothing, its wild move down and up bad"); and over the high of every violent red
         #   candle (down red_adr ADRs+) of the red_look sessions before (LUNR Nov 12 2026: "it made big big red candle downward
         #   movement"; RKLB Nov 9 closed 58.86 over the Nov 5 candle's high 50.83). The confirmation = the first close over the 50
         #   EMA after it (RKLB Nov 10)
         start_down=6, start_down_look=10, start_first=20,
         # start_wait: how many sessions a turn (the close back over the 21 EMA after a downtrend) waits for its strong day
         # (Arr.waited_start; the user, Dec 29-30 2026, UTI: the turn Dec 8, the start day Dec 14, 4 sessions on)
         start_wait=10,
         # reclaim_rv: the volume a RECLAIM START needs (the user, Dec 3 2026: "we just go with your option": 1x+; 2 years, 345
         # reclaim starts: 0.8-1x ran 20%+ in 20 days 20% / failed in 5 days 41%, 1-2x 22% / 37%, 2x+ 34% / 36%; normal start
         # days 25% / 35%). LSCC Nov 30 2026 at 1.2x stays a reclaim start
         reclaim_rv=1, red_adr=1.5, red_look=5, gap_keep=0.5,
         adr_look=63, stall=1, stall_adr=1, stall_pull=1.5, stall_look=5, churn=1, churn_days=10, churn_n=2,
         reset=1, reset_look=60, reset_highs=3, reset_range=0.6, whip=1, whip_n=10, whip_look=60)
STATUS = {2: "Leading", 1: "Turning up", 0: "Not trending"}
# YOUR START DAYS NUMBERS (the user, Dec 21 2026: "add change for 52w low as well ... if i change it along with rvol moving
# forward it would get those as well, either increase or decrease"): the START DAYS list's own minimum volume and minimum %
# over the 52-week low, saved from the portal (setups/picks.json "start_rule" {rv, low52}; the boxes over the START DAYS table)
# and read here by every scan. They start as the rule's numbers (start_rv 0.8, min_above_low52 30). ONLY the START DAYS list and
# what reads it: the table, the START DAY alert (start_watch; radar/alerts.py reads both numbers from launch.json rules), the
# names START DAYS gives 3-SETUPS and the other boxes' "my lists". NOT Launches: the "start <date>" under a launch, the new
# trend start after a reset and every other list and alert keep 0.8x and the 30% rule. A reclaim start keeps reclaim_rv 1x (or
# your volume when it is higher). AVGO Dec 11 2026 (+8.7% on 1.9x, 350.80 over its 21 EMA 327.13, 26.2% over its low 278.00):
# no start day at 30%, a start day at 25%
L.update(list_start_rv=L["start_rv"], list_start_low52=L["min_above_low52"])
# TWO MORE NUMBERS OF YOURS (the user, Dec 25 2026: "add box where i can choose over how many days highest closing.(if i
# choose 10 day,means it has to close or be at that time above 10 day highest closing) ... it has to be true that time for
# liver alert,and endf day tog et to wl"; "and add tee adr% above as well so i can decide myself"), saved with the two above
# (picks.json start_rule {rv, low52, hc, adr}) and read the same way, for the same things only:
#   list_start_hc  N sessions (0 = off, the start): the start day closes OVER the highest close of the N sessions before
#                  it; the START DAY alert needs the live price over the highest close of the last N sessions (start_watch
#                  [10]). A reclaim start too (it is read through the same tests).
#   list_start_adr your ADR minimum in place of the 4% (None = the launch minimum, LIQ min_adr), on the same number as every
#                  list: the highest 20-day ADR of the last 63 sessions (adr_look). A $1T+ company keeps its 3.5% unless
#                  your number is lower.
#   list_start_chg your minimum % change of the start day (0 = off, the start; "add that to start days as well", the same
#                  day, after the day-change box of 1-UPDAY): on top of the start day's own move test (1 ADR, or 4% with
#                  0.8 ADR, or the gap); the START DAY alert needs the live change at or over it.
L.update(list_start_hc=0, list_start_adr=None, list_start_chg=0)
LIST_RULE = [False]         # True while the START DAYS list is read with numbers that differ from the rule's (list_rule)


def list_rule_differs():
    """your START DAYS numbers are not the rule's own (0.8x, 30%, no highest-close test, the launch ADR minimum)"""
    return bool((L["list_start_rv"], L["list_start_low52"]) != (L["start_rv"], L["min_above_low52"]) or L.get("list_start_hc") or L.get("list_start_chg")
                or (L.get("list_start_adr") is not None and L["list_start_adr"] != LIQ["min_adr"]))


def list_rule(fn):
    """the function reads the START DAYS list: the start-day tests inside it use your numbers (list_start_rv, list_start_low52).
    With the rule's own numbers nothing changes (the same tests, the same cache)"""
    def run_(*a, **k):
        was = LIST_RULE[0]
        LIST_RULE[0] = list_rule_differs()
        try:
            return fn(*a, **k)
        finally:
            LIST_RULE[0] = was
    run_.__name__, run_.__doc__ = fn.__name__, fn.__doc__
    return run_


def start_rule_of(path):
    """your START DAYS numbers (setups/picks.json "start_rule": {"rv": 0.8, "low52": 30, "hc": 10, "adr": 4}), or {} (none
    saved, unreadable, or a number out of range: the rule's numbers then). rv 0.1 to 20 (x the 20-day average), low52 0 to 500
    (% over the 52-week low), hc 0 to 252 (sessions of the highest close to close over; 0 = off), adr 1 to 30 (ADR %)"""
    try:
        r = json.load(open(path)).get("start_rule") or {}
        out = {}
        if isinstance(r.get("rv"), (int, float)) and not isinstance(r.get("rv"), bool) and 0.1 <= r["rv"] <= 20:
            out["list_start_rv"] = float(r["rv"])
        if isinstance(r.get("low52"), (int, float)) and not isinstance(r.get("low52"), bool) and 0 <= r["low52"] <= 500:
            out["list_start_low52"] = float(r["low52"])
        if isinstance(r.get("hc"), (int, float)) and not isinstance(r.get("hc"), bool) and 0 <= r["hc"] <= 252:
            out["list_start_hc"] = int(round(r["hc"]))
        if isinstance(r.get("adr"), (int, float)) and not isinstance(r.get("adr"), bool) and 1 <= r["adr"] <= 30:
            out["list_start_adr"] = float(r["adr"])
        if isinstance(r.get("chg"), (int, float)) and not isinstance(r.get("chg"), bool) and 0 <= r["chg"] <= 100:
            out["list_start_chg"] = float(r["chg"])
        return out
    except Exception:
        return {}
# settings.json "launch". ADR: min_adr 4%+; only a company of big_mcap_b $ billions or more ($1T+) big_min_adr 3.5%+ (the
# user, Dec 19 2026: "to get any watchlist it has to be 4% adr even big companies... the wl we have and in launches as
# well", then "you can only do exception for 1t+ companies for 3.5% adr"; Dec 12-19 2026 every $100B+ company: "only if
# stock over 100billion then we can do 3.5%+..launches same.. alerts same"; before Dec 12 3.5% for all). AMD, "its beta
# name", stays as it was. To come on only: tested, as before, on the highest 20-day
# ADR of the last 63 sessions (L adr_look), and the off line stays L off_adr 3.2% for every stock: at 3.7% the user's own
# charts would leave the list in their quiet weeks (DOCU Nov 11 2026 at its flag line, ADR 3.65%; ANF Oct 7 - Nov 3 2026,
# 3.36-3.68%). rank_min_adr: the group ranking's tradable test keeps its 3.5% on today's ADR (not asked to change)
LIQ = dict(min_price=10, low_price_min_dollar_vol_20d_millions=100, min_dollar_vol_20d_millions=20, min_avg_vol_20d=700000, min_adr=4, big_mcap_b=1000, big_min_adr=3.5, rank_min_adr=3.5,
           rank_low_price_min_dollar_vol_20d_millions=70)


def is_big(st):
    """a company of $1T+ (LIQ big_mcap_b, Dec 19 2026; $100B+ Dec 12-19): its ADR minimum to come on is the lower one (3.5%, not 4%)"""
    return bool(LIQ.get("big_mcap_b")) and (getattr(st, "mcap", None) or 0) >= LIQ["big_mcap_b"] * 1e9


def adr_lim(st, key):
    """an ADR threshold of L for this stock: L[key + "_big"] for a $1T+ company (is_big), else L[key]"""
    return L[key + "_big"] if is_big(st) and (key + "_big") in L else L[key]
BASES = (120, 63, 21)  # the bases a launch can clear: 6, 3 and 1 month(s)
CATALYST_DAYS = {}     # {(symbol, date): "earnings" / the news}: the days a catalyst launch can come on
NEWS_DAYS = {}         # the same tags without the 5%-gap filter: the days a laggard launch can come on
RES_A = {}             # the loaded stocks, for the watchlist's resistance column
ENTRY = "open"          # history test: "open" (launch-day open, stop under its low) or "close" (launch-day close)


def ema(x, n):
    a, o = 2 / (n + 1), np.empty_like(x)
    o[0] = x[0]
    for i in range(1, x.size):
        o[i] = a * x[i] + (1 - a) * o[i - 1]
    return o


def fnum(x, nd=2):
    return None if x is None or (isinstance(x, float) and math.isnan(x)) else round(float(x), nd)


HALF_DAY_X = 6.5 / 3.5       # a 1:00 PM close: 3.5 of the 6.5 hours


def half_day(d):
    """the market's 1:00 PM closes: the day after Thanksgiving, Dec 24 on a weekday, Jul 3 when Jul 4 is a Tuesday to Friday
    (the bars agree: the market's median relative volume was 0.37x Nov 28 2025, 0.31x Dec 24 2025, 0.39x Nov 27 2026)"""
    y, m, dd = int(d[:4]), int(d[5:7]), int(d[8:10])
    wd = datetime.date(y, m, dd).weekday()
    if m == 12 and dd == 24:
        return wd < 5
    if m == 7 and dd == 3:
        return wd in (0, 1, 2, 3)
    if m == 11:
        first = datetime.date(y, 11, 1).weekday()
        thanks = 1 + (3 - first) % 7 + 21            # the 4th Thursday
        return dd == thanks + 1
    return False


class Arr:
    """one stock's daily arrays, plus the launch-day tests for every bar"""

    def __init__(self, st, S, new_listing=False, sym=None):
        self.st, self.sym = st, sym
        self.start = L["min_sessions"] if new_listing else 200     # first bar a launch can be judged on
        c, h, l, o, v = st.c, st.h, st.l, st.o, st.v
        n = c.size
        self.e5, self.e10, self.e21, self.e50 = ema(c, 5), ema(c, 10), st.ema21, st.ema50
        # a stock listed less than 200 sessions ago: its average close since listing stands in for the 200 SMA
        since = np.cumsum(c) / np.arange(1, n + 1)
        self.s200 = np.where(np.isnan(st.sma200) | (st.sma200 <= 0), since, st.sma200) if new_listing else st.sma200
        prev = np.full(n, np.nan)
        prev[1:] = c[:-1]
        self.gap = 100 * (o / prev - 1)
        self.chg = 100 * (c / prev - 1)
        rng = h - l
        self.clpos = np.where(rng > 0, (c - l) / np.where(rng > 0, rng, 1), 1.0)
        avg20 = np.full(n, np.nan)
        avg20[1:] = roll_mean(v, 20)[:-1]
        self.rv = v / avg20
        # the start day's volume test only: a half day's volume counts for a full day, x 6.5 / 3.5 hours (the user, Dec 1 2026:
        # "fix it for half days so we dont miss stuff like cohr!!!!": COHR Nov 27 2026, the day after Thanksgiving, +14.07%
        # over its 21 EMA on 0.67x of a full day = 1.2x; with it PLTR, QCOM, NXPI, HYMC that day and RIOT, STNE Nov 28 2025;
        # no start day lost). The launch, power day and every other volume rule keep the plain number
        self.rv_start = np.array([self.rv[i] * HALF_DAY_X if half_day(st.dates[i]) else self.rv[i] for i in range(n)])
        self.hi20 = np.full(n, np.nan)          # highest high of the previous 20 days = the top of the base
        for i in range(L["base_days"], n):
            self.hi20[i] = h[i - L["base_days"]:i].max()
        self.ext200_prev = np.full(n, np.nan)
        self.ext200_prev[1:] = 100 * (c[:-1] / self.s200[:-1] - 1)
        # your launch-list minimums (settings.json "launch"): price, 20-day average $ volume and shares, ADR
        LQ = dict(LIQ, **(S if S and "min_dollar_vol_20d_millions" in S else {}))
        avgv20, dv20 = roll_mean(v, 20), roll_mean(c * v, 20) / 1e6
        self.liq_noadr = np.array([c[i] >= LQ["min_price"] and avgv20[i] >= LQ["min_avg_vol_20d"]
                                   and dv20[i] >= LQ["min_dollar_vol_20d_millions"] for i in range(n)])
        self._sr, self._sr_l = {}, {}           # the start-day tests' memo: the rule's numbers, and your START DAYS numbers (list_rule)
        big = bool(LQ.get("big_mcap_b")) and (getattr(st, "mcap", None) or 0) >= LQ["big_mcap_b"] * 1e9
        ma = LQ.get("big_min_adr", LQ["min_adr"]) if big else LQ["min_adr"]     # 4%+, a $1T+ company 3.5%+ (Dec 19 2026)
        self.liquid20 = self.liq_noadr & (st.adr >= LQ.get("rank_min_adr", LQ["min_adr"]))   # on today's 20-day ADR, 3.5%: the group ranking keeps this one
        adr_hi = np.array([np.nanmax(st.adr[max(0, i - L["adr_look"] + 1):i + 1]) if not np.isnan(st.adr[max(0, i - L["adr_look"] + 1):i + 1]).all() else np.nan for i in range(n)])
        self.liquid = self.liq_noadr & (adr_hi >= ma)                       # adr_look: the highest ADR of the last 63 sessions
        self.adr_hi, self.adr_min, self.big = adr_hi, ma, big               # for your START DAYS ADR number (list_liquid)
        # liquid but for its price: the EP / power-day alert also watches a stock just under the price minimum, its $10 is
        # checked on the live price (the user, Nov 21 2026: POET closed 8.59 on Apr 20 2026, 10.25 on its EP day)
        self.liq_nopx = np.array([avgv20[i] >= LQ["min_avg_vol_20d"] and dv20[i] >= LQ["min_dollar_vol_20d_millions"] for i in range(n)]) & (adr_hi >= ma)
        self.min_price = LQ["min_price"]
        # under the price minimum on $100M+ a day (low_price_min_dollar_vol_20d_millions; the user, Dec 25 2026, XE Dec 18 2026
        # closed 9.51, ONDS Dec 21 2026 5.15 on $161M a day: "for stocks below $10 maybe we put requirement of $70m daily or
        # $100m daily", "all of them"): liquid for the START DAYS tests (list_liquid: start_base, start_watch_of) and for the
        # EP watch (ep_watch) only; Launches, the watch list and every other test keep self.liquid
        lp_ = LQ.get("low_price_min_dollar_vol_20d_millions") or 0
        self.heavy_noadr = np.array([bool(lp_) and c[i] < LQ["min_price"] and avgv20[i] >= LQ["min_avg_vol_20d"] and dv20[i] >= lp_ for i in range(n)])
        self.heavy_low = self.heavy_noadr & (adr_hi >= ma)
        # the group ranking's tradable test also takes a stock UNDER the price minimum on $70M+ a day
        # (rank_low_price_min_dollar_vol_20d_millions; the user, Dec 26 2026: "if price less than $10 volume of 70million
        # averag can be put to the theme..rs and tank should get it anything over 70m for stocks under 10$"; ONDS 5.17 on
        # $163M a day in Defense Tech & Drones and CIFR 6.89 on $326M in Neoclouds & AI Hosting were not counted and had no
        # RS), with the same shares and ADR tests (700K+, today's 20-day ADR 3.5%+). For group_rank only (the ranks, the
        # tiers, the leader tags and the RS map): Launches, the lists and the alerts keep their own minimums, START DAYS
        # and 1-EP/GAP their $100M (heavy_low)
        rl_ = LQ.get("rank_low_price_min_dollar_vol_20d_millions") or 0
        self.rank_ok = self.liquid20 | (np.array([bool(rl_) and c[i] < LQ["min_price"] and avgv20[i] >= LQ["min_avg_vol_20d"] and dv20[i] >= rl_ for i in range(n)])
                                        & (st.adr >= LQ.get("rank_min_adr", LQ["min_adr"])))
        self.ret21 = np.full(n, np.nan)
        self.ret21[21:] = 100 * (c[21:] / c[:-21] - 1)
        self.ret5 = np.full(n, np.nan)
        self.ret5[5:] = 100 * (c[5:] / c[:-5] - 1)
        # the last faded high-volume gap within 10 sessions whose base has held since (-1 = none)
        self.mem = np.full(n, -1)
        g = -1
        for i in range(1, n):
            if g >= 0 and (i - g > 10 or c[i - 1] < min(self.hi20[g], self.s200[g]) * 0.97):
                g = -1
            self.mem[i] = g
            if (self.gap[i] >= L["gap_big"] and self.rv[i] >= L["rv_big"] and c[i] > self.s200[i]
                    and self.ext200_prev[i] <= L["max_ext200"] and not self.candidate(i)):      # a big gap that was not a launch itself
                g = i

    def follower(self, i):
        """a smaller breakout that counts when a leader of its group has just launched"""
        st = self.st
        return bool(i >= self.start and self.liquid[i] and self.chg[i] >= 2 and st.c[i] > self.hi20[i] and self.rv[i] >= 2
                    and self.clpos[i] >= L["min_clpos"] and st.c[i] > self.s200[i] and self.ext200_prev[i] <= L["max_ext200"]
                    and st.c[i] >= st.low52[i] * (1 + L["min_above_low52"] / 100))

    def held(self, i):
        """closed in the top half of the day's range, or on a power day held at least half of its gap
        (FSLR Jul 28 2022: a 16.8% gap on 4.7x volume that closed +15.3%, low in the day's range)"""
        if self.clpos[i] >= L["min_clpos"]:
            return True
        return self.power(i) and self.chg[i] >= self.gap[i] / 2

    def cleared(self, i):
        """the longest base the close cleared, in sessions: 120 (6 months), 63 (3 months), 21 (1 month, the least a
        launch must clear) or 0. Cleared = over the top of its candle bodies (each day the higher of open and close;
        GMAB Aug 7 2026 closed 31.25 over 30.70, Feb 17's open, under that day's 31.41 wick). Older highs don't count:
        a launch is the stock's own inflection, not a new 1-year high"""
        st = self.st
        return next((n for n in BASES if i >= n and st.c[i] > np.maximum(st.o[i - n:i], st.c[i - n:i]).max()), 0)

    def catalyst(self, i):
        """a catalyst launch (earnings, news, a turnaround): a 5%+ gap that closes net positive, still in the gap
        (over the day before's high) and over at least its 1-month base, though up less than 5% (GMAB Aug 7 2026:
        a 5.4% gap, +4.8%, over its 6-month base)"""
        st = self.st
        return bool(L["catalyst_launch"] and self.gap[i] >= L["ep_gap"] and self.chg[i] > 0 and st.c[i] > st.h[i - 1]
                    and self.rv[i] >= L["cat_rv"] and self.cleared(i) >= BASES[-1] and (self.sym, st.dates[i]) in CATALYST_DAYS)

    def reversal(self, i):
        """a reversal day (your rule, Nov 1 2026, from GDDY Oct 30 2026): it opens under the day before's close, then closes
        up 8%+ in the top half of the day's range on 2x+ volume, over its 1-month high (the highest high of the previous
        20 sessions, wicks and bodies: a regular breakout, the close has to be over it)"""
        st = self.st
        return bool(L["reversal_launch"] and self.gap[i] < 0 and self.chg[i] >= L["rev_chg"] and self.clpos[i] >= L["min_clpos"]
                    and self.rv[i] >= L["rev_rv"] and st.c[i] > self.hi20[i])

    def first_day(self, i):
        """the first day of a new move (the user, Nov 11 2026: "very first day gap up over 21ema 50 ema is the launch, or very
        strong move up", "the fundamental trend change starting point", also under the 200 SMA): the day before closed under
        the 21 or the 50 EMA, today is up 5%+ on 1.5x+ volume and closes over both, in the top half of the day or after a 4%+
        gap that opened over both. No 200 SMA and no 52-week-low test. GLOB Oct 1 2026: a 9.1% gap on 2.2x, opened 37.87 over
        the 21 / 50 EMA 36.33 / 36.81, closed 36.98 over both, 18% under its 200 SMA. FLY Nov 6 2026: +36.8% on 4.7x, closed
        20.76 over 18.55 / 20.25, 23% under its 200 SMA. APP Nov 5 2026: a 28.7% gap, +31.0% on 5.1x"""
        st = self.st
        c = st.c
        if not L["first_day"] or i < self.start or not self.liquid[i] or not self.chg[i] >= L["min_chg"] or not self.rv[i] >= L["first_rv"]:
            return False
        # only for a stock under its 200 SMA, turning (GLOB 18%, FLY 23%, APP 13%, CAI 6% under it). A stock chopping around a
        # flat 200 SMA is a range stock (the user, Nov 12 2026, WRBY: "its range stock... still in box... maybe if it breakout
        # of this range then its a launch day!!!! nov 5th was only buy point gap above 50 and 21 with earnings": Nov 5 2026
        # closed 26.08 over its 200 SMA 25.08, in the 21-31 box of a year). Over 2 years the first days over the 200 SMA
        # failed 51% of the time, the ones under it 38%
        if not c[i] <= self.s200[i]:
            return False
        if not ((c[i - 1] < self.e21[i - 1] or c[i - 1] < self.e50[i - 1]) and c[i] > self.e21[i] and c[i] > self.e50[i]):
            return False
        if self.red_inside(i):          # still inside a violent red candle (the user, Nov 13 2026, LUNR Nov 12: not a launch)
            return False
        # a real gap that opens over both EMAs (the user, Nov 12 2026: ATRC Jun 18 2026, +6.2% on 2.2x with a 1.3% gap, closing
        # inside its range over two flat EMAs, "doesn't have anything to be launch day its range bound day"; the first days
        # gapped: GLOB 9.1%, FLY 12.7%, APP 28.7%, CAI Aug 6 2026 15.5%)
        # It closes in the top half of the day (FLY opened under both EMAs and closed over them at its high), or it opened
        # over both EMAs and still closes over them (GLOB faded to the bottom of its day)
        # and the day keeps at least half of its gap (the user, Nov 13 2026, LUNR Nov 12: "wrong, it made big big red candle
        # downward movement": gapped 17.8%, closed +7.0% at the day's low; GLOB Oct 1 2026 kept 6.6 of its 9.1%)
        if self.gap[i] >= L["first_gap"] and self.chg[i] >= L["gap_keep"] * self.gap[i] \
                and (self.clpos[i] >= L["min_clpos"] or (st.o[i] > self.e21[i] and st.o[i] > self.e50[i])):
            return True
        # or, without a gap, a strong day that closes over its 1-month high in the top half of the day, on 1.3x+ volume (the
        # user, Nov 12 2026: REAL Oct 15 2026 "real launch was 15th october rest is continuation": +15.8% on 2.1x, closed
        # 10.54 over the 21 / 50 EMA 9.58 / 9.98 and its 1-month high 9.97, 7% under the 200 SMA; PAR Oct 15 2026 +9.7% on
        # 1.4x over 16.25; FBIN Oct 22 2026 +6.9% on 1.4x over 41.59: "the ones after 200 was continuations")
        # and the day itself is big, 1.8 ADRs+ (the user, Nov 12 2026: ATRC's launch is "july 24th", not Jun 26 2026: +7.3% =
        # 1.7 ADRs with a 0.6% gap, a day inside its range; REAL Oct 15 2026 was 3.4 ADRs, FBIN Oct 22 2.0, PAR Oct 15 1.9)
        return bool(c[i] > self.hi20[i] and self.clpos[i] >= L["min_clpos"] and self.chg[i] >= L["first_adr_nogap"] * st.adr[i])

    def start_day(self, i):
        """a START DAY (the user, Nov 12 2026: "as long as it did breakthrough 21/50 changed the tide that day with volume its the
        start day!!!!", "its usually gap up and its high volume all the time above 1 rvol for sure"; the liquidity and ADR
        minimums as for a launch: "no, liquidity adr important no change"): the day before closed under the 21 or the 50 EMA,
        today closes over both, up 1 ADR+ (the 20-day ADR) on 1x+ volume in the top half of the day; or a 5%+ gap that opens
        over both EMAs and still closes over them, up on the day (GLOB Oct 1 2026). Over or under the 200 SMA. NOT a launch:
        as the launch rule it made 52% more launches in 2 years and moved agreed ones (ANF Aug 3 2026, ATRC Jul 24 2026), so
        it is shown next to the launch (trend_start) and in its own list (start_days). REAL Oct 15 2026 (+15.8% on 2.1x),
        PCOR Oct 5, TOST Oct 15 (+7.9% on 1.1x), FLY Nov 6, APP Nov 5, CAI Aug 6, MRVL Aug 4, WRBY Nov 5 2026"""
        if not self.start_raw(i):
            return False
        c = self.st.c
        return not any(self.start_raw(k) and (c[k + 1:i] >= c[k - 1]).all() for k in range(max(self.start, 1, i - L["start_first"]), i))

    def red_inside(self, i):
        """a violent red candle (down red_adr ADRs+) in the red_look sessions before day i whose high the close has not cleared"""
        st = self.st
        return any(self.chg[d] <= -L["red_adr"] * (st.adr[d] if st.adr[d] > 0 else 5.0) and st.c[i] <= st.h[d] for d in range(max(1, i - L["red_look"]), i))

    def start_move(self, i):
        """the start day's move: up start_adr ADRs (1), or up start_pct % (4) that is also start_pct_adr ADRs (0.8)"""
        adr = self.st.adr[i]
        return bool(self.chg[i] >= L["start_adr"] * adr or self.chg[i] >= max(L["start_pct"], L["start_pct_adr"] * adr))

    def start_raw(self, i):
        """the start day's own tests, without "the first one" (Nov 13 2026: the close over the 21 EMA, the 50 EMA not needed; after
        a downtrend; not inside a violent red candle). A later such day is the confirmation, or the reset start (AMD Sep 8 2026)"""
        sr = self._sr_l if LIST_RULE[0] else self._sr
        if i in sr:
            return sr[i]
        ok = bool(self.start_down(i) and self.start_base(i))
        sr[i] = ok
        return ok

    def start_down(self, i):
        """the start day's "after a downtrend": start_down (6) of the start_down_look (10) closes before it under the 21 EMA, and
        the 21 EMA falling over those sessions"""
        c, n = self.st.c, L["start_down_look"]
        return bool(i >= n + 2 and sum(1 for k in range(i - n, i) if c[k] < self.e21[k]) >= L["start_down"] and self.e21[i - 1] < self.e21[i - 1 - n])

    def list_liquid(self, i):
        """liquid, for the START DAYS list: with your ADR number (list_start_adr; the user, Dec 25 2026) in place of the 4%
        while that list is read, on the same highest 20-day ADR of the last 63 sessions; a $1T+ company keeps its 3.5% unless
        your number is lower. No number saved, or the list not being read: the plain launch test"""
        x = L.get("list_start_adr")
        # a stock under $10 on $100M+ a day counts too (heavy_low, Dec 25 2026), with the same ADR test
        if not LIST_RULE[0] or x is None:
            return bool(self.liquid[i] or self.heavy_low[i])
        return bool((self.liq_noadr[i] or self.heavy_noadr[i]) and self.adr_hi[i] >= (min(x, self.adr_min) if self.big else x))

    def start_base(self, i, prev=True):
        """the start day's own tests but "after a downtrend" (start_down): liquid, the volume, the day before under the 21 or the
        50 EMA, the close over the 21 EMA, no violent red candle in the way, 30% over the 52-week low, the move.
        prev=False leaves out the day-before test: the strong day of a WAITED START (waited_start)"""
        key = ("b", i) if prev else ("b", i, prev)
        sr = self._sr_l if LIST_RULE[0] else self._sr
        if key in sr:
            return sr[key]
        st = self.st
        c = st.c
        n = L["start_down_look"]
        # the volume and the % over the 52-week low: the rule's (0.8x, 30%), or your START DAYS numbers while that list is read
        rv_min, low_min = (L["list_start_rv"], L["list_start_low52"]) if LIST_RULE[0] else (L["start_rv"], L["min_above_low52"])
        # your highest-close number (list_start_hc; the user, Dec 25 2026): over the highest close of the hc sessions before
        hc = int(L.get("list_start_hc") or 0) if LIST_RULE[0] else 0
        chg_min = float(L.get("list_start_chg") or 0) if LIST_RULE[0] else 0      # your day-change number (Dec 25 2026)
        ok = bool((not chg_min or self.chg[i] >= chg_min) and i >= max(self.start, n + 2) and self.list_liquid(i) and self.rv_start[i] >= rv_min
                  and (not prev or c[i - 1] < self.e21[i - 1] or c[i - 1] < self.e50[i - 1]) and c[i] > self.e21[i]
                  and (not hc or (i >= hc and c[i] > c[i - hc:i].max()))
                  and not self.red_inside(i)
                  # your 30% rule holds for a start day too (the user, Nov 15 2026: "30% rule is the point, we are not interested
                  # in any stock close to their 52 week low; it can be below the day before but to get alerted and to get to
                  # the start table it has to pass"): the start day's CLOSE 30%+ over the 52-week low (NU Nov 13 2026: 17.9%)
                  and c[i] >= st.low52[i] * (1 + low_min / 100)
                  # the move: up 1 ADR+, OR up 4%+ with 0.8 ADR+ (the user, Nov 15 2026: ZETA Nov 9 2026, +4.5% on 2.2x with an
                  # ADR of 5.39% = 0.84 ADR, missed the 1 ADR alone; 4% and 0.8 ADR alone would have lost TTEK Oct 15 2026, +3.5%
                  # with a 2.8% ADR, the user's "start is 15th october after downtrend 1st day start"; "yes lets do that"). On 175
                  # stocks over 2 years: 1,319 start days (was 1,228), ran 20%+ 27% (26%), failed 32% (32%); every start of the
                  # 1 ADR rule stays; a stock moving 8% a day still needs +6.4%)
                  and ((self.start_move(i) and self.clpos[i] >= L["min_clpos"])
                       or (self.chg[i] >= L["gap_keep"] * self.gap[i] and self.gap[i] >= L["start_gap"] and st.o[i] > self.e21[i])))
        sr[key] = ok
        return ok

    def start_turn(self, k):
        """the TURN, whatever its strength: the close back over the 21 EMA after a downtrend. The start day's own "where"
        tests without its "how strong" ones: 6+ of the 10 closes before under the 21 EMA with the 21 EMA falling
        (start_down), the day before under the 21 or the 50 EMA, the close over the 21 EMA; liquid. UTI Dec 8 2026: 21.39
        over the 21 EMA 20.38 after 9 of 10 closes under it"""
        c = self.st.c
        return bool(k >= max(self.start, L["start_down_look"] + 2) and self.list_liquid(k) and self.start_down(k)
                    and (c[k - 1] < self.e21[k - 1] or c[k - 1] < self.e50[k - 1]) and c[k] > self.e21[k])

    def waiting_of(self, i):
        """the bar of the turn the stock is still waiting on at the close of bar i (i may be the last bar: for tomorrow), else
        None: a start_turn day in the last start_wait sessions, bar i included, with every close since over the 21 EMA
        (a close back under it ends the wait: the next strong day is then a start day the old way) and no start day of any
        kind since. The earliest turn of that unbroken run"""
        c = self.st.c
        kk = None
        for k in range(i, max(self.start, 1, i - L["start_wait"]), -1):
            if not c[k] > self.e21[k]:
                break
            if self.start_turn(k):
                kk = k
        if kk is None or any(self.start_day(m) or self.reclaim_start(m) or self.waited_start(m) for m in range(kk, i + 1)):
            return None
        return kk

    def waited_start(self, i):
        """a WAITED START (the user, Dec 29-30 2026, UTI Dec 14: "how come 14th december we missed", "we need fix so we dont miss
        days like that", "we still have to volume"). The rule asked for the turn and the strength on the SAME day: a stock
        that closed back over its 21 EMA on a quiet day was past the turn when its strong day came (the day before no
        longer under an EMA, the 10 closes before no longer a downtrend) and never got a start day. Now the turn waits:
        day i is the start day when a turn (start_turn) is behind it, in the last start_wait sessions with every close
        since over the 21 EMA and no start day since, and day i itself passes every "how strong" test of a start day: the
        volume, the move (1 ADR+, or 4%+ with 0.8 ADR+) in the top half of the day, the close over the 21 EMA, the %
        over the 52-week low, no violent red candle in the way (your START DAYS numbers while that list is read).
        UTI: the turn Dec 8 2026 (+6.3% on 1.0x, 25% over its low 17.14: under the rule's 30%, and under the user's 1.2x
        volume box); Dec 9 +0.7%, Dec 10 -2.0%, Dec 11 +3.9% are no start; Dec 14 +13.3% (1.75 ADR) on 1.46x closed 24.86,
        45% over the low, over the 21 / 50 EMA 21.05 / 21.51 = the start day.
        Only for the Start days table and the START DAY alert, as the reclaim start: Launches read start_day alone"""
        key = ("ws", i)
        sr = self._sr_l if LIST_RULE[0] else self._sr
        if key in sr:
            return sr[key]
        sr[key] = False
        ok = False
        if i >= 2 and self.start_base(i, prev=False) and not self.start_day(i) and not self.reclaim_start(i):
            # "the first one" as for a start day: no start day in the last start_first sessions whose move still holds (TENB:
            # its start day Nov 18 2026 held, so Dec 3 2026, a strong day after a new turn on Nov 23, is no second start)
            c = self.st.c
            ok = (self.waiting_of(i - 1) is not None
                  and not any(self.start_raw(m) and (c[m + 1:i] >= c[m - 1]).all() for m in range(max(self.start, 1, i - L["start_first"]), i)))
        sr[key] = ok
        return ok

    def reclaim_start(self, i):
        """a RECLAIM START (the user, Dec 3 2026, option A, "only 21 ema"; "makes sense we could have status for it showing its
        reclaim start to differentiate it"): within start_first (20) sessions after the stock's newest start day FAILED (it left
        the Start days table on a fail rule of start_listed: a close under the start day's low and the 21 EMA, a close 1 ADR
        under the start close, or the late line; not the 43-session stale rule), the day before closed under the 21 EMA and
        today closes back over it, with every other start-day test (start_base: the volume, the move, the top half, 30% over
        the 52-week low, no violent red candle in the way) but "after a downtrend". LSCC: start Nov 9 2026 (113.89, low 105.50)
        failed Nov 20 (98.31, under 105.50 and the 21 EMA 108.93); Nov 27 closed 103.62 under the 21 EMA 107.19, Nov 30 +10.4% on
        1.2x closed 114.41 over it (107.85): the reclaim start (the downtrend test had 5 closes of 10 under the 21 EMA, 6 needed).
        Nov 23 (+14.9% on 0.76x) stays out on its volume. Only for the Start days table and the START DAY alert: Launches read
        start_day alone. A regular start day is never a reclaim start; "the first one" counts from the failure on"""
        key = ("r", i)
        sr = self._sr_l if LIST_RULE[0] else self._sr
        if key in sr:
            return sr[key]
        sr[key] = False                 # while this day is read (failed_start looks at earlier days only)
        c = self.st.c
        ok = False
        if self.start_base(i) and self.rv_start[i] >= L["reclaim_rv"] and c[i - 1] < self.e21[i - 1] and not self.start_day(i):
            f = failed_start(self, i)
            ok = bool(f and not any(self.start_raw(k) and (c[k + 1:i] >= c[k - 1]).all() for k in range(f[1] + 1, i)))
        sr[key] = ok
        return ok

    def climax(self, i):
        """a climax gap (the user, Nov 11 2026: APP and HOOD Feb 13 2025, "climax top after 6-7 month uptrending stock", "then
        violent move down"): a power-size gap with the stock 90%+ over its 200 SMA the day before, closing in the lower half"""
        return bool(L["climax_ext"] and self.gap[i] >= L["power_gap"] and self.ext200_prev[i] >= L["climax_ext"] and self.clpos[i] < 0.5)

    def candidate(self, i, catalyst=True):
        """the must-haves of a launch day (catalyst=False: the regular launch only, without the catalyst and reversal days),
        or the first day of a new move (first_day)"""
        return self.regular(i, catalyst) or self.first_day(i)

    def regular(self, i, catalyst=True):
        st = self.st
        return bool(i >= self.start and self.liquid[i]
                    and ((self.gap[i] > 0 and self.chg[i] >= L["min_chg"] and self.held(i))
                         or (catalyst and (self.catalyst(i) or self.reversal(i))))
                    and self.rv[i] >= L["min_rv"] and st.c[i] > self.s200[i]
                    and (self.ext200_prev[i] <= L["max_ext200"] or (self.power(i) and self.ext200_prev[i] <= L["power_ext200"]))
                    and st.c[i] >= st.low52[i] * (1 + L["min_above_low52"] / 100))

    def laggard(self, i):
        """a launch day under the 200 SMA, on 2x+ volume and a catalyst (earnings or graded company news), closing over its
        1-month high (the previous 20 sessions' highest high: your rule, Nov 2 2026) and over its 50 EMA (under both the
        50 and the 200 qualifies for nothing: your rule, Nov 4 2026)"""
        st = self.st
        return bool(i >= self.start and self.liquid[i] and self.gap[i] > 0 and self.chg[i] >= L["min_chg"] and self.held(i)
                    and self.rv[i] >= L["lag_rv"] and st.c[i] <= self.s200[i] and st.c[i] > self.hi20[i] and st.c[i] > self.e50[i]
                    and st.c[i] >= st.low52[i] * (1 + L["min_above_low52"] / 100) and (self.sym, st.dates[i]) in NEWS_DAYS)

    def power(self, i):
        """a power day (an episodic pivot): volume 4x+, an 8%+ gap and a 10%+ day, closing over its 1-month high (the
        previous 20 sessions' highest high: your rule, Nov 2 2026)"""
        return bool(self.rv[i] >= L["power_rv"] and self.gap[i] >= L["power_gap"] and self.chg[i] >= L["power_chg"]
                    and self.st.c[i] > self.hi20[i])

    def neglect(self, i):
        """days since the highest high of the last 250 sessions (the base can be long), and the correction from it (%)"""
        h, l = self.st.h, self.st.l
        w = h[max(0, i - 250):i]
        k = int(np.argmax(w))
        days = w.size - k
        depth = 100 * (1 - l[i - days:i].min() / w[k]) if days > 1 else 0.0
        return days, depth


def groups_of(stocks_json, themes_json):
    """{symbol: ([group, ...], [area, ...])}: its portal themes and their areas, else its industry and sector"""
    area = {t["theme"]: t["category"] for t in themes_json if t.get("category") != "Auto groups"}
    out = {}
    for r in stocks_json:
        th = [t for t in (r.get("themes") or "").split(" | ") if t]
        if th:
            out[r["symbol"]] = (th, sorted({area[t] for t in th if t in area}))
        else:
            out[r["symbol"]] = ([r["industry"]] if r.get("industry") else [], [r["sector"]] if r.get("sector") else [])
    return out


def group_status(A, groups, cal):
    """{group: (members, status array over cal)}; status 2 = Leading, 1 = Turning up, 0 = not trending"""
    pos = {d: k for k, d in enumerate(cal)}
    members = collections.defaultdict(list)
    for s, (gs, ars) in groups.items():
        if s in A:
            for g in gs + ["area:" + x for x in ars]:
                members[g].append(s)
    out = {}
    for g, ms in members.items():
        if len(ms) < 3:
            continue
        T = len(cal)
        a50, a21, r21, r5, cnt = (np.full((len(ms), T), np.nan) for _ in range(5))
        for j, s in enumerate(ms):
            a = A[s]
            idx = [pos[d] for d in a.st.dates if d in pos]
            if len(idx) != len(a.st.dates):
                continue
            a50[j, idx] = a.st.c > a.e50
            a21[j, idx] = a.st.c > a.e21
            r21[j, idx] = a.ret21
            r5[j, idx] = a.ret5
        with np.errstate(all="ignore"):
            import warnings
            warnings.simplefilter("ignore", RuntimeWarning)
            n = np.sum(~np.isnan(a50), axis=0)
            sh50, sh21 = np.nanmean(a50, axis=0), np.nanmean(a21, axis=0)
            m21, m5 = np.nanmedian(r21, axis=0), np.nanmedian(r5, axis=0)
        stt = np.where((n >= 3) & (sh50 >= 0.6) & (m21 >= 8), 2, np.where((n >= 3) & (sh21 >= 0.5) & (m5 > 0), 1, 0))
        out[g] = (ms, stt, sh21, m21)
    return out


GR_TOP, GR_STRONG = 0.97, 0.90   # group rank tiers: ★ Top group = top 3%, Strong = 3-10% (2-year test, Nov 2 2026)
# the themes review (the user, Nov 10 2026; tools/user_answers_2026-11-10.txt th1-th4):
GR_TIER_MIN = 4     # a group is ranked on its TRADABLE stocks (the launch list's liquidity and ADR 3.5%+: "with adr high") when
                    # it has 4+ of them, and only then can it be ★ Top / Strong; with fewer: all its stocks, a rank, no tier
GR_SAME = 0.75      # a theme and an industry group sharing three-quarters+ of their stocks (shared / all stocks of both) are
                    # one pack: one name (the theme's) and one rank (Drug Distributors / Medical Distribution, Cruise Lines /
                    # Travel Services, Quantum Computing, Memory & Storage, Cybersecurity ...; Neoclouds, Optics & CPO, Gold
                    # Miners share less: both kept)
GR_WIDE = ("Aerospace & Defense",)   # broad industries also shown whole, as one loose list "<industry> (all)" (see group_rank)
GR_WIDE_TAG = " (all)"
# a theme's business lines by hand (the user, Dec 2 2026, Cybersecurity and Space: one industry group holds them all, so the
# automatic split by industry group missed them; "whatever the types ... if they have types as you explained 1-2-3-4 then go
# like that"): radar/theme_lines.json {theme: {line: "TICKERS"}}. Each line is its own, 2 stocks are enough, no "Other lines"
# (a new theme member not listed yet goes to "Other lines" until it is added). Only the split of the theme reads it.
GR_LINES = os.path.join(os.path.dirname(HERE), "radar", "theme_lines.json")
GR_NEAR = 0.25      # the levels inside a group (the user, Dec 2 2026; see group_rank): a laggard is at least a quarter of the way
                    # from the group's middle stock down to its worst stock
GR_LEAD = 0.5       # a leader at least half the way from the middle stock up to its top leader (was a quarter, GR_NEAR, to Dec 3
                    # 2026: the user, Enterprise SaaS, Collaboration line: "dbx ... not leader.. look 3m/1m/1w": DBX +1.1% / +4.0% /
                    # +7.4% (1W / 1M / 3M) tagged Leader next to BOX +8.0% / +15.8% / +44.7% and APPN +5.3% / +18.7% / +45.1%;
                    # half the line down 11-28% on the month put the middle stock so low that a quarter of the way up was ~+6)
GR_SMALL_B = 2.0    # a "small dog" (the user, Dec 1 2026: BW $0.7B next to POWL $6.7B): a market cap under $2B with a leader's
                    # advance is a follower (high beta), never a leader
GR_HOT, GR_HOT_BREADTH = 90, 60   # "Heating up": heat 90+ (the top 10% of its kind on the last week) with 60%+ of its stocks up


def _pct_rank_need(v, need):
    """percentile rank 0-1 of each value among the non-NaN ones (`need`+ of them, else all NaN)"""
    out = np.full(v.size, np.nan)
    ok = ~np.isnan(v)
    k = int(ok.sum())
    if k >= need:
        out[ok] = v[ok].argsort(kind="stable").argsort(kind="stable") / (k - 1)
    return out


def _pct_rank(v):
    """percentile rank 0-1 of each value among the non-NaN ones (5+ needed), as in the 2-year test"""
    return _pct_rank_need(v, 5)


LOOSE = " · other"     # a stock whose business-line group it doesn't move with: ranked under "<broad industry> · other", no tier


def ind_key(r, use_groups):
    """the stock's industry-level group: its tight business-line group (stocks.json "group", radar/pipeline.py, Nov 3
    2026), else "<broad industry> · other" (loose: a rank but no Top / Strong); the broad industry when no groups exist"""
    if use_groups:
        return r["group"] if r.get("group") else (r.get("industry") or "Other") + LOOSE
    return r.get("industry")


def uses_groups(stocks_rows):
    return any(r.get("group") for r in stocks_rows)


def group_rank(A, cal, stocks_rows, back=5):
    """Each theme on the portal and each industry (3+ stocks), ranked against the other groups of its kind (themes
    vs themes, industries vs industries) the Qullamaggie way: the median 1-, 3- and 6-month return of its stocks, each
    ranked as a percentile among the groups, averaged, and that average ranked again. Tier: top 3% = Top, 3-10% =
    Strong, the rest only a rank number (the 2-year test: below the top 10% no group did better than the bottom half).
    Also the rank `back` sessions ago, for the change. Returns {"asof", "themes", "industries", "rows": [...]}"""
    import warnings
    ug = uses_groups(stocks_rows)
    mem = collections.defaultdict(list)
    second = []
    for r in stocks_rows:
        s = r["symbol"]
        if s not in A:
            continue
        if r.get("class_of") or r.get("bought_out"):   # a second share class (stocks.json class_of, radar/share_classes.json): its
            second.append(s)                      # company counts once, by its main ticker (the user, Dec 26 2026); it keeps
            continue                              # its own RS (below) and reads its groups' rank (best_ranks). The same for
                                                  # a stock under a cash takeover (stocks.json bought_out, radar/bought_out.json,
                                                  # the user Dec 26 2026, CRTO: pinned under its offer price): no count, no tag
        for t in [x for x in (r.get("themes") or "").split(" | ") if x]:
            mem["theme:" + t].append(s)
        k_ = ind_key(r, ug)
        if k_:
            mem["ind:" + k_].append(s)
    names = sorted(g for g, ms in mem.items() if len(ms) >= 3)
    # ranked on its tradable stocks when it has 4+ (the user, Nov 10 2026), else on all of them without a tier
    trad = {g: [s for s in ms if A[s].rank_ok[-1]] for g, ms in mem.items()}
    full = dict(mem)
    mem = {g: (trad[g] if len(trad[g]) >= GR_TIER_MIN else ms) for g, ms in mem.items()}
    thin = {g for g in names if len(trad[g]) < GR_TIER_MIN}
    # one pack where a theme and an industry group hold nearly the same stocks: the industry group takes the theme's name
    same = {}
    for g in names:
        if not g.startswith("ind:") or g.endswith(LOOSE):
            continue
        a_ = set(full[g])
        best = max(((len(a_ & set(full[t])) / len(a_ | set(full[t])), t) for t in names if t.startswith("theme:")), default=(0, None))
        if best[0] >= GR_SAME:
            same[g] = best[1][6:]
    cols = [len(cal) - 1, len(cal) - 1 - back]
    calset = set(cal)
    def moves(s):                 # {calendar day: (1M, 3M, 6M, 1W, % vs its 50 EMA, % vs its 21 EMA, % vs its 10 EMA)}; None = off the calendar
        st = A[s].st
        if any(d not in calset for d in st.dates):  # as the test: a stock off the market calendar is left out
            return None
        where = {d: i for i, d in enumerate(st.dates[-(back + 2):])}
        off = len(st.dates) - len(where)
        out_ = {}
        for k in cols:
            i = where.get(cal[k])
            if i is None:
                continue
            i += off
            out_[k] = tuple(100 * (st.c[i] / st.c[i - n] - 1) if i >= n else np.nan for n in (21, 63, 126, 5)) \
                + tuple(100 * (st.c[i] / e_[i] - 1) if e_[i] > 0 else np.nan for e_ in (A[s].e50, A[s].e21, A[s].e10))
        return out_
    ret = {}
    for s in {x for g in names for x in mem[g]}:
        m_ = moves(s)
        if m_ is not None:
            ret[s] = m_
    # the group's other stocks (under the liquidity floors), for the leader / laggard tags only: no rank, tier or RS reads them
    for s in second:
        if s not in ret:
            m_ = moves(s)
            if m_ is not None:
                ret[s] = m_
    ret_all = dict(ret)
    for s in {x for g in names for x in full[g]} - set(ret):
        m_ = moves(s)
        if m_ is not None:
            ret_all[s] = m_
    P = {}
    med = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        for k in cols:
            M = np.array([np.nanmedian(np.array([ret[s][k][:3] for s in mem[g] if s in ret and k in ret[s]] or [(np.nan,) * 3]), axis=0)
                          for g in names]).reshape(len(names), 3)
            med[k] = M
            P[k] = np.full(len(names), np.nan)
            for kind in ("theme:", "ind:"):
                rows = [j for j, g in enumerate(names) if g.startswith(kind)]
                if not rows:
                    continue
                sub = M[rows]
                avg = np.nanmean([_pct_rank(sub[:, 0]), _pct_rank(sub[:, 1]), _pct_rank(sub[:, 2])], axis=0)
                P[k][rows] = _pct_rank(avg)
    # each group's stocks in order, the leader first. From Dec 1 2026 (the user, Optics & CPO: "some really making very
    # similar moves, charts look alike and some laggard ... it should be able to differentiate them", "COHR is leader: it has
    # to detect top dog for the theme", "AAOI really laggard", "i need you identify leaders and group movers, and laggards";
    # the fit score only says the stocks move on the same days, AAOI 0.82 next to COHR 0.91). The measure, in the user's
    # words: "when you choose them 1m/1w advance is the right approach to identify leaders and the followers", "21 ema as an
    # important factor, alongside the way chart movement is.. 50 ema is a helper.. obviously stock above all is the one
    # leading"; Neoclouds: "you putting crwv apld into same category as hut wulf not right.. hut wulf, shaz already been at
    # 21 ema yesterday, or very close to it" (Nov 30: HUT 0.0%, WULF +2.9%, SHAZ -2.1% vs their 21 EMA; CRWV -4.4%, APLD -8.5%).
    # Then: "1 month advance, then 7 day advance, then their market cap to decide leaders then followers and mid level and
    # laggards"; "when you compare bw and powl, obviously powl needs to be leaders, bcs bw is very small dog.. 10 times bigger
    # market cap.. bw would be high beta kind of name and leader followers" (BW $0.7B, +18% / +22%; POWL $6.7B, +17% / +13%).
    # Five tags. The levels are the group's own (the user, Dec 2 2026: "groups its own levels determines, in group we have to have
    # leader, and then the ones closely following ... even they are down.. whole point is leader in the group then stocks
    # that closely does better and so on (we already have rs, ranking etc to decide if theme itself worth to trade)"; "we
    # determined leader by 1month then 1 week weight, then adding 50 ema and 21 ema as a gauge"; "i never said leader has
    # to be above all"). So no test of its own on a stock (up on the month, over its 21 EMA ...): only its place in its group.
    #   Score       = its 1-month return + its 1-week return + the average of its % over / under its 21 EMA and its 50 EMA
    #                 (the month is the biggest number, then the week, the two EMAs the gauge);
    #   Top leader  = the best score among the stocks the group is ranked on with a market cap of $2B+ (GR_SMALL_B: "tiny
    #                 company cant be leader", POWL $6.7B not BW $0.7B); every group has one, also when all its stocks are down;
    #   Leader      = closely following it: a score at least half (GR_LEAD; a quarter to Dec 3 2026, DBX in Enterprise SaaS)
    #                 of the way from the group's middle stock (the median score) up to the top leader's;
    #   Follower    = the same with a market cap under $2B: the small, high-beta name (SHAZ $1.0B);
    #   Laggard     = a score at least a quarter of the way from the middle stock down to the group's worst ("if ETN, GEV
    #                 and CMI ... are the weakest of their line, then they are the weakest in the group.. if you put something
    #                 as a mid-level, but at the same time you say it is the weakest in the group, doesn't make sense"; "even
    #                 the whole group is bad.. if COHR is still the least bad, it's still the leader of the group");
    #   Mid level   = the rest, around the middle.
    # The order: the leaders, the followers, the mid level, the laggards, each by score
    # (was the 1-, 3- and 6-month return, the 2-year leader test of Nov 2 2026: the 6 months kept an old leader on top, LITE
    # -31% on the month). Earlier builds of Dec 1 asked a leader to be up on the month and the week and over its 21 EMA, the
    # top leader to be over its 10, 21 and 50 EMA, and called every stock under its 21 EMA a laggard (live Dec 2 for a few
    # hours): dropped, a group with nothing up on the month had no leader (29 of 100 themes).
    order, lead, leaders, followers, lag, order_all = {}, {}, {}, {}, {}, {}
    capb = {r["symbol"]: r.get("mcap_b") for r in stocks_rows}
    small = lambda s: capb.get(s) is not None and capb[s] < GR_SMALL_B
    def tiers(allm, ms, need=3):              # the stocks best first, and {stock: 0 leader, 1 follower, 2 mid level, 3 laggard}
        v = {s: ret_all[s][cols[0]] for s in allm}    # (1M, 3M, 6M, 1W, vs the 50 EMA, vs the 21 EMA, vs the 10 EMA)
        sc = {}
        for s in allm:
            g_ = np.nanmean([v[s][5], v[s][4]]) if not (np.isnan(v[s][5]) and np.isnan(v[s][4])) else 0.0
            sc[s] = v[s][0] + v[s][3] + g_
        have = sorted((s for s in allm if not np.isnan(sc[s])), key=lambda s: -sc[s])
        tier = {s: 2 for s in allm}
        if len(have) >= need:         # 3 stocks; 2 in a hand-made line of a theme (GR_LINES)
            top = next((s for s in have if s in ms and not small(s)), None) or next((s for s in have if s in ms), have[0])
            mid, low = float(np.median([sc[s] for s in have])), sc[have[-1]]
            up, dn = sc[top] - mid, mid - low
            for s in have:
                if s == top or sc[s] >= sc[top] or (up > 0 and sc[s] >= mid + GR_LEAD * up):   # a small stock over the top leader: a follower
                    tier[s] = 1 if small(s) and s != top else 0
                elif dn > 0 and sc[s] <= mid - GR_NEAR * dn:
                    tier[s] = 3
        else:
            top = ""
        k_ = lambda s: (0 if s == top else 1, tier[s], -(sc[s] if not np.isnan(sc[s]) else -1e9))
        return sorted(allm, key=k_), tier, top
    def tagged(allm, ms, need=3):                 # one group, or one business line of a theme: its order and its tags
        al, tier, top = tiers(allm, ms, need)
        return dict(order_all=al, order=[s for s in al if s in ms],   # the place "#2 of 14": among the stocks it is ranked on
                    leaders=[s for s in al if tier[s] == 0], followers=[s for s in al if tier[s] == 1],
                    lag=[s for s in al if tier[s] == 3], lead=top, tier=tier)
    # a theme's business lines (the user, Dec 1 2026, Data Center Power & Cooling: "those belongs to different industry sub
    # group, i think they should be grouped (in terms of leaders separate): electric equipment, industrial machinery needs to
    # be separated or sub category inside themes"): a theme with 2+ lines of 3+ stocks (a stock's line = its industry group
    # on the portal, ind_key) is read line by line: the same tags, the levels and the top leader inside each line; the
    # stocks of smaller lines together as "Other lines", with the tags they have in the whole theme and no top leader. Dec 1 2026: Specialty Industrial Machinery (GNRC, ITT, RRX ...) and
    # Electrical Equipment & Parts (POWL, AEIS, HUBB ...) apart; in Neoclouds the Bitcoin miners (RIOT) apart from AI Cloud &
    # Data-Center Hosting (HUT top leader, WULF). The theme's own order, for the place "#2 of 14", stays the whole theme's
    # a stock's line = its business line (the user, Dec 3 2026: no "Software · other" line inside a theme): its tight industry
    # group, else its home line (stocks.json group_home: the business line it doesn't move with, Dec 2 2026), else
    # "<industry> · other"; was its tight group or "· other" (Enterprise SaaS: WIX BSY OTEX FIG under "Software · other")
    line_of = {r["symbol"]: (r.get("group") or r.get("group_home") or ind_key(r, ug)) if ug else ind_key(r, ug) for r in stocks_rows}
    try:
        hj = json.load(open(GR_LINES))
        hand = {t: {s: k for k, v in ls.items() for s in v.split()} for t, ls in hj.items() if not t.startswith("_")}
        # a member not listed takes its line from the repo's industry lists (radar/industry_groups.json "hand") through the
        # theme's "_fallback" map (the user, Dec 2 2026, Small & Mid-cap Biotech: its members change with the co-movement test;
        # "Biotech: Oncology" -> "Oncology" ...); the theme's own list goes first
        ig = json.load(open(os.path.join(os.path.dirname(GR_LINES), "industry_groups.json"))).get("hand", {})
        for t, fm in hj.get("_fallback", {}).items():
            for grp, line in fm.items():
                for s in ig.get(grp, "").split():
                    hand.setdefault(t, {}).setdefault(s, line)
    except (OSError, ValueError):
        hand = {}
    subs = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        for g in names:
            ms = [s for s in mem[g] if s in ret and cols[0] in ret[s]]
            if len(ms) < 3:
                continue
            # the tags: every stock of the group, the ones under the liquidity floors too (the user, Dec 1 2026, asked for
            # CIFR and KEEL in Neoclouds); the top leader is one of the stocks the group is ranked on
            allm = [s for s in full[g] if s in ret_all and cols[0] in ret_all[s]]
            t_ = tagged(allm, ms)
            order_all[g], order[g], leaders[g], followers[g], lag[g], lead[g] = (t_[k] for k in ("order_all", "order", "leaders", "followers", "lag", "lead"))
            if not g.startswith("theme:"):
                continue
            by = collections.defaultdict(list)
            hl = hand.get(g[6:])
            for s in allm:
                by[(hl.get(s) or "Other lines") if hl else (line_of.get(s) or "Other")].append(s)
            nmin = 2 if hl else 3
            big = [k for k, v_ in by.items() if len(v_) >= nmin and k != "Other lines"]
            # a hand-made line keeps its name with 1 stock (the user, Dec 14 2026, Space: PL sat alone under "Other lines"
            # once BKSY fell under the $700M floor, and Aerospace & Defense lost its sections once DRS left the theme and
            # Defense electronics held only LHX): the 1-stock line is its own section with no top leader, its stock keeps
            # the tag it has in the whole theme; sections need one full line (2+ stocks) and a second line of any size
            one = [k for k, v_ in by.items() if hl and len(v_) < nmin and k != "Other lines"]
            if len(big) + len(one) < 2 or not big:
                continue
            rest = [s for k, v_ in by.items() if k not in big and k not in one for s in v_]
            parts = [(k, by[k]) for k in big + one] + ([("Other lines", rest)] if rest else [])
            out_ = []
            for k, v_ in parts:
                if k == "Other lines" or k in one:
                    al = [s for s in t_["order_all"] if s in v_]
                    t2 = dict(order_all=al, lead="", leaders=[s for s in al if t_["tier"][s] == 0],
                              followers=[s for s in al if t_["tier"][s] == 1], lag=[s for s in al if t_["tier"][s] == 3])
                else:
                    t2 = tagged(v_, ms, nmin)
                first = t2["order_all"][0]
                x_ = ret_all[first][cols[0]]
                out_.append(((k == "Other lines") * 2 + (k in one), -(x_[0] + x_[3]), -len(v_),
                             dict(name=k, stocks=" ".join(t2["order_all"]), lead=t2["lead"], leaders=" ".join(t2["leaders"]),
                                  followers=" ".join(t2["followers"]), lag=" ".join(t2["lag"]))))
            subs[g] = [d_ for *_, d_ in sorted(out_, key=lambda x: x[:3])]
    # each stock's rank against the whole market (the user, Nov 3 2026; like IBD's RS rating): its own 1-, 3- and 6-month
    # return, each ranked as a percentile among all these stocks, averaged and ranked again; RS = 1-99 (99 = the best)
    ss = [s for s in ret if cols[0] in ret[s]]
    rs, rs13 = {}, {}
    if len(ss) >= 5:
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            X = np.array([ret[s][cols[0]][:3] for s in ss], dtype=float).reshape(len(ss), 3)
            pr = _pct_rank_need(np.nanmean([_pct_rank_need(X[:, h], 5) for h in range(3)], axis=0), 5)
        rs = {s: int(min(99, max(1, math.floor(100 * pr[j])))) for j, s in enumerate(ss) if not np.isnan(pr[j])}
        # RS 1-3M (the user, Dec 26 2026: "what changes in our top 100 stocks if we ignore 6month only consider 1-3 months",
        # FRVO: +84% in a month, RS 67 on a 6 months of -47%): the same rank on the 1- and 3-month returns alone, next to the
        # RS, never in its place. Of the top 100 of Dec 24 2026 it keeps 75; FRVO 67 -> 95, QNT 84 -> 98, PLTR 95 -> 92
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            p13 = _pct_rank_need(np.nanmean([_pct_rank_need(X[:, h], 5) for h in range(2)], axis=0), 5)
        rs13 = {s: int(min(99, max(1, math.floor(100 * p13[j])))) for j, s in enumerate(ss) if not np.isnan(p13[j])}
    # "Heating up" (the user, Nov 10 2026: "I need that column for sure": the strength of the theme / industry group now, and
    # a short-term RS of the stock next to the 1/3/6-month one). Group heat = its stocks' median 1-week move and its breadth
    # (the share of them up on the week), each ranked among the groups of its kind, averaged and ranked again, 1-99.
    # Stock RS 1W-1M = its own 1-week and 1-month move ranked the same way against every stock
    heat, wk, br = {}, {}, {}
    rsw = {}
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        for kind in ("theme:", "ind:"):
            gs_ = [g for g in names if g.startswith(kind)]
            w_, b_ = [], []
            for g in gs_:
                x = np.array([ret[s][cols[0]][3] for s in mem[g] if s in ret and cols[0] in ret[s]], dtype=float)
                x = x[~np.isnan(x)]
                w_.append(float(np.median(x)) if x.size >= 3 else np.nan)
                b_.append(100 * float((x > 0).mean()) if x.size >= 3 else np.nan)
            if not gs_:
                continue
            hp = _pct_rank(np.nanmean([_pct_rank(np.array(w_)), _pct_rank(np.array(b_))], axis=0))
            for g, h_, a1, a2 in zip(gs_, hp, w_, b_):
                if not np.isnan(h_):
                    heat[g], wk[g], br[g] = int(min(99, max(1, math.floor(100 * h_)))), a1, a2
        if len(ss) >= 5:
            X = np.array([(ret[s][cols[0]][3], ret[s][cols[0]][0]) for s in ss], dtype=float).reshape(len(ss), 2)
            pw = _pct_rank_need(np.nanmean([_pct_rank_need(X[:, h], 5) for h in range(2)], axis=0), 5)
            rsw = {s: int(min(99, max(1, math.floor(100 * pw[j])))) for j, s in enumerate(ss) if not np.isnan(pw[j])}
    out = {"asof": cal[-1], "back_sessions": back, "top_pct": round(100 * (1 - GR_TOP)), "strong_pct": round(100 * (1 - GR_STRONG)),
           "leader_min_stocks": 5, "near": round(GR_NEAR, 3), "lead_near": round(GR_LEAD, 3), "small_cap_b": GR_SMALL_B, "rows": [], "_rs": rs, "_rsw": rsw, "_rs13": rs13, "tier_min_tradable": GR_TIER_MIN, "same_share": GR_SAME,
           "hot_heat": GR_HOT, "hot_breadth": GR_HOT_BREADTH}
    for kind, label in (("theme:", "themes"), ("ind:", "industries")):
        rows = [j for j, g in enumerate(names) if g.startswith(kind)]
        rk = {}
        for k in cols:
            ok = sorted((j for j in rows if not np.isnan(P[k][j])), key=lambda j: -P[k][j])
            rk[k] = {j: n + 1 for n, j in enumerate(ok)}
        out[label] = len(rk[cols[0]])
        for j in rows:
            p = P[cols[0]][j]
            if np.isnan(p):
                continue
            m = med[cols[0]][j]
            out["rows"].append(dict(group=names[j][len(kind):], kind=kind[:-1], rank=rk[cols[0]][j], of=len(rk[cols[0]]),
                                    pct=round(100 * float(p), 1), loose=names[j].endswith(LOOSE),
                                    tier="" if names[j].endswith(LOOSE) or names[j] in thin else "Top" if p >= GR_TOP else "Strong" if p >= GR_STRONG else "",
                                    rank_before=rk[cols[1]].get(j), members=len(full[names[j]]),
                                    # the themes review (Nov 2026): its tradable stocks (4+ for a tier), the theme it is one
                                    # pack with, and its heat (the last week + breadth)
                                    tradable=len(trad[names[j]]), thin=names[j] in thin, same_as=same.get(names[j]),
                                    heat=heat.get(names[j]), week=fnum(wk.get(names[j]), 1), breadth=fnum(br.get(names[j]), 0),
                                    hot=bool(heat.get(names[j], 0) >= GR_HOT and (br.get(names[j]) or 0) >= GR_HOT_BREADTH),
                                    median_1m=fnum(m[0], 1), median_3m=fnum(m[1], 1), median_6m=fnum(m[2], 1),
                                    order=" ".join(order.get(names[j], [])),
                                    lead=lead.get(names[j], ""), leaders=" ".join(leaders.get(names[j], [])),
                                    followers=" ".join(followers.get(names[j], [])),
                                    lag=" ".join(lag.get(names[j], [])),
                                    order_all=" ".join(order_all.get(names[j], [])), subs=subs.get(names[j])))
    # wide lists (the user, Nov 12 2026: aerospace & defense stocks "popping up, not even in your theme / industry list": 40 of
    # the 60 have no theme and 45 no tight group, and they do not move together: KRMN 0.45, AVEX 0.41, BETA 0.32 vs the 0.6 a
    # pack needs): the whole broad industry as one loose list, by business. Placed among the industry groups by the same
    # medians and heat, WITHOUT entering their ranking (no group's rank, tier or a stock's stars change) and with no tier
    ind_rows = [r for r in out["rows"] if r["kind"] == "ind"]
    for wname in GR_WIDE:
        allm = [r["symbol"] for r in stocks_rows if r.get("industry") == wname and r["symbol"] in A]
        tr_ = [s for s in allm if A[s].rank_ok[-1]]
        ms = [s for s in (tr_ if len(tr_) >= GR_TIER_MIN else allm) if s in ret and cols[0] in ret[s]]
        if len(ms) < 3 or not ind_rows:
            continue
        X = np.array([ret[s][cols[0]][:4] for s in ms], dtype=float).reshape(len(ms), 4)
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            m3 = np.nanmedian(X[:, :3], axis=0)
            wk_ = X[:, 3][~np.isnan(X[:, 3])]
        keys = ("median_1m", "median_3m", "median_6m")
        share = lambda v, k: float(np.mean([v > (r[k] if r.get(k) is not None else -1e9) for r in ind_rows]))
        comp = lambda vals: float(np.mean([share(v, k) for v, k in zip(vals, keys)]))
        mine = comp(m3)
        rank = 1 + sum(1 for r in ind_rows if comp([r.get(k) if r.get(k) is not None else -1e9 for k in keys]) > mine)
        week = float(np.median(wk_)) if wk_.size >= 3 else None
        breadth = 100 * float((wk_ > 0).mean()) if wk_.size >= 3 else None
        hrow = [r for r in ind_rows if r.get("heat") is not None and r.get("week") is not None and r.get("breadth") is not None]
        heat = None
        if week is not None and hrow:
            hs = lambda v, k: float(np.mean([v > r[k] for r in hrow]))
            mh = (hs(week, "week") + hs(breadth, "breadth")) / 2
            heat = int(min(99, max(1, math.floor(100 * float(np.mean([mh > (hs(r["week"], "week") + hs(r["breadth"], "breadth")) / 2 for r in hrow]))))))
        order = [s for _, s in sorted(((X[i, 0] if not np.isnan(X[i, 0]) else -1e9, ms[i]) for i in range(len(ms))), reverse=True)]
        out["rows"].append(dict(group=wname + GR_WIDE_TAG, kind="ind", rank=rank, of=len(ind_rows), pct=round(100 * mine, 1), loose=True, tier="",
                                rank_before=None, members=len(allm), tradable=len(tr_), thin=False, same_as=None, wide=wname,
                                heat=heat, week=fnum(week, 1), breadth=fnum(breadth, 0),
                                hot=bool((heat or 0) >= GR_HOT and (breadth or 0) >= GR_HOT_BREADTH),
                                median_1m=fnum(m3[0], 1), median_3m=fnum(m3[1], 1), median_6m=fnum(m3[2], 1), order=" ".join(order)))
    out["rows"].sort(key=lambda r: (r["kind"], r["rank"]))
    return out


def _pct_cols(X, need=5):
    """percentile rank 0-1 of each row within each column (NaN stays NaN; fewer than `need` values in a column: NaN)"""
    ok = ~np.isnan(X)
    k = ok.sum(axis=0)
    Xf = np.where(ok, X, -np.inf)
    order = Xf.argsort(axis=0, kind="stable").argsort(axis=0, kind="stable") - (X.shape[0] - k)[None, :]
    with np.errstate(all="ignore"):
        P = order / np.maximum(k - 1, 1)[None, :]
    return np.where(ok & (k >= need)[None, :], P, np.nan)


def rank_history(A, cal, stocks_rows, full=False):
    """the group rank and the market rank (as group_rank) on every day of the calendar, for the History test:
    (best group percentile per stock {symbol: array over days}, market percentile {symbol: array over days})"""
    import warnings
    ug = uses_groups(stocks_rows)
    pos = {d: k for k, d in enumerate(cal)}
    T = len(cal)
    mem, sg, second = collections.defaultdict(list), collections.defaultdict(list), []
    for r in stocks_rows:
        s = r["symbol"]
        if s not in A or any(d not in pos for d in A[s].st.dates):
            continue
        one = not (r.get("class_of") or r.get("bought_out"))   # a second share class, or a bought-out stock, reads its groups' rank and is not counted in them
        if not one: second.append(s)
        for t in [x for x in (r.get("themes") or "").split(" | ") if x]:
            sg[s].append("theme:" + t)
            if one: mem["theme:" + t].append(s)
        k_ = ind_key(r, ug)
        if k_:
            sg[s].append("ind:" + k_)
            if one: mem["ind:" + k_].append(s)
    names = [g for g, ms in mem.items() if len(ms) >= 3]
    gi = {g: j for j, g in enumerate(names)}
    syms = sorted({s for g in names for s in mem[g]} | {s for s in second if any(g in gi for g in sg[s])})
    si = {s: j for j, s in enumerate(syms)}
    R = {n: np.full((len(syms), T), np.nan) for n in (21, 63, 126)}
    for s in syms:
        st = A[s].st
        idx = [pos[d] for d in st.dates]
        for n in R:
            x = np.full(st.c.size, np.nan)
            x[n:] = 100 * (st.c[n:] / st.c[:-n] - 1)
            R[n][si[s], idx] = x
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        med = {n: np.array([np.nanmedian(R[n][[si[s] for s in mem[g]]], axis=0) for g in names]) for n in R}
        P = np.full((len(names), T), np.nan)
        for pref in ("theme:", "ind:"):
            rows = [gi[g] for g in names if g.startswith(pref)]
            if rows:
                P[rows] = _pct_cols(np.nanmean([_pct_cols(med[n][rows]) for n in R], axis=0))
        MK = _pct_cols(np.nanmean([_pct_cols(R[n]) for n in R], axis=0))
        Pt = P.copy()                              # a loose group's rank can't make Top / Strong
        for g, j in gi.items():
            if g.endswith(LOOSE):
                Pt[j] = np.minimum(Pt[j], GR_STRONG - 0.001)
        best = {s: np.nanmax(Pt[[gi[g] for g in sg[s] if g in gi]], axis=0) for s in syms if any(g in gi for g in sg[s])}
    if full:                                  # + every group's percentile per day, for the launch-day group rank
        return best, {s: MK[si[s]] for s in syms}, names, P, dict(sg)
    return best, {s: MK[si[s]] for s in syms}


def best_ranks(grank, stocks_rows):
    """{symbol: its best-ranked group (its themes and its industry) from group_rank()}: group, kind, rank, of, pct, tier"""
    if not grank:
        return {}
    by = {(r["kind"], r["group"]): r for r in grank["rows"]}
    for r in grank["rows"]:                       # an industry group that is one pack with a theme: the theme's name and rank
        if r.get("same_as") and by.get(("theme", r["same_as"])):
            by[("ind", r["group"])] = by[("theme", r["same_as"])]
    ug = uses_groups(stocks_rows)
    out = {}
    for r in stocks_rows:
        c = [by.get(("theme", t)) for t in (r.get("themes") or "").split(" | ") if t] + [by.get(("ind", ind_key(r, ug)))]
        c = [x for x in c if x]
        if c:
            b = max(c, key=lambda x: (min(x["pct"], 89.9) if x.get("loose") else x["pct"], -x["rank"]))
            # "alert" = the group an alert names: an industry's "· other" leftover group only for a stock with no ranked theme,
            # as on the Earnings tab (the user, Dec 26 2026, ASTS Dec 21: "Fixed & Integrated Telecom · other #82/212" for its
            # theme Space #61/116). The rank, the tier and the breakout grade keep the best group: a theme that loses to a
            # leftover group (counted at 89.9 at most) is never Top or Strong
            al = b
            if b.get("loose"):
                al = max((x for x in c if x["kind"] == "theme"), key=lambda x: (x["pct"], -x["rank"]), default=b)
            out[r["symbol"]] = dict(group=b["group"], kind=b["kind"], rank=b["rank"], of=b["of"], pct=b["pct"], tier=b["tier"],
                                    alert={k: al[k] for k in ("group", "kind", "rank", "of", "tier")})
    return out


def best_group(sym, k, groups, GS):
    """(status, name) of the best-trending group the stock belongs to on calendar day k: its themes first,
    then its area ("AI & Semis area"); -1 when it has none"""
    gs, ars = groups.get(sym, ([], []))
    best = (-1, "")
    for g in gs + ["area:" + x for x in ars]:
        if g in GS:
            s = int(GS[g][1][k])
            if s > best[0]:
                best = (s, g[5:] + " area" if g.startswith("area:") else g)
    return best


def grade(a, i):
    vol3, gap3, big = a.rv[i] >= L["rv_big"], a.gap[i] >= L["gap_big"], a.chg[i] >= L["chg_big"]
    bo = a.st.c[i] > a.hi20[i]
    gap6, under = a.gap[i] >= L["aplus_gap"], a.ext200_prev[i] < 0
    g = a.mem[i]
    if g >= 0:                                       # a delayed launch: credit the faded gap day
        vol3, gap3, big = True, True, big or a.chg[g] >= L["chg_big"]
        bo = bo or a.st.c[i] > a.hi20[g]
        gap6, under = a.gap[g] >= L["aplus_gap"], a.ext200_prev[g] < 0
    if vol3 and bo and gap6 and under:
        return "A+"
    if vol3 and bo and (gap3 or big):
        return "A"
    if int(vol3) + int(bo) + int(gap3) + int(big) >= 2:
        return "B"
    return "C"


def start_fields(a, k, pre):
    """a start day's fields for a row (pre = the key prefix)"""
    if k is None:
        return {pre: None}
    st = a.st
    return {pre: st.dates[k], pre + "_chg_pct": fnum(a.chg[k], 1), pre + "_gap_pct": fnum(a.gap[k], 1), pre + "_rel_vol": fnum(a.rv[k], 1),
            pre + "_close": fnum(st.c[k]), pre + "_ema21": fnum(a.e21[k]), pre + "_ema50": fnum(a.e50[k]),
            pre + "_vs_200_pct": fnum(100 * (st.c[k] / a.s200[k] - 1), 0),
            # the start day's close vs the highest close of the 21 sessions before it (the user, Nov 15 2026: "showing in
            # column if it was closing above 21d highest close"): over 0 = it closed above that high
            pre + "_vs_hc21_pct": fnum(100 * (st.c[k] / st.c[k - 21:k].max() - 1), 1) if k >= 21 else None}


def launch_row(sym, a, i, gstat, gname, S):
    st = a.st
    days, depth = a.neglect(i)
    h52 = st.high52[i]
    return dict(
        symbol=sym, tv=run.tv_symbol(sym, st.exchange), date=st.dates[i], grade=grade(a, i),
        gap_pct=fnum(a.gap[i], 1), chg_pct=fnum(a.chg[i], 1), rel_vol=fnum(a.rv[i], 1), close_in_range=fnum(100 * a.clpos[i], 0),
        faded=bool(a.clpos[i] < L["min_clpos"]), power=a.power(i),
        base_breakout=bool(st.c[i] > a.hi20[i] or (a.mem[i] >= 0 and st.c[i] > a.hi20[a.mem[i]])),
        delayed_from=st.dates[a.mem[i]] if a.mem[i] >= 0 else None, group=gname, group_status=STATUS.get(gstat, "No group"),
        pct_of_52w_high=fnum(100 * st.c[i] / h52, 0), near_high=bool(100 * st.c[i] / h52 >= L["near_high"]),
        days_since_high=days, correction_pct=fnum(depth, 0), above_52w_low_pct=fnum(100 * (st.c[i] / st.low52[i] - 1), 0), neglected=bool(days >= L["neglect_days"] or depth >= L["neglect_depth"]),
        vs_200_pct=fnum(100 * (st.c[i] / a.s200[i] - 1), 0), close=fnum(st.c[i]), low=fnum(st.l[i]),
        # the longest base the launch day cleared (by the bodies): "6-month", "3-month", "1-month" or None
        cleared={120: "6-month", 63: "3-month", 21: "1-month"}.get(a.cleared(i)),
        catalyst=bool(a.catalyst(i) and not (a.chg[i] >= L["min_chg"] and a.held(i))),     # in on the catalyst rule only
        reversal=a.reversal(i),                                                            # opened down, closed up 8%+
        # the first day of a new move (in on that rule only), launched under the 200 SMA, a climax gap
        first_day=bool(a.first_day(i) and not a.regular(i)), under_200=bool(st.c[i] <= a.s200[i]), climax=a.climax(i),
        # the start day of the move before this launch (the user, Nov 12 2026: "our launch date is totally wrong", the launch
        # is the earlier day that turned the trend): shown on the row, the launch day stays
        **start_fields(a, trend_start(a, i), "trend_start"),
    )


def flag_at(a, i):
    """a bull flag with a falling trendline (your SMCI June 2023 example): the top is at least a 1-month high (21
    sessions; a 3- or 6-month high counts too), the highest high of the last 25 sessions, 4 to 20 sessions back (the
    high and 4+ pullback days: a 5-day base, TTAN Oct 23-29 2026); the pole is the run into it (flag_run: 4+ ADRs);
    the pullback is 1.25-4 of the stock's own ADRs deep (SMCI June 2023: 21% = 3.2 ADRs) and closes stay above the
    50 EMA.
    The trendline runs from the top along the lower highs (the flattest line that keeps every high since under it).
    Returns (top index, depth %, line today, line tomorrow) or None."""
    st = a.st
    h, l, c = st.h, st.l, st.c
    if i < 50:
        return None
    t = i - 24 + int(np.argmax(h[i - 24:i + 1]))
    # 4 to 22 sessions from its top (your count, Nov 1 2026: AEHR's Mar 4 2026 top, the break Apr 2 on the 21st session)
    if not L["flag_days"] <= i - t <= L["flag_max_days"] or h[t] < h[max(0, t - 21):t].max():
        return None
    depth = 100 * (1 - l[t + 1:i + 1].min() / h[t])
    adr = st.adr[t] if st.adr[t] > 0 else 5.0
    if not L["flag_adr_min"] <= depth / adr <= L["flag_adr_max"]:
        return None
    # a flag pulls back in a controlled way: no violent drop, a gap down of 0.7+ ADR that closes 1+ ADR down on 1.3x+
    # volume, sellers with conviction (ARM Apr 27-28 2026 after its Apr 24 top: -1.3 ADR twice on 1.6x, gapping -0.7 and
    # -1.4 ADR; May 7 after the May 6 top: -1.5 ADR on 2.3x, gap -0.9 ADR: an ascending triangle, no flag. ARM Mar 27
    # gapped only -0.4 ADR: its flag Apr 13)
    if any(100 * (st.o[k] / c[k - 1] - 1) <= -0.7 * _adr(st, k) and a.chg[k] <= -_adr(st, k) and a.rv[k] >= 1.3 for k in range(t + 1, i + 1)):
        return None
    # the line starts at the day after the top when that day's high is almost the top's (flag_anchor: TOST Nov 4-5 2026)
    ta = flag_anchor(a, t)
    slope = flag_line(a, ta, i - 1)                # today's line: through the highs up to yesterday
    if slope is None or slope >= 0:
        return None
    line = h[ta] + slope * (i - ta)
    # it holds its 21 EMA (no close half an ADR under it: APPN Sep 8-11 2026 fell 1.4 ADRs under it from its Aug 31
    # high, a drop and bounce, no flag; SMCI Jun 2023 -0.2, ANF Aug 2026 -0.4) and closes above the 50 EMA; unless (your
    # rule, Nov 1 2026) its falling line is intact (no close over it since the top) and the line is in the upper half of
    # the pole, its run into the top: AEHR Mar 26-30 2026 closed 1.4 ADRs under the 21 EMA and under the 50 EMA, the line
    # held, and broke at 40.65 on Apr 2, 74% up its 22.66 - 46.95 pole. The breakout says when it closed under the 50 EMA.
    # And the drop came on light volume: no day down half an ADR+ on 1.3x+ volume (AEHR's down days 0.7-1.0x; APPN Sep 4
    # 2026 -1.2 ADR on 1.4x and Sep 8 -1.8 ADR on 2.4x, LIFE Sep 16-17 -0.6 / -0.8 ADR on 2.1x / 2.3x: sellers with
    # conviction, no flag)
    if any(c[k] < a.e50[k] or 100 * (c[k] / a.e21[k] - 1) < -0.5 * _adr(st, k) for k in range(t + 1, i + 1)):
        pk = pole_of(a, t)
        if pk is None or line < st.l[pk] + 0.5 * (h[t] - st.l[pk]) or not line_intact(a, t, i) \
                or any(a.chg[k] <= -L["flag_relax_drop"] * _adr(st, k) and a.rv[k] >= L["flag_relax_rv"] for k in range(t + 1, i + 1)):
            return None
    shape = flag_shape(a, t, i)
    if not shape:
        return None
    return t, depth, line, h[ta] + flag_line(a, ta, i) * (i + 1 - ta), shape     # tomorrow's: and today's; "bull flag" / "pennant"


def momentum_start(a, i):
    """the low the stock's current run started from (the user, Nov 1 2026): the lowest low of its last rest, 40+ sessions
    without a new 6-month high (the new-run rule); without one in the data, the lowest low of the last year. AEHR: Nov 21
    2025 (18.70); SMCI 2023: Jan 19"""
    st = a.st
    h, l = st.h, st.l
    if getattr(a, "_newhi120", None) is None:
        nh = np.zeros(h.size, dtype=bool)
        if h.size > 120:
            prev = np.lib.stride_tricks.sliding_window_view(h, 120).max(axis=1)[:-1]
            nh[120:] = h[120:] > prev
        a._newhi120 = nh
    k0 = max(120, i - 600)
    newhi = k0 + np.flatnonzero(a._newhi120[k0:i + 1])
    for x in range(newhi.size - 1, 0, -1):
        if newhi[x] - newhi[x - 1] >= L["rest_days"]:
            return int(newhi[x - 1] + np.argmin(l[newhi[x - 1]:newhi[x] + 1]))
    k0 = max(0, i - 252)
    return int(k0 + np.argmin(l[k0:i + 1]))


def flag_shape(a, t, i):
    """the consolidation from the top t to the day before i (your definitions, Nov 1 2026), or None:
    "bull flag"  a descending channel: lower highs on at least half and lower lows on more than half of the days down to
                 its low (ACN Oct 23-28 2026: 2 of 4, a pause then a V, the user's "drop and bounce": none), no higher
                 swing low after that low, and that drift down a controlled, lower-volume pullback: at or under 1.1x the
                 20-day average volume (APLD Apr 24-28 2026 0.82x, AEHR Mar 4-30 0.81x, SMCI, CAI, VEEV, ZS, TTAN, ANF
                 0.71-1.04x; not APPN Aug 31 - Sep 10 1.17x, ARM Mar 25-30 1.75x, VEEV Aug 27-31 1.62x: drops on heavy volume)
    "pennant"    converging, a symmetrical triangle: after its first low a higher swing low (any low over it: ARM Apr 7 2026, 137.58 over Mar 30's 136.00) while the
                 highs keep stepping down, the volume after that first low at or under 1.1x (ARM Mar 25 - Apr 10 2026:
                 highs Mar 25, Apr 1 down, lows Mar 30, Apr 2 / 7 up, 0.91x after Mar 30)
    Both ride the 10 or the 21 EMA (3+ days closing within an ADR of one: follow, flag_surf); the user, Nov 1 2026: it
    takes none of the agreed patterns off."""
    st = a.st
    h, l = st.h, st.l
    if i - t < 2:
        return None
    lo = t + 1 + int(np.argmin(l[t + 1:i]))

    def avg_rv(k0, k1):
        x = a.rv[k0:k1]
        x = x[np.isfinite(x)]
        return float(x.mean()) if x.size else None
    adr = _adr(st, lo)
    if any(l[x] <= l[x - 1] and l[x] <= l[x + 1] and l[x] >= l[lo] * (1 + L["pennant_low"] * adr / 100) for x in range(lo + 2, i - 1)):
        # the user's definition (given several times, written down Dec 2 2026): "A pennant needs two converging trendlines:
        # lower highs and higher lows squeezing into a point, usually over just one to three weeks". So: (1) one to three
        # weeks, 5 to pennant_max_days sessions from the top; (2) lower highs: the falling line drops pennant_drop_adr+ of an
        # ADR from the top (a line falling by cents is a flat top); (3) squeezing into a point: the room between the falling
        # line and the last 3 days' low under pennant_squeeze of the room at the start (the top to the first low).
        # SIBN Dec 1 2026 is NO pennant: 19 sessions from its Nov 4 top 25.92, the line 25.53 only 0.3 ADR under it = a
        # flat-top base after a gap up (an ascending triangle), the buy over 25.92. ARM Mar 25 - Apr 13 2026 is one: its
        # line 166.69 -> 149.00.
        ta = flag_anchor(a, t)
        s_ = flag_line(a, ta, i - 1)
        line = h[ta] + s_ * (i - ta) if s_ is not None else h[t]
        room0, room1 = h[t] - l[lo], line - l[max(lo + 1, i - 3):i].min()
        if i - t > L["pennant_max_days"] or h[t] - line < L["pennant_drop_adr"] * _adr(st, t) / 100 * h[t] \
                or room1 > L["pennant_squeeze"] * room0:
            return None
        v_ = avg_rv(lo + 1, i)
        return "pennant" if v_ is not None and v_ <= L["flag_vol_avg"] else None
    drift = range(t + 1, lo + 1)
    lh = sum(1 for x in drift if h[x] < h[x - 1])
    ll = sum(1 for x in drift if l[x] < l[x - 1])
    v_ = avg_rv(t + 1, lo + 1)
    return "bull flag" if 2 * lh >= len(drift) and 2 * ll > len(drift) and v_ is not None and v_ <= L["flag_vol_avg"] else None


def line_intact(a, t, i):
    """no close over a flag's falling line from the day it can break (5 sessions after its top t, like a flag break) to
    the day before i (each day's line: through the highs up to the day before it); AEHR Mar 9 2026 closed over its 2-day
    line, before there was a flag"""
    st = a.st
    ta = flag_anchor(a, t)
    for k in range(t + L["flag_days"] + 1, i):
        s_ = flag_line(a, ta, k - 1)
        if s_ is not None and st.c[k] > st.h[ta] + s_ * (k - ta):
            return False
    return True


def flag_anchor(a, t):
    """where a flag's falling line starts: the top t, or the day after it when that day's high is almost the top's (within
    flag_twin of an ADR under it): two highs side by side make the line from the top nearly flat, and no pullback can break
    it (the user, Nov 15 2026, TOST: top Nov 4 2026 36.01, Nov 5 35.99, then 35.56 35.20 34.67 34.37 34.37: the line from the
    top sat at 35.84 on Nov 13, the line along the lower highs at 34.05, and the close 34.68 broke it)"""
    st = a.st
    k = t + 1
    return k if k < len(st.h) and st.h[k] < st.h[t] and st.h[k] >= st.h[t] * (1 - L["flag_twin"] * _adr(st, t) / 100) else t


def flag_line(a, t, upto):
    """slope of the falling line from the top t through the highs t+1..upto. A high a little over the line redraws it
    (ARM Apr 8 2026: 153.42, 0.2 ADR over); a try that pokes half an ADR+ over and closes back under it is a failed try
    and the line stays (ARM Apr 10: 159.29, closed 148.93 under 150.48; Apr 13 closed 157.58 over 149.00)"""
    st = a.st
    h, c = st.h, st.c
    s = None
    for k in range(t + 1, upto + 1):
        sk = (h[k] - h[t]) / (k - t)
        if s is None:
            s = sk
            continue
        line = h[t] + s * (k - t)
        if h[k] > line and not (c[k] <= line and h[k] - line > L["flag_fail_adr"] * _adr(st, k) / 100 * line):
            s = max(s, sk)
    return s


def flag_run(a, t):
    """the run into a flag's top t: from the lowest low of the 25 sessions before it, 4+ of the stock's ADRs, and made
    by the trend, no single day 50%+ of it (CAI Aug 18 - 25 2026: 20.78 to 28.32, 5 ADRs, its biggest day a quarter of
    it; ANF's Aug 26 2026 gap day was most of its run: no flag after it, the Oct 5 pop is the entry)"""
    return pole_of(a, t) is not None


def pole_of(a, t):
    """the pole of a flag's top t (flag_run): the index of the low its run starts from, or None (AEHR's Mar 4 2026 top:
    from Feb 5's 22.66)"""
    st, c = a.st, a.st.c
    lo0 = max(1, t - 25)
    for m in range(t - 5, lo0 - 1, -1):     # an earlier high at that level with a pullback since: the pole starts after it
        if st.h[m] >= st.h[t] * (1 - 0.5 * _adr(st, t) / 100) and st.l[m + 1:t].min() <= st.h[m] * (1 - 1.25 * _adr(st, t) / 100):
            lo0 = m + 1
            break
    k = lo0 + int(np.argmin(st.l[lo0:t + 1]))
    run = st.h[t] - st.l[k]
    if k >= t or run <= 0 or 100 * run / st.l[k] < L["flag_run_adr"] * _adr(st, t):
        return None
    return k if max(c[m] - c[m - 1] for m in range(k + 1, t + 1)) <= 0.5 * run else None


def surfing(a, t, j):
    """days from t+1 to j closing within an ADR of the 10 or the 21 EMA: the flag consolidating at its EMAs, riding the
    10 EMA counts (SMCI Jun 16-27 2023, then the Jun 28 break of its line; TTAN Oct 26-29 2026 riding its 10 EMA, the 21
    EMA 5% under; ACN Oct 23-28 2026: 2 days, it fell and bounced)"""
    st, c = a.st, a.st.c
    return sum(1 for k in range(t + 1, j + 1) if min(abs(c[k] / a.e10[k] - 1), abs(c[k] / a.e21[k] - 1)) * 100 <= _adr(st, k))


def lower_highs(a, t, j):
    """days from t+1 to j making a lower high than the day before: the flag's downward move (3+ needed; TTAN Oct 26-29
    2026: 87.00, 83.92, 83.82, 81.07 under its Oct 23 high 87.75)"""
    h = a.st.h
    return sum(1 for k in range(t + 1, j + 1) if h[k] < h[k - 1])


def base_top(a, j, span=120):
    """the top of the base a breakout on day j clears: the highest high of the previous `span` sessions (120 = the
    larger base, ~6 months; 40 = the smaller one, ~2 months), leaving out the last 3 (the push into it), and how
    many sessions old that high is. RPD: the smaller base's top 13.87 (broken Oct 22 2026), the larger base's
    top 14.80, its Aug 11 high (broken Oct 23 on 2.1x volume, confirmed Oct 26)"""
    h = a.st.h
    lo, hi = max(0, j - span), j - 3
    if hi - lo < 10:
        return None, 0
    k = lo + int(np.argmax(h[lo:hi]))
    return h[k], j - k


def _adr(st, k):
    return st.adr[k] if st.adr[k] > 0 else 5.0


def _base_ok0(a, j, span):
    """(top, its index) when the base before day j is real: its top is 5+ sessions old and it pulled back 1.25+ of
    the stock's own ADRs from it (each ticker has its own character); else None"""
    st = a.st
    top, age = base_top(a, j, span)
    if not top or age < L["leg_pause"]:
        return None
    k = j - age
    if 100 * (1 - st.l[k:j].min() / top) < L["leg_adr"] * _adr(st, k):
        return None
    # and the closes pulled back too, or chopped sideways (2+ down closes): a one-day dip in an advance is no base
    # (GMAB Sep 23-30 2026: the closes 2% under the top at most and every one higher than the day before; Sep 30's
    # close over it was no breakout). ATRC Aug 24 - Sep 1 2026: closes 0.9 ADR under its 49.88, 4 down closes: a
    # base, broken out of Sep 2
    down = int((st.c[k + 1:j] < st.c[k:j - 1]).sum())
    if 100 * (1 - st.c[k + 1:j].min() / top) < L["leg_adr"] * _adr(st, k) and down < 2:
        return None
    return top, k


def tried(a, k, b0):
    """day k tried the base b0 = (top, its index) and stayed inside: it traded over the top and closed back under it,
    with no close over that top since it was set (a close over it is a breakout, counted or failed: other rules).
    Only a real try: a launch-size day (up 5%+ on 1.5x+ volume, L attempt_big) whose high went half an ADR or more over
    the top (L attempt_min_adr; CBRS Dec 1 2026: +17.3% on 2.6x, 128.13 = 0.6 ADR over 120.44). A plain poke keeps the
    top, as agreed before (RPD Oct 9 2026, GMAB Sep 17 2026, ARM May 6 2026 239.50 over 237.68): with every poke
    counted, 229 of the 1,127 days of the agreed examples changed (21 of 27 examples), with these two tests 4 (APPN
    Nov 5-10 2026: +8.5% on 1.9x up to 56.38 over its 54.12 top, closed 54.03)"""
    st = a.st
    if not (b0 and st.h[k] > b0[0] and st.c[k] < b0[0] and (st.c[b0[1] + 1:k] <= b0[0]).all()):
        return False
    if L["attempt_min_adr"] and st.h[k] < b0[0] * (1 + L["attempt_min_adr"] * _adr(st, k) / 100):
        return False
    if L["attempt_big"] and not (a.chg[k] >= L["min_chg"] and a.rv[k] >= L["min_rv"]):
        return False
    return True


def _base_try(a, j, span, _d=0):
    """base_ok with the day the base started: (top, its index, the first top's index) or None"""
    b = _base_ok0(a, j, span)
    first = b[1] if b else None
    if not L["attempt_top"]:
        return (b[0], b[1], first) if b else None
    st = a.st
    if b is None and _d < 3:
        # the top of the last `span` sessions is too young or without a pullback of its own: it still tops the base when
        # its day was such a try, as the day after it read it (the same base and the same first top: NEO Dec 1 2026 tried
        # 17.67, the 1-month top from Dec 2 on; on Dec 1 itself the 1-month top was still 18.15, Oct 30)
        top, age = base_top(a, j, span)
        if top and age:
            k = j - age
            t1 = _base_try(a, k + 1, span, _d + 1)
            if t1 and t1[1] == k:
                b, first = (top, k), t1[2]
    if b:
        for m in range(max(b[1] + 1, j - 3), j):        # the last 3 sessions (base_top leaves them out)
            if st.c[m] > b[0]:
                break                                   # a close over the top: the breakout rules have it
            if tried(a, m, b):
                b = (st.h[m], m)
    return (b[0], b[1], first) if b else None


def base_ok(a, j, span):
    """(top, its index) of the real base before day j (_base_ok0), with the try that stayed inside (the user, Dec 3 2026,
    CBRS: its base top 120.44, Nov 13 2026; Dec 1 traded up to 128.13 and closed 116.77 back under it: "it didnt creat new
    base it tried to break and it stayed inside", "its highest point becomes the base high"): a day that trades over the
    base top and closes back under it raises the top of that same base to its high, at once: no 5 sessions, no new
    pullback (those make a NEW base after a breakout). Until then the engine kept 120.44, took Dec 2's close 122.29 over
    it for no breakout (inside the 3-month base: half an ADR and 1x volume) and went to the next top, 222.50: no buy
    point at 128.13, off 3-SETUPS, no alert on Dec 3's break of it. Only a real try counts (tried). The top's index is
    the try's day; base_first gives the day the base started. L attempt_top 0 = the rule before.
    OFF since Dec 4 2026 (attempt_top 0; the user: "cbrs december 1st shouldnt have raised base high, ... the day before
    yesterday would have been breakout, and yesterday retest"; ANF Nov 24 2026 up to 178.38 over its 172.00 top, closed
    168.10: "shouldnt have raised highest point of base, following days were breakouts, and coming back to 172 again would
    be the retest"; "if smth pokes above highest high we need give 2 or 3 days see the action"). The poke keeps the old top:
    a close over it in the next 3 sessions is the breakout over the OLD top and its retest level stays the old top (ANF
    Nov 25 close 176.96 over 172.00, retest level 171.09-172.00; CBRS Dec 2 close 122.29 over 120.44); only when it does
    not break out, the poke's high becomes the base high once 5 sessions old with a pullback (APPN Nov 5 2026: 56.38)"""
    t = _base_try(a, j, span)
    return t[:2] if t else None


def base_first(a, j, k):
    """the day the base under the top of day k started, as read for day j: the top's own day, or, for a top raised by a
    try that stayed inside (base_ok), the day of the top it tried. The base keeps its age: Base day and the base length
    count from here (CBRS Dec 2 2026: top 128.13 of Dec 1, base day 13 from Nov 13)"""
    first = k
    for span in L["base_spans"]:
        t = _base_try(a, j, span)
        if t and t[1] == k:
            first = min(first, t[2])
    return first


def reach(a, j, top):
    """how far back a top on day j reaches: 6, 3 or 1 month(s) (the highest high of the last 120, 63 or 21 sessions,
    leaving out the last 3), 0 if none. VEEV Oct 9 2026: 291.40 a 1-month high inside its base under 296.24, the
    6-month high (Aug 27)"""
    h = a.st.h
    for span, m in ((120, 6), (63, 3), (21, 1)):
        lo, hi = max(0, j - span), j - 3
        if hi > lo and top >= h[lo:hi].max() * 0.999:
            return m
    return 0


def top_tries(a, i, top, lo):
    """the tries of a base's top up to day i: the high itself is the 1st, then each high within 0.2 ADR of the top (CAI Oct
    16 2026 at 0.23 ADR under was no try, Oct 21 at 0.06 the 3rd)
    after a pullback of 1.25+ ADRs from it (ARM 2026: 166.69 on Mar 25 and Apr 16, the 3rd try Apr 17; 237.68-239.50 on
    Apr 24 and May 6, the 3rd May 20). Returns the days, and whether it is an ascending triangle: after the last try a
    real pullback (1.25+ ADRs), shallower than the one before it"""
    st = a.st
    h, l = st.h, st.l
    # the base of this top starts after any clearly higher high (VEEV Oct 2026: its Aug 27 high 296.24 is the bigger
    # base's, not a try of the 291.40 top)
    over = [k for k in range(lo, i + 1) if h[k] > top * (1 + 0.25 * _adr(st, k) / 100)]
    lo = over[-1] + 1 if over else lo
    tries = []
    for k in range(lo, i + 1):
        if h[k] < top * (1 - L["try_adr"] * _adr(st, k) / 100):
            continue
        if not tries or (k - tries[-1] >= 2 and l[tries[-1] + 1:k].min() <= top * (1 - 1.25 * _adr(st, k) / 100)):
            tries.append(k)
    rising = False
    if len(tries) >= 2 and i - tries[-1] >= 2:
        before, after = l[tries[-2] + 1:tries[-1]].min(), l[tries[-1] + 1:i + 1].min()
        # the lows clearly rising: the 2nd pullback's low a quarter ADR+ over the 1st's (VEEV Aug 2026: 238.93 after
        # 238.32, a falling wedge from its 253.49 top, no triangle)
        rising = bool(before * (1 + 0.25 * _adr(st, i) / 100) < after <= top * (1 - 1.25 * _adr(st, i) / 100))
    return tries, rising


def base_breakout(a, j, used=()):
    """(top, its index) of the base a close on day j breaks out of, the larger base first; a breakout = a close half an
    ADR or more over the top on 1x+ volume (a weaker close over it mostly fell back: 60-70% within 5 days; GMAB Aug 14,
    Sep 18 2026), fresh (no such close in the 3 days before, not already run an ADR past it)"""
    st, c = a.st, a.st.c
    # once launched, the 3-month and the 1-month base (63 / 21 sessions; not 6 / 2 months: the bases after a launch are
    # shorter), the larger first
    for span in L["base_spans"]:
        b = base_ok(a, j, span)
        if not b or b[1] in used:
            continue
        top, k = b
        dec = top * (1 + L["bo_decisive"] * _adr(st, j) / 100)
        # whatever the volume (ATRC Aug 7 2026 over its 41.29 base high on 0.6x; ACN Oct 16 on 0.9x): the status says
        # when it was light, the alert during the day still wants 1x+ volume for the time of day
        # inside a bigger base (a higher high in the last 3 months, 20+ sessions old) it has to be decisive, on 1x+ volume
        # (APPN Oct 9 2026 over its 1-month high 39.67, under the Aug 31 high 44.06: 0.2 ADR on 0.9x, no; VEEV Oct 9
        # over 291.40, under its Aug 27 high 296.24: 0.5 ADR on 1.2x)
        m = j - 63 + int(np.argmax(st.h[j - 63:j])) if j >= 63 else None
        inside = m is not None and st.h[m] > top * 1.001 and j - m >= L["inner_big"]
        # ... only when that higher high is near: 25%+ over the top (the top 20%+ under it) it is the high from before a
        # drop, not the top of a base the stock is in, and a close over the top is the breakout (the user, Dec 3 2026,
        # COHR Dec 1 2026: "wasnt cohr brekaout deceber 1st that was clear one": closed 265.86, 0.75 ADR over its 245.73
        # top, on 0.93x, under its Oct 5 high 341.76, 39% over the top: not counted, "22% under the top 341.76", no
        # retest level). In the agreed examples the closes the test held back have that high 4-13% over the top (APPN
        # Oct 9 2026 11%, RPD Oct 9 12%, AMD Sep 9 13%, COHR Apr 8 7%, APLD May 5 4%). L inner_far 0 = always the test
        if inside and L["inner_far"] and st.h[m] >= top * (1 + L["inner_far"] / 100):
            inside = False
        if inside and not (c[j] > top * (1 + 0.5 * _adr(st, j) / 100) and a.rv[j] >= 1):
            continue
        if (c[j] > dec and max(c[j - 3:j]) <= dec
                and st.h[j - 3:j].max() < top * (1 + _adr(st, j - 1) / 100)):
            return b
    return inner_breakout(a, j, used)


def inner_base(a, j):
    """(top, its index) of the base inside a big base, before day j: when the stock has been in a base for a while (its
    high 20+ sessions old), the last 20 sessions' high is a level too, 2+ sessions old with a pullback after it
    (2+ down closes or 1.25 ADRs). APPN Oct 2026: under its Aug 31 high 44.06, the last 20 days' high 40.98 (Oct 12),
    Oct 13-14 pulling back tight under it; VEEV: under its Aug 27 high 296.24, 291.40 (Oct 1)"""
    st, c, h = a.st, a.st.c, a.st.h
    if j < 125:
        return None
    big = j - 120 + int(np.argmax(h[j - 120:j]))
    k = j - L["inner_span"] + int(np.argmax(h[j - L["inner_span"]:j]))
    if j - big < L["inner_big"] or k == big or j - k < 2 or h[k] >= h[big]:
        return None
    down = int((c[k + 1:j] < c[k:j - 1]).sum())
    if down < 2 and 100 * (1 - c[k + 1:j].min() / h[k]) < L["leg_adr"] * _adr(st, k):
        return None
    return h[k], k


def inner_breakout(a, j, used=()):
    """a decisive close (half an ADR+) over the inner base's high on 1x+ volume (APPN Oct 15 2026 over 40.98, 1.3 ADRs on
    1.7x; VEEV Oct 9 over 291.40 on 1.2x; APPN's Oct 9 poke, 0.2 ADR on 0.9x, no): (top, index, "inner")"""
    b = inner_base(a, j)
    if not b or b[1] in used:
        return None
    c = a.st.c
    if c[j] > b[0] * (1 + 0.5 * _adr(a.st, j) / 100) and a.rv[j] >= 1 and max(c[j - 3:j]) <= b[0]:
        return b[0], b[1], "inner"
    return None


def months_txt(a, j, level, k):
    """'a 6-month high' for a base top, by how long nothing traded over it: 7+ months are named by that length (bases over 6
    months), 'or more' when nothing in the data was higher"""
    n = below_since(a, j, level, k)
    m = n // 21
    whole = not (a.st.h[max(0, k - L["base_look"]):k] > level).any()
    if m < 7:
        return "a 6-month high"
    return f"{'an' if m in (8, 11, 18) else 'a'} {m}-month high" + (" or more: nothing higher in the data" if whole else "")


def below_since(a, j, level, k):
    """the base's length on day j: sessions since anything last traded above `level` before its top was set on
    day k (RPD: 13.87, set Oct 12 2026, last exceeded Aug 11; 14.80, set Aug 11, last exceeded in January)"""
    h = a.st.h
    look = L["base_look"]
    for m in range(k - 1, max(-1, k - look - 1), -1):
        if h[m] > level:
            return j - m - 1
    return j - max(0, k - look)


def resting(a, k):
    """day k is part of a consolidation, the stock's resting time: the volume dried up (5-day average 0.85 or less of
    the 50-day) while it surfs the 10 and 21 EMA (closing within an ADR of both) above the 50 EMA, with no big candle
    (body half an ADR or less) (ANF Sep 17 - Oct 2 2026, your "Sep 18 - Oct 4 or so": bodies 0.06-0.47 ADR)"""
    st, c = a.st, a.st.c
    if k < 50:
        return False
    adr = _adr(st, k)
    dry = st.v[k - 4:k + 1].mean() / st.v[k - 50:k].mean()
    return bool(dry <= L["dry_max"] and abs(c[k] / a.e10[k] - 1) <= adr / 100 and abs(c[k] / a.e21[k] - 1) <= adr / 100 and c[k] > a.e50[k]
                and abs(c[k] - st.o[k]) <= L["rest_body"] * adr / 100 * c[k - 1])


def dry_armed(a, k, top):
    """a dry-up entry is set up at the close of day k (your rule: a regular consolidation, the volume drying up, surfing
    the 10 and 21 EMA; ANF Oct 2 2026): inside the base, an ADR+ under its top; 5-day volume 0.75 or less of the
    50-day; closing within an ADR of both the 10 and the 21 EMA, above the 50 EMA. Its trigger is the pop out of it,
    the price expanding after the contraction (Qullamaggie: a breakout from a tight flag): see pop_level."""
    return all(resting(a, k - m) for m in range(3)) and bool(a.st.c[k] <= top * (1 - _adr(a.st, k) / 100))   # 3+ days of rest


def pop_level(a, k):
    """the pop after a setup on day k: day k is a tight candle, its range 0.8 ADR or less and its body half an ADR or less
    (ANF Oct 2 2026: range 0.74 ADR, body 0.11; Oct 1, range 1.02, body 0.33, was none) and the next day opens above its open and close and above the 10 and 21 EMA, both rising: pushing out of
    the surf (ANF Oct 5: opened 136.97 over Oct 2's 136.49 / 135.91 and its 10 / 21 EMA of 135.72 / 135.03; Oct 1 was
    no tight candle, 4.0%, and Oct 2's open faded). Returns the price the open has to clear, or None."""
    st = a.st
    unit = _adr(st, k) / 100 * st.c[k - 1]                 # one ADR in dollars
    if (not (a.e10[k] > a.e10[k - 1] and a.e21[k] > a.e21[k - 1]) or st.h[k] - st.l[k] > L["pop_tight"] * unit
            or abs(st.c[k] - st.o[k]) > L["tight_body"] * unit):
        return None
    return max(st.o[k], st.c[k], a.e10[k], a.e21[k])


def attempt_of(a, i):
    """a launch attempt (the user, Nov 10 2026): a launch-size day that closes under a higher high. (level, months, its
    index) or None. Under its 1-month high (the highest high of the previous 20 sessions: it cleared nothing yet; RPD Sep
    14 2026, +24% but 8% under its Aug 27 high; ATRC Jul 24 2026), or right under a 3- or 6-month high, within half an ADR
    (RHI Oct 23 2026: +21.7%, closed 45.87, 1.8% under its 6-month high 46.70: "launch attempt due to where it held ...
    right at resistance"). The launch is the close over that high. ACN Oct 1 -> 8 2026 is a delayed launch, not this"""
    if not L["attempt"]:
        return None
    st = a.st
    c, h = st.c, st.h
    if i >= 20:
        k = i - 20 + int(np.argmax(h[i - 20:i]))
        if c[i] <= h[k]:
            return float(h[k]), 1, k
    for n, m in ((120, 6), (63, 3)):
        if i >= n:
            k = i - n + int(np.argmax(h[i - n:i]))
            if h[k] * (1 - L["attempt_near"] * _adr(st, i) / 100) <= c[i] <= h[k]:
                # not when it popped out of the consolidation line (the user, Nov 11 2026: GMAB Aug 7 2026 "is gap out of
                # base breakout and launch and episodic pivot ... it popped out of consolidation line, creating new base new
                # move"): the close over every candle body of the last 6 months and within 1% of that wick high (31.25 vs
                # 31.41). RHI closed 1.8% under its high, AEHR Feb 11 2026 never cleared the 6-month bodies: attempts
                if a.cleared(i) == BASES[0] and c[i] >= h[k] * (1 - L["attempt_pop_pct"] / 100):
                    continue
                return float(h[k]), m, k
    return None


def base_months(a, i):
    """how long the base a close cleared is, in months of 21 sessions: the sessions since a candle body (the higher of open
    and close) was last over today's close (bases over 6 months, the user's charts: SHOP Jan 5 2017 out of a 19-month
    base, NIO Jul 2 2020 16 months, AMD Apr 22 2016 19 months). (months, True when nothing in the data was higher)"""
    st = a.st
    lo = max(0, i - L["base_look"])
    top = np.maximum(st.o[lo:i], st.c[lo:i])
    over = np.flatnonzero(top >= st.c[i])
    n = i - (lo + int(over[-1])) - 1 if over.size else i - lo
    return n // 21, not over.size


def range_line(a, t, upto):
    """slope of a long falling range's line (TEST, the user, Nov 30 2026: OKTA, "my line is around 210-211"): from the top t
    through its latest lower swing high (a high over the 2 sessions before and after it) whose line no close since the top
    went over; highs that poked over and closed back under don't move it. OKTA: top Oct 12 2026 235.00, through Nov 19's
    214.89 (Nov 23's 213.10 touches it too), 210.40 on Nov 30; the bull flag's line (flag_line) ran through the Oct 28 poke
    228.72 to 217.21. No such high: the flag's line, as before"""
    st = a.st
    h, c = st.h, st.c
    for k in range(upto - 2, t + 2, -1):
        if not (h[k] < h[t] and h[k] >= h[k - 2:k].max() and h[k] >= h[k + 1:k + 3].max()):
            continue
        s = (h[k] - h[t]) / (k - t)
        m = np.arange(t + 1, upto + 1)
        if s < 0 and np.all(c[t + 1:upto + 1] <= h[t] + s * (m - t) + 1e-9):
            return s
    return flag_line(a, t, upto)


def range_break(a, j):
    """a long falling range broken (the user's INTC chart, Apr 1 2026: "breakout of the 4-month falling range"): the highest
    high of the last 90 sessions is 35+ sessions old (longer than a flag), the line from it through the lower highs falls,
    and today closes over it from under it the day before, over the 21 and the 50 EMA, in the top half of the day on 1x+
    volume; the range held over the 200 SMA and is at most 8 ADRs deep (a range, not a collapse). Returns (top index, line
    today) or None. INTC: the line from Jan 22's 54.60 through Mar 16's 49.17, at 47.35 on Apr 1; closed 48.03"""
    st = a.st
    c, h, l = st.c, st.h, st.l
    if j < L["range_max"] + 5 or not (c[j] > c[j - 1] and c[j] > a.e21[j] and c[j] > a.e50[j] and a.clpos[j] >= 0.5
                                       # 1x+ volume, or a day up a full ADR (COHR Apr 8 2026: +10.5%, an 8.7% gap, on 0.8x)
                                       and (a.rv[j] >= 1 or a.chg[j] >= _adr(st, j))
                                       # a big day or a gap (the user, Nov 11 2026: "it has to break out of box or up down moving
                                       # area to a new price point, usually its gap"; VEEV Sep 30 2026 +2.5% and APPN Oct 8 2026
                                       # +2.4%, no gap: "nothing to do with falling range", "just building base up". The agreed
                                       # ones: INTC Apr 1 2026 +8.8%, AMD Apr 8 a 4.8% gap, COHR Apr 8 +10.5%, MRVL Aug 4 +12.8%)
                                       and (a.chg[j] >= L["range_day_adr"] * _adr(st, j) or a.gap[j] >= L["range_gap"])):
        return None
    t = j - L["range_max"] + int(np.argmax(h[j - L["range_max"]:j]))
    if j - t < L["range_min"]:
        return None
    s1, s0 = range_line(a, t, j - 1), range_line(a, t, j - 2)
    if s1 is None or s0 is None or s1 >= 0:
        return None
    line, prev = h[t] + s1 * (j - t), h[t] + s0 * (j - 1 - t)
    lo = float(l[t + 1:j].min())
    if not (c[j] > line and c[j - 1] <= prev) or 100 * (1 - lo / h[t]) > L["range_depth"] * _adr(st, t):
        return None
    k_lo = t + 1 + int(np.argmin(l[t + 1:j]))
    if not np.isnan(st.sma200[k_lo]) and lo < st.sma200[k_lo]:
        return None
    return t, float(line)


def range_watch_of(a, i):
    """for the phone alert (radar/alerts.py find_range): the falling range a close TOMORROW could break (range_break's tests that
    today's close, bar i, already settles): [the line tomorrow, 21 EMA, 50 EMA, ADR %, the top's date, the top] or None"""
    st = a.st
    c, h, l = st.c, st.h, st.l
    j = i + 1
    if j < L["range_max"] + 5:
        return None
    t = j - L["range_max"] + int(np.argmax(h[j - L["range_max"]:j]))
    if j - t < L["range_min"]:
        return None
    s1, s0 = range_line(a, t, j - 1), range_line(a, t, j - 2)
    if s1 is None or s0 is None or s1 >= 0:
        return None
    line, prev = h[t] + s1 * (j - t), h[t] + s0 * (j - 1 - t)
    lo = float(l[t + 1:j].min())
    if not c[i] <= prev or 100 * (1 - lo / h[t]) > L["range_depth"] * _adr(st, t):
        return None
    k_lo = t + 1 + int(np.argmin(l[t + 1:j]))
    if not np.isnan(st.sma200[k_lo]) and lo < st.sma200[k_lo]:
        return None
    return [fnum(line), fnum(a.e21[i]), fnum(a.e50[i]), fnum(_adr(st, i), 1), st.dates[t], fnum(h[t])]


def stalled_high(a, j):
    """the END OF CYCLE warning on day j (L stall): (the stalled high's bar, the peak before it) or None"""
    st = a.st
    h, c = st.h, st.c
    if j < 50:
        return None
    adr = _adr(st, j)
    hk = j - L["stall_look"] + int(np.argmax(h[j - L["stall_look"]:j]))
    if h[j] >= h[hk] or hk - 3 < 40:
        return None
    pk = hk - 40 + int(np.argmax(h[hk - 40:hk - 2]))
    if not (1 - L["stall_adr"] * adr / 100) * h[pk] <= h[hk] < (1 + L["stall_adr"] * adr / 100) * h[pk]:
        return None
    if h[pk] < h[max(0, pk - 60):pk + 1].max() * (1 - adr / 100) or st.l[pk:hk + 1].min() > h[pk] * (1 - L["stall_pull"] * adr / 100):
        return None                     # the earlier peak is at the highs, and the stock pulled back between the two
    if not any(a.chg[d] <= -_adr(st, d) for d in range(hk + 1, j + 1)):
        return None
    return (hk, pk) if c[j] < h[pk] and c[j] < a.e10[j] else None


def churn_at(a, i):
    """the top read on day i (L churn): big days both ways, no progress, at a stalled high: (up days, down days, net %) or None"""
    st = a.st
    n = L["churn_days"]
    if i < 60 + n:
        return None
    adr = _adr(st, i)
    up = sum(1 for d in range(i - n + 1, i + 1) if a.chg[d] >= _adr(st, d))
    dn = sum(1 for d in range(i - n + 1, i + 1) if a.chg[d] <= -_adr(st, d))
    net = 100 * (st.c[i] / st.c[i - n] - 1)
    hi, before = st.h[i - n + 1:i + 1].max(), st.h[i - n - 39:i - n + 1].max()
    if up >= L["churn_n"] and dn >= L["churn_n"] and abs(net) < adr and hi >= st.h[i - 59:i + 1].max() and hi < before * (1 + adr / 100) \
            and st.c[i] >= hi * (1 - 3 * adr / 100):
        return up, dn, net
    return None


def reset_base(a, j):
    """the reset before day j (L reset), without day j's own tests: (the top's bar, lower highs, range then, range now, the last
    lower high's bar) or None"""
    st = a.st
    h, l, c = st.h, st.l, st.c
    n = L["reset_look"]
    if not L["reset"] or j < n + 10 or j > len(c):
        return None
    top = j - n + int(np.argmax(h[j - n:j]))
    piv = [k for k in range(top + 3, j - 1) if h[k] == h[k - 3:min(j, k + 4)].max()]
    lows = []
    for k in piv:                       # the lower highs, each under the one before
        if h[k] < (h[lows[-1]] if lows else h[top]):
            lows.append(k)
    if len(lows) < L["reset_highs"] or j - 1 - top < 8:
        return None
    rng = 100 * (h - l) / c
    r5 = lambda k: float(rng[k - 4:k + 1].mean())
    wide, now = max(r5(k) for k in range(top + 4, j)), r5(j - 1)
    kb = top + int(np.argmin(l[top:j]))
    if now > L["reset_range"] * wide or j - kb < 10:
        return None
    return top, len(lows), wide, now, lows[-1]


def reset_start(a, j):
    """the NEW TREND START after a top on day j (L reset): reset_base, and day j is a start day (not only the first) that closes
    over both EMAs and over the last lower high"""
    c = a.st.c
    if not L["reset"] or not a.start_raw(j) or not a.rv_start[j] >= L["reset_rv"] or not (c[j] > a.e21[j] and c[j] > a.e50[j]):
        return None
    rb = reset_base(a, j)
    return rb if rb and c[j] > a.st.h[rb[4]] else None


@list_rule
def start_watch_of(a, i):
    """for the phone alert (radar/alerts.py find_start): what a start day TOMORROW needs from today's close (bar i), or None when
    tomorrow cannot be one: [21 EMA, 50 EMA, ADR %, the high a violent red candle of the last 5 sessions leaves to clear (0 = none),
    under the 200 SMA, lower highs of a reset (0 = none), the last lower high, the first start (False: only the reset start alerts),
    the RECLAIM START's failed start "2026-11-09, failed 2026-11-20" (None: a start after a downtrend), the highest close of
    the last list_start_hc sessions, today's included (None: no such number saved; the user, Dec 25 2026), and for a WAITED
    START only: the day of its waiting turn "2026-12-08" (Dec 29-30 2026, UTI)]"""
    st = a.st
    c = st.c
    n = L["start_down_look"]
    hc = int(L.get("list_start_hc") or 0) if LIST_RULE[0] else 0
    # a WAITED START tomorrow (the user, Dec 29-30 2026, UTI Dec 14): a turn is still waiting at today's close (waiting_of:
    # the close back over the 21 EMA after a downtrend, every close since over it, no start day since). Tomorrow needs the
    # alert's usual tests (over the 21 EMA, the move, the volume, the red candle's high, the % over the low at the live
    # price); the day before under an EMA and the downtrend are not asked again. [11] = the turn's day. Before the other
    # ways: such a stock may have closed over both EMAs (UTI Dec 11 2026: 21.94 over 20.67 and 21.38)
    if i >= max(a.start, n + 2) and a.list_liquid(i):
        wk = a.waiting_of(i)
        if wk is not None and not any(a.start_raw(m) and (c[m + 1:i + 1] >= c[m - 1]).all() for m in range(max(a.start, 1, i + 1 - L["start_first"]), i + 1)):
            red = max([st.h[d] for d in range(max(1, i + 1 - L["red_look"]), i + 1) if a.chg[d] <= -L["red_adr"] * _adr(st, d)], default=0)
            return [fnum(a.e21[i]), fnum(a.e50[i]), fnum(_adr(st, i), 1), fnum(red), bool(c[i] <= a.s200[i]), 0, None, True, None,
                    fnum(c[max(0, i - hc + 1):i + 1].max()) if hc else None, st.dates[wk]]
    if i < max(a.start, n + 2) or not a.list_liquid(i) or not (c[i] < a.e21[i] or c[i] < a.e50[i]):
        return None
    rc = None
    if sum(1 for k in range(i - n + 1, i + 1) if c[k] < a.e21[k]) < L["start_down"] or not a.e21[i] < a.e21[i - n]:
        # no downtrend: a RECLAIM START tomorrow (the user, Dec 3 2026, option A): today closed under the 21 EMA within
        # start_first sessions after the stock's newest start day failed (reclaim_start; LSCC Nov 27 2026 for Nov 30)
        f = failed_start(a, i + 1) if c[i] < a.e21[i] else None
        if not f:
            return None
        rc = f"{st.dates[f[0]]}, failed {st.dates[f[1]]}"
    k0 = max(a.start, 1, i + 1 - L["start_first"]) if rc is None else f[1] + 1        # a reclaim: the first one counts from the failure on
    first = not any(a.start_raw(k) and (c[k + 1:i + 1] >= c[k - 1]).all() for k in range(k0, i + 1))
    rb = reset_base(a, i + 1) if rc is None else None
    if not first and not rb:            # after an earlier start only the reset start still alerts (AMD Sep 4 -> Sep 8 2026)
        return None
    red = max([st.h[d] for d in range(max(1, i + 1 - L["red_look"]), i + 1) if a.chg[d] <= -L["red_adr"] * _adr(st, d)], default=0)
    return [fnum(a.e21[i]), fnum(a.e50[i]), fnum(_adr(st, i), 1), fnum(red), bool(c[i] <= a.s200[i]), rb[1] if rb else 0, fnum(st.h[rb[4]]) if rb else None, first, rc,
            fnum(c[max(0, i - hc + 1):i + 1].max()) if hc else None]


def whiplash(a, i):
    """how many times the close crossed the 50 EMA in the 60 sessions to day i"""
    c, e = a.st.c, a.e50
    k0 = max(1, i - L["whip_look"] + 1)
    return int(sum(1 for k in range(k0, i + 1) if (c[k] > e[k]) != (c[k - 1] > e[k - 1])))


def follow(a, i0, i, pick=False):
    """what happened from the launch close (i0) to bar i: status, gain, exit signal, current base and pattern.
    pick: a stock you follow from the Watchlist tab, from the close you added it at (i0): no launch day, and its top
    starts at its base top when it was under it"""
    st, c = a.st, a.st.c
    exit_k = next((k for k in range(i0 + 1, i + 1) if c[k] < a.e21[k]), None)
    out50 = next((k for k in range(i0 + 2, i + 1) if c[k] < a.e50[k] and c[k - 1] < a.e50[k - 1]), None)
    # the 50 EMA undercut (your rule, Nov 1 2026): after 2 closes in a row under the 50 EMA a launch waits in the 50 EMA
    # undercut tab; the next session has to close back over it (the reclaim: AEHR Mar 31 2026 after Mar 27 & 30), a 3rd
    # close under takes it off the list
    off50 = next((k for k in range(i0 + 3, i + 1) if all(c[m] < a.e50[m] for m in (k - 2, k - 1, k))), None)
    under50 = bool(i >= i0 + 2 and c[i] < a.e50[i] and c[i - 1] < a.e50[i - 1] and (off50 is None or not pick))
    r = st.df.iloc[i]
    code = int(r.code)

    def surf(e):
        n = 0
        for k in range(i, i0, -1):
            if c[k] < e[k]:
                break
            n += 1
        return n
    dry = st.v[i - 4:i + 1].mean() / st.v[i - 50:i].mean() if i >= 50 else np.nan
    # a leg = a close out of a base: above the base top (the highest high of ~6 months, at least 5 sessions old)
    # on 1x+ volume, from under it the day before (RPD Oct 23 2026: 14.91 over its 14.80 Aug high on 2.1x); or a close above the trendline
    # of a flag that formed at the highs. A poke that falls back (RPD Oct 9, inside its base) is no leg.
    # One leg per base: after a leg, the next needs a new high first.
    # leg 1 = the launch when it closed out of its base (SMCI May 3 2023, at an all-time high); a launch inside its
    # base (RPD Sep 14 2026, under its Aug high) is leg 0 until the first breakout out of the base
    b0 = base_ok(a, i0, 120)
    leg = 1 if not b0 or c[i0] > b0[0] or a.cleared(i0) >= BASES[-1] else 0    # cleared at least its 1-month base by the bodies: leg 1 (GMAB Aug 7)
    H, last_new, armed, rested, last_leg = st.h[i0], i0, False, None, i0
    if pick and b0 and b0[0] > H:
        H = b0[0]
    used, bo = set(), None                                  # bo = (day, top, top index) of the last base breakout
    used_flags = set()            # a flag's line break and the later close over its top are two entries (CAI Sep 14 / 15 2026)
    # the level a retest comes back to: the broken base's top, by the candle bodies (each day the higher of its open and
    # close) or by the wicks, either one (SPOT Oct 2026: the bodies topped at $536.98 under the $540.82 wick).
    # rlv = (breakout day, bodies' top, wick top). A launch that closed out of its base broke that base too (SPOT Oct 22
    # over its October base, back to it Oct 28)
    body = lambda lo, hi: float(np.maximum(st.o[lo:hi], st.c[lo:hi]).max())
    rlv = (i0, min(body(i0 - 20, i0), st.h[i0 - 20:i0].max()), float(st.h[i0 - 20:i0].max())) \
        if i0 >= 20 and c[i0] > st.h[i0 - 20:i0].max() else None
    # a launch can clear an older, higher top too (the user, Nov 16 2026, AZTA: launched Nov 11 2026 at 48.90 over its Oct 6 top
    # 46.41, 26 sessions back, body top 43.76 = that day's open; the 20-day level was 41.27-41.71, so the Nov 12-13 retest of
    # 43.76-46.41, low 43.15, was never seen): the 6- or 3-month high when the close cleared it, its bodies from 20 sessions
    # before that top. The level in play is the higher one while the close holds over its bodies, else the 20-day one (SPOT
    # Oct 28 2026 at 536.98 under its older 565.00; ACN Oct 7 2026 at 195.00 under 199.65): chosen after the loop
    fb0 = flat_break(a, i0) if rlv else None
    if fb0:
        rlv = fb0                    # the flat-top band (flat_break): the retest level, the wick left out
    rlv_hi = None
    if rlv:
        for n_ in BASES[:2]:
            if i0 >= n_ and c[i0] > st.h[i0 - n_:i0].max() > rlv[2] * 1.001:
                k_ = i0 - n_ + int(np.argmax(st.h[i0 - n_:i0]))
                if fb0 and (flat_top(a, fb0[0] - 1) or {}).get("wick") == st.dates[k_]:
                    break            # the higher top is the flat top's lone wick: left out (PTRN Nov 12 2026, 22.19)
                rlv_hi = (i0, min(body(max(0, k_ - 20), i0), float(st.h[k_])), float(st.h[k_]))
                break
    rlv0 = rlv
    dry_done, dry_day, flag_day, fline = False, None, None, None        # one dry-up entry per base (ANF: Oct 5 2026, not again)
    ftop, fshape = None, None
    weak_bo, thru_day = None, None                          # a weak breakout (day, top) waiting for its follow-through
    inner_day = None                                        # the day of the last inner base breakout
    lvl = H                                                 # the level the leg broke out of: the launch day's high, then the base top
    nbo = 0                                                 # breakouts since the launch (for the grade: the 1st and 2nd work best)
    # the launch attempt (the user, Nov 10 2026): the launch day closed under a higher high; the close over it confirms it
    # a first day (the launch from under the 21 / 50 EMA: GLOB Oct 1 2026, FLY Nov 6 2026) is the launch itself, not an attempt
    # under an older high; and in its first 10 sessions it is not taken off the list while it holds the close it launched
    # from (the user: "then testing gap holding up": GLOB Oct 2-7 2026 closed 35.10-35.75, under its still-falling EMAs, over
    # the 34.70 it gapped from)
    first0 = bool(not pick and a.first_day(i0) and not a.regular(i0))
    under0 = bool(not pick and c[i0] < a.e50[i0])
    att = attempt_of(a, i0) if not pick and not first0 else None
    att_conf = next((k for k in range(i0 + 1, i + 1) if c[k] > att[0]), None) if att else None
    # the list rules (the user, Nov 10 2026: "its 2 closes. not only that, if 50 ema or 21 ema not trending up stock we not
    # interested, one has to be going up"; "it has to break out of box or up down moving area [to a] new price point"):
    # off after 2 closes in a row under the 50 EMA, or when neither the 21 nor the 50 EMA is rising (vs 5 sessions ago);
    # back on the day it breaks out (a base or flag breakout, a falling range broken, a launch-size day, the 50 EMA undercut
    # & reclaim) with the close over the 50 EMA and one of the two EMAs rising again. AMD 2026: off Feb 27, back Apr 8.
    # Not for your picks (the Follow button): they stay until you remove them
    rd = L["ema_rise_days"]
    rising = lambda k: bool(a.e21[k] > a.e21[k - rd] or a.e50[k] > a.e50[k - rd])

    def r50(k):
        """the 50 EMA undercut & reclaim on day k (see reclaim50 below)"""
        return bool(k >= i0 + 1 + L["undercut_closes"] and all(c[k - m] < a.e50[k - m] for m in range(1, L["undercut_closes"] + 1)) and st.l[k] < a.e50[k] and st.l[k] < st.o[k]
                    and c[k] > a.e50[k] and c[k] - st.l[k] >= 0.5 * (st.h[k] - st.l[k]) and c[k] < st.h[i0:k].max()
                    and (not L["reclaim50_rising"] or a.e50[k] > a.e50[k - 5]))
    off_since, off_why, back_day, back_from = None, None, None, None
    failed, rng_day, rng = None, None, None                 # the last failed breakout (day, top, breakout day); the falling range broken
    stall, reset_day, reset = None, None, None              # the end-of-cycle warning (day, high bar, peak bar); the reset start
    stall_top = None                                        # a failed breakout's warning: the top it failed at
    for j in range(i0 + 1, i + 1):
        if not dry_done and dry_armed(a, j - 1, H):
            lv = pop_level(a, j - 1)
            if lv and st.o[j] > lv:
                dry_done, dry_day = True, j
        f = flag_at(a, j)               # after any recent high, not only a new high of the run (each flag top once)
        # a flag at the highs, after the leg has run 4+ of the stock's own ADRs from its start (SMCI Jun 2023: 85%,
        # 13 ADRs, then the flag); a trendline break in the base right after a launch is an entry, not a new leg
        # (ANF Sep 16 2026: 5% past its Aug 26 launch close; Oct 5, after the volume dried up, your entry in the base)
        # a flag after a recent high, at the top of a base or inside a bigger one (TTAN Oct 2026 under its Aug 28 high
        # 102.95), wedging down: 3+ lower highs, after a run made by the trend
        at_highs = bool(f and flag_run(a, f[0]) and lower_highs(a, f[0], j - 1) >= L["flag_down_days"])
        # the flag buy: the high and 4+ pullback days (a 5-day base), consolidating at the 10 / 21 EMA (3+ days surfing
        # them), then the close over its falling line and the 10 & 21 EMA (SMCI Jun 28 2023; TTAN Oct 30 2026 after its
        # Oct 23 high). An entry inside the base, not a new leg: the leg comes with the close over the base top (CAI
        # Sep 14 2026 the flag, Sep 15 the base breakout). Without the surfing it is no flag (ACN Oct 29 2026, a drop
        # and bounce under its Oct 22 high 259.39)
        flag_go = bool(L["flag_legs"] and f and at_highs and f[0] not in used_flags and j - f[0] > L["flag_days"] and c[j] > f[2] and c[j - 1] <= (flag_at(a, j - 1) or (0, 0, np.inf))[2]
                       and surfing(a, f[0], j - 1) >= L["flag_surf"] and c[j] > a.e10[j] and c[j] > a.e21[j])
        b = base_breakout(a, j, used)
        # (not when that earlier breakout was only of the inner base, the last 20 days' high, and this one is of the main
        # base: the user, Nov 12 2026, APPN: "october 21st is breakout out of august 31st base!!!": Oct 15 2026 broke the
        # inner base 40.98, Oct 20 closed 44.51 over the Aug 31 top 44.06 and was swallowed as its continuation)
        if b and bo and j - bo[0] < L["leg_pause"] and (c[bo[0]:j] >= bo[1]).all() and not (inner_day == bo[0] and len(b) == 2):
            used.add(b[1])               # continuation of that breakout, no new one (ATRC Jul 28 2026 over its Feb high
            b = None                     # 38.32 the day after Jul 27's breakout of 36.33: the retest level stays 36.33)
        # the follow-through of a caution breakout (closed within 0.5% over the top), within 3 sessions: it opens over
        # the day before's close and closes more than 0.5% over the top, the low may dip back under it: the new leg
        # starts here (ARM Apr 17 2026 closed 166.73 over 166.69; Apr 20 opened 167.41, low 164.10, closed 175.10: leg 2.
        # GMAB Aug 14 2026 -> Aug 17; ATRC Aug 7 -> Aug 11. GMAB's Sep 18 got none: Sep 22 closed 1.7% over but opened
        # under the day before's close; still inside its 34.7 range until Oct 5)
        if weak_bo and not b and j - weak_bo[0] <= 3 and st.o[j] > c[j - 1] \
                and c[j] > weak_bo[1] * (1 + L["caution_pct"] / 100):
            if leg == 0 or j - last_leg >= L["leg_pause"]:
                leg = 1 if j - last_new >= L["rest_days"] else leg + 1
                last_leg, armed, thru_day = j, False, j
            weak_bo = None
        if flag_go:                                       # an entry in the base: the leg and its level stay
            flag_day, fline, ftop, fshape = j, f[2], f[0], f[4]
            used_flags.add(f[0])
        if b:
            nbo += 1
            used.add(b[1])                                # each base top gives at most one breakout
            inner_day = j if len(b) > 2 else inner_day
            b = b[:2]
            bo, lvl = (j, b[0], b[1]), b[0]
            rlv = (j, min(body(max(0, b[1] - 20), max(b[1] + 1, j - 3)), b[0]), float(b[0]))   # the base's bodies, not the push into it
            rlv = flat_break(a, j) or rlv                 # a flat top broken in the last 5 sessions: its band (flat_break)
            # a close more than 0.5% over the top is a breakout and a new leg; within 0.5% (but over it) a breakout with
            # caution, still the same leg until it follows through (GMAB 2026: Aug 14 0.47%, Sep 18 0.23%; ARM Apr 17
            # 0.02%; CAI Oct 27 2.4%: a breakout, leg 4)
            weak = bool(c[j] <= b[0] * (1 + L["caution_pct"] / 100))
            # its follow-through starts the leg (a leg runs from a breakout through the run and the pullback until the
            # next breakout: GMAB 2026 Aug 14 over the launch day's high, Oct 5 out of the 34.7 range, Oct 23)
            weak_bo = (j, b[0]) if weak else None
            if not weak and (leg == 0 or j - last_leg >= L["leg_pause"]):  # breakouts a few days apart (Oct 22 / Oct 23) are one leg
                # after a rest of 40+ sessions without a new high, the breakout starts a new run: leg 1 again
                leg = 1 if j - last_new >= L["rest_days"] else leg + 1
                if leg == 1 and j - last_new >= L["rest_days"]:
                    rested = j
                last_leg, armed = j, False
        # a failed breakout (the user's SNDK chart, Mar 18 2026 "FAILED"; PGY Aug 27 -> 28 2026: "breakout didn't hold up it
        # broke down next day"): within 2 sessions of the breakout day the close is back under the broken top (its wicks: the
        # line) and under the breakout day's low (your stop). The level is no retest level any more and the top can break again
        if bo and not b and 1 <= j - bo[0] <= L["fail_days"] and c[j] < bo[1] and c[j] < st.l[bo[0]] and (failed is None or failed[2] != bo[0]):
            failed = (j, bo[1], bo[0])
            used.discard(bo[2])
            rlv, weak_bo = None, None
            if L["off_failed_bo"] and not pick and off_since is None:
                if L["stall"] and c[j] >= a.e21[j]:       # still over the 21 EMA: the warning, off on the close under it
                    if not stall:
                        stall_top = bo[1]
                    stall = stall or (j, bo[0], None)
                else:
                    off_since, off_why = j, "a failed breakout"
        if L["stall"] and off_since is None:
            # a failed breakout's warning also ends on a close back over the top it failed at: the failure is repaired (the
            # user, Dec 26 2026, LFTO: "lfto never even went below 21 ema or 50 ema how it could be end of cycle"; its Nov 27 2026
            # breakout over 25.96 failed Dec 1 at 23.97, Dec 2 closed 26.21 back over it on 5.2x, and the warning stayed to Dec
            # 14, the first close over the breakout day's high 26.88, with no buy alert on Dec 9, 11 and 14). A stalled high's
            # warning (two highs close together: AMD Oct 8 2026) is unchanged
            if stall and (c[j] > st.h[stall[1]] or (stall[2] is None and stall_top is not None and c[j] > stall_top)):
                stall = None                              # a close over the stalled high: the warning is over
            sh = None if stall else stalled_high(a, j)
            if sh:
                stall = (j, sh[0], sh[1])
        rg = range_break(a, j) if (pick or j - i0 > L["range_after_launch"]) else None
        if rg:
            rng_day, rng = j, rg
        if not pick:
            if off_since is None and first0 and j - i0 <= L["hold_days"] and c[j] >= c[i0 - 1]:
                pass
            # a launch that closed UNDER its 50 EMA (a gap up out of a drop: AMD Nov 6 2026 launched at 449.04 with its 50 EMA
            # at 533, closed over it Nov 11; NET Nov 9, ANET Nov 6): no list rule until it has closed over the 50 EMA once,
            # 5 sessions at most (the user, Nov 12 2026: "you gotta give a day or 2 so 21 ema and 50 ema start rising")
            elif off_since is None and under0 and j - i0 <= L["ema_grace_under"] and not (c[i0 + 1:j] > a.e50[i0 + 1:j]).any():
                pass
            elif off_since is None:
                if stall and c[j] < a.e21[j]:
                    off_since, off_why = j, (f"the end of the cycle: it stalled at its highs ({st.h[stall[1]]:.2f} on {st.dates[stall[1]]}, warning "
                                             f"{st.dates[stall[0]]}), then closed under the 21 EMA")
                    stall = None
                elif j >= i0 + L["off50_closes"] and all(c[m] < a.e50[m] for m in range(j - L["off50_closes"] + 1, j + 1)):
                    off_since, off_why = j, f"{L['off50_closes']} closes in a row under the 50 EMA"
                # (not in the 5 sessions after it came back: out of a range the EMAs are flat and only start to turn)
                # rising = today's EMA over yesterday's, and a launch gets 2 sessions before the test starts (the user, Nov 12
                # 2026: "you gotta give a day or 2 so 21 ema and 50 ema start rising,, when i say rising means todays bigger
                # than yesterday"; AMD launched Nov 6 2026, NET Nov 9, ANET Nov 6 and were taken off the next session on the
                # old test, vs 5 sessions before: "net amd anet is new leaders")
                # 2 sessions in a row (the user, Nov 12 2026: "2 close under both emas would take it off!!!!": an EMA is over the
                # day before's exactly when the close is over it, so one such day is one close under both the 21 and the 50 EMA)
                elif L["ema_rising"] and not rising(j) and not rising(j - 1) and j - i0 > L["ema_grace"] and (back_day is None or j - back_day > L["ema_grace"]):
                    off_since, off_why = j, "neither the 21 nor the 50 EMA is rising"
            # the way back: the breakout day closes over the 21 and the 50 EMA, which turns them up that day (INTC Apr 1
            # 2026: out of its falling range, both EMAs still a little under their level of 5 sessions before)
            elif c[j] > a.e50[j] and c[j] > a.e21[j] and (b or flag_go or thru_day == j or rg or r50(j) or a.candidate(j) or reset_start(a, j)):
                rs_ = reset_start(a, j)
                if rs_:
                    reset_day, reset = j, rs_
                back_day, back_from, off_since, off_why, stall = j, off_since, None, None, None
        if st.h[j] > H:
            H, last_new, armed, dry_done = st.h[j], j, True, False
    # the higher level is in play until the pullback's low comes down into the 20-day level's zone (SPOT Oct 28 2026 536.74,
    # ACN Oct 6 2026 192.58); a dip under the higher level that stays over the lower one is its undercut (CAI Aug 18 2026:
    # 20.78 under 21.30, over 20.11; Aug 19 back over it: the user, "18th undercut of retest and 19th is retest and hold day")
    if rlv_hi and rlv is rlv0 and (i == i0 or st.l[i0 + 1:i + 1].min() > max(rlv0[2], rlv0[1] * (1 + _adr(st, i) / 400))):
        rlv = rlv_hi
    hi = st.h[i0:i + 1].max()
    status = "Riding" if c[i] >= a.e21[i] else "Below 21 EMA"
    fl = flag_at(a, i)
    # a flag is a pattern only at the highs, after the leg ran 4+ ADRs (SMCI Jun 2023); a falling line inside the
    # base right after a launch is none (ANF Sep 2026: under the Aug 26 gap day's high the whole time, one structure)
    flag_leg = bool(fl and flag_run(a, fl[0]) and lower_highs(a, fl[0], i) >= L["flag_down_days"])
    if not flag_leg or not L["flag_legs"] or surfing(a, fl[0], i) < L["flag_surf"]:
        fl = None
    flag_bo = flag_day == i
    # tomorrow's base tops (the smaller and the larger base): buy points when above today's close
    tops = [b for b in (base_ok(a, i + 1, sp) for sp in L["base_spans"]) if b and c[i] < b[0]]
    # a top the stock closed decisively over (more than 0.5%) in the last 3 sessions is used up: base_top leaves those 3
    # sessions out (the push into the top), so the day that broke it was forgotten and the old top came back as a fresh
    # "Base top" (the user, Nov 16 2026, AZTA: the Nov 11 launch closed 48.90 over 46.41, Nov 16 alerted "breakout: Base
    # top 46.41, nothing traded above it for 431 sessions, leg 2"). A poke that closed back under, or a close within 0.5%
    # (a breakout with caution, the top stays the trigger), keeps it; so does a FAILED breakout
    # used up = a breakout the engine counted: the launch day itself, or a base breakout of that top, closing more than 0.5%
    # over it; NOT a close over a smaller top inside a bigger base that was no breakout (the user, Nov 16 2026, APPN Oct 9-13
    # 2026: still trying its 20-day high 39.67 under the Aug 31 top 44.06)
    def used_up(b):
        dec = b[0] * (1 + L["caution_pct"] / 100)
        if i - i0 <= 2 and b[1] < i0 and c[i0] > dec:
            return True
        return bool(bo and i - bo[0] <= 2 and bo[2] == b[1] and c[bo[0]] > dec and not (failed and failed[2] == bo[0]))
    tops = [b for b in tops if not used_up(b)]
    if len(tops) == 2 and max(tops)[0] <= min(tops)[0] * (1 + 0.5 * _adr(st, i) / 100):
        tops = [max(tops)]          # two highs within half an ADR are one level, the higher (CAI Oct 2026: 32.77 / 32.89)
    # the buy point = the nearest trigger above today's close: your MSF pattern's pivot, the flag's trendline or
    # the base top (RPD Oct 23 2026 had closed just over its MSF pivot of 14.80; the base top trigger 15.02 is what
    # Oct 26 broke on 3.3x volume)
    cands = []
    nb = min(t for t, k in tops) if tops else None     # the nearest base high over the close
    # a pattern's pivot inside the base (under its high) is no buy point: the breakout is of the base high (ATRC Aug 4-5
    # 2026: its "Tight flag" pivot 39.83 under the Jul 29 base high 41.29, broken Aug 7)
    if code and msf.is_pat(code) and r.pivot == r.pivot and c[i] < r.pivot and (nb is None or r.pivot >= nb * (1 - _adr(st, i) / 400)):
        cands.append((float(r.pivot), msf.NAMES[code], r.cN, r.cDep))        # that's only a recent high (ANF Oct 26 2026)
    # until it breaks, then the base top is next (ARM Apr 13 2026 closed 5.8% over its line). A break within 0.5% over
    # the line (caution, like a base breakout) keeps the line as the next trigger, then the base top (TTAN Oct 30 2026
    # closed 84.26 over 84.00: 84.28 next, then 87.75)
    flag_caution = bool(fl and fl[2] < c[i] <= fl[2] * (1 + L["caution_pct"] / 100))
    if fl and (fl[0] not in used_flags or (flag_day == i and flag_caution)) and c[i] < fl[3] and (c[i] <= fl[2] or flag_caution):
        cands.append((fl[3], ("Bull pennant" if fl[4] == "pennant" else "Bull flag") + " (trendline)", i - fl[0], fl[1]))
    if not dry_done and dry_armed(a, i, H) and pop_level(a, i):
        cands.append((float(pop_level(a, i)), "Pop out of the consolidation (in base)", i - last_new, 100 * (1 - st.l[last_new:i + 1].min() / H)))
    for top, k in tops:
        cands.append((top, "Base top", below_since(a, i + 1, top, k), 100 * (1 - st.l[k:i + 1].min() / top)))
    ib = inner_base(a, i + 1)
    if ib and c[i] < ib[0]:             # the inner base's high (APPN Oct 14 2026 night: 40.98 under its Aug 31 high 44.06)
        cands.append((ib[0], "Inner base (last 20 days)", i + 1 - ib[1], 100 * (1 - st.l[ib[1]:i + 1].min() / ib[0])))
    bp, pat, bdays, bdep = min(cands) if cands else (None, msf.NAMES[code] if code else "", r.cN if code else None, r.cDep if code else None)
    top_date = next((st.dates[k] for t, k in tops if bp is not None and t == bp), None)
    # the base's own length (the user, Nov 4 2026, ACN: Base day 9 but Base length 190): for a base top, the sessions since
    # that top was set (its day = day 1, in step with Base day); bdays (base_days) stays the level's reach, the sessions
    # since anything traded above it (ACN 259.39, Oct 22 2026: last exceeded Feb 2), which the breakout alert text uses
    top_k = next((k for t, k in tops if bp is not None and t == bp), None)
    # a top raised by a try that stayed inside: the base keeps its age (base_first), until the top is a base top of its own
    # (5 sessions and a pullback: counted from its day, as every top)
    first_of = lambda k: base_first(a, i + 1, k)
    cur_len = (i - first_of(top_k) + 1) if top_k is not None else bdays
    # the 52-week high and the correction NOW, at bar i (launch_row's pct_of_52w_high / correction_pct are the launch
    # day's: ACN launched Oct 1 2026 at 212.30 = 73% of its Jan 14 high 291.09); correction = the deepest drop after
    # the 52-week high (ACN: Jan 14 291.09 -> Jun 22 118.15, 59%)
    w52 = max(0, i - 251)
    k52 = w52 + int(np.argmax(st.h[w52:i + 1]))
    klo = k52 + int(np.argmin(st.l[k52:i + 1]))
    # gap out of base (your rule, Nov 1 2026; Zanger / Qullamaggie): the nearest base high over the close, the base top or a
    # pattern's pivot, not a flag line or a pop; an open above it tomorrow is a gap out of the base (radar/alerts.py)
    gb = min((x for x in cands if not x[1].startswith(("Flag", "Bull flag", "Bull pennant", "Pennant", "Pop"))), default=None)
    adr = _adr(st, i)
    # retest held, at the close: within 20 sessions of a breakout, while it hasn't closed an ADR under the level, the
    # low comes back to the level, the bodies' top or the wick top (from 1.5 ADRs under the bodies' top up to the wick
    # top; a low that stays over it never touched: ANF Aug 14 2026, 106.19 over 105.16) and the close holds above the
    # bodies' top and the 21 EMA, on the day that makes the pullback's low: the undercut and reclaim (GMAB Oct 2 2026:
    # Oct 1 touched 34.51 and closed 34.55 under 34.63; Oct 2 down to 33.72, closed 34.75 over the level and the 21 EMA
    # 34.39). ANF Aug 2026: Aug 17 touched 105.16 and closed 105.16 under its 21 EMA 105.36, Aug 18 undercut to 100.43
    # and closed 103.38 under it again, Aug 19-20 no new low: consolidation, no retest. Once per breakout
    # (ANF Oct 23 2026: low 152.73, close 155.82 over 153.41; SPOT Oct 28: low 536.74, close 538.40 over 536.98).
    # It has to be a pullback (RPD Oct 26 2026 opened at its level and ran 20%: the confirmation, no retest). Confluence: the 10, 21 or 50 EMA at the level too (within an ADR of it), the low
    # at it and the close above it (SPOT: the 21 EMA $536.18)
    # the touch zone: from 1.5 ADRs under the bodies' top up to the wick top (at least a quarter ADR over the bodies' top);
    # on a flat-top band (flat_break): from the band top down to L flat_zone_adr ADRs under the band bottom, nothing over the
    # band top (the user, Dec 6 2026: "it has to touch top so adr only for bottom"; PTRN Dec 4 2026, low 20.71 in 20.71-21.00)
    flat_rl = bool(rlv and len(rlv) > 3)
    zlo = lambda ak: rlv[1] * (1 - (L["flat_zone_adr"] if flat_rl else 1.5) * ak / 100)
    zhi = lambda ak: rlv[2] if flat_rl else max(rlv[2], rlv[1] * (1 + ak / 400))

    def touch_on(k):
        """the retest's try on day k: 3+ sessions after the breakout (a dip in the first two is the breakout settling at
        the base high, not a retest: GMAB Sep 24 2026), a real pullback (the low 1.5+ ADRs under the high since the
        breakout: drifting at the base high is consolidating, GMAB Sep 23 - Oct 1), after closing 1.25+ ADRs away from
        the level, the low at the level (undercut and reclaim: GMAB Oct 2, from 35.90 down to 33.72 under 34.63).
        "Away" is measured to the highest WICK since the breakout, not the highest close (the user, Dec 7 2026, LSCC: Dec 3
        broke its 135.61 body top, high 155.74, closed 143.97: "from the base top body to the highest wick"; with closes it
        was never away, 148.63 needed, and the Dec 4 / Dec 7 retests had no alert)"""
        ak = _adr(st, k)
        return bool(rlv and L["retest_first"] <= k - rlv[0] <= L["retest_days"]
                    and zlo(ak) <= st.l[k] <= zhi(ak)
                    # (a down day's own high counts: it came before the low. APPN Oct 16 2026 opened 44.33, up to 45.00, down
                    # to 40.18, closed 41.17: the user, "appn october 16th and 19th")
                    and st.l[k] <= max(st.h[rlv[0]:k].max(), st.h[k] if c[k] < st.o[k] else 0) * (1 - 1.5 * ak / 100)
                    and st.h[rlv[0]:k].max() >= rlv[1] * (1 + 1.25 * ak / 100))     # the wick, not the close (Dec 7 2026)

    def retest_on(k):
        ak = _adr(st, k)
        # held: over the bodies' top and the 21 EMA, and over the 10 EMA unless the low tested the 21 EMA and the close
        # reclaimed it (ARM Mar 30 2026 closed at its low under the 10 EMA, the 21 EMA 2.6% lower: no; Apr 7 down to
        # 137.58 under the 21 EMA 138.84, closed 143.86: the retest + 21 EMA; Mar 31 over the 10 EMA: a retest too)
        ok = touch_on(k) and c[k] > rlv[1] and c[k] > a.e21[k] \
            and (c[k] > a.e10[k] or st.l[k] <= a.e21[k] * (1 + ak / 400))
        conf = [n for n, e in (("10 EMA", a.e10), ("21 EMA", a.e21), ("50 EMA", a.e50))
                if ok and rlv[1] * (1 - ak / 100) <= e[k] <= rlv[2] * (1 + ak / 100) and st.l[k] <= e[k] * (1 + ak / 400) and c[k] > e[k]]
        return ok, conf
    held = bool(rlv and 1 <= i - rlv[0] <= L["retest_days"] and not (c[rlv[0] + 1:i + 1] < rlv[1] * (1 - adr / 100)).any())
    hit = lambda k: bool(retest_on(k)[1]) if L["retest_need_ema"] else retest_on(k)[0]
    first = next((k for k in range(rlv[0] + 1, i + 1) if touch_on(k)), None) if rlv else None     # the first touch
    # the retest's day: the pullback's new low reclaimed (GMAB Oct 2), or testing the level while every close since the
    # first touch held over the 21 EMA (ACN Oct 5-7 2026 at its old base top 195.00-197.63, closes over the 21 EMA
    # 187-188: Oct 7 closed 196.64 back over 195.00, the buy at the close; ANF Aug 17-18 closed under it: no retest)
    rday = lambda k: bool(hit(k) and (st.l[k] <= st.l[rlv[0] + 1:k].min(initial=np.inf)
                                      or (first is not None and first <= k and (c[first:k + 1] > a.e21[first:k + 1]).all())))
    rdays = [k for k in range(rlv[0] + 1, i + 1) if rday(k)] if rlv else []
    done = rdays[0] if rdays else None
    # one per breakout, unless a later one undercuts the earlier's low and reclaims again (CAI 2026: Sep 3 at 23.62, then
    # Sep 10 down to 23.20 under the 23.66 base high and the 21 EMA, closed back over both)
    # ... or the stock closed back under the level in between and reclaims it (the user, Nov 16 2026: "if nov 12th failed nov
    # 13th would be retest"; GMAB Oct 1 2026 closed 34.55 under 34.63, Oct 2 held)
    # every day that touches the zone and closes back over the level is a retest held (the user, Nov 16 2026, SPOT Oct 28 & 29
    # 2026: "anytime it touches that area its called retest/holding"; before: once, or again on a lower low)
    retest = bool(held and rdays and rdays[-1] == i)
    retest_ema = retest_on(i)[1] if retest else []

    # the two 21 EMA entries in the base, once per pullback (none after a retest of the breakout level in it)
    def ema_back(k):
        """the day trades down through the 21 EMA (the low under it and under the open) and closes back over it in the
        upper half of its range, over the 50 EMA, in the base (pulled back 1.25+ ADRs from its high, under it).
        "retest": the closes since the high held over it (a quarter ADR) and the 3 days before were no advance (a
        controlled pullback into it: VEEV Sep 15 2026 gapped down after 3 up days, no; Sep 21 yes; TTAN Oct 29, NTSK Oct 1,
        ARM May 18). "undercut": the 2 days before closed under it, within half an ADR (momentum traders out after 2
        closes under, a shakeout: SMCI Jun 23 & 26 2023, Jun 27 undercut & reclaim, Jun 28 its flag; APPN Sep 8-11 2026
        closed 1.3 ADRs under: a breakdown, no)"""
        ak, top = _adr(st, k), st.h[i0:k].max()
        if not (st.l[k] < a.e21[k] and st.l[k] < st.o[k] and c[k] > a.e21[k] and c[k] > a.e50[k] and c[k] < top
                and c[k] - st.l[k] >= 0.5 * (st.h[k] - st.l[k]) and st.l[last_new:k + 1].min() <= top * (1 - 1.25 * ak / 100)):
            return None
        if all(a.e21[m] * (1 - ak / 200) <= c[m] < a.e21[m] for m in range(k - L["undercut21_closes"], k)):
            return "undercut"
        if (c[last_new:k] >= a.e21[last_new:k] * (1 - ak / 400)).all() and not all(c[m] > c[m - 1] for m in (k - 3, k - 2, k - 1)):
            return "retest"
        return None
    reclaim = ema_back(i) if i - last_new >= 4 and not any(k > last_new for k in rdays) and not any(ema_back(k) for k in range(last_new + 4, i)) else None
    # the breakout undercut & reclaim (the user's name; CAI Oct 9 2026): after a breakout, 2+ closes back under its level (the broken base's top,
    # its bodies: Oct 6 closed 27.45 under 28.01), the closes since holding over the 50 EMA (Oct 7-8, tight), then the close
    # back over the level (Oct 9, 29.70): an entry, within 5 sessions of the first close under it, once per breakout. One
    # close under and back is a retest held (GMAB Oct 2, ACN Oct 7 2026). Only after the stock first closed 1.25+ ADRs over
    # the level (not AEHR Feb 20 2026: its Feb 11 breakout fell right back)
    def under_since(k_):
        if not rlv or k_ <= rlv[0] or c[k_] >= rlv[1]:
            return None
        m = k_
        while m - 1 > rlv[0] and c[m - 1] < rlv[1]:
            m -= 1
        return m

    def bo_reclaim(k_):
        m = under_since(k_ - 1)
        return bool(m is not None and 2 <= k_ - m <= 5 and c[k_] > rlv[1] and all(c[x] > a.e50[x] for x in range(m, k_ + 1))
                    and c[rlv[0] + 1:m].max(initial=0) >= rlv[1] * (1 + 1.25 * _adr(st, m) / 100))   # it advanced first
    reclaim_bo = bool(rlv and bo_reclaim(i) and not any(bo_reclaim(x) for x in range(rlv[0] + 2, i)))

    # ... and after ONE close under the level, when the day back over it stays in the retest zone (its low) without the dip a
    # retest needs (the user, Nov 16 2026, CAI Aug 18-19 2026: closed 20.97 under 21.30, then opened 21.92 = its low, closed
    # 22.76: "maybe we call this breakout undercut reclaim, as we do for 21 ema undercuts: that day it started in the zone").
    # A day that already reads as a retest held keeps that name (GMAB Oct 2, ACN Oct 7 2026)
    def bo_reclaim1(k_):
        m = under_since(k_ - 1)
        ak = _adr(st, k_)
        return bool(m is not None and k_ - m == 1 and c[k_] > rlv[1] and c[k_] > a.e50[k_] and c[m] > a.e50[m] and c[k_] > a.e21[k_]
                    and zlo(ak) <= st.l[k_] <= zhi(ak)
                    and c[rlv[0]:m].max(initial=0) >= rlv[1] * (1 + 1.25 * ak / 100))
    reclaim1 = bool(rlv and not reclaim_bo and not retest and bo_reclaim1(i))
    m_bo = under_since(i - 1) if reclaim_bo else None
    m_now = under_since(i)
    # tomorrow's: under the level now (within 5 sessions), holding over the 50 EMA, no reclaim of this breakout yet
    # (tomorrow's reclaim needs 2+ closes under by then: today at least the 2nd; the stock advanced first; within 5 sessions)
    reclaim_level = rlv[1] if (m_now is not None and 1 <= i - m_now <= 4 and all(c[x] > a.e50[x] for x in range(m_now, i + 1))
                               and c[rlv[0] + 1:m_now].max(initial=0) >= rlv[1] * (1 + 1.25 * _adr(st, m_now) / 100)
                               and not any(bo_reclaim(x) for x in range(rlv[0] + 2, i + 1))) else None
    if rlv and reclaim_level is None and m_now == i and c[i] > a.e50[i] and c[rlv[0]:i].max(initial=0) >= rlv[1] * (1 + 1.25 * adr / 100):
        reclaim_level = rlv[1]        # the 1st close under today: tomorrow back over it is the one-close reclaim (CAI Aug 18 2026)
    # the 50 EMA undercut & reclaim (an entry, like the 21 EMA one): the 2 closes before under the 50 EMA (no depth limit,
    # your OK Nov 1 2026), today the low under it and under the open, the close back over it in the upper half of the day,
    # in the base (AEHR Mar 31 2026: Mar 27 & 30 under 33.79 / 33.64, down to 33.00, closed 37.08 over 33.78)
    # only in a rising stock (the user, Nov 10 2026: IPGP Jun 12, EGO Jul 22, MTSI Sep 24 2026, their 50 EMA flat or falling:
    # "this has to be a rising stock and EMAs"; AEHR Mar 31 2026: rising)
    reclaim50 = r50(i)

    def hl2_on(k, t, e=None):
        """the 2nd higher low in the base on day k (the base's high on day t): the 1st low came 2.5+ ADRs under the high, down
        to the 50 EMA (within an ADR of it) and every close since held over the 50 EMA; the stock bounced 1.25+ ADRs; 5+
        sessions later today's low is at or over the 1st low, tests the 50 EMA (down to a quarter ADR over it) and the close
        is back over the 50 EMA in the upper half of the day, the 50 EMA rising. APPN 2026: the high 44.06 Aug 31, the 1st
        low 33.28 Sep 10 (the 50 EMA 32.93), the 2nd low 33.35 Sep 28, closed 35.02 over the 50 EMA 34.54. Returns the 1st
        low's day or None. e = the EMA the two lows hold: the 50 EMA, or the 21 EMA (the user, Nov 13 2026: "2nd higher low
        could be on 21 emas as well not necessarily would be 50 ema")"""
        e = a.e50 if e is None else e
        if not L["hl2"] or k - t < L["hl2_gap"] + 3:
            return None
        ak = _adr(st, k)
        k1 = t + 1 + int(np.argmin(st.l[t + 1:k]))
        l1 = st.l[k1]
        if (k - k1 < L["hl2_gap"] or l1 > st.h[t] * (1 - L["hl2_drop"] * ak / 100) or l1 > e[k1] * (1 + ak / 100)
                or (c[k1:k] <= e[k1:k]).any() or st.h[k1 + 1:k].max() < l1 * (1 + L["hl2_bounce"] * ak / 100)):
            return None
        if not (l1 <= st.l[k] <= e[k] * (1 + ak / 400) and c[k] > e[k] and c[k] - st.l[k] >= 0.5 * (st.h[k] - st.l[k])
                and c[k] < st.h[t] and e[k] > e[k - 5]):
            return None
        return k1
    hl2_k1, hl2_ema = None, "50 EMA"
    for e_, nm_ in ((a.e50, "50 EMA"), (a.e21, "21 EMA")):
        if hl2_k1 is None and i - last_new >= 8:
            hl2_k1, hl2_ema = hl2_on(i, last_new, e_), nm_
            if hl2_k1 is not None and any(hl2_on(x, last_new, e_) is not None for x in range(hl2_k1 + L["hl2_gap"], i)):
                hl2_k1 = None                                   # once per base: the first day it holds
    # tomorrow's 21 EMA setup (radar/alerts.py: the heads-up when it trades down to the 21 EMA, the alert from 3:45 PM
    # when it holds back over it): "undercut" after 2 closes under it (today and yesterday, within half an ADR), "retest"
    # while the closes held over it after a pullback that was no advance
    ema21_watch = None
    if i - last_new >= 3 and not any(k > last_new for k in rdays) and not any(ema_back(k) for k in range(last_new + 4, i + 1)) \
            and c[i] < st.h[i0:i + 1].max() and c[i] > a.e50[i]:
        if all(a.e21[m] * (1 - adr / 200) <= c[m] < a.e21[m] for m in range(i - L["undercut21_closes"] + 1, i + 1)):
            ema21_watch = "undercut"
        elif (c[last_new:i + 1] >= a.e21[last_new:i + 1] * (1 - adr / 400)).all() and not all(c[m] > c[m - 1] for m in (i - 2, i - 1, i)) \
                and c[i] <= a.e21[i] * (1 + 1.5 * adr / 100):
            ema21_watch = "retest"
    # tomorrow's zone, for the heads-up during the day (the buy alert itself waits for the close): until a retest held
    zone = [fnum(zlo(adr)), fnum(zhi(adr))] \
        if rlv and (held or i == rlv[0]) and L["retest_first"] - 1 <= i - rlv[0] < L["retest_days"] else None
    # the push out of the 10 / 21 EMA with a gap, within 5 sessions of the retest's first touch, held or not: the day
    # before still at the EMAs (closing within an ADR of the 10 EMA, over the 50 EMA), it opens over that day's candle
    # (its open and close) and closes over the trigger, the highest of that candle, the 10 and 21 EMA and the breakout
    # level (the wick top: both reclaimed), on 1x+ volume. Once per breakout. ANF Aug 21 2026 after touching 105.16 on
    # Aug 17 (trigger 107.04, its 10 EMA); ACN Oct 8 after Oct 6 (trigger 197.63, the old base top, 1.7x volume);
    # GMAB Oct 5 after Oct 2
    push_lv = lambda k: max(st.o[k], c[k], a.e10[k], a.e21[k], rlv[2])

    def under_flag(k, tomorrow=False):
        f_ = flag_at(a, k)
        if not (f_ and flag_run(a, f_[0]) and lower_highs(a, f_[0], k - 1) >= L["flag_down_days"] and surfing(a, f_[0], k - 1) >= L["flag_surf"]):
            return False
        return f_[3] > push_lv(k) if tomorrow else c[k] <= f_[2]
    push_armed = lambda k: bool(held and first is not None and first <= k <= first + 5 and abs(c[k] / a.e10[k] - 1) * 100 <= _adr(st, k)
                                and c[k] > a.e50[k])
    push_day = next((j for j in range(first + 1, min(i, first + 6) + 1) if push_armed(j - 1) and not under_flag(j) and st.o[j] > max(st.o[j - 1], c[j - 1])
                     and c[j] > push_lv(j - 1)), None) if first is not None else None     # whatever the volume (CAI Oct 9 2026, 0.98x)
    push_level = push_lv(i) if push_armed(i) and push_day is None and not under_flag(i, True) else None     # what tomorrow's open has to clear
    # tight under the buy point (a level: a base top or a pattern's pivot, not a falling flag line): closes within an
    # ADR under it, 2+ tight days in a row: tight bodies (half an ADR or less) close to the base high, whatever the
    # wicks (ANF Oct 15-16 2026: 2.1% and 1.3% under its 155.22 base top, bodies 0.00 and 0.05 ADR; broke out Oct 19),
    # the day's move under half an ADR
    # TEST (the user, Dec 2 2026, GMAB): "tight" is measured against the base's HIGHEST CLOSE, whichever day made it
    # (the base top day or a right-side day), not the wick high: GMAB's Oct 28 wick 59.97 vs closes 57.29 ... 57.89.
    # The days start after the advance ends: a day with a higher high, higher low and higher close is advancing, not
    # tight ("it advanced until nov 27th, then 2 days tightening": Nov 30 57.89, Dec 1 57.21)
    tight = 0
    tlv = nb or (bp if bp and pat in tuple(msf.NAMES[k] for k in range(1, 13) if msf.is_pat(k)) else None)
    tk_nb = next((k for t_, k in tops if nb is not None and t_ == nb), None)
    hc = float(c[tk_nb:i + 1].max()) if tk_nb is not None else None     # the base's highest close
    if tlv:                          # under the base high (ATRC Aug 4-5 2026: 5% under 41.29, no tight days)
        ref = hc if hc is not None else tlv
        for k in range(i, max(i0, i - 10), -1):
            if not ((ref * (1 - L["tight_near"] * _adr(st, k) / 100) <= c[k] <= ref if hc is not None
                     else tlv * (1 - L["tight_near"] * _adr(st, k) / 100) <= c[k] < tlv) and abs(a.chg[k]) <= _adr(st, k) / 2
                    # still advancing: a higher high, low and close right after another such day (GMAB Nov 25 -> 27 2026);
                    # one such day after a flat one stays tight (RPD Oct 21 2026, SMCI Jul 27 2023, ARM Apr 16 2026: agreed)
                    and not all(st.h[m] > st.h[m - 1] and st.l[m] > st.l[m - 1] and c[m] > c[m - 1] for m in (k - 1, k))
                    and abs(c[k] - st.o[k]) <= L["tight_body"] * _adr(st, k) / 100 * c[k - 1]
                    # stacked, not stepping: all the days' opens and closes within half an ADR (ANF Oct 15-16 2026:
                    # 0.24 ADR, ACN Oct 5-7 0.44, SG Oct 5-7 0.46; GMAB Sep 17-21 0.96 and Oct 20-22 1.02: no tight days)
                    and max(c[k:i + 1].max(), st.o[k:i + 1].max()) - min(c[k:i + 1].min(), st.o[k:i + 1].min()) <= _adr(st, i) / 200 * c[i]):
                break
            tight += 1
    # advancing is not tight: every one of those days a higher high, higher low and higher close than the day before
    # (GMAB Oct 20-22 2026, a staircase into $40.17; ANF Oct 16 made a lower high, so Oct 15-16 was tight)
    # and not drifting down: the last close at most 0.1 ADR under the first (VEEV Aug 20-25 2026, a falling wedge)
    # TEST (the user, Dec 2 2026: "cai too far from highest closing for base based on its own adr almost 1adr away";
    # "rpd october 6 choppy plus base high way above"): the evening's close within half an ADR of the base's highest close
    # (GMAB Dec 1 57.21 vs 57.89: 0.34 ADR; CAI Oct 20 2026 31.11 vs 32.27: 0.54 ADR, RPD Oct 6 12.27 vs 12.85: 0.63 ADR: no)
    if tight >= 2 and hc is not None and 100 * (1 - c[i] / hc) > L["tight_close_last"] * _adr(st, i):
        tight = 0
    # TEST: from 3 tight days (VEEV Aug 20-25 2026 was a 4-day drift); 2 days, the 2nd closing lower, is still tight (GMAB Dec 1)
    if tight >= (3 if hc is not None else 2) and 100 * (c[i] / c[i - tight + 1] - 1) < -0.1 * _adr(st, i):
        tight = 0
    if tight >= 2 and all(st.h[k] > st.h[k - 1] and st.l[k] > st.l[k - 1] and c[k] > c[k - 1] for k in range(i - tight + 1, i + 1)):
        tight = 0
    # nor after 4 higher closes in a row into today: the stock is advancing into its high, not resting under it (the user,
    # Nov 10 2026: PGY Aug 26 2026, closes 20.24 -> 21.68 -> 21.82 -> 22.26 -> 22.41 under its 23.22 top, read "tight")
    if tight >= 2 and i >= L["tight_adv_closes"] and all(c[k] > c[k - 1] for k in range(i - L["tight_adv_closes"] + 1, i + 1)):
        tight = 0
    # the base under the buy point, for the heads-up: since the stock first came within a quarter ADR of that high in
    # this leg (ANF: the Aug 26 gap day's 154.58, with the 155.22 of Sep 9 as the top: 35 sessions), how deep it went,
    # and your MSF engine's pattern for it if it sees one
    bfrom = blen = bdeep = bdeep_adr = None
    if bp:
        near = [m for m in range(last_leg, i + 1) if st.h[m] >= bp * (1 - _adr(st, m) / 400)]
        if near:
            m0 = near[0]
            blen, bfrom = i - m0, st.dates[m0 + 1] if m0 + 1 <= i else st.dates[i]
            bdeep = 100 * (1 - st.l[min(m0 + 1, i):i + 1].min() / bp)       # from the day after (not the gap day's own low)
            bdeep_adr = bdeep / _adr(st, i)
    if blen is not None and blen < L["leg_pause"]:
        tight = 0
    # a base has at least 5 bars after its high (the user, Nov 10 2026: AVNT Aug 14 2026, 3 bars after its Aug 11 high 46.64)
    tk = next((k for t_, k in tops if nb is not None and t_ == nb), None)
    if tight and tk is not None and i - tk < L["tight_base_bars"]:
        tight = 0                    # under a high set a few sessions ago there is no base yet (GMAB Sep 21 2026: 1 session)
    # TEST (the user, Dec 2 2026): 2+ tight days -> the buy point is the tight days' high; once that breaks, the base
    # high is the next buy point (GMAB Dec 1: tight high 58.04, then 59.97)
    tight_hi = float(st.h[i - tight + 1:i + 1].max()) if tight >= 2 else None
    tight_base = bp
    if tight_hi is not None and bp is not None and hc is not None and tight_hi < bp and pat == "Base top":
        bp, pat = tight_hi, f"Tight days' high ({tight} days)"
    msf_pat = msf.NAMES[code] if code and msf.is_pat(code) else None
    # no entry on a close under the 200 SMA (the user, Nov 10 2026: REAL Jul 2 2026 closed 11.58 under its 200 SMA 12.03 and
    # read "retest held": "we don't consider anything below the 200 SMA"); a laggard launch starts under it and is exempt.
    # A 2nd close under it takes the stock off the list (under200)
    u200 = bool(L["no_entry_under200"] and i > i0 and not np.isnan(st.sma200[i]) and c[i] < st.sma200[i] and c[i0] > a.s200[i0])
    if u200:
        retest, retest_ema, reclaim, reclaim_bo, reclaim50, tight = False, [], None, False, False, 0
        flag_bo = False
        dry_day = None if dry_day == i else dry_day
        push_day = None if push_day == i else push_day
    # off the list (2 closes under the 50 EMA, or neither EMA rising): no entries until it breaks out again
    off_now = off_since is not None
    if off_now or u200:
        hl2_k1 = None
    if off_now:
        retest, retest_ema, reclaim, reclaim_bo, reclaim50, tight = False, [], None, False, False, 0
        flag_bo = False
        dry_day = None if dry_day == i else dry_day
        push_day = None if push_day == i else push_day
    range_bo = bool(rng_day == i and not off_now)
    # a pop back over the 21 EMA (the user, Nov 11 2026, MRVL: "sept 16th pop above 21 ema.. while emas aligning upwards again..
    # sept 4th as well"; a short swing entry): the day before closed under the 21 EMA, today closes over it and over the 50
    # EMA, on a 2%+ gap that opened over the 21 EMA (Sep 16 2026: a 2.3% gap, opened 226.73 over 224.05, closed 229.71) or a
    # day up 1 ADR+ in its top half (Sep 4 2026: +7.0%, closed 223.55 at its high over the 10 / 21 / 50 EMA)
    pop21 = bool(L["pop21"] and i > i0 and not off_now and not u200 and c[i - 1] < a.e21[i - 1] and c[i] > a.e21[i] and c[i] > a.e50[i]
                 and ((a.gap[i] >= L["pop21_gap"] and st.o[i] > a.e21[i]) or (a.chg[i] >= _adr(st, i) and a.clpos[i] >= 0.5)))
    # the stock's stage after the close, the first that applies
    rest = 0
    while i - rest > i0 and resting(a, i - rest):
        rest += 1
    since = None
    bday = None                       # the base's day as the status counts it, from the day of its high
    if i == i0 and not pick:
        cb = {120: "6-month", 63: "3-month", 21: "1-month"}.get(a.cleared(i))
        if a.cleared(i) == 120:        # a base over 6 months is named by its length (SHOP Jan 5 2017: 19 months)
            bm, whole = base_months(a, i)
            cb = (f"{bm}-month" if bm >= 7 else cb) if not whole else None
            if whole:
                stage_long = f", a new high: cleared everything in the data ({bm} months)"
        stage = "Launch day" + (f", cleared its {cb} base" if cb else "") + (stage_long if a.cleared(i) == 120 and cb is None else "")
        if a.first_day(i) and not a.regular(i):
            stage += (f" · the first day of the move: back over the 21 & 50 EMA ({a.e21[i]:.2f} / {a.e50[i]:.2f}), {a.chg[i]:+.1f}% on {a.rv[i]:.1f}x"
                      + (f", {100 * (1 - c[i] / a.s200[i]):.0f}% under the 200 SMA {a.s200[i]:.2f}" if c[i] <= a.s200[i] else ""))
        if a.climax(i):
            stage += (f" · CLIMAX RISK: a {a.gap[i]:.0f}% gap with the stock {a.ext200_prev[i]:.0f}% over its 200 SMA the day before, "
                      f"closed in the lower half of the day")
        if att:
            # a launch-size day that closed under a higher high: an attempt, the launch is the close over it
            stage = (f"Launch attempt: a launch-size day ({a.chg[i]:+.1f}% on {a.rv[i]:.1f}x), closed {c[i]:.2f}, {100 * (1 - c[i] / att[0]):.1f}% under "
                     f"its {att[1]}-month high {att[0]:.2f} ({st.dates[att[2]]}): the launch is a close over it")
    elif bo and bo[0] == i and inner_day == i:
        ov = (c[i] / bo[1] - 1) * 100 / _adr(st, i)
        stage = f"Breakout of the inner base (leg {leg}), the last 20 days' high {bo[1]:.2f}, closed {ov:.1f} ADR over it" \
            + (f", on light volume ({a.rv[i]:.2f}x)" if a.rv[i] < 1 else "")
    elif bo and bo[0] == i:
        # how far it closed over the top, in % and in its ADR; within 0.5% a breakout with caution, the next leg only
        # when it follows through (ATRC Aug 7 2026 0.24%, leg 2 from Aug 11; ARM Apr 17 0.02%, leg 2 from Apr 20)
        ov = (c[i] / bo[1] - 1) * 100 / _adr(st, i)
        pc = 100 * (c[i] / bo[1] - 1)
        rm = reach(a, i, bo[1])
        # a top nothing traded over for 7+ months is named by that length (bases over 6 months)
        hi_txt = f"the base high {bo[1]:.2f}" + (f" ({months_txt(a, i, bo[1], bo[2]) if rm == 6 else f'a {rm}-month high'})" if rm else "")
        stage = (f"Base breakout (leg {leg}), closed {pc:.1f}% ({ov:.1f} ADR) over {hi_txt}" if pc > L["caution_pct"] else
                 f"Base breakout attempt ({f'leg {leg + 1} if it follows through' if leg == 0 or i - last_leg >= L['leg_pause'] else f'leg {leg}'}): "
                 f"closed {pc:.2f}% over {hi_txt}, within {L['caution_pct']}%: not decisive") \
            + (f", on light volume ({a.rv[i]:.2f}x)" if a.rv[i] < 1 else "")
        kb, dbl = bo[2], False
        if i - kb >= 6 and kb not in used_flags:
            # the double breakout: squeezing under a falling line from the base top (the line through its highs, no close
            # over it yet; a flag breakout from that top broke it already: ARM Apr 13 2026, so Apr 17 is no double) with
            # higher lows, the line and the top broken the same day. The days before stayed under the top (GMAB Oct 22
            # 2026 was already at its 40.17 top, the right side of a U: no squeeze). ARM May 20 2026 (from its May 6 high
            # 239.50), ATRC Aug 7 (Jul 29 41.29), CAI Oct 27 (Sep 23 32.89), VEEV Oct 9 (Oct 1 291.40)
            sl = max((st.h[k] - st.h[kb]) / (k - kb) for k in range(kb + 1, i))
            mid = kb + (i - kb) // 2
            if sl < 0 and all(c[k] <= st.h[kb] + sl * (k - kb) for k in range(kb + 1, i)) \
                    and st.h[i - 3:i].max() <= st.h[kb] * (1 - 0.1 * _adr(st, i) / 100) and st.l[mid:i].min() > st.l[kb + 1:mid].min():
                dbl = True
                stage += (f" · double breakout: also out of the falling line from its {st.dates[kb]} high {st.h[kb]:.2f}, squeezing with higher lows"
                          + (f", gapped up {100 * (st.o[i] / c[i - 1] - 1):.1f}%" if st.o[i] > c[i - 1] else ""))
        # the main base's high right above (VEEV Oct 9 2026: a double breakout, out of its 1-month base 291.40 and the
        # falling line from Oct 1; it traded through its 6-month high 296.24 of Aug 27 to 297.45 but closed 296.13 under
        # it: not out of the main base yet, a close over it would have made it a triple breakout)
        mt, mk = base_top(a, i, 120)
        if mt and mt > bo[1] * 1.001 and mt * (1 - 0.5 * _adr(st, i) / 100) <= c[i] <= mt * (1 + L["caution_pct"] / 100):
            mn = f"the {reach(a, i, mt) or 6}-month high {mt:.2f} ({st.dates[i - mk]})"
            if c[i] <= mt:
                stage += (f"; {mn} right above: traded to {st.h[i]:.2f} but closed {c[i]:.2f} under it, not out of it yet ("
                          + ("a close over it makes it a triple breakout)" if dbl else "a close over it is the main base's breakout)")
                          if st.h[i] > mt else f"; {mn} right above: closed {c[i]:.2f} under it, not out of it yet")
            else:
                stage += (f"; {'a triple breakout: ' if dbl else ''}also over {mn}, closed {100 * (c[i] / mt - 1):.2f}% over it, "
                          f"within {L['caution_pct']}%: caution")
        tr, up = top_tries(a, i - 1, bo[1], max(i0, i - 60))
        if len(tr) == 2 and up:
            stage += f" · the 3rd try of the top: an ascending triangle (tried {st.dates[tr[0]]} and {st.dates[tr[1]]}, the 2nd pullback shallower)"
    elif thru_day == i:
        stage = f"Breakout follow-through (leg {leg}): opened over the day before's close" \
            + (f" and held over {bo[1]:.2f} all day" if st.l[i] > bo[1] else "") \
            + f", closed {100 * (c[i] / bo[1] - 1):.1f}% ({(c[i] / bo[1] - 1) * 100 / _adr(st, i):.1f} ADR) over {bo[1]:.2f}"
    elif flag_bo:
        fname = "Bull pennant" if fshape == "pennant" else "Bull flag"
        stage = (f"{fname} breakout: closed over its falling line {fline:.2f} and the 10 & 21 EMA, an entry in the base (leg {leg})"
                 if c[i] > fline * (1 + L["caution_pct"] / 100) else
                 f"{fname} breakout attempt: closed {100 * (c[i] / fline - 1):.2f}% over its falling line {fline:.2f}, within "
                 f"{L['caution_pct']}%, and over the 10 & 21 EMA, an entry in the base (leg {leg}): the line is the next trigger again") \
            + (f", the volume dried up the 2 days before ({a.rv[i - 2]:.2f}x, {a.rv[i - 1]:.2f}x)" if max(a.rv[i - 2], a.rv[i - 1]) < 1 else "") \
            + ((" · closed under the 50 EMA during the flag (" + ", ".join(st.dates[k] for k in u50) + "): you judge the grade")
               if (u50 := [k for k in range(ftop + 1, i) if c[k] < a.e50[k]]) else "")
    elif dry_day == i:
        stage = "Pop out of the consolidation (entry in base)"
    elif reclaim_bo:
        stage = (f"Breakout undercut & reclaim (entry): {i - m_bo} closes under the breakout level {rlv[1]:.2f} since {st.dates[m_bo]}, "
                 f"holding over the 50 EMA, closed {c[i]:.2f} back over it")
    elif push_day == i:
        stage = f"Push out of the 21 EMA with a gap, after the retest of {rlv[1]:.2f}" + (f"-{rlv[2]:.2f}" if rlv[2] > rlv[1] * 1.001 else "") \
            + (f", on light volume ({a.rv[i]:.2f}x)" if a.rv[i] < 1 else "")
    elif retest:
        lv_txt = f"{rlv[1]:.2f}" if rlv[2] <= rlv[1] * 1.001 else f"{rlv[1]:.2f}-{rlv[2]:.2f} " + ("(flat-top band)" if flat_rl else "(bodies-wicks)")
        stage = f"Retest of the breakout level {lv_txt} held" + (" + confluence: " + " & ".join(retest_ema) if retest_ema else "")
    elif hl2_k1 is not None:
        stage = (f"2nd higher low in the base (entry, strong): the 1st low {st.l[hl2_k1]:.2f} ({st.dates[hl2_k1]}) held the {hl2_ema}, "
                 f"today's low {st.l[i]:.2f} is higher and tested the {hl2_ema} {(a.e50 if hl2_ema == '50 EMA' else a.e21)[i]:.2f}, closed {c[i]:.2f} back over it")
    elif reclaim50:
        n50 = next((m for m in range(1, 30) if not c[i - m] < a.e50[i - m]), 30) - 1
        stage = (f"50 EMA undercut & reclaim (entry): {n50} close{'s' if n50 > 1 else ''} under the 50 EMA ({', '.join(st.dates[i - m] for m in range(min(n50, 3), 0, -1))}), today down to "
                 f"{st.l[i]:.2f}, closed {c[i]:.2f} back over {a.e50[i]:.2f} in the upper half of the day")
    elif reclaim:
        stage = (f"21 EMA retest in the base (entry): dipped to {st.l[i]:.2f} under the 21 EMA {a.e21[i]:.2f}, closed {c[i]:.2f} back over it"
                 if reclaim == "retest" else
                 f"21 EMA undercut & reclaim (entry, strong): {(n21 := next((m for m in range(1, 30) if not c[i - m] < a.e21[i - m]), 30) - 1)} close{'s' if n21 > 1 else ''} under the 21 EMA, today down to {st.l[i]:.2f}, closed {c[i]:.2f} back over {a.e21[i]:.2f}")
    elif range_bo:
        stage = (f"Breakout of the falling range: closed {c[i]:.2f} over the line {rng[1]:.2f} from its {st.dates[rng[0]]} high {st.h[rng[0]]:.2f} "
                 f"({i - rng[0]} sessions of lower highs) and over the 21 & 50 EMA, on {a.rv[i]:.1f}x volume (leg {leg})")
    elif pop21:
        stage = (f"21 EMA undercut & reclaim on a strong day (a short swing entry): closed {c[i]:.2f} back over the 21 EMA {a.e21[i]:.2f} and over the 50 EMA "
                 f"{a.e50[i]:.2f}, " + (f"a {a.gap[i]:.1f}% gap that opened over it" if a.gap[i] >= L["pop21_gap"] and st.o[i] > a.e21[i]
                                        else f"{a.chg[i]:+.1f}% ({a.chg[i] / _adr(st, i):.1f} ADR)")
                 + (", the 10 > 21 > 50 EMA in order" if a.e10[i] > a.e21[i] > a.e50[i] else ""))
    elif tight >= 2:
        stage = (f"Tight at the base top: {tight} days stacked near its highest close {hc:.2f}, "
                 + (f"buy over the tight high {tight_hi:.2f}, then the base high {tlv:.2f}" if pat.startswith("Tight days")
                    else f"buy over {bp:.2f} ({pat})" if bp else f"buy over the base high {tlv:.2f}")
                 if hc is not None and tight_hi is not None else f"Tight under {tlv:.2f}, the base high ({tight} days)") + (
            f" · base {blen} sessions, {bdeep:.0f}% deep ({bdeep_adr:.1f} ADRs)" + (f", {msf_pat}" if msf_pat else "") if blen else "")
    elif rest >= 3:
        since = st.dates[i - rest + 1]
        stage = f"Consolidation, surfing the 10 & 21 EMA on dry volume ({rest} days)" + (f", {100 * (1 - c[i] / H):.0f}% under the top {H:.2f}" if c[i] < H * 0.99 else "")
    elif u200:
        stage = f"Closed under the 200 SMA {st.sma200[i]:.2f}: no entry (off the list at a 2nd close under it)"
    elif c[i] < a.e21[i]:
        stage = "Below the 21 EMA"
    elif tops:
        # a base formed under a new high: it starts the day of that high (ACN: its Oct 22 2026 high 259.39, pulled back),
        # whatever buy point is nearer (ATRC Oct 5 2026: the flag line 58.66 under its Sep 24 top 61.70)
        tb, kt = min(tops)
        bday = i - first_of(kt) + 1                       # a top raised by a try that stayed inside: the base keeps its age
        stage = f"In the base, day {bday}, {100 * (1 - c[i] / tb):.0f}% under the top {tb:.2f} (set {st.dates[kt]})"
    elif c[i] > lvl and c[i] >= H * (1 - 1.25 * adr / 100):     # closing above what the leg broke out of (ANF: never over
        stage = f"Running (leg {leg}), {100 * (c[i] / lvl - 1):.0f}% over {lvl:.2f}"   # the Aug 26 high until Oct 19)
    else:
        bday = i - last_new + 1
        stage = f"In the base, day {bday}, {100 * (1 - c[i] / H):.0f}% under the top {H:.2f}"   # from the day of that high
    tries_txt, ntries = None, 0
    if tops and not (bo and bo[0] == i):
        tb, kt = min(tops)
        tr, up = top_tries(a, i, tb, max(i0, i - 60))
        if len(tr) >= 2 and up:
            ntries = len(tr)
            nth = {2: "3rd", 3: "4th"}.get(len(tr), f"{len(tr) + 1}th")
            tries_txt = (f"{len(tr)} tries of the top {tb:.2f} ({', '.join([st.dates[kt]] + [st.dates[k] for k in tr[1:]])}), the last pullback shallower: "
                         f"an ascending triangle, the {nth} try usually breaks out")
            if stage.startswith(("In the base", "Tight", "Consolidation")):
                stage += " · " + tries_txt
        else:
            # the try day's own read, of the main base's top only (the user: RPD Oct 8 2026 tried its 13.25 1-month top right
            # under the 13.87 main base, resistance: no 3rd try; CAI Oct 21 the 3rd try of its 32.89 main top)
            tm, km = max(tops)
            trm, _ = top_tries(a, i, tm, max(i0, i - 60)) if (tm, km) != (tb, kt) else (tr, up)
            if len(trm) >= 3 and trm[-1] == i and stage.startswith(("In the base", "Tight", "Consolidation")):
                ntries = len(trm)
                nth = {3: "3rd", 4: "4th"}.get(len(trm), f"{len(trm)}th")
                tries_txt = f"the {nth} try of the top {tm:.2f} today (tried {', '.join([st.dates[km]] + [st.dates[k] for k in trm[1:-1]])}): a heads-up"
                stage += " · " + tries_txt
            elif (tm, km) != (tb, kt) and len(tr) >= 3 and tr[-1] == i and stage.startswith(("In the base", "Tight", "Consolidation")):
                # a smaller base's top tried under the main base (the user: RPD Oct 8 2026, the 3rd try of its 13.25 1-month
                # top, the 13.87 main base right above it)
                ntries = len(tr)
                nth = {3: "3rd", 4: "4th"}.get(len(tr), f"{len(tr)}th")
                rm_ = reach(a, i, tb)
                # the main base's top: the highest level between the bigger base's top and this one, its latest touch (RPD:
                # 13.90 Aug 14 / 13.87 Aug 27, a double top: Aug 27; the bigger base's 14.80 of Aug 11)
                hl_ = st.h[km + 1:kt].max() if kt - km > 1 else 0
                kmid = next((k for k in range(kt - 1, km, -1) if st.h[k] >= hl_ * (1 - 0.15 * _adr(st, k) / 100) and st.h[k] >= st.h[k - 1]
                             and st.h[k] >= st.h[k + 1]), None) if hl_ > tb else None
                above = (f"the main base's top {st.h[kmid]:.2f} ({st.dates[kmid]}) and the bigger base's {tm:.2f} ({st.dates[km]}) above"
                         if kmid is not None and tb < st.h[kmid] < tm else f"the main base's top {tm:.2f} ({st.dates[km]}) above")
                tries_txt = (f"the {nth} try of its {str(rm_) + '-month' if rm_ else 'smaller'} base's top {tb:.2f} today (tried "
                             f"{', '.join([st.dates[kt]] + [st.dates[k] for k in tr[1:-1]])}), {above}: a heads-up")
                stage += " · " + tries_txt
    # a flat-top base (the user, Dec 2 2026, SIBN: "flat-top base after a gap up, which is an ascending-triangle-shaped
    # consolidation"; "its ascending triangle as well as flat top"): the top a ceiling it keeps coming back to (flat_touches_near:
    # 3+ touches) with higher lows under it, the buy over the top. "after a gap up" when the top came within 3 sessions of
    # a big up day (2+ ADRs on 1.5x+ volume: SIBN Nov 3 2026 +17.6% on 5x, the top 25.92 on Nov 4). A read in the status
    # only: the buy point stays the base top
    if tries_txt is None and tops and stage.startswith("In the base"):
        tb, kt = min(tops)
        ft = flat_touches_near(a, i, tb)
        k0 = max(kt + 1, i - 45)
        if ft and i - k0 >= 6:
            kl = k0 + int(np.argmin(st.l[k0:i + 1]))
            sw = [x for x in range(kl + 2, i - 1) if st.l[x] <= st.l[x - 1] and st.l[x] <= st.l[x + 1]
                  and st.l[x] >= st.l[kl] * (1 + 0.25 * _adr(st, x) / 100)]
            if sw and st.l[i - 2:i + 1].min() > st.l[sw[-1]]:
                gap = any(a.chg[k] >= 2 * _adr(st, k) and a.rv[k] >= 1.5 for k in range(max(1, kt - 3), kt + 1))
                lows = " -> ".join(f"{st.l[x]:.2f}" for x in [kl] + sw[-2:])
                stage += (f" · flat-top base{' after a gap up' if gap else ''} (an ascending triangle): the top {tb:.2f} touched "
                          f"{ft['n']} times since {ft['since']}, higher lows {lows}; the buy is over {tb:.2f}")
    # the hold after a launch or an attempt (the user, Nov 11 2026: "after launch it pulls back, tests most recent gap / base
    # and holds it, while 10 ema / 21 and 50 emas getting aligned beautifully rising up"; AEHR Feb 12-19 2026): in the first
    # 10 sessions, pulled back 1.25+ ADRs from its high, every close since the launch over the 21 EMA, the 10 > 21 > 50 EMA
    # and each higher than the day before. The day it does not hold = the first close under the 21 EMA (NBIS Aug 20 2026)
    hold = bool(not pick and 1 <= i - i0 <= L["hold_days"] and stage.startswith(("In the base", "Running", "Consolidation"))
                and st.l[i0 + 1:i + 1].min() <= st.h[i0:i + 1].max() * (1 - 1.25 * adr / 100) and (c[i0 + 1:i + 1] >= a.e21[i0 + 1:i + 1]).all()
                and a.e10[i] > a.e21[i] > a.e50[i] and a.e10[i] > a.e10[i - 1] and a.e21[i] > a.e21[i - 1] and a.e50[i] > a.e50[i - 1])
    if hold:
        stage = (f"Holding after the launch {'attempt' if att else 'day'} (day {i - i0}): {100 * (1 - c[i] / st.h[i0:i + 1].max()):.0f}% under its high "
                 f"{st.h[i0:i + 1].max():.2f}, every close over the 21 EMA ({a.e21[i]:.2f}), the 10 > 21 > 50 EMA all rising"
                 + (f": the launch is a close over {att[0]:.2f}" if att and att_conf is None else ""))
    not_held = bool(not pick and exit_k == i and i - i0 <= L["hold_days"] and c[i0] >= a.e21[i0])    # (a launch from under the 21 EMA has nothing to hold yet)
    if not_held:
        stage += f" · the launch {'attempt ' if att else ''}did not hold: closed {c[i]:.2f} under the 21 EMA {a.e21[i]:.2f}, {i - i0} sessions after it"
    # a launch-size day after the launch is its follow-through, not a new launch (the user, Nov 11 2026: "rest was just follow
    # through days"; BETA Nov 4 / 6, MGNI Nov 9, GLOB Oct 22 2026)
    thru = bool(L["follow_thru"] and not pick and i > i0 and a.candidate(i))
    if thru:
        stage += f" · a follow-through day of the {st.dates[i0]} launch ({a.chg[i]:+.1f}% on {a.rv[i]:.1f}x), not a new launch"
    if off_now:
        stage = (f"Off the list since {st.dates[off_since]}: {off_why}. Back on when it breaks out (a base, a flag, a falling range, "
                 f"a launch-size day) over the 50 EMA with the 21 or the 50 EMA rising")
    elif back_day == i:
        if reset_day == i:
            stage += (f" · NEW TREND START after a reset: {reset[1]} lower highs since the {st.dates[reset[0]]} top {st.h[reset[0]]:.2f}, the daily range "
                      f"down from {reset[2]:.1f}% to {reset[3]:.1f}%, closed {c[i]:.2f} over the last lower high {st.h[reset[4]]:.2f} "
                      f"({st.dates[reset[4]]}) and the 21 & 50 EMA, {a.chg[i]:+.1f}% on {a.rv[i]:.1f}x")
        stage += f" · BACK ON THE LIST (off since {st.dates[back_from]})"
    if range_bo and not stage.startswith("Breakout of the falling range"):
        stage += f" · also out of its falling range: over the line {rng[1]:.2f} from its {st.dates[rng[0]]} high {st.h[rng[0]]:.2f} ({i - rng[0]} sessions)"
    if failed and failed[0] == i:
        stage += (f" · FAILED BREAKOUT: closed {c[i]:.2f} back under {failed[1]:.2f}, {i - failed[2]} session{'s' if i - failed[2] > 1 else ''} after "
                  f"breaking out ({st.dates[failed[2]]}); the top is the trigger again")
    if att and att_conf == i:
        stage += f" · confirms the launch attempt of {st.dates[i0]}: closed over {att[0]:.2f}"
    if reclaim_level and not off_now:
        stage += (f" · under its breakout level {rlv[1]:.2f} since {st.dates[m_now]} ({i - m_now + 1} close{'' if i == m_now else 's'}), holding over the 50 EMA: "
                  f"a breakout undercut & reclaim setup, the buy is a close back over it")
    elif m_now is not None and i - m_now <= 4:
        # before the setup (the user, Nov 1 2026: the status should say it): the 1st close back under the level after an
        # advance (CAI Oct 6 2026), or back under it without having advanced (W Oct 30 2026, AEHR Feb 12: the base stays valid)
        if c[rlv[0] + 1:m_now].max(initial=0) < rlv[1] * (1 + 1.25 * _adr(st, m_now) / 100):
            stage += f" · back under its breakout level {rlv[1]:.2f}: the breakout didn't advance, the base is still valid"
        elif i == m_now and c[i] > a.e50[i]:
            stage += (f" · closed back under its breakout level {rlv[1]:.2f} (1st close): a 2nd close under, holding over the 50 EMA, "
                      f"sets up a breakout undercut & reclaim")
    # the one-close breakout undercut & reclaim: the status itself when the day has no other read, else added to it (CAI Aug
    # 19 2026 stays the bull flag breakout; AMD Jun 11 2026 stays the 21 EMA undercut & reclaim on a strong day)
    if reclaim1 and not off_now and not u200:
        txt = f"closed {c[i]:.2f} back over the breakout level {rlv[1]:.2f} after 1 close under it ({st.dates[i - 1]}), the low {st.l[i]:.2f} in its retest zone"
        if stage.startswith(("Holding", "In the base", "Riding", "Running", "Consolidation")):
            stage = "Breakout undercut & reclaim (entry): " + txt
        else:
            stage += " · also the breakout undercut & reclaim: " + txt
    out = dict(
        stage=stage, stage_since=since, msf_pattern=msf_pat, breakouts=nbo, top_tries=ntries, top_tries_note=tries_txt,
        ema21_today=reclaim, ema21_watch=ema21_watch,
        breakout_caution=bool(bo and bo[0] == i and c[i] <= bo[1] * (1 + L["caution_pct"] / 100)),
        # the chart-reading review (Nov 2026): the launch attempt and its level, the list state, a failed breakout, a
        # falling range broken
        launch_attempt=fnum(att[0]) if att else None, launch_attempt_months=att[1] if att else None,
        launch_attempt_high_date=st.dates[att[2]] if att else None,
        launch_attempt_confirmed=st.dates[att_conf] if att_conf is not None else None,
        off_now=off_now, off_since=st.dates[off_since] if off_now else None, off_why=off_why,
        back_on=st.dates[back_day] if back_day is not None else None, back_on_today=bool(back_day == i),
        failed_breakout=st.dates[failed[0]] if failed else None, failed_breakout_today=bool(failed and failed[0] == i),
        failed_breakout_top=fnum(failed[1]) if failed else None,
        range_breakout_today=range_bo, range_line=fnum(rng[1]) if range_bo else None,
        launch_hold=hold, launch_not_held_today=not_held, higher_low2_today=hl2_k1 is not None,
        pop21_today=bool(pop21 and stage.startswith("21 EMA undercut & reclaim on a strong day")), follow_through_today=thru,
        double_breakout="double breakout" in stage, flag_dry="volume dried up" in stage,
        # the base forming now, as your MSF engine names it (High tight flag, Bull flag, Pennant, Ascending triangle,
        # Flat base, Cup with handle, ... or Base forming (no pattern yet))
        base_pattern=msf.NAMES[code] if code else None,
        # your MSF coil, armed at this close (the same as the Watchlist's "Other entries": a mother day, then 2+ quiet
        # inside days with small bodies, over the 200 SMA): its buy = the last inside day's high, its stop = the mother
        # day's low; shown and filtered on the Launches table (the user, Nov 13 2026: "i want to see coil pattern in
        # launches table"). A display field only: no buy point, trigger or alert reads it
        coil=fnum(r.early), coil_stop=fnum(r.earlyStop),
        # the Watchlist's "Other entries" on every Launches row (the user, Nov 14 2026: "add other entries as a column in
        # all watchlist tabs"): the same MSF levels scanner/run.py details() saves as `entries`, breakout left out.
        # A display field only
        other_entries={k: v for k, v in dict(
            flag_trendline=fnum(r.tlLive), coil=fnum(r.early),
            # "inside day" (msf.inside_days: 2+ days inside a mother day whatever their bodies, over the 200 SMA), only
            # when there is no coil: the coil is the stronger read (the user, Nov 14 2026)
            # (once the price trades over that buy it has triggered and is used up: "inside day triggered" that day, then nothing)
            **(lambda v: dict(inside_day=fnum(v[0]), inside_day_triggered=fnum(v[2])))(
                msf.inside_days(st.h, st.l, i) if r.early != r.early and st.c[i] > st.sma200[i] else (None, None, None)),
            pullback_tight_day=fnum(r.hlTrig) if not r.hlDone else None,
            level=fnum(r.cLvTrig), bigger_base=fnum(r.cBigBuy), flat_top=fnum(r.cFTBuy)).items() if v is not None},
        # the day of the base: sessions since the launch or the leg's breakout (ANF: Aug 26 = day 0, Sep 10 day 10,
        # Sep 24 day 20; Oct 19, leg 2, day 0 again), and whether today it turned up: back over a rising 10 EMA after
        # closing under it (ANF Oct 1, day 25)
        # in a base: the same day the status names (TTAN, your pick from Oct 30 2026: day 6 of the base under its Oct 23
        # top 87.75, not day 0 of the follow); otherwise sessions since the leg's breakout, as before
        base_day=bday if bday is not None else i - last_leg,
        turned_up=bool(i > last_leg and c[i] > a.e10[i] > a.e10[i - 1] and not (c[i - 1] > a.e10[i - 1] > a.e10[i - 2])),
        vol_build=fnum(st.v[i - 4:i + 1].mean() / st.v[i - 54:i - 4].mean(), 2) if i >= 54 else None,
        base_from=bfrom, base_len=blen, base_low_pct=fnum(bdeep, 1) if bdeep is not None else None,
        base_low_adr=fnum(bdeep_adr, 1) if bdeep_adr is not None else None,
        breakout_reclaim_today=bool(reclaim_bo or (reclaim1 and not off_now and not u200)), reclaim_level=fnum(reclaim_level) if reclaim_level else None,
        retest_today=retest, retest_ema=retest_ema, retest_level=fnum(rlv[1]) if rlv else None, retest_level_wick=fnum(rlv[2]) if rlv else None,
        retest_from=st.dates[rlv[0]] if rlv else None, retest_zone=zone, tight_days=tight, tight_level=fnum(tlv) if tight >= 2 else None,
        tight_high=fnum(tight_hi) if tight >= 2 and tight_hi else None, tight_close_high=fnum(hc) if tight >= 2 and hc else None,
        # for the retest alerts during the day (radar/alerts.py), with the zone: the low has to get this far under the
        # high since the breakout (a real pullback, 1.5 ADRs), and whether its highest wick since the breakout already got
        # 1.25 ADRs away from the level (the wick, not the close: the user, Dec 7 2026, LSCC)
        retest_need_low=fnum(st.h[rlv[0]:i + 1].max() * (1 - 1.5 * adr / 100)) if zone else None,
        retest_away=bool(st.h[rlv[0]:i + 1].max() >= rlv[1] * (1 + 1.25 * adr / 100)) if zone else None,
        retest_tried=st.dates[first] if first is not None else None,
        retest_low=fnum(st.l[rlv[0] + 1:i + 1].min()) if zone and i > rlv[0] else None,          # tomorrow's low has to undercut it,
        retest_testing=bool(zone and first is not None and (c[first:i + 1] > a.e21[first:i + 1]).all()),   # unless testing over the 21 EMA
        push_level=fnum(push_level) if push_level else None, push_today=push_day == i,
        adr_pct=fnum(adr, 2), ema10=fnum(a.e10[i]), ema50=fnum(a.e50[i]), day_open=fnum(st.o[i]),
        sessions=i - i0, gain_pct=fnum(100 * (c[i] / c[i0] - 1), 1), max_gain_pct=fnum(100 * (hi / c[i0] - 1), 1),
        status=status, first_exit=st.dates[exit_k] if exit_k is not None else None,
        exit_gain_pct=fnum(100 * (c[exit_k] / c[i0] - 1), 1) if exit_k is not None else None,
        lost_50ema=st.dates[out50] if out50 is not None else None,
        off_50ema=st.dates[off50] if off50 is not None else None,
        # the 50 EMA undercut tab: its 2nd close under the 50 EMA today (the day the new rule takes it off the list)
        ema50_under2=bool(under50 if pick else (off_now and off_since == i and off_why.startswith(str(L["off50_closes"])))), ema50_today=reclaim50,
        ema50_under_dates=[st.dates[i - 1], st.dates[i]] if under50 else None,
        ema50_under_adr=[fnum(100 * (c[m] / a.e50[m] - 1) / _adr(st, m), 1) for m in (i - 1, i)] if under50 else None,
        price=fnum(c[i]), chg_today_pct=fnum(a.chg[i], 1), rel_vol_today=fnum(a.rv[i], 1),
        gap_base_level=fnum(gb[0]) if gb else None, gap_base_pattern=gb[1] if gb else None,
        # flat_watch: the zone from 2 touches on, for the alert on the 3rd and later touches (radar/alerts.py find_flat_touch);
        # gap_base_flat: the same from 3 touches on, the FLAT BASE / ASCENDING TRIANGLE tag of the breakout alerts
        flat_watch=(fw_ := flat_touches(a, i, gb[0], need=2) if gb else None),
        gap_base_flat=fw_ if fw_ and fw_["n"] >= 3 else None,
        # a lower flat zone under that base high: its own ASCENDING TRIANGLE buy point (radar/alerts.py find_flat_shelf)
        flat_shelf=flat_shelf(a, i, gb[0]) if gb else None,
        # tomorrow's FLAT TOP BREAKOUT (radar/alerts.py find_flat_top) and whether the retest level is a flat-top band
        flat_top=(lambda ft_: ft_ if ft_ and ft_.get("wick") else None)(flat_top(a, i)), retest_flat=flat_rl,
        pattern=pat, buy_point=fnum(bp) if bp else None, to_buy_point_pct=fnum(100 * (bp / c[i] - 1), 1) if bp else None,
        buy_point_top_date=top_date,
        base_breakout_today=bool(bo and bo[0] == i),
        last_breakout_date=st.dates[bo[0]] if bo else None, last_breakout_top=fnum(bo[1]) if bo else None,
        last_breakout_top_date=st.dates[bo[2]] if bo else None, last_breakout_days_ago=i - bo[0] if bo else None,
        last_breakout_base_days=below_since(a, bo[0], bo[1], bo[2]) if bo else None,
        base_days=fnum(bdays, 0) if bdays is not None else None, trig_base_len=fnum(cur_len, 0) if cur_len is not None else None,
        high_52w=fnum(st.h[k52]), high_52w_date=st.dates[k52], off_52w_high_pct=fnum(100 * (1 - c[i] / st.h[k52]), 1),
        correction_now_pct=fnum(100 * (1 - st.l[klo] / st.h[k52]), 1), correction_low=fnum(st.l[klo]), correction_low_date=st.dates[klo],
        base_depth_pct=fnum(bdep, 1) if bdep is not None else None,
        flag_breakout_today=flag_bo, dry_entry_today=dry_day == i,
        flag_shape=fshape if flag_bo else (fl[4] if fl else None),
        base_depth_adr=fnum((bdep if bdep is not None else np.nan) / (st.adr[i] if st.adr[i] > 0 else np.nan), 1), surf10=surf(a.e10), surf21=surf(a.e21),
        vol_dryup=fnum(dry, 2), off_high_pct=fnum(100 * (1 - c[i] / hi), 1), ema21=fnum(a.e21[i]),
        breakout_today=bool(code and msf.is_pat(code) and r.bo == 1), leg=leg, late=leg >= L["late_leg"],
        new_run_after_rest=st.dates[rested] if rested is not None else None,
        days_since_new_high=i - last_new,
    )
    # the list ON / OFF notes in front of the status (the user, Nov 13 2026: "when stall happens, would be great in status bar")
    warn, ch = None, None
    if not off_now and stall:
        hk_, pk_ = stall[1], stall[2]
        how = (f"the high {st.h[hk_]:.2f} ({st.dates[hk_]}) was only {100 * (st.h[hk_] / st.h[pk_] - 1):+.1f}% vs the {st.dates[pk_]} peak {st.h[pk_]:.2f} and it broke "
               f"back under it" if pk_ is not None else f"the {st.dates[hk_]} breakout failed")
        warn = f"END OF CYCLE WARNING since {st.dates[stall[0]]}: stalled at the highs, {how}. Off the list on a close under the 21 EMA {a.e21[i]:.2f}"
    elif not off_now and L["churn"]:
        ch = churn_at(a, i)
        if ch:
            warn = (f"TOP WATCH: big swings, no progress ({ch[0]} up and {ch[1]} down days of 1 ADR+ in {L['churn_days']} sessions, net {ch[2]:+.1f}%) "
                    f"at a stalled high: distribution")
    wl_ = whiplash(a, i0) if L["whip"] else 0
    out.update(cycle_warn=warn, stall_since=st.dates[stall[0]] if (stall and not off_now) else None, top_watch=bool(ch),
               reset_start=st.dates[reset_day] if reset_day is not None else None, whiplash=wl_, range_stock=bool(L["whip"] and wl_ >= L["whip_n"]))
    if warn:
        out["stage"] = warn + " · " + out["stage"]
    if out["range_stock"] and not off_now:
        out["stage"] += f" · RANGE STOCK: the close crossed the 50 EMA {wl_} times in the {L['whip_look']} sessions before the launch, not a clean trend"
    # too far from its momentum's start (the user, Nov 1 2026): 300%+ over that low, no buy points of any kind (2 years of
    # buy points: past it -0.4 to -0.8R whatever the entry; AEHR May 2026 +358-451%, SMCI Jul 20 / Aug 4 2023 +340 / +365%)
    ms = momentum_start(a, i)
    run_ = 100 * (c[i] / st.l[ms] - 1)
    out.update(momentum_start=st.dates[ms], momentum_start_low=fnum(st.l[ms]), run_from_start_pct=fnum(run_, 0), extended=bool(L["max_run_pct"] and run_ >= L["max_run_pct"]))
    if out["extended"]:
        out.update(buy_point=None, to_buy_point_pct=None, pattern=None, retest_zone=None, ema21_watch=None, push_level=None, reclaim_level=None,
                   gap_base_level=None, flat_shelf=None, stage=out["stage"] + f" · EXTENDED: +{run_:.0f}% from its momentum start ({st.dates[ms]}, {st.l[ms]:.2f}), no buy points")
    return out


OVER_CAP = {}                                     # {symbol: Arr} of the stocks over the market-cap ceiling, set by load()


def load(bars_path, stocks_path):
    cfg = json.load(open(os.path.join(HERE, "settings.json")))
    D = run.load_bars(bars_path)
    # run during market hours (a manual rebuild), the bars end with today's unfinished session: leave it out, so
    # launches and the watch list come from the last close
    import zoneinfo
    now = datetime.datetime.now(zoneinfo.ZoneInfo("America/New_York"))
    if (now.hour, now.minute) < (16, 5):
        for b in D["bars"].values():
            if b and b[-1][0] == now.date().isoformat():
                b.pop()
    stocks, P = run.build(D, cfg)
    cal = [b[0] for b in D["bars"]["SPY"]]
    S = cfg["standard"]
    LIQ.update({k: v for k, v in cfg.get("launch", {}).items() if not k.startswith("_")})
    # a stock whose bars start after the file's first session listed during it (the file reaches 2 years back)
    A = {s: Arr(st, LIQ, new_listing=st.dates[0] > cal[5], sym=s) for s, st in stocks.items()}
    # the stocks over the scans' market-cap ceiling (settings.json standard.max_mcap, $2T: AAPL MSFT GOOGL NVDA AMZN, and
    # SPCX on the days it closes over it), for the group ranks and the leader tags only (OVER_CAP; main() adds them for
    # group_rank / rank_history). The user, Dec 17 2026: "i want all names to be there in themes and groups even bigger
    # names" (SPCX, $1,999B, was in the scan Dec 15 and out Dec 16: Space's Launch line lost its top leader, the theme went
    # #71 -> #95). The lists (Launches, the Watchlist lists, the alerts) keep the ceiling: the user, Nov 2 2026, "no $2T+ stocks"
    # (but SPCX, named in standard.max_mcap_keep, stays in the scan itself: screens.mcap_ok, Dec 17 2026)
    OVER_CAP.clear()
    try:
        big, _ = run.build(D, dict(cfg, standard=dict(S, min_mcap=S["max_mcap"], max_mcap=float("inf"))))
        OVER_CAP.update({s: Arr(st, LIQ, new_listing=st.dates[0] > cal[5], sym=s) for s, st in big.items() if s not in stocks})
    except Exception as e:                        # never at the cost of the scan
        print("stocks over the market-cap ceiling not loaded:", repr(e))
    themes_path = os.path.join(os.path.dirname(stocks_path or ""), "themes.json")
    groups = groups_of(json.load(open(stocks_path)), json.load(open(themes_path)) if os.path.exists(themes_path) else []) \
        if stocks_path and os.path.exists(stocks_path) else {}
    GS = group_status(A, groups, cal)
    return A, groups, GS, cal, S


def move_ended(a, last, i):
    """the move the launch of bar `last` started is over before bar i: 2 closes in a row under the 50 EMA (the list rule), in
    the first 10 sessions only when they are also under the close before the launch day (the user, Nov 11 2026: after a launch
    the stock "pulls back, tests most recent gap / base and holds it": GLOB Oct 2-7 2026 closed 35.10-35.75 under its 50 EMA
    but over the 34.70 it gapped from, "testing gap holding up", then Oct 8 went again); or 62 sessions from its highest
    point without a new high (the list rule)"""
    c, e50 = a.st.c, a.e50
    for j in range(last + 2, i):
        if c[j] < e50[j] and c[j - 1] < e50[j - 1] and (j - last > L["hold_days"] or (c[j] < c[last - 1] and c[j - 1] < c[last - 1])):
            return True
    return stale(a, last, i - 1)


def start_holds(a, k, i):
    """the move a start day (bar k) began is still on at bar i: no close under the close it started from, and not ended by the
    50 EMA rule (move_ended). For the "start <date>" line under a launch (GLOB Oct 2-7 2026: "testing gap holding up")"""
    return bool(i > k and (a.st.c[k + 1:i + 1] >= a.st.c[k - 1]).all() and not move_ended(a, k, i + 1))


def start_fail(a, k, i):
    """the first bar after the start day k, up to bar i, that takes it off the Start days table by a fail rule, else None
    (start_listed: these rules, then the stale rule). It FAILS, and leaves the table, on a close under
    the start day's LOW that is also under the 21 EMA, both together (the user, Nov 15 2026: "start failing should mean
    closing below the start day, very simple approach, thats the whole point, but that has to be below 21 ema as well";
    before: a close under the close of the day before the start day), or after 62 sessions from its highest point without a
    new high (the list rule; the user, Nov 16 2026: "keep it"). No 50 EMA rule (the user, Nov 16 2026: "if stock coming out of
    correction it could be 2 times below 50 ema but still above start day": WRBY Apr 14 2026, start 23.14, low 21.03, closed
    under its 50 EMA Apr 23 - May 6 without closing under 21.03, then +23% May 7; the 50 EMA rule had taken it off Apr 29)"""
    c, lo = a.st.c, a.st.l[k]
    # and (the user, Nov 17 2026: "ok lets do 1adr") a close start_off_adr ADRs+ under the start day's close: the start given back.
    # 750 start days Nov 2024 - Sep 2026 on 314 stocks: 71% of the losers (never +5% in 40 sessions) closed 1 ADR+ under within 5
    # sessions, 24% of the winners (15%+); the 21 EMA separated them less well. QNT Nov 6 2026 (37.57, ADR 9.1%, line 34.17): off
    # Nov 16 at 31.75; VOYG Nov 9 (27.90, line 25.36): off Nov 16 at 25.01; HOOD Apr 9 2025, MU Aug 8 2025, LITE Jan 20 2026 kept
    ad = a.st.adr[k] if a.st.adr[k] > 0 else 5.0
    line = c[k] * (1 - L["start_off_adr"] * ad / 100)
    # the LATE line (the user, Nov 17 2026: "stock can go 30-40% up after start day, but later if it fades i dont want it on my
    # list"): once the stock has closed start_late_adv ADRs+ over the start close, one close start_late_adr ADRs+ under the 21
    # EMA takes it off (a pullback touches the 21 EMA, a fade falls through it). 629 start days with 80 sessions after: of its
    # removals 26% made a new high within 20 sessions (2 closes under the 50 EMA 30%, 2 closes under the 21 EMA 46%), 8 days
    # after the top, 3.7 ADR given back
    adv = c[k] * (1 + L["start_late_adv"] * ad / 100)
    ran = False
    for j in range(k + 1, i + 1):
        if (c[j] < lo and c[j] < a.e21[j]) or c[j] < line or (ran and c[j] < a.e21[j] * (1 - L["start_late_adr"] * ad / 100)):
            return j
        ran = ran or c[j] >= adv
    return None


def start_listed(a, k, i):
    """a start day (bar k) still belongs in the Start days table at bar i: no fail rule (start_fail, its rules and the user's
    words in start_fail) and not stale (43 sessions without a new high)"""
    return bool(i > k and start_fail(a, k, i) is None and not stale(a, k, i, days=L["start_stale_days"]))


def failed_start(a, i):
    """for a RECLAIM START on bar i (i may be tomorrow, len(bars)): (k, j) = the stock's newest start day k before i (a start
    day or a reclaim start) and the bar j < i where it failed (start_fail; while still on the table: not stale by then), when
    i comes within start_first (20) sessions after j; else None. Looks back only (the newest start up to start_look_fail
    sessions back)"""
    lo = max(a.start, 1, i - L["start_look_fail"])
    k = next((m for m in range(i - 1, lo, -1) if a.start_day(m) or a.reclaim_start(m)), None)
    if k is None:
        return None
    j = start_fail(a, k, i - 1)
    if j is None or i - j > L["start_first"] or stale(a, k, j, days=L["start_stale_days"]):
        return None
    return k, j


def trend_start(a, i0):
    """the start day of the move a launch (bar i0) belongs to: the earliest start day in the 40 sessions before it whose move
    still held on the launch day (REAL: launch Nov 9 2026, trend start Oct 15; PCOR: Nov 4, start Oct 5; GLOB: Oct 22, start Oct
    1). None when the launch is the start itself"""
    return next((k for k in range(max(a.start, i0 - L["start_look"]), i0) if a.start_day(k) and start_holds(a, k, i0)), None)


def detect(A, groups, GS, cal, S, upto=None):
    """every launch day up to calendar index `upto`, one per stock per dedupe window"""
    pos = {d: k for k, d in enumerate(cal)}
    events = []
    rank = {"A+": -1, "A": 0, "B": 1, "C": 2}
    for s, a in A.items():
        last = -10 ** 9
        own, cat = [], []
        for i in range(L["min_sessions"], len(a.st.dates)):
            k = pos.get(a.st.dates[i])
            if k is None or (upto is not None and k > upto) or not a.candidate(i):
                continue
            if not a.candidate(i, catalyst=False):
                cat.append((i, k))
                continue
            gs, gn = best_group(s, k, groups, GS)
            # one launch at a time: another within 20 sessions counts only after the last one closed below the
            # 21 EMA, or replaces it when it is the stronger day (APPN: a C on Aug 5 2026, the real launch, a B, on Aug 7).
            # A power day is never replaced: the days after it are its continuation (INFQ May 21 2026, a 20.8% gap, +31.5%
            # on 8.9x; May 22, +11.2% on a gap of 8.2%, was its 2nd day, not the launch; HLIT May 22 and May 26)
            if L["follow_thru"] and last >= 0 and a.first_day(last) and not a.regular(last, catalyst=False):
                # after a first day (the launch from under the EMAs) a later launch-size day is its follow-through until the
                # move ends, and never replaces it (the user, Nov 11 2026: GLOB Oct 22 2026 "over 200 sma is just a follow
                # through" of Oct 1; CAI Aug 7 2026 after Aug 6). Regular launches keep their rule below (ANF Aug 3 / Aug 26,
                # NBIS Jul 30 / Aug 12, APPN Aug 5 -> Aug 7 2026 unchanged)
                if move_ended(a, last, i):
                    own.append((s, i, k, gs, gn))
                    last = i
            elif i - last > L["dedupe_days"] or any(a.st.c[j] < a.e21[j] for j in range(last + 1, i)):
                own.append((s, i, k, gs, gn))
                last = i
            elif rank[grade(a, i)] < rank[grade(a, last)] and not a.power(last):
                own[-1] = (s, i, k, gs, gn)
                last = i
        # a catalyst or reversal launch comes on top and never blocks a regular one (those stay exactly as they were): it counts
        # when no launch came in the 20 sessions before it, or the last one closed below the 21 EMA since
        for i, k in cat:
            prev = max((e[1] for e in own if e[1] < i), default=-10 ** 9)
            if i - prev > L["dedupe_days"] or any(a.st.c[j] < a.e21[j] for j in range(prev + 1, i)):
                gs, gn = best_group(s, k, groups, GS)
                own.append((s, i, k, gs, gn))
        events.extend(sorted(own, key=lambda e: e[1]))
    return events


def detect_laggards(A, groups, GS, cal):
    """every laggard launch day (under the 200 SMA, on a catalyst), one per stock per dedupe window like a launch"""
    pos = {d: k for k, d in enumerate(cal)}
    events = []
    for s, a in A.items():
        last = -10 ** 9
        for i in range(L["min_sessions"], len(a.st.dates)):
            k = pos.get(a.st.dates[i])
            if k is None or not a.laggard(i):
                continue
            if i - last > L["dedupe_days"] or any(a.st.c[j] < a.e21[j] for j in range(last + 1, i)):
                gs, gn = best_group(s, k, groups, GS)
                events.append((s, i, k, gs, gn))
                last = i
    return events


def detect_followers(A, groups, GS, cal, events):
    """breakouts in a leader's wake: (sym, i, k, gs, gn, leader) for each follower day"""
    pos = {d: k for k, d in enumerate(cal)}
    led = collections.defaultdict(list)                      # theme -> [(calendar k, leader)] of A / B launches
    own = collections.defaultdict(list)
    for s, i, k, gs, gn in events:
        own[s].append(i)
        if grade(A[s], i) in ("A+", "A", "B"):
            for g in groups.get(s, ([], []))[0]:
                led[g].append((k, s))
    out = []
    for s, a in A.items():
        last = -10 ** 9
        for i in range(L["min_sessions"], len(a.st.dates)):
            k = pos.get(a.st.dates[i])
            if k is None or i - last <= L["dedupe_days"] or any(abs(i - j) <= L["dedupe_days"] for j in own[s]) or not a.follower(i):
                continue
            leaders = sorted({x for g in groups.get(s, ([], []))[0] for kk, x in led.get(g, []) if x != s and 0 <= k - kk <= 10})
            if leaders:
                gs, gn = best_group(s, k, groups, GS)
                out.append((s, i, k, gs, gn, " ".join(leaders)))
                last = i
    return out


def news_of(path):
    """{(symbol, date): "A: catalyst"} for gap-ups the pre-market grading gave an A or B"""
    try:
        rows = json.load(open(path))
    except Exception:
        return {}
    rows = rows.get("rows", rows) if isinstance(rows, dict) else rows
    return {(r["symbol"], r["date"]): (r["grade"] + (": " + r["catalyst"] if r.get("catalyst") else ""))
            for r in rows if isinstance(r, dict) and r.get("grade") in ("A", "B") and r.get("direction", "up") == "up" and r.get("symbol")}


def earnings_of(path, cal):
    """{symbol: the session its last earnings fell on} from the day's live quotes (an after-close report counts
    for the next session, the day the market reacts)"""
    try:
        rows = json.load(open(path))["rows"]
    except Exception:
        return {}
    import zoneinfo
    ny = zoneinfo.ZoneInfo("America/New_York")
    out = {}
    for s, q in rows.items():
        if len(q) > 6 and q[6]:
            t = datetime.datetime.fromtimestamp(q[6], ny)
            d = t.date().isoformat()
            if t.hour >= 16:                                   # reported after the close: the market reacts the next session
                d = next((x for x in cal if x > d), d)
            out[s] = d
    return out


def picks_of(path):
    """{symbol: when you added it (ISO time, New York)} from setups/picks.json (the portal's Follow button)"""
    try:
        return {s.upper(): p["added"] for s, p in json.load(open(path)).get("picks", {}).items() if p.get("added")}
    except Exception:
        return {}


@list_rule
def reclaim_of(a, k):
    """for the START DAYS table: (the failed start's bar, the bar it failed on) when the list's start day k is a RECLAIM START, else None"""
    return failed_start(a, k) if not a.start_day(k) and a.reclaim_start(k) else None


@list_rule
def waited_of(a, k):
    """for the START DAYS table: the bar of the waiting turn when the list's start day k is a WAITED START, else None"""
    return a.waiting_of(k - 1) if k >= 1 and not a.start_day(k) and not a.reclaim_start(k) and a.waited_start(k) else None


@list_rule
def newest_start(a, i):
    """the bar of the stock's NEWEST start day if it still holds at bar i (the Start days list's rule: start_listed), else
    None; an older start day does not come back when a newer one fails (the user, Nov 16 2026)"""
    lo = max(a.start, i - L["start_list_days"]) if L["start_list_days"] else a.start
    # a RECLAIM START counts as the newest start too (the user, Dec 3 2026, LSCC Nov 30: option A)
    # and a WAITED START (the user, Dec 29-30 2026, UTI Dec 14)
    k = next((m for m in range(i, lo, -1) if a.start_day(m) or a.reclaim_start(m) or a.waited_start(m)), None)
    if k is not None and a.st.dates[k] < L["start_from"]:
        # the 0.8x volume rule (Dec 1 2026) can make an October day on 0.8-1x the stock's first start, before the table's own
        # first date: the start day the table showed under the 1x rule then stays (PENN Nov 2 2026, XMTR Nov 3 2026)
        c, full = a.st.c, lambda m: a.start_raw(m) and a.rv_start[m] >= 1
        k = next((m for m in range(i, k, -1) if a.st.dates[m] >= L["start_from"] and full(m)
                  and not any(full(q) and (c[q + 1:m] >= c[q - 1]).all() for q in range(max(a.start, 1, m - L["start_first"]), m))), None)
    if k is None or a.st.dates[k] < L["start_from"] or not (k == i or start_listed(a, k, i)):
        return None
    return k


def removed_starts_of(path):
    """{symbol: the start day} you removed from START DAYS with its x (setups/picks.json "removed_starts")"""
    try:
        return {s.upper(): p["date"] for s, p in (json.load(open(path)).get("removed_starts") or {}).items() if (p or {}).get("date")}
    except Exception:
        return {}


def removed_setups_of(path):
    """{symbol: the feeder-list day it came on} you removed from 3-SETUPS with ✕ (setups/picks.json "removed_setups")"""
    try:
        return {s.upper(): p["added"] for s, p in json.load(open(path)).get("removed_setups", {}).items() if p.get("added")}
    except Exception:
        return {}


def stale(a, i0, last, top=None, days=None):
    """off the list (your rule, Nov 1 2026): 62 sessions from its highest point without a new high, at any time since the
    launch (or your pick; top = the base top a pick started under). A $60 high 5 days ago with the stock at $55 today
    counts from the $60 day. Once off, it stays off (a new launch on a later day is a new row)"""
    h = a.st.h[i0:last + 1]
    m = np.maximum.accumulate(np.concatenate(([top if top else h[0]], h[1:])))
    new = [0] + [k for k in range(1, h.size) if m[k] > m[k - 1]] + [h.size - 1]
    return any(b - a_ >= (days or L["off_days"]) for a_, b in zip(new, new[1:]))


def removed_of(path):
    """{symbol: the launch day you removed (YYYY-MM-DD)} from setups/picks.json (the portal's ✕ on the Launches tab).
    Only that launch is left out: a new launch of the stock on a later day shows again"""
    try:
        return {s.upper(): p["launch"] for s, p in json.load(open(path)).get("removed", {}).items() if p.get("launch")}
    except Exception:
        return {}


def gob_watch(A, today, wl, removed_starts=None):
    """gap out of base for EVERY list the user follows, not only Launches and 3-SETUPS (the user, Dec 1 2026, COHR: on
    1-UPDAY, 2-POOL and START DAYS, closed Nov 30 under its Nov 11 base top 245.73 and opened Dec 1 at 250.16: no alert,
    it had no row on Launches and none on 3-SETUPS, 18% under its 200 SMA; "make sure it checks all of my wl not only
    launches and setups"). Every stock on 1-EP/GAP, 1-UPDAY, 2-POOL and START DAYS is read by the Launches engine like a
    pick from the day it came on its list (as 3-SETUPS reads it), only for tonight's base high: the base top or a
    pattern's pivot over the close (gap_base_level), with the gap rule's own minimums (gap_base_ok: ADR 4%+, 600K+ shares
    and $30M+ a day, market cap $700M+). None of the 3-SETUPS rules: no 200 SMA, no 50 EMA, no section; the row says
    where the close stands against both so the alert can. Rows: launch-like, for radar/alerts.py find_gob"""
    seen = {}
    for name, rows_ in (wl.get("lists") or {}).items():
        if name == "3-SETUPS":
            continue
        for r in rows_ or []:
            if isinstance(r, dict) and r.get("symbol"):
                x = seen.setdefault(r["symbol"], dict(lists=[], added=None, tv=r.get("tv")))
                x["lists"].append(name)
                d_ = r.get("added") or r.get("section")
                if d_ and re.match(r"\d{4}-\d\d-\d\d", str(d_)) and (x["added"] is None or str(d_)[:10] < x["added"]):
                    x["added"] = str(d_)[:10]
    for sym, a in A.items():
        i = len(a.st.dates) - 1
        if a.st.dates[i] != today:
            continue
        k = newest_start(a, i)
        if k is None or (removed_starts or {}).get(sym) == a.st.dates[k]:
            continue
        x = seen.setdefault(sym, dict(lists=[], added=None, tv=None))
        x["lists"].append("Start days")
        if x["added"] is None or a.st.dates[k] < x["added"]:
            x["added"] = a.st.dates[k]
    # + the stocks that can become a start day tomorrow (start_watch_of, the START DAY alert's own list): rows marked sw,
    # which the alerts read only once that stock's START DAY alert has fired (the user, Dec 1 2026, HUT: a START DAY at
    # 9:36, on no list the night before, then through its base high 64.58 with no breakout alert: "agree a +b")
    for sym, a in A.items():
        i = len(a.st.dates) - 1
        if sym in seen or a.st.dates[i] != today or i < 61:
            continue
        try:
            if start_watch_of(a, i):
                seen[sym] = dict(lists=[], added=None, tv=None, sw=True)
        except Exception:
            pass
    out = []
    for sym, x in sorted(seen.items()):
        a = A.get(sym)
        if a is None:
            continue
        st = a.st
        last = len(st.dates) - 1
        if st.dates[last] != today or last < 61:
            continue
        i0 = max((k for k in range(last + 1) if st.dates[k] <= (x["added"] or today)), default=last)
        i0 = max(60, min(i0, last))
        try:
            f = follow(a, i0, last, pick=True)
            g = gap_base_fields(a, last)
        except Exception as e:                          # one stock's read never stops the list
            print("gob watch:", sym, repr(e))
            continue
        gl, c = f.get("gap_base_level"), float(st.c[last])
        if not (gl and g.get("gap_base_ok") and c <= gl):
            continue
        # a bigger high right above is the same level, the higher one (the engine's rule for two base tops, CAI Oct 2026;
        # here for every level of these rows: the user, Dec 1 2026, ARXS: "been range bound and 3mon 1month hgih too
        # clsoe, it shouldnt haev triggered": its 20-day inner base high 54.99 under the 3-month high 56.00, 0.3 ADR
        # above): the 3-, 6- and 12-month highs within half an ADR over the level lift it
        was = gl
        for span in (63, 126, 252):
            h = float(st.h[max(0, last - span + 1):last + 1].max())
            if gl < h <= gl * (1 + 0.5 * float(st.adr[last]) / 100):
                gl = fnum(h)
        s200, e50 = st.sma200[last], a.e50[last]
        out.append(dict(symbol=sym, tv=x["tv"] or run.tv_symbol(sym, st.exchange), gw=True, lists=x["lists"], sw=bool(x.get("sw")),
                        gap_base_level=gl, gap_base_pattern=f.get("gap_base_pattern") if gl == was else "Base top",
                        gap_base_flat=f.get("gap_base_flat") if gl == was else flat_touches(a, last, gl), gap_base_ok=True, price=fnum(c),
                        flat_watch=f.get("flat_watch") if gl == was else flat_touches(a, last, gl, need=2),
                        flat_top=f.get("flat_top"), flat_shelf=f.get("flat_shelf") if gl == was else flat_shelf(a, last, gl),
                        adr_pct=fnum(float(f.get("adr_pct") or st.adr[last]), 2), ema50=fnum(e50),
                        sma200=None if np.isnan(s200) else fnum(s200)))
    return out


S3_FEEDERS = ("1-EP/GAP", "1-UPDAY", "2-POOL")
S3_SECTIONS = ("Triggered today", "Ready", "Setting up")


def under200(a, start, last, n=None):
    """n closes in a row under the 200 SMA after bar `start`, up to `last` (your rule, Nov 3 2026: off Launches and
    3-SETUPS after 2); the real 200 SMA only: a new listing without one is not held back (MWH Nov 2026)"""
    n = n or L["off_200"]
    c, s = a.st.c, a.st.sma200
    if last - start < n:
        return False
    run = 0
    for k in range(start + 1, last + 1):
        run = run + 1 if (not np.isnan(s[k]) and c[k] < s[k]) else 0
        if run >= n:
            return True
    return False


def s3_launch_day(a, i0, look=30):
    """the launch-size day a feeder stock came from, before the day it came on its list (the user, Dec 2 2026, SIBN: the
    Nov 3 2026 day, +17.6% on 5x, closing 23.77 over its 1-month high 22.95, missed the Launches table on its $16.8M a day
    (the floor is $20M), came on 2-POOL Nov 13 and 1-UPDAY Nov 23, and 3-SETUPS read it from those days: the Nov 17-18
    retest of the 22.41-22.95 breakout level with the 21 EMA was never seen, "thats the issue that it missed those 2
    days"). The newest day in the `look` sessions up to i0 that is a regular launch day or a reversal day but for the
    liquidity floor (up 5%+ on 1.5x+ volume, closing in the top half of the day over its 1-month high and its 200 SMA; or
    the reversal rule), else None. 3-SETUPS then reads the stock from that day like a launch"""
    st = a.st

    def big(k):
        return bool((a.chg[k] >= L["min_chg"] and a.rv[k] >= L["min_rv"] and a.clpos[k] >= L["min_clpos"] and st.c[k] > a.hi20[k]
                     and st.c[k] > a.s200[k]) or a.reversal(k))
    k0 = max(a.start, i0 - look)
    k = next((k for k in range(i0, k0 - 1, -1) if big(k)), None)
    # the first day of that move: a launch-size day 1-3 sessions before it is the launch, the later one its follow-through
    # (SIBN: Nov 4 2026 +5.0% on 2.8x followed the Nov 3 launch)
    while k is not None and any(big(m) for m in range(max(k0, k - 3), k)):
        k = max(m for m in range(max(k0, k - 3), k) if big(m))
    return k


def start_breakout(a, last):
    """a START DAYS stock under its 200 SMA that has broken out (the user, Dec 3 2026, COHR: "how we can do so stocks like
    cohr gets into our engine ... beautiful breakout above 50 ema 21 ema and above 1 month high"): the bar, since its newest
    start day that still holds (the Start days list's rule), of the first close over the 21 EMA, the 50 EMA and the 1-month
    high (the previous 20 sessions' highest high), else None. COHR: start day Nov 27 2026 (223.79, 24% under its 200 SMA);
    Dec 1 closed 265.86 over the 21 / 50 EMA and its 1-month high 245.73, 10% under the 200 SMA 296: on 3-SETUPS from that
    close (before: it waited for a close over the 200 SMA, and the retest of 245.73 had no list to alert from)"""
    if not L["s3_start_u200"]:
        return None
    k = newest_start(a, last)
    if k is None:
        return None
    st = a.st
    return next((m for m in range(k, last + 1) if st.c[m] > a.hi20[m] and st.c[m] > a.e21[m] and st.c[m] > a.e50[m]), None)


def s3_read(a, i0, last, was_in=False, launch_k=None, ep=False):
    """3-SETUPS: where a feeder stock followed from i0 stands at bar `last` (None = not on the list): (section, setup,
    the follow, buy point, away in ADRs, close, ADR, tight days, retest zone). launch_k: its launch-size day before i0
    (s3_launch_day): followed from there like a launch. ep: the EP/GAP follow (ep_follow): the 1-EP/GAP list's own rules
    keep it, so no ADR, 200 SMA, 50 EMA or 62-session test here, and a name with no section yet is "Following" """
    st = a.st
    if ep:
        return _s3_sections(a, last, follow(a, launch_k, last) if launch_k is not None else follow(a, i0, last, pick=True), ep=True)
    if not a.liq_noadr[last] or st.adr[last] < (adr_lim(st, "off_adr") if was_in else adr_lim(st, "s3_min_adr")):
        return None
    # the 200 SMA (your rule, Nov 3 2026: ECHO on 3-SETUPS at 98.23 under its 200 SMA 106.63): to come on, the close
    # over it; once on, off after 2 closes in a row under it (no 200 SMA yet: a new listing, not held back)
    # A START DAYS stock that broke out over its 21 / 50 EMA and its 1-month high is followed under the 200 SMA too, while
    # that start day holds (start_breakout; the user, Dec 3 2026, COHR); the 50 EMA rule takes it off as any other name
    s200 = st.sma200[last]
    if not np.isnan(s200) and start_breakout(a, last) is None:
        if not was_in and not st.c[last] > s200:
            return None
        if was_in and under200(a, last - L["off_200"], last):
            return None
    if launch_k is not None:
        if stale(a, launch_k, last):
            return None
        f = follow(a, launch_k, last)
    else:
        b0 = base_ok(a, i0, 120)
        if stale(a, i0, last, b0[0] if b0 and b0[0] > st.h[i0] else None):
            return None
        f = follow(a, i0, last, pick=True)
    if f.get("lost_50ema"):
        return None
    return _s3_sections(a, last, f)


def _s3_sections(a, last, f, ep=False):
    """the 3-SETUPS section of a follow f at bar `last` (s3_read); ep: "Following" when no section fits"""
    st = a.st
    s200 = st.sma200[last]
    c, adr = float(st.c[last]), float(f.get("adr_pct") or st.adr[last])
    bp = f.get("buy_point")
    away_adr = (100 * (bp / c - 1)) / adr if bp and adr else None
    stage, pat = f.get("stage") or "", f.get("pattern") or ""
    fired = next((t for t, on in (("Base breakout", f.get("base_breakout_today")), ("Bull pennant breakout" if f.get("flag_shape") == "pennant" else "Bull flag breakout", f.get("flag_breakout_today")),
                                  ("Pop out of the consolidation", f.get("dry_entry_today")),
                                  ("Breakout undercut & reclaim", f.get("breakout_reclaim_today")),        # the user, Nov 2 2026
                                  ("21 EMA undercut & reclaim" if f.get("ema21_today") == "undercut" else "21 EMA retest", f.get("ema21_today")),
                                  ("Retest held", f.get("retest_today")), ("Push out of the 21 EMA", f.get("push_today")),
                                  ("Breakout", f.get("breakout_today"))) if on), None)
    tight = f.get("tight_days") or 0
    z = f.get("retest_zone")
    if fired:
        sec, setup = "Triggered today", fired
    elif away_adr is not None and 0 <= away_adr <= L["s3_ready_adr"] and ((f.get("base_day") or 0) >= 5 or tight >= 2):
        sec, setup = "Ready", pat or "Buy point"
    elif pat.startswith(("Flag", "Bull flag", "Bull pennant", "Pennant")):
        sec, setup = "Setting up", ("Bull pennant" if pat.startswith(("Bull pennant", "Pennant")) else "Bull flag") + " forming"
    elif f.get("ema21_watch"):
        sec, setup = "Setting up", "21 EMA " + ("undercut & reclaim" if f["ema21_watch"] == "undercut" else "retest") + " setup"
    elif z and f.get("retest_away") and c <= z[1] * (1 + adr / 100) and (f.get("off_high_pct") or 0) >= 1.5 * adr:   # a real pullback
        sec, setup = "Setting up", "Near the retest zone"
    elif L["s3_start_stay"] and not np.isnan(s200) and st.c[last] <= s200 and start_breakout(a, last) is not None:
        # a START DAYS stock under its 200 SMA, after its breakout over the 21 / 50 EMA and the 1-month high, stays on the
        # list between its buy points, like a launch being followed, until the 50 EMA rule takes it off (2 closes in a row
        # under it: lost_50ema above) or its start day no longer holds (the user, Dec 3 2026, COHR: on the list at the Dec 1
        # close as "Base breakout", gone at the Dec 2 close with no setup of the day, so its retest of 245.73 and its next
        # buy points had no list to alert from). Only under the 200 SMA: over it the list's rules are unchanged (the dry
        # run on the Dec 3 close: without this 29 names came on, 19 of them followed on Launches already)
        sec, setup = "Setting up", "After the breakout"
    elif ep:
        sec, setup = "Following", pat or ("Buy point" if bp else "No buy point yet")
    else:
        return None
    return sec, setup, f, bp, away_adr, c, adr, tight, z


# the follow() fields radar/alerts.py and the portal's desktop alerts read for a name's live entries (setups3 rows "live")
S3_LIVE = ("adr_pct", "buy_point", "buy_point_top_date", "day_open", "price", "ema10", "ema21", "ema50", "ema21_watch",
           "last_breakout_days_ago", "last_breakout_top", "last_breakout_date", "late", "leg", "pattern", "flag_shape",
           "push_level", "reclaim_level", "retest_away", "retest_level", "retest_level_wick", "retest_need_low", "retest_zone",
           "retest_from", "retest_tried", "retest_low", "retest_testing", "breakouts", "sessions", "vol_build",
           "gap_base_level", "gap_base_pattern", "gap_base_ok", "gap_base_flat", "flat_watch", "flat_shelf", "off_high_pct", "flat_top", "retest_flat")


def setups3(A, today, wl, prev=(), removed=None, removed_starts=None):
    """3-SETUPS (your design, Nov 1 2026): every stock on 1-EP/GAP, 1-UPDAY, 2-POOL and START DAYS (Nov 21 2026) read by the
    Launches engine, like a pick from the day it came on its list (the gap or up day; the day it entered 2-POOL; the start
    day), with its buy points and triggers. Sections:
      Triggered today  a base breakout, bull flag / pennant breakout, breakout undercut & reclaim, pop, 21 EMA retest or undercut & reclaim, retest held or push today
      Ready            a trigger within 0.7 ADR over the close, in a base of 5+ days or tight 2+ days under it: tomorrow's buys
      Setting up       a flag forming (its line more than 0.7 ADR away), a pullback set up for the 21 EMA, or a pullback
                       near the retest zone of its last breakout
    In: liquid with an ADR of 4%+ (3.2%+ once on the list) and a close over the 200 SMA (Nov 3 2026); under the 200 SMA
    only a START DAYS stock that closed over its 21 EMA, 50 EMA and 1-month high since its start day (Dec 3 2026, COHR). Off: 2 closes in a
    row under the 50 EMA, 2 closes in a row under the 200 SMA, 62 sessions from its
    highest point without a new high, its ADR under 3.2%, or your ✕ (until it comes on a feeder list again)."""
    seen, rows = {}, []
    for name in S3_FEEDERS:
        for r in wl.get("lists", {}).get(name, []):
            seen.setdefault(r["symbol"], (name, r))
    # START DAYS feeds 3-SETUPS too (the user, Nov 21 2026: "ok feed it to setups!!!", "if useful then it needs feed
    # something too"; "1-3 do it"): a stock whose newest start day still holds (the Start days list's own rule) is read
    # from its start day, like a feeder name from the day it came on its list; a stock already on 1-EP/GAP, 1-UPDAY or
    # 2-POOL keeps that list's day. The 3-SETUPS rules are the same for it: ADR 4%+ and a close over the 200 SMA to come
    # on (Claude's suggestion (a), taken with the user's "do it": a start under the 200 SMA comes on once it closes over
    # it; since Dec 3 2026 also once it closed over its 21 EMA, 50 EMA and 1-month high: start_breakout, COHR). Your x on
    # START DAYS (that start day) keeps it off here too
    for sym, a in A.items():
        if sym in seen:
            continue
        i = len(a.st.dates) - 1
        if a.st.dates[i] != today:
            continue
        k = newest_start(a, i)
        if k is None or (removed_starts or {}).get(sym) == a.st.dates[k]:
            continue
        seen[sym] = ("START DAYS", dict(symbol=sym, tv=run.tv_symbol(sym, a.st.exchange), added=a.st.dates[k]))
    for sym, (src, w) in seen.items():
        a = A.get(sym)
        added = w.get("added") or w.get("section")
        if a is None or not added:
            continue
        st = a.st
        last = len(st.dates) - 1
        if st.dates[last] != today or (removed or {}).get(sym, "") >= added:
            continue
        i0 = max((k for k in range(last + 1) if st.dates[k] <= added), default=None)
        if i0 is None or i0 < 60:
            continue
        lk = s3_launch_day(a, i0)
        # read from that launch day; when that read has it off the list (the move from it ended), the list day's read as before
        x = s3_read(a, i0, last, sym in prev, lk) if lk is not None else None
        if x is None or x[1] == "After the breakout":        # a setup of the day in the list day's read comes first
            x2 = s3_read(a, i0, last, sym in prev)
            x = x2 if x2 is not None and (x is None or x2[1] != "After the breakout") else (x or x2)
        if x is None:
            continue
        sec, setup, f, bp, away_adr, c, adr, tight, z = x
        stage, pat = f.get("stage") or "", f.get("pattern") or ""
        e21 = f.get("ema21")
        if setup.startswith("21 EMA") and sec == "Setting up" and e21:      # the level that matters here is the 21 EMA
            why = setup + f": the 21 EMA {fnum(e21)}, the close {(100 * (c / e21 - 1)) / adr:.1f} ADR over it"
        elif setup == "After the breakout":
            sbk = start_breakout(a, last)
            lbt, lbd = f.get("last_breakout_top"), f.get("last_breakout_date")
            why = ("After the base breakout" + (f" over {fnum(lbt)} ({lbd})" if lbt and lbd else f" ({st.dates[sbk]}: the close over the 21 / 50 EMA and the 1-month high)")
                   + (f": retest zone {fnum(z[0])}-{fnum(z[1])}" if z else "") + (f", next buy point {fnum(bp)}" if bp else ""))
        elif setup == "Near the retest zone" and z:
            why = setup + f" {fnum(z[0])}-{fnum(z[1])}, the close {(100 * (c / z[1] - 1)) / adr:.1f} ADR over it"
        else:
            why = setup + (f" {fnum(bp)}" if bp and sec != "Triggered today" else "") \
                + (f", {away_adr:.1f} ADR away" if away_adr is not None and sec != "Triggered today" else "")
        why += (f" · tight ×{tight}" if tight >= 2 else "") + f" (from {src} {added})"
        row = {k: v for k, v in w.items() if k not in ("section", "setups", "why", "promoted", "ema_triggers_tomorrow")}   # the old PB screens' note
        row.update(section=sec, setup=setup, setups=[], source=src, added=added, last_hit=None, why=why, stage=stage,
                   pattern=pat or w.get("pattern"), buy_point=fnum(bp) if bp else None,
                   to_buy_point_pct=fnum(100 * (bp / c - 1), 1) if bp else None, away_adr=fnum(away_adr, 2) if away_adr is not None else None,
                   base_day=f.get("base_day"), base_depth_adr=f.get("base_depth_adr"), tight_days=tight, vol_dryup=f.get("vol_dryup"),
                   adr_pct=fnum(adr, 2), leg=f.get("leg"))
        # every buy point of the name for the live alerts, as on Launches (the user, Nov 3 2026: AMPL's retest of its
        # breakout level with the 21 EMA was "Triggered today" after the close, with no alert during the day)
        row["live"] = {k: f.get(k) for k in S3_LIVE}
        # the gap out of base minimums (ADR 4%+, 600K+ shares, $30M+ a day, cap $700M+) at this close: follow() leaves
        # gap_base_ok out, so a 3-SETUPS name never got its GAP OUT OF BASE alert, and its 1-UPDAY / 2-POOL row (gob_watch,
        # which has it) was skipped because the 3-SETUPS row came first (LSCC Dec 3 2026: closed 121.92 under its base top
        # 123.18, opened ~137 over it, no 9:31 alert; the user: "should have been 931 gap out of base as well", "do it")
        row["live"]["gap_base_ok"] = gap_base_fields(a, last)["gap_base_ok"]
        # a START DAYS stock followed under its 200 SMA (start_breakout; the user, Dec 3 2026, COHR): the live alerts' "only
        # over the 200 SMA" rule for 3-SETUPS names leaves it alone
        row["live"]["u200_ok"] = start_breakout(a, last) is not None
        rows.append(row)
    rows.sort(key=lambda r: (S3_SECTIONS.index(r["section"]), r["away_adr"] if r["away_adr"] is not None else 99, r["symbol"]))
    return rows


def ep_follow(A, today, wl, skip=()):
    """the EP/GAP follow (the user, Dec 3-4 2026: "ep/gap i want it to send alerts as well", "whatever the buy is and how it
    works"): every stock on 1-EP/GAP that is not on 3-SETUPS (`skip`: those, and Launches / Launch laggards are left to
    alerts.py), followed by the Launches engine from its EP day (or the launch-size day the move started on, as 3-SETUPS
    does: s3_launch_day), with every buy point and trigger for the live alerts, as a 3-SETUPS name. While it is on
    1-EP/GAP (that list's own rules take it off: no ADR, 200 SMA or 62-session test here). LSCC Dec 3 2026 (EP day +18.1%
    on 4.2x, not on 3-SETUPS: no buy alert before this)"""
    rows = []
    for w in wl.get("lists", {}).get("1-EP/GAP", []):
        sym = w.get("symbol")
        a = A.get(sym)
        added = w.get("added") or w.get("section")
        if a is None or not added or sym in skip:
            continue
        st = a.st
        last = len(st.dates) - 1
        if st.dates[last] != today:
            continue
        i0 = max((k for k in range(last + 1) if st.dates[k] <= added), default=None)
        if i0 is None or i0 < 60:
            continue
        try:
            lk = s3_launch_day(a, i0)
            x = s3_read(a, i0, last, launch_k=lk, ep=True)
        except Exception as e:                   # one stock never stops the list
            print("ep follow", sym, repr(e))
            continue
        if x is None:
            continue
        sec, setup, f, bp, away_adr, c, adr, tight, z = x
        why = setup + (f" {fnum(bp)}" if bp and sec != "Triggered today" else "") \
            + (f", {away_adr:.1f} ADR away" if away_adr is not None and sec != "Triggered today" else "") \
            + (f" · tight ×{tight}" if tight >= 2 else "") + f" (1-EP/GAP {added})"
        live = {k: f.get(k) for k in S3_LIVE}
        live["gap_base_ok"] = gap_base_fields(a, last)["gap_base_ok"]
        rows.append(dict(symbol=sym, tv=w.get("tv"), section=sec, setup=setup, buy_point=fnum(bp) if bp else None,
                         away_adr=fnum(away_adr, 2) if away_adr is not None else None, adr_pct=fnum(adr, 2), why=why,
                         source="1-EP/GAP", added=added, stage=f.get("stage") or "", live=live))
    rows.sort(key=lambda r: r["symbol"])
    return rows


RES_SPANS = ((21, "1m"), (63, "3m"), (126, "6m"), (189, "9m"), (252, "52w"))
# broken support (the user, Nov 21 2026, VERX: "every day was trying to break that support, finally that day broke down
# really bad ... that's considered next big resistance for the ticker, that's why nov 5th it stalled at that number";
# "the way i see it 18.50-18.90 range was the support"). VERX: closes 18.55-20.71 from Nov 3 2025 to Feb 2 2026, the lows
# came down to the floor 5 separate times; Feb 3 2026 closed 15.87, -15.1% (4.2 ADRs) on 3.7x; the zone 18.55-18.89; the
# highs of Nov 5 2026 (18.53) and Nov 16 2026 (18.57) turned back at its bottom.
#   low_look   the breakdown day closes under the lowest close of this many sessions before it
#   drop_adr   and is down this many ADRs (the 20-day ADR of the day before) on rv x its 20-day average volume
#   range_adr  the range before it: back from the breakdown while the closes stay within this many ADRs of each other
#   min_len    and that range is at least this many sessions long
#   zone_adr   the zone: from the range's lowest close to this many ADRs over it
#   touch_adr  a test: a low inside the zone or within this many ADRs over it; tests are separate when gap+ sessions
#   tests      without one lie between them; the floor held this many separate tests
# Thicknesses fitted on VERX only (Claude's choice, to check on more of the user's charts)
BS = dict(low_look=40, drop_adr=1.5, rv=1.5, range_adr=4, min_len=20, zone_adr=0.5, touch_adr=0.25, gap=3, tests=3)


def broken_support(a, i):
    """the broken-support zones still overhead at bar i: [(zone low, zone high, range from, range to, breakdown day,
    tests)], lowest first. A zone is gone once a close is back over its top. A wick under the floor that closed back
    over it does not move the zone (VERX Jan 29 2026: low 18.13, close 18.70)"""
    st = a.st
    c, lo_, adr = st.c, st.l, st.adr
    n = BS["low_look"]
    out = []
    for k in range(n + 1, i + 1):
        ad = adr[k - 1]
        if not (ad > 0 and a.chg[k] <= -BS["drop_adr"] * ad and a.rv[k] >= BS["rv"] and c[k] < c[k - n:k].min()):
            continue
        i0, lc, hc = k - 1, c[k - 1], c[k - 1]
        while i0 > 0:                                        # the range before the breakdown
            nl, nh = min(lc, c[i0 - 1]), max(hc, c[i0 - 1])
            if nh > nl * (1 + BS["range_adr"] * ad / 100):
                break
            i0, lc, hc = i0 - 1, nl, nh
        if k - i0 < BS["min_len"]:
            continue
        zlo, zhi = float(lc), float(lc * (1 + BS["zone_adr"] * ad / 100))
        touch = lc * (1 + (BS["zone_adr"] + BS["touch_adr"]) * ad / 100)
        tests, last = 0, -99
        for j in range(i0, k):
            if lo_[j] <= touch:
                tests += j - last > BS["gap"]
                last = j
        if tests < BS["tests"] or (c[k + 1:i + 1] > zhi).any():
            continue                                         # not tested enough, or a close back over it since
        out.append((zlo, zhi, st.dates[i0], st.dates[k - 1], st.dates[k], int(tests)))
    out.sort()
    keep = []
    for z in out:                                            # two zones on the same floor: the later breakdown's
        if keep and z[0] <= keep[-1][1]:
            keep[-1] = max(keep[-1], z, key=lambda x: x[4])
        else:
            keep.append(z)
    return keep


def resistance(a, i, floor=None):
    """what the stock still has to clear overhead (your rule, Nov 2 2026; ranges, the 1-month high and broken support: the
    user, Nov 21 2026: "do as range for all", "yes add 1month", "if 1month and 3month same then it has to show
    1month/3month"). Each level is a RANGE: [label, top, bottom, ...], lowest first.
    Highs: the 1-, 3-, 6-, 9-month and 52-week highs, from the span's highest close (bottom) to its highest high (top),
    when the top is over the close and over the buy point (shown on its own); spans with the same range share one entry,
    their labels joined ("1m/3m").
    Broken support: ["bs", zone top, zone bottom, range from, range to, breakdown day, tests] (broken_support)"""
    st = a.st
    lo = max(float(st.c[i]), float(floor or 0)) * 1.005
    out, raw = [], []
    for n, lab in RES_SPANS:
        s = max(0, i - n + 1)
        hi, hc = float(st.h[s:i + 1].max()), float(st.c[s:i + 1].max())
        if hi <= lo:
            continue
        if raw and abs(hi / raw[-1][0] - 1) < 0.005 and abs(hc / raw[-1][1] - 1) < 0.005:
            out[-1][0] += "/" + lab
        else:
            raw.append((hi, hc))
            out.append([lab, round(hi, 2), round(hc, 2)])
    for zlo, zhi, d0, d1, dk, tests in broken_support(a, i):
        if zhi > lo:
            out.append(["bs", round(zhi, 2), round(zlo, 2), d0, d1, dk, tests])
    out.sort(key=lambda x: (x[2], x[1]))
    return out


# The resistance levels for the morning breakout boxes (the user, Nov 21 2026: "you are just adding new filter above 1m high /
# 3month / 6 / 9 / 52w / ath, and i choose which one, when other filters aligns with it it fires"; "it has to be true for
# couple situation.. stock can open up above 1month high, it would have to wait to breakout of orh to trigger.. at orh both
# states has to be true above the level and orh"). Every stock the scan loads, the levels overhead at this close (the same
# ranges as the Resistance column, without its buy-point floor), plus the ALL-TIME HIGH: the highest close to the highest high
# of the stock's whole history. The 2-year bars only reach 2 years back: older history comes from radar-data ath.json (radar/
# ath.py, read from Yahoo's full history every Saturday); a stock listed inside the 2 years has its whole history in the bars;
# any other stock without an ath.json row gets no ATH (never a 2-year high called the all-time high). The Resistance column
# itself is unchanged (the user: "here im only requesting we work on alerts").
# Each entry [label, top, bottom] ("1m/3m", "52w/ath", "ath"), a broken support ["bs", top, bottom, breakdown day].
RES_SPLIT = 0.02         # ath.json's reference close vs the bars' close that day: further off = a split since (rescale)


def ath_range(a, i, rec, young):
    """(top, bottom) of the all-time range at bar i, or None when the history older than the bars isn't known"""
    st = a.st
    top, bot = float(st.h[:i + 1].max()), float(st.c[:i + 1].max())
    if rec:
        hi, cl, ref_d, ref_c = rec.get("high"), rec.get("close"), rec.get("ref_date"), rec.get("ref_close")
        r = 1.0
        if ref_d and ref_c:
            k = int(np.searchsorted(st.dates, ref_d))
            if k < len(st.dates) and st.dates[k] == ref_d and st.c[k] > 0 and abs(st.c[k] / ref_c - 1) > RES_SPLIT:
                r = float(st.c[k]) / ref_c               # a split (or Yahoo re-based the history) since ath.json was read
        if hi and cl:
            return max(top, hi * r), max(bot, cl * r)
    return (top, bot) if young else None


def alert_levels(a, i, rec=None, young=False):
    """the levels overhead at bar i for the morning breakout alerts: [[label, top, bottom(, breakdown day)]], lowest first"""
    out = [x[:3] if x[0] != "bs" else ["bs", x[1], x[2], x[5]] for x in resistance(a, i)]
    at = ath_range(a, i, rec, young)
    if at:
        top, bot = at
        hs = [x for x in out if x[0] != "bs"]
        last = max(hs, key=lambda x: x[1]) if hs else None
        if last and abs(top / last[1] - 1) < 0.005 and abs(bot / last[2] - 1) < 0.005:
            last[0] += "/ath"
        elif top > float(a.st.c[i]) * 1.005:
            out.append(["ath", round(top, 2), round(bot, 2)])
    out.sort(key=lambda x: (x[2], x[1]))
    return out


def morning_filters(path):
    """the 📈 box's saved liquidity / price filters (alerts/morning.json; none = the defaults) for the evening report"""
    M = dict(price=5.0, mcap_b=0.7, avgvol_k=700.0, dvol_m=30.0, adr=4.0, low52=30.0, lists_only=False)
    try:
        d = json.load(open(path))
        for k in ("price", "mcap_b", "avgvol_k", "dvol_m", "adr", "low52"):
            if k in d and (d[k] is None or isinstance(d[k], (int, float))):
                M[k] = d[k]
        M["lists_only"] = d.get("lists_only") is True
    except Exception:
        pass
    return M


def trend_tag_close(a, i):
    """the Watchlist's trend tag at the close (docs/index.html trendTag): FULL TREND / NEW TREND / CAUTION / NO TREND"""
    st = a.st
    p, e10, e21, e50, s200 = float(st.c[i]), float(a.e10[i]), float(a.e21[i]), float(a.e50[i]), float(st.sma200[i])
    stack = e10 > e21 > e50
    full = stack and s200 == s200 and s200 > 0 and e50 > s200 and i > 0 and e50 > float(a.e50[i - 1])
    return "FULL TREND" if full and p > e21 else "NEW TREND" if p > e21 and p > e50 else "CAUTION" if stack else "NO TREND"


def write_dip(path, A, cal):
    """setups/dip.json: what the Watchlist's DIP list needs for every stock of the scan (the user, Nov 21 2026: "10 EMA above
    21 above 50, and a new 20-day high in the last 10 days; wait 5-9 trading days after that high for a dip; the close is the
    lowest of 7 days but still above the 21 EMA"; "from highest, meaning wick"; "whole market plus switch", "numbers from my
    morning box"). A row: [sessions since the highest HIGH of the last 21 sessions (0 = today, the newest on a tie), that high,
    its date, 1 when that day was a new 20-day high (over the highs of the 20 sessions before it), the last 15 closes].
    The page (docs/index.html dipRows) does the rest with the live price: the days of dip, the lowest close of N, the 21 EMA,
    the depth and the liquidity numbers. Nothing else reads this file"""
    today, rows = cal[-1], {}
    for s, a in A.items():
        st = a.st
        i = len(st.dates) - 1
        if st.dates[i] != today or i < 21:
            continue
        w = st.h[i - 20:i + 1]
        ago = int(np.argmax(w[::-1]))                    # the newest day on a tie
        m = i - ago
        hi = float(st.h[m])
        strict = int(m >= 20 and hi > float(st.h[m - 20:m].max()))
        rows[s] = [ago, fnum(hi, 4), st.dates[m], strict, [fnum(float(x), 4) for x in st.c[max(0, i - 14):i + 1]]]
    with open(path, "w") as f:
        json.dump(dict(date=today, made_at=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), rows=rows),
                  f, separators=(",", ":"))
    print(f"dip: {len(rows)} stocks, {sum(1 for r in rows.values() if r[3] and 5 <= r[0] <= 9)} with a 20-day high 5-9 sessions ago")


EP_DAYS_MAX = 20     # the "Days since EP" column shows the first 20 sessions after an EP (the user, Dec 7 2026: "i only need first 20 days")


def write_ep_days(path, A, cal, watchlist_path=None):
    """setups/ep_days.json: each stock's newest EP day of the last EP_DAYS_MAX sessions, for the portal's column "Days since EP"
    (the user, Dec 7 2026: "make me column, shows days since ep (if its premarket it has to count yesterday as well)", in the
    Pre-market tab, the pre-market scanner and the Watchlist; "do column"). An EP day = the 1-EP/GAP rule (scanner/screens.py
    EP-GAPUP-BREAKOUT or EP-UNDER-50: a gap over 5%, volume 2x+, a close up 5%+), on every stock of the scan, not only the
    ones still on the list; a stock on tonight's 1-EP/GAP list counts its list day too (a hand add: the EP day you chose), the
    newer of the two. rows: symbol -> [EP day, sessions from it to tonight's close (0 = tonight)]. The page adds 1 from the
    next morning (pre-market included: yesterday's EP reads 1) and shows nothing past EP_DAYS_MAX. A display only: no rule,
    buy point or alert reads it."""
    cfg = json.load(open(os.path.join(HERE, "settings.json")))
    today, rows = cal[-1], {}
    eplist = {}
    try:
        if watchlist_path:
            eplist = {r["symbol"]: r.get("added") for r in (json.load(open(watchlist_path)).get("lists") or {}).get("1-EP/GAP") or []}
    except Exception as e:
        print("ep days: 1-EP/GAP not read:", repr(e))
    for s, a in A.items():
        st = a.st
        i = len(st.dates) - 1
        if st.dates[i] != today or i < 2:
            continue
        j = next((q for q in range(i, max(i - EP_DAYS_MAX, 1) - 1, -1)
                  if {"EP-GAPUP-BREAKOUT", "EP-UNDER-50"} & set(st.screens(q, cfg))), None)
        jl = st.pos.get(eplist.get(s)) if s in eplist else None
        if jl is not None and i - jl <= EP_DAYS_MAX and (j is None or jl > j):
            j = jl
        if j is not None:
            rows[s] = [st.dates[j], i - j]
    with open(path, "w") as f:
        json.dump({"date": today, "max_days": EP_DAYS_MAX, "rows": rows}, f, separators=(",", ":"))
    print("ep days:", len(rows), "stocks with an EP in the last", EP_DAYS_MAX, "sessions")


def write_ep_pullback(path, A, cal, stocks_path, alerts_path=None, watchlist_path=None):
    """setups/ep_pullback.json: tomorrow's EP pullbacks (the user, Nov 23 2026: "show this live, this 10 EMA and 21 EMA things
    as they happen"; the full evening list is the plan, the Watchlist's live view the "watch now"). For each stock its newest
    EP day (the 1-EP/GAP rule: scanner/screens.py EP-GAPUP-BREAKOUT, a gap of at most max_gap_pct if set, no biotech / pharma) of
    the last e21_max_sessions sessions, and for each play the level tomorrow's touch is read against (the EMA at tonight's
    close) and its status:
      wait    tomorrow can be its first touch: the 10 EMA within e10_max_sessions of the EP day with no close more than
              e10_floor_adr ADRs (the 20-day ADR on the EP day) under its close and no trade under its low (the user, Dec 2
              2026: LFTO Nov 25); the 21 EMA within e21_max_sessions with no trade under its low; the EMA rising
      flat    as wait, but the EMA is not rising tonight: a touch tomorrow is no trade (the study's rule)
      used    the first touch came (touched = its date): one try per EP and EMA
      out     the guard broke (10 EMA: a close under the floor or a trade under the EP day's low; 21 EMA: a trade under the
              EP day's low)
      late    past the sessions limit without a touch
    The gap retest (row pgr; the user, Dec 3 2026, ZS: EP Nov 23, retested Nov 25; Dec 5 2026): the zone = radar/epp.py base_zone
    (the 1-month base when the EP day opened over its high, else the highest unfilled gap-down area of the 21 sessions before
    under the open, else none); the first touch (a low within 0.25 ADR, at most 1%, over its top, or under it) within
    e21_max_sessions, the touch day and its next morning (cont), then used; out once a daily close from the EP day on is under
    the top (closed_under) or a later day opens at or under it (opened_under: a new EP is needed). The BUY is
    the 5-minute candle rule in radar/epp.py check_zone5 (the same as the gap-day retest).
    The stocks: the whole scan (each stock's newest EP day by the rule) AND every stock on tonight's 1-EP/GAP list
    (watchlist_path, setups/latest.json; its EP day = the list's 'added', a stock you added by hand with the date you chose),
    the user Dec 2 2026: "do ep pullback scans ep/gap list? it has to, it doesnt mean it has to take any, it has its own
    rules". The newer of the two EP days counts; then this list's own rules decide (row `src`: "1-EP/GAP" or "scan").
    Only stocks with a play waiting, or touched today (for tonight's list), are written. radar/epp.py has the intraday rule
    (READY / BUY), radar/alerts.py find_epp the live alerts, docs/index.html the Watchlist's EP PULLBACKS.
    bought: today's BUY alerts (alerts_path, radar-data alerts.json) and the earlier ones from the last file, followed to the
    exit with the daily bars: stopped (a low under the stop; on the buy day a low under the day's low at the buy), 1/3 sold
    at +first_sale_pct % (from the day after the buy: the daily bar doesn't say whether the buy day's high came after the
    buy), then the stop at the buy price, the rest out on a close under the 21 EMA (from session 6 without the sale). A closed
    trade stays 5 sessions"""
    cfg = json.load(open(os.path.join(HERE, "settings.json")))
    P = dict(e10_max_sessions=10, e10_floor_adr=1.25, e21_max_sessions=30, max_gap_pct=None, skip_industries=["Biotechnology", "Pharmaceuticals"],
             near_adr=0.75, near_pct=3, first_sale_pct=10)
    P.update({k: v for k, v in (cfg.get("ep_pullback") or {}).items() if not k.startswith("_")})
    X = cfg["screeners"]["EP-GAPUP-BREAKOUT"]
    try:
        S = {r["symbol"]: r for r in json.load(open(stocks_path))} if stocks_path else {}
    except Exception:
        S = {}
    skip = set(P["skip_industries"] or [])
    sys.path.insert(0, os.path.join(os.path.dirname(HERE), "radar"))
    import epp                                            # radar/epp.py: the 21 EMA play's tolerance (TOL21)
    n10, n21, fl = int(P["e10_max_sessions"]), int(P["e21_max_sessions"]), float(P["e10_floor_adr"])
    gmax = P.get("max_gap_pct")
    today, rows = cal[-1], {}
    eplist, why_not = {}, {}                              # 1-EP/GAP: symbol -> its EP day; why a list stock is not written
    try:
        if watchlist_path:
            eplist = {r["symbol"]: r.get("added") for r in (json.load(open(watchlist_path)).get("lists") or {}).get("1-EP/GAP") or []}
    except Exception as e:
        print("ep pullback: 1-EP/GAP not read:", repr(e))
    for s, a in A.items():
        st = a.st
        i = len(st.dates) - 1
        if st.dates[i] != today or i < 40:
            continue
        if (S.get(s) or {}).get("industry") in skip:
            if s in eplist:
                why_not[s] = (S.get(s) or {}).get("industry", "") + " (left out)"
            continue
        j, gap = None, None
        for q in range(i, max(i - n21, 1), -1):          # the newest EP day: tomorrow is 1 to n21 sessions after it
            g = 100 * (st.o[q] / st.c[q - 1] - 1)
            if X["gap_pct"] < g and (gmax is None or g <= gmax) and "EP-GAPUP-BREAKOUT" in st.screens(q, cfg):
                j, gap = q, g
                break
        src = "scan"
        jl = st.pos.get(eplist.get(s)) if s in eplist else None
        if jl is not None and jl > max(i - n21, 1) and (j is None or jl > j):     # the 1-EP/GAP list's EP day (newer, or the only one)
            j, gap, src = jl, 100 * (st.o[jl] / st.c[jl - 1] - 1), "1-EP/GAP"
        elif jl is not None and jl == j:
            src = "1-EP/GAP"
        if j is None:
            if s in eplist:
                why_not[s] = f"its EP day {eplist.get(s)} is more than {n21} sessions ago" if eplist.get(s) in st.pos else f"its EP day {eplist.get(s)} is not in the bars"
            continue
        C0, L0, days = float(st.c[j]), float(st.l[j]), i + 1 - j
        # the gap (21 EMA play, the user Dec 2 2026): the line = the close before the EP day (under it the gap filled: off); the
        # zone = that day's high down to its body top (capped at the EP day's low: BSP Nov 23 2026 opened under Nov 20's high)
        PC, GB = float(st.c[j - 1]), float(max(st.o[j - 1], st.c[j - 1]))
        GT = max(GB, min(float(st.h[j - 1]), L0))
        adr0 = float(st.adr[j]) if st.adr[j] > 0 else 5.0       # the 20-day ADR on the EP day, fixed for this EP
        floor = C0 * (1 - fl * adr0 / 100)

        def touch(em):
            return next((q for q in range(j + 1, i + 1) if st.l[q] <= em[q - 1]), None)

        def touch21(q):                                  # the 21 EMA play's touch (the user, Dec 2 2026): within TOL21 % or in the gap zone
            return st.l[q] <= a.e21[q - 1] * (1 + epp.TOL21 / 100) or st.l[q] <= GT

        plays = {}
        for name, em, lim in (("p10", a.e10, n10), ("p21", a.e21, n21)):
            p = dict(level=fnum(em[i], 4), up=bool(em[i] > em[i - 1]))
            if name == "p10":
                t = touch(em)
                p["floor"] = fnum(floor, 4)
            else:
                # the 21 EMA play (the user, Dec 2 2026: "we do only ... 1st touch 21 ema"): the first touch day and its next
                # morning (the continuation: DLTR Dec 1 3:45 PM, Dec 2 9:45 AM), then used; off once the gap filled (a trade
                # under the close before the EP day) or past the sessions limit
                t = None
                tt = [q for q in range(j + 1, i + 1) if touch21(q)]
                if tt:
                    p["first_touch"] = st.dates[tt[0]]
                    p["tlow"] = fnum(float(st.l[tt[0]:i + 1].min()), 4)   # the stop of a next-morning buy: the lowest low since the first touch
                    if i == tt[0]:                                        # touched today: tomorrow is the continuation morning
                        p["cont"] = dict(date=st.dates[i], level=fnum(em[i - 1], 4))
                    else:                                                 # the next morning has passed
                        t = tt[0] + 1
                p.update(tol=fnum(em[i] * (1 + epp.TOL21 / 100), 4))
                if abs(1 - GT / float(em[i])) * 100 <= epp.TOL21:          # the 21 EMA and the gap top within 1%: a confluence
                    p["conf"] = True                                      # (the user, Dec 2 2026, REZI Nov 20: 21 EMA 20.19, gap top 19.99)
            if t is not None:
                p.update(status="used", touched=st.dates[t])
            elif days > lim:
                p["status"] = "late"
            elif name == "p10" and i > j and (float(st.c[j + 1:i + 1].min()) < floor or float(st.l[j + 1:i + 1].min()) < L0):
                p["status"] = "out"
            elif name == "p21" and i > j and float(st.l[j + 1:i + 1].min()) < PC:
                p["status"] = "out"
            else:
                p["status"] = "wait" if p["up"] else "flat"
            plays[name] = p
        # the gap retest (the user, Dec 3 2026, ZS Nov 23-25; Dec 5 2026, BOX Dec 2-3, PD Dec 4): the zone the EP day gapped over
        # (radar/epp.py base_zone): the 1-month base (highest close - highest high of the 21 sessions before it) when the EP day
        # opened over its high, else the highest unfilled gap-down area of those sessions under the open (ZS: $216.62-220.07, the
        # Nov 5 gap down), else none ("lowest is 1 month base"). A touch = a low within 0.25 ADR (the EP day's), at most 1%, over
        # the zone's top (epp.touch_line); the first touch day and its next morning, then used; out once a day from the EP day on
        # CLOSES under the top ("if any day closes below previous base high, it has to automatically block this trade") or a day
        # after it OPENS at or under it ("retest days have to open above the gap, otherwise its not valid"); late after n21 sessions
        zs = [dict(name=z_[2], hi=z_[0], hc=z_[1]) for z_ in epp.base_zone(
            float(st.o[j]), float(st.h[max(0, j - 21):j].max()), float(st.c[max(0, j - 21):j].max()),
            epp.gap_windows(st.o, st.h, st.l, st.c, st.dates, j - 1) if j >= 22 else [], adr0)]
        for z in zs:
            LV, tolg = z["hi"], epp.touch_line(z["hi"], adr0)
            p, t = dict(name=z["name"], level=fnum(LV, 4), hc=fnum(z["hc"], 4), up=True, tol=fnum(tolg, 4)), None
            tt = [q for q in range(j + 1, i + 1) if st.l[q] <= tolg]
            if tt:
                p["first_touch"] = st.dates[tt[0]]
                p["tlow"] = fnum(float(st.l[tt[0]:i + 1].min()), 4)
                if i == tt[0]:
                    p["cont"] = dict(date=st.dates[i], level=fnum(LV, 4))
                else:
                    t = tt[0] + 1
            cu = next((q for q in range(j, i + 1) if st.c[q] < LV), None)
            ou = next((q for q in range(j + 1, i + 1) if st.o[q] <= LV), None)
            if cu is not None or ou is not None:
                p.update(status="out", **({"closed_under": st.dates[cu]} if cu is not None else {}),
                         **({"opened_under": st.dates[ou]} if ou is not None else {}))
            elif t is not None:
                p.update(status="used", touched=st.dates[t])
            elif days > n21:
                p["status"] = "late"
            else:
                p["status"] = "wait"
            z.update(p)
        if zs:
            # the row the page reads: the higher zone still waiting (or touched today), else the first; its zones in "zones"
            live_ = [z for z in zs if z["status"] == "wait" or z.get("touched") == today]
            top_ = max(live_ or zs, key=lambda z: z["hi"])
            plays["pgr"] = dict({k: v for k, v in top_.items() if k not in ("hi",)},
                                zones=[{k: v for k, v in z.items() if k != "hi"} for z in zs])
        if not any(p["status"] in ("wait", "flat") or p.get("touched") == today for p in plays.values()):
            if s in eplist:
                why_not[s] = "10 EMA " + plays["p10"]["status"] + ", 21 EMA " + plays["p21"]["status"] + \
                    (", gap retest " + plays["pgr"]["status"] if "pgr" in plays else ", no gap retest (no zone: opened under its 1-month high, no gap-down area under the open)")
            continue
        r_ = S.get(s) or {}
        rows[s] = dict(ep=st.dates[j], c0=fnum(C0, 4), l0=fnum(L0, 4), pc=fnum(PC, 4), gt=fnum(GT, 4), gb=fnum(GB, 4),
                       gap=fnum(gap, 1), days=days, close=fnum(float(st.c[i]), 4),
                       tv=r_.get("tv_symbol"), adr=fnum(r_.get("adr_20"), 1), adr0=fnum(adr0, 2), src=src, **plays)
    for s in eplist:
        if s not in rows and s not in why_not:
            why_not[s] = "not in tonight's scan data"
    print(f"ep pullback: {len(rows)} stocks; 1-EP/GAP {len(eplist)} checked, {sum(1 for s in eplist if s in rows)} on the list;",
          "not taken:", "; ".join(f"{s} ({w})" for s, w in sorted(why_not.items())))
    print("ep pullback taken:", "; ".join(f"{s} EP {r['ep']} from {r['src']}: 10 EMA {r['p10']['status']}, 21 EMA {r['p21']['status']}"
                                          + (f", gap retest {r['pgr']['status']}" if 'pgr' in r else '')
                                          for s, r in sorted(rows.items())))
    bought = ep_bought(path, A, today, alerts_path, float(P["first_sale_pct"]), S)
    with open(path, "w") as f:
        json.dump(dict(date=today, made_at=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), rules=P, rows=rows,
                       bought=bought), f, separators=(",", ":"))
    print(f"ep pullbacks: {len(bought)} bought followed, {len(rows)} stocks, {sum(1 for r in rows.values() if r['p10']['status'] == 'wait')} waiting for the 10 EMA, "
          f"{sum(1 for r in rows.values() if r['p21']['status'] == 'wait')} for the 21 EMA, "
          f"{sum(1 for r in rows.values() if (r.get('pgr') or {}).get('status') == 'wait')} for the gap retest")


def ep_bought(path, A, today, alerts_path, first_pct, S):
    """the EP pullback buys followed to their exit (write_ep_pullback): the last file's, plus today's BUY alerts"""
    try:
        prev = json.load(open(path)).get("bought") or []
    except Exception:
        prev = []
    new = []
    try:
        al = json.load(open(alerts_path)) if alerts_path else {}
        if al.get("date") == today:
            for it in al.get("items") or []:
                m = re.match(r"^(.+):epb(10|21|gr)$", it.get("key", ""))
                px = re.search(r"\$([\d,.]+)\s*$", it.get("title", ""))
                sp = re.search(r"stop \$([\d,.]+)", it.get("msg", ""))
                if m and px and sp:
                    new.append(dict(symbol=m.group(1), play=m.group(2), date=today, time=it.get("time"),
                                    entry=float(px.group(1).replace(",", "")), stop0=float(sp.group(1).replace(",", ""))))
    except Exception as e:
        print("ep pullback alerts not read:", repr(e))
    seen = {(b["symbol"], b["play"], b["date"]) for b in prev}
    out = []
    for b in prev + [b for b in new if (b["symbol"], b["play"], b["date"]) not in seen]:
        a = A.get(b["symbol"])
        if a is None or b["date"] not in a.st.pos or b["entry"] <= b["stop0"]:
            continue
        st, k0 = a.st, a.st.pos[b["date"]]
        i = len(st.dates) - 1
        E, s0 = b["entry"], b["stop0"]
        target, stop, took, pnl, p, first, status, exit_d = E * (1 + first_pct / 100), s0, False, 0.0, 1.0, None, "open", None
        if st.l[k0] < s0:                                # the buy day's low went under the low at the buy: stopped
            pnl, p, status, exit_d = s0 - E, 0.0, "stopped", b["date"]
        else:
            for k in range(k0 + 1, i + 1):
                o, h, l, c = float(st.o[k]), float(st.h[k]), float(st.l[k]), float(st.c[k])
                if l <= stop:
                    pnl, p, status, exit_d = pnl + p * (min(o, stop) - E), 0.0, "breakeven stop" if took else "stopped", st.dates[k]
                    break
                if not took and h >= target:
                    pnl, p, took, stop, first = pnl + (1 / 3) * (max(o, target) - E), p - 1 / 3, True, max(stop, E), st.dates[k]
                if (took or k - k0 > 5) and c < a.e21[k]:
                    pnl, p, status, exit_d = pnl + p * (c - E), 0.0, "out on a close under the 21 EMA", st.dates[k]
                    break
        if p > 0:
            status = "open, 1/3 sold" if took else "open"
            r = (pnl + p * (float(st.c[i]) - E)) / (E - s0)
        else:
            r = pnl / (E - s0)
            if i - st.pos[exit_d] > 5:
                continue                                 # closed more than 5 sessions ago
        out.append(dict(symbol=b["symbol"], play=b["play"], date=b["date"], time=b.get("time"), entry=b["entry"], stop0=s0, stop=fnum(stop, 4),
                        first=first, status=status, exit=exit_d, r=fnum(r, 2), tv=(S.get(b["symbol"]) or {}).get("tv_symbol")))
    return out


def write_resistance(path, A, cal, stocks_path, list_syms, morning_path):
    """setups/resistance.json: every current stock's levels for tomorrow's alerts, and tonight's report of the levels the
    day broke, closed inside, or tested and closed back under (the user, Nov 21 2026: "i dont need inside alerts for morning
    breakouts, it could be silent and end of day report so i review it"; "so end of day your report have broke out ones,
    inside day, and rejected ones"). The report: today's bar against the levels overhead at yesterday's close; the 📈 box's
    liquidity and price filters (price, market cap, average volume, $ volume, ADR, 52-week low, only my lists), no trend
    boxes, no opening range"""
    today = cal[-1]
    try:
        ath = json.load(open(os.path.join(os.path.dirname(stocks_path or ""), "ath.json")))
    except Exception:
        ath = {}
    AR = ath.get("rows") or {}
    M = morning_filters(morning_path)
    levels, rep = {}, {"broke": [], "inside": [], "rejected": []}
    for s, a in A.items():
        st = a.st
        i = len(st.dates) - 1
        if st.dates[i] != today or i < 21:
            continue
        young = st.dates[0] > cal[5]
        lv = alert_levels(a, i, AR.get(s), young)
        if lv:
            levels[s] = lv
        c, v = st.c, st.v
        av, dv = float(v[i - 20:i].mean()), float(np.dot(c[i - 20:i], v[i - 20:i])) / 20 / 1e6
        lo52 = float(st.l[max(0, i - 251):i + 1].min())
        mc = (getattr(st, "mcap", None) or 0) / 1e9
        if ((M["price"] is not None and c[i] < M["price"]) or (M["mcap_b"] is not None and mc < M["mcap_b"])
                or (M["avgvol_k"] is not None and av < M["avgvol_k"] * 1000) or (M["dvol_m"] is not None and dv < M["dvol_m"])
                or (M["adr"] is not None and st.adr[i - 1] < M["adr"]) or (M["low52"] is not None and c[i] < lo52 * (1 + M["low52"] / 100))
                or (M["lists_only"] and s not in list_syms)):
            continue
        prev = alert_levels(a, i - 1, AR.get(s), young)
        if not prev:
            continue
        row = lambda ls: dict(symbol=s, tv=run.tv_symbol(s, st.exchange), close=fnum(c[i]), high=fnum(st.h[i]),
                              chg_pct=fnum(a.chg[i], 1), rel_vol=fnum(a.rv[i], 2), trend=trend_tag_close(a, i), levels=ls)
        g = {"broke": [x for x in prev if c[i] > x[1]], "inside": [x for x in prev if x[2] <= c[i] <= x[1]],
             "rejected": [x for x in prev if st.h[i] >= x[2] and c[i] < x[2]]}
        for k, ls in g.items():
            if ls:
                rep[k].append(row(ls))
    for k in rep:
        rep[k].sort(key=lambda r: -(r["chg_pct"] or 0))
    doc = dict(date=today, made_at=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
               ath_saved_at=ath.get("saved_at"), filters=M, levels=levels, report=rep)
    with open(path, "w") as f:
        json.dump(doc, f, separators=(",", ":"))
    print(f"resistance: levels for {len(levels)} stocks ({sum(1 for v in levels.values() for x in v if 'ath' in x[0])} with an ATH overhead, "
          f"ath.json {'rows ' + str(len(AR)) if AR else 'missing'}); report {', '.join(f'{k} {len(v)}' for k, v in rep.items())}")


def write_watchlist(rows, wl_path, wl):
    """the new 3-SETUPS into the Watchlist's files: latest.json, the day's history file, the TradingView import file and
    the README (run.py builds the other three lists before this)"""
    wl["lists"]["3-SETUPS"] = rows
    wl["counts"]["3-SETUPS"] = len(rows)
    for lst in list(wl["lists"].values()) + [wl.get("gap_base") or []]:    # the overhead highs, on every list (and GOB, its own key)
        for r in lst:
            a = RES_A.get(r.get("symbol"))
            if a is not None:
                r["resistance"] = resistance(a, len(a.st.dates) - 1, r.get("buy_point"))
    json.dump(wl, open(wl_path, "w"), indent=1)
    out = os.path.dirname(wl_path)
    hp = os.path.join(out, "history", wl["date"] + ".json")
    if os.path.exists(hp):
        h = json.load(open(hp))
        h["setups"] = rows
        h.setdefault("lists", {})["3-SETUPS"] = [r["symbol"] for r in rows]
        h.setdefault("counts", {})["3-SETUPS"] = len(rows)
        json.dump(h, open(hp, "w"), separators=(",", ":"))
    lines = []
    for sec in S3_SECTIONS:
        tv = [r["tv"] for r in rows if r["section"] == sec]
        if tv:
            lines += ["###" + sec] + tv
    os.makedirs(os.path.join(out, "tradingview"), exist_ok=True)
    open(os.path.join(out, "tradingview", "3-SETUPS.txt"), "w").write("\n".join(lines) + "\n")
    try:
        open(os.path.join(out, "README.md"), "w").write(run.summary_md(wl))
    except Exception as e:                              # the README is a convenience: never fail the scan on it
        print("README not rewritten:", e)


def flat_touches_near(a, i, top, look=45, tol=1.5, need=3):
    """the base high as a ceiling the stock keeps coming back to (the user, Dec 1 2026: "both cohr and powl is flat base",
    "cohrs 29th 11th and yesterdya was the touch same range high zone"): the highs of the last `look` sessions that came
    within tol % of the top, on either side. Days in a row in the zone are one touch (its highest high); a high that
    trades through the zone ends the count, and the way down through the zone is no touch (the ceiling starts once it has
    traded under it). COHR at the Nov 30 2026 close, top 245.73: Oct 21 243.64, Oct 29 246.90, Nov 11 245.73, Nov 30
    247.36 = 4 (the user named the last 3); POWL, top 166.44: Nov 3 166.44, Nov 19 165.61, Nov 23 165.73, Nov 30
    165.75 = 4. `need`+ touches -> dict(n, lo, hi, since), else None. Since Dec 29 2026 only the status read "flat-top base
    (an ascending triangle)" counts this way (the user, Dec 2 2026, SIBN: unchanged); the alerts' FLAT BASE tag counts
    the touches of the user's zone: flat_touches below"""
    st = a.st
    z0, z1 = top * (1 - tol / 100), top * (1 + tol / 100)
    t, inz, under = [], False, True                     # under: it has traded under the zone since it last traded through it
    for k in range(max(0, i - look + 1), i + 1):
        h = float(st.h[k])
        if h > z1:
            t, inz, under = [], False, False
        elif h >= z0:
            if not under:                               # still on its way down through the zone (COHR Oct 16-19 2026): no touch
                continue
            if inz:
                if h > t[-1][1]:
                    t[-1] = (k, h)
            else:
                t.append((k, h))
            inz = True
        else:
            inz, under = False, True
    if len(t) < need:
        return None
    return dict(n=len(t), lo=fnum(min(h for _, h in t)), hi=fnum(max(h for _, h in t)), since=st.dates[t[0][0]])


def flat_touches(a, i, top, look=45, tol=1.5, need=3):
    """the FLAT BASE: the base high as a ceiling the stock keeps coming back to (the user, Dec 1 2026: "both cohr and powl is
    flat base"; Dec 29 2026, FRVO, LFTO, QNT: "zone means highest close and highest high area", "it means 3 touches to the
    zone"). The base = the last `look` sessions since the stock last traded through the top (a high more than tol % over it).
    The user's rule since Jan 1 2027 (BB Dec 1 and Dec 17 2026):
    - The 1st and the 2nd touch, with a real pullback between them (a low 1 ADR+ under the zone's bottom), form the ZONE: from
      the highest close up to the 2nd touch, to the base's highest high. Its bottom is then LOCKED, later closes don't move it
      (before, it was the highest close of the whole base: BB's Dec 16 close 11.44 lifted it over the Dec 8-9 touch, and the
      Dec 17 breakout had no tag). It locks only once the base has traded within tol % of its top, so an old lower area
      does not become the zone. Visits before that first real pullback are all the 1st touch.
    - A touch = a high that reaches the zone; days in a row are one touch (its highest high); the way down through the zone,
      right after it traded through the top, is no touch. From the 3rd on a visit counts with or without a real pullback
      before it (QNT Dec 17 2026, the 4th).
    - ASCENDING TRIANGLE = every counted low higher than the one before: the lowest low before the 1st touch, the low of each
      real pullback between two touches, and of the one after the last touch (BB at the Nov 30 2026 close: 7.96, 7.99, then
      7.71 on Nov 20: a lower low, a flat base and no triangle).
    `need`+ touches -> dict(n, lo, hi, since, dates, close_hi, lows, touch_today, next_lows), else None: lo / hi = the lowest and
    highest touch high, dates = each touch's day, close_hi = the zone's bottom, lows = the rising lows or None, touch_today =
    day i is a touch day, next_lows = the same lows, read by the touch alert (radar/alerts.py find_flat_touch: the 3rd touch
    on; the user, Dec 30 2026, QNT). A tag and a heads-up for the alerts only: no buy point, pattern name or list changes.
    BB Dec 16 2026: 11.12-11.59; Dec 3, Dec 8-9, Dec 15-16; 10.19, 10.30. FRVO Dec 14: 12.94-13.28; Nov 11, Dec 2-3, Dec 14;
    8.40, 11.28. LFTO Dec 11: 26.21-27.49; Nov 27, Dec 2, Dec 4, Dec 8-11; 22.99. QNT Dec 17: 56.15-62.61; Dec 3-4, Dec 9, Dec
    15, Dec 17; 46.26, 47.78. COHR Nov 30: 239.59-247.36, 5 touches, lows not rising"""
    st = a.st
    lo = max(0, i - look + 1)
    r2 = lambda x: round(float(x), 2)
    through = [k for k in range(lo, i + 1) if float(st.h[k]) > top * (1 + tol / 100)]
    days = list(range(through[-1] + 1 if through else lo, i + 1))

    def visits(ds, bot):                                # the days in a row with a high in the zone
        out, cur = [], None
        for k in ds:
            if r2(st.h[k]) >= bot:
                if cur is None:
                    cur = []
                    out.append(cur)
                cur.append(k)
            else:
                cur = None
        return out

    def pullback(k0, k1, bot, adr):                     # the low between two bars (both left out), None when it is no real pullback
        m = min((float(st.l[k]) for k in range(k0 + 1, k1)), default=None)
        return m if m is not None and m <= bot * (1 - adr / 100) else None

    runs, bot, lock = [], 0.0, None
    while days:
        bot, high, lock = 0.0, 0.0, None
        for n, k in enumerate(days):                    # day by day, until the 2nd touch locks the bottom
            bot, high = max(bot, r2(st.c[k])), max(high, float(st.h[k]))
            if high < top / (1 + tol / 100) or r2(st.h[k]) < bot:
                continue
            v = visits(days[:n + 1], bot)
            if any(pullback(x[-1], y[0], bot, _adr(st, k)) is not None for x, y in zip(v, v[1:])):
                lock = k
                break
        runs = visits(days, bot)
        if through and runs and runs[0][0] == days[0]:   # still on its way down through the zone (COHR Oct 16-19 2026)
            days = days[len(runs[0]):]
            continue
        break
    if not days or lock is None:                        # no zone formed yet
        return None
    touches = [runs[0]]
    for v in runs[1:]:                                  # the visits before the first real pullback are all the 1st touch
        if len(touches) == 1 and pullback(touches[0][-1], v[0], bot, _adr(st, lock)) is None:
            touches[0] = touches[0] + v
        else:
            touches.append(v)
    if len(touches) < need:
        return None
    t = [max(v, key=lambda k: float(st.h[k])) for v in touches]
    adr = _adr(st, i)
    lows = [min(float(st.l[k]) for k in range(days[0], touches[0][0]))] if touches[0][0] > days[0] else []
    n0 = len(lows)
    today = touches[-1][-1] == i
    for k0, k1 in [(x[-1], y[0]) for x, y in zip(touches, touches[1:])] + ([] if today else [(touches[-1][-1], i + 1)]):
        m = pullback(k0, k1, bot, adr)
        if m is not None:
            lows.append(m)
    rising = len(lows) - n0 >= 1 and len(lows) >= 2 and all(y > x for x, y in zip(lows, lows[1:]))
    lows = [fnum(x) for x in lows] if rising else None
    return dict(n=len(t), lo=fnum(min(float(st.h[k]) for k in t)), hi=fnum(max(float(st.h[k]) for k in t)), since=st.dates[t[0]],
                dates=[st.dates[k] for k in t], close_hi=fnum(bot), lows=lows, touch_today=bool(today), next_lows=lows)


def flat_shelf(a, i, level, look=45, tol=1.5, need=3):
    """a LOWER FLAT ZONE inside the base: an ascending triangle under an older, higher base high (the user, Dec 31 2026, NTSK Sep
    14 2026: the base high 16.58 of Aug 14 had one touch, the flat zone under it four, so the breakout alert came at
    16.59 and not at 15.64). `level` = the base high (gap_base_level). The candidates = the highs since then that no later
    session traded over, each more than tol % under the level; the highest one that passes is the zone's top. The days = the
    last `look` sessions since the stock last traded more than tol % over that top; the zone = their highest close up to the
    top. A touch = a high in the zone, and the user's rule for a NEW touch: a real pullback in between, 1 ADR+ under the
    zone's bottom, with a higher low than the one before ("between 3rd touch and 2nd touch needs to make bases higher
    low which happened on 2nd september"); without one it is still the same touch ("27-31st considered as 2nd touch").
    The days right after the high count too ("17/18th is 1st touch"). `need`+ touches, every low higher than the one
    before, the low since the last touch included. A buy point of its own (radar/alerts.py find_flat_shelf); it changes no
    buy point, pattern name, status or list. NTSK at the Sep 11 2026 close: zone 15.37-15.64; Aug 17-18, Aug 27-31, Sep 3,
    Sep 10 = 4; lows 13.14, 13.26, 13.31. dict(n, top, close_hi, dates, lows) or None"""
    st = a.st
    lo = max(0, i - look + 1)
    r2 = lambda x: round(float(x), 2)
    h, hi, tops = st.h, 0.0, []
    for k in range(i, lo - 1, -1):                      # backwards: each high over every later one
        if float(h[k]) > hi:
            hi = float(h[k])
            tops.append(hi)
    for top in reversed(tops):                          # the highest first
        if top * (1 + tol / 100) >= level:
            continue
        through = [k for k in range(lo, i + 1) if float(h[k]) > top * (1 + tol / 100)]
        days = range(through[-1] + 1 if through else lo, i + 1)
        if r2(max(float(h[k]) for k in days)) > r2(top):
            continue                                    # an earlier high a little over it is the zone's top
        bot = max(r2(st.c[k]) for k in days)
        need_low = bot * (1 - _adr(st, i) / 100)
        runs, lows = [], []
        for k in days:
            if r2(h[k]) < bot:
                continue
            m = min((float(st.l[q]) for q in range(runs[-1][-1] + 1, k)), default=None) if runs else None
            if runs and (m is None or m > need_low):
                runs[-1].append(k)
            else:
                if runs:
                    lows.append(m)
                runs.append([k])
        if len(runs) < need:
            continue
        since = min((float(st.l[q]) for q in range(runs[-1][-1] + 1, i + 1)), default=None)
        chk = lows + ([since] if since is not None and since <= need_low else [])
        if not all(y > x for x, y in zip(chk, chk[1:])):
            continue
        return dict(n=len(runs), top=fnum(top), close_hi=fnum(bot), lows=[fnum(x) for x in lows],
                    dates=[st.dates[r_[0]] if len(r_) == 1 else f"{st.dates[r_[0]]}/{st.dates[r_[-1]]}" for r_ in runs])
    return None


def flat_top(a, i, look=None):
    """the FLAT TOP at the close of day i (the user, Dec 6 2026, PTRN: "that purple zone is the retest zone, wick is way
    disconnected from base"): 3+ tries (L flat_need) of the same ceiling INSIDE THE BASE. The base starts at its high, the
    day the advance ended (the highest high of the last 45 sessions, L flat_look): the days before it are the advance, not
    the base (the user, Dec 7 2026: "12 November was advancing ... from November 5th all the way to November 12th", "inside the
    base from November 16 all the way to November 30th"; counting from 45 days back took Sep 11 / Sep 22 2026, an older base,
    and the Nov 11 advance day for 3 tries of 20.74 and called the Nov 12 gap a flat top breakout). A LONE WICK is left out
    whole (the whole candle): the base's high day poked more than 0.25 ADR over every high after it, closed back at or under
    them and was never tried again (PTRN Nov 12 2026: H 22.19, O 21.09, C 20.95); the base then starts the day after it.
    The ceiling = the highest high of the base; a try = a high within 0.25 ADR of it (L flat_try_adr, ADRs not %: the ADR of
    day i); days in a row in that zone are one try (as flat_touches), the base's first day included. The BAND = the tries'
    highest close (bottom) to their highest high (top). PTRN at the Nov 30 2026 close (ADR 5.97%: the zone 20.69-21.00): Nov
    13-16, Nov 18-19, Nov 23-24 = 3 tries, band 20.71 (Nov 23 close) - 21.00 (Nov 13). Only while the close is at or under
    the band top (the breakout is the trade over it: radar/alerts.py find_flat_top). dict(n, bottom, top, tries, wick,
    wick_high, base_from) or None"""
    st = a.st
    look = look or L["flat_look"]
    lo = max(0, i - look + 1)
    if i - lo < 5:
        return None
    adr = _adr(st, i)
    h = st.h
    ks = lo + int(np.argmax(h[lo:i + 1]))               # the base's high: the end of the advance
    if ks >= i:
        return None
    wick = None
    h2 = float(h[ks + 1:i + 1].max())
    if h[ks] > h2 * (1 + L["flat_try_adr"] * adr / 100) and st.c[ks] <= h2:
        wick = ks                                       # the lone wick: left out whole, the base from the day after
    days = list(range(ks + 1 if wick is not None else ks, i + 1))
    top = float(max(h[k] for k in days))
    z0 = top * (1 - L["flat_try_adr"] * adr / 100)
    runs, cur = [], None
    for k in days:
        if h[k] >= z0:
            if cur is None:
                cur = []
                runs.append(cur)
            cur.append(k)
        else:
            cur = None
    if len(runs) < L["flat_need"] or st.c[i] > top:
        return None
    tk = [k for r_ in runs for k in r_]
    return dict(n=len(runs), bottom=fnum(max(float(st.c[k]) for k in tk)), top=fnum(top), zone_adr=L["flat_zone_adr"],
                tries=[st.dates[r_[0]] if len(r_) == 1 else f"{st.dates[r_[0]]}/{st.dates[r_[-1]]}" for r_ in runs],
                wick=st.dates[wick] if wick is not None else None, wick_high=fnum(h[wick]) if wick is not None else None,
                base_from=st.dates[days[0]])


def flat_break(a, j):
    """the flat top a breakout on day j comes from: the latest day f in the last L flat_join sessions (f <= j) that closed
    over a flat top's band top (flat_top at the close before it) with every close since over it. The retest level is then
    that band (rlv = (f, bottom, top, "flat")). Only a flat top under a LONE WICK: without one the flat top is the base top
    and the engine's own base breakout and retest read it, unchanged (the user, Dec 7 2026: "we do have our engine reads flat
    top breakout ... this is just extra thing"). PTRN closed 21.36 on Dec 1 2026 over 20.71-21.00, launched Dec 2: the
    retest level 20.71-21.00 from Dec 1 (not 21.36-22.19: the Nov 12 wick is left out). None if none"""
    c = a.st.c
    for f in range(j, max(0, j - L["flat_join"] + 1) - 1, -1):
        if f < 1:
            break
        ft = flat_top(a, f - 1)
        if ft and ft.get("wick") and c[f] > ft["top"] and (c[f:j + 1] > ft["top"]).all():
            return (f, float(ft["bottom"]), float(ft["top"]), "flat")
    return None


def gap_base_fields(a, i, prev=None):
    """gap out of base (your rule, Nov 1 2026): whether the stock qualifies at this close (ADR 4%+, 600K+ shares and
    $30M+ traded a day, 20-day averages, market cap $700M+) and whether today opened above last night's base high
    (prev: last night's row of it) from a close at or under it"""
    st = a.st
    c, v = st.c, st.v
    dv = float(np.dot(c[i - 19:i + 1], v[i - 19:i + 1])) / 20 / 1e6 if i >= 19 else 0.0
    av = float(v[i - 19:i + 1].mean()) if i >= 19 else 0.0
    ok = bool(st.adr[i] >= adr_lim(st, "gob_min_adr") and av >= L["gob_min_shares"] and dv >= L["gob_min_dv"]
              and (getattr(st, "mcap", None) or 0) >= L["gob_min_mcap"] * 1e6)
    out = dict(dollar_vol_20d_m=fnum(dv, 1), avg_vol_20d=int(av), gap_base_ok=ok, gap_out_today=None)
    lv = (prev or {}).get("gap_base_level")
    if lv and prev.get("gap_base_ok") and i >= 1 and c[i - 1] <= lv < st.o[i]:
        out["gap_out_today"] = dict(level=lv, pattern=prev.get("gap_base_pattern"), open_pct=fnum(100 * (st.o[i] / lv - 1), 1),
                                    closed_over=bool(c[i] > lv))
    return out


def launch_day_rank(ghist, sym, k):
    """the stock's best group on calendar day k (at that close): (text "Strong #8/73 Insurance", tier, percentile)"""
    names, P, sg = ghist
    gi = {g: j for j, g in enumerate(names)}
    c = [(min(P[gi[g], k], GR_STRONG - 0.001) if g.endswith(LOOSE) else P[gi[g], k], g) for g in sg.get(sym, []) if g in gi and not np.isnan(P[gi[g], k])]
    if not c:
        return None, None, None
    _, g = max(c)
    p = P[gi[g], k]
    kind = g.split(":", 1)[0] + ":"
    same = [P[gi[x], k] for x in names if x.startswith(kind) and not np.isnan(P[gi[x], k])]
    rank = 1 + sum(1 for x in same if x > p)
    tier = "" if g.endswith(LOOSE) else "Top" if p >= GR_TOP else "Strong" if p >= GR_STRONG else ""
    txt = ("★ Top " if tier == "Top" else "Strong " if tier == "Strong" else "") + f"#{rank}/{len(same)} " + g.split(":", 1)[1] + (" (industry)" if kind == "ind:" else "")
    return txt, tier, round(100 * float(p), 1)


def daily(A, groups, GS, cal, S, out_path, news=None, earnings=None, picks=None, removed=None, s3=None, grank=None, gbest=None, ghist=None, gobw=None, epf=None):
    pos = {d: k for k, d in enumerate(cal)}
    today = cal[-1]
    T = len(cal) - 1
    rows = []
    # the earnings and news days a catalyst launch can come on: tonight's tags plus the ones kept from earlier nights
    # (Yahoo's earnings date moves on to the next report; the grade log keeps only the last days)
    try:
        old_doc = json.load(open(out_path))
    except Exception:
        old_doc = {}
    kept = {(d[0], d[1]): d[2] for d in old_doc.get("catalyst_days", []) + old_doc.get("news_days", [])}
    prev_s3 = old_doc.get("setups3", [])
    old_rows = {r_["symbol"]: r_ for r_ in old_doc.get("launches", [])}
    same_day = old_doc.get("date") == today

    def gap_fields(s_, a_, i_):
        if same_day:
            g_ = gap_base_fields(a_, i_)
            g_["gap_out_today"] = old_rows.get(s_, {}).get("gap_out_today")
            return g_
        return gap_base_fields(a_, i_, old_rows.get(s_) if len(cal) > 1 and old_doc.get("date") == cal[-2] else None)
    tags = dict(kept)
    for s, d in (earnings or {}).items():
        a = A.get(s)
        if a is not None and d in a.st.dates[-200:]:
            k = a.st.dates.index(d)
            for m in range(k, min(k + 2, len(a.st.dates))):    # and the session after: GMAB raised its guidance at 3:52 PM
                tags[(s, a.st.dates[m])] = "earnings"           # on Aug 6 2026, the gap came Aug 7
    tags.update({k: "news " + v for k, v in (news or {}).items()})
    CATALYST_DAYS.clear()
    NEWS_DAYS.clear()
    for (s, d), w in tags.items():
        a = A.get(s)
        if a is not None and d in a.st.dates[-200:]:
            NEWS_DAYS[(s, d)] = w
    for (s, d), w in tags.items():
        a = A.get(s)
        k = a.st.dates.index(d) if a is not None and d in a.st.dates[-200:] else None
        if k is not None and a.gap[k] >= L["ep_gap"]:
            CATALYST_DAYS[(s, d)] = w

    off_watch = []

    def build(s, i, k, gs, gn, leader, lagg=False):
        """a launch's row for the list, or None when it is off the list"""
        a = A[s]
        last = len(a.st.dates) - 1
        if a.st.dates[last] != today or a.st.dates[i] <= (removed or {}).get(s, ""):    # removed by you (✕), with any older launch of it
            return None
        # off the list: 62 sessions from its highest point without a new high, or its ADR (20 days) now under 3.2% (a launch
        # day needs 4%+, a $1T+ company 3.5%+; TECH Jun 25 2026, a buyout-like 19% gap, then 0.2%); and (the user, Nov 10 2026) after 2 closes in a
        # row under the 50 EMA or while neither the 21 nor the 50 EMA rises, until it breaks out again (follow: off_now). The
        # day of the 2nd close under the 50 EMA it shows in the 50 EMA undercut tab (the reclaim the next session is the
        # 50 EMA undercut & reclaim entry and puts it back: AEHR Mar 31 2026)
        if stale(a, i, last) or a.st.adr[last] < adr_lim(a.st, "off_adr"):
            return None
        # off while its last 2 closes are under the 200 SMA (your rule, Nov 3 2026, "only while under": back on the
        # list the first close it is over it again, ACN-type dips don't throw a launch out for good); not for a
        # laggard (under it by design: it is checked once it moved to the launch list)
        # (nor for a first day that launched under it: GLOB Oct 1 2026, FLY Nov 6 2026)
        if not lagg and not a.st.c[i] <= a.s200[i] and under200(a, max(i, last - L["off_200"]), last):
            return None
        f = follow(a, i, last)
        if f["off_now"] and not f["ema50_under2"]:
            off_watch.append([s, a.st.dates[i], f["off_since"], f["off_why"]])    # waiting for its way back (not shown yet)
            return None
        r = launch_row(s, a, i, gs, gn, S)
        r.update(f)
        r["follows"] = leader or None
        r.update(gap_fields(s, a, last))
        r["news"] = (news or {}).get((s, r["date"]))
        r["earnings"] = (earnings or {}).get(s) == r["date"] or CATALYST_DAYS.get((s, r["date"])) == "earnings"
        if r["catalyst"]:
            r["catalyst"] = CATALYST_DAYS.get((s, r["date"]))
        cgs, cgn = best_group(s, T, groups, GS)
        r["group_now"], r["group_status_now"] = cgn, STATUS.get(cgs, "No group")
        up = next((kk for kk in range(k, T + 1) if best_group(s, kk, groups, GS)[0] >= 1), None)
        r["theme_up_since"] = cal[up] if up is not None else None      # first day from the launch its theme was trending
        r["lone_wolf"] = up is None
        r["resistance"] = resistance(a, last, r.get("buy_point"))
        return r

    ev = detect(A, groups, GS, cal, S)
    for e in [e + ("",) for e in ev] + detect_followers(A, groups, GS, cal, ev):
        r = build(*e)
        if r is not None:
            rows.append(r)
    order = {"A+": -1, "A": 0, "B": 1, "C": 2}
    rows.sort(key=lambda r: (order[r["grade"]], -r["rel_vol"]))
    rows.sort(key=lambda r: r["date"], reverse=True)              # newest first, best grade first within a day
    # one launch per stock: the newest (ANF: the Aug 26 2026 power day replaced the Aug 3 C launch, which had
    # closed below the 21 EMA on Aug 17; both followed gave two alerts with different legs)
    seen = set()
    rows = [r for r in rows if not (r["symbol"] in seen or seen.add(r["symbol"]))]
    # the 50 EMA undercut tab: 2 closes in a row under the 50 EMA at this close, the reclaim has to come next session
    under50 = [r for r in rows if r.get("ema50_under2")]
    rows = [r for r in rows if not r.get("ema50_under2")]
    # Launch Laggards: launches under the 200 SMA on a catalyst (earnings or graded news), followed the same way; a stock
    # already on the launch list stays there only
    # Once a laggard closes over the 200 SMA 5 sessions in a row it moves to the launch list, marked with the day it
    # did (your rule, Nov 2 2026)
    lag, promoted = [], []
    for e in detect_laggards(A, groups, GS, cal):
        r = build(*e, "", lagg=True)
        if r is None:
            continue
        w = NEWS_DAYS.get((r["symbol"], r["date"]), "")
        r["laggard_catalyst"] = w
        if r["grade"] == "A+":        # A+ = a jump from under the 200 SMA to over it: a laggard closed under it (NCLH Oct 29 2026)
            r["grade"] = "A"
        r["earnings"] = r["earnings"] or w == "earnings"
        r["news"] = r["news"] or (w[5:] if w.startswith("news ") else None)
        a, i = A[e[0]], e[1]
        above = a.st.c > a.s200
        j = next((m for m in range(i + 5, len(a.st.dates)) if above[m - 4:m + 1].all()), None)
        r["promoted"] = a.st.dates[j] if j is not None else None
        if j is not None and under200(a, max(j, len(a.st.dates) - 1 - L["off_200"]), len(a.st.dates) - 1):   # the 200 SMA rule
            continue
        (promoted if j is not None else lag).append(r)
    on_list = {r["symbol"] for r in rows} | {r["symbol"] for r in under50}
    for grp in (lag, promoted):
        grp.sort(key=lambda r: (order[r["grade"]], -r["rel_vol"]))
        grp.sort(key=lambda r: r["date"], reverse=True)
    seen = set()
    promoted = [r for r in promoted if r["symbol"] not in on_list and not (r["symbol"] in seen or seen.add(r["symbol"]))]
    lag = [r for r in lag if r["symbol"] not in on_list and not (r["symbol"] in seen or seen.add(r["symbol"]))]
    rows = sorted(rows + promoted, key=lambda r: r["date"], reverse=True)
    # your picks (the portal's Follow button on the Watchlist tab), followed like a launch from the close you added
    # them at (that day's close after 4 PM, else the session before), until you remove them. A stock already
    # followed as a launch keeps its launch row, marked as yours too
    have = {r["symbol"]: r for r in rows}
    for s, added in (picks or {}).items():
        if s in have:
            have[s]["pick"] = added
            continue
        a = A.get(s)
        if a is None:
            continue
        last = len(a.st.dates) - 1
        try:
            t = datetime.datetime.fromisoformat(added)
        except ValueError:
            continue
        d = t.date().isoformat()
        i0 = max((k for k in range(last + 1) if a.st.dates[k] < d or (a.st.dates[k] == d and t.hour >= 16)), default=None)
        if a.st.dates[last] != today or i0 is None or i0 < 60:
            continue
        k0 = pos.get(a.st.dates[i0], T)
        gs, gn = best_group(s, k0, groups, GS)
        b0 = base_ok(a, i0, 120)
        if stale(a, i0, last, b0[0] if b0 and b0[0] > a.st.h[i0] else None):   # 62 sessions from its highest point, no new high
            continue
        r = launch_row(s, a, i0, gs, gn, S)
        r.update(follow(a, i0, last, pick=True))
        cgs, cgn = best_group(s, T, groups, GS)
        r.update(grade="You", pick=added, follows=None, news=None, earnings=False, group_now=cgn,
                 group_status_now=STATUS.get(cgs, "No group"), theme_up_since=None, lone_wolf=False)
        r.update(gap_fields(s, a, last))
        r["resistance"] = resistance(a, last, r.get("buy_point"))
        rows.append(r)
    # watch list for the intraday trigger: liquid, no upper limit over the 200 SMA (power_ext200 / max_ext200 = no limit:
    # the user, Nov 10 2026, "I don't have any rule like that"), down to 60% under it (lag_under200; under the 200 SMA the
    # trigger alerts only a power day / EP or once it trades back above it, e.g. a catalyst gap), no launch in 20 days
    launched = {r["symbol"] for r in rows + lag if r["sessions"] < L["dedupe_days"] and not r["first_exit"] and r["grade"] != "You"}
    leaders = collections.defaultdict(set)              # theme -> A / B launches of the last 10 sessions (for followers)
    for r in rows:
        if r["grade"] in ("A+", "A", "B") and not r.get("follows") and r["sessions"] < 10:
            for g in groups.get(r["symbol"], ([], []))[0]:
                leaders[g].add(r["symbol"])
    # ep_watch (the user, Nov 21 2026): the names only the EPISODIC PIVOT / POWER DAY alert reads on top of the watch list:
    # a stock that launched in the last 20 sessions (CGON launched Nov 6 2026, gapped +23.7% on 8.2x on Nov 16 and could
    # not alert) and a stock that is liquid but for its price, from L["ep_watch_min_price"] up (its $10 is checked on the
    # live price). The same row as a watch row; no 200 SMA range (the EP alert has no 200 SMA rule). No other alert, list
    # or table reads it.
    watch, watch_hc21, ep_watch, watch_hi21, watch_hc10, watch_hi10, watch_gd = {}, {}, {}, {}, {}, {}, {}
    ep_low = []
    if os.path.join(os.path.dirname(HERE), "radar") not in sys.path:
        sys.path.insert(0, os.path.join(os.path.dirname(HERE), "radar"))
    import epp                                            # radar/epp.py gap_windows (the gap-day retest's gap-down areas)
    for s, a in A.items():
        st = a.st
        i = len(st.dates) - 1
        if st.dates[i] != today or i < a.start:
            continue
        only_ep = False
        if s in launched or not a.liquid[i]:
            only_ep = bool((s in launched and a.liquid[i]) or (s not in launched and a.liq_nopx[i] and L["ep_watch_min_price"] <= st.c[i] < a.min_price)
                           or (s not in launched and a.heavy_low[i]))      # under $10 on $100M+ a day, at any price (Dec 25 2026)
            if only_ep and a.heavy_low[i]:
                ep_low.append(s)                # the EP / power day alerts skip their live $10 test for these (radar/alerts.py)
            if not only_ep:
                continue
        ext = 100 * (st.c[i] / a.s200[i] - 1)
        # 28-50% over: power days only (the trigger checks); down to 60% under for a laggard launch on a catalyst
        if not only_ep and (ext > L["power_ext200"] or ext < -max(L["watch_under200"], L["lag_under200"])):
            continue
        hi20 = st.h[i - L["base_days"] + 1:i + 1].max()          # tomorrow's "previous 20 days' high"
        # tomorrow's power day / episodic pivot has to open over it (the user, Nov 5 2026: "the whole point is to gap up above
        # it: the opening price has to be above the 21-day highest close"; WRBY Nov 5 opened 25.93 under 26.52)
        watch_hc21[s] = fnum(st.c[max(0, i - 20):i + 1].max())   # the highest close of the last 21 sessions
        watch_hi21[s] = fnum(st.h[max(0, i - 20):i + 1].max())   # and the highest point of the same 21 (the alerts' 1-month word, Dec 5 2026)
        watch_hc10[s] = fnum(st.c[max(0, i - 9):i + 1].max())    # the same over the last 10 sessions (the gap-day retest's 10-day zone,
        watch_hi10[s] = fnum(st.h[max(0, i - 9):i + 1].max())    # radar/alerts.py find_gapday; the user, Dec 5 2026)
        if i >= 21:                                              # the unfilled gap-down areas of the same 21 (the gap-day retest's
            g_ = epp.gap_windows(st.o, st.h, st.l, st.c, st.dates, i)   # zone when the open is under the 1-month high: epp.base_zone)
            if g_:
                watch_gd[s] = [[fnum(x[0], 4), fnum(x[1], 4), x[2]] for x in g_]
        hh = st.h[max(0, i - 119):i + 1]
        kk = int(np.argmax(hh))
        days = hh.size - 1 - kk
        depth = 100 * (1 - st.l[i - days:i + 1].min() / hh[kk]) if days > 0 else 0.0
        gs, gn = best_group(s, T, groups, GS)
        g = a.mem[i + 1] if i + 1 < st.c.size else -1
        if g < 0 and i - 9 >= 0:                    # tomorrow's memory: today may itself be a faded gap
            g2 = max((k for k in range(i - 9, i + 1) if a.gap[k] >= L["gap_big"] and a.rv[k] >= L["rv_big"] and st.c[k] > a.s200[k]
                      and a.ext200_prev[k] <= L["max_ext200"] and (a.clpos[k] < L["min_clpos"] or a.chg[k] < L["min_chg"])
                      and all(st.c[j] >= min(a.hi20[k], a.s200[k]) * 0.97 for j in range(k, i + 1))), default=-1)
            g = g2
        (ep_watch if only_ep else watch)[s] = [fnum(st.c[i]), fnum(hi20), fnum(a.s200[i]), fnum(a.e21[i]), fnum(a.e50[i]), fnum(st.high52[i]),
                    int(days), fnum(depth, 0), gn, gs, run.tv_symbol(s, st.exchange),
                    [st.dates[g], fnum(a.hi20[g])] if g >= 0 else None,
                    " ".join(sorted({x for t in groups.get(s, ([], []))[0] for x in leaders.get(t, ()) if x != s})) or None,
                    fnum(st.c[i - 49:i + 1].mean()) if i >= 49 else None, fnum(st.low52[i])]
    # the watch list's group rank and RS for the live launch alerts (the user, Nov 3 2026: the phone said "theme ...
    # (turning up)" from the old status): [15] "★ Top <group> #r/N · #p of n in it", [16] RS
    if gbest:
        order = {(g_["kind"], g_["group"]): (g_.get("order") or "").split() for g_ in (grank or {}).get("rows", [])}
        for s_, w_ in list(watch.items()) + list(ep_watch.items()):
            b0 = gbest.get(s_) or {}
            b = b0.get("alert") or b0             # the stock's theme before an "· other" leftover group (Dec 26 2026)
            txt = None
            if b.get("group"):
                o_ = order.get((b["kind"], b["group"]), [])
                txt = (("★ Top " if b["tier"] == "Top" else "Strong " if b["tier"] == "Strong" else "") + f"{b['group']} #{b['rank']}/{b['of']}"
                       + (f" · #{o_.index(s_) + 1} of {len(o_)} in it" if s_ in o_ else ""))
            w_ += [txt, b0.get("rs")]
    # the group rank on the launch day (the user, Nov 3 2026: replaces "Theme then -> now"; the History test's tiers)
    if ghist:
        for r in rows + lag:
            k_ = pos.get(r["date"])
            if k_ is not None:
                r["group_rank_launch"], r["group_tier_launch"], r["group_pct_launch"] = launch_day_rank(ghist, r["symbol"], k_)
    # the breakout alert grade's group (the user, Nov 3 2026: the new group rank replaces "Leading"): the stock's best
    # group rank after this close; Top or Strong (top 10%) counts
    for r in rows + lag:
        b = (gbest or {}).get(r["symbol"]) or {}
        if gbest:
            r["group_tier_now"] = b.get("tier", "") if b.get("group") else ""
            al = b.get("alert") or b              # the group the breakout alert names (Dec 26 2026); the tier above is the best group's
            r["group_rank_now"] = f"{al['group']} #{al['rank']}/{al['of']}" if al.get("group") else None
            r["rs_now"] = b.get("rs")             # its market rank (RS 1-99) after this close
    G = []
    for g, (ms, stt, sh21, m21) in GS.items():
        hist = [int(x) for x in stt[-20:]]
        since = next((len(hist) - j for j in range(len(hist) - 1, -1, -1) if hist[j] < 1), None) if hist[-1] >= 1 else None
        name = g[5:] + " area" if g.startswith("area:") else g
        launches = sorted({r["symbol"] for r in rows if name in (r["group"], r["group_now"]) and r["sessions"] <= 20})
        G.append(dict(group=g[5:] + " area" if g.startswith("area:") else g, status=STATUS[int(stt[-1])], members=len(ms), above_21ema_pct=fnum(100 * sh21[-1], 0),
                      median_1m_pct=fnum(m21[-1], 1), trending_days=since if since is not None else 0, recent_launches=launches))
    G.sort(key=lambda x: (-["Not trending", "Turning up", "Leading"].index(x["status"]), -(x["median_1m_pct"] or -999)))
    # Start days (the user, Nov 12 2026): every liquid stock whose start day still holds, the newest per stock, so the turn shows
    # the day it happens and not weeks later at the launch. No age limit (the user, Nov 16 2026: "i want start days act like launch
    # day meaning i dont want them disappear from list unless criterias i put becomes invalidated"; was 5 sessions): a row leaves
    # only when the start fails or 62 sessions pass without a new high (start_listed), on your x (the page), or for a newer start
    # day of the stock
    on_l, on_g = {r["symbol"] for r in rows}, {r["symbol"] for r in lag}
    starts = []
    for s, a in A.items():
        st = a.st
        i = len(st.dates) - 1
        if st.dates[i] != today:
            continue
        # only the NEWEST start day of the stock counts: when it fails the stock is off the table, an older start day does not
        # come back (the user, Nov 16 2026: "if newer start day fails it should get off the list (bcs its below start and
        # below 21 ema!!!")
        k = newest_start(a, i)
        if k is None:
            continue
        gs_, gn_ = best_group(s, T, groups, GS)
        d = dict(symbol=s, tv=run.tv_symbol(s, st.exchange), sessions=i - k, price=fnum(st.c[i]), since_pct=fnum(100 * (st.c[i] / st.c[k] - 1), 1),
                 adr_pct=fnum(st.adr[i], 1), group=gn_, group_status=STATUS.get(gs_, "No group"), launch_day=bool(a.candidate(k)),
                 on=("Launches" if s in on_l else "Launch laggards" if s in on_g else None))
        d.update(start_fields(a, k, "date"))
        # the start day's close vs the 52-week low of that day, for the table's column and its box (the user, Dec 21 2026)
        d["date_vs_low52_pct"] = fnum(100 * (st.c[k] / st.low52[k] - 1), 1) if st.low52[k] > 0 else None
        # for the two boxes of Dec 25 2026: how many sessions back the start day's close is the highest close (it closed over
        # the highest close of that many sessions before it; counted to 252), and the ADR the rule tests on the start day
        # (the highest 20-day ADR of the last 63 sessions; the ADR column is today's)
        hb = 0
        while hb < 252 and k - hb - 1 >= 0 and st.c[k - hb - 1] < st.c[k]:
            hb += 1
        d["date_hc_days"] = hb
        d["date_adr_pct"] = fnum(a.adr_hi[k], 1) if a.adr_hi[k] == a.adr_hi[k] else None
        # a RECLAIM START (the user, Dec 3 2026: "makes sense we could have status for it showing its reclaim start to
        # differentiate it"): the failed start it follows, for the status on the page
        f_ = reclaim_of(a, k)
        d.update(reclaim=bool(f_), reclaim_of=st.dates[f_[0]] if f_ else None, reclaim_failed=st.dates[f_[1]] if f_ else None)
        # a WAITED START (the user, Dec 29-30 2026, UTI Dec 14): the day of its turn, the quiet close back over the 21 EMA
        w0_ = waited_of(a, k)
        d.update(waited=w0_ is not None, waited_of=st.dates[w0_] if w0_ is not None else None)
        cf = next((m for m in range(k, i + 1) if st.c[m] > a.e50[m]), None)      # the confirmation: the first close over the 50 EMA
        d.update(confirmed=st.dates[cf] if cf is not None else None, over_50ema=bool(st.c[k] > a.e50[k]))
        d["resistance"] = resistance(a, i)             # for the Resistance column you can add on this table
        starts.append(d)
    starts.sort(key=lambda r: (r["date"], r["date_rel_vol"]), reverse=True)
    # tomorrow's possible start days, for the phone alert (the user, Nov 13 2026: "do alerts go live")
    start_watch = {}
    for s, a in A.items():
        i = len(a.st.dates) - 1
        if a.st.dates[i] != today:
            continue
        w_ = start_watch_of(a, i)
        if w_:
            start_watch[s] = w_[:8] + [run.tv_symbol(s, a.st.exchange)] + w_[8:]    # [9] = the reclaim start's failed start, [10] = your highest-close level, [11] = a waited start's turn day (radar/alerts.py find_start)
    # the falling ranges a list stock (on the list or off it, waiting) could break tomorrow, for the phone alert
    range_watch = {}
    for s in {r["symbol"] for r in rows} | {x[0] for x in off_watch}:
        a = A.get(s)
        if a is None or a.st.dates[-1] != today or any(r["symbol"] == s and (r.get("cycle_warn") or "").startswith("END OF CYCLE") for r in rows):
            continue
        w_ = range_watch_of(a, len(a.st.dates) - 1)
        if w_:
            range_watch[s] = w_ + [run.tv_symbol(s, a.st.exchange)]
    doc = dict(date=today, start_days=starts, start_watch=start_watch, range_watch=range_watch, made_at=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), rules=L, liquidity=dict(LIQ),
               watch_fields=["close", "base_high_20d", "sma200", "ema21", "ema50", "high_52w", "days_since_high",
                             "correction_pct", "group", "group_status", "tv", "faded_gap [date, base high before it]", "leaders launched in its themes (10 sessions)",
                             "sma50", "low_52w", "group rank now (★ Top / Strong, place in it)", "RS now"],
               launches=rows, ema50_undercut=under50, laggards=lag,
               # the overhead levels of the launch watch list's stocks (the Launching today table has no row of its own
               # to carry them): the Resistance column you can add there (the user, Nov 21 2026)
               watch_resistance={s_: resistance(A[s_], len(A[s_].st.dates) - 1) for s_ in watch if s_ in A},
               # off the list by the 50 EMA / rising-EMA rule, still inside 62 sessions of their high: back on at a breakout
               off_watch=sorted({x[0]: x for x in sorted(off_watch, key=lambda x: x[1])}.values()), watch=watch, ep_watch=ep_watch, ep_low_price=sorted(ep_low), watch_close_high_21d=watch_hc21, watch_high_21d=watch_hi21, watch_close_high_10d=watch_hc10, watch_high_10d=watch_hi10, watch_gapdowns=watch_gd, groups=[g for g in G if g["status"] != "Not trending"],
               catalyst_days=sorted([s, d, w] for (s, d), w in CATALYST_DAYS.items()),
               news_days=sorted([s, d, w] for (s, d), w in NEWS_DAYS.items()),
               # 3-SETUPS for the live alerts (desktop: every trigger; phone: Ready only); kept from the evening scan when
               # a Follow-button rebuild doesn't pass the Watchlist
               setups3=s3 if s3 is not None else prev_s3,
               ep_follow=epf if epf is not None else old_doc.get("ep_follow", []),
               # the base highs of every other list stock for the gap out of base alert (gob_watch; Dec 1 2026); kept from the
               # evening scan, with its date, when a Follow-button rebuild doesn't pass the Watchlist
               gob_watch=dict(date=today, rows=gobw) if gobw is not None else old_doc.get("gob_watch"),
               # each theme / industry ranked against the others of its kind after this close (★ Top 3%, Strong 3-10%)
               group_rank=grank if grank is not None else old_doc.get("group_rank"))
    with open(out_path, "w") as f:
        json.dump(doc, f, separators=(",", ":"))
    n_today = sum(1 for r in rows if r["date"] == today)
    print(f"launch: {n_today} today, {len(rows)} followed, {len(lag)} laggards, {len(under50)} in the 50 EMA undercut tab, {len(watch)} on watch, {len(doc['groups'])} groups trending")


def backtest(A, groups, GS, cal, S, out_path, stocks_rows=None):
    """each launch since the data starts: from the launch close to the first close below the 21 EMA"""
    res = []
    ev = detect(A, groups, GS, cal, S)
    # the group rank and the market rank on the launch day (at its close: known that evening), for the table by tier
    try:
        gbest_h, mk_h = rank_history(dict(A, **OVER_CAP), cal, stocks_rows) if stocks_rows else ({}, {})
    except Exception as e:
        print("rank history failed:", e)
        gbest_h, mk_h = {}, {}
    for s, i, k, gs, gn, leader in [e + ("",) for e in ev] + detect_followers(A, groups, GS, cal, ev):
        a = A[s]
        c, o, lo = a.st.c, a.st.o, a.st.l
        n = c.size
        if ENTRY == "open":
            # bought in the launch day's first minutes (about the open; your opening-range-high entry is a bit higher),
            # stop under the launch day's low from the next day on, else out on the first close below the 21 EMA
            buy, stop = o[i], lo[i]
            exit_k, px = None, None
            for j in range(i + 1, n):
                if lo[j] <= stop:
                    exit_k, px = j, min(stop, o[j])
                    break
                if c[j] < a.e21[j]:
                    exit_k, px = j, c[j]
                    break
        else:
            buy = c[i]
            exit_k = next((j for j in range(i + 1, n) if c[j] < a.e21[j]), None)
            px = c[exit_k] if exit_k is not None else None
        if exit_k is None:
            continue                          # still open: no result yet
        g = grade(a, i)
        t10 = any(best_group(s, kk, groups, GS)[0] >= 1 for kk in range(k, min(k + 11, len(cal))))
        gp = float(gbest_h[s][k]) if s in gbest_h and not np.isnan(gbest_h[s][k]) else None
        mp = float(mk_h[s][k]) if s in mk_h and not np.isnan(mk_h[s][k]) else None
        tier = None if gp is None else "Top" if gp >= GR_TOP else "Strong" if gp >= GR_STRONG else "other"
        res.append(dict(sym=s, date=a.st.dates[i], grade=g, follower=bool(leader), theme=gs >= 1, theme10=t10, vol3=bool(a.rv[i] >= 3), bo=bool(c[i] > a.hi20[i]),
                        tier=tier, rs97=None if mp is None else mp >= 0.97,
                        ret=100 * (px / buy - 1), days=exit_k - i, maxg=100 * (a.st.h[i:exit_k + 1].max() / buy - 1),
                        r20=100 * (c[min(i + 20, n - 1)] / buy - 1) if i + 20 < n else None))

    def summ(rs):
        if not rs:
            return None
        ret = np.array([r["ret"] for r in rs])
        mg = np.array([r["maxg"] for r in rs])
        r20 = np.array([r["r20"] for r in rs if r["r20"] is not None])
        return dict(n=len(rs), win_pct=fnum(100 * np.mean(ret > 0), 0), avg_exit_pct=fnum(ret.mean(), 1), median_exit_pct=fnum(np.median(ret), 1),
                    avg_days=fnum(np.mean([r["days"] for r in rs]), 1), ran_20pct=fnum(100 * np.mean(mg >= 20), 0),
                    ran_50pct=fnum(100 * np.mean(mg >= 50), 0), avg_20d_pct=fnum(r20.mean(), 1) if r20.size else None,
                    best=sorted(((round(r["ret"], 1), r["sym"], r["date"]) for r in rs), reverse=True)[:5])
    fol = [r for r in res if r["follower"]]
    res = [r for r in res if not r["follower"]]
    out = dict(made_at=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), first=cal[200], last=cal[-1],
               rules=L, entry=ENTRY, all=summ(res), followers=summ(fol), by_grade={g: summ([r for r in res if r["grade"] == g]) for g in ("A+", "A", "B", "C")},
               trending_group=summ([r for r in res if r["theme"]]), not_trending_at_launch=summ([r for r in res if not r["theme"]]),
               theme_within_10d=summ([r for r in res if r["theme10"]]), lone_wolf_10d=summ([r for r in res if not r["theme10"]]),
               by_grade_theme10={g + (" theme" if t else " lone wolf"): summ([r for r in res if r["grade"] == g and r["theme10"] == t]) for g in ("A+", "A", "B", "C") for t in (True, False)},
               vol3=summ([r for r in res if r["vol3"]]), vol_under3=summ([r for r in res if not r["vol3"]]),
               base_breakout=summ([r for r in res if r["bo"]]), no_breakout=summ([r for r in res if not r["bo"]]),
               # the History test table (the user, Nov 3 2026): by the group rank on the launch day, and the market rank
               by_tier={t: summ([r for r in res if r["tier"] == t]) for t in ("Top", "Strong", "other")},
               by_grade_tier={g + " " + t: summ([r for r in res if r["grade"] == g and r["tier"] == t]) for g in ("A+", "A", "B", "C") for t in ("Top", "Strong", "other")},
               rs97=summ([r for r in res if r["rs97"]]), rs_under97=summ([r for r in res if r["rs97"] is False]),
               rs97_top_strong=summ([r for r in res if r["rs97"] and r["tier"] in ("Top", "Strong")]))
    with open(out_path, "w") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: (v if not isinstance(v, dict) or "n" not in v else {x: v[x] for x in ("n", "win_pct", "avg_exit_pct", "ran_20pct", "ran_50pct")})
                      for k, v in out.items() if k not in ("rules", "made_at")}, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--bars", required=True)
    ap.add_argument("--stocks", help="the portal's stocks.json (radar-data branch), for themes and industries")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(HERE), "setups", "launch.json"))
    ap.add_argument("--backtest")
    ap.add_argument("--entry", choices=["open", "close"], default="open")
    ap.add_argument("--gradelog", help="the pre-market grade log (radar-data gradelog.json), for news tags")
    ap.add_argument("--live", help="the day's last live quotes (radar-data live.json), for earnings tags")
    ap.add_argument("--picks", help="setups/picks.json: the stocks you follow (the portal's Follow button)")
    ap.add_argument("--watchlist", help="setups/latest.json (run.py, just before): 3-SETUPS is built from its other three lists")
    ap.add_argument("--alerts", help="today's alerts (radar-data alerts.json), for the EP pullback buys setups/ep_pullback.json follows")
    a = ap.parse_args()
    global ENTRY
    ENTRY = a.entry
    if a.picks:                                  # your START DAYS numbers (the boxes over the table), before anything reads the list
        L.update(start_rule_of(a.picks))
        print("START DAYS numbers: volume", L["list_start_rv"], "x,", L["list_start_low52"], "% over the 52-week low,",
              "over the highest close of", L["list_start_hc"], "sessions (0 = off), ADR", L["list_start_adr"] if L["list_start_adr"] is not None else "the launch minimum",
              ", start day up", L["list_start_chg"], "%+ (0 = off)",
              "" if list_rule_differs() else "(the rule's)")
    A, groups, GS, cal, S = load(a.bars, a.stocks)
    RES_A.update(A)
    s3 = None
    if a.watchlist:
        wl = json.load(open(a.watchlist))
        try:
            prev = {r["symbol"] for r in json.load(open(a.out)).get("setups3", [])}
        except Exception:
            prev = set()
        rows = setups3(A, cal[-1], wl, prev, removed_setups_of(a.picks) if a.picks else {}, removed_starts_of(a.picks) if a.picks else {})
        write_watchlist(rows, a.watchlist, wl)
        s3 = [dict(symbol=r["symbol"], tv=r.get("tv"), section=r["section"], setup=r["setup"], buy_point=r["buy_point"],
                   away_adr=r["away_adr"], adr_pct=r["adr_pct"], why=r["why"], source=r.get("source"), added=r.get("added"), live=r.get("live")) for r in rows]
        print("3-SETUPS:", {sec: sum(1 for r in rows if r["section"] == sec) for sec in S3_SECTIONS})
    epf = None
    if a.watchlist:
        try:
            epf = ep_follow(A, cal[-1], wl, {r["symbol"] for r in rows})
            print("EP/GAP follow:", len(epf), "names not on 3-SETUPS,", sum(1 for r in epf if r["buy_point"]), "with a buy point")
        except Exception as e:                   # never at the cost of the launch list
            print("ep follow failed:", repr(e))
    gobw = None
    if a.watchlist:
        try:
            gobw = gob_watch(A, cal[-1], wl, removed_starts_of(a.picks) if a.picks else {})
            print("base highs of the other lists:", sum(1 for r in gobw if not r["sw"]), "list stocks,", sum(1 for r in gobw if r["sw"]), "start-day candidates")
        except Exception as e:                   # never at the cost of the launch list
            print("gob watch failed:", repr(e))
    grank, gbest, ghist = None, None, None
    try:
        stocks_rows = json.load(open(a.stocks))
        A_rank = dict(A, **OVER_CAP)              # the ranks and the tags read every name, the $2T+ stocks too (Dec 17 2026)
        ghist = rank_history(A_rank, cal, stocks_rows, full=True)[2:]
        grank = group_rank(A_rank, cal, stocks_rows)
        print("group rank: with", len(OVER_CAP), "stocks over the market-cap ceiling:", " ".join(sorted(OVER_CAP)))
        rsmap = grank.pop("_rs", {})
        grank["rs_week"] = grank.pop("_rsw", {})  # the short-term RS (1 week and 1 month) next to it (the user, Nov 10 2026)
        grank["rs_13"] = grank.pop("_rs13", {})   # RS 1-3M: the 1- and 3-month returns alone (the user, Dec 26 2026)
        grank["rs"] = rsmap                       # every stock's RS, for the Watchlist column (the user, Nov 3 2026)
        gbest = best_ranks(grank, stocks_rows)
        for s_, v_ in rsmap.items():
            gbest.setdefault(s_, {})["rs"] = v_
        print("group rank:", grank["themes"], "themes,", grank["industries"], "industries; Top:",
              ", ".join(r["group"] for r in grank["rows"] if r["tier"] == "Top"))
    except Exception as e:                       # the rank must never stop the launch list
        print("group rank failed:", e)
    daily(A, groups, GS, cal, S, a.out, news_of(a.gradelog) if a.gradelog else {}, earnings_of(a.live, cal) if a.live else {},
          picks_of(a.picks) if a.picks else {}, removed_of(a.picks) if a.picks else {}, s3, grank, gbest, ghist, gobw, epf)
    if a.watchlist:                              # the evening scan: the levels for tomorrow's morning breakout alerts, and the report
        try:
            d_ = json.load(open(a.out))
            ls_ = {r["symbol"] for k in ("launches", "ema50_undercut", "laggards", "start_days", "setups3") for r in d_.get(k) or []}
            for rows_ in (json.load(open(a.watchlist)).get("lists") or {}).values():
                ls_ |= {r["symbol"] for r in rows_ or [] if isinstance(r, dict) and r.get("symbol")}
            write_resistance(os.path.join(os.path.dirname(os.path.abspath(a.out)), "resistance.json"), A, cal, a.stocks, ls_,
                             os.path.join(os.path.dirname(HERE), "alerts", "morning.json"))
        except Exception as e:                   # never at the cost of the launch list
            print("resistance levels failed:", repr(e))
        try:                                     # the DIP list's data (the Watchlist tab): its own file, read by the page only
            write_dip(os.path.join(os.path.dirname(os.path.abspath(a.out)), "dip.json"), A, cal)
        except Exception as e:
            print("dip data failed:", repr(e))
        try:                                     # the BULL FLAG list (Watchlist tab) and its live alert: its own file (the user, Dec 8 2026)
            import bullflag
            bullflag.write(os.path.join(os.path.dirname(os.path.abspath(a.out)), "bullflag.json"), A, cal, S)
        except Exception as e:
            print("bull flag list failed:", repr(e))
        try:                                     # the HVE list (Watchlist tab) and tomorrow's record volumes (the ⚡ ON PACE FOR HVE alert): its own file
            import hve
            hve.write(os.path.join(os.path.dirname(os.path.abspath(a.out)), "hve.json"), A, cal,
                      os.path.join(os.path.dirname(a.stocks or ""), "hvol.json"))
        except Exception as e:
            print("hve list failed:", repr(e))
        try:                                     # the EP pullbacks (Watchlist tab + the live READY / BUY alerts): its own file
            write_ep_pullback(os.path.join(os.path.dirname(os.path.abspath(a.out)), "ep_pullback.json"), A, cal, a.stocks, a.alerts,
                              a.watchlist)
        except Exception as e:
            print("ep pullback data failed:", repr(e))
        try:                                     # the "Days since EP" column (every stock table's column list): its own file
            write_ep_days(os.path.join(os.path.dirname(os.path.abspath(a.out)), "ep_days.json"), A, cal, a.watchlist)
        except Exception as e:
            print("ep days failed:", repr(e))
    if a.backtest:
        try:
            srows = json.load(open(a.stocks)) if a.stocks else None
        except Exception:
            srows = None
        backtest(A, groups, GS, cal, S, a.backtest, srows)


if __name__ == "__main__":
    main()
