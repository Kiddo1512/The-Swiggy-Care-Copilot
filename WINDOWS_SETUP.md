# Windows setup — step by step

This is an AI-assisted reference implementation for the supplied assessment. Review the assessment's rules about outside assistance, understand the implementation, and validate all numbers on your own machine before submission. Do not invent results or make commits appear older than they are.

## 1. Downloads
- Install Python 3.12 (64-bit) from python.org/downloads. Select **Add Python to PATH** if available.
- Install VS Code from code.visualstudio.com and its Python extension.
- Install Git for Windows from git-scm.com/download/win.
- No GPU, Node.js, database, paid key or cloud server is needed.

## 2. Open the downloaded ZIP
Right-click the ZIP, select Extract All, and open the inner Swiggy-Care-Copilot folder in VS Code (File > Open Folder). Open Terminal > New Terminal. Choose PowerShell. Confirm `Get-Location` points at the folder containing app.py and requirements.txt. Do not copy each file manually.

## 3. Create environment
```powershell
py -3.12 --version
git --version
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install torch==2.5.1 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r requirements.txt
```
If activation is blocked, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` and activate again, or use `.\.venv\Scripts\python.exe` wherever instructions say python. If VS Code selects the wrong interpreter, use Ctrl+Shift+P > Python: Select Interpreter > .venv.

Do not change PowerShell's machine-wide policy. Let installs finish. First run of the sentence model needs an internet connection and downloads ~90 MB; it is cached afterwards.

## 4. Run and verify
Run commands one at a time from the project root. If any command errors, stop and resolve it before the next dependent step.

| Step | Command | Expected files |
| --- | --- | --- |
| A1 | `python src/generate_data.py` | orders.csv, tickets.csv, policies.md in data/raw/ |
| A2 | `python -m src.data` | orders_clean.csv and two audit reports |
| A3 | `python -m src.features` | orders_features.csv |
| B1 | `python -m src.segments` | segmenter.pkl, customer_segments.csv, orders_model.csv |
| B2 | `python -m src.train` | two risk models, threshold JSON, model registry, modelling_report.md |
| C | `python -m src.text` | TF-IDF model, MLP weights, routing choice, text_report.md |
| D | `python -m src.rag` | policy embeddings, measured threshold, rag_report.md |
| E | `python -m src.agent` | 12-turn memory transcript and scenario checks |
| F | `python -m uvicorn app:app --host 127.0.0.1 --port 8000` | running local server |

After F starts, open **http://127.0.0.1:8000/docs**. Keep the first terminal running. Open a second VS Code PowerShell terminal:
```powershell
.\.venv\Scripts\Activate.ps1
python -m src.evaluate_api
python -m src.finalize_readme
python -m src.verify
```
The script records real HTTP requests and responses with timings and compares batch with single predictions. If the server port is occupied, stop the other program or use the same alternative port in BOTH the server and evaluation script.

## 5. Try the demo
- GET /health: click Try it out, then Execute.
- POST /triage: supply {"text":"my order has not arrived and it is late"}.
- POST /ask: supply {"message":"ORD000266 was delivered so late, what do I get?","session_id":"demo"}.
- POST /ask again: {"message":"Will I get any compensation for it?","session_id":"demo"}. Use the same session ID.
- POST /predict-risk: use an actual cleaned row from data/processed/orders_clean.csv without refund_requested. The API evaluation script already exercises these examples.

## 6. GitHub workflow
Create an empty public repository called Swiggy-Care-Copilot in your own GitHub account. Do not initialize it with existing README, license or gitignore.
```powershell
git init
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/Swiggy-Care-Copilot.git
```
Commit real completed tasks, tests and actual improvements as you work. The assessment needs at least 15 descriptive commits with Parts A–F named. Do not backdate, stage dummy changes or pretend unfinished tasks were completed on different days. Start with the project setup and generator, then check and commit audit/data, features, segmentation, baselines/tuning and evaluation, inference, text preprocessing/training, RAG, prompt, tools, memory, agent evaluation, API, batch tests and documentation as you genuinely verify or revise those pieces. Use git add with the relevant files rather than git add . if you are committing in modules. For example:
```powershell
git add .gitignore requirements.txt src/__init__.py src/common.py src/generate_data.py data/raw notebooks/.gitkeep
git commit -m "Part A: set up repository and generate source datasets"
git push -u origin main
```
After each real milestone:
```powershell
git status
git add path/to/changed/file
git commit -m "Part X: describe actual change and verification"
git push origin main
```
Replace the paths/messages as appropriate. All source, raw and processed data, models, prompt and reports must be committed by the end.
```powershell
git status
git log --oneline
git rev-list --count main
```
Inspect your public repo and submit only https://github.com/YOUR_USERNAME/Swiggy-Care-Copilot/tree/main. See README and reports for actual results and limitations.

## 7. What each file does
- data.py: remove duplicates, fill missing, flag high-value outliers; features.py: add numeric, categorical and time features.
- segments.py: K-means groups customers; train.py: models, CV, tuning, fairness, threshold; predict.py: inference.
- text.py: ticket cleanup, TF-IDF classifier, MiniLM+MLP; rag.py: section/fixed chunks and cosine retrieval; llm.py: deterministic citation-based answer.
- tools.py: verified order details, compensation, risk, policy lookup; memory.py: buffer, facts and embeddings; agent.py: routing and orchestration.
- app.py: Pydantic validation and FastAPI routes; evaluate_api.py: actual logs and timings; finalize_readme.py: regenerate documentation; verify.py: sanity checks.

Do not claim scores which your own run did not produce. Your machine's timings and package versions may differ.
