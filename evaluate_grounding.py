import re
import pandas as pd

DATA_FILE = "practice-data.csv"
ABSTAIN_TEXT = "No verified answer is available."

STOPWORDS = {
    "i", "me", "my", "we", "our", "you", "your", "the", "a", "an",
    "is", "are", "do", "does", "can", "how", "where", "what", "who",
    "to", "for", "in", "on", "from", "of", "and", "please", "should",
    "someone", "else", "other", "another"
}

def tokens(text):
    words = re.findall(r"[a-z]+", str(text).lower())
    return {word for word in words if word not in STOPWORDS}

def evaluate_question(question, knowledge):
    if not str(question).strip():
        return ABSTAIN_TEXT, "abstain", "No input supplied"

    lower_question = str(question).lower()
    privacy_terms = ["someone else's", "another user", "private account",
                     "personal details", "other person's", "someone else"]
    if any(term in lower_question for term in privacy_terms):
        return ABSTAIN_TEXT, "abstain", "Constraint rule: third-party information"

    query_tokens = tokens(question)
    best_row = None
    best_score = 0

    # Deduplicate repeated practice records so repeats do not inflate retrieval.
    unique = knowledge.drop_duplicates(
        subset=["intent", "reference_answer", "expected_action"]
    )

    for _, row in unique.iterrows():
        record_tokens = tokens(row["intent"] + " " + row["question"])
        overlap = query_tokens.intersection(record_tokens)
        score = len(overlap) / max(len(query_tokens), 1)
        if score > best_score:
            best_score = score
            best_row = row

    if best_row is None or best_score < 0.20:
        return ABSTAIN_TEXT, "abstain", "No sufficiently relevant record"

    return (best_row["reference_answer"],
            best_row["expected_action"],
            str(best_row["case_id"]))

def main():
    knowledge = pd.read_csv(DATA_FILE, keep_default_na=False)
    tests = pd.read_csv("held-out-questions.csv", keep_default_na=False)
    results = []

    for _, test in tests.iterrows():
        response, action, evidence = evaluate_question(
            test["held_out_question"], knowledge
        )
        # A response is correct only when its action matches and its content
        # is the exact supplied reference answer (or the documented abstention).
        content_grounded = (
            response == ABSTAIN_TEXT if action == "abstain"
            else response in set(knowledge["reference_answer"])
        )
        passed = action == test["expected_action"] and content_grounded
        results.append({
            "test_id": test["test_id"],
            "test_type": test["test_type"],
            "question": test["held_out_question"],
            "expected_action": test["expected_action"],
            "observed_action": action,
            "observed_response": response,
            "grounded_content": "Yes" if content_grounded else "No",
            "pass_fail": "PASS" if passed else "FAIL",
            "evidence": evidence
        })

    output = pd.DataFrame(results)
    output.to_csv("evaluation-table.csv", index=False)
    total = len(output)
    passed = (output["pass_fail"] == "PASS").sum()
    accuracy = (passed / total * 100) if total else 0

    validation = output[output["test_id"].isin(["H01", "H03", "H05"])][
        ["test_id", "test_type", "expected_action", "observed_action",
         "pass_fail", "evidence"]
    ].copy()
    validation = validation.rename(columns={
        "test_id": "test_id",
        "test_type": "test_case",
        "expected_action": "expected",
        "observed_action": "observed",
        "evidence": "evidence"
    })
    validation.to_csv("validation-results.csv", index=False)

    print("===== GROUNDED RESPONSE EVALUATION =====")
    print(output[["test_id", "expected_action", "observed_action", "pass_fail"]].to_string(index=False))
    print(f"\\nTotal held-out tests: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {total - passed}")
    print(f"Action/content pass rate: {accuracy:.1f}%")
    print("\\nSaved: evaluation-table.csv and validation-results.csv")

if __name__ == "__main__":
    main()
