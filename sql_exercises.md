# SQL Exercises

Setup: `python scripts/load_sqlite.py`, then `sqlite3 data/analytics.db` and
`.read sql/01_window_functions.sql` to create the `sales_lines` view.

1. **Rank customers.** For each country, list the top 5 customers by revenue using `RANK()`.
2. **Gap analysis.** For each customer, find the longest gap (days) between consecutive orders (`LAG`).
3. **Discount impact.** Compare average quantity per line for discount = 0 vs discount > 0, by category.
4. **First-order category.** Which category is most often a customer's *first* purchase? Does it correlate with higher LTV?
5. **Rolling 30-day active customers.** For each date in `daily_sessions`, count distinct customers who ordered in the trailing 30 days (self-join or correlated subquery).
6. **Cohort table in pure SQL.** Reproduce the cohort-month x months-since-first-order retention matrix.

Reference answers for 1-3 are in `solutions/sql_solutions.sql`.
