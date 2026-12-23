# API request log

Start server: `python -m uvicorn app:app --host 127.0.0.1 --port 8000`

### /predict-risk request 1: HTTP 200, 412.031 ms

Request:
```json
{
  "order_id": "ORD001627",
  "customer_id": "C0878",
  "order_date": "2026-03-16",
  "order_hour": 22,
  "city": "Mumbai",
  "city_tier": "Metro",
  "cuisine_category": "Biryani",
  "membership_level": "Silver",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 4,
  "order_value_inr": 864,
  "delivery_distance_km": 3.0,
  "promised_eta_min": 33,
  "actual_delivery_min": 57,
  "restaurant_rating": 3.4,
  "customer_age": 29.0,
  "customer_tenure_days": 654,
  "orders_last_90d": 4,
  "avg_order_value_inr": 766,
  "is_high_value_order": true
}
```

Response:
```json
{
  "probability": 0.27346962690353394,
  "threshold": 0.2,
  "risk_flag": true
}
```

### /predict-risk request 2: HTTP 200, 103.254 ms

Request:
```json
{
  "order_id": "ORD001259",
  "customer_id": "C0788",
  "order_date": "2026-06-17",
  "order_hour": 14,
  "city": "Jaipur",
  "city_tier": "Tier-2",
  "cuisine_category": "North Indian",
  "membership_level": "Gold",
  "payment_mode": "UPI",
  "weather": "Clear",
  "items_count": 4,
  "order_value_inr": 276,
  "delivery_distance_km": 6.5,
  "promised_eta_min": 44,
  "actual_delivery_min": 55,
  "restaurant_rating": 4.1,
  "customer_age": 21.0,
  "customer_tenure_days": 633,
  "orders_last_90d": 21,
  "avg_order_value_inr": 337,
  "is_high_value_order": false
}
```

Response:
```json
{
  "probability": 0.0400310754776001,
  "threshold": 0.2,
  "risk_flag": false
}
```

### /predict-risk request 3: HTTP 422, 1.182 ms

Request:
```json
{
  "order_id": "wrong"
}
```

Response:
```json
{
  "detail": [
    {
      "type": "string_pattern_mismatch",
      "loc": [
        "body",
        "order_id"
      ],
      "msg": "String should match pattern '^ORD\\d{6}$'",
      "input": "wrong",
      "ctx": {
        "pattern": "^ORD\\d{6}$"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "customer_id"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "wrong"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "order_date"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "wrong"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "order_hour"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "wrong"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "city"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "wrong"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "city_tier"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "wrong"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "cuisine_category"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "wrong"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "membership_level"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "wrong"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "payment_mode"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "wrong"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "weather"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "wrong"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "items_count"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "wrong"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "order_value_inr"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "wrong"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "delivery_distance_km"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "wrong"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "promised_eta_min"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "wrong"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "actual_delivery_min"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "wrong"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "restaurant_rating"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "wrong"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "customer_age"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "wrong"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "customer_tenure_days"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "wrong"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "orders_last_90d"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "wrong"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "avg_order_value_inr"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "wrong"
      }
    },
    {
      "type": "missing",
      "loc": [
        "body",
        "is_high_value_order"
      ],
      "msg": "Field required",
      "input": {
        "order_id": "wrong"
      }
    }
  ]
}
```

### /triage request 1: HTTP 200, 13084.856 ms

Request:
```json
{
  "text": "my order has not arrived and it is late"
}
```

Response:
```json
{
  "category": "late_delivery",
  "confidence": 0.9994163513183594
}
```

### /triage request 2: HTTP 200, 1814.795 ms

Request:
```json
{
  "text": "my card was charged but payment failed"
}
```

Response:
```json
{
  "category": "payment_failure",
  "confidence": 0.9989053010940552
}
```

### /triage request 3: HTTP 422, 1.121 ms

Request:
```json
{
  "text": ""
}
```

Response:
```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": [
        "body",
        "text"
      ],
      "msg": "String should have at least 1 character",
      "input": "",
      "ctx": {
        "min_length": 1
      }
    }
  ]
}
```

