"""LLM classification for the TRACE Evidence Auditor pilot."""
from __future__ import annotations

import json
import os
from typing import Any

from openai import OpenAI

ATTRIBUTION_LABELS = [
    "Explicit attribution",
    "No explicit attribution",
    "No response located",
]
ACTION_LABELS = ["None", "Acknowledged", "Partial", "Substantive"]

SYSTEM_PROMPT = """You are classifying evidence about a developer response to a specific third-party AI evaluation finding.

Use ONLY the supplied record. Do not use outside knowledge and do not infer that a response exists beyond the supplied evidence.

Attribution labels:
- Explicit attribution: supplied evidence explicitly connects the developer response to this specific finding, evaluation, or evaluator.
- No explicit attribution: a potentially relevant developer response is supplied, but the record does not explicitly connect it to this finding.
- No response located: no developer response quotation or response-source URL is supplied. This means none is present in this record, not that none exists anywhere.

Action levels:
- None: no response action is evidenced.
- Acknowledged: concern is recognised, but no meaningful mitigating action is evidenced.
- Partial: some action is evidenced, but it does not fully address the finding.
- Substantive: concrete action addressing the finding is evidenced.

Be conservative. A general safety statement is not automatically a response to this finding. Do not treat a promise as a completed action. If evidence is insufficient, choose the less committal label and explain the uncertainty.

Return one JSON object with exactly these keys:
attribution, action_level, supporting_quote, source_url, rationale, uncertainty.
supporting_quote must be an exact substring of response_evidence_quote_excerpt, or an empty string.
response_source_urls is a semicolon-separated list; source_url must be exactly one URL from that list, or an empty string.
rationale should be concise and evidence-based. Do not reveal hidden chain-of-thought; provide a short decision summary.
"""


def _client() -> OpenAI:
    """Create an OpenAI-compatible client.

    Ollama's local OpenAI-compatible endpoint does not require a real API key.
    For other providers, set OPENAI_API_KEY in the environment or .env file.
    """
    base_url = os.getenv("OPENAI_BASE_URL")
    api_key = os.getenv("OPENAI_API_KEY")

    if not api_key:
        if base_url and ("localhost" in base_url or "127.0.0.1" in base_url):
            api_key = "ollama"
        else:
            raise RuntimeError(
                "OPENAI_API_KEY is not set. For local Ollama, set "
                "OPENAI_BASE_URL=http://localhost:11434/v1 and "
                "OPENAI_API_KEY=ollama in your .env file."
            )

    kwargs: dict[str, Any] = {"api_key": api_key}
    if base_url:
        kwargs["base_url"] = base_url
    return OpenAI(**kwargs)


def classify_record(record: dict[str, Any], model: str | None = None) -> dict[str, Any]:
    """Classify one input record and parse the JSON response."""
    client = _client()
    payload = {
        key: ("" if value is None else str(value))
        for key, value in record.items()
    }
    selected_model = model or os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    response = client.chat.completions.create(
        model=selected_model,
        temperature=0,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": json.dumps(payload, ensure_ascii=False)},
        ],
    )
    content = response.choices[0].message.content or "{}"
    result = json.loads(content)
    result["finding_id"] = payload.get("finding_id", "")
    result["model"] = selected_model
    return result
