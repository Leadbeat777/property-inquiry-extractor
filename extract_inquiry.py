"""Property Inquiry Extractor: turns a raw WhatsApp inquiry into structured fields.

Usage:
    python extract_inquiry.py "I am looking for a 3-bedroom house in Kileleshwa, budget around 80k per month"
    python extract_inquiry.py            (prompts for a message)
"""

import json
import os
import sys
from pathlib import Path

import anthropic
from dotenv import load_dotenv

MODEL = "claude-haiku-4-5"

FIELDS = ["property_type", "bedrooms", "location", "budget_kes", "rental_or_sale"]

SYSTEM_PROMPT = """You extract structured data from property inquiries sent to a Nairobi property agent.
Read the inquiry and return ONLY a JSON object with exactly these keys:

{
  "property_type": string or null,
  "bedrooms": integer or null,
  "location": string or null,
  "budget_kes": integer or null,
  "rental_or_sale": "rent" | "sale" | null
}

Rules:
- property_type: the kind of property, in lowercase (for example "house", "apartment",
  "bedsitter", "studio", "maisonette", "townhouse", "land"). Use null if not stated.
- bedrooms: the number of bedrooms as an integer. A bedsitter has no separate bedroom,
  so use 0 for a bedsitter. Use null if not stated.
- location: the neighbourhood or area as written by the client, in title case
  (for example "Kileleshwa", "Westlands"). Use null if not stated.
- budget_kes: the maximum or target budget in Kenya shillings as a whole number.
  Convert shorthand: "80k" = 80000, "1.2m" = 1200000, "20,000" = 20000.
  Use null if no budget is given.
- rental_or_sale: "rent" if the client wants to rent or mentions a monthly budget,
  "sale" if they want to buy. Use null if it is unclear.
- Never guess. If the message does not state a value, use null.
- Output raw JSON only. No markdown, no code fences, no explanation."""


def build_client() -> anthropic.Anthropic:
    """Load the API key from .env (or the environment) and create a client."""
    load_dotenv(Path(__file__).with_name(".env"))
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        sys.exit(
            "Error: ANTHROPIC_API_KEY is not set.\n"
            "Next step: copy .env.example to .env and paste your API key into it."
        )
    return anthropic.Anthropic(api_key=api_key)


def extract_fields(client: anthropic.Anthropic, inquiry: str) -> dict:
    """Send one inquiry to the model and return the parsed field dictionary."""
    message = client.messages.create(
        model=MODEL,
        max_tokens=256,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": inquiry}],
    )
    raw = message.content[0].text.strip()
    # Strip a markdown code fence if the model adds one despite the instructions.
    if raw.startswith("```"):
        raw = raw.strip("`").removeprefix("json").strip()
    data = json.loads(raw)
    return {field: data.get(field) for field in FIELDS}


def print_fields(fields: dict) -> None:
    """Print each extracted field on its own line, marking missing values."""
    labels = {
        "property_type": "Property type",
        "bedrooms": "Bedrooms",
        "location": "Location",
        "budget_kes": "Budget (KES)",
        "rental_or_sale": "Rent or sale",
    }
    for field in FIELDS:
        value = fields[field]
        if value is None:
            value = "(not mentioned)"
        elif field == "budget_kes":
            value = f"{value:,}"
        print(f"{labels[field]:<15}: {value}")


def main() -> None:
    # Keep printing safe on Windows consoles that default to a legacy code page.
    sys.stdout.reconfigure(errors="replace")
    inquiry = " ".join(sys.argv[1:]).strip() or input("Client inquiry: ").strip()
    if not inquiry:
        sys.exit("Error: no inquiry was entered.\nNext step: run again and paste a message.")

    client = build_client()
    try:
        fields = extract_fields(client, inquiry)
    except anthropic.AuthenticationError:
        sys.exit(
            "Error: the API key was rejected.\n"
            "Next step: check ANTHROPIC_API_KEY in your .env file."
        )
    except anthropic.APIConnectionError:
        sys.exit(
            "Error: could not reach the AI service.\n"
            "Next step: check your internet connection and try again."
        )
    except anthropic.APIStatusError as err:
        sys.exit(
            f"Error: the AI service returned an error (status {err.status_code}).\n"
            "Next step: wait a minute and try again."
        )
    except json.JSONDecodeError:
        sys.exit(
            "Error: the AI reply was not valid JSON.\n"
            "Next step: run the inquiry again."
        )

    print_fields(fields)


if __name__ == "__main__":
    main()
