# BWA portfolio epics

## E01 · User Journeys

**In refinement.** A visitor explores the demo, creates an account, builds a portfolio from symbols and weights, and reviews its simulated performance. Label historical returns as hypothetical and show the assumed starting value.

### Portfolio access and imports

- Guests see demo data only. A new free account starts with one empty portfolio. Paid accounts can have multiple portfolios.
- Owners can add, edit, import, and remove their own positions. Enforce ownership on the server. See E03 for temporary support access.
- Accept valid positions from large imports within file and row safety limits. If processing reaches capacity, save valid positions, show which analytics are pending, and queue the remaining work. Do not silently truncate the portfolio to ten holdings.
- Bound new work per account and across the service. Reuse shared data before scheduling new work. The numerical limits and any commercial holding cap remain open.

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

### Daily and manual rebalancing

The simulation rebalances automatically each day. The owner can edit target weights and choose **Rebalance now** at any time, including after a scheduled or manual rebalance on the same day. There is no once-per-day limit on manual actions. Each rebalance restores the latest saved target allocations, including cash. Between rebalances, weights can drift with prices. Show the same allocation policy in the performance history, position values and drift display. The simulation never places trades.

- Start with $50 in Apple and $50 in Microsoft. If Apple rises 20% and Microsoft stays flat, the model holds $60 and $50 before rebalancing. At the rebalance, each receives $55. The total remains $110 and the next period starts at 50/50.
- Use the saved target weights and available prices. Refreshing the dashboard must neither add a rebalance nor repeat one already applied. A rebalance alone requires no new market data or indicator calculations when those inputs are current.
- After a scheduled rebalance, let prices drift, run a manual rebalance, edit the targets and run another manual rebalance the same day. Both requests must succeed with their respective saved targets. Retrying the same request must not apply the event twice. With unchanged prices and targets, report that allocations are already on target and skip redundant calculations.

**Open decision.** Clarify whether “two checkpoints” means two scheduled rebalances each day or a rebalance at every second checkpoint. The manual action is independent of this schedule.

### Display and freshness

- Show available holdings and performance immediately. Load missing or stale sections asynchronously. Keep the last successful data visible with its generation time, a stale indicator when applicable, and a refresh control.
- Check freshness after one hour during market hours and three hours outside market hours. An expired interval triggers a check. Only changed or missing inputs justify new calculations.
- Share market inputs and asset metrics across portfolios when the instrument, feed, currency, time window, adjustment basis, data version and calculation parameters match. Batch missing inputs and combine concurrent requests across workers. Keep group measures such as market breadth scoped to the group. Keep holdings and account-specific results private.

### Acceptance criteria for recalculation

**For each trigger, define what recalculates and what must remain idle.** Tests must assert both the result and the number of calls to each affected service, including zero calls where work is prohibited. Count background jobs as well as immediate calls.

| Trigger and test setup | Required result | Work that must stay idle |
| --- | --- | --- |
| Apple changes price six times while 10,000 dashboards holding it are closed. No alerts or other background features require valuation. | Update shared quotes according to their freshness policy. On the next open, use the latest eligible quote. | Zero portfolio valuations, history rebuilds, risk calculations, chart renders or AI summaries caused by those price changes. |
| Two portfolios request Apple concurrently with different other holdings. Repeat across workers with 100 equivalent requests. | Fetch and process each missing Apple input once per version. Apply each portfolio’s own weights. | No duplicate fetches or indicator calculations for matching inputs. No sharing of private results. |
| A dashboard opens with changed quotes and current daily analytics. | Update simulated position values, total model value and allocation drift for that portfolio. | No rebuild of historical returns, daily risk, charts unrelated to the change or AI summaries. |
| The owner presses refresh repeatedly with current inputs. | Check freshness and reuse valid results. If one input is stale, share its pending refresh and update only affected outputs. | No automatic full regeneration, duplicate jobs or new AI calls solely because refresh was pressed. |
| The owner changes only target weights, keeping symbols fixed. | Update targets, drift and dependent recommendations immediately. Recalculate any target-based projections that depend on the edit. | No market data fetch or indicator rebuild when the underlying data is current. |
| The scheduled job runs with unchanged holdings. | Check market data freshness independently. With identical inputs, record the check and reuse results. | No portfolio recalculation merely because time elapsed. No skipped freshness check merely because symbols match. |
| A completed daily bar arrives or the provider corrects history. | Update affected daily inputs and indicators once. When needed, update dependent returns, risk and benchmark metrics from the earliest affected point. Verify against a full calculation. | No routine replay of unchanged history or recomputation of unrelated assets. |
| A provider returns partial data. | Keep the last good values, identify stale or missing inputs, and retry only the failed inputs. | No overwriting good values with empty results or marking missing data fresh. |

**Open questions.** Set import and processing budgets from measured costs. Define handling for unsupported instruments, inactive accounts and material changes that warrant a new AI summary.

## E02 · Subscription and Free Trial

**To refine.** A user starts a trial, subscribes, receives premium access, and can manage or change plans. Define trial eligibility, expiry, cancellation and downgrade behavior, including how existing portfolios remain accessible when the account returns to the free tier.

## E03 · Admin Journeys

**In refinement.** An administrator can investigate and resolve customer issues without direct database or terminal access or developer assistance.

Support access is temporary and scoped to one account. An administrator can edit all portfolio data during the session. Log the administrator, affected account, reason, timestamps and actions, including before and after values for changes. Reject an edit if its audit record cannot be saved. No cross-user sharing.

**To confirm.** Proposed session duration is 30 minutes, with immediate revocation by the owner or administrator.

## E04 · Admin Controls

**To refine.** Administrators can manage application behavior and feature availability and monitor service health without a deployment for routine changes. Define the available controls, permissions, audit history and recovery behavior.

## Future planning

**Transaction-based performance tracking** is deferred. A future version could use dated purchases, sales and cash flows to reconstruct account performance, track cost basis and show realized gains. Transaction import and export formats remain undecided.
