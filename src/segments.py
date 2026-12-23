import joblib
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler
from .common import PROCESSED, MODELS, DOCS, table, SEED

SEG_COLS=["orders_last_90d","avg_order_value_inr","customer_tenure_days"]

def main():
    orders=pd.read_csv(PROCESSED/"orders_features.csv")
    cust=orders.groupby("customer_id",as_index=False)[SEG_COLS].mean()
    scaler=StandardScaler()
    X=scaler.fit_transform(cust[SEG_COLS])
    scores=[]
    for k in range(2,7):
        km=KMeans(n_clusters=k,random_state=SEED,n_init=10).fit(X)
        scores.append({"K":k,"inertia":km.inertia_,"silhouette":silhouette_score(X,km.labels_)})
    k=max(scores,key=lambda row:row["silhouette"])["K"]
    km=KMeans(n_clusters=k,random_state=SEED,n_init=10).fit(X)
    cust["segment"]=km.labels_
    profiles=cust.groupby("segment")[SEG_COLS].mean()
    names={}
    for label, row in profiles.iterrows():
        desc="High spend" if row.avg_order_value_inr>500 else ("Frequent" if row.orders_last_90d>=8 else "Occasional")
        names[int(label)]=f"{desc} {label}"
    joined=orders.merge(cust[["customer_id","segment"]],on="customer_id",validate="many_to_one")
    profile=profiles.assign(customers=cust.groupby("segment").size(),refund_rate=joined.groupby("segment").refund_requested.mean(),name=pd.Series(names)).reset_index()
    cust[["customer_id","segment"]].to_csv(PROCESSED/"customer_segments.csv",index=False)
    joined.to_csv(PROCESSED/"orders_model.csv",index=False)
    joblib.dump({"scaler":scaler,"kmeans":km,"names":names},MODELS/"segmenter.pkl")
    (DOCS/"modelling_report.md").write_text("# Modelling report\n\n## Customer segments\n"+table(scores)+f"\nK={k} has highest silhouette; inertia decreases as K increases, so silhouette balances compactness and separation rather than choosing the lowest inertia.\n\n"+table(profile),encoding="utf-8")
    print("Segmented",len(cust),"customers into",k,"segments")
if __name__=="__main__": main()
