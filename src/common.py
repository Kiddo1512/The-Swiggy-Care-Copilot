from pathlib import Path
import json
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw"
PROCESSED = ROOT / "data/processed"
MODELS = ROOT / "models"
DOCS = ROOT / "docs"
SEED = 42

def table(data):
    """Convert a dataframe to a Markdown table without an extra dependency."""
    df = pd.DataFrame(data).reset_index(drop=True)
    def cell(v):
        if isinstance(v, (float, np.floating)):
            v = f"{v:.6f}"
        return str(v).replace("|", "\\|").replace("\n", " ")
    return "| " + " | ".join(map(cell, df.columns)) + " |\n| " + " | ".join("---" for _ in df.columns) + " |\n" + "\n".join("| " + " | ".join(map(cell, row)) + " |" for row in df.itertuples(index=False, name=None)) + "\n"

def write_report(name, *sections):
    path = DOCS / name
    path.write_text("\n\n".join(map(str, sections)) + "\n", encoding="utf-8")
    print("Wrote", path.name)

def save_json(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False, default=str), encoding="utf-8")
