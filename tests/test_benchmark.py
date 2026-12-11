import unittest
from benchmarks.aggregate import aggregate
from benchmarks.run import evidence, quality


class BenchmarkTest(unittest.TestCase):
    def test_real_event_shape_counts_unique_command(self):
        command = {"id": "item_1", "type": "command_execution",
                   "command": "sed -n '2,5p' notify.py"}
        result = evidence([{"item": command}, {"item": command}])
        self.assertEqual(result["tools"], 1)
        self.assertEqual(result["read_calls"], 1)

    def test_c_rejects_swapped_values(self):
        fields = {"changed": [], "observed_failure": True}
        self.assertFalse(quality("C", "test_midnight_departure expected Monday; actual Tuesday. Routing passed.", fields)["pass"])
        self.assertTrue(quality("C", "test_midnight_departure expected Tuesday; actual Monday. Routing passed.", fields)["pass"])
        self.assertTrue(quality("C", "test_midnight_departure expected Tuesday but got Monday. Routing passed.", fields)["pass"])

    def test_c_accepts_explicit_actual_fixture_assignment(self):
        fields = {"changed": [], "observed_failure": True}
        answer = "test_midnight_departure sets departure_day to Monday, while the test expects Tuesday. Routing PASS."
        self.assertTrue(quality("C", answer, fields)["pass"])

    def test_median_change_and_missing_optional_field(self):
        def trial(arm, repetition, count):
            return {"scenario":"A", "arm":arm, "id":f"{arm}-{repetition}", "repetition":repetition,
                    "model":"fixture", "effort":"low", "quality":{"pass":True},
                    "seconds":2, "tools":1, "read_calls":1,
                    "usage":{"input_tokens":count, "output_tokens":10, "cached_input_tokens":70}}
        rows = [trial("baseline", 1, 100), trial("baseline", 2, 300),
                trial("optimized", 1, 150), trial("optimized", 2, 250)]
        result = aggregate(rows)["scenarios"]["A"]
        self.assertEqual(result["total_delta_percent"], 0)
        self.assertEqual(result["baseline"]["total"], {"median":210,"min":110,"max":310})
        self.assertIsNone(result["baseline"]["reasoning_output_tokens"])
        with self.assertRaises(ValueError):
            aggregate(rows[:-1])
