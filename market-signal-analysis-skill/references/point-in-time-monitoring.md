# Point-in-time market evidence and crisis monitoring

Use this reference only for historical validation, financial-liquidity stress, crisis canaries, significant cross-market moves or recurring market monitoring. Do not run a full dashboard for one narrow question.

## Evidence ledger

Record series identifier / market / venue / instrument identifier and share class, canonical source URL, observed period, release time and timezone, retrieval time, vintage/revision, frequency, unit, adjustment method, current value and prior same-vintage comparable value. Distinguish late/missing/not scheduled/revised from unchanged. Reports must state which relevant feeds were checked. If current data are inaccessible, return the specific gap; do not convert an unobserved change into zero.

Historical price and macro research: freeze the information cut-off and use data known by that cut-off (publication lag, real-time data vintage, corporate-action/constituent history). Point-in-time release availability and chronological train/test separation are hard gates, not stylistic checks. If data availability is uncertain, do not report a backtested result as tradable or use later revisions in a historical signal.

## Crisis monitoring

| Family (include only relevant ones) | Examples / interpretation |
| --- | --- |
| Funding and reserves | Overnight funding versus policy-rate corridor; policy facility use; reserve balances, Treasury deposits, reverse repo. Different mechanisms and observation frequencies; measure all at compatible dates. |
| Credit/market functioning | Credit-spread change, market depth where verified, bid-ask/issuance disruptions, defaults; distinguish weak future fundamentals from current funding stress. |
| Volatility, safe assets and risk appetite | Volatility term structure, USD, rates, gold, equity breadth; cross-market divergence can reflect differing triggers; use in context (not standalone crisis declarations). |
| Vulnerabilities | Leverage, debt service, refinancing wall, concentration, stretched valuation. Slow-moving state; do not recompute low-frequency series daily with unchanged inputs. |

Use separate levels, rate of change, persistence and coverage. A composite stress index is one evidence family; do not also count its constituents as independent votes. Distinguish a localized price correction, a funding squeeze, a liquidity-market disruption, solvency stress and recovery; report a qualitative state or change only after corroborating mechanisms. An isolated level crossing is a signal to investigate, not proof of crisis. Thresholds should be predeclared, regime-aware, based on comparable historical vintage data, and sensitivity-tested, not adopted from anecdotes. For a possible recovery, look for persistence and corroboration from independent funding, credit and market-functioning indicators; report disconfirming evidence and what remains unobserved.

ETF-specific: preserve identity at economic fund/share-class level; changes in AUM combine net subscriptions and valuation. Use primary-market units and an explicit unit/NAV timing convention; if units are unavailable report only what AUM and price support. Never infer a buyer/seller identity or a redemption from a secondary-market volume spike alone.

## Incremental report

Use an idempotent event key: source+series/instrument ID+observation period+vintage (or canonical event identity+revision). Compare to prior successful observations; update only new/revised data and material interpretations. Maintain coverage and missing feeds by region/family. State next release/event to watch and concrete conditions that would revise the interpretation. Do not infer a low-frequency change when the publication has not occurred; a revised value is not a new period. Preserve original values and correction timestamps.

## Sources / rationale, checked 2026-12-09

- [FRED/ALFRED real-time periods](https://fred.stlouisfed.org/docs/api/fred/realtime_period.html): distinguishes information available at different dates. Use vintage rather than assuming today's final data were known earlier.
- [Federal Reserve H.4.1 releases](https://www.federalreserve.gov/releases/h41/current/): source for balance-sheet factors. Verify table column/units (weekly average and Wednesday levels differ), release date and category instead of blindly using a “net liquidity” formula.
- [OFR Financial Stress Index](https://www.financialresearch.gov/financial-stress-index/): stress components and regional contributions; inspect publication lag and corrections. It is a market-based stress indicator, not a calibrated crisis probability.
- Agent Skills evidence: [SkillsBench](https://arxiv.org/abs/2602.12670), [SWE-Skills-Bench](https://arxiv.org/abs/2603.15401), [Skill-induced failures](https://arxiv.org/abs/2608.11888), [Downstream utility](https://arxiv.org/abs/2610.08875). These motivate selective loading, bounded verification, and testing against no-Skill and prior versions; they do not establish market predictive performance for this repository.