### /ask request 1: HTTP 200, 3740.010 ms

Request:
```json
{
  "message": "ORD000266 was delivered so late, what do I get?",
  "session_id": "test"
}
```

Response:
```json
{
  "answer": "Order ORD000266: delivery delay 104 minutes; compensation INR 100. [P01]",
  "trace": [
    {
      "thought": "An explicit or remembered order ID requires lookup.",
      "action": "get_order_details",
      "action_input": "ORD000266",
      "observation": {
        "order_id": "ORD000266",
        "city": "Bengaluru",
        "payment_mode": "UPI",
        "promised_eta_min": 30,
        "actual_delivery_min": 134,
        "order_value_inr": 406,
        "membership_level": "Gold",
        "delay_min": 104
      }
    },
    {
      "thought": "Calculate P01 compensation for the order.",
      "action": "check_delay_compensation",
      "action_input": "ORD000266",
      "observation": {
        "order_id": "ORD000266",
        "delay_min": 104,
        "compensation_inr": 100,
        "policy_id": "P01"
      }
    },
    {
      "thought": "Flag refund risk for human review, not rejection.",
      "action": "predict_refund_risk",
      "action_input": "ORD000266",
      "observation": {
        "order_id": "ORD000266",
        "probability": 0.8010795712471008,
        "threshold": 0.2,
        "risk_flag": true
      }
    }
  ],
  "memory": {
    "buffer_tokens": 19,
    "older_dropped": false,
    "recalled": []
  },
  "category": "wrong_or_missing_item"
}
```

### /ask request 2: HTTP 200, 5402.303 ms

Request:
```json
{
  "message": "Will I get compensation for it?",
  "session_id": "test"
}
```

Response:
```json
{
  "answer": "Order ORD000266: delivery delay 104 minutes; compensation INR 100. [P01]",
  "trace": [
    {
      "thought": "An explicit or remembered order ID requires lookup.",
      "action": "get_order_details",
      "action_input": "ORD000266",
      "observation": {
        "order_id": "ORD000266",
        "city": "Bengaluru",
        "payment_mode": "UPI",
        "promised_eta_min": 30,
        "actual_delivery_min": 134,
        "order_value_inr": 406,
        "membership_level": "Gold",
        "delay_min": 104
      }
    },
    {
      "thought": "Calculate P01 compensation for the order.",
      "action": "check_delay_compensation",
      "action_input": "ORD000266",
      "observation": {
        "order_id": "ORD000266",
        "delay_min": 104,
        "compensation_inr": 100,
        "policy_id": "P01"
      }
    },
    {
      "thought": "Flag refund risk for human review, not rejection.",
      "action": "predict_refund_risk",
      "action_input": "ORD000266",
      "observation": {
        "order_id": "ORD000266",
        "probability": 0.8010795712471008,
        "threshold": 0.2,
        "risk_flag": true
      }
    }
  ],
  "memory": {
    "buffer_tokens": 35,
    "older_dropped": false,
    "recalled": [
      {
        "turn": 1,
        "text": "ORD000266 was delivered so late, what do I get?",
        "score": 0.21228670571902328
      }
    ]
  },
  "category": "refund_status"
}
```

### /ask request 3: HTTP 422, 1.016 ms

Request:
```json
{
  "message": "",
  "session_id": "test"
}
```

Response:
```json
{
  "detail": [
    {
      "type": "string_too_short",
      "loc": [
        "body",
        "message"
      ],
      "msg": "String should have at least 1 character",
      "input": "",
      "ctx": {
        "min_length": 1
      }
    }
  ]
}
```

## Batch versus real-time

| mode | orders | total_ms | per_order_ms |
| --- | --- | --- | --- |
| 100 online calls | 100 | 11276.554508 | 112.765545 |
| batch | 4000 | 244.071558 | 0.061018 |


Maximum probability difference for first 20 records: 0. Batch scores nightly orders for proactive review. Single prediction supports an immediate chat response. Batch shares preprocessing overhead; online calls prioritize individual latency.
