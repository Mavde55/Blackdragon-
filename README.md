# Data dictionary

All data is **synthetic**, produced by `scripts/generate_data.py` (seed 42, reproducible). It deliberately contains data-quality problems for you to find.

## raw/customers.csv (3,000 rows)
| column | description |
|---|---|
| customer_id | `C00001`-style key |
| signup_date | account creation date |
| country | KE/UG/TZ/NG/ZA (some lowercase - inconsistent casing) |
| channel | organic, paid_search, social, referral, email |
| age | years; ~4% missing |

## raw/products.csv (60 rows)
product_id, product_name, category (Electronics, Home, Beauty, Sports, Books), unit_price, unit_cost

## raw/orders.csv (~23.5k order lines)
order_id, customer_id, order_date (string), product_id, quantity, discount (0-0.2).
Known issues: 60 exact duplicate rows, 40 negative quantities (returns), 15 lines with an unknown customer (`C99999`), dates stored as text.

## raw/ab_test.csv (8,000 users)
user_id, variant (control/treatment), device (mobile/desktop), converted (0/1), revenue.
The treatment has a real lift, concentrated on mobile.

## raw/daily_sessions.csv (731 days)
date, sessions. Trend + weekly + yearly seasonality, with 6 injected outliers.

## processed/ (created by lessons, git-ignored)
orders_clean.csv, rfm_segments.csv
