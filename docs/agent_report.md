# Care agent

| condition | action |
| --- | --- |
| Malformed or empty | Reject, no tools |
| Valid order | Lookup; stop if missing; otherwise compensate and predict |
| Remembered order + compensation request | Same order tools |
| Personal facts / earlier question | Key facts or vector recall as first MEMORY chunk |
| Other policy question | Semantic search; threshold; cite policy |


## Scripted 12-turn transcript

| turn | user | answer | tools | tokens | older_dropped | recall |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Hi, I am Aarav from Pune. | Hello Aarav! How can I help you? [MEMORY] |  | 14 | False | [] |
| 2 | My order ORD000266 was very late. | Order ORD000266: delivery delay 104 minutes; compensation INR 100. [P01] | get_order_details, check_delay_compensation, predict_refund_risk | 30 | False | [{'turn': 1, 'text': 'Hi, I am Aarav from Pune.', 'score': 0.15235058032618434}] |
| 3 | Will I get any compensation for it? | Order ORD000266: delivery delay 104 minutes; compensation INR 100. [P01] | get_order_details, check_delay_compensation, predict_refund_risk | 47 | False | [{'turn': 2, 'text': 'My order ORD000266 was very late.', 'score': 0.11316138107681725}, {'turn': 1, 'text': 'Hi, I am Aarav from Pune.', 'score': 0.04513595733734658}] |
| 4 | Also what is the refund timeline for UPI? | Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02] | search_policy | 100 | False | [{'turn': 2, 'text': 'My order ORD000266 was very late.', 'score': 0.2706969078560067}, {'turn': 3, 'text': 'Will I get any compensation for it?', 'score': 0.21778777532838853}] |
| 5 | Can I use two promo codes next time? | Only one promo code can be applied to an order. Expired or minimum-value-not-met codes are rejected at checkout. Discounts are not combinable with wallet cashback offers. [P08] | search_policy | 135 | False | [{'turn': 2, 'text': 'My order ORD000266 was very late.', 'score': 0.23985996668142487}, {'turn': 3, 'text': 'Will I get any compensation for it?', 'score': 0.153262210028824}] |
| 6 | How do I change my registered mobile number? | The registered mobile number can be changed from the account settings after verifying a one-time password sent to the existing number. Accounts locked after repeated failed sign-in attempts are unlocked after identity verification. [P09] | search_policy | 147 | True | [{'turn': 5, 'text': 'Can I use two promo codes next time?', 'score': 0.22029797198298953}, {'turn': 2, 'text': 'My order ORD000266 was very late.', 'score': 0.1347276641250835}] |
| 7 | Do Gold members get free delivery? | Gold Membership Benefits Gold members get free delivery on orders above 199 INR and priority handling of care tickets. Membership is granted to customers with 12 or more orders in the last 90 days. [P11] | search_policy | 118 | True | [{'turn': 2, 'text': 'My order ORD000266 was very late.', 'score': 0.19211927452791772}, {'turn': 3, 'text': 'Will I get any compensation for it?', 'score': 0.18787271764846938}] |
| 8 | The app freezes on the cart page. | For crashes, freezing or blank screens, customers should update the app to the latest version and clear its cache. If the problem continues, care logs a technical ticket and shares the ticket number. [P10] | search_policy | 124 | True | [{'turn': 2, 'text': 'My order ORD000266 was very late.', 'score': 0.1881715992716582}, {'turn': 7, 'text': 'Do Gold members get free delivery?', 'score': 0.12960512881908354}] |
| 9 | What is the cancellation fee after the restaurant accepts? | An order can be cancelled free of charge within 60 seconds of placing it. After the restaurant accepts the order, a cancellation fee equal to 50 percent of the order value applies. Once the order is picked up it cannot be cancelled. [P07] | search_policy | 134 | True | [{'turn': 4, 'text': 'Also what is the refund timeline for UPI?', 'score': 0.324125087967721}, {'turn': 7, 'text': 'Do Gold members get free delivery?', 'score': 0.3065081752209281}] |
| 10 | Is Cash on Delivery allowed for a 2500 rupee order? | Cash on Delivery Rules Cash on Delivery is available only for orders up to 2000 INR. Orders above 2000 INR must be paid online. Customers with repeated refused deliveries may lose the cash option. [P06] | search_policy | 138 | True | [{'turn': 7, 'text': 'Do Gold members get free delivery?', 'score': 0.41997230037398176}, {'turn': 9, 'text': 'What is the cancellation fee after the restaurant accepts?', 'score': 0.2302501986493316}] |
| 11 | Remind me which order I complained about and what is my name? | Your name is Aarav. You complained about order ORD000266. [MEMORY] |  | 119 | True | [{'turn': 2, 'text': 'My order ORD000266 was very late.', 'score': 0.4921573385796351}, {'turn': 3, 'text': 'Will I get any compensation for it?', 'score': 0.18800047366885322}] |
| 12 | What did I ask earlier about changing my number? | Earlier, in turn 6, you asked: How do I change my registered mobile number? (similarity 0.5552). [MEMORY] |  | 145 | True | [{'turn': 6, 'text': 'How do I change my registered mobile number?', 'score': 0.5552092363172622}, {'turn': 11, 'text': 'Remind me which order I complained about and what is my name?', 'score': 0.3058990000372107}] |


