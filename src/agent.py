import json
import re
from .memory import Memory
from .text import classify_ticket
from .tools import get_order_details,check_delay_compensation,predict_refund_risk,search_policy
from .llm import build_prompt,mock_llm
from .common import PROCESSED,table,write_report

def run_agent(message,session):
    trace=[]
    # Perceive and validate before tools or memory changes.
    def finish(answer,recall=None):
        history=session.history_for_prompt()
        return {"answer":answer,"trace":trace,"memory":{"buffer_tokens":sum(len(e["text"].split()) for e in history),"older_dropped":len(history)<len(session.buffer),"recalled":recall or []}}
    if not isinstance(message,str) or not message.strip():
        return finish("Please provide a non-empty message.")
    message=message.strip()
    m=re.search(r"\bORD(?=\d)[A-Za-z0-9]*\b",message,re.I)
    if m and not re.fullmatch(r"ORD\d{6}",m.group(),re.I):
        return finish("Sorry, that order ID is malformed. Please use ORD followed by six digits.")
    order_id=m.group().upper() if m else None
    category,confidence=classify_ticket(message)
    old_recall=session.recall(message,k=2)
    # Reason: explicit deterministic routing rules.
    def call(tool,arg,reason):
        observation=tool(arg)
        trace.append({"thought":reason,"action":tool.__name__,"action_input":arg,"observation":observation})
        return observation
    chunks=[]
    lower=message.lower()
    if order_id or (re.search(r"\b(late|lateness|delay|compensation|wallet credit)\b",lower) and session.key_facts.get("last_order_id")):
        order_id=order_id or session.key_facts.get("last_order_id")
        details=call(get_order_details,order_id,"An explicit or remembered order ID requires lookup.")
        if "error" in details: return finish("Sorry, order not found. Please check the ID.")
        comp=call(check_delay_compensation,order_id,"Calculate P01 compensation for the order.")
        risk=call(predict_refund_risk,order_id,"Flag refund risk for human review, not rejection.")
        chunks=[{"chunk_id":"P01","text":f"Order {order_id}: delivery delay {comp['delay_min']} minutes; compensation INR {comp['compensation_inr']}."},{"chunk_id":"P01","text":json.dumps(details)},{"chunk_id":"MEMORY","text":json.dumps(risk)}]
    elif "remind me" in lower or "what is my name" in lower:
        name=session.key_facts.get("name","not provided")
        oid=session.key_facts.get("last_order_id","not provided")
        chunks=[{"chunk_id":"MEMORY","text":f"Your name is {name}. You complained about order {oid}."}]
    elif "earlier" in lower and ("ask" in lower or "said" in lower):
        if old_recall:
            item=old_recall[0]
            chunks=[{"chunk_id":"MEMORY","text":f"Earlier, in turn {item['turn']}, you asked: {item['text']} (similarity {item['score']:.4f})."}]
    elif re.search(r"\b(?:I am|my name is)\s+[A-Za-z]+",message,re.I) and "?" not in message:
        match=re.search(r"\b(?:I am|my name is)\s+([A-Za-z]+)",message,re.I)
        chunks=[{"chunk_id":"MEMORY","text":f"Hello {match.group(1)}! How can I help you?"}]
    else:
        # Category is available for triage; policy questions use semantic retrieval.
        rr=call(search_policy,message,f"Policy question; ticket category {category}.")["results"]
        minimum=json.loads((PROCESSED/"rag_threshold.json").read_text())
        if rr and rr[0]["score"]>=minimum: chunks=rr
    session.add_user(message)
    context_history={"key_facts":dict(session.key_facts),"recent_buffer":session.history_for_prompt(),"recalled_turns":old_recall,"category":category,"confidence":confidence}
    answer=mock_llm(build_prompt(message,chunks,context_history))
    session.add_ai(answer)
    result=finish(answer,old_recall)
    result["category"]=category
    return result

SCRIPT=[
"Hi, I am Aarav from Pune.",
"My order ORD000266 was very late.",
"Will I get any compensation for it?",
"Also what is the refund timeline for UPI?",
"Can I use two promo codes next time?",
"How do I change my registered mobile number?",
"Do Gold members get free delivery?",
"The app freezes on the cart page.",
"What is the cancellation fee after the restaurant accepts?",
"Is Cash on Delivery allowed for a 2500 rupee order?",
"Remind me which order I complained about and what is my name?",
"What did I ask earlier about changing my number?"]
SCENARIOS=[
("ORD000266 was delivered so late, what do I get?",104,100),
("Order ORD000047 arrived late",58,50),
("ORD000009 reached after a long wait",30,50),
("ORD000001 was a bit late",29,0),
("ORD000002 was fine, just checking the status",8,0),
("ORD999999 never reached me",None,None),
("Where is ORD00026?",None,None),
("How long does a card refund take?",None,None)]

def main():
    session=Memory(); transcript=[]
    for i,msg in enumerate(SCRIPT,1):
        r=run_agent(msg,session)
        transcript.append({"turn":i,"user":msg,"answer":r["answer"],"tools":", ".join(t["action"] for t in r["trace"]),"tokens":r["memory"]["buffer_tokens"],"older_dropped":r["memory"]["older_dropped"],"recall":str(r["memory"]["recalled"])})
    scenarios=[]
    for i,(msg,delay,expected) in enumerate(SCENARIOS,1):
        r=run_agent(msg,Memory()); calls=[t["action"] for t in r["trace"]]
        comp=next((t["observation"] for t in r["trace"] if t["action"]=="check_delay_compensation"),{})
        match=(comp.get("delay_min")==delay and comp.get("compensation_inr")==expected and "[P01]" in r["answer"]) if expected is not None else (calls==["get_order_details"] and "not found" in r["answer"] if i==6 else (not calls if i==7 else "search_policy" in calls and "[P02]" in r["answer"]))
        scenarios.append(dict(scenario=i,message=msg,tools=str(calls),delay=comp.get("delay_min"),compensation=comp.get("compensation_inr"),expected_delay=delay,expected_INR=expected,match=match,answer=r["answer"]))
    empty=run_agent(" ",Memory())
    write_report("agent_report.md","# Care agent",table([{"condition":"Malformed or empty","action":"Reject, no tools"},{"condition":"Valid order","action":"Lookup; stop if missing; otherwise compensate and predict"},{"condition":"Remembered order + compensation request","action":"Same order tools"},{"condition":"Personal facts / earlier question","action":"Key facts or vector recall as first MEMORY chunk"},{"condition":"Other policy question","action":"Semantic search; threshold; cite policy"}]),"## Scripted 12-turn transcript",table(transcript),"## Eight single-message scenarios",table(scenarios),f"Empty input: {empty}", "## Single versus multiple agents\nA single agent is sufficient for predictable local workflows.\nRouting is explicit and testable.\nTool results are structured.\nSeparate agents add handoff and failure complexity.\nAt larger scale, a triage agent could classify tickets and pass category plus text to a policy agent.\nAn order agent could resolve ID and pass verified details to a compensation agent.\nA human-review agent would receive risk and evidence, never reject automatically.")
    print("Scenarios matched:",sum(row["match"] for row in scenarios),"/8")
if __name__=="__main__": main()
