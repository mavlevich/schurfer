# Carry venue and two-venue comparison (C1 v1): EEA retail eligibility, collateral, fees and archive metadata

Status: **C1 documentation, tariff-formula scale analysis (`USD 5k / 25k / 100k`) and
archive-metadata report (`v1`, revised `2026-12-17` after peer review), written on top of
the merged `r5` Carry `C1–C2` scope amendment ([PR #646](https://github.com/mavlevich/schurfer/pull/646),
`f216531`).**

- **Checklist and journal:** [Gemini Carry card](../consilium/schurfer-v3/gemini-carry.md)
- **Program scope:** [Schurfer v3 program amendment](program-plan-2026-11.md#schurfer-v3)
- **Reference baselines:** [Stage 2C paper screens v1](stage-2c-paper-screens-v1.md),
  [Stage 2C measurement v1](stage-2c-measure-v1.md),
  [Venue cost check v1](venue-cost-check-v1.md) and
  [2026-10-31 direction brief](direction-decision-2026-10-31-brief.md)

## Provenance and zero-exposure statement

1. **Official documentation, repository records and archive specifications only
   (`verified_at: 2026-12-16/17`).**
   No historical or current market value was queried, fetched or read on any venue or
   window: zero prices, candlesticks, settled or predicted funding rates, basis spreads,
   open interest, order-book snapshots or strategy returns.
2. **No account login, no paid request, no secret, no production access.**
   Repository-confirmed account facts are preserved (specifically **Bybit** USDT perpetual
   trading confirmed on **`2026-10-07`** per [`venue-cost-check-v1.md`](venue-cost-check-v1.md)
   line 18 and [`direction-decision-2026-10-31-brief.md`](direction-decision-2026-10-31-brief.md)
   line 37; [`ROADMAP.md`](../../ROADMAP.md): `Bybit remains the sole execution venue`).
   Every other venue's owner-specific account status is recorded as `unknown` until
   confirmed by the owner. Screening is not restricted to pre-existing accounts.
3. **Scope boundary between `C1` (this report) and post-`r5` `C2`/`C4`/`C5` steps.**
   Per the `r5` specification, Section 4 includes the **formula-and-tariff-only**
   required-yield comparison (`C1`/`C2` cost-hurdle side, zero market reads) across
   **USD 5,000**, **USD 25,000** and **USD 100,000**. Selecting a single winner for
   `C4`/`C5` is governed strictly by the registered **USD 5,000** working capital (unless
   the owner formally amends program capital first), and every candidate remains gated on
   explicit owner approval before any `C4`/`C5` registration or market-data read.

---

## 1. Regulatory baseline for a retail resident of Poland (EEA, December 2026)

Under the European Union's dual crypto-regulatory perimeter in full force after the
**2026-07-01** end of MiCA transitional arrangements:

- **Spot trading and custody (`MiCA`, Regulation (EU) 2023/1114)** require an authorized
  EU Crypto-Asset Service Provider (`CASP`) passported into Poland, plus MiCA-compliant
  e-money / fiat quote pairs (`USDC`, `EUR`, `EURC`; `USDT` spot/derivatives availability is
  restricted across regulated EEA venues).
- **Crypto derivatives (`MiFID II`, Directive 2014/65/EU)** (including perpetual futures,
  expiry-perpetuals `X-Perps` and dated futures `I26`) are financial instruments that
  **cannot** be offered to EEA retail clients under a MiCA CASP license alone. Regulated
  retail onboarding in Poland on a centralized exchange requires an EU **MiFID II
  investment firm or Multilateral Trading Facility (`MTF`)** authorization (with mandatory
  appropriateness assessment, negative-balance protection and retail leverage caps,
  typically up to `10x`). Legacy accounts on non-EEA global entities carry offshore
  regulatory, migration or pair-restriction risk that must be tracked explicitly.
- **Non-custodial perpetual DEXs** execute directly on smart contracts / L1 appchains
  without a centralized MiFID broker intermediary (`USDC` collateral on-chain), trading
  away custodial onboarding barriers for smart-contract, bridge, oracle and sequencer
  risks, while remaining subject to the user's personal tax and local legal obligations.

---

## 2. Single-venue comparison matrix (BTC and ETH, USD 5,000 baseline)

All fee figures in Section 2 quote **Base / Entry Tier (`< USD 10,000` 30-day volume, zero
exchange-token staking)** in basis points (`1 bps = 0.01%`) per side. For a two-leg
spot-plus-short-derivative carry trade, a full entry-and-exit round trip crosses **four
executions** (`2 × spot + 2 × derivative`), excluding spread, market impact,
borrow/conversion charges and funding.

### 2.1 Group A: EEA-regulated CEXs (MiFID II derivatives + MiCA spot)

| Venue (EU entities)                                                                                                | Poland Retail MiFID status · Owner account status                                                              | API (Spot / Deriv / Funding)                                       | Spot & BTC/ETH derivatives · Funding grid                                                                                                | Settlement & quote currency                                            |                                                                                                     Spot fee M / T (bps) |                        Deriv fee M / T (bps) |                                4-leg fee RT: Maker / Taker (bps) | Unified collateral, haircuts, borrow/conversion & venue risks                                                                                                                                                                                                                                                                                                                            | Archive coverage for `C5` (`T0 >= 2024-10-01`, `< 2026-09-29`, `>= 90d` rule) & registry status                                                                                                                                                                                                                                                                       |
| ------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- | -----------------------------------------------------------------------------------------------------------------------: | -------------------------------------------: | ---------------------------------------------------------------: | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **OKX Europe** (`OKX Financial Ltd`, Malta MiFID II + MiCA)                                                        | **YES** (MiFID appropriateness test, `<= 10x`, NBP) · Account: `unknown`                                       | **YES** (`OKX v5` REST/WS; `X-Perps` under `instType=FUTURES`)     | Spot + **`X-Perps`** (60-month expiry futures with funding, 8 h default); standard dated `I26` EEA retail availability unconfirmed       | `USDC`, `EUR` (MiCA-compliant quotes)                                  |                                                                                                           `8.0` / `10.0` |                                `2.0` / `5.0` |                                              **`20.0` / `30.0`** | **Unified Multi-Currency Cross-Margin.** Spot `BTC`/`ETH` back `X-Perps` at **`0.98` discount ratio (`2.0%` haircut, Tier 1)**. Negative cash equity triggers auto-borrow interest if cash buffer is exhausted. Custodial EU MiFID/MiCA counterparty risk.                                                                                                                               | **UNCONFIRMED (`GAP`).** `X-Perps` announced `2026-04-15` (~166 d before `2026-09-29`), **but** REST `funding-rate-history` keeps up to **3 months** from query date (`~2026-09-17` on `2026-12-17`, leaving `< 15 d` in window). Passing `>= 90d` requires confirming `*-XPERP-*` files in bulk `okx.com/historical-data` back to `<= 2026-07-01`. Registry: unseen. |
| **Kraken Pro / Derivatives** (`Payward Europe Digital Solutions Ltd`, Cyprus MiFID II MTF + MiCA)                  | **YES** (MiFID MTF retail, `<= 10x`) · Account: `unknown`                                                      | **YES** (Spot REST/WS + Futures `v3` `historical-funding-rates`)   | Spot + **Linear Multi-Collateral Perps** (`PF_XBTUSD`, `PF_ETHUSD`, **1 h** funding) + **Fixed-Maturity Dated Futures** (`I26` eligible) | `USD` valuation/PnL settlement; `EUR`, `USDC`, `BTC`, `ETH` collateral | `40.0` / `80.0` _(`$0+`; `30/60` at `$2.5k+`; `22/38` at `AoP >= $20k`; `15/30` at `AoP >= $100k`; regional pages vary)_ |                                `2.0` / `5.0` | **`75.4` / `170.0`** _(`$5k`; drops to `34/70` at `$100k*` AoP)_ | **Multi-Collateral Futures Wallet** (free internal transfer from Kraken Spot). Haircuts: **`BTC 1.0%` (`0.99` weight), `ETH 1.0%`, `EUR 0.0%`, `USDC 0.5%`, `USD 0.0%`**. No borrow to hold spot-equivalent collateral; if `USD` balance drops `< 0` for fees/losses, auto-conversion charges **`20 bps` (`0.2%`)** in ascending haircut order (avoidable via `USD`/`USDC` cash buffer). | **CONFIRMED (`>> 90d`).** Full native funding history (`GET /derivatives/api/v3/historical-funding-rates`) + Spot `OHLCVT` CSVs. Under `r5`, `C5` diagnostics is restricted to a pre-registered window inside `[2024-10-01, 2025-10-01)` so `[2025-10-01, 2026-09-29)` stays unspent. Registry: unseen (`clean`).                                                     |
| **Coinbase Advanced (EEA)** (`Coinbase Financial Services Europe Ltd`, Cyprus MiFID II + MiCA)                     | **YES** (Poland + 26 EEA states via MiFID entity, `<= 10x`) · Account: `unknown`                               | **YES** (Advanced Trade REST/WS + `get_funding_rate_history`)      | Spot + **Perpetual-style Futures** (`BTC-PERP`, `ETH-PERP`, **1 h** funding); no retail dated `I26`                                      | `USDC` settlement; `EUR`/`USDC` onboarding                             |                                                                         `25.0` / `50.0` _(up to `50/90` by tier/region)_ | `0.0` / `3.0` _(promo/base active schedule)_ |                               **`50.0` / `106.0`** _(or higher)_ | Separate derivatives portfolio with **opt-in Multi-Asset Collateral** (`USDC`, `BTC`, `ETH` with dynamic risk haircuts). High Tier-1 spot fee dominates at `USD 5,000`.                                                                                                                                                                                                                  | **CONDITIONAL.** API exposes hourly funding history, but `C4` must confirm whether EEA MiFID retail trades the identical native contract/book as Coinbase International (`Bermuda`) or a separate EU book (no offshore proxy allowed). Registry: unseen.                                                                                                              |
| **Bitstamp (by Robinhood)** (`Bitstamp Financial Services Ltd`, Slovenia ATVP MiFID II MTF + Luxembourg CSSF MiCA) | **YES** (30 EEA states MiFID MTF rollout `2026-04`) · Account: `unknown`                                       | **YES** (HTTP/WS `v2` + `collateral_currencies` & funding history) | Spot + **Cash-settled Perpetuals** (**8 h** funding at `00/08/16 UTC`); no retail dated `I26`                                            | `USD` / `USDC` / `EUR`                                                 |                                                                                                          `30.0` / `40.0` |      **`-0.5`** / **`1.5`** _(maker rebate)_ |                                              **`59.0` / `83.0`** | **Unified Margin.** Published static haircuts: **`USD 0.0%`, `EUR 0.8%`, `BTC 5.0%` (`0.95` weight)**; **`ETH` collateral haircut not listed in static trio** (must verify via `/api/v2/collateral_currencies/`). Thinner EU perp liquidity than OKX/Kraken.                                                                                                                             | **NEEDS METADATA CHECK.** EEA retail launch `2026-04` (engine feeds from `2025-10-07`) permits `[T0, 2026-09-29)` (`T0 >= 2026-04`), subject to verifying native REST archive retention depth >6 months without reading values. Registry: unseen.                                                                                                                     |
| **Crypto.com Exchange (EEA)** (`Foris DAX MT Ltd` Malta MiCA + Cyprus CySEC MiFID II)                              | **PARTIAL / ROLLOUT** (MiCA + CySEC MiFID passporting; Poland retail perp gate `unknown`) · Account: `unknown` | **YES** (Exchange REST/WS)                                         | Spot + Linear Perpetuals                                                                                                                 | `USDC`, `USD`, `EUR`                                                   |                                                                                                          `25.0` / `50.0` |            `2.0` / `4.0` _(up to `5.0/7.0`)_ |                                             **`54.0` / `108.0`** | Cross-margin haircuts apply; low fees require `CRO` staking. Dominated on un-staked retail fees and documentation transparency by OKX Europe, Bybit and Kraken Pro.                                                                                                                                                                                                                      | REST/archive endpoints exist, but EEA MiFID entity instrument segregation vs global book is unverified. Registry: unseen.                                                                                                                                                                                                                                             |

### 2.2 Group B: Global and derivatives-specialist CEXs (account facts & Poland Retail MiCA / MiFID II risk)

| Venue                                                             | Owner account status & Poland Retail regulatory standing (`2026-12-17`)                                                                                                                                                                                                                                                                                                                                                                           | Spot & derivatives fees (Base Tier, bps)                                                                                  | Collateral, archive & regulatory risk notes                                                                                                                                                                                                                                                                                                                                                                                                                                            | `C1` screening disposition                                                                                                                                                                                                                                                                  |
| ----------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Bybit (`Bybit Global` confirmed account vs `Bybit EU` entity)** | **Account: `CONFIRMED (2026-10-07)`** (owner opened a USDT perpetual position via API on `2026-10-07`, account believed global; [`venue-cost-check-v1.md:18`](venue-cost-check-v1.md), [`direction-decision-2026-10-31-brief.md:37`](direction-decision-2026-10-31-brief.md), [`ROADMAP.md`](../../ROADMAP.md)). New EU entity `Bybit EU GmbH` (Austria FMA MiCA CASP) covers **spot and spot-margin only** (no retail perpetuals/dated futures). | Global UTA VIP 0: Spot `10.0 / 10.0`; Perp & Dated `2.0 / 5.5` (+ `0–5` settlement on `I26`); **4-leg RT: `24.0 / 31.0`** | Global UTA `BTC`/`ETH` collateral value ratio `0.98`/`0.95`, zero interest on idle margin (`r_b = 0`). Ready native archive `[2024-10-01, 2026-09-29)` at `seen` level ([registry rows 28–31](seen-windows-registry.md#bybit-public-history)). **Regulatory risk:** trading USDT perpetuals from Poland as a retail resident on a global offshore account carries EU MiCA/MiFID migration, pair-restriction or offboarding risk (`Bybit EU` API serves only `Bybit EU` spot products). | **ACTIVE `C2` CANDIDATE (`r4` baseline).** Only confirmed derivatives account in the repository, tied at the top on `USD 5,000` cost hurdles (`6.90% / 8.73%` vs OKX `6.74% / 8.69%`) with a verified 2-year `seen` archive; offshore regulatory continuity is tracked as an explicit risk. |
| **Deribit** (`DRB Panama` / `Deribit FZE` VARA)                   | **Account: `unknown`** · Poland is not on Deribit's absolute sanctioned-country blocklist, **but** Deribit holds **no EU MiCA CASP or MiFID II retail venue license** (no EU retail passporting/protection; EEA retail solicitation restricted).                                                                                                                                                                                                  | Linear `USDC` Perps/Dated & Inverse `BTC`/`ETH`: typically `0.0 / 5.0` bps (perp/futures)                                 | Industry-reference liquidity and full multi-year archive for **`I26` dated futures** and cross-collateral margin, but unverified onboarding for a new Poland Retail account outside EU MiFID protection.                                                                                                                                                                                                                                                                               | **Excluded under the Poland Retail EU-compliance filter (`A3`)** unless owner elects Professional classification or confirms direct self-initiated onboarding eligibility.                                                                                                                  |
| **Binance**                                                       | **Account: `unknown`** · **`NO` for Poland Retail derivatives** (Polish users restricted from new `USDT`/`USDC`-margined futures and stablecoin margin loans from `2025-05-16`, followed by EU MiCA CASP transitional deadline contractions after `2026-07-01`).                                                                                                                                                                                  | Global base `10.0 / 10.0` spot, `2.0 / 5.0` perp (linear perps restricted in Poland)                                      | Linear stablecoin-margined carry unavailable to Polish retail accounts.                                                                                                                                                                                                                                                                                                                                                                                                                | **Excluded (`STOP` on Poland Retail linear derivatives access).**                                                                                                                                                                                                                           |
| **Bitget / Gate.io / KuCoin / MEXC**                              | **Account: `unknown`** (`MEXC` account reported open without recorded trade in [`venue-cost-check-v1.md:18`](venue-cost-check-v1.md)) · **No EU MiFID II retail derivatives license** (`Gate` Malta MiCA covers spot only; offshore perpetual books face EEA/KNF restrictions and regional fee ambiguity).                                                                                                                                        | Global spot `10.0` bps (`MEXC` promos vary by region), perps `0–2 / 2–6` bps                                              | Unlicensed offshore counterparty/freeze risk for EEA retail without offering better verified unified-collateral terms or cleaner archive provenance than Bybit (confirmed account) or OKX/Kraken (EU MiFID).                                                                                                                                                                                                                                                                           | **Excluded from `C2` shortlist** under the Poland Retail MiFID filter.                                                                                                                                                                                                                      |

### 2.3 Group C: Non-custodial Perpetual DEXs (self-custody, `USDC` settlement)

| Venue (Chain / Architecture)                   | Poland Retail access & Terms · Wallet status                                                                                   | API & Archive coverage for `C5` (`T0 >= 2024-10-01`, `< 2026-09-29`, `>= 90d` rule)                                                                                                                                                                                                                                                                                                           | Spot & Perp products · Funding grid                                                               |                                             Spot fee M / T (bps) |                          Perp fee M / T (bps) | Collateral structure at **USD 5,000** & smart-contract / venue risks                                                                                                                                                                                                                                                                                                                                                        | `C1` screening disposition                                                                                                         |
| ---------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------: | --------------------------------------------: | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| **Hyperliquid** (Hyperliquid L1 / `HyperCore`) | **Accessible non-custodially** (no centralized KYC; Poland not in restricted list; no EU MiFID protection) · Wallet: `unknown` | **CONFIRMED (`>> 90d`).** `POST /info` `fundingHistory` paginates (`500` rows/page from `startTime`); `candleSnapshot` returns `5,000` bars (`5,000 × 4h = 833 d`). Under `r5`, `C5` diagnostics is capped to `[2024-10-01, 2025-10-01)` (already `outcomes`-seen in [registry row 60](seen-windows-registry.md#other-venues-public-history)), preserving `[2025-10-01, 2026-09-29)` unspent. | `HyperCore` Spot (`UBTC/USDC`, `UETH/USDC`) + Linear `USDC` Perps (`BTC`, `ETH`, **1 h** funding) |                                                    `4.0` / `7.0` |                                 `1.5` / `4.5` | **USD 5,000 LIMITATION:** **Portfolio Margin** requires a **master account** with **`> USD 10,000` account value** (or `> USD 5M` 14d weighted volume) and **`< USD 25M`**, enabled **only with zero open positions and zero open orders** (falling back if supply/borrow caps bind). At **USD 5,000**, Spot and Perp wallets are **separate** (no cross-collateral), plus `UBTC`/`UETH` carries Unit/Arbitrum bridge risk. | **Penalized at USD 5,000 (split wallets); primary DEX short-perp leg** in two-venue pairs and scalability benchmark at `USD 25k+`. |
| **Lighter** (Ethereum ZK-Rollup)               | Non-custodial ZK-rollup · Wallet: `unknown`                                                                                    | Public REST/WS ticks & hourly funding; **Multi-Asset Margin launched late 2026** (post-`2026-09-29` cutoff), so historical parity under unified ETH margin is unavailable before `2026-09-29`.                                                                                                                                                                                                | Spot `ETH` + Linear `USDC` Perps (**1 h** funding)                                                | `0.0` / `0.0` _(Std, ~300ms speed bump)_; `0.4` / `2.8` _(Prem)_ | `0.0` / `0.0` _(Std)_; `0.4` / `2.8` _(Prem)_ | Multi-Asset Margin accepts `ETH` with LTV haircut and global/user supply caps; `BTC` spot leg narrower. Newer ZK-sequencer & smart-contract risk; 300ms speed bump exposes hedging legs to adverse selection.                                                                                                                                                                                                               | **Secondary DEX reserve** (no pre-`2026-09-29` unified-margin history; behind Hyperliquid as short-perp leg).                      |
| **Paradex** (Starknet Appchain)                | Non-custodial Starknet L2 · Wallet: `unknown`                                                                                  | Public REST/WS historical funding & trades (`>= 90d` inside `[2024-10-01, 2025-10-01)` / pre-`2026-09-29` for BTC/ETH perps). Registry: unseen.                                                                                                                                                                                                                                               | Linear `USDC` Perps (**1 h** funding); no native BTC/ETH spot market                              |                                                              N/A |   `0.0` / `3.5–4.5` _(API; UI retail promos)_ | **`USDC`-only collateral** (cannot hold spot BTC/ETH as margin). Lower liquidity depth than Hyperliquid; Starknet bridge/contract risk.                                                                                                                                                                                                                                                                                     | **Reserve short-perp leg only** (dominated on depth by Hyperliquid).                                                               |
| **dYdX v4** (dYdX Chain, Cosmos SDK)           | Open chain/Indexer, **but** official web frontends apply strict geo/derivatives IP filters · Wallet: `unknown`                 | **CONFIRMED (`>> 90d`).** Open-source Indexer REST/WS covers `[2024-10-01, 2025-10-01)`. Registry: unseen.                                                                                                                                                                                                                                                                                    | Linear `USDC` Perps (**1 h / per-block** funding); no native BTC/ETH spot                         |                                                              N/A |                                 `1.0` / `5.0` | **`USDC`-only collateral** (no spot cross-margin) + Cosmos/`Noble USDC` bridging friction and frontend geo-restrictions.                                                                                                                                                                                                                                                                                                    | **Reserve only** (dominated by Hyperliquid on liquidity, bridging simplicity and taker fee).                                       |
| **Drift / Velocity** (Solana)                  | **`SHUTDOWN / REDUCE-ONLY`**                                                                                                   | N/A (platform terminating)                                                                                                                                                                                                                                                                                                                                                                    | N/A                                                                                               |                                                              N/A |                                           N/A | Announced orderly wind-down on **`2026-12-14`** (following April 2026 exploit aftermath); entered **reduce-only mode `2026-12-16 14:00 UTC`**, full shutdown `2026-12-31`.                                                                                                                                                                                                                                                  | **HARD STOP / EXCLUDED.**                                                                                                          |

---

## 3. Structural comparison of two-venue and cross-transfer constructions (`r5`)

Per the `r5` mandate, two-venue setups explicitly account for **(a) non-nettable collateral
across venues**, **(b) transfer/bridge costs and settlement latency**, and **(c) single-leg
liquidation risk**. Their formula-and-tariff break-even hurdles are included in Section 4.

| Construction ID & Legs                                                                                                                                                                                                   |       Combined 4-leg trading fees at `$5k`: Maker / Taker (bps) | Collateral netting & structural capital efficiency at USD 5,000                                                                                                                                                                                                                                                                                                                                                                                                                                               | Transfer / bridge path, direct costs & latency                                                                                                                                                                                                                                  | Single-leg liquidation & operational failure modes                                                                                                                                                                                                                                                                                                                                              |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------: | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **TV-1: EEA MiCA Spot CEX + Perp DEX Short** _(e.g. `OKX Europe Spot` + `Hyperliquid Short Perp`, or self-custody Spot + `Hyperliquid Short Perp`)_                                                                      | **`19.0` / `29.0`** _(OKX Spot `8/10` + HL Perp `1.5/4.5`, ×2)_ | **NO COLLATERAL NETTING (`Split Capital`, `\alpha = 0.60 / 0.50`).** USD 5,000 splits into `N` (`USD 3,000 / 2,500` spot BTC/ETH on CEX/wallet) and `5,000 - N` (`USD 2,000 / 2,500` `USDC` perp margin + buffer on Hyperliquid), surviving a `+67% / +100%` rally before manual cross-venue rescue.                                                                                                                                                                                                          | Fiat `EUR` SEPA → CEX → `USDC` withdrawal to Arbitrum → Hyperliquid L1 bridge deposit (`~USD 3–6` round-trip network/withdrawal fees + L2 gas; `2–15 min` normal latency, longer if CEX queues withdrawals during volatility).                                                  | **HIGH single-leg liquidation risk:** during a sharp upward squeeze, the Hyperliquid short loses `USDC` equity immediately while the offsetting gain sits in spot `BTC`/`ETH` on the CEX. Rebalancing requires selling spot, withdrawing `USDC` (subject to CEX security holds/rate limits), bridging and depositing before maintenance margin is breached. Smart-contract risk on the DEX leg. |
| **TV-2: Low-Fee EEA Spot Purchase → On-Chain Deposit into Unified EEA MiFID Multi-Collateral Wallet** _(e.g. buy Spot on `OKX Europe` `8/10 bps` → withdraw `BTC`/`ETH` to `Kraken Multi-Collateral Futures` `2/5 bps`)_ |                  **`20.0` / `30.0`** + `2 ×` L1 withdrawal fees | **UNIFIED COLLATERAL DURING HOLD (`99%` BTC/ETH weight on Kraken, `\alpha = 0.85 / 0.72` at `$5k`, `0.88 / 0.75` at `$25k+`).** Once transferred, `BTC`/`ETH` sits directly inside Kraken's Multi-Collateral Futures engine backing the `1x` short, avoiding Kraken's `$5k` Spot Tier-1 fee while keeping unified margin during the hold. Note: because assets sit on Kraken during the hold, OKX balance drops near zero, so **exit spot sale on OKX always pays Regular Tier (`8/10 bps`), never `VIP 1`**. | `2` on-chain `BTC` or `ETH` L1 withdrawals per full cycle (`~USD 6–16` round-trip), plus a small `USDC`/`EUR` cash buffer on Kraken to avoid Kraken's `20 bps` auto-conversion fee. Exposed to unhedged price drift during the `10–60 min` transfer window unless pre-margined. | **Unhedged transfer-window risk** at entry/exit (mitigated if a small `USDC`/`EUR` buffer opens/closes the short in tranches). Two EEA KYC accounts required; EU Travel Rule (`TFR`) verification applies to CEX-to-CEX crypto transfers in Poland/EEA, which can delay automated transfers.                                                                                                    |
| **TV-3: Cross-Venue Perp-vs-Perp** _(e.g. `Long Perp on OKX/Kraken` + `Short Perp on Hyperliquid`, where net funding `f_S - f_L > 0`)_                                                                                   |      **`7.0` / `19.0`** _(OKX/Kraken `2/5` + HL `1.5/4.5`, ×2)_ | **NO COLLATERAL NETTING, TWO LIQUIDATION ENGINES (`\alpha = 0.70 / 0.50`, `N = USD 3,500 / 2,500` at `$5k`).** Capital splits `50/50` (`USD 2,500` per venue), leaving `~65% / ~95%` symmetric move buffers before maintenance margin (`~5%`) is breached on the losing leg.                                                                                                                                                                                                                                  | `USDC` split across Venue A (MiFID CEX) and Venue B (Hyperliquid); urgent cross-venue margin top-ups face CEX withdrawal holds + Arbitrum bridge latency (`~USD 3–6` per cycle).                                                                                                | **DOUBLE liquidation & basis-divergence risk:** flash wicks or venue-specific mark-price dislocations can liquidate one leg without filling/profiting equally on the other; mismatched funding clocks (`8 h` OKX/Bitstamp vs `1 h` Kraken/Hyperliquid) create timing basis risk; net edge is only the **difference** `f_short - f_long`.                                                        |

---

## 4. Required annualized yield across capital scales (`USD 5k / 25k / 100k`, formula & tariffs only)

To separate structures that fail universally from structures penalized specifically by
small-account fee tiers, fixed L1 transfer fees or Portfolio Margin minimums at **USD
5,000**, this section computes the **required annualized gross funding rate (or entry
basis) $f_{\text{req}}(C, D)$** at $C \in \{\text{USD } 5{,}000,\ \text{USD } 25{,}000,\
\text{USD } 100{,}000\}$ using **zero market data** and the Stage 2C capital-hurdle
equation ([`stage-2c-paper-screens-v1.md`](stage-2c-paper-screens-v1.md)):

$$f_{\text{req}}(C, D) = \frac{H - (1 - \alpha(C))\,r_b}{\alpha(C)} + c_{\text{RT}}(C)\cdot\frac{365}{D}, \qquad c_{\text{RT}}(C) = f_{\text{4-leg}}(C) + 2x(C) + \frac{F_{\text{fixed}}}{N(C)}$$

**Governance rule on capital and ranking interpretation:**

1. **Winner selection in `C2` for `C4`/`C5` is decided strictly on the registered `USD
5,000` column** (changing working capital requires a prior owner amendment to the
   program). The `USD 25,000` and `USD 100,000` columns are a **scalability diagnostic**.
2. **Resolution vs assumption noise:** for unified-collateral rows ($\alpha = 0.88 / 0.75$),
   the capital-ratio term $H / \alpha$ contributes **`5.68 / 6.67 pp/yr`** out of a
   `~6.4–9.0%/yr` total hurdle from a shared modeling assumption on $\alpha$. Differences
   of **`0.1–0.5 pp/yr`** between unified-margin candidates are **ties within assumption
   noise**, not definitive rankings. Moreover, a lower cost hurdle does **not** make a
   venue better: realized funding rates differ by venue and cannot be transferred across
   venues.

### 4.1 Fixed analytical assumptions and threshold caveats (zero market values read)

- **Hurdle on all reserved capital:** $H = 5.00\%\text{/yr}$ (`USD 250 / 1,250 / 5,000` per
  year), unverified idle-buffer interest $r_b = 0\%$ across all rows (matching
  [`stage-2c-measure-v1.md`](stage-2c-measure-v1.md)).
- **Hedged notional share $\alpha(C) = N / C$ (`Favorable / Conservative` corners):**
  - _Unified Multi-Collateral (`0.98–0.99` CEX weight):_ **`0.88 / 0.75`** (`OKX Europe`,
    `Bybit Global UTA`, `Kraken Multi-Collateral`, and `TV-2` at `USD 25k+`; `TV-2` uses
    `0.85 / 0.72` at `USD 5k` to keep an explicit `USD` fee buffer on Kraken).
  - _Hyperliquid Portfolio Margin at `USD 25k / 100k` (`0.88 / 0.75`, **unverified asset
    weight caveat**):_ documented Hyperliquid PM eligibility requires a **master account**
    with **`> USD 10,000` account value** (or `> USD 5M` 14d weighted volume) and **`< USD
25M`**, can be enabled **only with zero open positions and zero open orders**, and
    falls back if borrow/supply caps bind. Applying $\alpha = 0.88 / 0.75$ at `USD 25k+`
    **assumes CEX-equivalent collateral weight on `UBTC`/`UETH`**, which is **not
    confirmed** in the cited Hyperliquid docs (an unverified favorable assumption).
  - _Unified Multi-Collateral (`0.95` or dynamic weight):_ **`0.85 / 0.72`** (`Bitstamp`,
    `Coinbase Advanced`).
  - _Non-Nettable Split Collateral (`Spot` outside `Perp` margin):_ **`0.60 / 0.50`**
    (`Hyperliquid` at `USD 5k` below its `USD 10k` PM floor, and `TV-1` at all scales).
  - _Cross-Venue `Perp-vs-Perp` (`TV-3`):_ **`0.70 / 0.50`** (`N = USD 3,500 / 2,500` at
    `USD 5k`, matching Section 3; requires a **net funding spread** $f_S - f_L$).
- **Conditional (`*`) knife-edge tier assumptions at `USD 100,000` (for $D = 90\text{d}$,
  30-day rolling volume resets to zero before exit):**
  - **`OKX VIP 1` (`>= USD 100,000` assets: Spot `6.75/8.0`, Futures `1.6/4.5 bps`) and
    `Bybit VIP 1` (`>= USD 100,000` assets: Spot `6.75/8.0`, Perp `1.8/4.5 bps`):** marked
    conditional (`*`) because at `C = USD 100,000` any fee, haircut or adverse mark-to-market
    move drops equity below `USD 100,000`, and VIP status is evaluated on daily UTC asset
    snapshots rather than instantaneously on deposit before Trade #1.
  - **`TV-2` at `USD 100,000`:** during the hold, the `BTC`/`ETH` collateral sits on
    **Kraken**, leaving `~USD 0` on OKX, so **exit on OKX necessarily pays Regular Tier
    (`8.0/10.0 bps`)**. Table 4.2 therefore prices `TV-2` at `USD 100k` using OKX Regular
    Tier on both entry and exit (`c_RT = 26.7 / 56.1 bps` -> `6.76% / 8.94%` on `90d`; if
    entry waited one day post-snapshot for `VIP 1`, `90d` would be `6.71% / 8.86%`).
  - **`Kraken Pro` `Assets on Platform (AoP)` tiers (`$0+` `40/80`, `$2.5k+` `30/60`,
    `AoP >= $20k` `22/38`, `AoP >= $100k*` `15/30 bps`):** `USD 100k*` sits on the exact
    `AoP` boundary; furthermore, regional Kraken fee pages differ on `AoP` thresholds and
    whether Multi-Collateral Futures balances count toward `AoP` must be verified on an EU
    account. _(Under Kraken's legacy `25/40 bps` regional spot schedule, the `USD 5k` `90d`
    row would be `8.12% / 11.13%` instead of `8.98% / 14.37%`.)_
- **Non-fee slippage/spread ($2x$) & fixed network fees ($F_{\text{fixed}}$ per cycle):**
  $2x = 6.0 / 20.0\text{ bps}$ at `USD 5k` and `USD 25k` (`x = 3 / 10 bps` per leg per
  [`stage-2c-paper-screens-v1.md`](stage-2c-paper-screens-v1.md)); at `USD 100k`,
  $2x = 6.0 / 24.0\text{ bps}$ on deep books (OKX, Bybit, Kraken, Hyperliquid) and
  `6.0 / 30.0 bps` on thinner EU books (Bitstamp, Coinbase). Fixed cycle transfer fees:
  `USD 0` single-venue CEX; `USD 2 / 5` Hyperliquid Arbitrum onboarding; `USD 3 / 6` on
  `TV-1` & `TV-3`; `USD 6 / 16` on `TV-2` (two L1 BTC/ETH transfers).

### 4.2 Summary matrix: required annualized gross funding / entry basis (`Favorable Maker / Conservative Taker`, % per year)

| Venue / Construction (account & Poland Retail note)                                                           | Total all-in RT cost $c_{\text{RT}}$ (`$5k` → `$25k` → `$100k*`, Fav / Cons bps) | `D = 90d` (**`C2` decision col: `USD 5,000`**) |  `D = 90d` scale check: **`USD 25,000`** | `D = 90d` scale check: **`USD 100,000*`** |     `D = 30d` hold: **`$5k` → `$25k` → `$100k*`** | Regime diagnosis (`$5k` baseline vs `$25k / $100k*` scaling)                                                                                                            |
| ------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------: | ---------------------------------------------: | ---------------------------------------: | ----------------------------------------: | ------------------------------------------------: | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **OKX Europe** · Unified Spot + `X-Perps` _(EU MiFID: **YES**; acct `unknown`)_                               |                                         `26.0/50.0` → `26.0/50.0` → `22.7/49.0*` |                            **`6.74% / 8.69%`** |                          `6.74% / 8.69%` |                          `6.60% / 8.65%*` |    `8.85/12.75%` → `8.85/12.75%` → `8.44/12.63%*` | **Co-leads at `USD 5k`** (tied with Bybit within noise); flat low fees from dollar one, **gated on confirming `X-Perps` bulk archive `>= 90d`**.                        |
| **Bybit Global UTA** · Spot + Perp / `I26` _(Acct **`CONFIRMED 2026-10-07`**; offshore EU risk)_              |                                         `30.0/51.0` → `30.0/51.0` → `23.1/49.0*` |                            **`6.90% / 8.73%`** |                          `6.90% / 8.73%` |                          `6.62% / 8.65%*` |    `9.33/12.87%` → `9.33/12.87%` → `8.49/12.63%*` | **Co-leads at `USD 5k`** (`0.04–0.16 pp` from OKX): **only confirmed account + ready `728d` `seen` archive**; offshore MiCA/migration risk tracked separately.          |
| **TV-2: `OKX Spot → Kraken Multi-Collateral Perp`** _(2 EU CEXs; regular OKX exit)_                           |                                          `40.1/94.4` → `28.7/58.5` → `26.7/56.1` |                               `7.51% / 10.77%` |                          `6.85% / 9.04%` |                           `6.76% / 8.94%` |    `10.76/18.44%` → `9.18/13.79%` → `8.93/13.50%` | Third at `$5k` (L1 withdrawal drag `14–44 bps`); **joins the top unified-margin tie group at `$25k+`** inside Kraken's `99%`-LTV MiFID MTF wallet & confirmed archive.  |
| **Hyperliquid Single-Venue** · `HyperCore` Spot + Perp _(DEX; PM `> $10k` assumes CEX LTV)_                   |                                          `23.7/63.0` → `17.9/45.7` → `17.2/47.7` |              `9.29% / 12.55%` _(No PM: split)_ | `6.41% / 8.52%` _(PM, assumed `\alpha`)_ |  `6.38% / 8.60%` _(PM, assumed `\alpha`)_ |    `11.21/17.66%` → `7.86/12.22%` → `7.78/12.47%` | **Uncompetitive at `$5k`** (`<= $10k` split wallets); **jumps into the top tie group at `$25k+`** once PM unlocks (conditional on unverified `UBTC`/`UETH` PM haircut). |
| **Kraken Pro Native** · Multi-Collateral Spot + Perp / `I26` _(EU MiFID: **YES**; acct `unknown`)_            |                                       `81.4/190.0` → `54.0/106.0` → `40.0/94.0*` |                               `8.98% / 14.37%` |                         `7.87% / 10.97%` |                         `7.30% / 10.48%*` | `15.58/29.78%` → `12.25/19.56%` → `10.55/18.10%*` | Penalized at `$5k` by entry spot fees (`30d` needs `15.6–29.8%`); `AoP` tiers cut `90d` Maker to `7.30%*` at `$100k` if Futures balances qualify for EU `AoP`.          |
| **Bitstamp** · Unified Spot + Perp _(EU MiFID: **YES**; acct `unknown`)_                                      |                                         `65.0/105.0` → `45.0/87.0` → `29.0/77.0` |                               `8.52% / 11.20%` |                         `7.71% / 10.47%` |                          `7.06% / 10.07%` |   `13.79/19.72%` → `11.36/17.53%` → `9.41/16.31%` | Cheap perp (`-0.5/1.5 bps`) offset by `$5k–$25k` spot fees; narrows gap only on `90d+` Maker at `$100k`, still behind top group on Taker & depth.                       |
| **Coinbase Advanced EEA** · Multi-Asset Spot + Perp _(EU MiFID: **YES**; acct `unknown`)_                     |                                       `56.0/128.0` → `56.0/110.0` → `26.0/76.0*` |                               `8.15% / 12.14%` |                         `8.15% / 11.41%` |                         `6.94% / 10.03%*` |  `12.70/22.52%` → `12.70/20.33%` → `9.05/16.19%*` | High `$5k–$25k` spot drag; competitive only on `90d+` Maker at `$100k+` `USDC`/volume tiers.                                                                            |
| **TV-1: `OKX Spot + Hyperliquid Perp`** _(Split collateral across CEX + DEX)_                                 |                                         `35.0/73.0` → `27.0/53.8` → `23.0/50.2*` |                               `9.75% / 12.96%` |                         `9.43% / 12.18%` |                         `9.27% / 12.04%*` | `12.59/18.88%` → `11.62/16.55%` → `11.13/16.11%*` | **Does not scale (`Split-Capital Ceiling`):** non-nettable collateral locks $H/\alpha$ at `8.33% / 10.00%` even at `$100k`. Dominated by unified setups at every scale. |
| **TV-3: `Perp-vs-Perp` (`OKX/Kraken Long + HL Short`)** _(Requires spread $f_S - f_L$, `\alpha = 0.70/0.50`)_ |                                         `21.6/63.0` → `14.7/43.8` → `12.6/43.2*` |                   `8.02% / 12.55%` _(spread!)_ |             `7.74% / 11.78%` _(spread!)_ |             `7.66% / 11.75%*` _(spread!)_ |    `9.77/17.66%` → `8.93/15.33%` → `8.68/15.26%*` | Low fee drag, **but** requires a persistent `7.7–12.6%/yr` **cross-venue funding spread** $f_S - f_L$ across two independent liquidation engines.                       |

_`*` Conditional `USD 100,000` rows sit right on the `>= USD 100,000` asset/AoP threshold:
any drawdown, haircut or daily-snapshot lag reverts fees toward the `USD 25,000` column._

### 4.3 Dollar excess return scaling above the `5.0%` hurdle

Each `+1.0%` of realized annualized funding/basis above $f_{\text{req}}(C, D)$ generates
$\Delta\text{USD/yr} = 0.01 \cdot \alpha(C) \cdot C$ of net excess profit above the `5%`
idle hurdle (`USD 250` / `USD 1,250` / `USD 5,000`):

- At **`USD 5,000` (registered program baseline):** **`USD 37.50 – 44.00 / yr`** per `+1%`
  excess yield on unified margin (`USD 25 – 30 / yr` on split margin), which is
  process-validation scale rather than standalone income.
- At **`USD 25,000`**: **`USD 187.50 – 220.00 / yr`** per `+1%` excess yield; crossing
  `USD 10,000` unlocks Hyperliquid Portfolio Margin and compresses `TV-2` L1 transfer drag
  from `14–44 bps` to `3–9 bps`.
- At **`USD 100,000`**: **`USD 750.00 – 880.00 / yr`** per `+1%` excess yield, with Kraken
  `AoP`, `TV-2` and conditional `VIP 1` schedules converging into the `~6.4–7.3%` (Maker) /
  `~8.6–10.5%` (Taker) `90d` band.

---

## 5. `C1` audit of `C5` historical data availability (`T0 >= 2024-10-01`, `< 2026-09-29 00:00 UTC`)

Under `r5`, every `C5` branch must satisfy:

1. Lower bound **`T0 = max(first shared full UTC trading day with native coverage,
2024-10-01 00:00 UTC)`**, keeping pre-`2023-02-01` data, the backward holdout
   `[2023-02-01, 2024-09-16)` and the transition purge `[2024-09-16, 2024-10-01)` strictly
   untouched;
2. For non-Bybit venues/pairs with shared native history from `2024-10-01` or earlier
   (`Kraken`, `Hyperliquid`, `TV-1`, `TV-2`), `C5` diagnostics must pre-register a
   **fixed-length window inside `[2024-10-01, 2025-10-01)`**, preserving **`[2025-10-01,
2026-09-29)` unspent**; only 2026-launched products without discovery-year history
   (`OKX Europe X-Perps`, `Bitstamp Perps`) may pre-register inside `[T0, 2026-09-29 00:00 UTC)`;
3. At least **90 consecutive full UTC days** of shared **native** series confirmed by
   metadata prior to fetch (no cross-venue or global-swap proxy), respecting the
   [seen-windows registry](seen-windows-registry.md) and the
   [24 closed HYP-012 v2 intervals](source-lead-forward-cohort-v2-administrative-stop.md#closed-data-windows).

| Candidate branch                                                                | Permitted `C5` diagnostic window under `r5`                                                                     | Documented launch & API / archive retention as of `2026-12-17`                                                                                                                                                                                                                                                           | Meets `>= 90` consecutive native UTC days?                                                                                   | Prior exposure in `seen-windows-registry.md`                                                                                                                 | Pre-`C4`/`C5` gate or metadata gap                                                                                    |
| ------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------- |
| **1. Bybit Global · `A1`** (`r4` baseline)                                      | `[2024-10-01, 2026-09-29)` (narrow v3 exception for previously seen fields only)                                | Spot + `BTCUSDT`/`ETHUSDT` Linear Perps `4h` + 8 h funding already verified across the 2-year window.                                                                                                                                                                                                                    | **`CONFIRMED` (`728` days).**                                                                                                | **`outcomes` / `features` seen** ([rows 28–31](seen-windows-registry.md#bybit-public-history)).                                                              | Account confirmed `2026-10-07`; requires owner `C5` approval + acceptance of offshore EU regulatory risk note.        |
| **2. OKX Europe · `A1`** (`r4` baseline)                                        | Pre-registered fixed window in `[T0, 2026-09-29 00:00 UTC)` (`T0 >= 2026-04-16`)                                | `X-Perps` announced **`2026-04-15`**. REST `GET /api/v5/public/funding-rate-history` retains **up to 3 months** from query date (`~2026-09-17..2026-12-17`, leaving **`< 15` days** inside `< 2026-09-29`). Bulk `okx.com/historical-data` does not confirm `*-XPERP-*` inclusion back to `<= 2026-07-01` by docs alone. | **`UNCONFIRMED` (REST alone fails; depends on bulk archive).** Without bulk confirmation: `INSUFFICIENT_DATA` without fetch. | None recorded (`unseen`).                                                                                                                                    | Metadata-only check of `okx.com/historical-data` for `*-XPERP-*` (`<= 2026-07-01`) + owner account check (`unknown`). |
| **3. Kraken Pro / `TV-2` (`OKX Spot → Kraken Perp`) · `A1` (and `I26`)** (`r5`) | Pre-registered fixed window inside **`[2024-10-01, 2025-10-01)`** (`[2025-10-01, 2026-09-29)` kept unspent!)    | Kraken Multi-Collateral Linear Perps (`PF_XBTUSD`, `PF_ETHUSD`), `GET /derivatives/api/v3/historical-funding-rates`, Kraken/OKX Spot `OHLCVT` active across `2024–2026`.                                                                                                                                                 | **`CONFIRMED` (`365` days in discovery year; `[2025-10-01, 2026-09-29)` preserved clean).**                                  | None recorded (`unseen`).                                                                                                                                    | Merge `r5` first + owner account check (`unknown`) + pre-register fixed window in `C4`.                               |
| **4. Bitstamp · `A1`** (`r5` reserve)                                           | Pre-registered fixed window in `[T0, 2026-09-29 00:00 UTC)` (`T0 >= 2026-04` EEA rollout)                       | EEA MiFID rollout `2026-04` (engine feeds from `2025-10-07`). Static docs omit `ETH` collateral haircut and exact unauthenticated REST funding lookback cap.                                                                                                                                                             | **`UNCONFIRMED` without metadata check.**                                                                                    | None recorded (`unseen`).                                                                                                                                    | Merge `r5` + verify `ETH` haircut and REST retention depth (only if needed).                                          |
| **5. Coinbase Advanced EEA · `A1`** (`r5` reserve)                              | Pre-registered fixed window (`[2024-10-01, 2025-10-01)` if shared native book; else post-launch `< 2026-09-29`) | `public/get_funding_rate_history` covers the global derivatives gateway, but EEA MiFID native contract identity vs Coinbase International (`Bermuda`) is unconfirmed.                                                                                                                                                    | **`CONDITIONAL`** on native EEA book identity (no offshore proxy).                                                           | None recorded (`unseen`).                                                                                                                                    | Dominated on `USD 5k` fees before resolving contract-identity metadata.                                               |
| **6. Hyperliquid / `TV-1` (`OKX Spot + HL Perp`) · `A1`** (`r5` DEX benchmark)  | Pre-registered fixed window inside **`[2024-10-01, 2025-10-01)`** (`[2025-10-01, 2026-09-29)` kept unspent!)    | Paginated `fundingHistory` (`500`/page from `startTime`) and `candleSnapshot` (`5,000` `4h` bars = `833 d`) cover `[2024-10-01, 2025-10-01)`.                                                                                                                                                                            | **`CONFIRMED` (`365` days in discovery year).**                                                                              | **`outcomes`-seen** on `[2024-09-30 16:00, 2025-10-01)` ([row 60](seen-windows-registry.md#other-venues-public-history)); `[2025-10-01, 2026-09-29)` unseen. | Penalized at `USD 5k` (`<= $10k` no PM); merge `r5` first if ever selected.                                           |

---

## 6. `C1` synthesis: funnel filtering and `USD 5,000` handoff to `C2`

### 6.1 Immediate `C1` eliminations and reserves (documented grounds, zero market reads)

1. **`Drift / Velocity` (Solana):** Hard operational `STOP` (shutdown announced `2026-12-14`,
   entered reduce-only mode `2026-12-16 14:00 UTC`, offline `2026-12-31`).
2. **`Binance`:** Hard regulatory `STOP` for Poland Retail linear carry (`USDT`/`USDC`
   futures restricted in Poland from `2025-05-16`, followed by post-`2026-07-01` EU MiCA
   CASP contractions).
3. **`Deribit`, `Bitget`, `Gate.io`, `KuCoin`, `MEXC`:** Excluded under the Poland Retail
   EU-licensing filter (`A3`) because none holds an EU MiFID II retail derivatives venue
   passport and none has a confirmed derivatives trade on record in this repository.
4. **`Crypto.com Exchange`, `Coinbase Advanced`, `Bitstamp`, `dYdX v4`, `Paradex`,
   `Lighter`:** Held in documented reserve (at the registered `USD 5,000` working capital,
   `Crypto.com`, `Coinbase` and `Bitstamp` pay `50–128+ bps` 4-leg RT costs without beating
   `OKX Europe`, `Bybit` or `TV-2`; `dYdX v4` and `Paradex` are `USDC`-only without beating
   Hyperliquid's depth; `Lighter` Multi-Asset Margin post-dates `2026-09-29`).

### 6.2 Active `C2` shortlist at the registered `USD 5,000` working capital

Because **`C4` and `program-plan-2026-11.md` fix working capital at `USD 5,000`**, `C2`
must select **at most one winner** (or record `STOP`) on the **`USD 5,000`** figures:

1. **`Bybit Global UTA` (`r4` baseline; `90d` hurdle `6.90% / 8.73%` at `USD 5k`):**
   Co-leads on `USD 5,000` cost hurdles (tied with `OKX Europe` within `0.04–0.16 pp/yr`),
   is the **only venue with confirmed repository account access (`2026-10-07`)**, and has a
   **ready `728`-day `[2024-10-01, 2026-09-29)` `seen` archive**. Main trade-off: non-MiFID
   global account continuity risk for a retail resident of Poland (`Bybit EU` is spot-only).
2. **`OKX Europe` (`r4` baseline; `90d` hurdle `6.74% / 8.69%` at `USD 5k`):**
   Co-leads on `USD 5,000` cost hurdles with full **EU MiFID II + MiCA** retail compliance
   and unified multi-currency collateral (`0.98` BTC/ETH weight), **but is blocked on `C5`
   data** unless a metadata-only check of `okx.com/historical-data` confirms `*-XPERP-*`
   files back to `<= 2026-07-01` (REST retains `< 15` days before `2026-09-29`). Account
   status: `unknown`.
3. **`TV-2` (`OKX Europe Spot → Kraken Multi-Collateral Perp`) & Native `Kraken Pro` (`r5`,
   after `r5` merge; `90d` hurdle `7.51% / 10.77%` for `TV-2` and `8.98% / 14.37%` native
   at `USD 5k`):**
   Best **EU MiFID MTF venue with a confirmed `clean` multi-year archive** (preserving
   `[2025-10-01, 2026-09-29)` unspent while diagnosing inside `[2024-10-01, 2025-10-01)`)
   and **`0.99` BTC/ETH collateral weight**. At `USD 5k` it pays higher entry/transfer
   friction than `OKX Europe` and `Bybit`, while at `USD 25k+` `TV-2` (`6.85% / 9.04%`)
   converges into the top cost-hurdle tie group. Account status: `unknown`.
4. _Scalability note (`USD 25k+` only, not eligible to win at `USD 5k` without a capital
   amendment):_ **`Hyperliquid` single-venue Portfolio Margin** flips from `9.29% / 12.55%`
   at `USD 5k` (split wallets) into the top cost-hurdle tie group (`6.41% / 8.52%`, subject
   to verifying `UBTC`/`UETH` PM haircuts) once capital exceeds `USD 10,000`, whereas
   cross-venue split-collateral `TV-1` (`9.27–9.75% / 12.04–12.96%`) fails to scale.

### 6.3 Open owner facts before closing `C2` → `C4`

- Confirm whether `C2` should prioritize **EU MiFID regulatory compliance** (`OKX Europe` if
  bulk archive exists, otherwise `TV-2` / `Kraken` on `[2024-10-01, 2025-10-01)` after `r5`
  merges) or **immediate readiness on the confirmed account** (`Bybit Global` on
  `[2024-10-01, 2026-09-29)` `seen` data, accepting the documented offshore-account risk);
- Confirm the owner's accessible passive benchmark **`A0`** in Poland (`USDC` / `EUR`) vs
  the `5.0%` annual reference hurdle on **USD 5,000**;
- Record the single selected `C2` branch (or a reasoned `STOP`) before drafting `C4`.

---

## 7. Primary official sources (`verified_at: 2026-12-16/17`, no market values queried)

- **Bybit (repository account record, EU MiCA perimeter & global UTA fees):**
  - Repository confirmation (`2026-10-07` USDT perpetual trade):
    [`docs/research/venue-cost-check-v1.md`](venue-cost-check-v1.md) (line 18) and
    [`docs/research/direction-decision-2026-10-31-brief.md`](direction-decision-2026-10-31-brief.md)
    (line 37);
  - Bybit EU MiCAR scope (`Bybit EU GmbH`, Vienna FMA CASP; spot and spot-margin only, no
    retail derivatives):
    https://www.bybit.eu/en-EU/learn/regulation-and-micar/what-european-crypto-users-should-know-about-bybit-eu-and-micar
    and https://www.bybit.eu/en-EU/help-center/article/Introduction-to-Spot-Margin-Trading ;
  - Bybit global perpetual & spot fee schedules:
    https://www.bybit.com/en/help-center/article/Perpetual-Futures-Contract-Fees-Explained
    and https://www.bybit.com/en-US/help-center/s/article/Bybit-Spot-Fees-Explained .
- **OKX Europe:**
  - `X-Perps` MiFID II launch (`2026-04-15`, `<= 10x` retail leverage, multi-asset
    collateral, NBP):
    https://www.okx.com/learn/okx-x-perps-mifid-regulated-crypto-futures-derivatives-europe ;
  - Fee tiers & VIP 1 (`>= USD 100,000` asset snapshot):
    https://www.okx.com/eu/help/fee-details-for-trading and https://www.okx.com/fees ;
  - Collateral discount ratios (`0.98` Tier-1 BTC/ETH):
    https://www.okx.com/trade-market/discount-rate ;
  - REST `funding-rate-history` (`instType=FUTURES`, up to 3-month retention) and bulk
    historical portal:
    https://my.okx.com/docs-v5/en/#public-data-rest-api-get-funding-rate-history and
    https://www.okx.com/historical-data .
- **Kraken Pro / Kraken Derivatives:**
  - Spot & Futures fee tiers and `Assets on Platform (AoP)` rollout (`2026-07-09`, regional
    `AoP` variations): https://blog.kraken.com/product/pro/new-kraken-pro-fee-tiers ,
    https://www.kraken.com/features/fee-schedule , https://www.kraken.com/en-gb/pro/fees
    and https://www.kraken.com/en-au/pro/fees ;
  - EEA Multi-Collateral Derivatives, haircuts (`EUR 0%`, `USD 0%`, `USDC 0.5%`, `BTC 1.0%`,
    `ETH 1.0%`) & `0.2%` non-USD conversion fee:
    https://support.kraken.com/hc/articles/multi-collateral-derivatives-contracts-for-eea-clients ,
    https://support.kraken.com/hc/articles/derivatives-collateral-currencies and
    https://support.kraken.com/hc/articles/fees-charges-for-multi-collateral-derivatives ;
  - Historical funding API:
    https://docs.kraken.com/api/docs/futures-api/trading/historical-funding-rates .
- **Coinbase Advanced (EEA):**
  - European MiFID regulated futures rollout & `USDC` multi-asset collateral:
    https://www.coinbase.com/blog/futures-contracts-europe and
    https://help.coinbase.com/en/coinbase/trading-and-funding/advanced-trade/what-are-fees ;
  - Derivatives funding-rate history API:
    https://docs.cdp.coinbase.com/intx/reference/getfundingratehistory .
- **Bitstamp (by Robinhood):**
  - EEA MiFID MTF perpetual futures general launch (`2026-04`), `00/08/16 UTC` 8 h funding &
    haircuts (`USD 0%`, `EUR 0.8%`, `BTC 5%`):
    https://blog.bitstamp.net/post/bitstamp-by-robinhood-announces-general-launch-for-crypto-perpetual-futures-for-institutional-and-retail-investors/
    and https://www.bitstamp.net/derivatives/perpetual-futures/trading-information/ ;
  - Fee schedule (`Spot 0.30%/0.40%`, `Perp -0.005%/0.015%`) & API:
    https://www.bitstamp.net/fee-schedule/ and https://www.bitstamp.net/api/ .
- **Crypto.com Exchange:**
  - Spot & Derivatives fee schedule: https://crypto.com/exchange/document/fees-limits .
- **Hyperliquid:**
  - Fee tiers (Tier 0 Perps `0.015%/0.045%`, Spot `0.040%/0.070%`):
    https://hyperliquid.gitbook.io/hyperliquid-docs/trading/fees ;
  - Portfolio Margin thresholds & FAQ (`master account`, `> USD 10,000` or `> USD 5M` 14d
    volume, `< USD 25M`, enable only with zero open positions/orders):
    https://hyperliquid.gitbook.io/hyperliquid-docs/trading/portfolio-margin and
    https://hyperliquid.gitbook.io/hyperliquid-docs/support/faq/portfolio-margin ;
  - Info API (`fundingHistory` 500-row pagination, `candleSnapshot` 5,000-bar cap):
    https://hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint .
- **dYdX v4, Paradex, Lighter, Deribit, Binance, Drift / Velocity:**
  - dYdX v4 fees & Indexer API: https://docs.dydx.exchange/ ;
  - Paradex docs & fees: https://docs.paradex.trade/ ;
  - Lighter docs & Multi-Asset Margin: https://docs.lighter.xyz/ ;
  - Deribit restricted jurisdictions & fees:
    https://support.deribit.com/hc/en-us/articles/25944487427741-Restricted-Jurisdictions
    and https://www.deribit.com/kb/fees ;
  - Binance Poland May 2025 linear futures / stablecoin margin restrictions:
    https://www.binance.com/en/square/post/23737633171001 ;
  - Velocity (rebuilt Drift) `2026-12-14` shutdown & `2026-12-16 14:00 UTC` reduce-only
    timeline:
    https://solanacompass.com/news/velocity-the-rebuilt-drift-exchange-is-winding-down-as-its-partner-recovery-package-ends-unused
    and
    https://cointelegraph.com/news/drifts-recovery-plan-falls-apart-successor-exchange-velocity-shuts-down .
