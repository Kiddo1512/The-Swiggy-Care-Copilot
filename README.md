# Swiggy Care Copilot

## Overview
Educational prototype for synthetic food-delivery customer care. It predicts refund-request probability, routes complaints and retrieves policy evidence. It is not affiliated with Swiggy and does not use Swiggy customer data. The supplied generator is unchanged. All outputs use the provided seeded data.

## Setup
Use Python 3.12 and a local virtual environment. On Windows PowerShell:
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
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
Python 3.12.16

| package | version |
| --- | --- |
| numpy | 2.3.5 |
| pandas | 2.2.3 |
| scikit-learn | 1.8.0 |
| xgboost | 2.1.4 |
| torch | 2.5.1+cpu |
| sentence-transformers | 3.3.1 |
| transformers | 4.46.3 |
| joblib | 1.5.3 |
| fastapi | 0.141.1 |
| uvicorn | 0.52.1 |
| pydantic | 2.13.4 |
| httpx | 0.28.1 |
| nltk | 3.9.1 |


## Results summary
| component | metric | value |
| --- | --- | --- |
| Refund risk Tuned XGB | precision | 0.894737 |
| Refund risk Tuned XGB | recall | 0.200000 |
| Refund risk Tuned XGB | F1 | 0.326923 |
| Refund risk Tuned XGB | ROC_AUC | 0.788885 |
| Refund risk Tuned XGB | TN | 713 |
| Refund risk Tuned XGB | FP | 2 |
| Refund risk Tuned XGB | FN | 68 |
| Refund risk Tuned XGB | TP | 17 |
| Ticket classification | TF-IDF_macro_F1 | 0.955441 |
| Ticket classification | MLP_macro_F1 | 0.977866 |
| Ticket classification | routing | MLP |
| RAG section | Hit@1 / Hit@3 counts (of 12) | 10 / 11 |
| RAG fixed | Hit@1 / Hit@3 counts (of 12) | 10 / 11 |
| RAG keyword | Hit@1 / Hit@3 counts (of 12) | 5 / 8 |


## Model card
Intended use: prioritise care review after delivery, classify complaints, answer synthetic policy questions. Not intended for automated rejection, real-time predictions before actual delivery is known, or real customer decisions.
Data: 4,080 raw orders, 4,000 unique orders, 900 synthetic tickets; actual raw counts are in docs/data_audit.md. Target means refund requested, not approved.

Refund model threshold: 0.2. Threshold and routing selection reuse test data as the assessment allows; estimates are optimistic. Cleaning and segmentation use the entire sample by design, while model scaling is fitted on training data only. Repeated customers and template tickets may inflate holdout performance. More independent data and customer-grouped splits are needed before use.

Fairness (Metro vs Tier-2, operational threshold):
| group | n | positives | predicted_positive_rate | recall | precision |
| --- | --- | --- | --- | --- | --- |
| Metro | 634 | 67 | 0.111987 | 0.447761 | 0.422535 |
| Tier-2 | 166 | 18 | 0.186747 | 0.555556 | 0.322581 |

Absolute gaps: {'predicted_positive_rate': 0.07475960624833719, 'recall': 0.10779436152570482, 'precision': 0.09995456610631531}. Small positive group counts make the comparison indicative only. Investigate gaps, collect independent representative samples, and reconsider calibration.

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
