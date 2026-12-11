# Technical Write-up: Company Policy Q&A Assistant

## How it works

1. Each numbered policy section becomes one chunk, embedded into an in-memory
   FAISS index.
2. The whole question and each of its parts are searched. The 6 best-scoring
   sections are kept.
3. If the best score is below 0.35, the service refuses without calling the model.
4. Otherwise `qwen2.5:1.5b` receives the sections as numbered lines and returns
   JSON: its working, an answer, the line IDs used, and `ANSWERED` or
   `NOT_COVERED`.
5. The code builds each citation, including the quote, from those line IDs.

## Results

On the 15 test questions: 8 correct, 3 correct refusals, 3 partially correct and
1 incorrect.

## Where it failed

In all four failures the needed section had been retrieved, so the errors came
from answer generation.

| # | What happened | Type of error |
|---|---|---|
| 7 | Lost laptop: said "immediately" instead of within 24 hours, and left out the police report for theft | Detail and condition dropped |
| 10 | NGN 25,000 gift: said it can be kept, treating it as within the NGN 15,000 limit | Wrong numeric comparison |
| 11 | Hotel claim: named the line manager but not Finance, needed above NGN 50,000 | Two policies not combined |
| 12 | Resignation: gave the NGN 150,000 repayment but ignored the annual leave question | Second part skipped |

Question 10 is the most serious: the answer is confident, has a real citation and
tells the employee the opposite of the policy.

## Problems found and fixed during development

- **Correct answers turned into refusals.** The first version asked the model to
  type `[1]` markers and refused when they were missing. A fixed JSON format
  with line IDs replaced this.
- **Every answer marked as not answerable.** A true/false `answerable` field came
  back `false` even beside correct answers. A `status` field with two named
  values, filled in after the answer, fixed it.
- **Test answers in the prompt.** The prompt examples contained answers to test
  questions, and the model copied one. The examples were removed.
- **Timeouts.** Sending 12 sections made some model calls time out, so the number
  was cut to 6.
- **Failures hidden as refusals.** Model errors now return HTTP 500.

## Known limitations

- A 1.5B model is unreliable at comparing amounts, applying conditions and
  answering multi-part questions.
- Answers vary between runs: question 10 was answered better in earlier runs.
  One evaluation run is therefore a limited measure.
- A citation proves the quote exists, not that it supports the answer. Some
  answers cite unneeded lines (questions 1 and 3) or miss a needed one
  (question 11).
- Splitting questions on punctuation and ", and" is simple and will miss other
  phrasings.
- The threshold, section count and prompt rules were adjusted using the test
  questions. Question 15 scored above the threshold and was refused by the model.
- The chunker expects headings in the form `## 1. Title`.

## What I would improve next

None of these has been tested yet.

1. Compare a larger model (such as `qwen2.5:3b`) on accuracy and response time.
2. Answer each part of a multi-part question in a separate model call, within the
   60-second limit.
3. Add a second check that the cited lines support the answer.
4. Write new test questions that were not used for tuning, and run each several
   times.
5. Add a re-ranking step so fewer, more relevant sections reach the model.