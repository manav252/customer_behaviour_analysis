# Changelog

## 2026-12-12

- Q7 in `customer_analysis.sql` now treats 0 previous purchases as New, matching the pandas segments.
- Customers older than 100 fall into the 55+ age group, non-numeric ages are treated as missing, and `to_sql_table` stores unknown age groups as NULL instead of "nan".
- The dashboard closes its matplotlib figures after drawing them.

## 2026-12-09

- Rows with missing, non-numeric or non-positive purchase amounts are now dropped during loading.
- Added `to_sql_table` so `customer_analysis.sql` runs against the cleaned data, with SQLite tests that compare query results to pandas.
- Moved dashboard aggregations into `src/visualization.py` and added tests for them.
- Replaced deprecated `use_container_width` in the dashboard.
- Added tests for column cleaning, age groups, customer segments and currency formatting.
- CI now caches pip downloads and compiles `app.py`.

## 2026-07-02

- Organized project files into data, src, reports, docs, screenshots, and tests.
- Added reusable data processing and feature engineering helpers.
- Added CI workflow and pytest checks.
- Upgraded README for portfolio presentation.
