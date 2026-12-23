"""Run after starting uvicorn in a separate terminal."""
import json
from time import perf_counter
import httpx
import pandas as pd
from .common import PROCESSED,table,write_report
from .predict import predict_one,predict_batch

def main():
    df=pd.read_csv(PROCESSED/"orders_clean.csv").drop(columns=["refund_requested"])
    examples=df.head(2).to_dict("records")
    samples={
        "/predict-risk":[*examples,{"order_id":"wrong"}],
        "/triage":[{"text":"my order has not arrived and it is late"},{"text":"my card was charged but payment failed"},{"text":""}],
        "/ask":[{"message":"ORD000266 was delivered so late, what do I get?","session_id":"test"},{"message":"Will I get compensation for it?","session_id":"test"},{"message":"","session_id":"test"}]}
    logs=[]
    with httpx.Client(base_url="http://127.0.0.1:8000",timeout=120,trust_env=False) as client:
        assert client.get("/health").status_code==200
        for ep, requests in samples.items():
            for i,payload in enumerate(requests):
                t=perf_counter()
                response=client.post(ep,json=payload)
                ms=(perf_counter()-t)*1000
                logs.append(f"### {ep} request {i+1}: HTTP {response.status_code}, {ms:.3f} ms\n\nRequest:\n```json\n{json.dumps(payload,indent=2)}\n```\n\nResponse:\n```json\n{json.dumps(response.json(),indent=2)}\n```")
                assert response.is_success if i<2 else 400<=response.status_code<500
    rows=df.head(100).to_dict("records")
    t=perf_counter(); individual=[predict_one(row) for row in rows]; single_ms=(perf_counter()-t)*1000
    t=perf_counter(); batch=predict_batch(PROCESSED/"orders_clean.csv",PROCESSED/"batch_predictions.csv"); batch_ms=(perf_counter()-t)*1000
    delta=max(abs(batch.probability.iloc[i]-individual[i]) for i in range(20))
    assert delta<=1e-9,delta
    write_report("api_log.md","# API request log","Start server: `python -m uvicorn app:app --host 127.0.0.1 --port 8000`",*logs, "## Batch versus real-time",table([{"mode":"100 online calls","orders":100,"total_ms":single_ms,"per_order_ms":single_ms/100},{"mode":"batch","orders":len(batch),"total_ms":batch_ms,"per_order_ms":batch_ms/len(batch)}]),f"Maximum probability difference for first 20 records: {delta:.12g}. Batch scores nightly orders for proactive review. Single prediction supports an immediate chat response. Batch shares preprocessing overhead; online calls prioritize individual latency.")
    print("API tests and prediction agreement passed")
if __name__=="__main__": main()
