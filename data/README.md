# Source data

The seven original challenge files are included in this folder:

- `orders (1).csv.gz` — compressed CSV order-level data. Pandas reads it directly with gzip compression.
- `customers.csv` — customer details.
- `stores.csv` — store and city details.
- `riders.csv` — rider details.
- `experiment_assignment.csv` — customer experiment groups.
- `cost_sheet.json` — cost and margin assumptions.
- `cost_rider_by_hour.csv` — hourly rider cost assumptions.

## Rebuild the prepared order-level data

From the repository root, run:

```bash
python src/prepare_data.py
```

The script reads the order, store, experiment and cost files from this folder and writes:

- `data/processed/cleaned_orders.csv.gz`
- `data/processed/store_night_costs.csv`

The dashboard's pre-aggregated tables in `outputs/` are separate committed analysis outputs. This script does not regenerate those summary tables or the experiment-statistics JSON.
