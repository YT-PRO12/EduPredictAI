## Change summary
<!-- Describe the student assessment, model, API, or dashboard behavior changed. -->

## Data and model integrity
- [ ] Training, validation, and test separation is preserved.
- [ ] Preprocessing is fitted only on training data.
- [ ] Class balance and suitable metrics (precision, recall, F1, calibration where relevant) are reviewed.
- [ ] Model/data version and assumptions are documented.
- [ ] No real student records or personally identifying data are committed.

## Decision-support boundaries
- [ ] A risk prediction is presented as an indicator for review, not a definitive judgment about a student.
- [ ] Missing, invalid, or out-of-range inputs produce understandable behavior.
- [ ] Intervention suggestions remain human-led and non-punitive.
- [ ] Changes to assessment identifiers or persistence contracts include regression tests.

## Verification
```text
<!-- Include exact Python, API, frontend, and test commands actually run. -->
```
- [ ] Relevant model, API, and UI checks pass.
- [ ] Notebook or training output is reproducible from the documented data snapshot.

## Reviewer notes
<!-- Explain evaluation limits, data changes, and deployment impact. -->