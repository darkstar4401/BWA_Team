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

### Manual rebalancing only

Automatic rebalancing is out of scope. Apply the initial weights once when the simulation starts. Carry simulated units and the cash balance forward as prices change. Compute performance from the resulting values and show current weights alongside targets. Never reapply the original weights to each day’s returns.

Only an explicit **Rebalance now** action by the owner restores the saved targets, including cash. The owner can do this at any time, more than once per day. Editing targets updates the comparison without moving simulated holdings. The simulation never places trades.

- **No automatic reset.** Start with $50 in Apple and $50 in Microsoft. Apple rises 20% on day one while Microsoft stays flat. Carry $60 and $50 into day two, including after a refresh, market close or scheduled job. If Apple rises another 10% and Microsoft stays flat, the portfolio ends at $116. A $115.50 result fails this test because it implies a daily reset to 50/50.
- **Explicit action.** In the same example, if the owner rebalances at the end of day one, each position starts day two at $55. The total after day two is $115.50. Preserve results before the action. Allow a second deliberate action on the same day and apply a retried request only once.
- **Cash drift.** Start with $80 invested and $20 cash. If the investment rises to $100, cash stays at $20 until the owner rebalances. Do not replenish the cash percentage automatically.

### Display and freshness

- Show available holdings and performance immediately. Load missing or stale sections asynchronously. Keep the last successful data visible with its generation time, a stale indicator when applicable, and a refresh control.
- Check freshness after one hour during market hours and three hours outside market hours. An expired interval triggers a check. Only changed or missing inputs justify new calculations.
- Share market inputs and asset metrics across portfolios when the instrument, feed, currency, time window, adjustment basis, data version and calculation parameters match. Batch missing inputs and combine concurrent requests across workers. Keep group measures such as market breadth scoped to the group. Keep holdings and account-specific results private.

### Background analytics and inactivity

Use the last successful sign-in time (`last_login`, UTC) to decide whether a free account is eligible for personalized background analytics. At 30 elapsed days without a sign-in, pause that work only. Preserve the portfolio, cached results and sign-in access. Leave the account’s `is_active` flag unchanged. Scheduled work and background syncs do not reset the clock.

| Scenario | Expected result |
| --- | --- |
| A free user last signed in just under 30 days ago. | The account remains eligible under the normal freshness and change rules. |
| Exactly 30 days have elapsed for a free user, even with a recent sync. | Schedule zero personalized background jobs for that account. Continue shared asset work needed by other eligible portfolios. |
| The free user signs in again. | Resume eligibility immediately. Show saved results and asynchronously refresh missing or stale inputs. Reuse unchanged results. |
| A paid subscription remains active after 30 or more days without a login. | Keep personalized background analytics eligible. The same rules against redundant work still apply. |

The dashboard records [last login](https://github.com/darkstar4401/BWA_Stock_Dashboard/blob/main/app/auth/routes.py). The [hourly job](https://github.com/darkstar4401/Newsletter_Backend/blob/main/utils/personalized_watchlist_cache_service.py) currently selects recent sync snapshots. A recent sync cannot establish that a user signed in, and an old sync alone must not disqualify a paid subscriber.

### Acceptance criteria for recalculation

**For each trigger, define what recalculates and what must remain idle.** Tests must assert both the result and the number of calls to each affected service, including zero calls where work is prohibited. Count background jobs as well as immediate calls.

| Trigger and test setup | Required result | Work that must stay idle |
| --- | --- | --- |
| Apple changes price six times while 10,000 dashboards holding it are closed. No alerts or other background features require valuation. | Update shared quotes according to their freshness policy. On the next open, use the latest eligible quote. | Zero portfolio valuations, history rebuilds, risk calculations, chart renders or AI summaries caused by those price changes. |
| Two portfolios request Apple concurrently with different other holdings. Repeat across workers with 100 equivalent requests. | Fetch and process each missing Apple input once per version. Apply each portfolio’s own weights. | No duplicate fetches or indicator calculations for matching inputs. No sharing of private results. |
| A dashboard opens with changed quotes and current daily analytics. | Update simulated position values, total model value and allocation drift for that portfolio. | No rebuild of historical returns, daily risk, charts unrelated to the change or AI summaries. |
| The owner presses refresh repeatedly with current inputs. | Check freshness and reuse valid results. If one input is stale, share its pending refresh and update only affected outputs. | No automatic full regeneration, duplicate jobs or new AI calls solely because refresh was pressed. |
| The owner changes only target weights, keeping symbols fixed. | Update targets, drift and dependent recommendations immediately. Recalculate any target-based projections that depend on the edit. | No rebalance or rewrite of prior performance. No market data fetch or indicator rebuild when the underlying data is current. |
| The scheduled job runs with unchanged holdings. | Check market data freshness independently. With identical inputs, record the check and reuse results. | No portfolio recalculation merely because time elapsed. No skipped freshness check merely because symbols match. |
| A completed daily bar arrives or the provider corrects history. | Update affected daily inputs and indicators once. When needed, update dependent returns, risk and benchmark metrics from the earliest affected point. Verify against a full calculation. | No routine replay of unchanged history or recomputation of unrelated assets. |
| A provider returns partial data. | Keep the last good values, identify stale or missing inputs, and retry only the failed inputs. | No overwriting good values with empty results or marking missing data fresh. |

**Open questions.** Set import and processing budgets from measured costs. Define handling for unsupported instruments and material changes that warrant a new AI summary.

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
