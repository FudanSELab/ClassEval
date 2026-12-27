"""Run with python -B classeval_evaluation/test_pipeline_input.py."""
import json
import unittest
from unittest.mock import Mock, mock_open, patch

# Only exercise parsing. These helpers are used by other pipeline stages.
with patch.dict("sys.modules", {
    "func_timeout": Mock(), "scipy.special": Mock(), "path_util": Mock()
}):
    from test_pipeline import AutoTest


class PredictionInputTests(unittest.TestCase):
    def parse(self, predictions):
        parser = AutoTest.__new__(AutoTest)
        parser.eval_data = {"Demo": {"import_statement": []}}
        data = json.dumps([{"task_id": "Demo", "predict": predictions}])
        with patch("builtins.open", mock_open(read_data=data)):
            return parser.gen_code_list("demo.json")["Demo"]

    def test_flat_predictions_keep_order_and_duplicates(self):
        a, b = "class A: pass", "class B: pass"
        for values in ([], [a], [a, b, "", b, a]):
            self.assertEqual(self.parse(values), ["\n" + value for value in values])

    def test_nested_prediction_identifies_task_and_index(self):
        with self.assertRaisesRegex(ValueError, r"Demo: predict\[1\]"):
            self.parse(["class A: pass", ["class B: pass"]])

    def test_string_is_not_a_list_of_predictions(self):
        with self.assertRaisesRegex(ValueError, "Demo: predict must be a list"):
            self.parse("class A: pass")


if __name__ == "__main__":
    unittest.main()
