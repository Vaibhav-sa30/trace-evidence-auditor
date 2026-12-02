# Pilot data

This folder contains a small, stratified 12-row subset of the supplied finding-level dataset.

- `pilot_inputs.csv`: fields passed to the model. It deliberately excludes adjudicated attribution, action-level, proportionality, and severity labels.
- `pilot_reference.csv`: reference annotations used only after predictions have been generated.

The pilot was selected as three rows for each recorded action-level class: no action level recorded, Acknowledged, Partial, and Substantive. Rows were prioritised by the amount of recorded response quotation/source metadata, then by finding ID for deterministic tie-breaking.

## Field notes

The inputs include finding text and quote, evaluator/developer metadata, the finding source URL, recorded response quotation, response date, and recorded response source URLs.

The reference file contains the dataset's attribution, action-level, proportionality, and human-reviewed severity annotations. These are reference annotations, not unquestionable ground truth.

The original full CSV is not included. This avoids duplicating the complete source dataset in this prototype and keeps the initial public sample small. Check the source dataset's licence and redistribution terms before publishing larger extracts.

## Critical limitation

The response-source URLs are pointers. The CSV's response quotation is not a copy of the full source page. The prototype's substring check only tests whether the model repeats a quotation supplied in its input; it does not independently verify the quotation against the linked webpage.
