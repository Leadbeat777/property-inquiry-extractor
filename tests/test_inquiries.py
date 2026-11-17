"""Run sample inquiries through the live model and print the extracted fields for review.

Usage (from the project folder, with a valid ANTHROPIC_API_KEY in .env):
    python tests/test_inquiries.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from extract_inquiry import build_client, extract_fields, print_fields  # noqa: E402

INQUIRIES = [
    "I am looking for a 3-bedroom house in Kileleshwa, budget around 80k per month",
    "Do you have any bedsitters near Westlands under 20k?",
    "Hi, I want to buy a 2 bedroom apartment in Kilimani, my budget is about 12.5m",
    "Looking for something in Ruaka. Not sure yet what I need.",
]


def main() -> None:
    sys.stdout.reconfigure(errors="replace")
    client = build_client()
    for inquiry in INQUIRIES:
        print(f"\nInquiry: {inquiry}")
        print_fields(extract_fields(client, inquiry))


if __name__ == "__main__":
    main()
