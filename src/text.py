import math
import re
from functools import lru_cache
import joblib
import numpy as np
import pandas as pd
from nltk.stem import PorterStemmer
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS,CountVectorizer,TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import classification_report,confusion_matrix,f1_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from .common import RAW,PROCESSED,MODELS,table,write_report,save_json,SEED

STEMMER=PorterStemmer()
STOP=set(ENGLISH_STOP_WORDS)-{"not","no","never"}

def clean_text(s):
    s=str(s).lower()
    s=re.sub(r"https?://\S+|www\.\S+"," ",s)
    s=re.sub(r"\b(?:order\s*#?\s*)?ord\d+\b"," ",s)
    s=re.sub(r"[@#]\w+"," ",s)
    return " ".join(re.findall(r"[a-z]+",s))

def preprocess(s):
    return " ".join(STEMMER.stem(w) for w in clean_text(s).split() if w not in STOP)

def tfidf_manual(corpus,doc_index,term):
    docs=[d.split() if isinstance(d,str) else list(d) for d in corpus]
    doc=docs[doc_index]; df=sum(term in d for d in docs)
    return (doc.count(term)/len(doc))*math.log(len(docs)/df) if doc and df else 0.0

@lru_cache(maxsize=1)
def embedding_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2",device="cpu")

def embed(texts):
    v=embedding_model().encode(list(texts),convert_to_numpy=True,normalize_embeddings=True,show_progress_bar=False)
    assert v.shape[1]==384
    return v

def make_network():
    import torch.nn as nn
    return nn.Sequential(nn.Linear(384,128),nn.ReLU(),nn.Dropout(.2),nn.Linear(128,6))

@lru_cache(maxsize=1)
def _classifier():
    import json
    choice=json.loads((MODELS/"ticket_choice.json").read_text())
    if choice["model"]=="TF-IDF":
        return choice,joblib.load(MODELS/"ticket_tfidf_v1.pkl")
    import torch
    model=make_network()
    model.load_state_dict(torch.load(MODELS/"ticket_mlp_v1.pt",map_location="cpu",weights_only=True))
    model.eval()
    return choice,model

def classify_ticket(text):
    choice,model=_classifier()
    if choice["model"]=="TF-IDF":
        probs=model.predict_proba([preprocess(text)])[0]
        labels=list(model.classes_)
    else:
        import torch
        with torch.no_grad():
            probs=torch.softmax(model(torch.tensor(embed([clean_text(text)]),dtype=torch.float32)),dim=1).numpy()[0]
        labels=choice["classes"]
    i=int(np.argmax(probs))
    return labels[i],float(probs[i])

