"""Three hand-written examples: supported, unsupported, and borderline."""

from checker import check_answer

REFERENCE = (
    "Customers may return unused items within 30 days of delivery. "
    "Items must be in their original packaging. "
    "Refunds are issued to the original payment method after the return is received. "
    "Shipping fees are not refundable."
)

CASES = [
    ("supported", "Customers may return unused items within 30 days of delivery."),
    ("unsupported", "Opened electronics are exchangeable for store credit."),
    ("in between", "A refund is sent after a return is received."),
]


if __name__ == "__main__":
    for label, answer in CASES:
        result = check_answer(REFERENCE, answer)[0]
        print(f"{label}: {answer}\n  -> {result.verdict} ({result.coverage:.0%} word coverage)")
