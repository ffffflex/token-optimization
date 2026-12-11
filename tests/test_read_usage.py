import unittest
from scripts.read_usage import summarize


class UsageTest(unittest.TestCase):
    def test_subsets_not_double_counted(self):
        rows = summarize(['{"type":"item.completed"}',
                          '{"type":"turn.completed","usage":{"input_tokens":12,'
                          '"cached_input_tokens":7,"output_tokens":4,"reasoning_output_tokens":2}}'])
        self.assertEqual(rows[0]["total_tokens"], 16)
        self.assertEqual(rows[0]["cached_input_tokens"], 7)
        self.assertEqual(rows[0]["reasoning_output_tokens"], 2)

    def test_missing_optional_field_is_unknown(self):
        rows = summarize(['{"type":"turn.completed","usage":{"input_tokens":12,"output_tokens":4}}'])
        self.assertIsNone(rows[0]["reasoning_output_tokens"])
        self.assertIsNone(rows[0]["cached_input_tokens"])

    def test_cache_cannot_exceed_input(self):
        with self.assertRaises(ValueError):
            summarize(['{"type":"turn.completed","usage":{"input_tokens":12,'
                       '"cached_input_tokens":20,"output_tokens":4}}'])

    def test_missing_usage_is_not_zero(self):
        with self.assertRaises(ValueError):
            summarize(['{"type":"turn.failed"}'])
