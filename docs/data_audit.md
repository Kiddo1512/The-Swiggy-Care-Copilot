# Data audit

Python 3.12.16, NumPy 2.3.5, pandas 2.2.3. Raw shape: (4080, 21); duplicates: 80; unique orders: 4000; distinct customers: 1048; refund requests: 427 (10.675%).

| column | dtype | raw missing | unique missing |
| --- | --- | --- | --- |
| order_id | object | 0 | 0 |
| customer_id | object | 0 | 0 |
| order_date | object | 0 | 0 |
| order_hour | int64 | 0 | 0 |
| city | object | 0 | 0 |
| city_tier | object | 0 | 0 |
| cuisine_category | object | 0 | 0 |
| membership_level | object | 0 | 0 |
| payment_mode | object | 0 | 0 |
| weather | object | 0 | 0 |
| items_count | int64 | 0 | 0 |
| order_value_inr | int64 | 0 | 0 |
| delivery_distance_km | float64 | 0 | 0 |
| promised_eta_min | int64 | 0 | 0 |
| actual_delivery_min | int64 | 0 | 0 |
| restaurant_rating | float64 | 169 | 165 |
| customer_age | float64 | 195 | 189 |
| customer_tenure_days | int64 | 0 | 0 |
| orders_last_90d | int64 | 0 | 0 |
| avg_order_value_inr | int64 | 0 | 0 |
| refund_requested | int64 | 0 | 0 |


| statistic | order_hour | items_count | order_value_inr | delivery_distance_km | promised_eta_min | actual_delivery_min | restaurant_rating | customer_age | customer_tenure_days | orders_last_90d | avg_order_value_inr | refund_requested |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| count | 4080.000000 | 4080.000000 | 4080.000000 | 4080.000000 | 4080.000000 | 4080.000000 | 3911.000000 | 3885.000000 | 4080.000000 | 4080.000000 | 4080.000000 | 4080.000000 |
| mean | 17.283333 | 3.589216 | 397.343873 | 4.132034 | 36.512255 | 50.958333 | 4.084045 | 40.797683 | 557.573529 | 10.912990 | 370.720343 | 0.106863 |
| std | 3.780392 | 1.583620 | 370.399715 | 2.368741 | 9.917178 | 18.839660 | 0.491884 | 13.888690 | 293.421539 | 5.775062 | 184.174252 | 0.308977 |
| min | 10.000000 | 1.000000 | 95.000000 | 0.400000 | 15.000000 | 13.000000 | 2.500000 | 18.000000 | 3.000000 | 1.000000 | 156.000000 | 0.000000 |
| 25% | 14.000000 | 2.000000 | 244.750000 | 2.400000 | 29.000000 | 39.000000 | 3.700000 | 28.000000 | 417.750000 | 5.000000 | 262.000000 | 0.000000 |
| 50% | 18.000000 | 3.000000 | 312.000000 | 3.700000 | 35.000000 | 49.000000 | 4.100000 | 41.000000 | 588.000000 | 13.000000 | 298.500000 | 0.000000 |
| 75% | 20.000000 | 5.000000 | 430.000000 | 5.400000 | 42.000000 | 59.000000 | 4.400000 | 53.000000 | 755.000000 | 15.000000 | 355.000000 | 0.000000 |
| max | 23.000000 | 9.000000 | 8874.000000 | 14.000000 | 80.000000 | 290.000000 | 5.000000 | 65.000000 | 1309.000000 | 22.000000 | 963.000000 | 1.000000 |


Exact duplicates removed, first occurrence retained. Explicit DD-MM-YYYY date parsing. Median restaurant rating 4.1 and median customer age 41.0 were used because medians resist extreme values. IQR flagged 410 orders; retain them because unusual order values can signal risk, not necessarily errors. Final rows 4000, missing 0, duplicate order IDs 0.

Distance bands: 0–2 km short, >2–5 medium, >5 long. Basic=0, Silver=1, Gold=2 preserves loyalty order; alphabetic coding would put Gold before Silver. Scaling belongs in Part B's fitted training pipeline to avoid test leakage. Cleaning and segmentation statistics intentionally use all rows per brief: this is a simplification.
