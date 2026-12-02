# TRACE Evidence Auditor

A small, reproducible pilot for auditing LLM classifications of developer responses to third-party AI evaluation findings.

## Research question

Given a finding and the response evidence currently recorded for it, can an LLM classify the developer's response while keeping attribution and action claims tied to the supplied evidence?

This repository starts with a **12-example pilot**, not a complete TRACE implementation. It is designed to make one narrow workflow inspectable:

1. Read a finding and its recorded response evidence.
2. Ask an LLM for structured attribution and action-level classifications.
3. Run deterministic checks on its quoted evidence and selected source URL.
4. Compare predictions with separately stored reference annotations.
5. Inspect disagreements rather than treating the reference labels as infallible ground truth.

## Repository structure

```text
trace-evidence-auditor/
├── README.md
├── .env.example
├── .gitignore
├── requirements.txt
├── data/
│   ├── README.md
│   ├── pilot_inputs.csv
│   └── pilot_reference.csv
├── notebooks/
│   └── evidence_audit.ipynb
├── scripts/
│   └── run_pilot.py
├── src/
│   ├── __init__.py
│   ├── classifier.py
│   ├── validator.py
│   └── evaluator.py
├── tests/
│   └── test_validator.py
└── results/
    └── .gitkeep
```

## Quick start

Requires Python 3.10+ and an API key for an OpenAI-compatible chat-completions endpoint.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your API key. Then run:

```bash
python scripts/run_pilot.py
```

Predictions and a compact evaluation summary are written to `results/`. The reference labels are loaded only after predictions have been generated. Run the deterministic validator tests with `python -m unittest discover -s tests -v`.

## Classification schema

**Attribution**
- `Explicit attribution`: the developer explicitly connects its response to the specific finding, evaluation, or evaluator.
- `No explicit attribution`: a potentially relevant developer response exists, but the supplied evidence does not explicitly connect it to this finding.
- `No response located`: no developer response evidence is supplied in the record. This describes the dataset record, not proof that no response exists anywhere.

**Action level**
- `None`: no response action is evidenced.
- `Acknowledged`: the concern is recognised, but no meaningful mitigating action is evidenced.
- `Partial`: some action is evidenced, but it does not fully address the finding.
- `Substantive`: concrete action addressing the finding is evidenced.

The model must abstain from upgrading a classification when the supplied evidence is insufficient. The categories are operational labels for this pilot; consult the source paper/protocol before treating them as a faithful implementation of the original study's full coding rules.

## What the validator checks

The validator checks whether:
- the model's supporting quotation is an exact substring of the supplied response-evidence quotation;
- the model's selected URL is one of the URLs supplied in the record;
- the output uses permitted labels and valid JSON fields.

**Important limitation:** the CSV contains evidence quotations and URLs, not the full retrieved source pages. Therefore this prototype does not independently verify that a quotation appears on the linked page, that the page is a primary source, or that the quotation semantically supports the classification. Those require source retrieval and human review. A passing deterministic check is not proof of evidential validity.

## Evaluation

The pilot reports exact agreement for attribution and action level, plus counts of invalid quotations, unsupported URLs, and malformed outputs. With only 12 examples, these are debugging signals, not reliable estimates of general performance. Review individual disagreements and expand the sample before drawing conclusions.

## Data and provenance

The `data/` directory contains a 12-row pilot subset derived from the user-provided 1,120-row finding-level CSV. Inputs and reference annotations are separated to reduce label leakage. The complete source dataset is not included in this repository. See [data/README.md](data/README.md) for selection and field details.

## Current limitations / next steps

- No live web retrieval yet; response evidence is limited to the dataset's recorded quotation and URLs.
- No source-page fetching or primary-source verification.
- No human adjudication interface.
- Small, stratified pilot only; no claim of benchmark-level performance.
- Next iteration: retrieve source pages, preserve page text and metadata, then test whether the model's quotation and classification are supported by the retrieved material.

## Research integrity

Do not interpret missing response evidence as proof that a developer never responded. Do not call a quotation "verified" merely because it matches a quotation already present in the input CSV. Keep model predictions, dataset annotations, and human adjudications distinct.
