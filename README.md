# Zippto Night Owl — late-night order economics

**Business question:** Are midnight-to-4 AM orders building a habit, or burning cash?

This project analyses a 16-week grocery delivery dataset and evaluates the economics of a late-night service window.

## Findings

- **316,981** unique, delivered, non-test orders across all 16 weeks.
- **29,343** night orders since launch, or **16.89%** of post-launch delivered volume.
- Night contribution margin: **₹-24.36 per order**, compared with **₹94.88** during the day.
- Night AOV: **₹475.08**; day AOV: **₹575.30**.
- Night repeat rate: **85.72%**.
- Hyderabad has the weakest city-level night contribution: **₹-54.67 per order**.

**Recommendation:** Do not scale blanket free delivery overnight. The experiment shows more night orders per assigned user, but no statistically significant conversion lift and materially worse contribution margin. Test minimum basket thresholds, a night service fee or targeted incentives.

## Repository contents

- `app.py` — Streamlit dashboard using the committed analysis outputs.
- `src/prepare_data.py` — cleaning and cost-allocation pipeline for the original challenge files.
- `notebooks/zippto_analysis.ipynb` — analysis walkthrough.
- `sql/answers.sql` — SQL patterns for the business questions.
- `outputs/` — answer table, city economics, experiment results, quality reconciliation and demand forecast.
- `reports/CFO_Memo.md` — decision memo.
- `reports/Zippto_Night_Owl_Analysis.pdf` — full analysis report (if downloaded separately, place it in this folder).

## Run the dashboard

1. Install dependencies: `pip install -r requirements.txt`
2. Start the dashboard: `streamlit run app.py`

The dashboard reads the summary CSVs in `outputs/`, which are included in this repository.

## Rebuild the analysis from raw data

The original challenge source files are not included in this public repository. Place them under `data/raw/` using the expected filenames, then run:

```bash
python src/prepare_data.py
```

The source files expected by the pipeline are `orders.csv`, `stores.csv`, `experiment_assignment.csv`, `cost_rider_by_hour.csv` and `cost_sheet.json`.

## Definitions and methodology

- Night means order creation from 00:00 through 03:59:59 IST. 04:00 is day.
- Launch date is 28 September 2026.
- The base analysis table contains unique, delivered, non-test orders.
- App timestamps without a timezone suffix are treated as IST. Legacy POS timestamps ending in `Z` are converted from UTC to IST before classifying night/day.
- De-duplication uses `order_id`; when app and legacy copies exist, the app record is preferred.
- Refund rows are linked to the original order using the `-R` suffix.
- Net revenue = **22% × (GMV − refunds − discount) + delivery fee**.
- Variable contribution = net revenue − rider cost − packaging.
- Night store cost is ₹2,300 per night-enabled store-night, allocated across orders in that store-night.

## Experiment method

All assigned users remain in the denominator, including customers with zero night orders. Frequency is night orders per assigned user. Conversion means at least one delivered night order. AOV is measured over night orders. The analysis checks city and pre-launch order frequency for randomisation balance.

## Limitations

Only eight post-launch weeks are observed. The 22% goods margin assumption is applied uniformly. Daytime behaviour comparisons are descriptive, not causal. The four-week forecast is a simple trend extrapolation from eight weekly observations and should be treated as directional.

## AI use

AI assisted with code scaffolding and review. Analysis choices, business definitions, data-quality checks and recommendations are documented in the project files.
