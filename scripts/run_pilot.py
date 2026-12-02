"""Run the 12-record TRACE Evidence Auditor pilot with resumable checkpoints."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from openai import APIError

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from src.classifier import classify_record
from src.evaluator import evaluate
from src.validator import validate_prediction


def read_checkpoint(path: Path) -> dict[str, dict]:
    """Load completed predictions from the append-only JSONL checkpoint."""
    completed: dict[str, dict] = {}
    if not path.exists():
        return completed
    with path.open("r", encoding="utf-8") as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError as exc:
                raise RuntimeError(
                    f"Checkpoint is invalid at line {line_number}: {exc}. "
                    "Fix or remove results/predictions.jsonl before continuing."
                ) from exc
            finding_id = item.get("finding_id")
            if finding_id:
                completed[finding_id] = item
    return completed


def write_outputs(predictions: list[dict], references: pd.DataFrame, results_dir: Path) -> None:
    """Write the accumulated predictions and evaluation artifacts."""
    if not predictions:
        print("No completed predictions to evaluate yet.")
        return

    pred_df = pd.DataFrame(predictions)
    pred_df.to_json(
        results_dir / "predictions.json",
        orient="records",
        indent=2,
        force_ascii=False,
    )
    merged, summary = evaluate(pred_df, references)
    merged.to_csv(results_dir / "evaluation_details.csv", index=False)
    (results_dir / "evaluation_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    print("\nCurrent pilot summary")
    print(json.dumps(summary, indent=2))
    print(f"\nWrote outputs to {results_dir}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the TRACE evidence-classification pilot.")
    parser.add_argument(
        "--restart",
        action="store_true",
        help="Discard the existing JSONL checkpoint and classify all selected records again.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help="Process at most this many input rows (useful for a one-record smoke test).",
    )
    args = parser.parse_args()

    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be at least 1")

    load_dotenv(ROOT / ".env")
    input_path = ROOT / "data" / "pilot_inputs.csv"
    reference_path = ROOT / "data" / "pilot_reference.csv"
    results_dir = ROOT / "results"
    results_dir.mkdir(exist_ok=True)
    checkpoint_path = results_dir / "predictions.jsonl"

    inputs = pd.read_csv(input_path).fillna("")
    references = pd.read_csv(reference_path).fillna("")
    if args.limit is not None:
        inputs = inputs.head(args.limit)

    if args.restart and checkpoint_path.exists():
        checkpoint_path.unlink()

    completed = read_checkpoint(checkpoint_path)
    records = inputs.to_dict(orient="records")
    pending = [row for row in records if row["finding_id"] not in completed]

    if completed:
        print(f"Resuming: {len(completed)} completed record(s) found in checkpoint.")
    if not pending:
        print("All selected records are already checkpointed; rebuilding evaluation outputs.")
        ordered = [completed[row["finding_id"]] for row in records]
        write_outputs(ordered, references, results_dir)
        return

    print(f"Running {len(pending)} remaining record(s) with model "
          f"{__import__('os').getenv('OPENAI_MODEL', 'gpt-4o-mini')}.")

    try:
        with checkpoint_path.open("a", encoding="utf-8") as checkpoint:
            for index, record in enumerate(pending, start=1):
                print(f"[{index}/{len(pending)}] {record['finding_id']}", flush=True)
                prediction = classify_record(record)
                prediction.update(validate_prediction(record, prediction))
                checkpoint.write(json.dumps(prediction, ensure_ascii=False) + "\n")
                checkpoint.flush()
                completed[record["finding_id"]] = prediction
    except APIError as exc:
        print(f"\nAPI request failed: {exc}")
        print("Completed predictions have been checkpointed. Fix the issue and rerun; "
              "completed records will be skipped.")
    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as exc:
        print(f"\nCould not parse or validate a model response: {exc}")
        print("Completed predictions have been checkpointed. Fix the issue and rerun.")

    ordered = [
        completed[row["finding_id"]]
        for row in records
        if row["finding_id"] in completed
    ]
    write_outputs(ordered, references, results_dir)


if __name__ == "__main__":
    main()
