# Explainability lifecycle

The prediction pipeline is loaded once by `backend.model`. The explainability
module must not load a second copy of the model at import time.

## Runtime behavior

- Importing `backend.explainability` does not open model or SHAP background files.
- The first request that needs an explanation loads the saved background sample
  and builds a `shap.LinearExplainer` from the estimator in the supplied fitted
  pipeline.
- The explainer is cached for that exact estimator object and reused on later
  requests. A different estimator instance receives a different explainer.
- The preprocessor fitted with the prediction pipeline transforms student data
  before SHAP values are computed.
- Tests and controlled callers can inject an explainer without reading artifacts.

This avoids duplicate model deserialization and makes import-time tests possible
in environments where trained artifacts are intentionally unavailable.

## Interpretation boundary

SHAP values describe how model inputs contribute to the model output relative
to the selected background sample. They are not causal effects, interventions,
or evidence that changing a feature will change a student's outcome. Risk
factors must be presented with that limitation and reviewed in the context of
the model's validation and intended use.
