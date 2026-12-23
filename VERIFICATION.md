# Reference implementation verification

The original uploaded generator was copied byte-for-byte and run unchanged. All results below come from execution on the reference environment (Linux, Python 3.12); regenerate and verify on your own Windows machine. This is an educational AI-assisted implementation, not a production Swiggy integration.

- Part A: 4,080 raw orders, 80 duplicates, 4,000 clean rows, 427 refund requests, 900 tickets; audit and EDA written.
- Part B: K-means evaluated across K=2–6; five-fold cross-validation and tuning ran; tuned XGBoost selected at threshold 0.2. Test ROC-AUC 0.788885 at the standard threshold; see modelling_report.md for full metrics and cost.
- Part C: TF-IDF macro-F1 0.955441; MLP macro-F1 0.977866. MLP used for routing.
- Part D: section retrieval hit@1 10/12, hit@3 11/12. Fixed-size retrieval hit@1 10/12, hit@3 11/12. Keyword hit@1 5/12, hit@3 8/12. Three out-of-scope questions refused; two in-scope questions retrieved incorrect policies. This limitation is documented.
- Part E: all 8 supplied scenarios matched. Scripted turn 3 recalled order ORD000266, turn 11 recalled name Aarav and order, turn 12 retrieved turn 6 (similarity 0.5552); buffer remained within 150 words.
- Part F: local FastAPI GET health and nine POST requests executed, including three 422 rejection responses. First 20 single/batch probabilities exactly matched. A separate smoke test passed.

Do not claim production readiness or perfect accuracy. Model, routing and threshold decisions must be independently validated before real use. Review package compatibility and re-run the steps on your machine; runtime timings will differ. This ZIP is not itself a Git repository or a submitted assignment. Make your own genuine commits and follow the assessment's assistance rules.
