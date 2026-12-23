# EDA findings (unique orders, observed numeric values)

| column | min | Q1 | median | Q3 | max | skew | lower | upper | outliers |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| order_value_inr | 95.000000 | 245.000000 | 311.000000 | 429.000000 | 8874.000000 | 12.593882 | -31.000000 | 705.000000 | 410 |
| delivery_distance_km | 0.400000 | 2.400000 | 3.700000 | 5.400000 | 14.000000 | 1.064878 | -2.100000 | 9.900000 | 105 |
| actual_delivery_min | 13.000000 | 39.000000 | 49.000000 | 59.000000 | 290.000000 | 2.599167 | 9.000000 | 89.000000 | 105 |
| restaurant_rating | 2.500000 | 3.700000 | 4.100000 | 4.400000 | 5.000000 | -0.136829 | 2.650000 | 5.450000 | 12 |


order_value_inr is most skewed by absolute skewness; its asymmetric tail makes the mean less representative than the median.

## Correlation with refund requested

| feature | correlation |
| --- | --- |
| actual_delivery_min | 0.332252 |
| restaurant_rating | -0.122598 |
| order_hour | 0.078369 |
| items_count | 0.050330 |
| avg_order_value_inr | 0.036616 |
| orders_last_90d | -0.036409 |
| customer_tenure_days | -0.017518 |
| delivery_distance_km | 0.016058 |
| promised_eta_min | 0.014324 |
| customer_age | -0.007400 |
| order_value_inr | 0.003169 |


## city_tier

| city_tier | size | refund_rate_percent |
| --- | --- | --- |
| Metro | 3183 | 10.053409 |
| Tier-2 | 817 | 13.096695 |


## payment_mode

| payment_mode | size | refund_rate_percent |
| --- | --- | --- |
| Card | 743 | 10.767160 |
| Cash on Delivery | 694 | 12.103746 |
| UPI | 2157 | 10.060269 |
| Wallet | 406 | 11.330049 |


## weather

| weather | size | refund_rate_percent |
| --- | --- | --- |
| Clear | 3230 | 9.721362 |
| Rain | 770 | 14.675325 |

