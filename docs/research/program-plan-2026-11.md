# Research program · November 2026

The owner approved [Schurfer v3](#schurfer-v3) on 2026-12-15 (#643); amended 2026-12-16
in r5 to widen Carry C1–C2 venue screening. Amendments take effect on merge.
The earlier research decisions below remain in force outside the stated exceptions.

Status, updated 2026-11-14: **track B is closed after B3a: both fixed taker exits
fail and the frozen maker stage gets no budget ([closure](track-b-closure-2026-11-14.md)).
Track A was closed earlier. The HYP-036 economic pilot then returned `stop_spending`
([result](hyp036-economic-pilot-result-2026-11-14.md)), so no candidate is active. The
HYP-031 test year and the backward holdout stay unread and unassigned.** The original
2026-11-11 proposal follows the [2026-11-09 program review](program-review-2026-11-09.md),
which stopped the program, and amends [strategy v2](research-strategy-v2.md) only
within the specifically accepted research scope. It follows the
[method retrospective](method-retrospective-v1.md) and the
[resume readiness note](resume-readiness-v1.md).

## Goal and stop rule

**Goal:** within three months, one candidate that has passed an untouched window and is
in paper or LIVE_PROBE at USD 50, or a precise statement of what is missing to test one.

**Trading stop rule.** If no trading candidate has passed an untouched window by
**2027-02-11**, trading research returns to maintenance pending the March owner decision.
A historical diagnostic, a wallet ranking or a better Radar score cannot pass this gate.

## Schurfer v3

The [v3 plan](../consilium/schurfer-v3/README.md) (r4 baseline, r5 Carry C1–C2 amendment)
records the assignments and journals.
After independent review, merge and handoff, the three leads may work in parallel.
The [decision register](decision-register.md#schurfer-v3) records the stop criteria.
These limited exceptions supersede conflicting November sequencing and exclusions.

- Claude has three weeks for [ML-02](../consilium/schurfer-v3/claude-ml.md).
  Permit this Radar experiment before a trading signal exists. Reuse the restored
  HYP-032 snapshot. Keep lookbacks and complete 72-hour labels inside the discovery
  year. Freeze variants and controls before outcomes, estimate power before ML8
  and request an independent window separately.
- GPT has one week for [Smart Money feasibility](../consilium/schurfer-v3/gpt-smart-money.md).
  Start with documents, coverage and cost estimates. Historical and prospective
  tests require separately approved protocols. No paid sample or collector is authorized.
- Gemini has one week for [carry and operations planning](../consilium/schurfer-v3/gemini-carry.md),
  starting with a two-working-day venue and two-venue-pair screen (C1–C2) across
  EEA-regulated CEXs, global/derivatives CEXs (evaluated for Poland retail eligibility and
  regulatory risk), non-custodial perpetual DEXs and two-venue combinations (accounting
  for non-nettable collateral, transfer costs and single-leg liquidation risk, plus
  formula-and-tariff-only required-yield comparisons across USD 5,000 / 25,000 / 100,000
  with zero market reads). Do not advance newly added r5 venues to C4/C5 market-data
  registration or reads until the r5 amendment merges. Select at most one venue or fixed
  two-venue pair for historical A1 diagnostics strictly on the registered USD 5,000
  working-capital figures (unless capital is formally amended first), or stop with reason.
  Review worker dependencies without changing production. No new execution venue.

Only the two analytics lines may continue through **2027-03-31** subject to their own
stop criteria and iteration budgets. The owner decides any extension of an iteration.
Assess each line separately in March. A positive diagnostic can justify a request
for validation. It cannot authorize orders.

### Data boundaries for v3

All intervals below are UTC, left inclusive and right exclusive. The
[administrative stop](source-lead-forward-cohort-v2-administrative-stop.md#checkpoint-record)
ended the blanket HYP-012 v2 blind period. Keep the
[24 closed intervals](source-lead-forward-cohort-v2-administrative-stop.md#closed-data-windows)
across venues for each affected asset, including lookbacks, aggregates and labels.
Pre-registration history stays historical. Drop overlapping episodes before reading.
If the source cannot isolate forbidden data, stop.

- Reserve BTC and ETH across all venues on `[2026-09-29, 2026-12-15)` for all tracks,
  including benchmarks. Leave the backward holdout unassigned. No exam is scheduled.
  The first full forward quarter after v2 ends on 2027-03-31, after the trading gate.
- Maintain the HYP-031 test-year reservation. The only overlap allowed for Bybit C5
  is [previously seen](seen-windows-registry.md#bybit-public-history) BTC/ETH funding
  and four-hour spot and linear perpetual bars on `[2024-10-01, 2026-09-29)`.
  No minute, tape or open interest data are released by this exception.
- Any non-Bybit C5 branch (OKX Europe, or another venue or fixed two-venue pair selected
  under r5 after merge) must set `T0 = max(first shared full UTC day with native coverage,
2024-10-01 00:00 UTC)`, keeping pre-`2024-10-01` data and the backward holdout untouched.
  For venues or pairs with shared native history from `2024-10-01` or earlier (such as
  Kraken or Hyperliquid), C5 diagnostics must pre-register a fixed-length window inside
  the discovery year `[2024-10-01, 2025-10-01)` so `[2025-10-01, 2026-09-29)` stays
  unspent on those venues; note that Hyperliquid `[2024-09-30 16:00, 2025-10-01 00:00)` is
  already `outcomes`-seen ([registry row 60](seen-windows-registry.md#other-venues-public-history)).
  Only products launched after `2025-10-01` without discovery-year history (such as OKX
  Europe X-Perps or Bitstamp perpetuals) may pre-register a fixed window inside
  `[T0, 2026-09-29)`. Require metadata confirming at least 90 consecutive full UTC days of
  shared native history before fetching; without confirmation record `INSUFFICIENT_DATA`
  without fetching. Respect [seen-windows exposures](seen-windows-registry.md) and the 24
  closed intervals above. No global swap or cross-venue proxy substitute and no dates on
  or after 2026-09-29. Register at most one branch and its exact fixed bounds before
  requesting data. No historical C5 branch provides independent evidence. I26 requires its
  own data decision.

## 1. Rules: laboratory and exam

1. **Laboratory = the discovery year,** decisions 2024-10-01 to 2025-09-30, Bybit public
   history. A stopped family's returns may be read there under a written laboratory
   protocol, fixed before the read: horizons, costs, exits and variants. Every variant
   is counted in the [discovery ledger](discovery-ledger.md); a laboratory result is
   never evidence by itself.
2. **The primary measure is net, as traded:** the cluster mean net at the protocol's cost,
   funding included. Beside it, the **market-adjusted net** (minus BTCUSDT, and minus the
   median of liquid perpetuals over the same minutes, with the median's pool fixed point
   in time before the read) must stay positive. A matched control and its excess are
   diagnostics and gate nothing.
   A **portfolio report** is required beside the per-event net: slot occupancy, every
   skipped signal with its reason, daily PnL on the available capital and drawdown, with
   the number of slots set from the event rate before the read. A rarer filter can raise
   the mean trade and lower the money made on the capital, and the report must show it.
   The owner-accepted B3a amendment below uses a BTC-only nomination gate and defers
   the liquid-pool median to a non-gating diagnostic; the implementation must be published before outcomes. The portfolio report remains mandatory, but
   its one-slot result is not an event-level nomination gate.
3. **The guards stay:** the floor of counts, symbols and weeks; the ISO-week block bound;
   without the top 5 symbols and the top 5 weeks; both halves.
4. **Exams are scarce and assigned now:**

   | Exam window                                   | Assigned to                           | Read                                       |
   | --------------------------------------------- | ------------------------------------- | ------------------------------------------ |
   | HYP-031's test year, 2025-10-01 to 2026-09-28 | track B (HYP-031 family) only         | once, as one frozen batch (below)          |
   | Backward holdout, 2023-02-01 to 2024-09-15    | unassigned (track A closed)           | once for a future frozen batch             |
   | Forward data after v2's terminal state        | renewable: one fresh quarter per exam | from the quarter after v2's terminal state |

5. **One signal code** for history, paper and live: the laboratory, the exam and the
   paper or live run call the same function on the same record of what was known at
   decision time. A strategy whose paper or live signals cannot be reproduced from its
   recorded inputs stops at paper.
6. Apply the [v3 boundaries](#data-boundaries-for-v3), record the registry row before
   every fetch and keep per-action approvals. Bybit USDT perpetuals remain the only
   derivatives execution venue.

## 2. How the tracks run (revised 2026-11-12)

On 2026-11-11 another agent read the returns of HYP-032, HYP-033, HYP-034, HYP-031 before settlement and a Bybit against Hyperliquid screen on the discovery year, in scratch, with no protocol fixed before the read. The per-line counts it reported (6, 33, 16, 10 and 5) add to 70, plus a seconds block on 8 settlements; its own total said 68. These counts mix rules and diagnostic cuts, and the split into rules, cuts and events cannot be rebuilt, so 70 is a lower bound for the variants seen. Its scripts were deleted; its command output survives in the session's logs on the owner's machine, indexed with digests in the [evidence index](exploratory-reads-2026-11-11-evidence.md). The figures below are reconstructed from that output, except the Bybit first-minute move, found only in the agent's prose. The agent's statement that the test year, the holdout and the v2 blind window are untouched is recorded as its own; the logs cannot prove a negative.

A second series followed the same night: 54 configurations of pump long, post-pump short and maker entry, scripts and results kept and their digests rechecked, no network request. The maximum t was 0.97 and nothing goes to a holdout. Its maker cells measured adverse selection: the signals whose limit order never filled in the model were the best ones. With both series, at least 124 variants of the discovery year have been seen outside a protocol. The reads are recorded in the
[seen-windows registry](seen-windows-registry.md) and the
[discovery ledger](discovery-ledger.md); they decide the plan as follows:

- **Track A is closed, as a priority decision.** No HYP-033 successor is registered on the discovery year after 33 variants of its returns were seen; its best cell (F < 0 without high G, +81 bps) is carried by 19
  market-wide hours, isolated impulses lose, and a one-slot book loses 61 bps per trade.
  HYP-034 and HYP-032 are closed too. The holdout batch is not spent on any of them. These reads do not by themselves rule out a future protocol on a clean, unseen window; the budget simply goes to track B.
- **Track B was the only track, on 4-hour contracts (closed 2026-11-14, section 3).** With a decision-time signal
  (F_hat at t - 1 h from hourly premium) the long into settlement made +55.3 bps gross on
  4-hour contracts (1,026 clusters, 206 symbols), +25.3 +- 19.8 after a 30 bps taker
  round trip, but -2.0 without the top 5 symbols; on 8-hour contracts it lost before
  costs (-4.7 gross). **4-hour contracts were chosen after seeing these returns;** that choice is part of the selection history and is counted in any later confirmation. B1 fetches and reports every interval, but B2 for 4-hour contracts starts only when the 4-hour group passes on its own: S1 on the 4-hour settlements with the same thresholds and minimum counts, and the 4-hour group's own event floor at the chosen d. A pooled `pass` is not enough. 1-hour and 2-hour contracts go on only if B1 shows the same for their own group.

## 3. Track B: HYP-031 family, entry before settlement

Consolidation checkpoint, 2026-11-13: #591 publishes the canonical four-hour B1
result and bounded B2 source history, including the prior local-only registration
gap. Preserve the other all-class B1 branch/snapshot, without a duplicate report
or automatic threshold substitution. The [entry pilot](b2-entry-pilot-result-2026-11-13.md)
is complete; execution identification remains unresolved. Discuss this result
before a larger corpus or B3. The [power-method note](power-design-budget-2026-11-13.md)
opens no new candidate and does not reopen track A. HYP-038 radar cases retain
their separate recorded boundary. The v2 stop grants no new read.

**B3a completed 2026-11-14:** both fixed taker policies fail on mature negative
net30 (-26.03 / -20.43 bps), after the owner separately authorized the formal
read from published clean `45fc1a1`. [Result](b3a-discovery-result-2026-11-14.md).
These taker variants stop. The fixed budget verdict is
`maker_source_review_needed`, not a maker pass or the both-below-15 spending
pause. Any next work must first resolve maker source/sizing/exit feasibility
under the already frozen model; no larger archive, exam or order is released.

**Track B closed 2026-11-14.** The maker review required by that verdict ends
in no budget: at B3a's central estimates the frozen maker version is at best
-3.5 / +2.1 bps before adverse selection, below what a test year can confirm.
See the [closure](track-b-closure-2026-11-14.md). Sections below keep the
original track B plan as a record; B3b, B4 and later stages do not run.

**Question.** On Bybit USDT perpetuals with extreme negative funding, does a long opened
by a resting limit order about 30 minutes before settlement and closed at or just before
settlement earn more than its costs, on the test year?

**Why it is worth a feasibility study.** The minute discovery's pre-settlement
diagnostic was **+35.5 bps gross** (long, t - 30 min to t, 4,928 events, 357 symbols, 53
weeks; `result.json`). That number **does not carry over**: its events were selected by
the rate settled at t, which a decision at t - 30 min does not have. The mechanism is a
schedule (funding collectors buy before the snapshot), our size fits thin instruments,
and 30 minutes means no latency race.

**What can kill it, in order:**

1. **The signal at decision time (B1, a short study of its own,
   [design](bybit-presettlement-feasibility-v1.md)).** The signal is the **uncapped rate
   implied by the premium** observed by t - d, computed with the published formula, plus
   a filter of the strategy's own: **extreme funding in the past week** (a settlement at
   or below -0.30% within the 7 days before t - d). Historical caps are not published and
   a past settlement does not prove the cap in force, so B1 does not claim to rebuild the
   capped rate, nor the rate Bybit displayed; the displayed rate is a live check for the
   shadow stage. Forecasts are rebuilt at each decision time from the settlements known
   then. S1 first checks that the formula reproduces settled rates (2 bps, and the -0.30%
   classification on each side of the trigger), with minimum counts and coverage. The
   event list is rebuilt from scratch; nothing of the old 4,928 events or of +35.5 bps is
   reused as a result. **B2 starts only on B1's verdict `pass` for the 4-hour group on its own (section 2);** `insufficient_validation`,
   `not_reconstructible` and `insufficient_events` stop the track or send it back to
   design.
   **B1 completed 2026-11-13:** the registered prior-only 4h report passes at
   d30/d15/d10, with 1,637/1,594/1,574 events. Both pooled S1 and the 4h group's own
   S1/S3 gates pass. Other classes remain `not_fetched`. See the
   [result](bybit-presettlement-feasibility-result-2026-11-13.md). B2 scope and
   execution-model work is next; no strategy economics or test-year result follows
   from this feasibility pass.
   **B2 metadata completed 2026-11-13:** the official archive source is confirmed;
   all 724 decision symbol-days have known-size book/tape files, 75.79 GB in total.
   The source-quality pilot plus two depth-format fixtures is 1.56 GB under a
   2 GiB transfer cap; no archive body or fill result has been read yet. See the
   [scope result](bybit-presettlement-b2-scope-result-2026-11-13.md).
2. **Costs.** At a 30 bps taker round trip about +5 bps would remain, which does not
   trade. The case rests on a **maker entry** (0.02% fee, no spread paid), simulated with
   the strategy's **order book fill model** (`ob500` from 2023-01-18, volume-limited
   primary, looser model as sensitivity). The protocol fixes the maximum wait of the
   limit order, what happens to an unfilled or partly filled remainder, and counts every
   missed signal: a result on filled orders only is not a result. Limit orders fill most often when the price moves against them; the fill model must show the edge survives that. The 2026-11-11 pump-short lab measured exactly this, with fills decided by its bar model. In its 16 hourly configurations 15.9 to 35.6% of signals never filled; the taker Net30 of the unfilled group was +82.1 to +239.9 bps and of the filled group -151.0 to -8.4. In its 2 minute configurations 7.0 to 15.5% never filled, at +200.1 to +253.1 against -86.3 to -64.1. B2 therefore reports, for every configuration, the modelled fill share, the taker net of the filled and of the unfilled group, and the maker result over all signals.
3. **Exit and funding.** Exiting before t forfeits the payment; holding through t
   collects it but meets the first-minute fall. Both are fixed exits, declared before
   the read; no exit is tuned on the year.

**Steps.**

| Step | What                                                                                                      | Needs                      |
| ---- | --------------------------------------------------------------------------------------------------------- | -------------------------- |
| B1   | Feasibility: uncapped premium-implied rate at t - d plus the past-week filter; S1; event list by interval | fetch go (discovery year)  |
| B2   | Maker fill model on the order book archive for the events' minutes, discovery year (only on B1 `pass`)    | fetch go                   |
| B3   | Laboratory read: net of taker and maker versions, both exits, portfolio report, by settlement interval    | owner go to read returns   |
| B4   | Protocol frozen (trigger, entry, exit, costs, fill model), then **one exam read on the test year**        | colleague review, owner go |
| B5   | Shadow run: the order path without sending orders (placement, cancel, timeout, partial fills, recovery)   | deploy go                  |
| B6   | LIVE_PROBE at USD 50 for real fills, under the scaling rule (section 6)                                   | owner go                   |

**The test year is read once, as one frozen batch.** Every candidate that goes to it, and
its criteria, is frozen before the read, with the batch's multiplicity counted, and the
results come back together, so the first cannot steer the choice of a second. Only the pre-settlement long goes to it.

### B3 staging amendment, accepted 2026-11-13 before outcomes

The owner accepted the revised [B3a design](b3-economic-screen-proposal-v1.md)
with "ну значит го го го" after the review response. It changes
the combined B3 read above into a cheap, minute-resolution taker read first
and a separately gated native maker read later. No B3 fetch or outcome read
has happened. Before the taker read, freeze both stages to B1's exact 1,637
d30 events and the exits one minute before and one minute after forecast
settlement. Maker retains B2's primary one-second arrival, 60-second wait,
eligibility assumptions and full opportunity denominator. B3a's next-minute
taker entry is a different policy, not an approximation of that maker order.
No parameters or sample may be tuned on B3a; any later maker read is openly
exposed discovery rather than an outcome-blind independent test.

The other accepted exceptions are explicit: no new 50 bps planning-MDE gate for
this bounded discovery read; the portfolio remains a required diagnostic,
not a nomination gate; BTC-adjusted net stays a gate, while the expensive
liquid-pool median is deferred and non-gating. These changes do not waive
HYP-037's stop or promote discovery into evidence.

The design fixes a spending decision before outcomes: with adequate coverage,
if both exits' upper 97.5th-percentile week-bootstrap means of price return
plus funding before execution costs are below 15 bps, pause track B's larger
maker expenditure and keep the exam closed (`track_b_paused_budget`). This is
a budget decision, not a mathematical upper bound on maker EV: maker prices,
timing and fill selection differ. A value above the hurdle permits only
further source/budget review, never a maker pass or automatic archive fetch.

The future maker tape policy permits registration of only [t minus 5 minutes, t plus 2
minutes) for these same event instruments and forecast settlements at the
later maker stage. Exact keys, hashes, next-day coverage and a budget must be
published in main before that read. All other reserved trade-tape minutes
stay closed. B3a itself fetches klines only and has no tape-read permission.
Implementation and seen-windows registration in main still precede any B3a
read. The future maker tape windows remain unread and need their separately
bounded stage invocation; acceptance does not release a full archive or exam.

**The seconds-level short after settlement is out of this plan** (2026-11-11). Bybit's
help center warns that whether a position takes part in funding is uncertain within
+-5 seconds of the settlement timestamp, and the settled rate was published 0.4 to 3.6 s
after t in the one live check. So an entry would come after t + 5 s. That warning does
not show that the price move is gone by then, nor that a later entry is safe; how much of
the first-minute move remains was never measured. It is recorded in the ledger as
parked, untested, with that reason.

## 4. Track A: closed

See section 2. HYP-037 stopped at its calibrated power gate (#584, MDE 123 and 73 bps)
before any return was read, and it is not reopened; the three candidates declared
on 2026-11-11 (all impulses, F < 0 with high G, F < 0 alone) were read in the
exploratory session, and their results are in the ledger.

## 5. Screens excluded from this plan

- **Bybit against Hyperliquid funding and basis:** excluded from the current budget, as a priority decision; the screen does not show the trade loses. The 2026-11-11 screen (817 settlements, 68 shared coins) found the funding difference at t (+44.6 bps) mostly gone over the next 4 hours (+11.8). Its best regime (8-hour Bybit contracts, short Bybit and long Hyperliquid for 4 hours, +51.2 gross) gets +28.5 of it from the basis. A short on Bybit returned +54.0 bps on average in the first minute after settlement (median +44.9, 95 of 97 regime A events, from the saved output), but Hyperliquid's price for that minute was not fetched (4-hour candles only), so whether the basis converges in the first minute, and how much would remain after t + 1 min, are unverified assumptions. Bybit's +-5 second funding warning concerns the seconds around t, not the whole first minute. The 1-hour regime is carried by five pumped coins. Venue access from Poland
  is still `unknown`. Ledger: "Bybit vs Hyperliquid (exploratory)".
- **Hyperliquid positions as a feature.** The current-position endpoint cannot
  reconstruct the 2024–2025 state. Section [Schurfer v3](#schurfer-v3) allows a
  feasibility review of other sources. Using positions in a model needs a separate decision.

## 6. Capital: the registered scaling rule

No new ladder. Size moves only under [strategy v2's scaling rule](research-strategy-v2.md)
(section "The scaling rule"): checkpoints at **50, 200 and 500 trades** and only there;
an allowed loss of edge δ fixed before the first live trade; the size goes up one step
only when the lower one-sided bound of (live mean minus the exam's estimate) is above
minus δ, with the dependence between trades and the number of checkpoints accounted
for; costs within the model's tolerance; drawdown within a dollar limit set in advance.
LIVE_PROBE's loss threshold L and its records stay. With a 3% per-trade spread the early
checkpoints mostly test costs and risk, so the first steps are slow by design.

## 7. Calendar

| When           | What                                                                            |
| -------------- | ------------------------------------------------------------------------------- |
| 11-11 to 11-17 | this plan reviewed and decided; 11-15 restore drill; ~11-17 disk growth reading |
| 11-12 to 11-14 | B1, B2 pilot and B3a done; track B closed 11-14                                 |
| 11-14          | HYP-036 power audit and economic pilot: `stop_spending`                         |
| 11-30 00:00    | HYP-012 v2 checkpoint, administrative stop recorded 2026-12-15                  |
| 12-01 to 12-15 | Track B closed. No B3b or B4.                                                   |
| 12-15 to 01-15 | No exam read. HYP-031 stays reserved under the v3 boundaries.                   |
| by 2027-02-11  | Trading gate above. Without an untouched-window pass, enter maintenance.        |
| 2027-03-31     | Owner reviews ML-02 and Smart Money independently.                              |

## 8. Approvals and what does not change

- **Owner approval per action** covers each fetch, returns read, storage transfer
  (including ML3), paid request, production change, deploy, migration, worker stop
  and LIVE_PROBE start. Record the scope and date before the action.
- **Review** requires agreement on design before building and independent review
  before merge. Register data use and variants in the appropriate ledgers.
- **Production** stays unchanged. Map dependencies and rollback before requesting
  any v2 capture, shadow or group 2 change.
- **Excluded** are new execution venues, latency infrastructure, liquidation-map
  trading, early ML outside ML-02, HYP-024 and other closed lines.
