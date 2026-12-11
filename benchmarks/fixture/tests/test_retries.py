import unittest
from retries import retry_after


class RetryTests(unittest.TestCase):
    def test_first_attempt(self):
        self.assertEqual(retry_after(4, 1, 100), 4)

    def test_second_attempt(self):
        self.assertEqual(retry_after(4, 2, 100), 8)

    def test_cap(self):
        self.assertEqual(retry_after(4, 7, 30), 30)
