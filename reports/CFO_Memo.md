# Zippto Night Owl — business decision note

## Recommendation

I would not expand blanket free delivery between midnight and 4 AM yet. The service has repeat demand, but the current night economics are negative after the supplied store-cost allocation. The free-delivery group placed more night orders, but contribution per order was worse.

## What the numbers show

### 1. Night orders are not covering the current cost model

- Night contribution: **−₹24.36 per order**
- Day contribution: **₹94.88 per order**
- Night AOV: **₹475.08**
- Day AOV: **₹575.30**

Night orders are smaller on average. Their on-time rate is higher in this dataset (80.31% versus 66.58%), but that does not offset the negative contribution.

### 2. Results differ by city

| City | Night orders | Contribution per order |
|---|---:|---:|
| Bengaluru | 10,070 | −₹4.69 |
| Mumbai | 8,973 | −₹12.34 |
| Gurugram | 5,239 | −₹53.49 |
| Hyderabad | 5,061 | −₹54.67 |

Bengaluru is closest to break-even, while Hyderabad and Gurugram are the weakest in the prepared city summary.

The city output assigns ₹515,200 of night-store cost to each city. This allocation is important to the result and should be checked against the underlying store-level ledger before using these figures to set budgets or close locations.

### 3. Free delivery increased frequency but reduced contribution

| Measure | Control | Free delivery |
|---|---:|---:|
| Assigned users | 20,902 | 21,098 |
| Night orders per assigned user | 0.650 | 0.747 |
| Conversion | 21.18% | 21.53% |
| AOV | ₹474.54 | ₹475.54 |
| Contribution per night order | −₹11.17 | −₹35.74 |

The frequency lift was **14.85%** (p = 1.66e-10). Conversion changed by +0.35 percentage points (p = 0.377), and AOV changed by +₹0.99 (bootstrap p = 0.713); neither difference was statistically significant in the supplied readout.

Contribution per night order fell by **₹24.57** in the free-delivery group. The supplied customer-cluster bootstrap 95% confidence interval was −₹26.08 to −₹23.06.

## What I would test next

1. Keep blanket free delivery off for now.
2. Test a minimum basket value or a night service fee.
3. Run a targeted incentive test where order density is already stronger.
4. Track contribution per assigned user as well as order frequency.
5. Recheck the city cost allocation and collect a longer post-launch period before making a wider rollout decision.

## Assumptions and limits

- The analysis uses eight post-launch weeks.
- Goods margin is assumed to be 22% across orders.
- Night means 00:00–03:59 IST.
- The day-versus-night comparison is descriptive, not causal.
- City results include the supplied night-store cost allocation.
- The experiment statistics are taken from the prepared analysis output; the raw assignment-level data is not included in this repository.

**Bottom line:** There is customer demand for late-night delivery, but the current pricing and cost structure do not make that demand profitable. I would test the economics before scaling.
