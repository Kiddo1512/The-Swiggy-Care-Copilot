import json
import re
from .common import PROCESSED
from .rag import retrieve

REFUSAL="No policy found for this question."
MIN_SCORE=json.loads((PROCESSED/"rag_threshold.json").read_text()) if (PROCESSED/"rag_threshold.json").exists() else None

def build_prompt(query,chunks,history=None):
    context="INSUFFICIENT" if not chunks else "\n".join(f"[{c.get('chunk_id',c.get('id','MEMORY'))}] {str(c['text']).replace(chr(10),' ')}" for c in chunks)
    return ("Goal: Answer the care question: "+json.dumps(query)+"\nHistory: "+json.dumps(history,default=str)+"\nContext:\n"+context+
        "\nConstraint: Use only context, cite source, refuse if insufficient, under 80 words.\nFormat: Answer ending [source].\nExample: Wallet refunds are instant. [P02]\nExample: No policy found for this question.")

def mock_llm(prompt):
    context=prompt.split("\nContext:\n",1)[-1].split("\nConstraint:",1)[0]
    m=re.match(r"\[(P\d{2}|MEMORY)\]\s*(.*)",context)
    if not m: return REFUSAL
    tag,body=m.groups()
    body=re.sub(r"^## P\d{2}\s*-\s*[^.]*?(?=\b(?:When|Approved|A missing|Complaints|If|Cash|An order|Only|The registered|For crashes|Gold|A ticket)\b)","",body).strip()
    return " ".join(body.split()[:77])+f" [{tag}]"

def answer(query):
    chunks=retrieve(query)
    threshold=json.loads((PROCESSED/"rag_threshold.json").read_text())
    if not chunks or chunks[0]["score"]<threshold: chunks=[]
    return mock_llm(build_prompt(query,chunks,[]))
