# Source data setup

The original challenge files are not committed to this repository. Keep them locally under `data/raw/` and do not add private or restricted source data to GitHub.

The preparation script expects these exact filenames:

- `orders.csv`
- `stores.csv`
- `experiment_assignment.csv`
- `cost_rider_by_hour.csv`
- `cost_sheet.json`

Run the preparation step from the repository root:

```bash
python src/prepare_data.py
```

The script writes:

- `data/processed/cleaned_orders.csv.gz`
- `data/processed/store_night_costs.csv`

The committed dashboard summaries are stored separately in `outputs/`. The current preparation script does not rebuild those summary tables or the experiment-statistics JSON.

The preparation code expects the source columns documented in the script and checks for required fields before processing. App timestamps without a timezone are treated as IST; timestamps from other source systems are parsed as UTC.
