# Modelling report

## Customer segments
| K | inertia | silhouette |
| --- | --- | --- |
| 2 | 1473.633819 | 0.533694 |
| 3 | 465.906147 | 0.700049 |
| 4 | 362.447989 | 0.582470 |
| 5 | 305.233051 | 0.577652 |
| 6 | 260.350468 | 0.491857 |

K=3 has highest silhouette; inertia decreases as K increases, so silhouette balances compactness and separation rather than choosing the lowest inertia.

| segment | orders_last_90d | avg_order_value_inr | customer_tenure_days | customers | refund_rate | name |
| --- | --- | --- | --- | --- | --- | --- |
| 0 | 2.221311 | 325.948087 | 60.986339 | 366 | 0.114074 | Occasional 0 |
| 1 | 14.004854 | 278.584951 | 704.572816 | 412 | 0.099040 | Frequent 1 |
| 2 | 5.122222 | 740.003704 | 510.992593 | 270 | 0.127778 | High spend 2 |


## Split

| split | negative | positive |
| --- | --- | --- |
| train | 2858 | 342 |
| test | 715 | 85 |


Always-no-refund accuracy: 0.893750. Accuracy hides the minority-class errors; predicting no refunds misses all positive orders.

## Baseline models and five-fold CV

| model | precision | recall | F1 | ROC_AUC | TN | FP | FN | TP | cv_mean | cv_std | train_auc | overfit_gap |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| LogisticRegression | 0.900000 | 0.211765 | 0.342857 | 0.795097 | 713 | 2 | 67 | 18 | 0.765316 | 0.032033 | 0.790624 | 0.025308 |
| RandomForest | 0.941176 | 0.188235 | 0.313725 | 0.735821 | 714 | 1 | 69 | 16 | 0.727748 | 0.017526 | 1.000000 | 0.272252 |
| XGBoost | 0.791667 | 0.223529 | 0.348624 | 0.762633 | 710 | 5 | 66 | 19 | 0.756564 | 0.023324 | 0.900028 | 0.143464 |


Positive train minus CV AUC gaps are potential overfitting indicators; larger gaps are more concerning.

## Tuning

| model | combinations | parameters | cv_mean | precision | recall | F1 | ROC_AUC | TN | FP | FN | TP |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tuned RF | 9 | {'max_depth': 4, 'n_estimators': 150} | 0.759408 | 1.000000 | 0.176471 | 0.300000 | 0.785389 | 715 | 0 | 70 | 15 |
| Tuned XGB | 9 | {'n_estimators': 60, 'max_depth': 2, 'learning_rate': 0.1} | 0.774491 | 0.894737 | 0.200000 | 0.326923 | 0.788885 | 713 | 2 | 68 | 17 |


ROC-AUC measures ranking across thresholds despite imbalance. Tuned XGB selected by training CV score, not test score.

## Cost threshold

| threshold | precision | recall | F1 | ROC_AUC | TN | FP | FN | TP | cost_INR |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0.200000 | 0.392157 | 0.470588 | 0.427807 | 0.788885 | 653 | 62 | 45 | 40 | 6330 |
| 0.300000 | 0.577778 | 0.305882 | 0.400000 | 0.788885 | 696 | 19 | 59 | 26 | 7365 |
| 0.400000 | 0.840000 | 0.247059 | 0.381818 | 0.788885 | 711 | 4 | 64 | 21 | 7740 |
| 0.500000 | 0.894737 | 0.200000 | 0.326923 | 0.788885 | 713 | 2 | 68 | 17 | 8190 |


Selected RISK_THRESHOLD=0.2. Test-set selection is required by the brief but makes reported cost optimistic; validate on new holdout data.

## Regularisation

| penalty | solver | zeros | removed |
| --- | --- | --- | --- |
| l1 | liblinear | 9 | promised_eta_min, delay_ratio, value_per_item, cuisine_category_North Indian, payment_mode_Card, payment_mode_Wallet, distance_band_medium, segment_1, segment_2 |
| l2 | liblinear | 0 |  |


RF OOB accuracy: 0.905000

## Feature importance

| feature | importance | permutation_mean | permutation_std |
| --- | --- | --- | --- |
| delay_ratio | 0.104364 | 0.034638 | 0.012682 |
| delay_min | 0.103280 | 0.026703 | 0.012134 |
| actual_delivery_min | 0.088762 | 0.018981 | 0.006918 |
| value_per_item | 0.054840 | 0.003375 | 0.001977 |
| avg_order_value_inr | 0.054714 | -0.000594 | 0.006350 |
| order_value_inr | 0.054233 | -0.001244 | 0.005175 |
| delivery_distance_km | 0.053554 | -0.005068 | 0.008814 |
| restaurant_rating | 0.052421 | 0.014517 | 0.008149 |
| customer_tenure_days | 0.047210 | -0.000293 | 0.005985 |
| promised_eta_min | 0.046379 | -0.005114 | 0.008377 |


Delay is a plausible driver of refunds. Other variables may reflect spurious synthetic correlations. Nonpositive permutation-mean features are weak or noisy on this holdout: avg_order_value_inr, order_value_inr, delivery_distance_km, customer_tenure_days, promised_eta_min

## Fairness

| group | n | positives | predicted_positive_rate | recall | precision |
| --- | --- | --- | --- | --- | --- |
| Metro | 634 | 67 | 0.111987 | 0.447761 | 0.422535 |
| Tier-2 | 166 | 18 | 0.186747 | 0.555556 | 0.322581 |


| predicted_positive_rate | recall | precision |
| --- | --- | --- |
| 0.074760 | 0.107794 | 0.099955 |


A gap above 0.10 is a review trigger, not a proof of unfairness. For any such gap, collect more minority-group examples and recalibrate using independent validation; small positive counts make results indicative only.