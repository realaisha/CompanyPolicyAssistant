"""Run the test questions against the running service and write results.csv.

Fill in the outcome and notes columns by hand. Re-running overwrites them.
"""
import csv
import json
import os
import urllib.error
import urllib.request

URL = f"http://127.0.0.1:{os.getenv('PORT', '8000')}/ask"


def ask(question):
    request = urllib.request.Request(
        URL,
        data=json.dumps({"question": question}).encode(),
        headers={"Content-Type": "application/json"}
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        return json.load(response)


with open("test_questions.csv", newline="", encoding="utf-8-sig") as f:
    questions = list(csv.DictReader(f))

with open("results.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["id", "question", "answered", "answer",
                     "citations", "outcome", "notes"])

    for row in questions:
        try:
            result = ask(row["question"])
            cited = dict.fromkeys(
                f"{c['doc_id']}#{c['section']}" for c in result["citations"]
            )
            writer.writerow([
                row["id"], row["question"],
                str(result["answered"]).lower(), result["answer"],
                ";".join(cited), "", ""
            ])
        except (urllib.error.URLError, TimeoutError) as exc:
            writer.writerow([row["id"], row["question"], "", "", "",
                             "incorrect", f"request failed: {exc}"])
        print("done", row["id"])
