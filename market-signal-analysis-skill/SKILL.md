---
name: market-signal-analysis
description: Analyze stocks, ETFs, sectors, indices and macro-financial markets using verified price/fundamental data, fund flows, liquidity, valuations, causal mechanisms and competing scenarios. Use for ETF creation/redemption/crowding (A/H shares), trend-stage signals, sector rotation, Fed or liquidity stress and cross-asset monitoring, evidence-based market outlooks, event risk or requested behavior-mode comparisons. Do not activate for general news summaries, basic definitions or mechanical calculations without market inference.
---

# Market Signal Analysis

## Mission

Produce horizon-specific, causal, probability-aware market decision support. Explain what is observed, what is inferred, what could change the view, and which evidence matters most. Do not turn indicators, narratives, or policy motives into certainty.

## First Principles

1. **Gate on data quality.** Verify symbol, market, timestamp, frequency, range, adjustment status, missing fields, and source freshness. If essential data is missing or stale, narrow the claim or withhold numeric probabilities.
2. **Fix the horizon before selecting signals.** Intraday, short, medium, and long horizons use different data, actors, transmission speeds, and invalidation levels. Apply `us_equity` only after establishing U.S. equity coverage. If the market or cross-listed identity materially changes the result, resolve it from evidence or ask narrowly; never silently default to U.S. equity.
3. **Separate state, flow, and expectation.** Valuation and leverage are states; fund flows and earnings revisions are flows; policy promises and narratives are expectations. A vulnerable state is not a timing signal without a flow or catalyst.
4. **Build the causal chain before using correlation.** Identify driver -> transmission -> market variable -> price/earnings effect -> confirmation. Treat correlation, Fourier coherence, and historical analogies as supporting evidence unless a plausible mechanism exists.
5. **Prefer revealed action to unsupported language.** Compare dated words with costly, repeated, scalable, and hard-to-reverse actions within the actor's control. Preserve principal-agent, desk, subsidiary, mandate, and balance-sheet distinctions.
6. **Use independent evidence and base rates.** Group correlated indicators, cap duplicate weight, condition priors on market and regime, and shrink small samples. Label probabilities as calibrated empirical, model-implied, or subjective scenario weights. With insufficient calibration, use qualitative confidence; do not force probabilities or target levels.
7. **Model paths, not isolated targets.** Give a horizon, catalyst or transmission path, range, probability, and invalidation condition. A point target without a path and time window is low-value precision.
8. **Try to disprove the preferred view.** State the strongest opposing explanation and observable evidence that would change the conclusion. Do not average genuine contradictions into a false neutral.
9. **Use the minimum sufficient model.** Load one primary module and normally no more than two overlays. Add another module only when it can materially change the decision, probability, or risk boundary.
10. **Keep analysis non-guaranteed.** Distinguish market analysis from personalized financial advice and account for costs, slippage, liquidity, leverage, and gap risk when relevant.

## Workflow

Choose the narrowest execution path: **quick** for one bounded factual/signal question (data gate, one relevant module if needed, calculation or reasoning, answer with limitation); **deep** only for cross-market stress, disputed claims, complex quantitative decisions or requested comprehensive analysis. Preserve output requirements while skipping irrelevant steps and costly checks. Do not silently convert quick requests into recurring monitoring or trade execution.

1. Frame the target, market, asset type, decision horizon, and user's actual question.
2. Run the data gate. Record primary source, observation date/time and market session, release/availability date, retrieval time, revision/vintage, unit and adjustment status; note material omissions. Date-stamped historical inputs must be available at the decision time, not today's revised values.
3. Select the minimum primary module and overlays from the routing table.
4. Build an evidence ledger with four labels: verified observation, estimated value, inference, and scenario assumption.
5. Classify the regime if relevant and write the shortest causal transmission chain. Distinguish the signal from attribution, latent fragility from realized stress, and a single shock from broadening contagion. For point-in-time research, crisis canaries or incremental monitoring, read `references/point-in-time-monitoring.md`.
6. When the user asks what behavior fits the state or requests expected return after risk and exit mechanics, read `references/behavior-mode-selection.md`; select only after market-specific state classification.
7. Score only decision-relevant, sufficiently independent evidence. Use `references/statistical-weighting.md` only when quantitative probabilities/calibration are requested and data permit. Compare to a simple prior; avoid counting constituents and their composite as independent confirmations.
8. Compare the base case with at least one credible opposing case. Run actor deviation, regime-change, behavior-switch, and event-risk checks when applicable.
9. Deliver the conclusion first, then only the evidence, scenario/behavior detail and update/invalidation triggers that change the answer. Use `references/output-format.md` for structured or complex answers. If using monitoring history, deduplicate by series/event and observation period + revision; record a real coverage gap instead of marking unavailable data normal.

## Module Router

