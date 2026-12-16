# Carry venue and two-venue comparison (C1 v1): EEA retail eligibility, collateral, fees and archive metadata

Status: **C1 documentation, tariff-formula scale analysis (`USD 5k / 25k / 100k`) and
archive-metadata report (`v1`), written `2026-12-16` from `origin/main` `01daf5f` on top of
the `r5` Carry `C1–C2` scope amendment (`2a211de`, pending review).**

- **Checklist and journal:** [Gemini Carry card](../consilium/schurfer-v3/gemini-carry.md)
- **Program scope:** [Schurfer v3 program amendment](program-plan-2026-11.md#schurfer-v3)
- **Reference baselines:** [Stage 2C paper screens v1](stage-2c-paper-screens-v1.md) and
  [Stage 2C measurement v1](stage-2c-measure-v1.md)

## Provenance and zero-exposure statement

1. **Official documentation and archive specifications only (`verified_at: 2026-12-16`).**
   No historical or current market value was queried, fetched or read on any venue or
   window: zero prices, candlesticks, settled or predicted funding rates, basis spreads,
   open interest, order-book snapshots or strategy returns.
2. **No account login, no paid request, no secret, no production access.**
   Owner-specific account eligibility is recorded as `unknown` across every venue until
   explicitly confirmed by the owner. Venue screening is not restricted to pre-existing
   accounts.
3. **Formula-and-tariff-only required-yield scale table (`USD 5k / 25k / 100k`); no market
   reads.**
   Per the owner's `2026-12-16` authorization, Section 4 adds a purely analytical
   break-even funding / basis table across **USD 5,000**, **USD 25,000** and **USD 100,000**
   derived solely from published exchange fee tiers, asset-balance / Portfolio Margin
   thresholds, collateral haircuts and fixed network transfer fees (using the repository's
   [`stage-2c-paper-screens-v1.md`](stage-2c-paper-screens-v1.md) notation). No market data
   calculations on newly added venues are performed until `r5` passes review, and **USD
   5,000** remains the registered working capital for `C4`/`C5`.

---

## 1. Regulatory baseline for a retail resident of Poland (EEA, December 2026)

Under the European Union's dual crypto-regulatory perimeter in full force after the
**2026-07-01** end of MiCA transitional arrangements:

- **Spot trading and custody (`MiCA`, Regulation (EU) 2023/1114)** require an authorized
  EU Crypto-Asset Service Provider (`CASP`) passported into Poland, plus MiCA-compliant
  e-money / fiat quote pairs (`USDC`, `EUR`, `EURC`; `USDT` spot/derivatives availability is
  restricted across regulated EEA venues).
- **Crypto derivatives (`MiFID II`, Directive 2014/65/EU)** — including perpetual futures,
  expiry-perpetuals (`X-Perps`) and dated futures (`I26`) — are financial instruments that
  **cannot** be offered to EEA retail clients under a MiCA CASP license alone. Legal retail
  access in Poland on a centralized exchange requires an EU **MiFID II investment firm or
  Multilateral Trading Facility (`MTF`)** authorization (with mandatory appropriateness
  assessment, negative-balance protection and retail leverage caps, typically up to `10x`).
- **Non-custodial perpetual DEXs** execute directly on smart contracts / L1 appchains
  without a centralized MiFID broker intermediary (`USDC` collateral on-chain), trading
  away custodial geo-restrictions for smart-contract, bridge, oracle and sequencer risks,
  while remaining subject to the user's personal tax and local legal obligations.

---

## 2. Single-venue comparison matrix (BTC and ETH, USD 5,000 working capital)

All fee figures below quote **Base / Entry Tier (`Tier 1`, `< USD 10,000` 30-day volume,
zero exchange-token staking)** in basis points (`1 bps = 0.01%`) per side. For a two-leg
spot-plus-short-derivative carry trade, a full entry-and-exit round trip crosses **four
executions** (`2 × spot + 2 × derivative`), excluding spread, market impact, borrow/conversion
charges and funding.

### 2.1 Group A — EEA-regulated CEXs (MiFID II derivatives + MiCA spot)

| Venue (EU entities)                                                                                                | Poland Retail legal status · Account status                                                                    | API (Spot / Deriv / Funding)                                       | Spot & BTC/ETH derivatives · Funding grid                                                                                                | Settlement & quote currency                                            |                                                                                                         Spot fee M / T (bps) |                        Deriv fee M / T (bps) |                                   4-leg fee RT: Maker / Taker (bps) | Unified collateral, haircuts & borrow / conversion rules                                                                                                                                                                                                                                                                                                                                         | Archive coverage `< 2026-09-29` (`>= 90d` native rule) & registry status                                                                                                                                                                                                                                                                                              |
| ------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------: | -------------------------------------------: | ------------------------------------------------------------------: | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **OKX Europe** (`OKX Financial Ltd`, Malta MiFID II + MiCA)                                                        | **YES** (MiFID appropriateness test, `<= 10x`, NBP) · Account: `unknown`                                       | **YES** (`OKX v5` REST/WS; `X-Perps` under `instType=FUTURES`)     | Spot + **`X-Perps`** (60-month expiry futures with funding, 8 h default); standard dated `I26` EEA retail availability unconfirmed       | `USDC`, `EUR` (MiCA-compliant quotes)                                  |                                                                                                               `8.0` / `10.0` |                                `2.0` / `5.0` |                                                 **`20.0` / `30.0`** | **Unified Multi-Currency Cross-Margin.** Spot `BTC`/`ETH` back `X-Perps` at **`0.98` discount ratio (`2.0%` haircut, Tier 1)**. Negative cash equity triggers auto-borrow interest if cash buffer is exhausted. High capital efficiency at USD 5,000.                                                                                                                                            | **UNCONFIRMED (`GAP`).** `X-Perps` announced `2026-04-15` (~166 d before `2026-09-29`), **but** REST `funding-rate-history` keeps up to **3 months** from query date (`~2026-09-17` on `2026-12-16`, leaving `< 15 d` in window). Passing `>= 90d` requires confirming `*-XPERP-*` files in bulk `okx.com/historical-data` back to `<= 2026-07-01`. Registry: unseen. |
| **Kraken Pro / Derivatives** (`Payward Europe Digital Solutions Ltd`, Cyprus MiFID II MTF + MiCA)                  | **YES** (MiFID MTF retail, `<= 10x`) · Account: `unknown`                                                      | **YES** (Spot REST/WS + Futures `v3` `historical-funding-rates`)   | Spot + **Linear Multi-Collateral Perps** (`PF_XBTUSD`, `PF_ETHUSD`, **1 h** funding) + **Fixed-Maturity Dated Futures** (`I26` eligible) | `USD` valuation/PnL settlement; `EUR`, `USDC`, `BTC`, `ETH` collateral | `40.0` / `80.0` _(`$0+`; `30/60` at `$2.5k+`; `22/38` at `AoP >= $20k`; `15/30` at `AoP >= $100k`; legacy regional `25/40`)_ |                                `2.0` / `5.0` | **`75.4` / `170.0`** _(`$5k` AoP; drops to `34/70` at `$100k` AoP)_ | **Multi-Collateral Futures Wallet** (free internal transfer from Kraken Spot). Haircuts: **`BTC 1.0%` (`0.99` weight), `ETH 1.0%`, `EUR 0.0%`, `USDC 0.5%`, `USD 0.0%`**. No ongoing borrow to hold spot-equivalent collateral; if `USD` balance drops `< 0` for fees/losses, auto-conversion charges **`20 bps` (`0.2%`)** in ascending haircut order (avoidable via `USD`/`USDC` cash buffer). | **CONFIRMED (`>> 90d`).** Full multi-year native funding history via `GET /derivatives/api/v3/historical-funding-rates` since inception + downloadable Spot OHLCVT CSVs and Futures candles covering `[2024-10-01, 2026-09-29)`. Registry: unseen (`clean`).                                                                                                          |
| **Coinbase Advanced (EEA)** (`Coinbase Financial Services Europe Ltd`, Cyprus MiFID II + MiCA)                     | **YES** (Poland + 26 EEA states via MiFID entity, `<= 10x`) · Account: `unknown`                               | **YES** (Advanced Trade REST/WS + `get_funding_rate_history`)      | Spot + **Perpetual-style Futures** (`BTC-PERP`, `ETH-PERP`, **1 h** funding); no retail dated `I26`                                      | `USDC` settlement; `EUR`/`USDC` onboarding                             |                                                                             `25.0` / `50.0` _(up to `50/90` by tier/region)_ | `0.0` / `3.0` _(promo/base active schedule)_ |                                  **`50.0` / `106.0`** _(or higher)_ | Separate derivatives portfolio with **opt-in Multi-Asset Collateral** (`USDC`, `BTC`, `ETH` with dynamic risk haircuts). High Tier-1 spot fee dominates short-horizon turnover.                                                                                                                                                                                                                  | **PARTIAL / NEEDS IDENTITY CHECK.** API exposes hourly funding history, but `C4` must confirm whether EEA MiFID retail orders route to an identical native contract/book as Coinbase International (`Bermuda`) or a distinct EU book (no offshore proxy allowed). Registry: unseen.                                                                                   |
| **Bitstamp (by Robinhood)** (`Bitstamp Financial Services Ltd`, Slovenia ATVP MiFID II MTF + Luxembourg CSSF MiCA) | **YES** (30 EEA states MiFID MTF rollout `2026-04`) · Account: `unknown`                                       | **YES** (HTTP/WS `v2` + `collateral_currencies` & funding history) | Spot + **Cash-settled Perpetuals** (**8 h** funding at `00/08/16 UTC`); no retail dated `I26`                                            | `USD` / `USDC` / `EUR`                                                 |                                                                                                              `30.0` / `40.0` |      **`-0.5`** / **`1.5`** _(maker rebate)_ |                                                 **`59.0` / `83.0`** | **Unified Margin.** Published static haircuts: **`USD 0.0%`, `EUR 0.8%`, `BTC 5.0%` (`0.95` weight)**; **`ETH` collateral haircut not listed in static trio** (must verify via `/api/v2/collateral_currencies/`). Very cheap perp leg, expensive Tier-1 spot leg.                                                                                                                                | **LIKELY `>= 90d`, NEEDS METADATA CHECK.** EEA retail launch `2026-04` (engine feeds from `2025-10-07`), giving ~5+ months before `2026-09-29`, subject to verifying native REST archive pagination depth without reading values. Registry: unseen.                                                                                                                   |
| **Crypto.com Exchange (EEA)** (`Foris DAX MT Ltd` Malta MiCA + Cyprus CySEC MiFID II)                              | **PARTIAL / ROLLOUT** (MiCA + CySEC MiFID passporting; Poland retail perp gate `unknown`) · Account: `unknown` | **YES** (Exchange REST/WS)                                         | Spot + Linear Perpetuals                                                                                                                 | `USDC`, `USD`, `EUR`                                                   |                                                                                                              `25.0` / `50.0` |            `2.0` / `4.0` _(up to `5.0/7.0`)_ |                                                **`54.0` / `108.0`** | Cross-margin haircuts apply; low fees require `CRO` staking. Strictly dominated on un-staked retail fees and documentation transparency by OKX Europe and Kraken Pro.                                                                                                                                                                                                                            | REST/archive endpoints exist, but EEA MiFID entity instrument segregation vs global book is unverified. Registry: unseen.                                                                                                                                                                                                                                             |

### 2.2 Group B — Global and derivatives-specialist CEXs (Poland Retail MiCA / MiFID II filter)

| Venue                                    | Poland Retail derivatives eligibility (`2026-12-16`) · Account status                                                                                                                                                             | Spot & derivatives fees (Base Tier, bps)                                                                            | Collateral & data notes                                                                                                                                                                                                                                      | `C1` screening disposition for Poland Retail                                                                                                                                                |
| ---------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Bybit (`Bybit EU` vs `Bybit Global`)** | **`NO` on Bybit EU** (Austria FMA MiCA CASP is **spot-only**; perps & dated futures `I26` excluded for EEA retail). Legacy `Bybit Global`: non-MiFID offshore · Account: `unknown`                                                | Global UTA: Spot `10.0 / 10.0`; Perp & Dated `2.0 / 5.5` (+ `0–5` settlement on `I26`); **4-leg RT: `24.0 / 31.0`** | Global UTA `BTC`/`ETH` collateral value ratio `0.98`/`0.95`, zero interest on idle margin (`r_b = 0`). Archive `[2024-10-01, 2026-09-29)` already at `seen` (`outcomes`/`features`) in [registry rows 28–31](seen-windows-registry.md#bybit-public-history). | **Historical `r4` diagnostic reference only; blocked as a compliant new Poland Retail execution venue** unless a compliant MiFID entity opens or owner confirms an eligible account status. |
| **Deribit**                              | **`NO` for Poland Retail** (no EU MiFID II retail venue authorization; EEA retail blocked/offboarded; Elective Pro / institutional only) · Account: `unknown`                                                                     | Linear `USDC` Perps/Dated & Inverse `BTC`/`ETH`: typically `0.0 / 5.0` bps (perp/futures)                           | Industry-reference liquidity and full multi-year archive for **`I26` dated futures** and cross-collateral margin.                                                                                                                                            | **Excluded for Poland Retail** under the owner's Retail filter (`A3`). Re-admissible only if owner elects and qualifies for Professional classification.                                    |
| **Binance**                              | **`NO` (Spot & Futures unavailable)** — EEA retail futures restricted `2025-05`; missed `2026-07-01` EU MiCA CASP deadline, leading to EEA/Polish account wind-downs · Account: `unknown`                                         | Global base `10.0 / 10.0` spot, `2.0 / 5.0` perp (inaccessible to Poland Retail)                                    | Cannot serve even as a compliant EEA spot leg post-July 2026 wind-down.                                                                                                                                                                                      | **Excluded (`STOP` on regulatory access).**                                                                                                                                                 |
| **Bitget / Gate.io / KuCoin / MEXC**     | **`NO` for Poland Retail derivatives** — offshore perpetual books lack EU MiFID II retail passporting (`Gate` Malta MiCA covers spot only; offshore derivatives geo-blocked/restricted under ESMA/KNF rules) · Account: `unknown` | Global spot `10.0` bps (MEXC lower promos), perps `0–2 / 2–6` bps                                                   | Higher counterparty/regulatory freeze risk for EEA residents + unavailable legal retail derivatives access.                                                                                                                                                  | **Excluded (`STOP` on Poland Retail MiFID compliance).**                                                                                                                                    |

### 2.3 Group C — Non-custodial Perpetual DEXs (self-custody, `USDC` settlement)

| Venue (Chain / Architecture)                   | Poland Retail access & Terms · Wallet status                                                                               | API & Archive coverage `< 2026-09-29` (`>= 90d` rule)                                                                                                                                                                                                                                                                                                                | Spot & Perp products · Funding grid                                                               |                                             Spot fee M / T (bps) |                          Perp fee M / T (bps) | Collateral structure at **USD 5,000** & smart-contract / venue risks                                                                                                                                                                                                                                                                                                   | `C1` screening disposition                                                                                                             |
| ---------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------: | --------------------------------------------: | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| **Hyperliquid** (Hyperliquid L1 / `HyperCore`) | **Accessible non-custodially** (no centralized KYC; EEA not in OFAC/US blocklist; no MiFID protection) · Wallet: `unknown` | **CONFIRMED (`>> 90d`).** `POST /info` `fundingHistory` paginates (`500` rows/page from arbitrary `startTime`); `candleSnapshot` returns `5,000` bars (`5,000 × 4h = 833 d`, back to Sep 2024). Note: `2024-09-30..2025-09-30` is `outcomes`-exposed in [registry row 60](seen-windows-registry.md#other-venues-public-history); `2025-10-01..2026-09-28` is unseen. | `HyperCore` Spot (`UBTC/USDC`, `UETH/USDC`) + Linear `USDC` Perps (`BTC`, `ETH`, **1 h** funding) |                                                    `4.0` / `7.0` |                                 `1.5` / `4.5` | **CRITICAL USD 5,000 LIMITATION:** Hyperliquid **Portfolio Margin** (unifying Spot `UBTC`/`UETH` and Perp margin) requires **`> USD 10,000` account value or `> USD 5M` 14d weighted volume**. At **USD 5,000**, Spot and Perp wallets are **strictly separate** (no cross-collateral), plus `UBTC`/`UETH` adds Unit/Arbitrum bridge risk. Deepest DEX perp liquidity. | **Disqualified as a unified-collateral single-venue setup at USD 5,000; #1 DEX candidate for the short-perp leg** in a two-venue pair. |
| **Lighter** (Ethereum ZK-Rollup)               | Non-custodial ZK-rollup · Wallet: `unknown`                                                                                | Public REST/WS ticks & hourly funding; **Multi-Asset Margin launched late 2026** (post-`2026-09-29` cutoff), so full historical parity under unified ETH margin is unavailable in `[T0, 2026-09-29)`.                                                                                                                                                                | Spot `ETH` + Linear `USDC` Perps (**1 h** funding)                                                | `0.0` / `0.0` _(Std, ~300ms speed bump)_; `0.4` / `2.8` _(Prem)_ | `0.0` / `0.0` _(Std)_; `0.4` / `2.8` _(Prem)_ | Multi-Asset Margin accepts `ETH` with LTV haircut and global/user supply caps; `BTC` spot leg narrower. Newer ZK-sequencer & smart-contract risk; 300ms speed bump exposes taker/hedging legs to adverse selection.                                                                                                                                                    | **Secondary DEX reserve** (insufficient pre-`2026-09-29` unified-margin history; keep behind Hyperliquid as short-perp leg).           |
| **Paradex** (Starknet Appchain)                | Non-custodial Starknet L2 · Wallet: `unknown`                                                                              | Public REST/WS historical funding & trades (`>= 90d` before `2026-09-29` for BTC/ETH perps). Registry: unseen.                                                                                                                                                                                                                                                       | Linear `USDC` Perps (**1 h** funding); no native BTC/ETH spot market                              |                                                              N/A |   `0.0` / `3.5–4.5` _(API; UI retail promos)_ | **`USDC`-only collateral** (cannot hold spot BTC/ETH as margin). Lower liquidity depth than Hyperliquid; Starknet bridge/contract risk.                                                                                                                                                                                                                                | **Reserve short-perp leg only** (dominated on depth by Hyperliquid unless `0 bps` maker execution is proven viable).                   |
| **dYdX v4** (dYdX Chain, Cosmos SDK)           | Open chain/Indexer, **but** official web frontends apply strict geo/derivatives IP filters · Wallet: `unknown`             | **CONFIRMED (`>> 90d`).** Open-source Indexer REST/WS covers full block/hourly funding and candles. Registry: unseen.                                                                                                                                                                                                                                                | Linear `USDC` Perps (**1 h / per-block** funding); no native BTC/ETH spot                         |                                                              N/A |                                 `1.0` / `5.0` | **`USDC`-only collateral** (no spot cross-margin) + Cosmos/`Noble USDC` bridging friction and frontend geo-restrictions.                                                                                                                                                                                                                                               | **Reserve only** (dominated by Hyperliquid on liquidity, bridging simplicity and taker fee).                                           |
| **Drift / Velocity** (Solana)                  | **`SHUTDOWN / REDUCE-ONLY`**                                                                                               | N/A — platform terminating                                                                                                                                                                                                                                                                                                                                           | N/A                                                                                               |                                                              N/A |                                           N/A | Announced orderly wind-down on **`2026-12-14`** (following April 2026 exploit aftermath); entered **reduce-only mode `2026-12-16 14:00 UTC`**, full shutdown `2026-12-31`.                                                                                                                                                                                             | **HARD STOP / EXCLUDED.**                                                                                                              |

---

## 3. Structural comparison of two-venue and cross-transfer constructions (`r5`)

Per the `r5` mandate, two-venue setups must explicitly account for **(a) non-nettable
collateral across venues**, **(b) transfer/bridge costs and settlement latency**, and
**(c) single-leg liquidation risk**. (Numerical `C2` break-even rates for these setups are
deferred until `r5` review completes.)

| Construction ID & Legs                                                                                                                                                                                                   |                Combined 4-leg trading fees: Maker / Taker (bps) | Collateral netting & structural capital efficiency at USD 5,000                                                                                                                                                                                                                                                                                         | Transfer / bridge path, direct costs & latency                                                                                                                                                                                                                                        | Single-leg liquidation & operational failure modes                                                                                                                                                                                                                                                                                                                                                                                          |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------: | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **TV-1: EEA MiCA Spot CEX + Perp DEX Short** _(e.g. `OKX Europe Spot` + `Hyperliquid Short Perp`, or self-custody Spot + `Hyperliquid Short Perp`)_                                                                      | **`19.0` / `29.0`** _(OKX Spot `8/10` + HL Perp `1.5/4.5`, ×2)_ | **NO COLLATERAL NETTING (`Split Capital`).** USD 5,000 must split into `N` (spot BTC/ETH on CEX/wallet) and `5,000 - N` (`USDC` perp margin + buffer on Hyperliquid). Even at `N = USD 2,500` (`50%` notional deployment vs `~80–90%` on a unified MiFID CEX), a `+95%` BTC/ETH rally wipes out the `USD 2,500` short buffer unless rebalanced in time. | Fiat `EUR` SEPA → CEX → `USDC` withdrawal to Arbitrum → Hyperliquid L1 bridge deposit (`~USD 1–3` fixed network/withdrawal fees + L2 gas; `2–15 min` normal latency, longer if CEX queues withdrawals during volatility).                                                             | **HIGH single-leg liquidation risk:** during a sharp upward squeeze, the Hyperliquid short loses `USDC` equity immediately while the offsetting gain sits in spot `BTC`/`ETH` on the CEX. Rebalancing requires selling spot, withdrawing `USDC` (subject to CEX security holds/rate limits), bridging and depositing before maintenance margin is breached, or pre-shrinking `N` (severe capital drag). Smart-contract risk on the DEX leg. |
| **TV-2: Low-Fee EEA Spot Purchase → On-Chain Deposit into Unified EEA MiFID Multi-Collateral Wallet** _(e.g. buy Spot on `OKX Europe` `8/10 bps` → withdraw `BTC`/`ETH` to `Kraken Multi-Collateral Futures` `2/5 bps`)_ |            **`20.0` / `30.0`** + `2 ×` on-chain withdrawal fees | **UNIFIED COLLATERAL DURING HOLD (`99%` BTC/ETH weight on Kraken),** because once transferred, the `BTC`/`ETH` sits directly inside Kraken's Multi-Collateral Futures engine backing the `1x` short! Eliminates Kraken's `25/40 bps` Tier-1 spot fee while preserving unified margin during the hold.                                                   | `2` on-chain `BTC` or `ETH` withdrawals per full cycle (entry funding + final exit sale), plus a small `USDC`/`EUR` cash buffer on Kraken to avoid Kraken's `20 bps` auto-conversion fee. Exposed to unhedged price drift during the `10–60 min` transfer window unless pre-margined. | **Unhedged transfer-window risk** at entry/exit (mitigated if a small `USDC`/`EUR` buffer opens/closes the short in tranches, at the cost of idle buffer). Two EEA KYC accounts required; EU Travel Rule (`TFR`) verification applies to CEX-to-CEX crypto transfers in Poland/EEA, which can delay automated transfers.                                                                                                                    |
| **TV-3: Cross-Venue Perp-vs-Perp** _(e.g. `Long Perp on Venue A` + `Short Perp on Venue B`, where net funding `f_B - f_A > 0`)_                                                                                          | **`7.0` / `19.0`** _(e.g. OKX/Kraken `2/5` + HL `1.5/4.5`, ×2)_ | **NO COLLATERAL NETTING, TWO LIQUIDATION ENGINES.** Does not tie up `100%` cash in spot, so notional `N` can reach `USD 2,500–3,500` (`1.0–1.4x` per leg with `~70–100%` move buffers), **but** both legs can be liquidated independently on violent whipsaws.                                                                                          | `USDC` split across Venue A (MiFID CEX) and Venue B (Hyperliquid); urgent cross-venue margin top-ups face CEX withdrawal holds + Arbitrum bridge latency.                                                                                                                             | **DOUBLE liquidation & basis-divergence risk:** flash wicks or venue-specific mark-price dislocations can liquidate one leg without filling/profiting equally on the other; mismatched funding clocks (`8 h` OKX/Bitstamp vs `1 h` Kraken/Hyperliquid) create timing basis risk; net edge is only the **difference** `f_short - f_long` rather than full positive carry.                                                                    |

---

## 4. Required annualized yield across capital scales (`USD 5k / 25k / 100k`, formula & tariffs only)

To separate structures that fail universally from structures that are penalized solely by
small-account fee tiers, fixed transfer fees or Portfolio Margin minimums at **USD 5,000**,
this section evaluates the **required annualized gross funding rate (or entry basis)
$f_{\text{req}}(C, D)$** at $C \in \{\text{USD } 5{,}000,\ \text{USD } 25{,}000,\ \text{USD } 100{,}000\}$
using **zero market data** and the exact Stage 2C capital-hurdle equation from
[`stage-2c-paper-screens-v1.md`](stage-2c-paper-screens-v1.md):

$$f_{\text{req}}(C, D) = \frac{H - (1 - \alpha(C))\,r_b}{\alpha(C)} + c_{\text{RT}}(C)\cdot\frac{365}{D}, \qquad c_{\text{RT}}(C) = f_{\text{4-leg}}(C) + 2x(C) + \frac{F_{\text{fixed}}}{N(C)}$$

### 4.1 Fixed analytical assumptions (zero market values read)

- **Hurdle on all reserved capital:** $H = 5.00\%\text{/yr}$ (`USD 250 / 1,250 / 5,000` per
  year), unverified idle-buffer interest $r_b = 0\%$ across all rows (matching the
  no-interest baseline of [`stage-2c-measure-v1.md`](stage-2c-measure-v1.md)).
- **Hedged notional share $\alpha(C) = N / C$ (`Favorable / Conservative` corners):**
  - _Unified Multi-Collateral (`0.98–0.99` BTC/ETH weight):_ **`0.88 / 0.75`** (`OKX Europe`,
    `Kraken Multi-Collateral`, `Bybit Global UTA`, and **`Hyperliquid` at `USD 25k / 100k`
    where `> USD 10,000` unlocks Portfolio Margin**; `TV-2` uses `0.85 / 0.72` at `USD 5k`
    and `0.88 / 0.75` at `USD 25k+` to hold a dedicated USD fee buffer on Kraken).
  - _Unified Multi-Collateral (`0.95` or dynamic weight):_ **`0.85 / 0.72`** (`Bitstamp`,
    `Coinbase Advanced`).
  - _Non-Nettable Split Collateral (`Spot` outside `Perp` margin):_ **`0.60 / 0.50`**
    (survives a `+67% / +100%` rally before manual cross-wallet rescue: **`Hyperliquid` at
    `USD 5k`** below its `USD 10k` Portfolio Margin floor, and **`TV-1` at all scales**).
  - _Cross-Venue `Perp-vs-Perp` (`TV-3`):_ **`0.80 / 0.50`** (`50/50` `USDC` split across two
    independent liquidation engines; note `TV-3` requires a **net funding differential**
    $f_{\text{short}} - f_{\text{long}}$, not a single venue's gross rate).
- **Scale-dependent official fee & threshold transitions (for $D = 90\text{d}$, 30-day
  rolling volume resets to zero before exit, so **point-in-time asset/AoP tiers** govern
  cold entry and exit):**
  - **Hyperliquid:** Tier 0 fees (`4.0/7.0` spot, `1.5/4.5` perp = `11.0/23.0 bps` 4-leg) at
    all three scales (`14d` weighted volume `< USD 5M`), **but crossing `> USD 10,000`
    account value unlocks Portfolio Margin** (`\alpha` jumps from `0.60/0.50` at `USD 5k` to
    `0.88/0.75` at `USD 25k` and `USD 100k`, plus borrowable idle USDC earns protocol lend
    yield $r_b > 0$, conservatively omitted here).
  - **OKX Europe:** Regular Tier (`8.0/10.0` spot, `2.0/5.0` `X-Perps` = `20.0/30.0 bps`) at
    `USD 5k` and `USD 25k`; **at `USD 100k`, `>= USD 100,000` asset balance grants immediate
    `VIP 1` from Trade #1** (`6.75/8.0` spot, `1.6/4.5` futures = `16.7/25.0 bps`).
  - **Kraken Pro:** Immediate **Assets on Platform (`AoP`)** qualification cuts Spot fees
    from **`40/80 bps`** (`$0–2.5k`) / **`30/60 bps`** (`$2.5k–10k`) at `USD 5k` (`35.7 bps`
    sliced maker / `80.0 bps` single-clip taker) to **Tier 3 `22/38 bps`** at `USD 25k`
    (`AoP >= USD 20k`) and **Tier 5 `15/30 bps`** at `USD 100k` (`AoP >= USD 100k`), while
    Futures stay `2.0/5.0 bps`. _(Under Kraken's legacy `25/40 bps` regional spot bracket,
    the `USD 5k` `90d` row improves from `8.98% / 14.37%` to `8.12% / 11.13%`.)_
  - **Bitstamp & Coinbase Advanced:** Entry spot tiers (`30/40` and `25/50 bps` at `USD 5k`)
    step down across `$10k–$50k` (`~20/30` and `25/40 bps` at `USD 25k`) and `$100k+` /
    `USDC`-balance tiers (`~12/22` and `10/20 bps` at `USD 100k`).
- **Non-fee slippage/spread ($2x$, both legs round-trip) & fixed network fees
  ($F_{\text{fixed}}$ per cycle):** $2x = 6.0 / 20.0\text{ bps}$ (`Fav / Cons`, matching
  [`stage-2c-paper-screens-v1.md`](stage-2c-paper-screens-v1.md) `x = 3 / 10 bps` per leg)
  at `USD 5k` and `USD 25k`; at `USD 100k`, sliced limit execution keeps $2x_{\text{fav}} =
  6.0\text{ bps}$ while conservative single-clip taker adds depth buffer ($2x_{\text{cons}} =
  24.0\text{ bps}$ on deep books OKX/Kraken/Hyperliquid/Bybit; `30.0 bps` on thinner EU
  books Bitstamp/Coinbase). Fixed bridge/withdrawal fees per cycle: `USD 0` single-venue
  CEX; `USD 2 / 5` on Hyperliquid Arbitrum onboarding; `USD 3 / 6` on `TV-1` & `TV-3`;
  `USD 6 / 16` on `TV-2` (two L1 BTC/ETH transfers).

### 4.2 Summary matrix: required annualized gross funding / entry basis (`Favorable Maker / Conservative Taker`, % per year)

| Venue / Construction (Poland Retail status)                                             | Total all-in RT cost $c_{\text{RT}}$ (`$5k` → `$25k` → `$100k`, Fav / Cons bps) | `D = 90d` hold: **`USD 5,000`** (Fav / Cons %/yr) | `D = 90d` hold: **`USD 25,000`** (Fav / Cons %/yr) | `D = 90d` hold: **`USD 100,000`** (Fav / Cons %/yr) | `D = 30d` hold: **`$5k` → `$25k` → `$100k`** (Fav / Cons %/yr) | Scaling regime diagnosis (`$5k` vs `$25k / $100k`)                                                                                                                                                           |
| --------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------: | ------------------------------------------------: | -------------------------------------------------: | --------------------------------------------------: | -------------------------------------------------------------: | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| **OKX Europe** · Unified Spot + `X-Perps` _(Poland Retail: **YES**)_                    |                                         `26.0/50.0` → `26.0/50.0` → `22.7/49.0` |                               **`6.74% / 8.69%`** |                                **`6.74% / 8.69%`** |                                 **`6.60% / 8.65%`** |                  `8.85/12.75%` → `8.85/12.75%` → `8.44/12.63%` | **Best at `USD 5k`** among legal EEA venues (flat low fees from dollar one; modest `VIP 1` gain at `$100k`), **gated on resolving `X-Perps` bulk archive**.                                                  |
| **Hyperliquid Single-Venue** · `HyperCore` Spot + Perp _(Non-custodial DEX)_            |                                         `23.7/63.0` → `17.9/45.7` → `17.2/47.7` |                 `9.29% / 12.55%` _(No PM: split)_ |               **`6.41% / 8.52%`** _(PM unlocked!)_ |                **`6.38% / 8.60%`** _(PM unlocked!)_ |         `11.21/17.66%` → **`7.86/12.22%`** → **`7.78/12.47%`** | **BIGGEST SCALING FLIP:** penalized at `$5k` (`<= $10k` no Portfolio Margin → split collateral), becomes **#1 lowest-hurdle setup at `$25k+`** once PM unifies Spot & Perp (+ idle USDC lend yield).         |
| **TV-2: `OKX Spot → Kraken Multi-Collateral Perp`** _(2 EEA CEXs, unified hold)_        |                                         `40.1/94.4` → `28.7/58.5` → `24.2/52.1` |                                  `7.51% / 10.77%` |                                **`6.85% / 9.04%`** |                                 **`6.66% / 8.78%`** |                 `10.76/18.44%` → `9.18/13.79%` → `8.62/13.01%` | **STRONG SCALING UNLOCK:** fixed L1 withdrawal drag (`14–44 bps` at `$5k`) vanishes to `<2 bps` at `$100k`, giving **OKX-level economics inside Kraken's `99%`-LTV MiFID MTF wallet & confirmed archive**.   |
| **Kraken Pro Native** · Multi-Collateral Spot + Perp / `I26` _(Poland Retail: **YES**)_ |                                       `81.4/190.0` → `54.0/106.0` → `40.0/94.0` |                                  `8.98% / 14.37%` |                                   `7.87% / 10.97%` |                                **`7.30% / 10.48%`** |               `15.58/29.78%` → `12.25/19.56%` → `10.55/18.10%` | **Unviable for short/taker turns at `$5k`** (`30d` needs `15.6–29.8%`!), **but `AoP >= $20k / $100k` cuts spot fees by >60%**, making `90d+` Maker (`7.30%`) competitive with zero cross-exchange transfers. |
| **Bitstamp** · Unified Spot + Perp _(Poland Retail: **YES**)_                           |                                        `65.0/105.0` → `45.0/87.0` → `29.0/77.0` |                                  `8.52% / 11.20%` |                                   `7.71% / 10.47%` |                                    `7.06% / 10.07%` |                `13.79/19.72%` → `11.36/17.53%` → `9.41/16.31%` | Ultra-cheap perp (`-0.5/1.5 bps`) starts paying off only at `$100k` maker (`7.06%` on `90d`), still trails OKX/HL/TV-2 on conservative taker + book depth.                                                   |
| **Coinbase Advanced EEA** · Multi-Asset Spot + Perp _(Poland Retail: **YES**)_          |                                       `56.0/128.0` → `56.0/110.0` → `26.0/76.0` |                                  `8.15% / 12.14%` |                                   `8.15% / 11.41%` |                                    `6.94% / 10.03%` |                `12.70/22.52%` → `12.70/20.33%` → `9.05/16.19%` | Heavily taxed at `$5k–$25k` by retail spot schedule; only `USDC`/volume `$100k+` Maker (`6.94%`) becomes competitive.                                                                                        |
| **TV-1: `OKX Spot + Hyperliquid Perp`** _(Split collateral across CEX + DEX)_           |                                         `35.0/73.0` → `27.0/53.8` → `23.0/50.2` |                                  `9.75% / 12.96%` |                                   `9.43% / 12.18%` |                                    `9.27% / 12.04%` |               `12.59/18.88%` → `11.62/16.55%` → `11.13/16.11%` | **DOES NOT SCALE (`Split-Capital Ceiling`):** non-nettable collateral locks $H/\alpha$ at `8.33% / 10.00%` even at `$100k`. Strictly dominated at `$25k+` by single-venue Hyperliquid PM (`6.41/8.52%`).     |
| **TV-3: `Perp-vs-Perp` (`OKX/Kraken Long + HL Short`)** _(Requires spread $f_S - f_L$)_ |                                         `20.5/63.0` → `14.5/43.8` → `12.6/43.2` |                      `7.08% / 12.55%` _(spread!)_ |                       `6.84% / 11.78%` _(spread!)_ |                        `6.76% / 11.75%` _(spread!)_ |                  `8.74/17.66%` → `8.01/15.33%` → `7.78/15.26%` | Low fee drag, **but** requires a persistent `7–12%/yr` **cross-venue funding spread** $f_S - f_L$ while exposing both legs to independent liquidation engines.                                               |
| _Reference (`r4`):_ **Bybit Global UTA** _(**`NO`** on `Bybit EU` Poland Retail)_       |                                         `30.0/51.0` → `30.0/51.0` → `23.1/49.0` |                                 _`6.90% / 8.73%`_ |                                  _`6.90% / 8.73%`_ |                                   _`6.62% / 8.65%`_ |                _`9.33/12.87%` → `9.33/12.87%` → `8.49/12.63%`_ | Shown solely as the Stage 2C arithmetic benchmark (`10.95%/yr` zero-premium funding convention); `OKX Europe` (`$5k+`) and `Hyperliquid PM` (`$25k+`) match or beat its fee/collateral curve.                |

### 4.3 Dollar excess return scaling above the `5.0%` hurdle

Each `+1.0%` of realized annualized funding/basis above $f_{\text{req}}(C, D)$ generates
$\Delta\text{USD/yr} = 0.01 \cdot \alpha(C) \cdot C$ of net excess profit above the `5%`
idle hurdle (`USD 250` / `USD 1,250` / `USD 5,000`):

- At **`USD 5,000`**: **`USD 37.50 – 44.00 / yr`** per `+1%` excess yield on unified margin
  (`USD 25 – 30 / yr` on split margin) — process-validation scale only.
- At **`USD 25,000`**: **`USD 187.50 – 220.00 / yr`** per `+1%` excess yield, **plus**
  unlocking Hyperliquid Portfolio Margin saves `~2.9%–4.0%/yr` (`~USD 550 – 880 / yr`) in
  structural capital drag compared to the `USD 5k` split-wallet setup.
- At **`USD 100,000`**: **`USD 750.00 – 880.00 / yr`** per `+1%` excess yield, while
  Kraken `AoP >= $100k` / `TV-2` / `OKX VIP 1` cut `90d` break-even thresholds by
  `0.15%–3.90%/yr` (`~USD 130 – 3,000 / yr` in structural cost reduction vs `USD 5k` tiers).

---

## 5. `C1` audit of `C5` historical data availability (`< 2026-09-29 00:00 UTC`)

Every candidate `C5` branch must satisfy: (i) right boundary strictly `< 2026-09-29 00:00 UTC`
(preserving the `[2026-09-29, 2026-12-15)` BTC/ETH reserve), (ii) at least **90 consecutive
full UTC days** of shared **native** series (both legs + funding, no cross-venue or global-swap
proxy), (iii) explicit check against the [seen-windows registry](seen-windows-registry.md) and
the [24 closed HYP-012 v2 intervals](source-lead-forward-cohort-v2-administrative-stop.md#closed-data-windows).

| Candidate branch                                                    | Required native series for `A1` (`BTC`, `ETH`)                                                                                                            | Documented launch (`T0` bound) & API / archive retention as of `2026-12-16`                                                                                                                                                                                                                                                                                                                          | Meets `>= 90` consecutive native UTC days before `2026-09-29`?                                                                                                                | Prior exposure in `seen-windows-registry.md`                                                                                                                        | Pre-`C4`/`C5` metadata gap to resolve                                                                                                                                                        |
| ------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **1. OKX Europe · `A1`** (`r4` baseline)                            | OKX Spot (`BTC/USDC` or `EUR`, `ETH/...`), `X-Perps` (`FUTURES` 60-month `*-XPERP-*`), settled funding                                                    | Public launch announced **`2026-04-15`**. Standard REST `GET /api/v5/public/funding-rate-history` documents **up to 3 months** retention (`~2026-09-17..2026-12-16`, leaving **`< 15` days** inside `< 2026-09-29`!). Bulk portal `okx.com/historical-data` archives `FUTURES`/`SWAP` funding & candles, but documentation alone does **not** confirm `*-XPERP-*` inclusion back to `<= 2026-07-01`. | **`UNCONFIRMED` (REST alone fails; depends on bulk archive).** If bulk archive lacks `*-XPERP-*` from `<= 2026-07-01`, branch is mandatory `INSUFFICIENT_DATA` without fetch. | None recorded (`unseen`).                                                                                                                                           | Confirm exact `X-Perps` `instId` presence and date span in `okx.com/historical-data` manifest (metadata only, zero values read) + owner account check.                                       |
| **2. Kraken Pro / Derivatives · `A1` (and `I26`)** (`r5`)           | Kraken Spot (`XBT/USDC` or `USD`/`EUR`, `ETH/...`), Multi-Collateral Linear Perps (`PF_XBTUSD`, `PF_ETHUSD`), hourly settled funding                      | Multi-Collateral Linear Perps active throughout `2023–2026`. `GET /derivatives/api/v3/historical-funding-rates` and downloadable Spot `OHLCVT` CSVs provide full multi-year native history since contract inception.                                                                                                                                                                                 | **`CONFIRMED` (`>> 90` days; full `[2024-10-01, 2026-09-29)` available).** Also has native fixed-maturity futures if `I26` is separately authorized.                          | None recorded (`unseen`).                                                                                                                                           | None on archive depth; only `r5` review approval + owner account check (`unknown`) and Tier-1 spot-fee drag evaluation in `C2`.                                                              |
| **3. Bitstamp · `A1`** (`r5`)                                       | Bitstamp Spot (`BTC/USDC` or `EUR`, `ETH/...`), Bitstamp Perps, 8 h funding                                                                               | EEA MiFID rollout **`2026-04`** (perp engine feeds indexed from `2025-10-07`). HTTP API exposes funding history, but exact unauthenticated lookback window >6 months and `ETH` collateral haircut are not fully specified on static public pages.                                                                                                                                                    | **`UNCONFIRMED` without metadata check** (launch date allows `~150+` days before `2026-09-29`, subject to REST retention depth).                                              | None recorded (`unseen`).                                                                                                                                           | Verify `ETH` haircut in `/api/v2/collateral_currencies/` docs and funding-history lookback cap (only if selected over Kraken/OKX).                                                           |
| **4. Coinbase Advanced EEA · `A1`** (`r5`)                          | Coinbase Spot + EEA MiFID `BTC-PERP`, `ETH-PERP` (`USDC`), 1 h funding                                                                                    | `public/get_funding_rate_history` documents full hourly history on the derivatives gateway, **but** documentation must confirm whether EEA MiFID retail trades the identical native orderbook/contract as Coinbase International or a separate EU instrument.                                                                                                                                        | **`CONDITIONAL`** on confirming native EEA instrument identity and launch date `<= 2026-07-01` (no global-contract proxy allowed).                                            | None recorded (`unseen`).                                                                                                                                           | High Tier-1 spot fees (`25/50+ bps`) make Coinbase dominated by Kraken/OKX on fee sheet before resolving contract-identity metadata.                                                         |
| **5. Two-Venue `OKX Europe Spot + Hyperliquid Perp` · `A1`** (`r5`) | OKX Spot `4h` candles + Hyperliquid `BTC`/`ETH` Perp `4h` candles (`candleSnapshot`, 5,000 bars = 833 d) & `fundingHistory` (`500`/page from `startTime`) | Both Spot on OKX and Perps on Hyperliquid operated continuously across `2024–2026`. Paginated `fundingHistory` and 5,000 `4h` bars cover `[2024-10-01, 2026-09-29)`.                                                                                                                                                                                                                                 | **`CONFIRMED` (`>> 90` days; full `[2024-10-01, 2026-09-29)` available).**                                                                                                    | Hyperliquid `2024-09-30..2025-09-30` is `outcomes`-seen ([row 60](seen-windows-registry.md#other-venues-public-history)); `2025-10-01..2026-09-28` is unseen on HL. | Suffers non-nettable split-collateral drag at USD 5,000 (`< USD 10,000` HL Portfolio Margin floor); evaluate in `C2` after `r5` review.                                                      |
| **6. Bybit Global · `A1`** (`r4` reference)                         | Bybit Spot + `BTCUSDT`/`ETHUSDT` Linear Perps `4h` + 8 h funding                                                                                          | `[2024-10-01, 2026-09-29)` already in local/public `seen` scope.                                                                                                                                                                                                                                                                                                                                     | **`CONFIRMED` (`728` days, `seen` level).**                                                                                                                                   | **`outcomes` / `features` seen** ([rows 28–31](seen-windows-registry.md#bybit-public-history)).                                                                     | **Blocked for compliant Poland Retail execution** (`Bybit EU` is spot-only under MiCA). Usable only if owner confirms an eligible account or purely as a historical benchmark if authorized. |

---

## 6. `C1` synthesis: funnel filtering and exact handoff to `C2`

### 6.1 Immediate `C1` eliminations (documented grounds, zero market reads)

1. **`Drift / Velocity` (Solana):** Hard operational `STOP` — formal shutdown announced
   `2026-12-14`, entered reduce-only mode `2026-12-16 14:00 UTC`, offline `2026-12-31`.
2. **`Binance`:** Hard regulatory `STOP` for Poland Retail — EEA retail futures closed
   `2025-05` and EU MiCA CASP transitional deadline missed `2026-07-01` (EEA/Polish account
   wind-downs).
3. **`Deribit`, `Bitget`, `Gate.io`, `KuCoin`, `MEXC`:** Hard regulatory `STOP` under the
   Poland Retail (`MiFID II`) filter — none holds an EU-passported retail crypto-derivatives
   venue authorization accessible to a Polish retail client.
4. **`Bybit EU` (as an execution venue for derivatives):** `Bybit EU` (Austria FMA MiCA) is
   **spot-only** for EEA/Polish retail users (no perpetuals, no dated futures `I26`).
   `Bybit Global` remains in the table solely as the `r4` reference baseline unless the
   owner confirms an eligible account status.
5. **`Hyperliquid` as a single-venue Spot + Perp setup at the current `USD 5,000` cap
   (retained as the #1 `USD 25k+` scaling benchmark and DEX short leg):** Portfolio Margin
   requires **`> USD 10,000` account value** (or `> USD 5M` 14-day weighted volume). At
   **USD 5,000** `HyperCore` Spot and Perp cannot cross-collateralize (`9.29% / 12.55%`
   `90d` hurdle), whereas at **`USD 25,000+`** Portfolio Margin unlocks (`6.41% / 8.52%`,
   lowest in the matrix).
6. **`Crypto.com Exchange`, `Coinbase Advanced`, `dYdX v4`, `Paradex`, `Lighter`:** Held in
   documented reserve — on single-venue EEA MiFID CEXs, `Crypto.com` and `Coinbase` are
   dominated at `USD 5k–25k` (`50–128+ bps` RT) and even at `USD 100k` do not beat
   `OKX Europe` VIP 1 (`6.60% / 8.65%`) or `TV-2` Kraken (`6.66% / 8.78%`); on DEX short
   legs, `dYdX v4` and `Paradex` are `USDC`-only without beating Hyperliquid's liquidity,
   and `Lighter`'s Multi-Asset Margin launched too late in 2026 to cover a pre-`2026-09-29`
   `C5` window.

### 6.2 Shortlist advancing to `C2` (gated on `r5` review for new venues)

Once the **`r5` amendment** is reviewed and approved, `C2` reduces to a clear decision
across the active **`USD 5,000`** baseline and the **`USD 25k / 100k`** scaling path
(selecting **at most one winner** for `C4`/`C5`, or recording `STOP`):

1. **`OKX Europe` (Single-Venue Unified Margin — `r4` baseline, #1 at `USD 5k` on tariffs):**
   Lowest required `90d` yield at `USD 5k` (`6.74% / 8.69%`; `6.60% / 8.65%` at `USD 100k`
   VIP 1), **but faces a severe `C5` archive blocker** because REST `funding-rate-history`
   retains only 3 months (`< 15` days before `2026-09-29` as of `2026-12-16`) unless bulk
   `okx.com/historical-data` includes `*-XPERP-*`.
2. **`Kraken Pro / Kraken Derivatives` — Native & `TV-2` (`OKX Spot → Kraken Multi-Collateral
Perp`, #1 Regulated EU Archive & Scaling Pair — `r5`):**
   Best confirmed native EEA MiFID archive (`>> 90` days, `clean` in registry, supports both
   `A1` hourly perps and `I26` dated futures) and **`0.99` BTC/ETH collateral weight**.
   While native `USD 5k` spot fees penalize short/taker turns (`8.98% / 14.37%` on `90d`),
   scaling to `USD 25k / 100k` unlocks `AoP` spot discounts (`7.30% / 10.48%` native) and
   `TV-2` (`6.85% / 9.04%` at `USD 25k`, `6.66% / 8.78%` at `USD 100k`).
3. **`Hyperliquid` — `TV-1` at `USD 5k` vs Single-Venue Portfolio Margin at `USD 25k+`
   (`r5` DEX benchmark):**
   Section 4.2 proves why **`TV-1` (`OKX Spot + HL Perp`) does not scale** (`9.27–9.75% /
12.04–12.96%` due to permanent split collateral), whereas **single-venue `Hyperliquid
Portfolio Margin`** flips from uncompetitive at `USD 5k` (`9.29% / 12.55%`) to **`6.41% /
8.52%`** once capital exceeds **`USD 10,000`** (`USD 25k / 100k`), with full native
   archive coverage.
4. **`Bitstamp` (Single-Venue Unified Margin MTF — `r5` secondary reserve):**
   Competitive only on long-horizon Maker turns at `USD 100k` (`7.06% / 10.07%` on `90d`);
   requires metadata verification of `ETH` haircut and REST funding retention depth if ever
   needed as a fallback.

### 6.3 Account & passive-benchmark (`A0`) facts marked `unknown` for owner confirmation

Before any winner can advance past `C2`/`C4`, the following owner-specific facts remain
`unknown` (no account login was performed):

- Actual Poland Retail onboarding / derivatives appropriateness status on **OKX Europe**,
  **Kraken Pro** and (if needed) **Bitstamp**, plus whether any legacy **Bybit** access
  exists;
- Whether the owner's accessible passive benchmark **`A0`** in Poland under MiCA (`USDC` /
  `EUR` regulated earn, money-market / T-bill yield, or on-chain `USDC` lending) currently
  yields below, at or above the program's `5.0%` annual reference hurdle on **USD 5,000**;
- Confirmation of `r5` review before computing `C2` break-even funding/basis curves on
  `Kraken Pro`, `Bitstamp` and `TV-1 (OKX Spot + Hyperliquid Perp)`.

---

## 7. Primary official sources (`verified_at: 2026-12-16`, no market values queried)

- **OKX Europe:** `okx.com/learn/okx-x-perps-mifid-regulated-crypto-futures-derivatives-europe`
  (15.04.2026 X-Perps launch, MiFID II, up to 10x retail leverage, multi-asset collateral);
  `okx.com/fees` (Regular Spot `0.08% / 0.10%`, Futures `0.02% / 0.05%`; VIP 1 at
  `>= USD 100,000` assets: Spot `0.0675% / 0.0800%`, Futures `0.0160% / 0.0450%`);
  `okx.com/trade-market/position-tiers` / discount-rate schedule (`0.98` Tier-1 BTC/ETH
  collateral discount);
  `my.okx.com/docs-v5/en/#public-data-rest-api-get-funding-rate-history` (`instType=FUTURES`
  support, up to 3-month retention); `okx.com/historical-data` (bulk archive catalog).
- **Kraken Pro / Kraken Derivatives:** `kraken.com/features/fee-schedule` (Spot Volume &
  Assets-on-Platform `AoP` tiers: `$0+` `0.40% / 0.80%`, `$2.5k+` `0.30% / 0.60%`,
  `$10k+` or `AoP >= $20k` `0.22% / 0.38%`, `$25k+` or `AoP >= $50k` `0.20% / 0.35%`,
  `$50k+` or `AoP >= $100k` `0.15% / 0.30%`, `$100k+` or `AoP >= $200k` `0.12% / 0.25%`;
  legacy regional `0.25% / 0.40%`; Futures `0.02% / 0.05%`);
  `support.kraken.com` Multi-Collateral Futures articles (EEA CySEC MiFID MTF entity,
  `<= 10x` retail leverage, haircuts: `EUR 0%`, `USD 0%`, `USDC 0.5%`, `BTC 1.0%`,
  `ETH 1.0%`; `0.2%` non-USD auto-conversion fee);
  `docs.kraken.com/api/docs/futures-api/trading/historical-funding-rates`
  (`GET /derivatives/api/v3/historical-funding-rates`) and downloadable Spot OHLCVT CSVs.
- **Coinbase Advanced (EEA):** `coinbase.com/international-exchange` & `help.coinbase.com`
  EEA MiFID retail derivatives documentation (Cyprus MiFID entity, Poland eligibility,
  `USDC` settlement, opt-in BTC/ETH multi-asset collateral, Advanced Trade fee tiers &
  `docs.cdp.coinbase.com` funding-rate history API).
- **Bitstamp (by Robinhood):** `bitstamp.net/fee-schedule` (Spot `0.30% / 0.40%`, Perpetuals
  `-0.005% / 0.015%`); `bitstamp.net` Slovenia ATVP MiFID MTF (`Bitstamp Financial Services
Ltd`) perpetuals documentation (April 2026 EEA rollout, `00/08/16 UTC` 8 h funding,
  unified margin haircuts `USD 0%`, `EUR 0.8%`, `BTC 5%`); `bitstamp.net/api/`
  (`/api/v2/collateral_currencies/` and funding history endpoints).
- **Crypto.com Exchange:** `crypto.com/exchange/document/fees-limits` (Level 1 Spot
  `0.25% / 0.50%`, Derivatives base fees, Malta MiCA + Cyprus MiFID licensing).
- **Bybit EU / Global:** `bybit.eu` Austria FMA MiCAR retail disclosures (spot-only in EEA;
  no retail perpetuals/derivatives); `bybit.com/en/help-center` global fee & UTA schedules
  referenced in [`stage-2c-paper-screens-v1.md`](stage-2c-paper-screens-v1.md).
- **Deribit, Binance, Bitget, Gate.io, KuCoin, MEXC:** `deribit.com/kb/fees` and EEA retail
  eligibility policies; `binance.com` EEA MiCA announcements (May 2025 EEA futures curbs and
  post-`2026-07-01` MiCA CASP transitional deadline restrictions); EEA MiCA/MiFID retail
  derivatives restrictions across offshore CEXs.
- **Hyperliquid:** `hyperliquid.gitbook.io/hyperliquid-docs/trading/fees` (Tier 0 Perps
  `0.015% / 0.045%`, Spot `0.040% / 0.070%`); `hyperliquid.gitbook.io/hyperliquid-docs/trading/portfolio-margin`
  (`> USD 10,000` account value or `> USD 5M` 14d weighted volume threshold);
  `hyperliquid.gitbook.io/hyperliquid-docs/for-developers/api/info-endpoint`
  (`fundingHistory` 500-row pagination from `startTime`; `candleSnapshot` 5,000-candle cap).
- **dYdX v4, Paradex, Lighter, Drift / Velocity:** `docs.dydx.exchange` (Tier 1
  `0.01% / 0.05%`, `USDC` margin, Indexer API); `docs.paradex.trade` (`0%` maker, `USDC`
  margin, hourly funding); `docs.lighter.xyz` (`0% / 0%` standard with speed bump,
  `0.004% / 0.028%` premium, late-2026 Multi-Asset Margin); `velocity.exchange` / Drift
  `2026-12-14` wind-down schedule (`2026-12-16 14:00 UTC` reduce-only, `2026-12-31` offline).
