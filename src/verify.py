"""Smoke checks against the supplied assessment dataset and generated artifacts."""
import re
import pandas as pd
from .common import RAW,PROCESSED,MODELS,DOCS
from .data import read_orders,clean_orders
from .features import build_features
from .predict import predict_one,predict_batch,load_model
from .text import clean_text,classify_ticket
from .rag import retrieve,section_chunker
from .llm import answer,REFUSAL
from .agent import run_agent
from .memory import Memory

def main():
    raw=read_orders(); c=clean_orders(raw)
    assert raw.shape==(4080,21) and len(c)==4000 and c.order_id.is_unique and not c.isna().any().any()
    f=build_features(c)
    assert f.distance_band.notna().all()
    assert set(f.membership_level_code)=={0,1,2}
    for v in ["v1","v2"]: assert load_model(v)
    batch=predict_batch(PROCESSED/"orders_clean.csv",PROCESSED/"batch_predictions.csv")
    rows=pd.read_csv(PROCESSED/"orders_clean.csv").head(20).to_dict("records")
    assert max(abs(predict_one(row)-p) for row,p in zip(rows,batch.probability))<=1e-9
    for rawtext in pd.read_csv(RAW/"tickets.csv").ticket_text:
        assert re.fullmatch(r"[a-z ]*",clean_text(rawtext))
    assert classify_ticket("my order has not arrived and it is late")[0]=="late_delivery"
    assert len(section_chunker((RAW/"policies.md").read_text()))==12
    result=retrieve("How long does a card refund take?")
    assert len(result)==3 and result[0]["score"]>=result[1]["score"]>=result[2]["score"]
    assert answer("What is the capital of Australia?")==REFUSAL
    s=Memory()
    assert not run_agent(" ",s)["trace"]
    assert not run_agent("Where is ORD00026?",s)["trace"]
    missing=run_agent("ORD999999 never reached me",s)
    assert [t["action"] for t in missing["trace"]]==["get_order_details"]
    r=run_agent("ORD000266 arrived late",s)
    assert "104" in r["answer"] and "INR 100" in r["answer"]
    r=run_agent("Will I get compensation?",s)
    assert "ORD000266" in r["answer"] and "INR 100" in r["answer"]
    assert r["memory"]["buffer_tokens"]<=150
    print("All smoke checks passed")
if __name__=="__main__":main()
