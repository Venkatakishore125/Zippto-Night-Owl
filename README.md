# Zippto Night Owl | Late-Night Delivery Economics

A business intelligence project examining whether late-night grocery delivery creates sustainable demand and contribution margin.

## Project question

**Are midnight-to-4 AM orders building a valuable customer habit, or are they losing money after delivery and store costs?**

## Key findings

- **316,981** unique delivered, non-test orders across the 16-week analysis window.
- **29,343** post-launch night orders, representing **16.89%** of post-launch delivered orders.
- Night contribution margin was **−₹24.36 per order**, compared with **₹94.88** during the day.
- Night average order value was **₹475.08**, compared with **₹575.30** during the day.
- Night repeat rate was **85.72%**.
- Hyderabad had the weakest night contribution at **−₹54.67 per order**; Gurugram followed at **−₹53.49**.

## Free-delivery experiment

| Measure | Control | Free delivery |
|---|---:|---:|
| Assigned users | 20,902 | 21,098 |
| Night orders | 13,589 | 15,754 |
| Orders per assigned user | 0.650 | 0.747 |
| Conversion | 21.18% | 21.53% |
| AOV | ₹474.54 | ₹475.54 |
| Contribution per order | −₹11.17 | −₹35.74 |

Order frequency increased by **14.85%** (statistically significant). Conversion (+0.35 percentage points; p = 0.377) and AOV (+₹0.99; bootstrap p = 0.713) did not show statistically significant differences. Contribution per order declined by **₹24.57** in the free-delivery group (bootstrap p < 0.001).

**Recommendation:** Do not scale blanket free delivery overnight. Test a minimum basket value, service fee, or targeted incentive and evaluate contribution alongside frequency.

## Live dashboard

Explore the deployed Streamlit application: https://venkatakishore125-zippto-night-owl-app-vpmxuz.streamlit.app/

## Dashboard

The Streamlit dashboard includes:

- Executive KPIs with reporting-period labels.
- City-level night contribution comparison and weekly night demand.
- Free-delivery experiment results, statistical significance, and weekly frequency trends.
- Answers to the 12 business questions.
- Data-quality reconciliation tables.

## Run locally

Use Python 3.10 or newer.

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The dashboard reads the prepared summary files in `outputs/`. The original challenge source files are not included in this repository. The reproducible preparation script expects the source files described in `data/README.md` under `data/raw/`.

## Repository structure

```text
app.py                          Streamlit dashboard
src/prepare_data.py             Data cleaning and preparation pipeline
sql/answers.sql                 SQL used for the business questions
notebooks/zippto_analysis.ipynb Analysis walkthrough
outputs/                        Prepared analysis tables and experiment statistics
reports/CFO_Memo.md             Executive decision memo
data/README.md                  Raw-data setup and file expectations
```

## Definitions and assumptions

- Night is **00:00–03:59:59 IST**; 04:00 is classified as daytime.
- Launch date is **28 September 2026**. Post-launch metrics use this date boundary.
- The delivered-order base contains unique, delivered, non-test orders.
- Timestamps without a timezone suffix are treated as IST. UTC timestamps are converted to IST before assigning hour bands.
- Duplicate handling is based on `order_id`; where app and legacy POS copies coexist, the app record is preferred.
- Net revenue applies the supplied **22% goods-margin assumption** to GMV after refunds and discounts, then adds delivery fees.
- Night store cost is allocated across orders within each store-night; zero-order store-night cost, if any, remains a cost rather than being discarded.

## Limitations

Only eight post-launch weeks are available. The 22% goods-margin assumption is applied uniformly. Daytime comparisons are descriptive, not causal. The four-week demand forecast is directional and based on a short time series. Experiment results should be interpreted within the tested population and period.