def main():
    import torch
    torch.manual_seed(SEED); torch.set_num_threads(2)
    df=pd.read_csv(RAW/"tickets.csv")
    y=df.category.to_numpy(); labels=sorted(set(y)); raw=df.ticket_text.tolist()
    clean=[clean_text(s) for s in raw]; corpus=[preprocess(s) for s in raw]
    tr,te=train_test_split(np.arange(len(df)),test_size=.2,random_state=SEED,stratify=y)
    bow=CountVectorizer().fit_transform(corpus); tf=TfidfVectorizer().fit_transform(corpus)
    shapes=[dict(matrix=n,shape=str(m.shape),vocabulary=m.shape[1],zero_percent=100*(1-m.nnz/(m.shape[0]*m.shape[1]))) for n,m in [("BOW",bow),("TF-IDF",tf)]]
    idx=next(i for i,d in enumerate(corpus) if "refund" in d.split())
    w="refund"; doc=corpus[idx].split(); n=sum(w in d.split() for d in corpus)
    top=sorted(set(doc),key=lambda t:tfidf_manual(corpus,idx,t),reverse=True)[:5]
    model=make_pipeline(TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True),LogisticRegression(max_iter=1500,C=4,random_state=SEED))
    model.fit([corpus[i] for i in tr],y[tr]); pred=model.predict([corpus[i] for i in te]); joblib.dump(model,MODELS/"ticket_tfidf_v1.pkl")
    f1a=f1_score(y[te],pred,average="macro")
    print("TF-IDF macro F1",f1a,flush=True)
    vectors=embed(clean)
    X=torch.tensor(vectors,dtype=torch.float32)
    yi=torch.tensor([labels.index(t) for t in y],dtype=torch.long)
    net=make_network()
    opt=torch.optim.Adam(net.parameters(),lr=.005,weight_decay=1e-4)
    loss_fn=torch.nn.CrossEntropyLoss()
    losses=[]
    for epoch in range(1,101):
        net.train()
        opt.zero_grad()
        logits=net(X[tr])
        loss=loss_fn(logits,yi[tr])
        loss.backward()
        opt.step()
        if epoch%10==0: losses.append(dict(epoch=epoch,loss=loss.item()))
    net.eval()
    with torch.no_grad():
        p2=np.array(labels)[net(X[te]).argmax(1).numpy()]
        ptr=np.array(labels)[net(X[tr]).argmax(1).numpy()]
    torch.save(net.state_dict(),MODELS/"ticket_mlp_v1.pt")
    f1b=f1_score(y[te],p2,average="macro")
    choice="TF-IDF" if f1a>=f1b else "MLP"
    save_json(MODELS/"ticket_choice.json",{"model":choice,"classes":labels})
    comparison=pd.DataFrame({"class":labels,"TF-IDF F1":f1_score(y[te],pred,labels=labels,average=None),"MLP F1":f1_score(y[te],p2,labels=labels,average=None)})
    errors=[]
    seen=set()
    for name, pp in sorted([("TF-IDF",pred),("MLP",p2)],key=lambda item:-f1_score(y[te],item[1],average="macro")):
        for i,p in zip(te,pp):
            if p!=y[i] and i not in seen:
                seen.add(i); errors.append(dict(classifier=name,text=raw[i],true=y[i],predicted=p,cause="Second distracting complaint" if ", also " in raw[i].lower() else "Possible vocabulary overlap or ambiguous phrasing"))
    def eval_report(p):
        return [table(pd.DataFrame(classification_report(y[te],p,labels=labels,output_dict=True,zero_division=0)).T.reset_index(names="class")),table(pd.DataFrame(confusion_matrix(y[te],p,labels=labels),index=labels,columns=labels).reset_index(names="true/predicted"))]
    trainf=f1_score(y[tr],ptr,average="macro")
    write_report("text_report.md","# Ticket classification report",table([{"original":a,"clean":b,"preprocessed":c} for a,b,c in zip(raw[:5],clean[:5],corpus[:5])]),"Porter stemming reduces vocabulary without a downloaded dictionary: waiting→wait (lemma wait), delivery→deliveri (lemma delivery), supposed→suppos (lemma suppose), freezing→freez (lemma freeze). Retain not/no/never to preserve negation.",table(shapes),f"Manual TF-IDF: {w} in ticket {idx}: TF={doc.count(w)}/{len(doc)}; IDF=ln({len(corpus)}/{n}); product={tfidf_manual(corpus,idx,w):.8f}.",table([{"term":t,"tfidf":tfidf_manual(corpus,idx,t)} for t in top]),table(df.category.value_counts().rename_axis("category").rename("count").reset_index()),f"## TF-IDF macro-F1={f1a:.6f}",*eval_report(pred),f"## MLP macro-F1={f1b:.6f}","384→128→6, ReLU, dropout .2 and weight decay limit overfitting. Adam lr=.005; cross-entropy on logits; full-batch 100 epochs.",table(losses),*eval_report(p2),f"MLP train F1 {trainf:.6f} vs test {f1b:.6f}. A large gap suggests overfitting even when loss falls.",table(comparison),f"Routing uses {choice}, selected using test macro-F1 as required; this reuses the test set, so the routing estimate needs independent validation.",table(errors[:max(5,min(len(errors),10))]),f"Smoke routing check: {classify_ticket('my order has not arrived and it is late')}")
    save_json(PROCESSED/"text_metrics.json",{"TF-IDF_macro_F1":f1a,"MLP_macro_F1":f1b,"routing":choice})
    print("Ticket models saved",f1a,f1b)

if __name__=="__main__": main()