## Eight single-message scenarios

| scenario | message | tools | delay | compensation | expected_delay | expected_INR | match | answer |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | ORD000266 was delivered so late, what do I get? | ['get_order_details', 'check_delay_compensation', 'predict_refund_risk'] | 104.000000 | 100.000000 | 104.000000 | 100.000000 | True | Order ORD000266: delivery delay 104 minutes; compensation INR 100. [P01] |
| 2 | Order ORD000047 arrived late | ['get_order_details', 'check_delay_compensation', 'predict_refund_risk'] | 58.000000 | 50.000000 | 58.000000 | 50.000000 | True | Order ORD000047: delivery delay 58 minutes; compensation INR 50. [P01] |
| 3 | ORD000009 reached after a long wait | ['get_order_details', 'check_delay_compensation', 'predict_refund_risk'] | 30.000000 | 50.000000 | 30.000000 | 50.000000 | True | Order ORD000009: delivery delay 30 minutes; compensation INR 50. [P01] |
| 4 | ORD000001 was a bit late | ['get_order_details', 'check_delay_compensation', 'predict_refund_risk'] | 29.000000 | 0.000000 | 29.000000 | 0.000000 | True | Order ORD000001: delivery delay 29 minutes; compensation INR 0. [P01] |
| 5 | ORD000002 was fine, just checking the status | ['get_order_details', 'check_delay_compensation', 'predict_refund_risk'] | 8.000000 | 0.000000 | 8.000000 | 0.000000 | True | Order ORD000002: delivery delay 8 minutes; compensation INR 0. [P01] |
| 6 | ORD999999 never reached me | ['get_order_details'] | nan | nan | nan | nan | True | Sorry, order not found. Please check the ID. |
| 7 | Where is ORD00026? | [] | nan | nan | nan | nan | True | Sorry, that order ID is malformed. Please use ORD followed by six digits. |
| 8 | How long does a card refund take? | ['search_policy'] | nan | nan | nan | nan | True | Approved refunds go back to the original payment method. Wallet refunds are instant, UPI refunds take 2 to 3 business days, and card refunds take 5 to 7 business days. Refund timelines start when the refund is approved, not when the order was placed. [P02] |


Empty input: {'answer': 'Please provide a non-empty message.', 'trace': [], 'memory': {'buffer_tokens': 0, 'older_dropped': False, 'recalled': []}}

## Single versus multiple agents
A single agent is sufficient for predictable local workflows.
Routing is explicit and testable.
Tool results are structured.
Separate agents add handoff and failure complexity.
At larger scale, a triage agent could classify tickets and pass category plus text to a policy agent.
An order agent could resolve ID and pass verified details to a compensation agent.
A human-review agent would receive risk and evidence, never reject automatically.
