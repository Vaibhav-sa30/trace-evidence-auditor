# Pilot data

This folder contains a 12-row, stratified pilot subset derived from the supplied 1,120-row finding-level CSV.

- `pilot_inputs.csv`: the six fields passed to the model — finding ID, developer, finding-text excerpt, finding quote, recorded response-evidence quotation excerpt, and response-source URLs.
- `pilot_reference.csv`: reference annotations used only after predictions have been generated. It contains attribution, action level, and proportionality.

The pilot contains three examples for each recorded action-level class: no action level recorded, Acknowledged, Partial, and Substantive. Within each class, at most one row was selected per report; rows with longer recorded response quotations were prioritised, with finding ID as the deterministic tie-breaker. The 12 examples therefore come from 12 distinct reports. This is a convenience sample for a rapid prototype, not a representative sample.

The model input deliberately excludes adjudicated attribution, action-level, and proportionality labels. The reference file is kept separate to reduce label leakage.

The original full CSV is not included. This keeps the initial public sample small; check the source dataset's licence and redistribution terms before publishing larger extracts.

## Critical limitations

- The response-evidence field is an excerpt (up to 600 characters) from the supplied dataset, not the full retrieved source page.
- The source URLs are pointers. The prototype's substring check only tests whether the model repeats a quotation supplied in its input; it does not independently verify the quotation against the linked webpage.
- A missing response quotation and URL mean no response evidence was recorded in this row, not proof that no response exists anywhere.
- The reference annotations are comparison targets, not unquestionable ground truth.
