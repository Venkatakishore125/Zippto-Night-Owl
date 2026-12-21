# Free-delivery experiment — readout

This is the summary from the prepared experiment output committed in this repository.

## Assignment check

- Control users: **20,902**
- Free-delivery users: **21,098**
- City balance test: p = **0.492**
- Pre-launch orders per user: 3.414 control and 3.408 free delivery (p = **0.826**)

The supplied checks do not show a material pre-experiment imbalance on these two measures.

## Outcome comparison

| Measure | Control | Free delivery | Difference |
|---|---:|---:|---:|
| Conversion | 21.18% | 21.53% | +0.35 percentage points |
| Night orders per assigned user | 0.6501 | 0.7467 | +0.0966 |
| AOV | ₹474.54 | ₹475.54 | +₹0.99 |
| Contribution per night order | −₹11.17 | −₹35.74 | −₹24.57 |
| Contribution per assigned user | −₹7.26 | −₹26.69 | −₹19.43 |

## Statistical results supplied with the analysis

- Conversion difference: 95% CI −0.43 to +1.14 percentage points; p = **0.377**.
- Night orders per assigned user: 95% CI +0.0670 to +0.1262; p = **1.66e-10**.
- AOV difference: customer-cluster bootstrap 95% CI −₹4.38 to +₹6.14; bootstrap p = **0.713**.
- Contribution per night order: customer-cluster bootstrap 95% CI −₹26.08 to −₹23.06; bootstrap p **less than 0.001**.
- Contribution per assigned user: 95% CI −₹20.81 to −₹18.05; p = **5.1e-166**.

## Weekly frequency lift

| Week starting | Lift |
|---|---:|
| 28 Sep 2026 | +36.57% |
| 05 Oct 2026 | +27.19% |
| 12 Oct 2026 | +12.05% |
| 19 Oct 2026 | +14.42% |
| 26 Oct 2026 | +10.19% |
| 02 Nov 2026 | +12.51% |
| 09 Nov 2026 | +7.47% |
| 16 Nov 2026 | −0.03% |

## Interpretation

Free delivery is associated with more night orders per assigned user. The supplied results do not show a statistically significant improvement in conversion or AOV. Contribution is worse in the free-delivery group, both per night order and per assigned user.

I would not recommend scaling the blanket offer on frequency lift alone. A minimum basket, night fee or targeted incentive should be tested with contribution as a primary decision metric.

## Scope note

These values are copied from the prepared experiment summary and statistics files. The raw customer-level assignment and order data is not included here, so the statistical tests cannot be independently rerun from this repository alone.
