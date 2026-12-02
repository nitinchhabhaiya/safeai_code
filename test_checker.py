import unittest

from checker import check_answer
from examples import CASES, REFERENCE


class CheckerExamplesTest(unittest.TestCase):
    def test_hand_written_examples(self):
        expected = {"supported": "supported", "unsupported": "unsupported", "in between": "needs_review"}
        for label, answer in CASES:
            with self.subTest(label=label):
                self.assertEqual(check_answer(REFERENCE, answer)[0].verdict, expected[label])

    def test_detects_direct_negation_conflict(self):
        result = check_answer("Shipping fees are not refundable.", "Shipping fees are refundable.")[0]
        self.assertEqual(result.verdict, "contradicts")


if __name__ == "__main__":
    unittest.main()
