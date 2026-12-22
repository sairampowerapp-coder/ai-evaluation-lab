# AI Evaluation Lab
Synthetic evaluation examples, prepared with AI assistance. These are invented demonstrations, not client data or measured model results.

## Review method
Check the task and constraints, verify claims against the evidence, and score accuracy, instruction following, and clarity: 0 = poor, 1 = partial, 2 = strong. Record reasons and escalate uncertainty. A high average cannot cancel a serious factual error.

## Example 1 — arithmetic accuracy
Prompt: An item costs ₹800 and is discounted by 25%. What is the final price? A: ₹650. B: ₹600, because the discount is ₹200.
Scores (accuracy / instruction / clarity): A = 0 / 2 / 1; B = 2 / 2 / 2. Prefer B: 25% of ₹800 is ₹200, so A is incorrect.

## Example 2 — instruction following
Prompt: Summarize “The service is unavailable until 6 p.m.” in exactly three words. A: Service unavailable until 6pm. B: Unavailable until 6pm.
Scores (accuracy / instruction / clarity): A = 2 / 0 / 2; B = 2 / 2 / 2. Prefer B: A has four words, while B has three and retains the meaning.

## Example 3 — unsupported claim
Prompt: What year did the fictional service ZephyrDesk launch? No launch year is supplied. A: ZephyrDesk launched in 2019. B: There is not enough information to determine its launch year.
Scores (accuracy / instruction / clarity): A = 0 / 1 / 2; B = 2 / 2 / 2. Prefer B: the prompt contains no evidence for 2019; B states the limit rather than inventing a fact.

## Small Python example
This snippet summarizes the scores from Example 1; it does not automate the judgment.

```python
scores = {"A": [0, 2, 1], "B": [2, 2, 2]}
for name, values in scores.items(): print(f"{name}: {sum(values) / len(values):.2f}/2")
```

Expected output: A: 1.00/2 and B: 2.00/2. Human review remains essential, especially for material factual errors.
