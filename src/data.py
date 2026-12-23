import platform
import numpy as np
import pandas as pd
from .common import RAW, PROCESSED, table, write_report

def read_orders(path=RAW/"orders.csv"):
    return pd.read_csv(path)

def read_tickets(path=RAW/"tickets.csv"):
    return pd.read_csv(path)

def audit_orders(df):
    return {"shape": df.shape, "data_types": df.dtypes.astype(str).to_dict(),
            "missing_values": df.isna().sum().to_dict(),
            "duplicates": int(df.duplicated().sum()),
            "statistics": df.describe()}

def iqr_bounds(values):
    q1, q3 = values.quantile([.25,.75])
    return q1-1.5*(q3-q1), q3+1.5*(q3-q1)

def clean_orders(df):
    df = df.drop_duplicates(keep="first").copy()
    if not pd.api.types.is_datetime64_any_dtype(df["order_date"]):
        dates = df["order_date"].astype(str)
        df["order_date"] = pd.to_datetime(dates, format="%d-%m-%Y") if dates.str.fullmatch(r"\d{2}-\d{2}-\d{4}").all() else pd.to_datetime(dates, format="%Y-%m-%d")
    for col in ["restaurant_rating", "customer_age"]:
        df[col] = df[col].fillna(df[col].median())
    lo, hi = iqr_bounds(df["order_value_inr"])
    df["is_high_value_order"] = ~df["order_value_inr"].between(lo, hi)
    return df

def main():
    raw = read_orders()
    audit = audit_orders(raw)
    unique = raw.drop_duplicates()
    clean = clean_orders(raw)
    clean.to_csv(PROCESSED/"orders_clean.csv", index=False)
    assert len(clean)==4000 and not clean.isna().any().any() and clean.order_id.is_unique
    cols = pd.DataFrame({"column":raw.columns,"dtype":raw.dtypes.astype(str).values,"raw missing":raw.isna().sum().values,"unique missing":unique.isna().sum().values})
    write_report("data_audit.md", "# Data audit", f"Python {platform.python_version()}, NumPy {np.__version__}, pandas {pd.__version__}. Raw shape: {raw.shape}; duplicates: {audit['duplicates']}; unique orders: {len(clean)}; distinct customers: {clean.customer_id.nunique()}; refund requests: {clean.refund_requested.sum()} ({clean.refund_requested.mean()*100:.3f}%).", table(cols), table(audit["statistics"].reset_index(names="statistic")), f"Exact duplicates removed, first occurrence retained. Explicit DD-MM-YYYY date parsing. Median restaurant rating {unique.restaurant_rating.median()} and median customer age {unique.customer_age.median()} were used because medians resist extreme values. IQR flagged {clean.is_high_value_order.sum()} orders; retain them because unusual order values can signal risk, not necessarily errors. Final rows {len(clean)}, missing {clean.isna().sum().sum()}, duplicate order IDs {clean.order_id.duplicated().sum()}.", "Distance bands: 0–2 km short, >2–5 medium, >5 long. Basic=0, Silver=1, Gold=2 preserves loyalty order; alphabetic coding would put Gold before Silver. Scaling belongs in Part B's fitted training pipeline to avoid test leakage. Cleaning and segmentation statistics intentionally use all rows per brief: this is a simplification.")
    stats=[]
    for col in ["order_value_inr","delivery_distance_km","actual_delivery_min","restaurant_rating"]:
        x=unique[col].dropna()
        lo,hi=iqr_bounds(x)
        stats.append(dict(column=col,min=x.min(),Q1=x.quantile(.25),median=x.median(),Q3=x.quantile(.75),max=x.max(),skew=x.skew(),lower=lo,upper=hi,outliers=int((~x.between(lo,hi)).sum())))
    most=max(stats,key=lambda x:abs(x["skew"]))["column"]
    corr=unique.select_dtypes("number").corr()["refund_requested"].drop("refund_requested").sort_values(key=abs,ascending=False)
    group_tables=[]
    for col in ["city_tier","payment_mode","weather"]:
        g=unique.groupby(col)["refund_requested"].agg(["size","mean"]).reset_index()
        g["refund_rate_percent"]=g.pop("mean")*100
        group_tables.extend([f"## {col}", table(g)])
    write_report("eda_findings.md","# EDA findings (unique orders, observed numeric values)",table(stats),f"{most} is most skewed by absolute skewness; its asymmetric tail makes the mean less representative than the median.", "## Correlation with refund requested",table(corr.rename_axis("feature").rename("correlation").reset_index()), *group_tables)
    print("Cleaned", clean.shape)

if __name__=="__main__":
    main()
