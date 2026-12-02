"""Compare pilot predictions with the held-out reference annotations."""
from __future__ import annotations

import pandas as pd


def evaluate(predictions: pd.DataFrame, references: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    merged = predictions.merge(references, on="finding_id", how="left", validate="one_to_one")
    merged["attribution_match"] = (
        merged["attribution"].fillna("") == merged["reference_attribution"].fillna("")
    )
    # The reference dataset uses a blank action level for cases with no action recorded.
    merged["reference_action_level_normalized"] = merged["reference_action_level"].fillna("None")
    merged["action_level_match"] = (
        merged["action_level"].fillna("") == merged["reference_action_level_normalized"]
    )
    summary = {
        "n_examples": int(len(merged)),
        "attribution_exact_agreement": float(merged["attribution_match"].mean()) if len(merged) else None,
        "action_level_exact_agreement": float(merged["action_level_match"].mean()) if len(merged) else None,
        "invalid_quote_count": int((~merged["quote_check_passed"].astype(bool)).sum()),
        "unsupported_source_url_count": int((~merged["source_url_is_in_input"].astype(bool)).sum()),
        "all_validator_checks_passed": int(merged["all_checks_passed"].astype(bool).sum()),
        "warning": "12-example pilot; descriptive debugging results, not a reliable estimate of general performance.",
    }
    return merged, summary
