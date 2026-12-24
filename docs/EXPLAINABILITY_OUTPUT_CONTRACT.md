# Explainability output contract

EduPredict AI formats SHAP feature contributions for display in the student
risk explanation view. The formatter is a pure helper so its behavior can be
tested without loading model weights or the SHAP background dataset.

## Ordering and output

- Contributions are ranked by descending absolute SHAP value.
- Equal magnitudes preserve the original feature order.
- The default response contains at most eight features.
- `num__` and `cat__` preprocessing prefixes are removed for display.
- Contributions are rounded to four decimal places after ranking.

## Direction

| SHAP value | Direction label |
| ---: | --- |
| Greater than zero | `increases_risk` |
| Less than zero | `decreases_risk` |
| Exactly zero | `neutral` |

The direction is relative to the model's configured positive-class score. It
is not a causal explanation and should not be presented as proof that changing
a feature will change a student's outcome.

## Input validation

The formatter requires equal-length feature-name and contribution sequences,
non-empty feature names, finite numeric values, and a non-negative integer
limit. It fails explicitly rather than showing NaN, infinity, or misaligned
feature labels.

Run the focused tests from the repository root:

```bash
python -m unittest tests.test_explanation_direction_contract
python -m unittest tests.test_explanation_ranking_and_boundaries
```
