"""Deterministic checks on the model output.

These checks validate consistency with supplied input fields only. They do not
verify source webpages or semantic entailment.
"""
from __future__ import annotations

from urllib.parse import urlparse

from .classifier import ACTION_LABELS, ATTRIBUTION_LABELS


def _split_urls(value: str) -> list[str]:
    return [part.strip() for part in str(value or "").split(";") if part.strip()]


def validate_prediction(record: dict, prediction: dict) -> dict:
    supplied_quote = str(record.get("response_evidence_quote_excerpt") or "")
    supplied_urls = _split_urls(record.get("response_source_urls") or "")
    quote = str(prediction.get("supporting_quote") or "").strip()
    url = str(prediction.get("source_url") or "").strip()

    quote_present = bool(quote) and quote in supplied_quote
    url_supported = not url or url in supplied_urls
    valid_attribution = prediction.get("attribution") in ATTRIBUTION_LABELS
    valid_action = prediction.get("action_level") in ACTION_LABELS

    # Basic URL syntax check; this is not a reachability or provenance check.
    url_well_formed = True
    if url:
        parsed = urlparse(url)
        url_well_formed = parsed.scheme in {"http", "https"} and bool(parsed.netloc)

    no_response_record = not supplied_quote.strip() and not supplied_urls
    if no_response_record and prediction.get("attribution") == "No response located":
        quote_check_passed = not quote
    else:
        quote_check_passed = quote_present

    return {
        "quote_is_exact_input_substring": quote_present,
        "quote_check_passed": quote_check_passed,
        "source_url_is_in_input": url_supported,
        "source_url_is_well_formed": url_well_formed,
        "attribution_label_valid": valid_attribution,
        "action_level_valid": valid_action,
        "all_checks_passed": all([
            quote_check_passed, url_supported, url_well_formed,
            valid_attribution, valid_action,
        ]),
        "validation_scope": "Input-consistency checks only; no webpage or semantic verification.",
    }
