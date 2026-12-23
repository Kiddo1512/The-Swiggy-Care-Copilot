# Ticket classification report

| original | clean | preprocessed |
| --- | --- | --- |
| I was promised a refund but nothing has come back to my account, very disappointed!!! | i was promised a refund but nothing has come back to my account very disappointed | promis refund come account disappoint |
| GOT PANEER INSTEAD OF CHICKEN, WRONG ITEM DELIVERED, THIS IS URGENT | got paneer instead of chicken wrong item delivered this is urgent | got paneer instead chicken wrong item deliv urgent |
| CARD WAS CHARGED AND THE APP SAYS PAYMENT PENDING, THIS IS URGENT | card was charged and the app says payment pending this is urgent | card charg app say payment pend urgent |
| incomplete order delivered, the raita is absent https://help.example.com/t/6474 | incomplete order delivered the raita is absent | incomplet order deliv raita absent |
| order delayed by almost an hour, nobody is updating me, thanks | order delayed by almost an hour nobody is updating me thanks | order delay hour updat thank |


Porter stemming reduces vocabulary without a downloaded dictionary: waiting→wait (lemma wait), delivery→deliveri (lemma delivery), supposed→suppos (lemma suppose), freezing→freez (lemma freeze). Retain not/no/never to preserve negation.

| matrix | shape | vocabulary | zero_percent |
| --- | --- | --- | --- |
| BOW | (900, 173) | 173 | 95.992293 |
| TF-IDF | (900, 173) | 173 | 95.992293 |


Manual TF-IDF: refund in ticket 0: TF=1/5; IDF=ln(900/129); product=0.38851647.

| term | tfidf |
| --- | --- |
| come | 0.716704 |
| promis | 0.562682 |
| account | 0.522548 |
| disappoint | 0.507943 |
| refund | 0.388516 |


| category | count |
| --- | --- |
| refund_status | 150 |
| wrong_or_missing_item | 150 |
| payment_failure | 150 |
| late_delivery | 150 |
| app_or_account | 150 |
| food_quality | 150 |


## TF-IDF macro-F1=0.955441

| class | precision | recall | f1-score | support |
| --- | --- | --- | --- | --- |
| app_or_account | 0.933333 | 0.933333 | 0.933333 | 30.000000 |
| food_quality | 1.000000 | 0.966667 | 0.983051 | 30.000000 |
| late_delivery | 0.935484 | 0.966667 | 0.950820 | 30.000000 |
| payment_failure | 0.937500 | 1.000000 | 0.967742 | 30.000000 |
| refund_status | 0.964286 | 0.900000 | 0.931034 | 30.000000 |
| wrong_or_missing_item | 0.966667 | 0.966667 | 0.966667 | 30.000000 |
| accuracy | 0.955556 | 0.955556 | 0.955556 | 0.955556 |
| macro avg | 0.956212 | 0.955556 | 0.955441 | 180.000000 |
| weighted avg | 0.956212 | 0.955556 | 0.955441 | 180.000000 |


| true/predicted | app_or_account | food_quality | late_delivery | payment_failure | refund_status | wrong_or_missing_item |
| --- | --- | --- | --- | --- | --- | --- |
| app_or_account | 28 | 0 | 1 | 1 | 0 | 0 |
| food_quality | 0 | 29 | 0 | 0 | 1 | 0 |
| late_delivery | 1 | 0 | 29 | 0 | 0 | 0 |
| payment_failure | 0 | 0 | 0 | 30 | 0 | 0 |
| refund_status | 1 | 0 | 0 | 1 | 27 | 1 |
| wrong_or_missing_item | 0 | 0 | 1 | 0 | 0 | 29 |


## MLP macro-F1=0.977866

384→128→6, ReLU, dropout .2 and weight decay limit overfitting. Adam lr=.005; cross-entropy on logits; full-batch 100 epochs.

| epoch | loss |
| --- | --- |
| 10 | 1.087775 |
| 20 | 0.309547 |
| 30 | 0.124738 |
| 40 | 0.073500 |
| 50 | 0.042777 |
| 60 | 0.037765 |
| 70 | 0.029484 |
| 80 | 0.022912 |
| 90 | 0.019793 |
| 100 | 0.016025 |


