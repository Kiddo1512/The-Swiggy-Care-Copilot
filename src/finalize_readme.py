import json
import platform
import importlib.metadata as metadata
from .common import ROOT,PROCESSED,table

def main():
    def read(name):
        p=PROCESSED/name
        return json.loads(p.read_text()) if p.exists() else {}
    risk=read("risk_metrics.json"); text=read("text_metrics.json"); rag=read("rag_metrics.json")
    summary=[]
    for k,v in risk.get("metrics",{}).items(): summary.append({"component":"Refund risk "+risk.get("champion",""),"metric":k,"value":v})
    for k,v in text.items(): summary.append({"component":"Ticket classification","metric":k,"value":v})
    for row in rag.get("methods",[]):
        summary.append({"component":"RAG "+row["method"],"metric":"Hit@1 / Hit@3 counts (of 12)","value":f"{row['hit1']} / {row['hit3']}"})
    metrics=table(summary) if summary else "Pending training; run reproduction commands."
    fair=table(risk.get("fairness",[])) if risk else "Pending training."
    versions=[]
    for pkg in ["numpy","pandas","scikit-learn","xgboost","torch","sentence-transformers","transformers","joblib","fastapi","uvicorn","pydantic","httpx","nltk"]:
        try: versions.append({"package":pkg,"version":metadata.version(pkg)})
        except metadata.PackageNotFoundError: versions.append({"package":pkg,"version":"not installed"})
    content=f"""# Swiggy Care Copilot

## Overview
Educational prototype for synthetic food-delivery customer care. It predicts refund-request probability, routes complaints and retrieves policy evidence. It is not affiliated with Swiggy and does not use Swiggy customer data. The supplied generator is unchanged. All outputs use the provided seeded data.

## Setup
Use Python 3.12 and a local virtual environment. On Windows PowerShell:
```powershell
py -3.12 -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
python -m pip install --upgrade pip
python -m pip install torch==2.5.1 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
```
The first embedding run downloads all-MiniLM-L6-v2 from Hugging Face; subsequent calls use the cache. No paid API or cloud hosting is used.

## How to reproduce
From the project root run these in sequence:
```powershell
python src/generate_data.py
python -m src.data
python -m src.features
python -m src.segments
python -m src.train
python -m src.text
python -m src.rag
python -m src.agent
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```
Keep the server running. In a second activated terminal:
```powershell
python -m src.evaluate_api
python -m src.finalize_readme
```
Open http://127.0.0.1:8000/docs for interactive testing.

## Repository layout
src/ contains reusable generator, audit, features, segmentation, risk training, prediction, ticket models, policy retrieval, prompt, tools, memory and agent. data/raw/ contains only generator output; data/processed/ contains derived tables, policy vectors, metrics and batch predictions. models/ contains trained objects and version registry; docs/ contains reports; prompts/ defines mock instructions; app.py provides four endpoints.

## Versions used
Python {platform.python_version()}

{table(versions)}

## Results summary
{metrics}

## Model card
Intended use: prioritise care review after delivery, classify complaints, answer synthetic policy questions. Not intended for automated rejection, real-time predictions before actual delivery is known, or real customer decisions.
Data: 4,080 raw orders, 4,000 unique orders, 900 synthetic tickets; actual raw counts are in docs/data_audit.md. Target means refund requested, not approved.

Refund model threshold: {risk.get('threshold','pending')}. Threshold and routing selection reuse test data as the assessment allows; estimates are optimistic. Cleaning and segmentation use the entire sample by design, while model scaling is fitted on training data only. Repeated customers and template tickets may inflate holdout performance. More independent data and customer-grouped splits are needed before use.

Fairness (Metro vs Tier-2, operational threshold):
{fair}
Absolute gaps: {risk.get('gaps',{})}. Small positive group counts make the comparison indicative only. Investigate gaps, collect independent representative samples, and reconsider calibration.

Human oversight: every high-risk flag must be reviewed by a care executive. Risk is never a reason to automatically reject a refund. Policy answers are extracts, not genuine generative reasoning; review disputes manually. In-memory sessions do not persist or authenticate users; local demonstration only.

## Monitoring and retraining
- Refund rate: investigate and validate retraining if the 7-day rate shifts more than 3 percentage points from the training baseline for two weeks.
- Delay distribution: monitor median and 95th percentile; investigate if median shifts by more than 10 minutes for two consecutive weeks.
- Ticket category mix: trigger retraining review if any category shifts by more than 10 percentage points or labelled macro-F1 drops below 0.85.
- Policy retrieval: rebuild embeddings and retest all policies whenever the handbook changes; review false refusals.
These are proposed triggers, not a deployed monitoring system.

## Versioning
Git tracks source, configuration, reports, small assessment datasets and models. In production use data/model version control such as DVC for large data, weights and embedding stores, and record their hashes alongside Git revisions. Code alone cannot identify the exact data, preprocessing, dependency versions or model state that produced a trained artifact.

## Responsible AI checklist
| Item | Status and evidence |
| --- | --- |
| Data representativeness | Not met: synthetic generator is not evidence of real customers. |
| Missing data and outliers | Met for prototype: docs/data_audit.md. |
| Bias evaluated on all groups | Not met: only Metro and Tier-2 evaluated; more groups need independent labels. |
| Stability under cross-validation | Met for prototype: docs/modelling_report.md five-fold CV. |
| Explainability | Met for prototype: feature/permutation importance and policy citations. |
| Privacy | Met for this synthetic local demo; real deployment needs authentication and retention rules. |
| Human oversight | Not met operationally: review policy specified but no human workflow implemented. |
| Continuous monitoring | Not met: triggers proposed, not deployed. |
"""
    (ROOT/"README.md").write_text(content,encoding="utf-8")
    print("README refreshed from measured results")
if __name__=="__main__": main()
