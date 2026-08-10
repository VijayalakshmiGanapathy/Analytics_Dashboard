# Comparison Analytics Dashboard

The application uses two separate sources:

- `../Data/Batches/<batch>/Comparison Result/Comparison_<Batch>_Run<N>.xlsx` — dynamically discovered comparison results
- `../Data/Static/VR3_Batches.xlsx` — authoritative `Batches` mapping of applicable rules

Comparison workbooks are discovered in `../Data/Batches/<batch>/Comparison Result/`.
The authoritative reference is `../Data/Static/VR3_Batches.xlsx`. Run:

```powershell
python main.py
```

The command builds analytics from `Rule Summary`, keeps `Detailed Report` for
dashboard drill-down only, and writes all artifacts to `../Data/output/`.

- `../Data/output/analytics_dashboard.html` — standalone interactive dashboard
- `../Data/output/consolidated_data.xlsx` — separate `Actual Comparison Results`,
  `Detailed Report`, and `Applicable Rules` worksheets
- `logs/dashboard.log` — processing and validation log

Open the HTML file directly in a modern browser. Filters, chart drill-down, table search/sort/pagination, and filtered CSV export run locally in the browser and require no server.

Selecting a batch restricts the Rule ID filter and all result views to the rules
applicable to that batch. Coverage metrics distinguish rules with results from
`Applicable but No Result`; missing results are never assigned a status.

Run tests with `pytest -v`.
