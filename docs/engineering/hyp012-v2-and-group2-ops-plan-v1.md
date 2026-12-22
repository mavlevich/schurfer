# Operational plan for HYP-012 v2 and Group 2 maintenance shutdown (OPS1-OPS3, v1)

Status: **read-only engineering plan, 2026-12-22, audited against `origin/main` (`e1d48ca`).**
Authorizes and executes **no** production SSH access, container stop, timer change,
market-data request, or data deletion. Every operational step below requires a separate,
explicit owner decision before execution.

Related baselines:

- Consilium assignment (`OPS1`–`OPS3`):
  [gemini-carry.md](../consilium/schurfer-v3/gemini-carry.md#инфраструктура--только-план)
- Prior production snapshot (`2026-11-09`, revision `d87b3a2`, migration `0064`):
  [maintenance-inventory-2026-11-09.md](maintenance-inventory-2026-11-09.md)
- Terminal administrative stop of `HYP-012 v2` (`2026-12-15`, `24/28` at the `2026-11-30`
  checkpoint, status `admin_stopped` in `app.formal_read_claims`):
  [source-lead-forward-cohort-v2-administrative-stop.md](../research/source-lead-forward-cohort-v2-administrative-stop.md#checkpoint-record)
- Measured disk-growth rates:
  [disk-growth-budget-v1.md](../research/disk-growth-budget-v1.md) and
  [history-archive-design-v1.md](../runbooks/history-archive-design-v1.md)
- Offsite Borg backup and host-lost recovery gate (`G-03`):
  [ADR-0010](../adr/0010-offsite-backup-hetzner-storage-box.md),
  [offsite-backup-restore.md](../runbooks/offsite-backup-restore.md), and
  [improvement-roadmap-v3.md](../architecture/improvement-roadmap-v3.md)

**Scope and audit boundary.** All dependencies, environment variables, Redis keys, NATS
subjects, PostgreSQL tables, and `systemd` units below are verified from the repository
codebase at `e1d48ca`. Live production state (currently running containers, installed host timers,
non-secret `.env.prod` flags, and current free disk since `2026-11-09`) was **not**
queried over SSH; inspecting the live server is gated on a separate owner go (Phase 0).

---

## 1. `OPS1` - `HYP-012 v2` runtime and monitoring dependency map

Although `HYP-012 v2` reached its terminal `admin_stopped` state on `2026-12-15` (and its
formal reader refuses any stopped cohort while bounding membership by
`COHORT_CAPTURE_DEADLINE = 2027-03-31T00:00:00Z`), administrative closure did not stop its
runtime writers ([decision-register.md](../research/decision-register.md)). In the current
codebase, `HYP-012 v2` spans **five distinct operational surfaces** that must not be
conflated:

| Surface                                            | Process / host unit                                                                                                                                                                                               | Controlling flag / schedule                                                                                                                                                                | Inputs read                                                                                                                                                                                                       | Outputs written (DB, Redis, disk)                                                                                                                                                                            | External network calls                                                                                                            | Coupling to core Radar / platform                                                                                                                                                                                                                             |
| -------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **1. In-process capture inside `analytics`**       | `schurfer-analytics` ([main.py](../../apps/analytics/schurfer_analytics/main.py), [source_lead_capture.py](../../apps/analytics/schurfer_analytics/source_lead_capture.py))                                       | `SOURCE_LEAD_CAPTURE_ENABLED` (default `true` in [config.py](../../apps/analytics/schurfer_analytics/config.py) and [docker-compose.prod.yml](../../infra/docker/docker-compose.prod.yml)) | Newly persisted `app.pump_events` + `app.pump_event_sources` (`exchange = 'gate'`, `first_seen_at >= collector_started_at`), frozen v4 identity registry                                                          | `app.source_lead_captures`, `app.source_lead_target_observations`, `app.source_lead_qualifications`                                                                                                          | Public CCXT / REST ticker, order-book (`$50` VWAP), and catalog queries to `binance` and `bybit` (`SOURCE_LEAD_TARGET_EXCHANGES`) | Runs inside the same container as the multi-exchange Radar pump scanner. **Do not stop `schurfer-analytics`** if Radar and Telegram pump alerts remain active; disable via `SOURCE_LEAD_CAPTURE_ENABLED=false` (requires `SIGINT` stop fix, see Section 1.1). |
| **2. Shadow execution worker inside `execution`**  | `schurfer-execution` `WorkerSpec(name="source_lead_shadow")` ([main.py](../../apps/execution/schurfer_execution/main.py), [source_lead_shadow.py](../../apps/execution/schurfer_execution/source_lead_shadow.py)) | `SOURCE_LEAD_MODE` (compose default `disabled`; set to `shadow` in `.env.prod` per [inventory](maintenance-inventory-2026-11-09.md); requires `DRY_RUN` or `AUTO_TRADE`)                   | `app.source_lead_qualifications` (`v4`, `status='qualified'`, `selected_target_exchange='bybit'`), `app.source_lead_captures`, `app.source_lead_target_observations`                                              | `app.source_lead_shadow_attempts`, `ShadowBroker` intents via Redis decision outbox into `app.trade_decisions`, Redis hash `market:sourceleadshadow:health:source_lead_shadow_v1`                            | Public Bybit v5 REST `/v5/market/orderbook` and `/v5/market/instruments-info` (plus startup/refresher market catalog)             | Runs inside `schurfer-execution`. Setting `SOURCE_LEAD_MODE=disabled` disables only `source_lead_shadow`; `execution` stays healthy (`/health/workers` skips disabled specs, and `trader.py` still refreshes `execution:signal_readiness`).                   |
| **3. Standalone `source-lead-exit-capture`**       | `schurfer-source-lead-exit-capture` ([docker-compose.prod.yml](../../infra/docker/docker-compose.prod.yml), [source_lead_exit_capture.py](../../apps/analytics/schurfer_analytics/source_lead_exit_capture.py))   | Dedicated container (`restart: unless-stopped`, `mem_limit: 256m`, `cpus: 0.25`; **currently lacks a Compose `profiles:` key**)                                                            | `app.source_lead_qualifications` (`v4`, `qualified`) + `app.source_lead_target_observations` (`sampled`), starting `<= 20 s` before `exit_target_at(entry_at)`                                                    | `app.source_lead_exit_observations` (50-level Bybit book at `ceil_minute(entry_at + 30m) + 1m`, window up to `+120 s`), Redis hash `market:sourceleadexit:health:source_lead_exit_book_v1`, PG advisory lock | Public Bybit v5 REST `/v5/market/orderbook` (`limit=50`) and `/v5/market/instruments-info`                                        | Independent container. Requires adding `profiles: ['source-lead-exit-capture']` in the mandatory Preparatory PR (Phase 1.0) so future `make prod-deploy` runs do not restart it.                                                                              |
| **4. Weekly shadow latency diagnostic timer**      | Host `systemd`: `schurfer-source-lead-shadow-diagnostic.{timer,service}` ([infra/systemd](../../infra/systemd/schurfer-source-lead-shadow-diagnostic.timer))                                                      | `OnCalendar=Mon *-*-* 06:00:00 UTC` (`Persistent=true`), runs `make prod-source-lead-shadow-diagnostic ARGS=--latest-closed-week`                                                          | Read-only SQL over `app.source_lead_{qualifications,captures,target_observations,shadow_attempts}` ([source_lead_shadow_diagnostic.py](../../apps/analytics/schurfer_analytics/source_lead_shadow_diagnostic.py)) | One-shot `analytics` container writing `/opt/schurfer/runtime/research/source_lead_shadow_latency/` JSON + `.sha256` (archived nightly by `offsite-backup`)                                                  | None (DB-only)                                                                                                                    | Safe to disable with `systemctl disable --now` once `source_lead_shadow` is retired (optionally after one final Monday pass covering the stop week).                                                                                                          |
| **5. Heartbeat, quiet-capture, and backup checks** | `schurfer-notifier`, `schurfer-api-gateway`, `restore_check.py`                                                                                                                                                   | `SOURCE_LEAD_CAPTURE_ENABLED` and `SERVICE_HEARTBEATS` on `notifier`; `/api/research/readiness` on `api-gateway`; `SEED_TABLES` in `restore_check.py`                                      | Redis `market:sourceleadexit:health:*`, `market:sourceleadshadow:health:*`, `pumps:latest`, and `app.source_lead_*`                                                                                               | Telegram critical/warning alerts (`service.unhealthy`, `source.unhealthy`, `source.quiet`) and `app.alerts`                                                                                                  | Telegram Bot API on incident transition                                                                                           | **Critical ordering constraint:** stopping writers without updating `notifier` flags first triggers false Telegram alerts within `2 min` (heartbeats) and `6 h` (quiet-capture check). Details in Section 1.1.                                                |

### 1.1 Exact heartbeat, signal-handling, and monitoring couplings (`notifier`, `analytics`, `api-gateway`, `ENG-025`)

1. **`notifier` quiet-capture check (`SOURCE_LEAD_CAPTURE_ENABLED`):**
   - In [source_lead_health.go](../../apps/notifier/internal/notifier/source_lead_health.go),
     `reportSourceLeadQuiet` fires a warning (`source.quiet`:
     `"no new captures for 6.0 h while the scanner is running"`) whenever `pumps:latest`
     remains fresh and `max(created_at)` in `app.source_lead_captures` exceeds `6 hours`,
     **unless** `SOURCE_LEAD_CAPTURE_ENABLED=false` is also set on `schurfer-notifier`
     ([docker-compose.prod.yml](../../infra/docker/docker-compose.prod.yml)).
   - **Rule:** `SOURCE_LEAD_CAPTURE_ENABLED=false` in `.env.prod` must be applied by
     recreating **both** `analytics` and `notifier`.
2. **`analytics` `SIGTERM` gap and `notifier` stale-collecting check (`reportSourceLeadStaleHealth`):**
   - Even when `SOURCE_LEAD_CAPTURE_ENABLED=false`, `ReadSourceLeadHealth`
     ([source_lead_health.go](../../apps/notifier/internal/notifier/source_lead_health.go))
     still queries `app.source_lead_captures` every tick for rows stuck in
     `status = 'collecting' AND capture_started_at < now() - interval '10 minutes'` and
     pages `source.unhealthy` (`critical`) if count `> 0`.
   - **Signal-handling defect in current `analytics` container:** `schurfer-analytics` runs
     `ENTRYPOINT ["pump-scanner"]` ([apps/analytics/Dockerfile](../../apps/analytics/Dockerfile),
     [apps/analytics/schurfer_analytics/main.py](../../apps/analytics/schurfer_analytics/main.py))
     as PID 1 using `asyncio.run(_run(args.once))` with **no custom `SIGTERM` handler**.
     Because Linux ignores unhandled `SIGTERM` (`SIG_DFL`) delivered to PID 1, Python ignores
     Docker's default `SIGTERM`, keeps running until Docker's default `10 s` stop timeout
     expires, and is then forcibly killed with `SIGKILL` (exit code `137`) **without**
     unwinding the event loop or running `finally: await source_lead_worker.close()`. By
     contrast, Python installs its own `SIGINT` handler (`KeyboardInterrupt`), so `SIGINT`
     causes `asyncio.run()` to cancel tasks and execute
     `finally: await source_lead_worker.close()` (up to
     `SOURCE_LEAD_SHUTDOWN_TIMEOUT_SECONDS = 10 s`), while `stop_grace_period: 30s` gives
     ample margin above that `10 s` drain timeout.
   - **Mandatory fix in Preparatory PR (Phase 1.0):** add `stop_signal: SIGINT` and
     `stop_grace_period: 30s` to `analytics` in
     [docker-compose.prod.yml](../../infra/docker/docker-compose.prod.yml) (and
     `docker-compose.dev.yml`) and verify clean `SIGINT` shutdown on a running `analytics`
     container before deploying. In addition, if any `status = 'collecting'` row is ever
     left behind after recreating `analytics` with `SOURCE_LEAD_CAPTURE_ENABLED=false`
     (where `SourceLeadCaptureWorker` does not start and therefore does not run
     `abandon_previous_process_captures`), Phase 1 Step 1 defines the exact bounce recovery
     (temporarily starting with `SOURCE_LEAD_CAPTURE_ENABLED=true` so startup marks prior
     rows `abandoned` with `error = 'collector_process_restarted'`, which is excluded from
     `notifier`'s `CriticalAbandonedIDs` alert filter).
3. **`notifier` `SERVICE_HEARTBEATS` and `:-` default expansion:**
   - [service_heartbeat.go](../../apps/notifier/internal/notifier/service_heartbeat.go)
     monitors every `name=redis_key@max_age_seconds` entry in `SERVICE_HEARTBEATS`.
   - In [docker-compose.prod.yml](../../infra/docker/docker-compose.prod.yml), line 934 is
     `SERVICE_HEARTBEATS: ${SERVICE_HEARTBEATS:-source-lead-exit-capture=market:sourceleadexit:health:source_lead_exit_book_v1@60}`,
     and `.env.prod` adds
     `source-lead-shadow=market:sourceleadshadow:health:source_lead_shadow_v1@60` when
     `SOURCE_LEAD_MODE=shadow`.
   - Because `:-` substitutes the default whenever `SERVICE_HEARTBEATS` is unset **or
     empty**, setting `SERVICE_HEARTBEATS=` empty under the unpatched Compose file would
     silently keep monitoring `source-lead-exit-capture` and page
     `🔴 Schurfer source-lead-exit-capture unhealthy` after `120 s` (`2 x 60 s`).
   - **Rule:** the mandatory Preparatory PR (Phase 1.0) changes `:-` to `-`
     (`SERVICE_HEARTBEATS: ${SERVICE_HEARTBEATS-source-lead-exit-capture=...}`). As an
     explicit belt-and-suspenders fallback (which works under **both** `:-` and `-`), set
     `SERVICE_HEARTBEATS=none`: `parseServiceHeartbeats`
     ([service_heartbeat.go](../../apps/notifier/internal/notifier/service_heartbeat.go))
     silently skips any token without `"="` (`name, rest, ok := strings.Cut(..., "="); if !ok { continue }`),
     resulting in zero monitored heartbeats without a warning log.
4. **`Makefile` `prod-deploy` maintenance key (`Makefile:1231,1239`) and missing Compose profile:**
   - `make prod-deploy` sets `notifier:maintenance:source-lead-exit-capture` (`EX 900`) and
     runs `docker compose up -d --build --wait`. Putting `source-lead-exit-capture` under
     `profiles: ['source-lead-exit-capture']` and adding `prod-source-lead-exit-capture-{start,stop}`
     targets in the mandatory Preparatory PR (Phase 1.0) prevents future deploys from
     restarting it.
5. **`api-gateway` and `ENG-025` restore drill:**
   - `/api/research/readiness`
     ([apps/api-gateway/internal/research/handler.go](../../apps/api-gateway/internal/research/handler.go))
     performs read-only `SELECT` queries against `app.source_lead_*` and remains valid when
     new writes stop.
   - `SEED_TABLES` in [restore_check.py](../../infra/scripts/restore_check.py) includes
     `app.formal_read_claims` and all five `app.source_lead_*` tables; keeping the tables
     and their historical rows untouched preserves nightly receipt generation and the
     Sunday restore drill.
6. **Adjacent host timers from closed Group 1 / `HYP-015` lines (verify during Phase 0 SSH preflight):**
   - [infra/systemd/](../../infra/systemd/) defines `schurfer-bybit-order-rules.timer`
     (hourly, `~1.5 MiB/day` per [disk-growth-budget-v1.md](../research/disk-growth-budget-v1.md)),
     `schurfer-hold12h-funding-capture.timer` (4x/day for closed `HYP-015` probes),
     `schurfer-momentum-canary-checkpoints.timer` (every 15 min), and
     `schurfer-research-checkpoints.timer` (hourly; all 5 contracts in
     [research_checkpoints.py](../../infra/scripts/research_checkpoints.py) are from closed
     pre-v3 lines). None belongs to `HYP-012 v2`, `Group 2`, or active Radar; Phase 0
     should list whether any of these timers are still active on the host so the owner can
     authorize disabling idle ones separately (Section 4, Decision 2d), distinct from
     `schurfer-source-lead-shadow-diagnostic.timer` (Decision 2c).
   - **Never disable** platform backup/storage timers:
     `schurfer-offsite-backup.timer`, `schurfer-offsite-backup-health.timer`,
     `schurfer-restore-check.timer`, `schurfer-cold-bar-export.timer`,
     `schurfer-cold-bar-gated-deletion.timer`, `schurfer-disk-growth-reading.timer`,
     `schurfer-docker-prune.timer`, `schurfer-disk-usage.service`, and
     `schurfer-runtime-metrics.service`.

---

## 2. `OPS2` - `Group 2` consumers, irrecoverable series, and shutdown / rollback runbook

### 2.1 `Group 2` service and consumer audit

All six `Group 2` services identified in
[maintenance-inventory-2026-11-09.md](maintenance-inventory-2026-11-09.md) are **already
isolated behind Compose `profiles:`** in
[docker-compose.prod.yml](../../infra/docker/docker-compose.prod.yml) with dedicated
`make prod-<service>-stop` and `make prod-<service>-start` targets in
[Makefile](../../Makefile), so once stopped they are **not** restarted by `make prod-deploy`:

| `Group 2` service             | Compose profile & limits                           | Upstream inputs                                                                    | Data written (DB / Redis / NATS)                                                                                                                                   | Every downstream consumer in code and v3 research                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                       |
| ----------------------------- | -------------------------------------------------- | ---------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `liquidation-capture-bybit`   | `liquidation-capture-bybit` (`128m`, `0.35` CPU)   | Bybit v5 public `allLiquidation` WS + catalog                                      | `timeseries.liquidation_events`, `timeseries.liquidation_capture_heartbeats_1m`, Redis `market:liquidationcapture:{health,incidents,incident}:bybit`               | **Runtime:** `notifier` `liquidationCaptureMonitor` _only if_ `LIQUIDATION_CAPTURE_MONITORED_EXCHANGES` includes `bybit` (compose default is empty). **Research:** closed `liquidation_cascade_*` reports only; zero v3 consumers.                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| `liquidation-capture-binance` | `liquidation-capture-binance` (`128m`, `0.35` CPU) | Binance Futures public `!forceOrder@arr` WS (censored 1/s snapshot) + catalog      | Same tables/keys for `exchange='binance'`                                                                                                                          | **Runtime:** `notifier` _only if_ `LIQUIDATION_CAPTURE_MONITORED_EXCHANGES` includes `binance`. **Research:** closed `liquidation_cascade_*` reports only; zero v3 consumers.                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| `outcome-resolver`            | `outcome-resolver` (no explicit `mem_limit`)       | `app.trade_decisions`, `app.pump_events`, multi-exchange CCXT OHLCV / OI / funding | `app.trade_decision_outcomes`; `app.pump_derivatives_context_{runs,samples}` (`derivatives_context_v1`, `long_horizon_funding_v1`, `open_ended_margin_funding_v1`) | **Runtime:** none (`api-gateway` and `notifier` do not read these tables). **Research:** closed `pump-short`, `HYP-024`, `long-horizon`, and `open-ended-margin` (`no_go` `2026-10-07`) reports. Note: even with `PUMP_SHORT_MODE=disabled`, its 3 context resolvers still poll new `app.pump_events`!                                                                                                                                                                                                                                                                                                                                                                                  |
| `market-hotset`               | `market-hotset` (no explicit `mem_limit`)          | NATS `market.bybit.ticker.*` (from `collector`), Redis `pumps:measurement`         | Redis 5s bar streams `market:hot:bars:bybit:*` (`TTL 24h`), `market:hotset:bybit`, and **`market:hotset:health` (`TTL 30s`)**                                      | **Runtime UI / Health coupling:** `api-gateway` `/api/health` ([checker.go](../../apps/api-gateway/internal/health/checker.go)) sets `collector: "up"` iff `market:hotset:health` exists! [StatusPage.tsx](../../apps/web/src/pages/status/StatusPage.tsx) lists `collector` in `criticalServiceKeys`. Zero active bar consumers (`orderflow-pilot` stopped).                                                                                                                                                                                                                                                                                                                           |
| `lsr-subscriber`              | `lsr-subscriber` (no explicit `mem_limit`)         | NATS `binance.lsr.*` (from `collector`)                                            | `app.live_long_short_ratio` (`ts`, `base`, `exchange='binance'`, `ratio`, `long_account`, `short_account`)                                                         | **1. Radar TokenPage API:** `/api/pumps/{base}/signals` ([pumps/handler.go](../../apps/api-gateway/internal/pumps/handler.go)) reads `[anchor - 4h, anchor)` for optional `components.mad_score` (gracefully omitted when empty; 0-10 score unaffected). **2. Offsite history archive & research reader:** [lsr_history_archive.py](../../apps/analytics/schurfer_analytics/lsr_history_archive.py) (`lsr_history_v1`, `prod-history-lsr-*`, and `read_lsr`, sole research reader enforced by `test_no_direct_lsr_readers`). **3. v3 Smart Money (`HL3`, #647):** candidate `$0` cross-venue LSR proxy for `SM-02` ([gpt-smart-money.md](../consilium/schurfer-v3/gpt-smart-money.md)). |
| `collector`                   | `collector` (no explicit `mem_limit`)              | Bybit public ticker WS; Binance Futures REST 5m LSR across perpetual catalog       | NATS `market.bybit.ticker.<symbol>` and `binance.lsr.<symbol>` (zero direct DB or Redis writes)                                                                    | **Only** `momentum-capture` (Group 1, already stopped), `market-hotset` (`Group 2`), and `lsr-subscriber` (`Group 2`). `analytics` pump scanner fetches exchange tickers directly; `api-gateway` checks `nats` broker connectivity, not `collector`.                                                                                                                                                                                                                                                                                                                                                                                                                                    |

### 2.2 Irrecoverable series and consequences of stopping collection

Once real-time capture stops, the following series **cannot** be reconstructed from free
exchange REST endpoints:

| Series / table                                                                                                                                                                                           | Writer(s)                                                                                                        | Recoverability after stop                                                                                                                                                           | Concrete consequences of stopping & owner decision required                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                      |
| -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Point-in-time Gate trigger, shadow-send, and `+30m` exit order books (`$50` VWAP & 50-level L2)**<br>`app.source_lead_{captures,target_observations,qualifications,shadow_attempts,exit_observations}` | `analytics` (`SOURCE_LEAD_CAPTURE_ENABLED`), `execution` (`SOURCE_LEAD_MODE=shadow`), `source-lead-exit-capture` | **Irrecoverable (`unrecoverable`).** Public Bybit/Binance REST APIs do not serve historical point-in-time L2 snapshots or internal queue latencies.                                 | **No loss to `HYP-012 v2`:** v2 is permanently `admin_stopped` (`2026-12-15`, `24/28`). Post-stop captures can never enter v2 or serve as prospective confirmatory data for a successor cohort ([administrative-stop.md](../research/source-lead-forward-cohort-v2-administrative-stop.md)). Any future v5 study would start prospective capture only after its own registration.                                                                                                                                                                                                                                |
| **Live WebSocket liquidation events and 1-minute coverage heartbeats**<br>`timeseries.liquidation_events`, `timeseries.liquidation_capture_heartbeats_1m`                                                | `liquidation-capture-bybit`, `liquidation-capture-binance`                                                       | **Irrecoverable from free REST APIs.** Neither Bybit nor Binance free REST exposes historical tick-level liquidation streams with capture-completeness proofs.                      | **No active consumer:** Family 3 (`liquidation_cascade`) is closed/infeasible on Bybit, and no v3 track (`ML-02`, `Smart Money`, `Carry`) uses liquidation events. **Retention deadline (`~2027-02-21`):** earliest captured rows date from `2026-08-25` ([liquidation-event-capture-v1.md](../research/liquidation-event-capture-v1.md)), and migration `0038` installed an automatic **180-day Timescale retention policy** on both hypertables; oldest chunks begin dropping around **`2027-02-21`** unless exported or retention-adjusted (Section 4, Decision 4).                                           |
| **Binance 5-minute global account Long/Short Ratio**<br>`app.live_long_short_ratio`                                                                                                                      | `collector` (Binance REST poll) -> `lsr-subscriber`                                                              | **Irrecoverable for free after ~30 days.** Binance `/futures/data/globalLongShortAccountRatio` retains only ~30 recent days; older backfill requires paid vendors (e.g. CoinGlass). | **1. Radar UI:** `components.mad_score` on `/api/pumps/{base}/signals` becomes `null`/omitted for new pumps; core 0-10 pump score, chart, OI, funding, and Telegram alerts are unaffected.<br>**2. History archive (`lsr_history_archive.py`):** closed 7-day chunks remain exportable to `history-lsr-*` Borg Parquet archives and readable via `read_lsr`.<br>**3. Smart Money (`SM-02` / `HL3`, #647):** stored history from `2026-08-19` to stop date remains available at `$0`, **but** stopping for `> 30` days creates an unfillable free gap for late-2026/2027 `SM-02` windows (Section 4, Decision 3). |
| **Ephemeral 5-second Bybit hot-set micro-bars**<br>Redis `market:hot:bars:bybit:*` (`TTL 24h`)                                                                                                           | `collector` (Bybit WS) -> `market-hotset`                                                                        | **Irrecoverable (ephemeral).** Already expires after `24 h` in Redis; never persisted to Postgres.                                                                                  | **Zero data loss** (`orderflow-pilot` is already stopped). **UI side effect:** `market:hotset:health` expires after `30 s`, so `/api/health` reports `collector: "down"` and `StatusPage` shows degraded status until `U-06` ([improvement-roadmap-v3.md](../architecture/improvement-roadmap-v3.md)) classifies maintenance stops as intentional state.                                                                                                                                                                                                                                                         |
| **Pump episode forward OHLCV outcomes and derivatives context**<br>`app.trade_decision_outcomes`, `app.pump_derivatives_context_samples`                                                                 | `outcome-resolver`                                                                                               | **Partially recoverable while listed, lost on delisting or venue lookback expiry** (e.g. ~90d funding lookback on some venues).                                                     | **No active consumer:** serves only closed `pump-short`, `HYP-024`, and `open-ended-margin` (`no_go`) reports. Radar UI (`app.oi_snapshots`, `app.funding_rate_snapshots`, `app.pump_event_snapshots`) is written by `analytics` scanner, **not** by `outcome-resolver`.                                                                                                                                                                                                                                                                                                                                         |

**Preserved active series (not touched by this plan):** `schurfer-analytics` continues
running the multi-exchange pump scanner (`app.pump_events`, `app.pump_event_sources`,
`app.pump_event_snapshots`, `app.oi_snapshots`, `app.funding_rate_snapshots`, Redis
`pumps:latest` and `pumps:measurement`), and `schurfer-notifier` continues delivering
`>= 60%` (`NOTIFY_MIN_PCT`) Telegram pump alerts and recording `app.alerts`.

---

### 2.3 Ordered execution procedure (upon separate owner approval)

#### Phase 0 - Read-only server preflight (separate SSH authorization required)

Before changing any state, inspect and record:

1. Clean checkout, revision, and schema head:
   `cd /opt/schurfer && git status -sb && git rev-parse HEAD` and
   `docker exec schurfer-postgres psql -U schurfer -d schurfer -Atc "SELECT version_num FROM app.alembic_version;"`
2. Running containers and health:
   `make prod-health` and `docker compose --env-file .env.prod -f infra/docker/docker-compose.prod.yml ps -a`
3. Installed and active host timers:
   `systemctl list-timers 'schurfer-*' --all --no-pager`
4. Non-secret presence/value check of operational flags in `.env.prod` (**never print
   passwords, tokens, or keys**):
   ```bash
   grep -E '^(AUTO_TRADE|DRY_RUN|PUMP_SHORT_MODE|EARLY_MOMENTUM_MODE|SOURCE_LEAD_MODE|SOURCE_LEAD_CAPTURE_ENABLED|SERVICE_HEARTBEATS|LIQUIDATION_CAPTURE_MONITORED_EXCHANGES)=' /opt/schurfer/.env.prod
   ```
5. Pre-existing `delivery_unknown` baseline in `app.source_lead_shadow_attempts` (needed by
   Phase 1 Step 2 so historical rows are not confused with in-flight drain):
   ```sql
   SELECT count(*) AS baseline_delivery_unknown,
          coalesce(max(id), 0) AS baseline_max_unknown_id
   FROM app.source_lead_shadow_attempts
   WHERE outcome = 'delivery_unknown';
   ```
6. Disk, RAM, and offsite backup health:
   `df -h /`, `free -m`, and `sudo /opt/schurfer/infra/scripts/offsite-backup-health.sh`.

#### Phase 1.0 - Mandatory Preparatory Infrastructure PR and scoped delivery to production

Before stopping any `HYP-012 v2` service, merge and deliver one small infrastructure PR
(config/Compose/`Makefile` only, **zero Alembic migrations**):

1. **Phase 1.0a - Required contents of the Preparatory PR:**
   - [infra/docker/docker-compose.prod.yml](../../infra/docker/docker-compose.prod.yml)
     (mirrored in `docker-compose.dev.yml` where applicable):
     - `analytics`: add `stop_signal: SIGINT` and `stop_grace_period: 30s` so container
       stops unwind `asyncio.run()` and run `finally: await source_lead_worker.close()`;
     - `source-lead-exit-capture`: add `profiles: ['source-lead-exit-capture']` so future
       `make prod-deploy` runs do not restart it once stopped;
     - `notifier`: change line 934 from `:-` to `-`:
       `SERVICE_HEARTBEATS: ${SERVICE_HEARTBEATS-source-lead-exit-capture=market:sourceleadexit:health:source_lead_exit_book_v1@60}`;
   - [Makefile](../../Makefile): add `prod-source-lead-exit-capture-{start,stop,health}`
     targets (with `--profile source-lead-exit-capture`) and guard/remove the hardcoded
     `notifier:maintenance:source-lead-exit-capture` lines in `prod-deploy`;
   - **Pre-merge container verification:** build `analytics` and verify locally that
     `docker stop` delivers `SIGINT`, runs `finally:` cleanup cleanly within `30 s`, and
     exits without `SIGKILL` (`137`).
2. **Phase 1.0b - Scoped delivery to `/opt/schurfer` (NO full `make prod-deploy`):**
   - Do **not** run `make prod-deploy`: `make prod-deploy` runs `docker compose up -d --build --wait`
     across all non-profiled services, which would unnecessarily rebuild/recreate
     `api-gateway`, `web`, and `execution` immediately. _(Note: the `2026-11-09` snapshot
     [maintenance-inventory-2026-11-09.md](maintenance-inventory-2026-11-09.md) also listed
     pending `#531` digest recreations on `redis`, `nats`, and `caddy`; per Claude's
     operational notes those three containers were recreated on `2026-11-10`, to be
     re-verified in Phase 0.)_
   - Instead, advance the host checkout cleanly to the exact merged commit SHA
     `<prep-merge-sha>` of the Preparatory PR:
     ```bash
     cd /opt/schurfer
     test "$(git branch --show-current)" = "main"
     test -z "$(git status --porcelain)"
     git pull --ff-only origin main
     git rev-parse HEAD   # must match <prep-merge-sha>
     ```
   - Confirm zero new migrations (`app.alembic_version` equals repository head `0064`).
   - Because the Preparatory PR changes no image source files (`apps/`), no service is
     recreated at `git pull` time; the updated Compose definitions take effect selectively
     on **`analytics` and `notifier` only** in Phase 1 Step 1, and on **`notifier`,
     `execution`, and `source-lead-exit-capture` only** in Phase 1 Step 4 (`postgres`,
     `redis`, `nats`, `caddy`, `api-gateway`, and `web` are **never** recreated).

#### Phase 1 - Ordered shutdown of `HYP-012 v2` writers and timer

Execute strictly in upstream-to-downstream order after **Phase 1.0** is checked out at
`<prep-merge-sha>`:

1. **Halt new source-lead intake and mute the `6 h` quiet-capture check together:**
   - In `/opt/schurfer/.env.prod`, set `SOURCE_LEAD_CAPTURE_ENABLED=false`.
   - Check in-flight `collecting` rows (a normal target-book batch completes within `5-20 s`):
     ```sql
     SELECT status, count(*), max(capture_started_at) AS newest_started
     FROM app.source_lead_captures
     WHERE capture_version = 'source_lead_prospective_capture_v1'
       AND created_at >= now() - interval '2 hours'
     GROUP BY status;
     ```
   - Wait until `status = 'collecting'` count is `0`. _(Note: the pre-PR running
     `schurfer-analytics` container still carries its old `SIGTERM` config on this one
     transition; waiting for `collecting = 0` or sending
     `docker kill --signal=SIGINT schurfer-analytics` first avoids interrupting an active
     batch.)_ Then recreate **only `analytics` and `notifier`**:
     ```bash
     docker compose --env-file .env.prod -f infra/docker/docker-compose.prod.yml \
       up -d --no-deps analytics notifier
     ```
   - Verify the new `schurfer-analytics` container now carries `SIGINT` and `30` s stop
     grace:
     `docker inspect --format '{{.Config.StopSignal}} timeout={{.Config.StopTimeout}}' schurfer-analytics`
     (expected: `SIGINT timeout=30`).
   - Re-run the `app.source_lead_captures` SQL query above to confirm `0` rows in
     `status = 'collecting'`.
   - **Recovery if any `status = 'collecting'` row survived the recreate:** because
     `SourceLeadCaptureWorker` does not start when `SOURCE_LEAD_CAPTURE_ENABLED=false`,
     startup recovery (`abandon_previous_process_captures`) does not run while disabled, and
     any orphaned `'collecting'` row would trigger `notifier`'s critical `source.unhealthy`
     alert after `10 minutes`. If `collecting > 0`:
     1. Temporarily set `SOURCE_LEAD_CAPTURE_ENABLED=true` in `.env.prod` and run
        `docker compose --env-file .env.prod -f infra/docker/docker-compose.prod.yml up -d --no-deps analytics`;
     2. Wait `5-15 s` until `docker logs --tail 20 schurfer-analytics` logs
        `source_lead.previous_process_captures_abandoned` (marking old rows `abandoned`
        with `error = 'collector_process_restarted'`, which does not trigger
        `CriticalAbandonedIDs`) and the SQL query above confirms `collecting = 0`;
     3. Set `SOURCE_LEAD_CAPTURE_ENABLED=false` again and run
        `docker compose --env-file .env.prod -f infra/docker/docker-compose.prod.yml up -d --no-deps analytics`
        (now using `SIGINT` + `30 s` grace), then re-confirm `collecting = 0`.
2. **Drain `source_lead_shadow` and `decision_writer` against the Phase 0 baseline:**
   - Query pending qualified v4 Bybit episodes, active `claimed` rows, and **only new**
     `delivery_unknown` rows above Phase 0's `<baseline_max_unknown_id>`:

     ```sql
     SELECT count(*) AS unattempted_qualified
     FROM app.source_lead_qualifications q
     JOIN app.source_lead_captures c ON c.id = q.capture_id
     JOIN app.source_lead_target_observations t
       ON t.capture_id = q.capture_id
      AND t.target_exchange = q.selected_target_exchange
      AND t.status = 'sampled'
     WHERE q.qualification_version = 'source_lead_qualified_capture_v4'
       AND q.status = 'qualified'
       AND q.selected_target_exchange = 'bybit'
       AND c.source_first_observed_at >= '2026-09-29T00:00:00Z'
       AND NOT EXISTS (
           SELECT 1 FROM app.source_lead_shadow_attempts a
           WHERE a.capture_id = q.capture_id
             AND a.qualification_version = q.qualification_version
       );

     SELECT count(*) FILTER (WHERE outcome = 'claimed') AS active_claimed,
            count(*) FILTER (
              WHERE outcome = 'delivery_unknown' AND id > <baseline_max_unknown_id>
            ) AS new_delivery_unknown
     FROM app.source_lead_shadow_attempts;
     ```

   - **Timing and wait ceiling (`12 minutes` max):** an active attempt finishes within a few
     seconds (`POLL_SECONDS = 1.0`), **but** any interrupted row stuck in `outcome = 'claimed'`
     is transitioned by `recover_claims(stale_after=RECOVERY_AFTER)` **only after `10 minutes`**
     (`RECOVERY_AFTER = timedelta(minutes=10)` in
     [source_lead_shadow.py](../../apps/execution/schurfer_execution/source_lead_shadow.py)).
     Wait until `unattempted_qualified = 0`, `active_claimed = 0`, and
     `new_delivery_unknown = 0`, up to a hard ceiling of **`12 minutes`**:
     - If all three counters reach `0` (normally within `15-30 s`), proceed to Step 3.
     - If at `12 minutes` `unattempted_qualified = 0` and `active_claimed = 0`, while
       `new_delivery_unknown > 0` and `decision_writer` is healthy with `0` pending Redis
       decision-outbox entries (meaning an interrupted attempt saved `decision_id` before
       enqueuing to Redis and `recover_claims` classified it `delivery_unknown` at `+10 m`),
       record the `(id, capture_id, decision_id)` rows in the operational log and proceed
       (`decision_writer` remains running inside `schurfer-execution`).
     - If `active_claimed > 0` persists past `12 minutes` or `decision_writer` shows errors /
       undrained outbox entries, **abort Phase 1** before Step 4 and inspect
       `schurfer-execution` and PostgreSQL logs.

3. **Drain `+30 min` exit-book observations in `source-lead-exit-capture`:**
   - Because `exit_target_at(entry_at)` is `ceil_minute(entry_at + 30m) + 1m` with up to
     `120 s` retry grace (`~33 minutes` total after `t.observed_at`), check whether any
     qualified episode is still awaiting or inside its exit window:

     ```sql
     SELECT q.capture_id,
            t.observed_at AS entry_at,
            date_trunc('minute', t.observed_at + interval '30 minutes' + interval '59 seconds')
              + interval '1 minute' AS approx_target_at
     FROM app.source_lead_qualifications q
     JOIN app.source_lead_target_observations t
       ON t.capture_id = q.capture_id
      AND t.target_exchange = q.selected_target_exchange
      AND t.status = 'sampled'
     WHERE q.qualification_version = 'source_lead_qualified_capture_v4'
       AND q.status = 'qualified'
       AND t.observed_at >= '2026-09-29T00:00:00Z'
       AND NOT EXISTS (
           SELECT 1 FROM app.source_lead_exit_observations e
           WHERE e.capture_id = q.capture_id
             AND e.qualification_version = q.qualification_version
       )
     ORDER BY t.observed_at DESC;

     SELECT outcome, count(*)
     FROM app.source_lead_exit_observations
     WHERE outcome = 'claimed'
     GROUP BY outcome;
     ```

   - Also check Redis `HGET market:sourceleadexit:health:source_lead_exit_book_v1 in_flight`.
   - If the newest qualified episode is already `> 35 minutes` old, both counts are `0`
     immediately; otherwise wait up to `~33 minutes` until `0` due episodes remain,
     `outcome = 'claimed'` is `0`, and `in_flight = 0`.

4. **Remove `source-lead-*` heartbeats on `notifier` first, then disable `shadow` and stop `exit-capture`:**
   - In `/opt/schurfer/.env.prod`:
     - set `SOURCE_LEAD_MODE=disabled`;
     - remove `source-lead-shadow=...` and `source-lead-exit-capture=...` from
       `SERVICE_HEARTBEATS`: if no other heartbeat entries remain, set
       `SERVICE_HEARTBEATS=none` (parsed to zero specs by `parseServiceHeartbeats` because
       it contains no `"="`, safe under both `-` and `:-`; with Phase 1.0's `${SERVICE_HEARTBEATS-}`
       deployed, `SERVICE_HEARTBEATS=` is also honored, whereas `SERVICE_HEARTBEATS=none`
       doubles as a fail-safe fallback).
   - Recreate `notifier` first, then recreate `execution`, then stop
     `source-lead-exit-capture` via its new profile target:
     ```bash
     docker compose --env-file .env.prod -f infra/docker/docker-compose.prod.yml \
       up -d --no-deps notifier
     docker compose --env-file .env.prod -f infra/docker/docker-compose.prod.yml \
       up -d --no-deps execution
     make prod-source-lead-exit-capture-stop
     ```
5. **Disable weekly shadow latency diagnostic timer:**
   - Optionally run one final manual pass after Monday `06:00 UTC` (or skip if not needed),
     then run:
     `sudo systemctl disable --now schurfer-source-lead-shadow-diagnostic.timer`.

#### Phase 2 - Ordered shutdown of `Group 2` services

1. **Mute liquidation-capture health monitoring on `notifier` (if enabled):**
   - If Phase 0 showed `LIQUIDATION_CAPTURE_MONITORED_EXCHANGES` is non-empty in
     `.env.prod`, set `LIQUIDATION_CAPTURE_MONITORED_EXCHANGES=` and recreate `notifier`
     (`up -d --no-deps notifier`) before stopping the liquidation containers.
2. **Stop liquidation collectors (both venues):**
   ```bash
   make prod-liquidation-capture-bybit-stop
   make prod-liquidation-capture-binance-stop
   ```
   Each container has `stop_grace_period: 30s` to flush buffered events and exit cleanly.
3. **Stop `outcome-resolver`:**
   - `outcome-resolver` holds no open trade/episode claims (uses idempotent upserts per
     `(decision_id, horizon_minutes, resolver_version)` and context run). Run:
     ```bash
     make prod-outcome-resolver-stop
     ```
4. **Stop `market-hotset`, and execute owner's choice on LSR (`lsr-subscriber` + `collector`):**
   - Stop `market-hotset` first (consumer of `market.bybit.ticker.*`):
     ```bash
     make prod-market-hotset-stop
     ```
     _(Expected UI effect after `30 s`: `market:hotset:health` expires, `/api/health`
     reports `"collector": "down"`, and `StatusPage` shows degraded status; no Telegram
     alert fires.)_
   - **Option 2A - Full `Group 2` stop (if owner accepts stopping free Binance 5m LSR):**
     Stop consumer `lsr-subscriber`, then producer `collector`:
     ```bash
     make prod-lsr-subscriber-stop
     make prod-collector-stop
     ```
   - **Option 2B - Temporary LSR preservation (if owner wants continuous `$0` Binance 5m LSR until Smart Money `HL5` / `SM-02` decision):**
     Leave `lsr-subscriber` and `collector` running until `HL5` concludes (note: setting
     `BYBIT_SYMBOLS=BTCUSDT` in `.env.prod` and restarting `collector` reduces `collector`'s
     idle Bybit WS subscription from the full catalog to 1 symbol without code changes while
     keeping full-catalog Binance LSR polling intact).

#### Phase 3 - Post-stop verification of Radar, `api-gateway`, `execution`, and `notifier`

Run immediately after stop, at `+15 minutes`, and check again after `+6.5 hours`:

1. **Radar scanner freshness (`analytics`):**
   - `docker logs --tail 30 schurfer-analytics` shows clean `60 s` scan cycles, zero
     `source_lead.*` claims, and continued `oi_snapshots` / `funding_rate_snapshots` writes
     for active pumps.
   - `docker exec schurfer-redis redis-cli TTL pumps:latest` is between `240` and `300`, and
     `ts` inside `GET pumps:latest` advances every minute.
2. **Radar UI & `api-gateway`:**
   - `http://127.0.0.1:8000/healthz` returns `200`.
   - `/api/pumps`, `/api/pumps/history`, `/api/pumps/{base}/oi`, `/api/pumps/{base}/funding`,
     `/api/pumps/{base}/signals`, and `/api/research/readiness` return `200` with no errors.
   - `/api/health` shows `postgres: "up"`, `redis: "up"`, `nats: "up"`, `execution: "up"`,
     `telegram_bot: "up"` (and `collector: "down"` as expected once `market-hotset` stops).
3. **`execution` safety invariants:**
   - `docker inspect --format '{{.State.Health.Status}} restarts={{.RestartCount}}' schurfer-execution`
     reports `healthy` with `0` new restarts.
   - `execution:signal_readiness` in Redis remains fresh (`TTL <= 180`, `mode="disabled"`),
     and `AUTO_TRADE=false`, `DRY_RUN=true`, `PUMP_SHORT_MODE=disabled`,
     `EARLY_MOMENTUM_MODE=disabled`, `SOURCE_LEAD_MODE=disabled`.
4. **`notifier` and Telegram channel:**
   - `docker exec schurfer-redis redis-cli TTL notifier:heartbeat` is positive (`<= 180`).
   - Zero `service.unhealthy`, `source.unhealthy`, `source.quiet` (verified past the `6 h`
     threshold), or `liquidation_capture_monitor` incidents in `docker logs schurfer-notifier`
     or `SELECT kind, severity, created_at FROM app.alerts ORDER BY id DESC LIMIT 10;`.
   - Normal `pump.detected` alerts (`>= 60%`) continue delivering when qualifying pumps occur.
5. **Backups:**
   - Confirm the next `04:00 UTC` `schurfer-offsite-backup.service` run and hourly
     `offsite-backup-health.sh` complete with exit `0`.

#### Phase 4 - Rollback procedure

Every runtime stop above is reversible without schema migrations:

1. **Rollback `Group 2` (producer before consumers):**
   - **Code-revision caveat (`up -d --build`):** every `make prod-<service>-start` target
     for `Group 2` in [Makefile](../../Makefile) runs
     `docker compose ... --profile <service> up -d --build <service>` from the clean `main`
     currently checked out at `/opt/schurfer`. If `/opt/schurfer` has advanced since the
     stop (e.g. via Phase 1.0b `git pull --ff-only` or a subsequent merge), running
     `make prod-*-start` rebuilds and launches **newer `main` code** rather than the
     pre-stop container image. (To restart the existing stopped container without rebuilding
     when its image and Compose/env config have not changed, run
     `docker compose --env-file .env.prod -f infra/docker/docker-compose.prod.yml --profile <service> start <service>`.)
   - `make prod-collector-start`
   - `make prod-lsr-subscriber-start` and/or `make prod-market-hotset-start`
   - `make prod-outcome-resolver-start`
   - `make prod-liquidation-capture-bybit-start` and `make prod-liquidation-capture-binance-start`,
     wait `30 s` for `market:liquidationcapture:health:{bybit,binance}` to populate, then
     restore `LIQUIDATION_CAPTURE_MONITORED_EXCHANGES` in `.env.prod` and recreate
     `notifier` (`up -d --no-deps notifier`).
2. **Rollback `HYP-012 v2` capture / shadow / exit-capture (workers before heartbeat alerts):**
   - Start `source-lead-exit-capture` (`make prod-source-lead-exit-capture-start`), set
     `SOURCE_LEAD_CAPTURE_ENABLED=true` and `SOURCE_LEAD_MODE=shadow` in `.env.prod`, and
     recreate `analytics` and `execution` (`up -d --no-deps analytics execution`).
   - Confirm fresh `generated_at` timestamps in
     `market:sourceleadexit:health:source_lead_exit_book_v1` and
     `market:sourceleadshadow:health:source_lead_shadow_v1`, then restore
     `SERVICE_HEARTBEATS` and `SOURCE_LEAD_CAPTURE_ENABLED=true` on `notifier`
     (`up -d --no-deps notifier`) and re-enable
     `schurfer-source-lead-shadow-diagnostic.timer` if desired.
3. **Integrity rule after any rollback:** any interval during which real-time collectors
   were stopped remains an explicit, permanent coverage gap; never interpolate missing
   liquidation, LSR, or order-book windows, and keep `HYP-012 v2` `admin_stopped`
   untouched (`app.formal_read_claims` terminal rows are immutable).

#### Phase 5 - Data preservation guarantees

- **Zero data deletion:** no `DROP`, `DELETE`, `TRUNCATE`, volume removal, or runtime
  artifact cleanup is performed.
- **Database and Borg coverage:** all `app.source_lead_*` tables, `app.formal_read_claims`,
  `app.trade_decisions`, `app.trade_decision_outcomes`, `app.pump_derivatives_context_*`,
  `app.live_long_short_ratio`, and `timeseries.liquidation_*` stay in PostgreSQL and inside
  nightly `db-*` Borg dumps (`7` daily / `4` weekly / `6` monthly), while
  `runtime/research/hyp012-v2-administrative-stop/checkpoint-2026-11-30.json` and
  `runtime/research/source_lead_shadow_latency/` stay inside `research-*` archives
  (`7` / `8` / `24`).
- **Explicit 180-day liquidation retention deadline (`~2027-02-21`):** as noted in Section
  2.2, the earliest liquidation rows date from `2026-08-25`, and migration `0038` configured
  an automatic 180-day Timescale retention policy on `timeseries.liquidation_events` and
  `timeseries.liquidation_capture_heartbeats_1m`. Without action before **`~2027-02-21`**,
  TimescaleDB will begin dropping the oldest chunks from live PostgreSQL (Section 4,
  Decision 4).

---

## 3. `OPS3` - Cost accounting, freed compute/disk resources, and `G-03` readiness

### 3.1 Monetary costs vs engineering time (strictly separated from compute headroom)

| Cost category                                                                         | Confirmed repository figure                                                                                                                                          | Monthly cash delta from stopping `HYP-012 v2` & `Group 2` | Notes & authority                                                                                                                                                                                                                                        |
| ------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------: | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Production VPS hosting** (Hetzner Nuremberg, `2 vCPU`, `~3.7 GB` RAM, `75 GB` disk) | Exact EUR tariff **not recorded** in repository (`unknown`; fixed monthly VPS plan)                                                                                  |                                       **`0.00 EUR / mo`** | **Stopping Docker containers or `systemd` timers on an unchanged fixed-tariff server reduces the monthly subscription by zero.** Cash savings occur only if the owner separately downsizes or decommissions the host.                                    |
| **Offsite backup storage** (Hetzner Storage Box `BX11`, `1 TB`)                       | **`~4 EUR / month`** (`51.2 GB` used of `1 TB` as of `2026-10-03`)                                                                                                   |                                       **`0.00 EUR / mo`** | Confirmed in [ADR-0010](../adr/0010-offsite-backup-hetzner-storage-box.md) and [gate-collection-budget-v1.md](../research/gate-collection-budget-v1.md). Must stay active to retain `db-*`, `research-*`, `bars-*`, and `history-*` Borg archives.       |
| **Carry (`C1`-`C2`) incremental data / infra spend**                                  | **`USD 0.00`** (`0` paid API calls, `0` new market reads, `0` extra containers)                                                                                      |                                       **`0.00 USD / mo`** | Carry `A1` is `PAUSED_BUDGET` at `C2` on `USD 5,000`; adds zero recurring infrastructure cost.                                                                                                                                                           |
| **External paid market data** (CoinGlass, Hyperliquid S3 Requester Pays)              | **`USD 0.00` authorized** (Smart Money `$5` S3 ceiling in `HL3` is proposed only, not approved)                                                                      |                                       **`0.00 USD / mo`** | Note trade-off: keeping `lsr-subscriber` + `collector` (`$0` marginal cash cost on the fixed VPS) avoids a future paid CoinGlass subscription if `SM-02` needs continuous late-2026/2027 LSR.                                                            |
| **Engineering / maintenance hours vs passive `A0`**                                   | At `USD 5,000`, `5%` annual hurdle = `USD 250/yr`; simplified `2024-2025` `ETH`-only excess above `5%` before borrow/rebalance was `~USD 45-105/yr` (not `A1-50/50`) |              Reduces ongoing incident & disk-triage hours | Retiring dead collectors (`HYP-012 v2` writers, liquidation capture, `outcome-resolver`, `market-hotset`) eliminates recurring alert noise, OOM contention, and urgent disk-cleanup work that otherwise consume engineering hours with zero edge payoff. |

### 3.2 Freed server resources (RAM, CPU, disk growth) on the `2 vCPU / 3.7 GB / 75 GB` host

Even though the monthly invoice delta on an unchanged server tariff is **zero**, freeing
compute and disk growth on a `3.7 GB` RAM / `75 GB` disk host materially improves
operational safety (the `2026-11-09` snapshot
[maintenance-inventory-2026-11-09.md](maintenance-inventory-2026-11-09.md) recorded `55 GB`
used / `18 GB` free vs the `15 GB` backup-health alert floor; per Claude's operational
notes, `redis`, `nats`, and `caddy` were recreated on `2026-11-10`, after which free disk
was `~28 GiB`; re-verify current `df -h /` in Phase 0):

| Resource          | Freed by stopping `HYP-012 v2` writers + timer                                                                                                                                                    | Freed by stopping `Group 2` (6 services)                                                                                                                                                                                                                                                                         | Combined operational impact on host                                                                                                                                                                                                                                                                                                                                                                                                       |
| ----------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **RAM**           | `256 MiB` hard cap (`source-lead-exit-capture`) + in-process worker/CCXT buffers inside `analytics` and `execution`, plus avoiding weekly `source-lead-shadow-diagnostic` container RSS spikes    | `256 MiB` hard caps (`2 x 128 MiB` `liquidation-capture-{bybit,binance}`) + **4 uncapped persistent processes**: `outcome-resolver` (Python + multi-venue CCXT), `collector` (Go WS + LSR poller), `market-hotset` (Go NATS/Redis), `lsr-subscriber` (Go NATS/Postgres)                                          | Retires **7 persistent containers** (5 if LSR is temporarily kept), widening `MemAvailable` headroom for `postgres`, `analytics` Radar (`~710 MB` baseline RSS), nightly Borg dumps, and the `1024-1280 MiB` report/restore-drill safety gates.                                                                                                                                                                                           |
| **CPU & Network** | `0.25 vCPU` quota (`source-lead-exit-capture`) + continuous `1-2 s` polling and Gate-triggered Bybit/Binance REST order-book fetches                                                              | `0.70 vCPU` quota (`2 x 0.35` liquidation WS writers) + continuous Bybit all-symbol ticker WS, Binance 5m catalog LSR REST polling, 5s NATS/Redis bar aggregation, and 300s CCXT outcome/context polling                                                                                                         | Lowers steady-state CPU, NATS traffic, Redis write ops, and outbound exchange REST rate-limit consumption to just the `60 s` Radar pump scanner.                                                                                                                                                                                                                                                                                          |
| **Disk growth**   | Halts new rows in `app.source_lead_*`, shadow rows in `app.trade_decisions`, and weekly JSON artifacts (low volume, `< 1-2 MiB/day`; `+1.5 MiB/day` if `bybit-order-rules.timer` is also retired) | Halts `timeseries.liquidation_events` (**`~12.8 MiB/day`**), `app.live_long_short_ratio` (**`~19.5 MiB/day`** under Option 2A), and `app.trade_decision_outcomes` / `pump_derivatives_context_samples` writes (historically `10.5 MiB/day` before `PUMP_SHORT_MODE=disabled`, plus ongoing pump context upserts) | Cuts remaining post-Group-1 / post-pump-short DB growth (`~58 MiB/day` in [disk-growth-budget-v1.md](../research/disk-growth-budget-v1.md)) by **`~32.3 MiB/day`** (`~1.0 GiB/mo`, Option 2A) or **`~12.8+ MiB/day`** (`~0.4 GiB/mo`, Option 2B), extending disk runway above the `15 GB` alert floor (current free-disk baseline to be re-verified in Phase 0). _(Existing DB files do not shrink without chunk drop or table rewrite.)_ |

### 3.3 Status of `G-03` and backup recovery verification before any automated trading discussion

1. **Automated on-host subset drill (`ENG-025`, `schurfer-restore-check.timer`):**
   - Implemented and verified locally on `2026-09-28` (`23` critical seed/FK tables, row-by-row
     MD5 receipt verification in a throwaway `--network none` TimescaleDB container, guarded
     by `offsite-backup-health.sh` `< 192 h` stamp check; see
     [offsite-backup-restore.md](../runbooks/offsite-backup-restore.md#automated-restore-drill-eng-025)).
   - Earlier `2026-09-08` verification exercised schema, uncompressed chunks, and compressed
     columnstore `timescaledb_post_restore()` mechanics on-host, **excluding** full-volume
     (`~32-40 GB`) restore duration and RTO on a separate machine.
2. **Host-lost external recovery gate (`G-03` in [improvement-roadmap-v3.md](../architecture/improvement-roadmap-v3.md)) - CURRENTLY OPEN (`[ ] todo`):**
   - Per [offsite-backup-restore.md](../runbooks/offsite-backup-restore.md#2026-11-23----host-lost-drill-g-03-step-1-only-rest-postponed),
     on `2026-11-23` only partial Step 1 was noted (owner stated offline `borg-passphrase`
     exists; offline copy of `borg-repokey.txt` was **not** confirmed), and **Steps 3 through
     7 remain unexecuted** (connecting to Hetzner Storage Box from a clean non-production
     machine without `/opt/schurfer/runtime`, opening the Borg repo with the offline
     passphrase alone, verifying `borg key export` matches an offline `borg-repokey.txt`
     byte-for-byte, extracting and parsing the newest `dbreceipt-*` archive, and revoking
     the temporary drill SSH key).
   - **Mandatory gate:** `G-03` (`Steps 1-7` passed and logged in
     `docs/runbooks/offsite-backup-restore.md`) together with a verified current restore
     check must be completed **before** any future discussion of automated or live trading.

---

## 4. Concrete decisions requested from the owner

This plan changes nothing in production until the owner authorizes specific actions:

1. **Approve Phase 0 read-only SSH preflight?** (Inspect `docker compose ps`,
   `systemctl list-timers 'schurfer-*'`, non-secret `.env.prod` mode/heartbeat flags,
   baseline `delivery_unknown` count, and current `df -h /` + `offsite-backup-health.sh`
   status.)
2. **Separate authorizations for `HYP-012 v2` preparation, server delivery, shutdown, and legacy timers (each approved independently):**
   - **2a. Preparatory Infrastructure PR (`Phase 1.0a`):** open and merge the config-only PR
     (`stop_signal: SIGINT` and `stop_grace_period: 30s` on `analytics` verified on a built
     container; `profiles: ['source-lead-exit-capture']` + `Makefile` start/stop/health
     targets; `SERVICE_HEARTBEATS: ${SERVICE_HEARTBEATS-...}` changing `:-` to `-`).
   - **2b. Scoped delivery of the Preparatory PR to `/opt/schurfer` (`Phase 1.0b`):**
     fast-forward `/opt/schurfer` (`git pull --ff-only origin main`) to `<prep-merge-sha>`
     without running `make prod-deploy`.
   - **2c. Ordered `HYP-012 v2` runtime shutdown (`Phase 1`):** halt
     `SOURCE_LEAD_CAPTURE_ENABLED` on `analytics` + `notifier`, drain `source_lead_shadow`
     and `source-lead-exit-capture`, update `SERVICE_HEARTBEATS` (`none` / empty) and
     `SOURCE_LEAD_MODE=disabled`, stop `source-lead-exit-capture`, and disable
     `schurfer-source-lead-shadow-diagnostic.timer`.
   - **2d. Disabling old `Group 1` / `HYP-015` host timers:** after `Phase 0` lists active
     `schurfer-*.timer` units on the server, separately authorize disabling confirmed-idle
     legacy timers (`schurfer-bybit-order-rules.timer`,
     `schurfer-hold12h-funding-capture.timer`,
     `schurfer-momentum-canary-checkpoints.timer`,
     `schurfer-research-checkpoints.timer`), leaving all backup/storage timers untouched.
3. **Choose Option 2A vs Option 2B for `Group 2`:**
   - **Option 2A (full `Group 2` stop):** stop `liquidation-capture-{bybit,binance}`,
     `outcome-resolver`, `market-hotset`, `lsr-subscriber`, and `collector` (`~32.3 MiB/day`
     saved; accepts a forward free-REST gap in `app.live_long_short_ratio` if stopped `> 30`
     days); **or**
   - **Option 2B (partial `Group 2` stop preserving `$0` LSR for Smart Money `SM-02`):**
     stop `liquidation-capture-{bybit,binance}`, `outcome-resolver`, and `market-hotset`
     now (`~12.8+ MiB/day` and 4 containers saved), while keeping `collector` (optionally
     with `BYBIT_SYMBOLS=BTCUSDT`) + `lsr-subscriber` running until `HL5` decides on LSR.
4. **Choose liquidation history disposition before `~2027-02-21` (180-day Timescale
   retention edge from `2026-08-25`):**
   - **Option 4A (export / preserve):** build a gated Parquet archive export to the Hetzner
     Storage Box (similar to `lsr_history_v1`) and/or remove migration `0038`'s 180-day
     retention policy before `2027-02-21`; **or**
   - **Option 4B (allow scheduled retention drop):** let TimescaleDB's 180-day retention
     policy drop aged chunks from `timeseries.liquidation_events` and
     `timeseries.liquidation_capture_heartbeats_1m` automatically from `~2027-02-21` onward
     (since Family 3 is closed and no v3 track consumes liquidation streams).
