# Zippto Night Owl — late-night order economics

**Business question:** Are midnight-to-4 AM orders building a habit, or burning cash?

I worked from the supplied order, customer, store, rider, experiment and cost files. The raw files stay unchanged; the analysis pipeline creates a separate cleaned order table and a store-night cost ledger.

## What the data says

- **316,981** unique, delivered, non-test orders across all 16 weeks.
- **29,343** night orders since launch, or **16.89%** of post-launch delivered volume.
- Night contribution margin: **₹-24.36 per order**, compared with **₹94.88** during the day.
- Night AOV: **₹475.08**; day AOV: **₹575.30**.
- Night repeat rate: **85.72%**.
- The weakest night city is **Hyderabad**, at **₹-54.67 per night order**.

**Initial recommendation:** do not scale blanket free delivery overnight. Night demand is real, but the current fully loaded unit economics are negative. The free-delivery group orders more frequently, but conversion is not significantly higher and contribution margin is materially worse.

## What's included

- `app.py` — Streamlit dashboard with city, hour-band, week and experiment filters, plus order drill-down.
- `src/prepare_data.py` — repeatable cleaning and cost-allocation pipeline.
- `notebooks/zippto_analysis.ipynb` — analysis walkthrough.
- `sql/answers.sql` — SQL for the 12 business questions.
- `outputs/` — answer tables, quality checks, experiment readout and demand forecast.
- `reports/Zippto_Night_Owl_Analysis.pdf` — full report; CFO memo is page 1.
- `reports/CFO_Memo.md` — standalone one-page decision memo.

## Run locally

1. Download the challenge ZIP and extract the original files into `data/raw/`.
2. Install requirements: `pip install -r requirements.txt`
3. Rebuild processed data: `python src/prepare_data.py`
4. Launch: `streamlit run app.py`

The processed order file is included so the dashboard can open without running the cleaning pipeline first. Raw challenge files are not committed.

## Definitions and choices

- Night means order creation from 00:00 through 03:59:59 IST. 04:00 is day.
- Since launch means 28 September 2026, 00:00 IST onward.
- The base table contains unique, delivered, non-test orders only.
- App timestamps without a timezone suffix are treated as IST. Legacy POS timestamps ending in `Z` are converted from UTC to IST before classifying night/day.
- De-duplication uses `order_id`, not exact row equality. When both app and legacy copies exist, the app record is preferred after normalising timestamps.
- Refund rows are separate negative GMV rows linked by the `-R` suffix. Refunds reduce net GMV and goods contribution and are attributed to the original order's time and city.
- Net revenue = **22% × (GMV − refunds − discount) + delivery fee**.
- Variable contribution = net revenue − rider cost − packaging.
- Night store cost is ₹2,300 per night-enabled store-night. Cost is allocated across orders in that store-night; any zero-order store-night cost remains unallocated and is still deducted. In this dataset all **896** store-nights had orders.

## Experiment method

All assigned users remain in the denominator, including customers with zero night orders. Conversion means at least one delivered night order. Frequency is night orders per assigned user. AOV is measured over night orders. Customer-level Welch intervals are used for conversion, frequency and margin per assigned user; AOV and margin-per-order intervals use customer-cluster bootstrap. City and pre-launch order frequency are checked for randomisation balance.

## AI judgment

AI helped with code scaffolding and reviewing calculations. I validated the outputs against raw row counts, order-key uniqueness, timestamp suffixes, store master data and the store-night ledger. One tempting shortcut was to remove only exact duplicate rows; that would remove 1,133 rows but miss the repeated order IDs with different source or city formatting. The final pipeline de-duplicates by `order_id` and records the decision.

## Limitations

Only eight post-launch weeks are available. The 22% gross margin assumption is applied uniformly. The daytime behaviour comparison is descriptive, not causal. The four-week forecast is a simple trend extrapolation from eight weekly observations and should be treated as directional.
