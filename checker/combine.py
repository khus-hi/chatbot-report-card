"""Combine the scores from code, the judge and your labels into one result."""


def add_judge_scores(run, verdicts, labels):
    """Fill in the answers code couldn't score. If a person labelled one, the person wins."""
    by_test = {row["test_id"]: row for row in verdicts if row["run_id"] == run["run"]}
    for result in run["results"]:
        result["scorer"] = "Code"
        row = by_test.get(result["id"])
        if result["status"] != "waiting" or row is None or row["verdict"] is None:
            continue
        if row["answer"] != result["answer"]:
            continue  # the verdict is about a different answer
        label = labels.get((run["run"], result["id"]))
        final = label or row["verdict"]
        result["status"] = "passed" if final == "pass" else "failed"
        result["scorer"] = "LLM judge"
        result["reason"] = row["reason"]
        if label == row["verdict"]:
            result["scorer"] = "LLM judge, and a person agreed"
        elif label:
            result["scorer"] = "A person, who overruled the LLM judge"
            result["reason"] = f"A person marked this as a {label}. The judge had said {row['verdict']}."
