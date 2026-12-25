"""On-demand SHAP explanations for the already-loaded prediction pipeline."""
from pathlib import Path
from threading import Lock

from backend.explanation_format import format_feature_contributions


BASE_DIR = Path(__file__).resolve().parent.parent
BACKGROUND_PATH = BASE_DIR / "models" / "shap_background.pkl"

_cached_model = None
_cached_explainer = None
_explainer_lock = Lock()


def _build_student_frame(student_data):
    """Import the dataframe dependency only when an explanation is requested."""
    import pandas as pd

    return pd.DataFrame([student_data])


def _build_explainer(model_pipeline):
    """Load the background sample and build SHAP only on first use."""
    import joblib
    import shap

    background_data = joblib.load(BACKGROUND_PATH)
    return shap.LinearExplainer(
        model_pipeline.named_steps["model"],
        background_data,
    )


def _get_explainer(model_pipeline):
    """Cache an explainer for the exact fitted estimator instance."""
    global _cached_model, _cached_explainer

    estimator = model_pipeline.named_steps.get("model")
    if estimator is None:
        raise ValueError("The fitted pipeline must contain a model step")

    if _cached_model is not estimator:
        with _explainer_lock:
            if _cached_model is not estimator:
                candidate = _build_explainer(model_pipeline)
                _cached_model = estimator
                _cached_explainer = candidate

    return _cached_explainer


def explain_student(model_pipeline, student_data: dict, *, explainer=None):
    """Explain one student without reloading the fitted prediction model.

    An explainer can be injected by tests or callers with a controlled SHAP
    lifecycle. The default path creates and caches it on first use.
    """
    if not isinstance(student_data, dict):
        raise TypeError("student_data must be a dictionary")

    named_steps = getattr(model_pipeline, "named_steps", None)
    if not isinstance(named_steps, dict) or "preprocessor" not in named_steps:
        raise ValueError("The fitted pipeline must contain a preprocessor step")

    preprocessor = named_steps["preprocessor"]
    transformed_student = preprocessor.transform(_build_student_frame(student_data))
    if hasattr(transformed_student, "toarray"):
        transformed_student = transformed_student.toarray()

    feature_names = preprocessor.get_feature_names_out()
    active_explainer = explainer if explainer is not None else _get_explainer(model_pipeline)
    shap_values = active_explainer(transformed_student).values

    try:
        if len(shap_values) != 1:
            raise ValueError("SHAP output must contain exactly one explanation row")
        values = shap_values[0]
        if len(values) != len(feature_names) or any(
            isinstance(value, (list, tuple)) or getattr(value, "ndim", 0) > 0
            for value in values
        ):
            raise ValueError("SHAP values must be one scalar per transformed feature")
    except (TypeError, IndexError) as error:
        raise ValueError("SHAP output must be a two-dimensional single-row array") from error

    return format_feature_contributions(feature_names, values)