| class | precision | recall | f1-score | support |
| --- | --- | --- | --- | --- |
| app_or_account | 0.935484 | 0.966667 | 0.950820 | 30.000000 |
| food_quality | 1.000000 | 0.966667 | 0.983051 | 30.000000 |
| late_delivery | 1.000000 | 0.966667 | 0.983051 | 30.000000 |
| payment_failure | 0.967742 | 1.000000 | 0.983607 | 30.000000 |
| refund_status | 0.966667 | 0.966667 | 0.966667 | 30.000000 |
| wrong_or_missing_item | 1.000000 | 1.000000 | 1.000000 | 30.000000 |
| accuracy | 0.977778 | 0.977778 | 0.977778 | 0.977778 |
| macro avg | 0.978315 | 0.977778 | 0.977866 | 180.000000 |
| weighted avg | 0.978315 | 0.977778 | 0.977866 | 180.000000 |


| true/predicted | app_or_account | food_quality | late_delivery | payment_failure | refund_status | wrong_or_missing_item |
| --- | --- | --- | --- | --- | --- | --- |
| app_or_account | 29 | 0 | 0 | 1 | 0 | 0 |
| food_quality | 0 | 29 | 0 | 0 | 1 | 0 |
| late_delivery | 1 | 0 | 29 | 0 | 0 | 0 |
| payment_failure | 0 | 0 | 0 | 30 | 0 | 0 |
| refund_status | 1 | 0 | 0 | 0 | 29 | 0 |
| wrong_or_missing_item | 0 | 0 | 0 | 0 | 0 | 30 |


MLP train F1 1.000000 vs test 0.977866. A large gap suggests overfitting even when loss falls.

| class | TF-IDF F1 | MLP F1 |
| --- | --- | --- |
| app_or_account | 0.933333 | 0.950820 |
| food_quality | 0.983051 | 0.983051 |
| late_delivery | 0.950820 | 0.983051 |
| payment_failure | 0.967742 | 0.983607 |
| refund_status | 0.931034 | 0.966667 |
| wrong_or_missing_item | 0.966667 | 1.000000 |


Routing uses MLP, selected using test macro-F1 as required; this reuses the test set, so the routing estimate needs independent validation.

| classifier | text | true | predicted | cause |
| --- | --- | --- | --- | --- |
| MLP | cancelled my order last week and the money has not returned, also the app crashes every time I open the cart, thanks order #ORD000755 @support #worstservice | refund_status | app_or_account | Second distracting complaint |
| MLP | The food was cold and tasted stale when it arrived, also i was promised a refund but nothing has come back to my account, this is urgent!!! | food_quality | refund_status | Second distracting complaint |
| MLP | the delivery partner is taking forever and the tracker is stuck, also the promo code field does not load and the screen goes blank | late_delivery | app_or_account | Second distracting complaint |
| MLP | unable to update my delivery address in the application, also the wallet payment did not go through yet money is gone order #ORD001761 | app_or_account | payment_failure | Second distracting complaint |
| TF-IDF | Cancelled my order last week and the money has not returned, also they packed the wrong item and forgot the extra side, this is urgent!!! | refund_status | wrong_or_missing_item | Second distracting complaint |
| TF-IDF | refund shows processed but I have not received it in my bank, also transaction declined error but balance reduced, thanks | refund_status | payment_failure | Second distracting complaint |
| TF-IDF | MY COLD COFFEE WAS NOT IN THE PACKAGE AT ALL, ALSO THE DELIVERY PARTNER IS TAKING FOREVER AND THE TRACKER IS STUCK order #ORD000288 @support #worstservice | wrong_or_missing_item | late_delivery | Second distracting complaint |
| TF-IDF | kyc verification is stuck and I cannot continue, also the delivery partner is taking forever and the tracker is stuck | app_or_account | late_delivery | Second distracting complaint |


Smoke routing check: ('late_delivery', 0.9994163513183594)
