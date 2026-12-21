# Zippto Night Owl — Late-Night Delivery Analysis

I built this project to understand whether late-night grocery delivery is creating useful demand and whether those orders are profitable after delivery and store costs.

**Main question:** Are orders placed between midnight and 4 AM worth continuing under the current operating model?

## Live dashboard

[Open the Streamlit dashboard](https://venkatakishore125-zippto-night-owl-app-vpmxuz.streamlit.app/)

## What the project covers

- Cleaning and checking order data.
- Comparing night and daytime order behaviour.
- Measuring night contribution by city.
- Looking at weekly night-order demand.
- Comparing control and free-delivery experiment groups.
- Turning the results into a business recommendation.

## Main findings

The prepared analysis contains **316,981 unique delivered, non-test orders** across the 16-week dataset.

For the period after the night-service launch:

- **29,343** delivered orders were placed between 00:00 and 03:59 IST.
- Night orders made up **16.89%** of post-launch delivered orders.
- Average night order value was **₹475.08**, compared with **₹575.30** during the day.
- Night contribution was **−₹24.36 per order**, compared with **₹94.88** during the day.
- The night repeat-customer rate was **85.72%**.
- Night on-time delivery was **80.31%**, compared with **66.58%** during the day.

The demand is there, but the current night economics need attention.

## City comparison

| City | Night orders | Contribution per night order |
|---|---:|---:|
| Hyderabad | 5,061 | −₹54.67 |
| Gurugram | 5,239 | −₹53.49 |
| Mumbai | 8,973 | −₹12.34 |
| Bengaluru | 10,070 | −₹4.69 |

Bengaluru is closest to break-even in this city summary. Hyderabad and Gurugram have the lowest contribution per order.

The city calculation includes an allocated night-store cost of ₹515,200 for each city. This is the allocation present in the prepared output and should be checked against the original store-level cost model before using it for budgeting decisions.

## Free-delivery experiment

| Measure | Control | Free delivery |
|---|---:|---:|
| Assigned users | 20,902 | 21,098 |
| Night orders | 13,589 | 15,754 |
| Night orders per assigned user | 0.650 | 0.747 |
| Conversion | 21.18% | 21.53% |
| Average order value | ₹474.54 | ₹475.54 |
| Contribution per night order | −₹11.17 | −₹35.74 |

Order frequency was **14.85% higher** in the free-delivery group. The supplied test result is statistically significant (p = 1.66e-10).

The conversion difference was only **0.35 percentage points** and was not statistically significant (p = 0.377). The AOV difference was **₹0.99** and was also not statistically significant (bootstrap p = 0.713).

Contribution per night order was **₹24.57 lower** in the free-delivery group. The supplied customer-cluster bootstrap confidence interval for the difference was −₹26.08 to −₹23.06.

**My recommendation:** I would not roll out blanket free delivery based on order frequency alone. I would test a minimum basket, a night service fee or a more targeted offer, and compare the effect on contribution as well as orders.

## Tools used

- Python
- Pandas and NumPy
- SQL
- Jupyter Notebook
- Streamlit
- Plotly

## Repository layout

```text
app.py                              Streamlit dashboard
src/prepare_data.py                 Order cleaning and cost preparation
sql/answers.sql                     SQL for the 12 business questions
notebooks/zippto_analysis.ipynb     Analysis walkthrough using prepared outputs
outputs/                            Prepared summary tables and experiment results
reports/CFO_Memo.md                 Short business decision memo
data/README.md                      Notes about the source files
requirements.txt                    Python dependencies
```

## Run the dashboard locally

Use Python 3.10 or newer.

**Windows PowerShell**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
py -m streamlit run app.py
```

**macOS / Linux**

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

The dashboard reads the prepared files in `outputs/`.

## Rebuilding the order-level prepared data

The seven challenge source files are included in `data/`. The preparation script reads the original `data/orders.csv` file and the supporting source files using the filenames listed in [data/README.md](data/README.md). The orders file is stored with Git LFS because of its size. Run:

```bash
python src/prepare_data.py
```

This script creates `data/processed/cleaned_orders.csv.gz` and `data/processed/store_night_costs.csv`. It does **not** regenerate the dashboard summary files in `outputs/`; those are the prepared analysis outputs currently committed in the repository.

## Definitions and assumptions

- Night means **00:00–03:59:59 IST**. Orders from 04:00 onward are treated as daytime.
- The launch date used for post-launch analysis is **28 September 2026**.
- The delivered-order base includes unique delivered orders and excludes test orders.
- App timestamps without a timezone are treated as IST. UTC timestamps are converted to IST before hour grouping.
- Duplicate handling uses `order_id`; the app record is preferred when app and legacy POS copies exist.
- Net revenue uses the supplied **22% goods-margin assumption** on GMV after refunds and discounts, then adds delivery fees.
- Variable contribution deducts rider and packaging costs.
- Night contribution also deducts the allocated night-store cost.
- The free-delivery experiment is compared using the supplied assignment and statistical outputs.

## Limitations

- Eight post-launch weeks are available for the night-service analysis.
- The 22% goods margin is an assumption applied uniformly.
- Daytime comparisons are descriptive and do not prove that the night launch caused the differences.
- The short weekly series is not enough for a strong long-term forecast.
- The notebook uses the committed prepared summary tables; the original challenge source files are also included in `data/` for the order-level preparation workflow.
- City contribution depends on the supplied night-store cost allocation.
