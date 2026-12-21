# Source data

The seven original Zippto Night Owl v1.1 challenge files are included in this folder:

- `orders.csv` — original order-level CSV (about 340,000 raw rows). This file is stored using Git LFS because it is larger than a normal GitHub file upload.
- `customers.csv` — customer details.
- `stores.csv` — store and city details.
- `riders.csv` — rider details.
- `experiment_assignment.csv` — customer experiment groups.
- `cost_sheet.json` — cost and margin assumptions.
- `cost_rider_by_hour.csv` — hourly rider cost assumptions.

The `orders.csv` file is the original source file from the v1.1 challenge dataset. The older compressed copy is no longer used.

## Rebuild the prepared order-level data

From the repository root, run:

```bash
python src/prepare_data.py
```

The script reads the order, store, experiment and cost files from this folder and writes:

- `data/processed/cleaned_orders.csv.gz`
- `data/processed/store_night_costs.csv`

The dashboard's pre-aggregated tables in `outputs/` are separate committed analysis outputs. This script does not regenerate those summary tables or the experiment-statistics JSON.
