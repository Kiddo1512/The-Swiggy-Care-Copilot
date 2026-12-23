import datetime
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score,confusion_matrix,precision_score,recall_score,f1_score,roc_auc_score
from sklearn.model_selection import train_test_split, StratifiedKFold,cross_val_score,GridSearchCV,RandomizedSearchCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from xgboost import XGBClassifier
from .common import PROCESSED, MODELS, DOCS, table, save_json, SEED

def model_features(x):
    x=x.copy()
    for band in ["short","medium","long"]:
        x[f"distance_band_{band}"]=(x.distance_band==band).astype(int)
    x=pd.get_dummies(x,columns=["segment"],prefix="segment",dtype=int)
    return x.select_dtypes(include=["number","bool"]).drop(columns=["refund_requested"],errors="ignore").astype(float)

def metrics(y,p,threshold=.5):
    pred=(p>=threshold).astype(int)
    tn,fp,fn,tp=confusion_matrix(y,pred,labels=[0,1]).ravel()
    return dict(precision=precision_score(y,pred,zero_division=0),recall=recall_score(y,pred,zero_division=0),F1=f1_score(y,pred,zero_division=0),ROC_AUC=roc_auc_score(y,p),TN=int(tn),FP=int(fp),FN=int(fn),TP=int(tp))

