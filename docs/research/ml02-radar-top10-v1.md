# ML-02 Radar: daily top 10 against the strongest simple rule (protocol v1, draft r6)

Status: **draft r6, 2026-12-21.** r3 was merged as a draft on the owner's instruction. The
protocol counts as registered only when the line
`**Registered on YYYY-MM-DD at commit <sha>.**` stands as its own paragraph directly below
this one, with `<sha>` the commit of the reviewed text. Registration needs GPT's `AGREE`
on that commit, recorded in the card journal, and the owner's agreement, and adds that
one paragraph and nothing else to this file; the pilot checks the paragraph and GPT's
row. Until then no outcome is read. Written from documents, the ML2 data-quality result and
the catalog only. No label, return or outcome of any kind has been computed for this
question. Any later change needs a dated amendment before ML7 reads outcomes.
Checklist and journal: [ML-02 card](../consilium/schurfer-v3/claude-ml.md). Scope: the
[v3 program section](program-plan-2026-11.md#schurfer-v3). Ledger id: assigned at
registration (HYP-039 proposed). r2 to r6 answer GPT's reviews of 2026-12-16,
2026-12-17 and 2026-12-21; the last five sections list the changes.

**Registered on 2026-12-21 at commit e7c1b7d.**

## Question

Each day at 00:00 UTC, rank the Bybit USDT perpetuals eligible at that moment. How many
more instruments that end the next 72 hours at least 20% higher does a fitted model put
into its top 10 than the strongest simple rule does? This is a product question about
Radar's selection. It is not a trading test and cannot pass the trading gate of
2027-02-11.

## What the laboratory year can and cannot show

The laboratory window `[2024-10-01, 2025-10-01)` UTC is the most viewed data in the
program. The [seen windows registry](seen-windows-registry.md#bybit-public-history)
records, among others, HYP-032 exploratory returns at 4, 12 and 24 hours (row 48),
HYP-033 exploratory returns (row 49), HYP-035 daily 00:00 UTC cross-sections of 7-day
returns and ranks (row 38), and the 2026-11-11 exploratory reads of at least 124
discovery-year variants. Features close to the ones below have already been looked at
on this year. The laboratory therefore selects and freezes; only ML8 on an independent
window can give evidence. A laboratory result supports at most a request for that window.

## Data

One input, already restored in ML1 and checked in ML2. No new fetch is part of ML4 to ML7.

| Item     | Value                                                                                                                           |
| -------- | ------------------------------------------------------------------------------------------------------------------------------- |
| Snapshot | `runtime/research/hyp032/features-8522f0c.jsonl.gz`, SHA-256 `0c1c44972361221e88e96c49efe6e3f97ede351c6804d588cb279341cc234ee2` |
| Content  | Bybit v5 hourly klines, hourly open interest and funding history; live and `Closed` catalogs as of the 2026-12-15 fetch         |
| Universe | 672 USDT linear perpetuals trading in the window; 671 with data                                                                 |
| Quality  | ML2 v2, 2026-12-17: no fetch errors, no duplicate keys, 2 interior kline gaps (PUMPBTCUSDT), partial listing and delivery bars  |

Spot, premium index, the trade tape, long/short ratio, liquidations and other venues are
out of scope for v1. The snapshot holds nothing before 2024-10-01, so every lookback
starts inside the window. Report header fields follow AI_RULES: code revision,
dirty-tree state, snapshot hash, this protocol's commit and the variant list.

## Decision grid and timing

Decision times are `t = d 00:00 UTC` for every day `d` from 2024-10-16 to 2025-09-27,
347 days. The lookback is 337 hourly bars, the bars starting `t - 337 h` to `t - 1 h`:
336 hourly returns and an exact 14-day return. The first decision, 2024-10-16 00:00,
needs bars from 2024-10-01 23:00.

**Decision cutoff.** The ranking is stamped `t` and uses only inputs stamped before `t` as
listed below. It is computed and stored by `t + 10 min`, which is the actual decision time.
In W1 an input counts only if it has actually arrived by `t + 10 min`; a later arrival is
missing for that day under the eligibility rules, whatever its stamp. The laboratory uses
the same stamps and assumes they arrived by `t + 10 min`; W1 reports how often that failed.
`P0` closes at `t + 1 h`, after the decision.

A bar counts only when it is complete: its start `s` satisfies `s + 1 h <= t` for a
feature, and `s + 1 h` is not after the instrument's delivery or the window end. The
listing bar of an instrument that starts trading inside the window is never used.

| Input                    | Known at t when                                                                                                                                                                           |
| ------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Hourly kline             | Its start is at most `t - 1 h` (the bar has closed)                                                                                                                                       |
| Open interest point      | Its timestamp is at most `t - 1 h`. Bybit documents neither whether the 1 h timestamp marks the start or the end nor the publication delay, so one hour of lag is a laboratory assumption |
| Funding settlement       | Its timestamp is strictly before `t`; its interval is the gap to the previous settlement, never to a later one                                                                            |
| Listing                  | `launchTime` and the first actual kline, both past events at t                                                                                                                            |
| Catalog status, delivery | Never as a feature. They were fetched in 2026 and would leak delistings (ML2 finding 8). Delivery only marks which outcome bars are complete                                              |

## Label and price rule

- Reference price `P0`: close of the complete bar `[t, t + 1 h)`. One hour models the
  delay between the ranking and any use of it.
- Outcome price `P1`: close of the complete bar `[t + 72 h, t + 73 h)`.
- Hit: `P1 / P0 - 1 >= 0.20`, compared exactly as `P1 >= 1.2 * P0` in decimal
  arithmetic on the prices as published, so an exact 20% move is a hit. The end price counts, not the maximum on the way: a spike
  that fades before the end is not a sustained move.
- The label of decision `t` is known at `t + 73 h`. The last decision, 2025-09-27,
  needs the bar `[2025-09-30 00:00, 01:00)`, inside the window. No label uses data at
  or after 2025-10-01.
- The label is unknown when `P0` or `P1` is missing or partial (delisting, halt, gap) or
  rejected by the suspicious-price rule below. It is never replaced by a zero return or
  by the last price before the gap.

**Suspicious prices.** Checked only after registration, under the outcome-read approval.
A `P0` or `P1` bar is flagged when its high over low exceeds 3, or its close is more than
3 times or less than a third of the previous close. A flagged bar makes the label unknown
only if its turnover is zero or below 1% of the median hourly turnover of the 24 bars
before it. All 24 of those bars must be present and complete; if any is missing, the
flagged price cannot be checked and the label is unknown. For `P0` the 24 bars are always
in the lookback. Otherwise the flagged price stands: the size of a move alone is not an
error.
Flag counts are reported, with a sensitivity in which every flagged label is unknown.

## Eligibility at t

An instrument enters the day's ranking only if all of the following hold. Every exclusion
is counted by reason in the report, and a day with fewer than 50 eligible instruments is
dropped and counted.

1. **Not on the v1 pegged list.** The list is explicit and closed: USDCUSDT, FDUSDUSDT,
   USD1USDT, RLUSDUSDT (fiat-backed), USDEUSDT (the synthetic dollar of Ethena), XAUTUSDT
   and PAXGUSDT (gold-backed). Its basis: a token designed to track a fiat currency or a
   commodity whose issuer maintained the peg on the later of 2024-10-01 and the token's
   own listing, so RLUSD (trading since December 2024) is in. USTCUSDT is not on the list:
   its peg was abandoned in May 2022 and it trades as a floating asset. ETHBTCUSDT stays
   in the laboratory universe. Any change to the list is an amendment. ML2 finding 7.
2. **Age.** An instrument whose first actual kline is after 2024-10-01 00:00 needs that
   kline to start at least 338 hours before t, so the listing bar stays out of the
   lookback (findings 1 and 2). An instrument present from the snapshot's first hour is
   left-censored: it only needs condition 3.
3. **Klines.** All 337 bars of the lookback are present and complete. After any gap the
   instrument is out until 337 consecutive bars exist again: a fresh warm-up.
4. **Open interest.** Points at `t - 1 h`, `t - 25 h` and `t - 73 h` are present and
   positive, and at least 80% of the 337 hourly points of the lookback are present and
   positive. Zero open interest is treated as missing (finding 4).
5. **Funding.** At least one settlement in `[t - 8 h, t)`. Every settlement used by F13
   and F14 is after the first kline and has an earlier settlement in the snapshot, and no
   gap among them exceeds 8 hours (findings 5 and 6).
6. **Liquidity.** Turnover over the 24 bars ending at t is at least USD 2,000,000, the
   HYP-032 floor.
7. **Defined features.** All of F1 to F16 are finite. In particular the F9 denominator
   is positive.

PUMPBTCUSDT gets no special case. Its observations start with its first kline on
2025-05-28 23:00 (finding 3), so conditions 2 and 4 keep it out until about mid-June
2025, and its kline gap on 2025-07-09 forces a new 337-bar warm-up.

## Features

Frozen list, all computed only from inputs known at t. Each feature is converted into a
cross-sectional percentile rank within the day (average rank for ties) before any model
or rule sees it. `c_k` is the close of the bar starting `t - k h`, `OI_k` the open
interest point stamped `t - k h`.

| Id  | Feature                                                                                                                                     |
| --- | ------------------------------------------------------------------------------------------------------------------------------------------- |
| F1  | 24 h log return `ln(c_1 / c_25)`                                                                                                            |
| F2  | 72 h log return `ln(c_1 / c_73)`                                                                                                            |
| F3  | 7-day log return `ln(c_1 / c_169)`                                                                                                          |
| F4  | 14-day log return `ln(c_1 / c_337)`                                                                                                         |
| F5  | 24 h volatility: standard deviation of the 24 hourly log returns ending at `c_1`                                                            |
| F6  | 7-day volatility: the same over 168 returns                                                                                                 |
| F7  | 24 h range: (highest high minus lowest low of the last 24 bars) / `c_1`                                                                     |
| F8  | log of 24 h turnover                                                                                                                        |
| F9  | Turnover anomaly: 24 h turnover / median turnover of the 13 earlier whole days in the lookback                                              |
| F10 | 24 h open interest change `ln(OI_1 / OI_25)`                                                                                                |
| F11 | 72 h open interest change `ln(OI_1 / OI_73)`                                                                                                |
| F12 | Open interest notional `OI_1 * c_1` / 24 h turnover                                                                                         |
| F13 | Last settled funding rate times 8 h over its own interval (the gap to the settlement before it)                                             |
| F14 | Mean over the settlements in `[t - 72 h, t)` of each rate times 8 h over its own interval                                                   |
| F15 | Distance from the 14-day high: `c_1` / highest high of the lookback minus 1                                                                 |
| F16 | Days since the earlier of `launchTime` and the first actual kline, capped at 365. For left-censored instruments this relies on `launchTime` |

Funding intervals come from consecutive past settlement timestamps, never from the
catalog. Missing open interest points inside the 80% allowance are skipped, never
filled; no feature reads them.

## Models and simple rules

Every list is the top 10 by descending score. Ties go to the higher 24 h turnover, then
to the lower symbol in byte order.

| Id  | Ranking                                                                                                                                                                                 |
| --- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| B0  | Random: the exact expected Precision@10 of ten uniform draws, that is the day's eligible hit rate (no seed)                                                                             |
| B1  | F1, 24 h return                                                                                                                                                                         |
| B2  | F10, 24 h open interest change                                                                                                                                                          |
| B3  | F9, turnover anomaly                                                                                                                                                                    |
| B4  | Sum of the percentile ranks of F1, F10 and F9                                                                                                                                           |
| B5  | F5, 24 h volatility (the maximum-volatility rule of ML8 condition 3)                                                                                                                    |
| M1  | Logistic regression on F1 to F16 ranks centred at 0.5: L2, `C = 1.0`, lbfgs, 2,000 iterations, no class weights                                                                         |
| M2  | CatBoost on the same inputs: 500 iterations, depth 4, learning rate 0.03, `l2_leaf_reg = 3`, Logloss, `random_seed = 20261216`, `thread_count = 1`, no early stopping, no class weights |

These eight rankings are the complete variant list. There is no hyperparameter search.
The library versions are pinned in the ML6 code change; neither library is a dependency
of the repository yet.

## Walk-forward calendar

- Test folds are calendar months, February to September 2025 (September up to the 27th):
  eight folds, 239 decision days. Inference uses the evaluated weeks: the full UTC
  weeks from the first Monday on or after the actual first test decision to Sunday
  2025-09-21. A February start gives 33 weeks from 2025-02-03, a March start 29 and an
  April start 24. Days outside them are reported but not tested.
- Each fold trains from scratch on every eligible row with a known label whose decision
  is at least 4 days before the fold's first decision. Labels end at most `t + 73 h`, so
  no training label overlaps the fold, and decisions are at least 96 hours apart,
  above the required 72.
- Training rows with an unknown label are dropped and counted. Test rows are never dropped.
- Minimum for the first fold, counted only on labels known before the fold starts:
  90 training dates that pass the 50-instrument rule, and 100 positive labels spread over
  at least 30 instruments and at least 8 UTC weeks. If the February fold falls short, the
  first test month moves forward one month at a time for every variant alike. If April is
  still short, the verdict is `INSUFFICIENT_DATA`. This count is the first outcome read
  of ML7 and is mechanical.

## Freezing for ML8

Both choices use mean Precision@10 over the evaluated weeks, before any independent
window is requested.

- The frozen model is the better of M1 and M2. A tie goes to M1.
- The strongest simple rule is the best of B1 to B5. A tie goes to the lower id. Picking
  it on the same test days favours the rule, which is conservative for the model.
- The frozen model is refitted once on every lab row with a known label. The freeze
  record holds the code commit, the training cutoff (decisions up to 2025-09-27), the
  model file SHA-256, the rule id, this protocol's commit and the data rules above. No
  input rule changes after the freeze, including the open interest lag.

## Metrics and inference

- Daily `Precision@10` = hits in the top 10 / 10. The paired daily difference is
  `D_d = P@10(model) - P@10(rule)` on the same day and universe.
- Each full UTC week (Monday to Sunday) gets the mean of its evaluated days' `D`, all
  days weighted equally; each week then weighs equally. A day is lost only by the
  50-instrument rule. A week with fewer than 5 evaluated days is excluded and counted.
  The headline is the mean of the weekly means of the included weeks.
- **Calendar slots.** The evaluated span is a fixed sequence of `W` calendar weeks (33,
  29 or 24; 33 for the pilot). An excluded week stays in the sequence as an empty slot.
  It is never removed and its neighbours are never joined: two included weeks are
  adjacent only if they are consecutive calendar weeks. `n` is the number of included
  weeks.
- Its 95% interval comes from a circular moving-block bootstrap with blocks of 2
  consecutive calendar slots, so dependence across a week boundary (72-hour labels,
  market waves) stays inside a block. Each resample draws `ceil(W / 2)` block starts
  uniformly from the `W` slots with replacement, keeps the first `W` slots of the
  concatenation, and takes the mean of the included weeks among them; empty slots add
  nothing. A resample with no included week is redrawn and counted. 10,000 resamples,
  seed 20261216, percentile interval.
- A Newey-West interval with a lag of 1 week is reported as a check. With `x_w` the
  weekly mean, `m` the headline and `e_w = x_w - m` for an included week and 0 for an
  empty slot, the variance of the headline is
  `V_NW = (sum_w e_w^2 + sum_w e_w * e_(w+1)) / n^2`, where the second sum runs over
  consecutive calendar slots without wrapping (Bartlett weight 1/2, counted twice). A
  pair with an empty slot contributes zero. The interval is `m +/- 1.96 * sqrt(V_NW)`.
- Reported alongside, never as the headline: the same against B5 and against B0; mean and
  median 72 h return of the whole top 10; the worst low over `[t + 1 h, t + 73 h)`
  relative to `P0`; returns net of the day's eligible median; returns net of `beta * BTC`,
  with beta as defined in the next section; the difference without the best week (ties go to the
  earlier week) and without the asset that contributes most to `D`.
- **Repeated picks.** The unit is the instrument-day, so an instrument picked on
  consecutive days counts each day even though its horizons overlap. The report adds the
  number of distinct instruments among the hits, the share of hits from instruments in
  the same list on any of the 3 previous days, and `D` recomputed with those repeat picks
  removed from both numerator and denominator.

## Unknown labels

An unknown label keeps its place in the denominator. The base case counts it as a miss.
Two bounds are also reported:

- **Against the model:** the model's unknown picks are misses and the rule's unknown
  picks are hits.
- **For the model:** the reverse.

A symbol selected by both lists takes the same value in both, so it cannot move `D`.
If the conclusion differs between the two bounds, the verdict is `INSUFFICIENT_DATA`, with
the number of unknown labels.

## Basket return under unknown values (ML8 condition 3)

**Beta.** A pick's beta is the OLS slope of its 336 hourly log returns of the lookback on
BTCUSDT's over the same hours, clipped to `[-1, 4]`. The clip is part of the definition,
so every beta, known or not, lies in that range. Beta is unknown when BTCUSDT does not
have all 337 lookback bars. Each pick's adjusted 72 h return is
`a = r - beta * r_BTC` with `r = P1 / P0 - 1` and `r_BTC` the same ratio for BTCUSDT
over the same bars.

A day's basket value is the equal-weight mean of `a` over its ten picks. The period value
averages the days like `D`: evaluated days within included weeks, weeks weighted
equally. No pick and no day is dropped because a value is unknown; the weights stay as
above, and each unknown value is replaced by the bound that is provably on the far side:

| Unknown                 | Lower bound of `a`                                   | Upper bound of `a`           |
| ----------------------- | ---------------------------------------------------- | ---------------------------- |
| `r` only                | `-1 - beta * r_BTC` (a price cannot fall below zero) | unbounded (`+inf`)           |
| `beta` only             | `r - max(-r_BTC, 4 * r_BTC)`                         | `r - min(-r_BTC, 4 * r_BTC)` |
| `r` and `beta`          | `-1 - max(-r_BTC, 4 * r_BTC)`                        | unbounded (`+inf`)           |
| `r_BTC` (the whole day) | unbounded (`-inf`)                                   | unbounded (`+inf`)           |

The period lower bound `L` and upper bound `U` are the period value with every unknown
at its lower or upper bound. The return part of condition 3 **holds** if `L >= 0`,
**fails** if `U < 0`, and is `INSUFFICIENT_DATA` otherwise. One unknown pick return
makes `U = +inf`, so the part can no longer fail, but it still holds if `L >= 0`. One day
without BTC's 72 h return makes `L = -inf` and `U = +inf`, so the part is
`INSUFFICIENT_DATA` and ML8 cannot give `GO`. The counts of unknown returns, unknown
betas and days without BTC's return are reported.

The bounds that use the day's highest and lowest known returns and betas are reported
as a sensitivity only and never decide the verdict. The Precision@10 part of condition 3
uses the label bounds above. The laboratory reports the same bounds.

## Power

ML7 decides power with this method, fixed now. It powers ML8 condition 1 only (the lower
95% bound above zero when the true lift is 1/70); conditions 2 and 3 are not powered and
are reported as they fall.

- `s_w` is the standard deviation of the weekly means of `D` (base case) for the frozen
  model against the strongest rule over the evaluated weeks.
- Required weeks: `n = ((1.96 + 0.84) * s_w * k / delta)^2` with `delta = 1/70`,
  two-sided alpha 0.05 and power 0.80. `s_w` uses the included weeks with divisor
  `n - 1`. `k` is `sqrt(V_NW / (sum_w e_w^2 / n^2))` with `V_NW` and the calendar slots
  of the inference section, floored at 1.
- **Power not estimated.** With fewer than 2 included weeks, or when every included
  weekly mean is equal (`s_w = 0`, where `k` would be `0 / 0`), `n` is not computed. The
  status is `power_not_estimated`, never a required span of 0 weeks. In ML7 this is
  `INSUFFICIENT_DATA`.
- Available full UTC weeks, after a 337-hour warm-up and with every label matured, under
  the same week rule, for each window separately:
  - **W1, prospective.** Starts only after the freeze is merged and an approved daily job
    stores each day's frozen top-10 lists, hashed, by `t + 10 min` under the decision
    cutoff above, with the arrival time of every input. Labels must mature by 2027-03-31 00:00 UTC, so the last decision is
    2027-03-27 and the last full week ends 2027-03-21. A start on Monday 2027-01-04
    gives 11 weeks, on 2027-01-11 gives 10. The warm-up must not reach into the BTC and
    ETH reserve, so W1 cannot start before 2026-12-30.
  - **W2, the backward holdout** `[2023-02-01, 2024-09-16)`, reserved and unassigned.
    It is usable only if the owner assigns it, as one frozen batch, and only after its
    coverage of live and delisted instruments is confirmed. Decisions from 2023-02-16, the first
    with a full 337-hour warm-up, to 2024-09-12 give 81 full weeks, 2023-02-20 to 2024-09-08.
  - The HYP-031 test year is closed to ML-02.
- `INSUFFICIENT_DATA` and `STOP` refer to the registered comparison, frozen model against
  frozen rule, on the windows the owner has assigned. If `n` exceeds the weeks of every
  assigned window, ML-02 stops before ML8 and the decision goes to the owner.

**Pre-data sketch, from assumptions only.** With a per-pick hit rate `p` of 5% to 15%,
30% to 60% overlap between the two top-10 lists and a variance inflation of 1.5 to 2.5
from overlapping 72 h labels, the daily standard deviation of `D` is 0.06 to 0.13. The
required span for `delta = 1/70` is then 31 to 245 weeks, for a test against zero. W1
does not reach the favourable end, and W2 covers only part of the range. Unless the true
lift is several times larger than 1/70, the likely ML-02 outcome is `INSUFFICIENT_DATA`.

## Power pilot before model code

After registration, and only with the owner's approval of this first outcome read, run
the power method on a pair of simple rules before writing ML5 and ML6:

- Comparison: `D_d = P@10(B1) - P@10(B5)`, base case for unknown labels.
- Calendar and size: the 33 inference weeks, 2025-02-03 to 2025-09-21, every eligible
  instrument on each of those 231 days.
- Output: `s_w`, `k` and `n` for that pair, the label coverage and the unknown-label
  count. Nothing else is computed; the pair's mean difference is printed but cannot select
  anything.
- Records: a seen-windows row and a research-journal row before the run, the result in
  the card after it.
- **Run gate.** The pilot command asks Git, not its arguments, and refuses to open the
  snapshot unless: the working tree is clean; the protocol at `HEAD` carries exactly one
  registration paragraph; the registered commit exists, is an ancestor of `HEAD`, and
  holds this file exactly as it is at `HEAD` without that paragraph; the given snapshot
  hash equals the hash in the Data table; the card journal at `HEAD` has a row
  `пилот B1/B5 · разрешение` dated on or after the registration date that names the
  registered commit's first 7 characters and the window `2025-02-03..2025-09-21`, which
  records the owner's approval of this run; and the seen-windows registry at `HEAD` has a
  row naming `ml02_radar_v1 pilot` and the same window. The report records `HEAD`, the
  registered commit and the registration date.
- **Exact prices.** The label compares the published decimal prices. The pilot scans the
  snapshot for every close whose parsed float does not give back the same decimal and
  uses the published string there; the report counts such closes.
- `power_not_estimated` in the pilot is a budget pause and an owner decision, like a span
  above 81 weeks.
- Reading: the pair's variance does not bound the variance of the frozen model against the
  strongest rule from either side. If even the pair needs more weeks than W2's 81, the
  outcome is a budget pause and an owner decision, not a `STOP` of the candidate.

## Variants, reruns and records

- The registered variants are B0 to B5, M1 and M2, plus the B1 against B5 pilot. Nothing
  else is fitted or scored on the lab year under this protocol.
- A rerun after outcomes are read is allowed only to fix a documented code defect, with
  both runs reported; at most two runs in total. No feature, threshold, horizon or
  hyperparameter changes after any outcome is read.
- Each run is a row in the research journal and the card. Every outcome read needs the
  owner's approval, and a seen-windows row is added before it.

## Verdicts

The verdict vocabulary follows the [ML-02 card](../consilium/schurfer-v3/claude-ml.md):
`INSUFFICIENT_DATA` for too little power or missing data that changes the conclusion,
`STOP` for a powered miss, and `GO` only for ML8's analytical conditions on an
independent window. No verdict here authorizes orders. For ML8, the restrictions on both
underlying exposures of ETHBTCUSDT are checked when the window is assigned.

## Changes in r2 after GPT's review of 2026-12-16

1. **Availability and history bounds.** Lookback 337 bars, so F4 spans 336 hours and beta
   has 336 returns. First decision moved to 2024-10-16 (347 days). Age applies only to
   instruments listed inside the window; others are left-censored. Fresh warm-up after a
   gap. F13 and F14 use only past intervals, with an explicit rule when history is
   missing. F9 zero denominator and missing beta are defined. The open interest lag is a
   laboratory assumption; W1 records actual arrival.
2. **Label and evaluation.** End-price label kept. Partial `P0` and `P1` bars, unknown
   labels and suspicious prices are defined before any read. Repeated picks are counted
   per instrument-day with a concentration report. Training thresholds count eligible
   dates and require diversity of positives; any start shift applies to every variant.
3. **Freeze and windows.** The freeze record is listed. W1 starts after the freeze and an
   approved daily prediction store; full weeks recounted to the 2027-03-31 cutoff (10 or
   11). W2 needs assignment and a coverage check; 81 full weeks. Reserves include the
   warm-up and BTC.
4. **Power.** The calculation covers condition 1 only. Full weeks with equal weights,
   2-week moving blocks and a 1-week Newey-West lag handle dependence across weeks. The
   pilot has a calendar, size, metric and journal place; exceeding W2 means a budget
   pause, not a `STOP`.
5. **Universe.** The pegged rule is written out. USDe is described as a synthetic dollar.
   USTCUSDT stays in because its peg was abandoned before the window. ETHBTCUSDT stays in
   the laboratory.

## Changes in r3 after GPT's review of 2026-12-17

1. **W1 input cutoff.** The decision time is `t + 10 min`. Inputs that arrive later are
   missing for the day, and the laboratory uses the same stamps.
2. **Calendar.** Model choice, rule choice and power use the evaluated weeks of the actual
   start (33, 29 or 24). A week needs 5 evaluated days. The pilot keeps its fixed 33 weeks.
   W2 starts on 2023-02-16; it still has 81 weeks.
3. **Condition 3 under unknown values.** Unknown returns and betas are bounded. The result
   is `INSUFFICIENT_DATA` when the bounds straddle zero, or when more than 5% of days lack
   BTC's return.
4. **Pegged list.** Seven explicit exclusions for v1. The basis uses the later of
   2024-10-01 and the token's own listing, which covers RLUSD. USTCUSDT stays in.

## Changes in r4 after GPT's review of 2026-12-21

1. **Condition 3 bounds (P1).** r3 bounded unknown returns and betas by the day's known
   extremes, which do not contain them. Beta is now clipped to `[-1, 4]` by definition,
   an unknown return is bounded below by -100% and unbounded above, and a day without
   BTC's return is unbounded both ways instead of being excluded. The weights never
   change. The day's extremes stay as a sensitivity only.
2. **Gaps between weeks (P2).** An excluded week is an empty calendar slot. The block
   bootstrap draws blocks of 2 calendar slots, and Newey-West pairs only consecutive
   calendar weeks; a pair with an empty slot adds zero. `k` and the power formula use the
   same definitions.
3. **Closed in r3 and confirmed by GPT:** the W1 cutoff, the 33/29/24 calendar with 81
   weeks in W2, and the pegged list.

## Changes in r5 after GPT's second review of 2026-12-21

1. **Condition 3 wording (P1).** The table was right; the paragraph after it now says
   that an unknown pick return only rules out a failure, and a pass with `L >= 0` stays
   possible. A day without BTC's return gives `INSUFFICIENT_DATA`.
2. **Zero variance (P2).** Fewer than 2 included weeks or `s_w = 0` gives
   `power_not_estimated`, never `n = 0`.
3. **Suspicious prices (P2).** The turnover check needs all 24 earlier bars; otherwise a
   flagged price makes the label unknown.
4. **From the code review.** The hit threshold is compared exactly in decimal, and the
   pilot's run gate is written out: registration line, pinned snapshot hash, clean tree,
   a dated approval row in the card and a seen-windows row.

## Changes in r6 after GPT's code review of 2026-12-21

GPT agreed r5. r6 changes only how registration is written and checked, after GPT asked
that the pilot tie its run to the registered Git revision.

1. **Registration** is a separate paragraph below the status, and nothing else in the
   file changes at registration. The status no longer says "not registered", so the
   registered text stays true.
2. **Run gate.** Checked through Git: clean tree, the registered commit as an ancestor of
   `HEAD` with an identical file apart from the registration paragraph, the pinned
   snapshot hash, and an approval row and a seen-windows row that name the commit and
   the pilot window.
3. **Exact prices.** Published closes that do not survive the float parse are kept as
   strings for the label.
