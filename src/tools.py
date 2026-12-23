import re
from functools import lru_cache
import pandas as pd
from .common import PROCESSED
from .predict import predict_one,load_model
from .rag import retrieve

@lru_cache(maxsize=1)
def _orders():
    return pd.read_csv(PROCESSED/"orders_clean.csv").set_index("order_id",drop=False)

def _order(order_id):
    if not isinstance(order_id,str) or not re.fullmatch(r"ORD\d{6}",order_id):
        return {"error":"Malformed order ID; use ORD followed by exactly six digits."}
    if order_id not in _orders().index: return {"error":"Order not found."}
    return _orders().loc[order_id].to_dict()

def get_order_details(order_id):
    """Look up an existing order, retaining only care-relevant information."""
    row=_order(order_id)
    if "error" in row: return row
    out={key:row[key] for key in ["order_id","city","payment_mode","promised_eta_min","actual_delivery_min","order_value_inr","membership_level"]}
    out["delay_min"]=out["actual_delivery_min"]-out["promised_eta_min"]
    return out

def check_delay_compensation(order_id):
    """Calculate exact P01 wallet compensation with boundary checks."""
    row=get_order_details(order_id)
    if "error" in row: return row
    delay=row["delay_min"]
    return {"order_id":order_id,"delay_min":delay,"compensation_inr":100 if delay>=60 else 50 if delay>=30 else 0,"policy_id":"P01"}

def predict_refund_risk(order_id):
    """Predict refund request probability; no automatic rejection."""
    row=_order(order_id)
    if "error" in row: return row
    p=predict_one(row)
    t=load_model()["threshold"]
    return {"order_id":order_id,"probability":p,"threshold":t,"risk_flag":bool(p>=t)}

def search_policy(query):
    """Retrieve three relevant policy chunks with similarity."""
    return {"results":retrieve(query,k=3)}
