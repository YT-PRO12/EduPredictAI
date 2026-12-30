"""Pure formatting helpers for model explanation contributions."""
import math


def format_feature_contributions(feature_names, shap_values, limit=8):
    """Return the strongest finite SHAP contributions in a stable order.

    Positive values increase the model's positive-class score, negative values
    decrease it, and exact zero values are neutral. Feature prefixes added by
    sklearn's ColumnTransformer are removed for display only.
    """
    if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
        raise ValueError("limit must be a non-negative integer")

    names = list(feature_names)
    values = list(shap_values)
    if len(names) != len(values):
        raise ValueError("Feature names and SHAP values must have equal lengths")

    ranked = []
    for index, (name, raw_value) in enumerate(zip(names, values)):
        if not isinstance(name, str) or not name:
            raise ValueError("Feature names must be non-empty strings")

        try:
            value = float(raw_value)
        except (TypeError, ValueError, OverflowError) as exc:
            raise ValueError("SHAP contributions must be numeric") from exc

        if not math.isfinite(value):
            raise ValueError("SHAP contributions must be finite")

        feature = name.replace("num__", "").replace("cat__", "")
        direction = (
            "increases_risk" if value > 0
            else "decreases_risk" if value < 0
            else "neutral"
        )
        result = {
            "feature": feature,
            "contribution": round(value, 4),
            "direction": direction,
        }
        ranked.append((abs(value), index, result))

    ranked.sort(key=lambda item: item[0], reverse=True)
    return [item[2] for item in ranked[:limit]]


def normalize_risk_factors(factors):
    """Normalize model-produced contribution records for the public API.

    Malformed records and non-finite values are omitted. Direction is always
    derived from the displayed, rounded contribution rather than trusted from
    an upstream field, so a displayed zero is never labeled as risk-reducing.
    """
    if not isinstance(factors, (list, tuple)):
        return []

    normalized = []
    for factor in factors:
        if not isinstance(factor, dict):
            continue

        feature = factor.get("feature")
        raw_contribution = factor.get("contribution")
        if (
            not isinstance(feature, str)
            or not feature.strip()
            or len(feature) > 200
            or isinstance(raw_contribution, bool)
            or raw_contribution is None
        ):
            continue

        try:
            contribution = float(raw_contribution)
        except (TypeError, ValueError, OverflowError):
            continue

        if not math.isfinite(contribution):
            continue

        displayed_contribution = round(contribution, 4)
        direction = (
            "increases_risk" if displayed_contribution > 0
            else "decreases_risk" if displayed_contribution < 0
            else "neutral"
        )
        normalized.append({
            "feature": feature.strip(),
            "contribution": displayed_contribution,
            "direction": direction,
        })

    return normalized
