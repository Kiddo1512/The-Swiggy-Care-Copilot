import numpy as np
import pandas as pd
from .common import PROCESSED
from .data import clean_orders

CATEGORIES={"city_tier":["Metro","Tier-2"],"cuisine_category":["North Indian","South Indian","Biryani","Fast Food","Desserts","Chinese"],"payment_mode":["UPI","Card","Cash on Delivery","Wallet"],"weather":["Clear","Rain"]}

def build_features(df):
    x=df.copy()
    dates=pd.to_datetime(x.order_date)
    x["order_month"]=dates.dt.month
    x["order_dayofweek"]=dates.dt.dayofweek
    x["is_weekend"]=dates.dt.dayofweek.ge(5)
    x["delay_min"]=x.actual_delivery_min-x.promised_eta_min
    x["delay_ratio"]=x.delay_min/x.promised_eta_min
    x["value_per_item"]=x.order_value_inr/x.items_count
    x["distance_band"]=pd.cut(x.delivery_distance_km,[-np.inf,2,5,np.inf],labels=["short","medium","long"]).astype(str)
    x["membership_level_code"]=x.membership_level.map({"Basic":0,"Silver":1,"Gold":2})
    for col, categories in CATEGORIES.items():
        for cat in categories:
            x[f"{col}_{cat}"]=(x[col]==cat).astype(int)
    return x

def main():
    x=build_features(clean_orders(pd.read_csv(PROCESSED/"orders_clean.csv")))
    x.to_csv(PROCESSED/"orders_features.csv",index=False)
    assert not x.isna().any().any()
    print("Features:",x.shape)

if __name__=="__main__": main()
