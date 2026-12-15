# HYP-012 v2 administrative stop and blind-window closure

Status: **amendment to [source-lead-forward-cohort-v2.md](source-lead-forward-cohort-v2.md),
registered before any v2 return was read.** No v2 formal claim exists, and the cohort
had zero qualified Bybit episodes at the
[2026-10-01 audit](source-lead-v2-identity-accrual-audit-2026-10-01.md). This amendment
changes neither the v2 estimand, cost model, evidence floor, concentration caps nor its
single-read rule. It adds three things the contract lacked: a capture deadline, an
outcome-blind accrual rule that can close the cohort before that deadline, and an exact
end to the v2 blind window.

## Why

v2 waits for its first 100 resolved episodes over 4 UTC weeks, however long that takes.
The audit found the first 59 hours produced two source-eligible captures on registered
Bybit routes and no qualified episode. Without an end, the cohort can hold the blind
window open indefinitely while it is very unlikely to reach its floor.

The [cost and power planning report](cost-power-planning-v1.md) is context, not the
source of this rule. How many episodes a given effect needs depends on the dispersion and
dependence of returns: for 100 bps net at 80% power its HYP-012c scenario needs 151-250
resolved episodes, while its HYP-012b scenario is only bounded to 100-1,500. Flow sets
the calendar time. The report does not redefine the registered v2 floor of 100.

## The rule

### Capture deadline

A capture whose `source_first_observed_at` is at or after
`COHORT_CAPTURE_DEADLINE = 2027-03-31T00:00:00Z` (cohort start plus 183 days) never enters
v2. The formal reader's qualified-episode query enforces this upper bound
(`source_lead_forward_cohort_qualified_episode_v2`). 183 days is an administrative
ceiling chosen here; it does not follow automatically from the planning report.

### Checkpoints

At each checkpoint instant C (00:00 UTC), the rule counts the qualified v2 episodes on a
tradable venue whose exit bar had closed by C (`episode_is_matured(entry, C)`). The cohort
continues when that count reaches the frozen minimum and is stopped otherwise:

| Checkpoint (00:00 UTC) | Days since start | Days to deadline | Minimum to continue |
| ---------------------- | ---------------: | ---------------: | ------------------: |
| 2026-10-31             |               32 |              151 |                  12 |
| 2026-11-30             |               62 |              121 |                  28 |
| 2026-12-31             |               93 |               90 |                  45 |
| 2027-01-31             |              124 |               59 |                  64 |
| 2027-02-28             |              152 |               31 |                  81 |
| 2027-03-31 (deadline)  |              183 |                0 |                 100 |

**The table is the rule.** Its justification is a Poisson projection: k continues if
`k + U(k) / elapsed_days x remaining_days >= 100`, with U(k) the one-sided 95% upper
bound on a Poisson mean after k events. That projection is optimistic (it also assumes
every qualified episode resolves), and it is a model: clustered pumps, regime changes and
outages can break it. It is not a 95% guarantee about future accrual, and the repeated
monthly checks carry no joint guarantee. A test pins the table to its justification so
the two cannot drift.

### What is counted, and when

- **Outcome-blind.** The snapshot selects capture ids, capture and entry timestamps,
  canonical asset and target venue only (`source_lead_forward_cohort_accrual_snapshot_v1`).
  No book, liquidity, instrument, price, exit bar or return is read. Resolution status,
  which needs exit bars, is deliberately not used: a matured qualified episode is not
  yet a resolved one, so the count is an optimistic upper bound on resolved episodes.
- **Fixed snapshot per checkpoint.** The counted set is the qualified rows with
  `created_at < C` and capture time in `[2026-09-29, C)`. It is defined by the stamp, not
  by what was visible at C: qualification rows are insert-only, but `created_at` is
  `NOW()`, the start of the inserting transaction, so a transaction begun before C and
  committed after it adds a row stamped before C. The set is therefore **final only
  once no transaction that began before C is still open** in the database. Before
  evaluating C, the rule checks `pg_stat_activity` for open transactions started before
  C, and for sessions whose state its role cannot see. If there is either, it decides
  nothing (`snapshot_not_final`) and must be run again later. Once final, every
  snapshot of C is identical, however late it is taken.
