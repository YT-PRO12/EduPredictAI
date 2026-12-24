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
