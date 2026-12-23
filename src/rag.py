import re
from functools import lru_cache
import json
import numpy as np
from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
from sklearn.metrics.pairwise import cosine_similarity
from .common import RAW,PROCESSED,table,write_report,save_json
from .text import embed,clean_text

QUESTIONS=[
"My food reached after an hour, do I get anything for the wait?",
"How long until the money is back in my bank account after cancelling?",
"They forgot to include my raita",
"The biryani was stone cold and soggy when it arrived",
"Amount debited from my UPI but the order did not go through",
"Can I pay by cash for a 3000 rupee order?",
"I changed my mind right after placing the order, any charge?",
"Can I use two coupons together?",
"I got a new SIM and need to update my registered number",
"The app freezes whenever I open the cart",
"Do Gold members pay delivery fee on small orders?",
"Nobody solved my issue for three days, who do I talk to?"]
OUT_SCOPE=["What is the capital of Australia?","Recommend a good laptop under 60000 rupees","How do I invest in mutual funds?"]

def section_chunker(text):
    matches=list(re.finditer(r"(?m)^## (P\d{2})\b",text))
    return [{"chunk_id":m.group(1),"policy_ids":[m.group(1)],"text":text[m.start():matches[i+1].start() if i+1<len(matches) else len(text)].strip(),"start":m.start(),"end":matches[i+1].start() if i+1<len(matches) else len(text)} for i,m in enumerate(matches)]

def fixed_chunker(text,size=200):
    sections=section_chunker(text)
    return [{"chunk_id":f"F{i//size+1:02}","policy_ids":[s["chunk_id"] for s in sections if i<s["end"] and i+size>s["start"]],"text":text[i:i+size]} for i in range(0,len(text),size)]

def cosine_sim(a,b):
    a=np.asarray(a,dtype=float); b=np.asarray(b,dtype=float)
    den=np.linalg.norm(a)*np.linalg.norm(b)
    return float(a@b/den) if den else 0.0

def build_store(chunks):
    vec=embed([c["text"] for c in chunks])
    return [{**c,"vector":v.tolist()} for c,v in zip(chunks,vec)]

@lru_cache(maxsize=1)
def load_store():
    return json.loads((PROCESSED/"policy_store.json").read_text(encoding="utf-8"))

def retrieve(query,k=3,store=None):
    if store is None: store=load_store()
    v=embed([query])[0]
    return sorted([{**{key:val for key,val in c.items() if key!="vector"},"score":cosine_sim(v,c["vector"])} for c in store],key=lambda c:c["score"],reverse=True)[:k]

def keyword_retrieve(query,store,k=3):
    tokens=set(clean_text(query).split())-set(ENGLISH_STOP_WORDS)
    return sorted([{**c,"score":len(tokens.intersection(clean_text(c["text"]).split()))} for c in store],key=lambda c:c["score"],reverse=True)[:k]

def main():
    text=(RAW/"policies.md").read_text(encoding="utf-8")
    sections=section_chunker(text); fixed=fixed_chunker(text)
    assert len(sections)==12
    a=build_store(sections); b=build_store(fixed)
    save_json(PROCESSED/"policy_store.json",a)
    save_json(PROCESSED/"fixed_policy_store.json",b)
    pairs=[(a[i%12]["vector"],b[(i*3)%len(b)]["vector"]) for i in range(20)]
    diff=max(abs(cosine_sim(x,y)-cosine_similarity([x],[y])[0,0]) for x,y in pairs)
    assert diff<=1e-6
    hits={name:[0,0] for name in ["section","fixed","keyword"]}
    rows=[]
    scores=[]
    for i,q in enumerate(QUESTIONS):
        correct=f"P{i+1:02}"
        results={"section":retrieve(q,store=a),"fixed":retrieve(q,store=b),"keyword":keyword_retrieve(q,sections)}
        row={"query":q,"expected":correct}
        for name,rr in results.items():
            h1=correct in rr[0]["policy_ids"]; h3=any(correct in c["policy_ids"] for c in rr)
            hits[name][0]+=h1; hits[name][1]+=h3
            row[name]=rr[0]["chunk_id"]+" ("+",".join(rr[0]["policy_ids"])+")"
        row["analysis"]=("Keyword mismatch: paraphrase rather than exact terms. " if correct not in results["keyword"][0]["policy_ids"] and correct in results["section"][0]["policy_ids"] else "")+("Semantic miss: short ambiguous query or overlapping policies." if correct not in results["section"][0]["policy_ids"] else "")
        rows.append(row)
        scores.append(results["section"][0]["score"])
    outside=[retrieve(q,store=a)[0]["score"] for q in OUT_SCOPE]
    # A single threshold just above the highest specified out-of-scope score.
    threshold=max(outside)+.0001
    save_json(PROCESSED/"rag_threshold.json",threshold)
    from .llm import answer,REFUSAL
    examples=[]
    for i,q in enumerate(QUESTIONS+OUT_SCOPE):
        rr=retrieve(q,store=a)
        response=answer(q)
        examples.append({"query":q,"top":rr[0]["chunk_id"],"score":rr[0]["score"],"answer":response,"expected":f"P{i+1:02}" if i<12 else "refuse"})
    correct=sum(f"[P{i+1:02}]" in e["answer"] for i,e in enumerate(examples[:12]))
    refusals=sum(e["answer"]==REFUSAL for e in examples[12:])
    wrong_refusal=sum(e["answer"]==REFUSAL for e in examples[:12])
    summary=[dict(method=n,hit1=v[0],hit1_percent=100*v[0]/12,hit3=v[1],hit3_percent=100*v[1]/12) for n,v in hits.items()]
    write_report("rag_report.md","# Policy retrieval evaluation",f"Section chunks: {len(a)}; fixed 200-character chunks: {len(b)}; 384 dimensions. Largest absolute cosine difference over 20 pairs: {diff:.10g}.", "## Fixed chunks (split words/sentences)",table([{"chunk":c["chunk_id"],"text":c["text"]} for c in fixed[1:4]]),"Boundaries break words or sentences and may omit conditions required for correct meaning.","## Retrieval benchmark",table(rows),table(summary),f"MIN_SCORE={threshold:.6f}, just above max out-of-scope score {max(outside):.6f}; minimum in-scope top-1 score {min(scores):.6f}. Threshold calibrated on the provided examples, not independent validation.",table(examples),f"Correct cited policies: {correct}/12; out-of-scope refusals: {refusals}/3; wrong in-scope refusals: {wrong_refusal}.","## RAG versus fine-tuning\nPolicies change often.\nRetrieval updates the source without retraining.\nCitations make claims auditable.\nA new handbook requires rebuilding embeddings.\nFixed chunks can omit conditions.\nRetrieval alone cannot estimate refund probability.\nA supervised classifier learns relationships from labelled orders.\nThe mock is deterministic, not a general-purpose language model.")
    save_json(PROCESSED/"rag_metrics.json",{"methods":summary,"correct":correct,"refusals":refusals,"threshold":threshold})
    print("RAG evaluation",summary,"refusals",refusals)
if __name__=="__main__": main()