- **Missed and repeated runs.** A run evaluates every due checkpoint in order, each on its
  own final snapshot, and records the first one that stops. A late run therefore reaches
  the same decision as an on-time run, and a rerun replays the stored decision artifacts
  or refuses.
- **The reader cannot skip a checkpoint.** Before its first read the formal reader runs
  the same evaluation of every due checkpoint, before it loads any episode, book or quote
  and before it can claim. A checkpoint that stops the cohort stops it there; one that
  is not yet final refuses the read. The reader reads the database clock once and uses
  that instant for the due checkpoints, for maturity and for membership: a first read
  admits only qualifications stamped before it, exactly like the administrative
  snapshot, so a qualification written later (even for an older, matured capture)
  cannot join a claim the checkpoints did not see. The outcome no longer depends on
  which command runs first. A claim that already exists is resumed on its stored
  prefix, without re-evaluation or a membership bound, because a started read is
  never rewritten.
- **Non-tradable qualified rows.** The v2 reader refuses a cohort with a qualified episode
  outside `TRADABLE_VENUES`; the rule refuses the same way rather than counting around it.

### At the deadline

- Fewer than 100 matured qualified episodes at 2027-03-31: the rule stops the cohort.
- 100 or more: the rule does not stop it, because only resolution status can tell whether
  the registered checkpoint is reachable. The formal reader decides, on captures before
  the deadline only. It runs once; if, 24 hours after the deadline (so every such capture
  has qualified and matured), it still cannot find the checkpoint of 100 resolved
  episodes over 4 weeks, it records the administrative stop
  `checkpoint_unreached_at_deadline` instead of waiting. That decision uses resolution
  status only, never a return.

## The terminal state

A stop is recorded once in `app.formal_read_claims` with status `admin_stopped`, a
`terminal_reason`, the closed capture ids and the SHA-256 of its decision artifact
(migration 0057). It uses the same unique key as a formal claim:

- **Atomic choice.** The stop is an insert that does nothing on conflict. Whichever of
  the stop and the formal claim is inserted first wins; the loser is refused.
- **A started or completed read is never rewritten.** If a formal claim exists, the stop
  is refused and the claim is untouched. A database trigger also forbids any update that
  turns a claim into `admin_stopped` and any update of a terminal row.
- **The reader refuses first.** The formal reader checks for a recorded stop, then
  evaluates the due checkpoints, before it loads any qualified episode, book or quote;
  its claim attempt still refuses a stopped cohort if a stop lands in between.
- **The closing checkpoint never moves.** A rerun with a different reason or artifact is
  refused.

