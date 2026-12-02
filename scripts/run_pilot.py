"""Run the 12-record TRACE Evidence Auditor pilot."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.classifier import classify_record
from src.evaluator import evaluate
from src.validator import validate_prediction


def main() -> None:
    load_dotenv(ROOT / ".env")
    input_path = ROOT / "data" / "pilot_inputs.csv"
    reference_path = ROOT / "data" / "pilot_reference.csv"
    results_dir = ROOT / "results"
    results_dir.mkdir(exist_ok=True)

    inputs = pd.read_csv(input_path).fillna("")
    references = pd.read_csv(reference_path).fillna("")
    predictions = []
    for index, row in inputs.iterrows():
        record = row.to_dict()
        print(f"[{index + 1}/{len(inputs)}] {record['finding_id']}")
        prediction = classify_record(record)
        prediction.update(validate_prediction(record, prediction))
        predictions.append(prediction)

    pred_df = pd.DataFrame(predictions)
    pred_df.to_json(results_dir / "predictions.json", orient="records", indent=2, force_ascii=False)
    merged, summary = evaluate(pred_df, references)
    merged.to_csv(results_dir / "evaluation_details.csv", index=False)
    (results_dir / "evaluation_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("\nPilot summary")
    print(json.dumps(summary, indent=2))
    print(f"\nWrote outputs to {results_dir}")


if __name__ == "__main__":
    main()
