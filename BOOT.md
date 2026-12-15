# BWA portfolio epics

## E01 · User Journeys

**In refinement.** A visitor explores the demo, creates an account, builds a portfolio from symbols and weights, and reviews its simulated performance. Label historical returns as hypothetical and show the assumed starting value.

### Portfolio access and imports

- Guests see demo data only. For the MVP, portfolio count is the only feature difference between plans. Free users start with one empty portfolio and can manage one. Paid users can create and manage multiple portfolios.
- Every eligible portfolio has the same supported assets, imports, allocation tools, manual rebalancing, alerts, refresh controls, analytics and after-close AI briefing. The [inactivity rule](#background-analytics-and-inactivity) governs background processing separately.
- **Acceptance test.** Import the same 12 supported holdings into one portfolio on each plan, within shared safety limits. Verify all 12 are retained and both active accounts have the same controls, calculated results for identical inputs and briefing eligibility. Attempt to create a second portfolio. Only the paid account can do so. The free account keeps its first portfolio intact.
- Owners can add, edit, import, and remove their own positions. Enforce ownership on the server. See E03 for temporary support access.
- Accept valid positions from large imports within file and row safety limits. If processing reaches capacity, save valid positions, show which analytics are pending, and queue the remaining work. Do not silently truncate the portfolio to ten holdings.
- Bound new work per account and across the service. Reuse shared data before scheduling new work. Apply the same technical safeguards to both plans. There is no plan-based holding cap in the MVP.

### Unsupported assets and partial imports

**Asset verification.** Resolve tickers and company names to a specific instrument before deciding whether BWA supports it. Reuse verified results across identical lookups. A company mention in a news story alone cannot establish a match to a particular security.

- Check explicit symbols directly, including single-letter tickers. Use [spaCy entity extraction](https://github.com/darkstar4401/Newsletter_Backend/blob/main/utils/nlp_processor.py) to suggest candidates for names in text. Match against the [security master](https://github.com/darkstar4401/Newsletter_Backend/blob/main/docs/security_grounding.md) and check its freshness. Evaluate [Alpaca’s asset catalog](https://docs.alpaca.markets/us/reference/get-v2-assets-1) and [symbol or ID lookup](https://docs.alpaca.markets/us/reference/get-v2-assets-symbol_or_asset_id) for current verification. Confirm access with BWA’s credentials during implementation. Do not infer analytics coverage from trading eligibility alone.
- Verify that F and Ford Motor Company common stock resolve to the same instrument. Exclude Ford debt from a common-stock match. If several eligible instruments remain, ask for a choice or return the row for clarification. Preserve the original input. Treat a lookup failure as retryable, separate from a confirmed unsupported asset.

- On manual entry, block an unsupported asset, name the symbol and explain that BWA does not support it. Leave the portfolio unchanged.
- On import, add every valid, supported row that meets the allocation rules. Reject unsupported rows individually. Exclude them from holdings, analytics and background processing. A symbol outside the benchmark can still be supported. A temporary data outage does not establish that an asset is unsupported.
- Report the counts added and rejected, list every rejected symbol and give a reason per row. Let the owner download the rejected rows as a CSV with original input fields, source row numbers and rejection reasons. The owner can correct and retry those rows without resubmitting the successful ones.
- Preserve explicit weights on accepted rows. Show the resulting allocation and cash balance under the usual allocation rules. Never scale up explicit weights to absorb a rejected position.

**Acceptance tests**

- Import 100 rows with 95 valid positions and five unsupported symbols. Save the 95, identify all five on screen and include exactly those five rows in the download. Correct and retry the five. Verify that all 100 positions are present once and the original 95 remain intact.
- Import only unsupported rows into a populated portfolio. Report zero added, offer the full rejection file and leave the existing portfolio unchanged.
- Import a supported position at 80% and an unsupported position at 20% into an empty portfolio. Show 80% invested and 20% cash. Preserve the rejected 20% weight in the download.

### Allocation and cash

Preserve the weights the owner enters. Apply the same rules in the editor, imports, API, charts and simulated returns. Keep a new empty portfolio empty.

1. Let the owner set, edit or clear a cash reserve from 0% through 100%. A blank reserve counts as 0%. Save the chosen reserve separately from the calculated cash total.
2. Add reserved cash and explicitly assigned asset weights. Reject a combined total above 100% without changing the saved portfolio.
3. Split the remainder equally among assets with blank weights. If no asset weight is blank, add the remainder to cash. Show reserved and residual amounts when they differ from total cash.
4. Recalculate from the saved reserve and entered weights after each edit. Never count previously calculated residual cash a second time.

| Input | Expected allocation |
| --- | --- |
| Apple 60%, Microsoft 20% | Apple 60%, Microsoft 20%, cash 20%. Never rescale the stocks to 75% and 25%. |
| Apple 60%, Microsoft 20%, Tesla blank | Tesla receives the remaining 20%. Cash is 0%. |
| Apple 60%, Microsoft and Tesla blank | Microsoft and Tesla receive 20% each. Cash is 0%. |
| Apple 60%, Microsoft 40% | Preserve both weights. Cash is 0%. |
| Cash reserve 30%, Apple and Microsoft blank | Apple 35%, Microsoft 35%, cash 30%. |
| Cash reserve 10%, Apple 60%, Microsoft 20% | Cash totals 20% including the 10% reserve and 10% residual. Reopening and saving leaves the allocation unchanged. |
| Change the preceding Microsoft weight to blank | Apple stays at 60%, Microsoft receives 30%, cash returns to the 10% reserve. |
| Cash reserve 30%, Apple 60%, Microsoft 20% | Reject the 110% total and preserve the prior allocation. |

**MVP cash return.** Both reserved and residual cash earn 0% interest throughout the simulation. Show total cash separately and include it in portfolio value. Cash contributes zero to the weighted return.

- A portfolio explicitly set to 100% cash retains its starting value and reports a 0% return over any simulation period. It requires no price, indicator or interest rate requests to calculate that return.
- With 60% Apple, 20% Microsoft and 20% cash, a single period in which Apple rises 10% and Microsoft stays flat produces a 6% portfolio return. The cash portion earns no interest.

### Manual rebalancing only

Automatic rebalancing is out of scope. Apply the initial weights once when the simulation starts. Carry simulated units and the cash balance forward as prices change. Compute performance from the resulting values and show current weights alongside targets. Never reapply the original weights to each day’s returns.

Only an explicit **Rebalance now** action by the owner restores the saved targets, including cash. The owner can do this at any time, more than once per day. Editing targets updates the comparison without moving simulated holdings. The simulation never places trades.

- **No automatic reset.** Start with $50 in Apple and $50 in Microsoft. Apple rises 20% on day one while Microsoft stays flat. Carry $60 and $50 into day two, including after a refresh, market close or scheduled job. If Apple rises another 10% and Microsoft stays flat, the portfolio ends at $116. A $115.50 result fails this test because it implies a daily reset to 50/50.
- **Explicit action.** In the same example, if the owner rebalances at the end of day one, each position starts day two at $55. The total after day two is $115.50. Preserve results before the action. Allow a second deliberate action on the same day and apply a retried request only once.
- **Cash drift.** Start with $80 invested and $20 cash. If the investment rises to $100, cash stays at $20 until the owner rebalances. Do not replenish the cash percentage automatically.

### Rebalancing alerts

Compute drift as current weight minus target weight in percentage points. Flag an overweight position when drift exceeds +3 points and an underweight position when drift falls below −3 points. Apply the same test regardless of whether the position gained or lost value. Compare before rounding for display.

Use this rule in the dashboard and the after-close briefing. Show the target, current weight, direction and size of each breach. Only the owner can initiate a rebalance.

| Target | Current weight | Expected review flag |
| --- | --- | --- |
| 20% | 23.01% | Overweight |
| 20% | 23%, 20% or 17% | None |
| 20% | 16.99% | Underweight, including when the return is negative |

### Display and freshness

- Show available holdings and performance immediately. Load missing or stale sections asynchronously. Keep the last successful data visible with its generation time, a stale indicator when applicable, and a refresh control.
- Check freshness after one hour during market hours and three hours outside market hours. An expired interval triggers a check. Only changed or missing inputs justify new calculations.
- Share market inputs and asset metrics across portfolios when the instrument, feed, currency, time window, adjustment basis, data version and calculation parameters match. Batch missing inputs and combine concurrent requests across workers. Keep group measures such as market breadth scoped to the group. Keep holdings and account-specific results private.

### Enriched asset data across portfolios

The market benchmark and the set of assets to process serve different purposes. Only the 28 configured reference symbols define the relative grid. The shared dataset covers those symbols plus each distinct supported asset needed by user portfolios. Adding a holding can expand coverage without changing the benchmark.

- Reuse the same asset data for the demo, free accounts and paid accounts. Assemble each asset’s data from independently reusable prices, indicators, coordinates, dated news and evidence. Track the inputs and freshness of each component. Compute missing or changed components once per matching input version across workers.
- A new story changes the evidence for that asset. It does not invalidate the price history or technical indicators. A new benchmark version can change a relative label without changing the asset’s coordinates. A new portfolio weight changes only portfolio-specific results.
- Build each private view from shared asset data plus that portfolio’s simulated holdings, targets and cash. Keep ownership, exposure, contribution, drift and personalized conclusions private. One user removing a holding must not invalidate data that another portfolio still needs.

### Background analytics and inactivity

Use the last successful sign-in time (`last_login`, UTC) to decide whether a free account is eligible for personalized background analytics. At 30 elapsed days without a sign-in, pause that work only. Preserve the portfolio, cached results and sign-in access. Leave the account’s `is_active` flag unchanged. Scheduled work and background syncs do not reset the clock.

| Scenario | Expected result |
| --- | --- |
| A free user last signed in just under 30 days ago. | The account remains eligible under the normal freshness and change rules. |
| Exactly 30 days have elapsed for a free user, even with a recent sync. | Schedule zero personalized background jobs for that account. Continue shared asset work needed by other eligible portfolios. |
| The free user signs in again. | Resume eligibility immediately. Show saved results and asynchronously refresh missing or stale inputs. Reuse unchanged results. |
| A paid subscription remains active after 30 or more days without a login. | Keep personalized background analytics eligible. The same rules against redundant work still apply. |

The dashboard records [last login](https://github.com/darkstar4401/BWA_Stock_Dashboard/blob/main/app/auth/routes.py). The [hourly job](https://github.com/darkstar4401/Newsletter_Backend/blob/main/utils/personalized_watchlist_cache_service.py) currently selects recent sync snapshots. A recent sync cannot establish that a user signed in, and an old sync alone must not disqualify a paid subscriber.

### MVP regime data

Start with the per-asset observations and confirmed crossings already produced by the [graph calculations](https://github.com/darkstar4401/Newsletter_Backend/blob/main/utils/graphs.py) and [market dashboard](https://github.com/darkstar4401/Newsletter_Backend/blob/main/utils/market_dashboard_service.py). Inventory coverage and reuse these outputs before designing new signals.

| Existing data | What to retain per instrument when available |
| --- | --- |
| Momentum snapshot | Observation date, current quadrant, X and Y coordinates, and the reference snapshot used for the label. A current quadrant alone cannot establish a crossing. |
| Volatility snapshot | Observation date, current quadrant, normalized band width and its change. |
| Recent volatility crossing | Symbol, event type, crossing date, prior regime, new regime, normalized width and change. Preserve distinct events and their original dates. |

The current volatility summary uses a two-calendar-day lookback from its latest observation. Verify coverage across weekends, holidays and missing observations. Distinguish missing history from a valid observation with no recent event. Record gaps for later feature decisions. The MVP requires no new proximity, direction or prediction model.

### Daily AI portfolio summary

Produce one private AI summary per eligible, populated model portfolio after each US equity trading session closes. Use the completed session’s prices and dated news since the previous briefing. Skip weekends and full market holidays. Carry intervening news into the next trading day’s briefing. Use the existing [market calendar](https://github.com/darkstar4401/Newsletter_Backend/blob/main/utils/market_calendar.py) to handle early closes and verify session completion. Key the summary by portfolio and trading date. Apply the inactivity rules above. This is a scheduled use of the shared data. A quote change, page view or ordinary refresh alone never triggers another AI run.

**Delivery phases**

1. Pass the current weights, targets, cash, price moves and calculated drift into the daily summary. Keep the arithmetic in code. Have the AI explain the supplied results and flag possible manual rebalancing.
2. Reuse Substack news and evidence to explain the day’s moves in a private portfolio briefing.
3. Apply the full ETF_MAP benchmark for relative regime analysis and test the same signals across eligible free and paid portfolios. Keep personal interpretation specific to each portfolio.

**Shared market reference.** Use every symbol in [ETF_MAP](https://github.com/darkstar4401/Newsletter_Backend/blob/main/core/config.py) for the market benchmark, currently 28 including VIXY. Derive membership from the configuration. Use the descriptions to explain what each instrument represents. Compute each instrument’s coordinates from its own market data. For each observation, calculate relative momentum boundaries once from the complete reference set. Reuse those boundaries in the dashboard, newsletter, demo, user portfolios and AI summaries. Preserve existing fixed thresholds for indicators that do not use relative rankings.

**Demo and portfolio display.** Read the shared, versioned market grid and display the 10 demo holdings. Reuse their indicators, coordinates, labels and the full grid’s boundaries even when the demo page itself needs rebuilding. Compute only missing demo-specific results such as weighted performance. If performance needs a longer price history, retrieve only missing coverage and keep the shared grid intact. Filtering visible points must preserve the reference boundaries, quadrant shading, labels and underlying coordinates. Measure holdings outside the reference set against those same boundaries without adding them to the benchmark. Subscription tier, holdings and allocations cannot move the cutoffs.

**Research inputs.** Reuse the live [Substack research pipeline](https://github.com/darkstar4401/Newsletter_Backend/tree/main/SubstackAgent) for the portfolio workflow. Start from held symbols, deduplicate stories, map evidence to assets and check competing explanations. Replace the article-writing step for this workflow with a private portfolio summary. Keep private allocations out of shared research and public publishing. Do not rerun the entire article workflow per user.

| Responsibility | Required behavior |
| --- | --- |
| Shared calculations | Compute price changes, momentum and volatility inputs once per matching data version. Record available regime snapshots and confirmed events using the [MVP regime data](#mvp-regime-data) fields. Include the comparison universe when caching relative labels. A change in peer group alone is not evidence that an asset changed regime. |
| Portfolio calculations | Compute each holding’s contribution to the daily return using beginning-of-period exposure, accounting for any manual rebalance. Calculate current weight, target weight and drift in percentage points, including cash. Use the [rebalancing alert rule](#rebalancing-alerts) to flag holdings for review. |
| Evidence | Attach dated, asset-specific news with source links. Separate verified events from possible explanations. Distinguish missing coverage from a search that returned no relevant news. |
| AI explanation | Prioritize the holdings that mattered most. Explain what moved the portfolio, which positions are above or below target, why a manual rebalance might merit review, and what to monitor next. Use supplied numbers and evidence. Never change allocations or initiate a rebalance. |
| Recent regime changes | Explain a confirmed crossing using its symbol, date, previous regime and new regime. Where only a current label exists, describe the current state without inferring a change or predicting one. |

**Acceptance tests**

- Given a complete snapshot, verify all 28 configured symbols, including VIXY, contribute to the reference grid. Use a fixture where the 10 visible holdings have different medians from the full set. Render the 10 and confirm the chart and AI still use the full set’s boundaries and classifications. Changing the visible subset must trigger zero benchmark recalculations.
- If a reference symbol is missing, flag the incomplete data and retain the last complete benchmark with its timestamp when available. Never silently label a partial set as the full benchmark or infer a regime transition from missing data.
- With the same market snapshot and benchmark, a free portfolio and a paid portfolio holding Apple must show the same momentum regime for Apple. Adding an unrelated holding to either portfolio must leave Apple’s shared score and regime unchanged and generate no transition alert. The portfolio impact can differ with exposure.
- Two portfolios hold the same asset at 24% with targets of 20% and 30%. Reuse identical asset evidence. Report 4 percentage points overweight in the first and 6 points underweight in the second. Never reuse the private conclusions across accounts.
- If a position starts at 20% and rises 5% with no intervening rebalance, attribute +1 percentage point of portfolio return to it. Do not claim a headline caused the move solely because it appeared that day.
- The same volatility crossing appears in the transition list and the ticker facts. Count it once per symbol, regime type, date and transition. Preserve its date on replay. Never present an old event as new.
- A current momentum label, missing history or a point near a boundary produces zero crossing claims and zero early warnings. No extra AI call or market-data fetch is needed to classify proximity.
- Test regular and early closes. Before the session is complete, on weekends and on full holidays, generate zero new briefings. Once closing data is ready, generate one per eligible portfolio. If closing data is delayed, preserve the previous dated summary and retry without presenting old prices as today’s close.
- Combine simultaneous requests for the same portfolio and reporting date. Reuse shared calculations, evaluate that day’s evidence and save one dated summary. Retrying a completed run or refreshing the dashboard adds zero AI calls. If generation fails, retain the last successful summary with its date and keep the calculated metrics available.

### Acceptance criteria for recalculation

**For each trigger, define what recalculates and what must remain idle.** Tests must assert both the result and the number of calls to each affected service, including zero calls where work is prohibited. Count background jobs as well as immediate calls.

| Trigger and test setup | Required result | Work that must stay idle |
| --- | --- | --- |
| Apple changes price six times while 10,000 dashboards holding it are closed. No alerts or other background features require valuation. | Update shared quotes according to their freshness policy. On the next open, use the latest eligible quote. | Zero portfolio valuations, history rebuilds, risk calculations, chart renders or AI summaries caused by those price changes. |
| The 28-symbol grid and required price history are current. Clear only the demo HTML and open the demo. | Render 10 holdings from that same snapshot. Verify that each point and quadrant matches the shared grid. Measure calls even when the demo page cache misses. | Zero market-data requests, indicator calculations, coordinate calculations or boundary recalculations. |
| The demo and dashboard open concurrently while the shared grid is being generated. | Both consume the same completed version. Reuse a pending refresh or serve the last complete grid with its timestamp while waiting. | No second grid build or separate 10-symbol benchmark. |
| A free and a paid user add Apple concurrently while the 28-symbol grid is fresh and Apple is missing. Repeat across workers with 100 equivalent requests. | Process the 29th distinct asset once per matching input version, including its indicators, coordinates and classification against the existing 28. Apply each portfolio’s own exposure. | No duplicate Apple work, benchmark rebuild or inclusion of Apple in the 28 reference symbols. No sharing of private results. |
| A third user adds Apple while its shared record is current. The first user then removes Apple. | Reuse the existing record for the third user and retain it for the remaining holders. | Zero new Apple data requests, asset calculations or benchmark changes. |
| A new Apple news story arrives while price and benchmark inputs are unchanged. | Deduplicate and attach the evidence once for the next eligible briefing. | No price fetch, indicator calculation, coordinate rebuild or per-user research run. |
| A dashboard opens with changed quotes and current daily analytics. | Update simulated position values, total model value and allocation drift for that portfolio. | No rebuild of historical returns, daily risk, charts unrelated to the change or AI summaries. |
| The owner presses refresh repeatedly with current inputs. | Check freshness and reuse valid results. If one input is stale, share its pending refresh and update only affected outputs. | No automatic full regeneration, duplicate jobs or new AI calls solely because refresh was pressed. |
| The owner changes only target weights, keeping symbols fixed. | Update targets, drift and dependent recommendations immediately. Recalculate any target-based projections that depend on the edit. | No rebalance or rewrite of prior performance. No market data fetch or indicator rebuild when the underlying data is current. |
| The scheduled job runs with unchanged holdings. | Check market data freshness independently. With identical inputs, record the check and reuse results. | No portfolio recalculation merely because time elapsed. No skipped freshness check merely because symbols match. |
| A completed daily bar arrives or the provider corrects history. | Update affected daily inputs and indicators once. When needed, update dependent returns, risk and benchmark metrics from the earliest affected point. Verify against a full calculation. | No routine replay of unchanged history or recomputation of unrelated assets. |
| A provider returns partial data. | Keep the last good values, identify stale or missing inputs, and retry only the failed inputs. | No overwriting good values with empty results or marking missing data fresh. |

**Open questions.** Set import and processing budgets from measured costs. Review gaps in observed regime data before proposing additional features.

### Implementation gaps and metric checks

Reviewed 2026-12-15 against [dashboard source](https://github.com/darkstar4401/BWA_Stock_Dashboard/blob/42d024995bd71a1156959131119f7549e9b93234/app/auth/routes.py) and [backend source](https://github.com/darkstar4401/Newsletter_Backend/blob/5038943c1c529ee6cd69f5e9418f80afcba82ab6/utils/portfolio_metrics_service.py). These findings describe the inspected revisions. Live deployment and end-to-end account behavior remain unverified.

**Empty portfolios.** The dashboard duplicates the [demo basket](https://github.com/darkstar4401/Newsletter_Backend/blob/5038943c1c529ee6cd69f5e9418f80afcba82ab6/utils/demo_portfolio_service.py#L26-L37) in a [watchlist writer](https://github.com/darkstar4401/BWA_Stock_Dashboard/blob/42d024995bd71a1156959131119f7549e9b93234/app/auth/routes.py#L1580-L1603) and the [signed-in portfolio route](https://github.com/darkstar4401/BWA_Stock_Dashboard/blob/42d024995bd71a1156959131119f7549e9b93234/app/newsletter/routes.py#L946-L965). Each inserts ten holdings at 10% when the user has none. The [login redirect](https://github.com/darkstar4401/BWA_Stock_Dashboard/blob/42d024995bd71a1156959131119f7549e9b93234/app/auth/routes.py#L1947-L1961) and [profile page](https://github.com/darkstar4401/BWA_Stock_Dashboard/blob/42d024995bd71a1156959131119f7549e9b93234/app/auth/routes.py#L2402-L2407) call the writer. [Clear portfolio](https://github.com/darkstar4401/BWA_Stock_Dashboard/blob/42d024995bd71a1156959131119f7549e9b93234/app/auth/routes.py#L2838-L2857) redirects straight to that profile page.

- Test a new account, removal of the last holding and clearing a populated account. After profile visits, portfolio refreshes and a new login, expect zero saved positions and zero unsolicited inserts. Show an empty state with add and import controls. Opening the guest demo must leave the personal portfolio untouched.
- Keep existing user holdings intact. A matching list alone does not prove that the user wants it removed.

**Isolated calculation checks.** Ran the source functions with synthetic prices, chart rendering stubbed and AI disabled. Dollar examples start at $100. The expected values come from the E01 criteria above.

| Input | Observed result | Required result |
| --- | --- | --- |
| 60% Apple, 20% Microsoft, 20% residual cash. Apple gains 10%, Microsoft is flat. | [Backend](https://github.com/darkstar4401/Newsletter_Backend/blob/5038943c1c529ee6cd69f5e9418f80afcba82ab6/utils/portfolio_metrics_service.py#L478-L512) returned $107.50. The bulk editor rejected the 80% stock total. | $106, with $20 cash. |
| 50/50 model, Apple gains 20% then 10%, Microsoft flat. No user action. | [History](https://github.com/darkstar4401/Newsletter_Backend/blob/5038943c1c529ee6cd69f5e9418f80afcba82ab6/utils/portfolio_metrics_service.py#L884-L906) ended at $115.50. The position percentages still drifted. | $116. Derive values, weights and risk from the same simulated units and cash. |
| No symbols supplied for a cash-only simulation | The calculator rejected empty assets. | Distinguish an empty account from an explicit 100% cash model. |
| 60% explicit plus two blanks | 60/20/20 passed. | Preserve that split when cash is zero. |
| 16.99% holding against 20% target with negative return | The [recommendation helper](https://github.com/darkstar4401/Newsletter_Backend/blob/5038943c1c529ee6cd69f5e9418f80afcba82ab6/utils/portfolio_metrics_service.py#L780-L821) returned Hold. | Flag underweight regardless of return. |
| One of two price histories missing | The return calculation raised a dimension error. | Retain the last good result and identify missing coverage. |
| Same Apple momentum coordinates (0, 0.5) in two different three-symbol groups | [Group medians](https://github.com/darkstar4401/Newsletter_Backend/blob/5038943c1c529ee6cd69f5e9418f80afcba82ab6/utils/graphs.py#L750-L767) moved Apple from Leadership to Weakness. | Use one complete reference snapshot for all portfolios and rendered charts. |

**Other gaps to close before relying on these outputs**

- **Evidence and freshness.** The [profile fallback](https://github.com/darkstar4401/BWA_Stock_Dashboard/blob/42d024995bd71a1156959131119f7549e9b93234/app/auth/routes.py#L1259-L1294) can generate values and a curve from symbol names and position count. Use a dated last good result or show unavailable. Never substitute invented observations. Separate the source bar date from the [generation date](https://github.com/darkstar4401/Newsletter_Backend/blob/5038943c1c529ee6cd69f5e9418f80afcba82ab6/utils/portfolio_metrics_service.py#L1190-L1205). Check raw prices around splits and label price-only returns accurately.
- **Performance and risk.** The backend calculates volatility, drawdown, Sharpe, Sortino, alpha and beta. Recheck these after correcting the return series. The backend emits `alpha_percent` while the [HTML panel](https://github.com/darkstar4401/Newsletter_Backend/blob/5038943c1c529ee6cd69f5e9418f80afcba82ab6/utils/portfolio_pane_renderer.py#L1531-L1536) reads `alpha`. Reconcile fields and units. Keep the [risk/return quadrants](https://github.com/darkstar4401/Newsletter_Backend/blob/5038943c1c529ee6cd69f5e9418f80afcba82ab6/utils/portfolio_metrics_service.py#L682-L724) distinct from momentum and volatility regimes.
- **Daily briefing.** The [queued context](https://github.com/darkstar4401/Newsletter_Backend/blob/5038943c1c529ee6cd69f5e9418f80afcba82ab6/utils/portfolio_metrics_service.py#L277-L300) carries market data, symbols and date. Verify the briefing receives simulated exposure, target weights, drift, cash, contribution and dated asset evidence before it explains them. Keep ordinary refreshes separate from [synchronous summary generation](https://github.com/darkstar4401/Newsletter_Backend/blob/5038943c1c529ee6cd69f5e9418f80afcba82ab6/routes/portfolio.py#L800-L817).
- **Portfolio identity and import.** [Position replacement](https://github.com/darkstar4401/Newsletter_Backend/blob/5038943c1c529ee6cd69f5e9418f80afcba82ab6/utils/portfolio_positions_service.py#L206-L267) operates by user. Test isolation with two portfolios holding the same symbol at different weights. Retrying rejected rows must preserve prior holdings. Verify stable portfolio identity in snapshots, cached pages and summary jobs.
- **Shared data.** The [default fetch](https://github.com/darkstar4401/Newsletter_Backend/blob/5038943c1c529ee6cd69f5e9418f80afcba82ab6/utils/market_data_service.py#L99-L130) omits VIXY. Cache keys cover symbol sets. Align lookbacks before sharing normalized metrics. Verify reuse with call counters. Defer the investigation of existing SQLite, backend connections and S3 for a persistent per-asset index. No storage choice has been made.
- **Eligibility.** Check the [hourly selection](https://github.com/darkstar4401/Newsletter_Backend/blob/5038943c1c529ee6cd69f5e9418f80afcba82ab6/utils/personalized_watchlist_cache_service.py#L860-L904) against sign-in time and subscription status. Snapshot recency alone cannot establish either.

## E02 · Subscription and Free Trial

**To refine.** A user starts a trial, subscribes and can manage or change plans. Paid access allows multiple portfolios. Keep the same per-portfolio features defined in E01. Define trial eligibility, expiry, cancellation and downgrade behavior, including how existing portfolios remain accessible when the account returns to the free tier.

## E03 · Admin Journeys

**In refinement.** An administrator can investigate and resolve customer issues without direct database or terminal access or developer assistance.

Support access is temporary and scoped to one account. An administrator can edit all portfolio data during the session. Log the administrator, affected account, reason, timestamps and actions, including before and after values for changes. Reject an edit if its audit record cannot be saved. No cross-user sharing.

**To confirm.** Proposed session duration is 30 minutes, with immediate revocation by the owner or administrator.

## E04 · Admin Controls

**To refine.** Administrators can manage application behavior and feature availability and monitor service health without a deployment for routine changes. Define the available controls, permissions, audit history and recovery behavior.

## Future planning

**Regime early warnings.** Revisit proximity, direction and warning thresholds only after assessing the existing observations and confirmed transitions. No warning rule has been selected.

**Transaction-based performance tracking** is deferred. A future version could use dated purchases, sales and cash flows to reconstruct account performance, track cost basis and show realized gains. Transaction import and export formats remain undecided.
