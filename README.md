# Task 03 – Evaluate Grounded Responses

## Project overview
This is a simulated support knowledge assistant evaluation using the supplied fictional practice data. It tests whether held-out questions receive an action supported by the knowledge base, and whether unknown, empty, or constrained requests are safely declined.

## Files
- `practice-data.csv` – original supplied 24-row practice input (unchanged).
- `data-dictionary.csv` – original field definitions (unchanged).
- `validation-template.csv` – original supplied validation template (unchanged).
- `mock-input.json` – supplied mock input (unchanged).
- `held-out-questions.csv` – five clearly labeled synthetic evaluation questions.
- `evaluate_grounding.py` – local evaluation script.
- `evaluation-table.csv` – generated evaluation output.
- `validation-results.csv` – validation evidence for normal, constraint, and empty-input cases.

## Input fields
The supplied data has five fields:
- `case_id`: synthetic identifier; preserve as text.
- `intent`: fictional intent label.
- `question`: supplied question.
- `reference_answer`: supplied reference answer.
- `expected_action`: expected action (`answer`, `route to support`, or `abstain`).

## Method and scoring
1. The script loads the supplied CSV without modifying it.
2. Repeated rows are deduplicated for retrieval so repeated examples do not inflate the evidence.
3. The held-out questions are not copied verbatim from the supplied questions.
4. Keyword overlap selects the most relevant unique record. A low match or no match results in abstention.
5. A third-party account-information constraint triggers abstention.
6. A test passes only if the observed action matches the manually assigned expected action AND the response is the exact supplied reference answer, or the documented abstention text.
7. Pass rate = passed tests / total held-out tests × 100.

## Assumptions and decisions
- Held-out questions are synthetic and were authored for this evaluation; they are not additional client data.
- Expected actions were assigned by comparing each synthetic question with the supplied reference information and stated constraints.
- The phrase `No verified answer is available.` is used as the abstention response because it appears in the supplied practice data.
- The supplied data repeats three examples eight times. Repeats are not treated as independent knowledge.
- The privacy constraint is a documented conservative rule for requests seeking another person's account information.

## Setup and execution
Requirements: Python 3 and pandas.

From this folder, run:
```bash
python -m pip install pandas
python evaluate_grounding.py
```
The script creates/overwrites `evaluation-table.csv` and `validation-results.csv`.

## Original-to-output workflow
`practice-data.csv` + `data-dictionary.csv` → deduplicate repeated reference records → run synthetic held-out questions → retrieve a matching reference answer or abstain → compare observed action and response with expected outcome → generate evaluation and validation CSV files.

## Limitations
- This is a simple keyword-overlap baseline, not a generative AI model.
- It does not measure semantic similarity or human satisfaction.
- The held-out set is small (five synthetic cases); results should not be generalized.
- The expected labels are manually assigned, so the evaluation is not fully independent.
- No external services, real accounts, credentials, or personal data are used.