Decision artifacts are written once under `runtime/research/hyp012-v2-administrative-stop/`
(`checkpoint-YYYY-MM-DD.json`, or `deadline.json` for the reader's deadline stop), with
SHA-256 sidecars, and are covered by the nightly research backup.

## What a stop means

- **Not a `fail`.** It is a throughput no-go: the cohort could not plausibly reach its
  registered floor in time. It says nothing about the sign or size of the edge.
- **The closed episodes stay closed.** Every qualified v2 capture before the stop's
  boundary (C for a checkpoint stop, the deadline for a deadline stop) is listed in the
  stop row and its artifact, together with its **closed data window**: its canonical
  asset, from its entry to the close of its 30-minute exit bar. Their returns are never
  computed, by v2 or by any other study.
- **No reuse as forward evidence.** Closed v2 episodes are not a future cohort's
  confirmatory sample just because their returns were never read. A successor that
  widens the identity universe, adds venues or changes the rule is a new version with its
  own registration, activation date, power calculation and stopping rule. Its
  prospective sample starts after that activation, and old captures are never
  requalified under the new universe.

## End of the v2 blind window

Until now, nothing on or after 2026-09-29 could be read for any venue before the v2
formal read, because pumps are shared across venues and reading them would unblind v2.
If v2 is stopped, that read never happens, so the condition is replaced:

1. **The blind window ends when v2 reaches a terminal state:** its completed formal read,
   or a recorded administrative stop. Until then it stands exactly as before.
2. **After a stop, the closed data stays unread, through any venue and any window.** No
   later study may use data of a closed episode's canonical asset, from any venue,
   timestamped inside a closed data window. An episode of a later study is excluded
   when **any** window it uses on that asset intersects a closed window: feature
   lookbacks, labels and outcome horizons alike, not only its decision time. A decision
   at 12:32 with a one-hour lookback reads 11:32 to 12:32 and is excluded by a closed
   window 12:00 to 12:31; so is a decision at 11:50 whose outcome horizon reaches 12:10.
   Excluded episodes are dropped, never imputed. A study that cannot map an instrument to
   a canonical asset applies the exclusion by base ticker. Cross-sectional inputs mask
   the closed windows of the affected assets. The windows are listed in the stop
   artifact (`closed_windows`) so this can be enforced mechanically.
3. **Other data on or after 2026-09-29 becomes available only to a study registered after
   the terminal state**, under that study's own protocol. Data dated before its
   registration is historical for it (discovery or validation), never prospective.
4. **A stop authorizes nothing else.** It does not start a new data feed or canary, does
   not change the 2026-10-31 research-slot decision, and does not allow reading HYP-015
   or any other cohort outside its own registered rules.

## Operations

- The rule runs with `make prod-hyp012-v2-administrative-stop` from a clean `main`, on
  or after each checkpoint. It is idempotent; a run before 2026-10-31 evaluates nothing.
- A run that reports `snapshot_not_final` decided nothing: a transaction begun before
  the checkpoint (for example a long backup) is still open. Run it again later; if it
  keeps refusing, inspect `pg_stat_activity`. Every production service connects as the
  same database role, so the rule can see every session's state.
- The capture and shadow workers are a separate operational decision for the owner.
  Their continuation never extends v2: the deadline bounds the reader's query.
- Waiting for passive v2 accrual does not hold the main development slot. The 2026-10-31
  reassessment remains a decision about spending and research direction.

## Checkpoint record

| Checkpoint | Evaluated (UTC)  | Matured qualified | Minimum | Decision | Artifact SHA-256                                                   |
| ---------- | ---------------- | ----------------: | ------: | -------- | ------------------------------------------------------------------ |
| 2026-10-31 | 2026-11-05 13:31 |                20 |      12 | continue | see `checkpoint-2026-10-31.json.sha256` on production              |
| 2026-11-30 | 2026-12-15 00:59 |                24 |      28 | **stop** | `bc59e89f6474d075aca2a2470aed5924a4aa5b8cca1ee4853b4b9c4698e003ed` |

**v2 is terminal: administratively stopped at the 2026-11-30 checkpoint.** The rule ran
once with `make prod-hyp012-v2-administrative-stop` on 2026-12-15, on the owner's go,
from the clean production checkout of `main` at
`be0ef4f932f5450887bb7ec142744d483ea44322` (the rule's code is identical on `a0334d9`).
It printed `stopped` with reason `accrual_below_rule:2026-11-30`. The 2026-11-30
snapshot was final. The run was late, but the outcome does not depend on that:
checkpoints are evaluated in order on fixed snapshots, so the 29 qualified captures
visible on 2026-12-15 could not change the 2026-11-30 decision.

- Claim row: `app.formal_read_claims`, study `HYP-012`, contract
  `source_lead_forward_cohort_v2`, status `admin_stopped`, 24 closed capture ids,
  `closed_capture_ids_sha256`
  `2b05383a65f3e7b974055180ea5407071fc1a9f9f133f0d2ade36cec7d7955aa`.
- Artifact: `runtime/research/hyp012-v2-administrative-stop/checkpoint-2026-11-30.json`
  (5,213 bytes), its sidecar matches.
- No book, quote, exit bar or return was read by the rule, by the read-only count that
  preceded it on the same day, or by this record. It is a throughput no-go, not a `fail`.

### Closed data windows

Under [End of the v2 blind window](#end-of-the-v2-blind-window) item 2, no later study
uses data of these assets, from any venue, inside these windows. Copied from the artifact's
`closed_windows`; the artifact is authoritative.

| Capture | Canonical asset  | From (entry)                | To (exit bar close)  |
| ------: | ---------------- | --------------------------- | -------------------- |
|    3370 | `asset:nom`      | 2026-10-01T16:28:36.766000Z | 2026-10-01T17:00:00Z |
|    3447 | `asset:zro`      | 2026-10-03T14:06:44.559382Z | 2026-10-03T14:38:00Z |
|    3449 | `asset:zro`      | 2026-10-03T14:18:44.106321Z | 2026-10-03T14:50:00Z |
|    3455 | `asset:zro`      | 2026-10-03T16:08:15.041463Z | 2026-10-03T16:40:00Z |
|    3456 | `asset:zro`      | 2026-10-03T16:36:06.272239Z | 2026-10-03T17:08:00Z |
|    3458 | `asset:zro`      | 2026-10-03T17:40:02.701060Z | 2026-10-03T18:12:00Z |
|    3459 | `asset:zro`      | 2026-10-03T19:14:41.137216Z | 2026-10-03T19:46:00Z |
|    3524 | `asset:movr`     | 2026-10-05T08:53:39.505637Z | 2026-10-05T09:25:00Z |
|    3537 | `asset:movr`     | 2026-10-05T12:52:56.152053Z | 2026-10-05T13:24:00Z |
|    3538 | `asset:movr`     | 2026-10-05T14:16:57.030982Z | 2026-10-05T14:48:00Z |
|    3541 | `asset:movr`     | 2026-10-05T14:52:17.082724Z | 2026-10-05T15:24:00Z |
|    3835 | `asset:plume`    | 2026-10-11T22:11:30.891374Z | 2026-10-11T22:43:00Z |
|    3837 | `asset:plume`    | 2026-10-11T22:32:33.705081Z | 2026-10-11T23:04:00Z |
|    3861 | `asset:ava`      | 2026-10-13T14:30:12.605946Z | 2026-10-13T15:02:00Z |
|    3909 | `asset:br`       | 2026-10-16T14:21:55.616467Z | 2026-10-16T14:53:00Z |
|    3989 | `asset:chip`     | 2026-10-26T16:55:21.745190Z | 2026-10-26T17:27:00Z |
|    4179 | `asset:blur`     | 2026-10-30T18:45:09.177338Z | 2026-10-30T19:17:00Z |
|    4180 | `asset:blur`     | 2026-10-30T19:34:20.119705Z | 2026-10-30T20:06:00Z |
|    4182 | `asset:blur`     | 2026-10-30T19:52:48.190990Z | 2026-10-30T20:24:00Z |
|    4184 | `asset:blur`     | 2026-10-30T20:20:47.876040Z | 2026-10-30T20:52:00Z |
|    4612 | `asset:pieverse` | 2026-11-09T11:20:50.693436Z | 2026-11-09T11:52:00Z |
|    5266 | `asset:carv`     | 2026-11-20T11:49:12.843082Z | 2026-11-20T12:21:00Z |
|    5323 | `asset:vvv`      | 2026-11-21T23:16:08.350524Z | 2026-11-21T23:48:00Z |
|    5342 | `asset:br`       | 2026-11-22T15:55:37.871925Z | 2026-11-22T16:27:00Z |