def main():
    d=pd.read_csv(PROCESSED/"orders_model.csv")
    X=model_features(d)
    y=d.refund_requested
    tr,te=train_test_split(np.arange(len(d)),test_size=.2,random_state=SEED,stratify=y)
    a,b=X.iloc[tr],X.iloc[te]; c,e=y.iloc[tr],y.iloc[te]
    cv=StratifiedKFold(5,shuffle=True,random_state=SEED)
    lr=make_pipeline(StandardScaler(),LogisticRegression(max_iter=1500,random_state=SEED))
    rf=RandomForestClassifier(n_estimators=100,random_state=SEED,oob_score=True,n_jobs=2)
    xgb=XGBClassifier(n_estimators=100,max_depth=3,learning_rate=.1,random_state=SEED,n_jobs=2,eval_metric="logloss")
    base={"LogisticRegression":lr,"RandomForest":rf,"XGBoost":xgb}
    rows=[]; scores={}
    for name,m in base.items():
        m.fit(a,c)
        s=cross_val_score(m,a,c,cv=cv,scoring="roc_auc",n_jobs=1)
        scores[name]=s.mean()
        trainauc=roc_auc_score(c,m.predict_proba(a)[:,1])
        rows.append(dict(model=name,**metrics(e,m.predict_proba(b)[:,1]),cv_mean=s.mean(),cv_std=s.std(),train_auc=trainauc,overfit_gap=trainauc-s.mean()))
        print(name,rows[-1],flush=True)
    v1name=max(scores,key=scores.get); v1=base[v1name]
    g=GridSearchCV(rf,{"n_estimators":[60,100,150],"max_depth":[4,8,12]},cv=cv,scoring="roc_auc",n_jobs=1)
    r=RandomizedSearchCV(xgb,{"n_estimators":[60,100,150],"max_depth":[2,3,5],"learning_rate":[.03,.1,.2]},n_iter=9,random_state=SEED,cv=cv,scoring="roc_auc",n_jobs=1)
    tuned=[]
    for name,search in [("Tuned RF",g),("Tuned XGB",r)]:
        search.fit(a,c)
        tuned.append(dict(model=name,combinations=len(search.cv_results_["params"]),parameters=str(search.best_params_),cv_mean=search.best_score_,**metrics(e,search.best_estimator_.predict_proba(b)[:,1])))
        print(name, tuned[-1],flush=True)
    champion_name,search=max([("Tuned RF",g),("Tuned XGB",r)],key=lambda t:t[1].best_score_)
    champion=search.best_estimator_; p=champion.predict_proba(b)[:,1]
    thresholds=[]
    for t in [.2,.3,.4,.5]:
        m=metrics(e,p,t); thresholds.append(dict(threshold=t,**m,cost_INR=15*m["FP"]+120*m["FN"]))
    threshold=min(thresholds,key=lambda m:m["cost_INR"])["threshold"]
    fairness=[]
    tiers=d.iloc[te].city_tier.to_numpy()
    for group in ["Metro","Tier-2"]:
        mask=tiers==group; yt=e.to_numpy()[mask]; pred=(p[mask]>=threshold).astype(int)
        fairness.append(dict(group=group,n=len(yt),positives=int(yt.sum()),predicted_positive_rate=pred.mean(),recall=recall_score(yt,pred,zero_division=0),precision=precision_score(yt,pred,zero_division=0)))
    gaps={key:abs(fairness[0][key]-fairness[1][key]) for key in ["predicted_positive_rate","recall","precision"]}
    for label,m in [("v1",v1),("v2",champion)]:
        joblib.dump({"estimator":m,"columns":list(X.columns),"threshold":threshold if label=="v2" else .5},MODELS/f"model_{label}.pkl")
    save_json(MODELS/"risk_threshold.json",threshold)
    reg=[]
    for penalty in ["l1","l2"]:
        m=make_pipeline(StandardScaler(),LogisticRegression(l1_ratio=1.0 if penalty=="l1" else 0.0,solver="liblinear",C=1,random_state=SEED,max_iter=1500)).fit(a,c)
        co=m[-1].coef_[0]; reg.append(dict(penalty=penalty,solver="liblinear",zeros=int((co==0).sum()),removed=", ".join(X.columns[co==0])))
    imp=pd.DataFrame({"feature":X.columns,"importance":rf.feature_importances_}).nlargest(10,"importance")
    perm=permutation_importance(rf,b,e,scoring="roc_auc",n_repeats=5,random_state=SEED,n_jobs=1)
    imp["permutation_mean"]=imp.feature.map(dict(zip(X.columns,perm.importances_mean)))
    imp["permutation_std"]=imp.feature.map(dict(zip(X.columns,perm.importances_std)))
    report=DOCS/"modelling_report.md"
    old=report.read_text(encoding="utf-8").split("\n## Split")[0]
    results=[old,"## Split",table([dict(split="train",negative=int((c==0).sum()),positive=int(c.sum())),dict(split="test",negative=int((e==0).sum()),positive=int(e.sum()))]),f"Always-no-refund accuracy: {accuracy_score(e,np.zeros(len(e))):.6f}. Accuracy hides the minority-class errors; predicting no refunds misses all positive orders.","## Baseline models and five-fold CV",table(rows),"Positive train minus CV AUC gaps are potential overfitting indicators; larger gaps are more concerning.","## Tuning",table(tuned),f"ROC-AUC measures ranking across thresholds despite imbalance. {champion_name} selected by training CV score, not test score.","## Cost threshold",table(thresholds),f"Selected RISK_THRESHOLD={threshold}. Test-set selection is required by the brief but makes reported cost optimistic; validate on new holdout data.","## Regularisation",table(reg),f"RF OOB accuracy: {rf.oob_score_:.6f}","## Feature importance",table(imp), "Delay is a plausible driver of refunds. Other variables may reflect spurious synthetic correlations. Nonpositive permutation-mean features are weak or noisy on this holdout: "+", ".join(imp.loc[imp.permutation_mean<=0,"feature"]),"## Fairness",table(fairness),table([gaps]),"A gap above 0.10 is a review trigger, not a proof of unfairness. For any such gap, collect more minority-group examples and recalibrate using independent validation; small positive counts make results indicative only."]
    report.write_text("\n\n".join(results),encoding="utf-8")
    registry=[]
    for label,name,m in [("v1",v1name,v1),("v2",champion_name,champion)]:
        met=metrics(e,m.predict_proba(b)[:,1])
        registry.append(dict(file=f"model_{label}.pkl",data="data/processed/orders_model.csv",model=name,parameters=str(m.get_params(deep=False)),ROC_AUC=met["ROC_AUC"],F1=met["F1"],date=str(datetime.date.today())))
    (MODELS/"model_registry.md").write_text("# Model registry\n\n"+table(registry),encoding="utf-8")
    save_json(PROCESSED/"risk_metrics.json",{"champion":champion_name,"metrics":metrics(e,p),"threshold":threshold,"fairness":fairness,"gaps":gaps})
    print("Champion:",champion_name,"threshold",threshold)

if __name__=="__main__": main()
