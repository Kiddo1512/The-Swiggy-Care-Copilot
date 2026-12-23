import re
from .text import embed
from .rag import cosine_sim

MAX_CONTEXT_TOKENS=150

class Memory:
    def __init__(self):
        self.buffer=[]
        self.key_facts={}
        self.vector_memory=[]

    def add_user(self,text):
        self.buffer.append({"role":"user","text":text})
        name=re.search(r"\b(?:I am|my name is)\s+([A-Za-z]+)",text,re.I)
        city=re.search(r"\bfrom\s+([A-Za-z]+)",text,re.I)
        oid=re.search(r"\bORD\d{6}\b",text,re.I)
        if name:self.key_facts["name"]=name.group(1)
        if city:self.key_facts["city"]=city.group(1)
        if oid:self.key_facts["last_order_id"]=oid.group().upper()
        self.vector_memory.append({"turn":len(self.vector_memory)+1,"text":text,"vector":embed([text])[0].tolist()})

    def add_ai(self,text):
        self.buffer.append({"role":"AI","text":text})

    def recall(self,query,k=2):
        if not self.vector_memory: return []
        v=embed([query])[0]
        return sorted([{"turn":row["turn"],"text":row["text"],"score":cosine_sim(v,row["vector"])} for row in self.vector_memory],key=lambda row:row["score"],reverse=True)[:k]

    def history_for_prompt(self):
        result=[]; count=0
        for entry in reversed(self.buffer):
            n=len(entry["text"].split())
            if count+n>MAX_CONTEXT_TOKENS: break
            result.append(entry); count+=n
        return list(reversed(result))