| Primary question | Read | Add only when material |
| --- | --- | --- |
| General OHLCV signal or probability view | `references/signal-taxonomy.md`, `references/statistical-weighting.md` | `references/market-profiles.md` |
| Market-stage behavior choice, return/risk tradeoff, prior net-return estimate, or exit-aware mode recommendation | `references/behavior-mode-selection.md` | market profile; relevant state module; statistical weighting |
| Trend stage/end, Granville, Vegas, breakout, reversal, stop level | `references/trend-stage-analysis.md` | signal taxonomy, statistical weighting |
| Sector/theme rotation, breadth, leadership, high-valuation bubble | `references/sector-bubble-analysis.md` | trend stage; actor/game; cycles |
| A-share broad or sector ETF, index support, crowding, ordinary-investor holdability | `references/a-share-macro-trading-model.md` | trend stage; sector bubble; actor/game |
| A-share broad-ETF group shares, policy support/withdrawal, ETF migration | `references/a-share-broad-etf-monitoring.md` | A-share macro; actor/game; statistical weighting |
| Single sector ETF share trend, crowding, redemption feedback, flow-price divergence | `references/a-share-sector-etf-crowding.md` | A-share macro; sector bubble; statistical weighting |
| Hong Kong ETF units, multi-counter identity, Southbound ETF Connect, market-maker inventory | `references/hong-kong-etf-flow-monitoring.md` | A-share/H-share macro; statistical weighting; actor/game |
| Individual stock fundamentals, valuation, announcement/news quality, hold/cut decision | `references/single-stock-fundamental-technical-analysis.md` | trend stage; event risk |
| Official macro, regulator, exchange, central-bank, or statistical data | `references/official-data-verification.md` | relevant macro or policy module |
| Policy-maker, institution, dealer, insider, or strategic interaction | `references/actor-optimal-path-analysis.md` | official-data verification; event risk |
| Economic, liquidity, inventory, capex, industry, or market cycles | `references/cycle-overlay-analysis.md` | Fourier; sector bubble |
| FFT/Fourier rhythm, denoising, dominant-cycle stability, frequency correlation | `references/fourier-cycle-analysis.md` | cycle overlay; trend stage |
| U.S. liquidity, Fed, Treasury issuance, rates, USD, gold, Nasdaq | `references/us-macro-liquidity-fed-policy.md` | macro stress derivatives; official data; event risk |
| Early crisis, marginal deterioration, acceleration, contagion | `references/macro-stress-derivative-analysis.md` | U.S. macro or relevant regional framework |
| Point-in-time backtest, changed data releases, crisis canaries, cross-market stress or recurring monitoring | `references/point-in-time-monitoring.md` | official data, macro stress derivatives; relevant regional framework |
| Expiry, delivery, FOMC/data release, QRA/auction, rebalance, month/quarter-end | `references/special-date-event-risk.md` | relevant primary module |
| Trainable Transformer/TFT market model | `references/deep-learning-extension.md` | `references/research-and-optimization-roadmap.md` for research design |

## Composition Rules

- Treat technicals as timing and path evidence, fundamentals as cash-flow and valuation evidence, liquidity as discount-rate and marginal-demand evidence, and actor analysis as a scenario prior. Do not substitute one family for another.
- For policy or actor questions, compare words versus actions and model direct and second-round strategic responses. Call an equilibrium stable only after a unilateral-deviation test and observable confirmation.
- For bubble regimes, separate "expensive but strengthening" from "expensive and weakening." Valuation can define fragility; breadth, flows, revisions, credit, and failed price structure usually determine timing.
- For cycles and Fourier analysis, use rolling, regime-aware evidence. When HP or BK filtering is used, disclose parameters and causal versus two-sided construction, treat symmetric endpoints as descriptive only, and do not count the filter and the FFT of its output as independent evidence. Long cycles and spectral peaks adjust priors or confidence; they do not independently cause price moves.
- For official data, decompose components, definitions, revisions, base effects, and independent proxies before raising confidence.
- For ETF-flow inference, aggregate peer ETFs by exposure, use share changes rather than AUM changes, separate secondary-market selling from primary-market redemption, and never identify a seller from shares alone.
- For behavior selection, classify the market state first, then compare modes with regime-matched return priors after costs, exit failures, and ruin paths. Filter by explicit risk constraints before ranking expected net log growth. If calibrated priors are absent, recommend qualitatively and withhold numeric expected return.
- When evidence families conflict, preserve the conflict, explain which horizon each governs, and widen ranges or lower confidence.

## Minimum Output Contract

Lead with the answer, data as-of, decision horizon, source and material limitations. For a narrow factual question, answer directly and stop. For a deep outlook, include relevant regime, shortest causal chain, strongest counterevidence, optional calibrated probabilities, material scenarios, and observable invalidation/update triggers. For monitoring, show only new/revised observations, whether each relevant feed/region is covered, and alert changes. For requested behavior comparisons, distinguish illustrative scenarios and costs from personalized transactions; when essential priors are absent, keep results qualitative. Match the user's language.

## Scripts

Use `scripts/analyze_ohlcv.py` for CSV OHLCV analysis when inputs are available and its schema fits; inspect actual schema/version before use. If unavailable or unsuitable, use a transparent reproducible minimal calculation and label any unexecuted script as a plan. Expected columns are `timestamp,open,high,low,close,volume`; case-insensitive aliases are accepted. Add `--calendar events.csv` when a known event calendar is available.

```powershell
python scripts/analyze_ohlcv.py --input prices.csv --market us_equity --horizon short
```

Use `scripts/analyze_etf_flows.py` for daily A/H-share ETF share/flow, crowding, unwind, and three-state Bayesian scenario analysis. Read the market-specific ETF reference for the input schema and interpretation limits.

```powershell
python scripts/analyze_etf_flows.py --input etf_daily.csv --scope broad --group csi300
```

Add `--market hk` for canonical fund-level Hong Kong data. Do not pass repeated multi-counter units as separate funds.

Use `scripts/recommend_behavior_mode.py` only after the market-specific state posterior and regime-matched behavior priors are available. It calculates cost-adjusted return ranges, survival-adjusted log growth, risk-budget violations, and the eligible-mode ranking.

```powershell
python scripts/recommend_behavior_mode.py --input behavior_priors.json --pretty
```

Use `scripts/train_market_transformer_demo.py` only for a requested trainable-model demo. It expects panel data with `timestamp,symbol,market,open,high,low,close,volume` plus optional numeric features.

```powershell
python scripts/train_market_transformer_demo.py --input panel_daily_features.csv --lookback 256 --horizon 1 --epochs 5
```

Run `scripts/validate_skill_graph.py` after changing the skill architecture.
