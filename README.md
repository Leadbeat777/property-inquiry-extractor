# Property Inquiry Extractor

A command-line tool that reads a raw property inquiry, such as a WhatsApp message from
a prospective client, and extracts the key details into structured data.

Instead of copying each message into a spreadsheet by hand, the agent runs the
inquiry through this tool and gets back the fields she needs.

```text
Inquiry: I am looking for a 3-bedroom house in Kileleshwa, budget around 80k per month

Property type  : house
Bedrooms       : 3
Location       : Kileleshwa
Budget (KES)   : 80,000
Rent or sale   : rent
```

## What it extracts

The tool returns five fields as JSON, then loads them into a Python dictionary and
prints each one.

| Field | Type | Why it matters |
| --- | --- | --- |
| `property_type` | text (for example `house`, `apartment`, `bedsitter`) | Sets which listings to show. A bedsitter and a townhouse need completely different results. |
| `bedrooms` | whole number (`0` for a bedsitter) | Filters out listings that are too small or too large, and avoids wasted viewings. |
| `location` | text (for example `Kileleshwa`, `Westlands`) | Narrows the search to the neighbourhoods the client will accept, which is usually the first filter a client cares about. |
| `budget_kes` | whole number in Kenya shillings | Decides which listings are affordable. Shorthand such as `80k` or `12.5m` is converted to a full number so it can be compared and sorted. |
| `rental_or_sale` | `rent`, `sale` or `null` | Rentals and sales are separate listing pools with different prices, agreements and commissions. |

Any field the client does not mention is returned as `null` and printed as
`(not mentioned)`. The tool never guesses a value, so the agent knows exactly what to
follow up on.

## Requirements

- Python 3.10 or newer
- An Anthropic API key (get one at <https://console.anthropic.com>)

## Setup

1. Open a terminal in the project folder.
2. Create and activate a virtual environment:

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\activate
   ```

   On macOS or Linux, use `source .venv/bin/activate`.

3. Install the dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

4. Create your `.env` file from the example and add your API key:

   ```powershell
   copy .env.example .env
   ```

   Open `.env` and replace `your_key_here` with your key:

   ```text
   ANTHROPIC_API_KEY=sk-ant-...
   ```

   Keep `.env` private. It is excluded from Git by `.gitignore`.

## How to run

Pass the inquiry as an argument:

```powershell
python extract_inquiry.py "Do you have any bedsitters near Westlands under 20k?"
```

Or run it without arguments and paste the message when prompted:

```powershell
python extract_inquiry.py
```

If something goes wrong, the tool prints what happened and what to do next, for
example when the API key is missing or rejected.

## Testing

`tests/test_inquiries.py` runs four sample inquiries through the live model. Three have
full details, and one is missing most of them, so you can check that the tool returns
`null` instead of guessing:

```powershell
python tests/test_inquiries.py
```

This makes live API calls and uses a small amount of API credit.

## How it works

The script sends the inquiry to Claude with a system prompt that defines the exact
JSON shape and the conversion rules, such as turning `80k` into `80000` and treating a
bedsitter as `0` bedrooms. The reply is parsed with `json.loads` into a dictionary,
and only the five expected fields are kept.

## Project structure

```text
property-inquiry-extractor/
├── extract_inquiry.py      # Structured system prompt, API call, JSON parsing, printing
├── tests/
│   └── test_inquiries.py   # Runs sample inquiries for review
├── requirements.txt        # Python dependencies
├── .env.example            # Template for your API key file
└── .gitignore              # Keeps secrets and local files out of Git
```

## Developed by

**Micah Jefferson**
