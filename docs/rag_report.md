# Policy retrieval evaluation

Section chunks: 12; fixed 200-character chunks: 15; 384 dimensions. Largest absolute cosine difference over 20 pairs: 3.885780586e-16.

## Fixed chunks (split words/sentences)

| chunk | text |
| --- | --- |
| F02 |  more after the promised ETA, the credit is 100 INR. Credits are added automatically within 24 hours and do not need a request.  ## P02 - Refund Timelines Approved refunds go back to the original paym |
| F03 | ent method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was pl |
| F04 | aced.  ## P03 - Missing or Wrong Items A missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery |


Boundaries break words or sentences and may omit conditions required for correct meaning.

## Retrieval benchmark

| query | expected | section | fixed | keyword | analysis |
| --- | --- | --- | --- | --- | --- |
| My food reached after an hour, do I get anything for the wait? | P01 | P04 (P04) | F05 (P03,P04) | P04 (P04) | Semantic miss: short ambiguous query or overlapping policies. |
| How long until the money is back in my bank account after cancelling? | P02 | P02 (P02) | F03 (P02) | P05 (P05) | Keyword mismatch: paraphrase rather than exact terms.  |
| They forgot to include my raita | P03 | P03 (P03) | F04 (P02,P03) | P01 (P01) | Keyword mismatch: paraphrase rather than exact terms.  |
| The biryani was stone cold and soggy when it arrived | P04 | P04 (P04) | F05 (P03,P04) | P04 (P04) |  |
| Amount debited from my UPI but the order did not go through | P05 | P05 (P05) | F06 (P04,P05) | P02 (P02) | Keyword mismatch: paraphrase rather than exact terms.  |
| Can I pay by cash for a 3000 rupee order? | P06 | P06 (P06) | F08 (P06,P07) | P01 (P01) | Keyword mismatch: paraphrase rather than exact terms.  |
| I changed my mind right after placing the order, any charge? | P07 | P07 (P07) | F09 (P07) | P07 (P07) |  |
| Can I use two coupons together? | P08 | P08 (P08) | F10 (P07,P08) | P01 (P01) | Keyword mismatch: paraphrase rather than exact terms.  |
| I got a new SIM and need to update my registered number | P09 | P09 (P09) | F11 (P08,P09) | P09 (P09) |  |
| The app freezes whenever I open the cart | P10 | P10 (P10) | F13 (P10,P11) | P10 (P10) |  |
| Do Gold members pay delivery fee on small orders? | P11 | P11 (P11) | F08 (P06,P07) | P11 (P11) |  |
| Nobody solved my issue for three days, who do I talk to? | P12 | P03 (P03) | F15 (P12) | P02 (P02) | Semantic miss: short ambiguous query or overlapping policies. |


| method | hit1 | hit1_percent | hit3 | hit3_percent |
| --- | --- | --- | --- | --- |
| section | 10 | 83.333333 | 11 | 91.666667 |
| fixed | 10 | 83.333333 | 11 | 91.666667 |
| keyword | 5 | 41.666667 | 8 | 66.666667 |


MIN_SCORE=0.138175, just above max out-of-scope score 0.138075; minimum in-scope top-1 score 0.276282. Threshold calibrated on the provided examples, not independent validation.

| query | top | score | answer | expected |
| --- | --- | --- | --- | --- |
| My food reached after an hour, do I get anything for the wait? | P04 | 0.445999 | Complaints Complaints about cold, stale, spilled or unhygienic food must be raised within 1 hour of delivery. Verified complaints receive a refund of up to 100 percent of the affected item value and the restaurant is flagged for review. [P04] | P01 |
| How long until the money is back in my bank account after cancelling? | P02 | 0.533959 | Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02] | P02 |
| They forgot to include my raita | P03 | 0.307988 | A missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers. [P03] | P03 |
| The biryani was stone cold and soggy when it arrived | P04 | 0.276282 | Complaints Complaints about cold, stale, spilled or unhygienic food must be raised within 1 hour of delivery. Verified complaints receive a refund of up to 100 percent of the affected item value and the restaurant is flagged for review. [P04] | P04 |
| Amount debited from my UPI but the order did not go through | P05 | 0.519016 | If money is deducted but the order is not confirmed, the amount is reversed automatically within 48 hours. If the reversal has not appeared after 48 hours, the customer should contact care with the transaction reference. [P05] | P05 |
| Can I pay by cash for a 3000 rupee order? | P06 | 0.550656 | Cash on Delivery Rules Cash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option. [P06] | P06 |
| I changed my mind right after placing the order, any charge? | P07 | 0.408788 | An order can be cancelled free of charge within 60 seconds of placing it. After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. Once the order is picked up it cannot be cancelled. [P07] | P07 |
| Can I use two coupons together? | P08 | 0.424650 | Only one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers. [P08] | P08 |
| I got a new SIM and need to update my registered number | P09 | 0.490538 | The registered mobile number can be changed from the account settings after verifying a one-time password sent to the existing number. Accounts locked after repeated failed sign-in attempts are unlocked after identity verification. [P09] | P09 |
| The app freezes whenever I open the cart | P10 | 0.530621 | For crashes, freezing or blank screens, customers should update the app to the latest version and clear its cache. If the problem continues, care logs a technical ticket and shares the ticket number. [P10] | P10 |
| Do Gold members pay delivery fee on small orders? | P11 | 0.662287 | Gold Membership Benefits Gold members get free delivery on orders above 199 INR and priority handling of care tickets. Membership is granted to customers with 12 or more orders in the last 90 days. [P11] | P11 |
| Nobody solved my issue for three days, who do I talk to? | P03 | 0.332236 | A missing or incorrect item must be reported within 2 hours of delivery. Care will either refund the value of the affected item or arrange a replacement delivery, whichever the customer prefers. [P03] | P12 |
| What is the capital of Australia? | P11 | 0.020693 | No policy found for this question. | refuse |
| Recommend a good laptop under 60000 rupees | P10 | 0.138075 | No policy found for this question. | refuse |
| How do I invest in mutual funds? | P02 | 0.046191 | No policy found for this question. | refuse |


Correct cited policies: 10/12; out-of-scope refusals: 3/3; wrong in-scope refusals: 0.

## RAG versus fine-tuning
Policies change often.
Retrieval updates the source without retraining.
Citations make claims auditable.
A new handbook requires rebuilding embeddings.
Fixed chunks can omit conditions.
Retrieval alone cannot estimate refund probability.
A supervised classifier learns relationships from labelled orders.
The mock is deterministic, not a general-purpose language model.
