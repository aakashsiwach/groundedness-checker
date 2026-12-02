# Groundedness Checker

A small Python CLI that checks whether each sentence in an AI-generated answer is supported by a reference text.

This is a take-home-sized, deterministic baseline. It uses normalized content-token overlap plus a guard for conflicting numeric values. It does not call an external API and returns a verdict plus matching evidence for every claim.

## Features

- Accepts a reference document and an answer as text files.
- Splits the answer into sentence-level claims.
- Labels each claim as `supported`, `partially_supported`, or `unsupported`.
- Returns the reference sentence(s) with the strongest lexical overlap as evidence.
- Detects differing numeric values, so a reference saying "30 days" does not support "60 days".
- Produces JSON output.
- Includes three example cases and automated tests.

## Requirements

- Python 3.10+
- pip

The checker itself uses only the Python standard library. Pytest is used for tests.

## Run it

Clone the repository and enter the project directory:

```bash
git clone https://github.com/aakashsiwach/groundedness-checker.git
cd groundedness-checker
```

Create and activate a virtual environment (recommended):

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
source .venv/bin/activate
```

Install test dependencies:

```bash
python -m pip install -r requirements.txt
```

Run the checker:

```bash
python main.py --reference examples/reference.txt --answer examples/supported_answer.txt
```

Try the other examples by replacing the answer file with `examples/unsupported_answer.txt` or `examples/partial_answer.txt`.

## Example output

```json
{
  "overall_verdict": "supported",
  "claims": [
    {
      "claim": "Customers can return products within 30 days of purchase.",
      "verdict": "supported",
      "evidence": [
        "Customers can return products within 30 days of purchase."
      ],
      "explanation": "7 of 7 claim content terms match a reference sentence."
    }
  ]
}
```

The exact evidence and match counts depend on the input text.

## Run tests

```bash
python -m pytest -v
```

## How the checker works

1. The input strings are validated.
2. The reference document and answer are split into sentence-like units.
3. Each sentence is lowercased and tokenized into alphanumeric terms.
4. Common grammatical stop words are removed.
5. Numeric values are compared before lexical scoring. If the claim and a candidate reference sentence both contain numbers but the values differ, that sentence cannot support the claim.
6. For each answer claim, token coverage is calculated against each reference sentence:

   `coverage = matching claim content tokens / total claim content tokens`

7. The highest single-sentence coverage determines the verdict:
   - **Supported:** 80% or higher.
   - **Partially supported:** 40% to less than 80%.
   - **Unsupported:** below 40%, or a conflicting numeric value.

Evidence contains the reference sentence(s) that achieved the best non-zero coverage.

The overall verdict is `supported` only when every claim is supported; it is `unsupported` only when every claim is unsupported; otherwise it is `partially_supported`.

## Limitations and what I would improve

This implementation is intentionally lexical. It can miss paraphrases (for example, "one month" versus "30 days"), and it can incorrectly reward shared words when meaning changes without a numeric mismatch (for example, a negation). It also uses simple sentence splitting and number extraction, so dates, ranges, currencies, and quantities with units need more careful normalization.

With more time, I would replace token-overlap scoring with a claim-to-evidence entailment approach, add robust claim extraction, handle negation and unit-aware numeric comparisons, and test against a larger hand-labelled evaluation set. I would also identify required reference facts omitted from the answer.

## Project structure

```text
groundedness-checker/
├── groundedness/
│   ├── __init__.py
│   ├── checker.py
│   └── models.py
├── examples/
│   ├── reference.txt
│   ├── supported_answer.txt
│   ├── unsupported_answer.txt
│   └── partial_answer.txt
├── tests/
│   └── test_checker.py
├── main.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Design note

The checker deliberately avoids an LLM and external services. This makes the result reproducible and easy to inspect, while keeping the limitations visible. A lexical match is only a heuristic signal; it is not a guarantee that a claim is entailed by the reference.
