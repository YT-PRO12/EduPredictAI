import unittest
from types import SimpleNamespace
from unittest.mock import patch

import backend.explainability as explainability


class FakePreprocessor:
    def transform(self, frame):
        self.last_row = frame
        return [[frame["attendance"]]]

    def get_feature_names_out(self):
        return ["num__attendance"]


class FakePipeline:
    def __init__(self, model):
        self.named_steps = {
            "model": model,
            "preprocessor": FakePreprocessor(),
        }


class FakeExplainer:
    def __init__(self, values):
        self.values = [values]
        self.calls = []

    def __call__(self, transformed):
        self.calls.append(transformed)
        return SimpleNamespace(values=self.values)


class ExplainabilityLifecycleTests(unittest.TestCase):
    def test_injected_explainer_runs_without_loading_model_artifacts(self):
        pipeline = FakePipeline(object())
        explainer = FakeExplainer([0.25])

        with patch.object(
            explainability, "_build_student_frame", side_effect=lambda data: data
        ):
            result = explainability.explain_student(
                pipeline,
                {"attendance": 0.85},
                explainer=explainer,
            )

        self.assertEqual(result, [{
            "feature": "attendance",
            "contribution": 0.25,
            "direction": "increases_risk",
        }])
        self.assertEqual(explainer.calls, [[[0.85]]])

    def test_default_explainer_is_created_once_per_estimator_instance(self):
        first_model = object()
        second_model = object()
        first_pipeline = FakePipeline(first_model)
        second_pipeline = FakePipeline(second_model)
        first_explainer = FakeExplainer([0.1])
        second_explainer = FakeExplainer([-0.1])

        with (
            patch.object(explainability, "_cached_model", None),
            patch.object(explainability, "_cached_explainer", None),
            patch.object(
                explainability,
                "_build_explainer",
                side_effect=[first_explainer, second_explainer],
            ) as build,
        ):
            self.assertIs(explainability._get_explainer(first_pipeline), first_explainer)
            self.assertIs(explainability._get_explainer(first_pipeline), first_explainer)
            self.assertIs(explainability._get_explainer(second_pipeline), second_explainer)
            self.assertEqual(build.call_count, 2)
            self.assertIs(build.call_args_list[0].args[0], first_pipeline)
            self.assertIs(build.call_args_list[1].args[0], second_pipeline)

    def test_invalid_pipeline_and_student_input_fail_with_clear_contracts(self):
        with patch.object(
            explainability, "_build_student_frame", side_effect=lambda data: data
        ):
            with self.assertRaisesRegex(ValueError, "preprocessor"):
                explainability.explain_student(
                    SimpleNamespace(named_steps={"model": object()}),
                    {"attendance": 0.5},
                    explainer=FakeExplainer([0.1]),
                )
            with self.assertRaisesRegex(TypeError, "dictionary"):
                explainability.explain_student(
                    FakePipeline(object()),
                    [0.5],
                    explainer=FakeExplainer([0.1]),
                )

    def test_multiclass_or_malformed_shap_output_is_rejected(self):
        with (
            patch.object(
                explainability, "_build_student_frame", side_effect=lambda data: data
            ),
            self.assertRaisesRegex(ValueError, "one scalar per transformed feature"),
        ):
            explainability.explain_student(
                FakePipeline(object()),
                {"attendance": 0.5},
                explainer=FakeExplainer([[0.1], [0.2]]),
            )


if __name__ == "__main__":
    unittest.main()
