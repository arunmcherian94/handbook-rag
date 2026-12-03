# 2026-12-03: spend log actuals for every paid path (#70)

Fixes the follow-up "spend log records only `est_usd` outside spec 0015's runner". There's no spec: Arun approved it as a follow-up fix. No paid calls were made.

## What changed
- `paid-ask`, `paid-agent`, `paid-eval` (full mode): `actual_input_tokens`, `actual_output_tokens` and `actual_usd` come from the answer model's API usage, priced at `ANSWER_MODELS` (the table the estimates use). ask and eval count through `spend.CountingAnswerer`. The agent uses its record's summed per-step usage.
- `paid-embed`, `paid-ann`, `paid-permissions`, retrieval-only `paid-eval`: the actual fields are null and `actual_note` gives the reason, since the Embedder protocol returns no usage and rerank tokens aren't threaded through. The estimate is never copied into an actual field.
- A failed run with calls that returned is marked `partial`. A failed run where no call returned gets nulls.
- Spec 0014 AC-11's test pinned the agent spend record's keys. It now allows the four `actual_*` keys and asserts that `actual_note` is a fixed constant, so the line still carries no free text from the question.

## Gate catches
- **`make test`:** the AC-11 key-set test broke on the new keys (fixed as above). The first integration run failed only because Colima was down.
- **`/code-review`:**
  - *Important, fixed:* a failure after the answer model returned (e.g. in `parse_citations`) dropped the paid tokens, and the note wrongly said usage never came back. Eval had the same gap for its failing row. Fix: count usage in an answerer wrapper as each call returns.
  - *Nits, fixed:* the full-mode eval note claimed rerank was excluded, but full mode is dense only. Failed runs weren't marked partial. A missing price put the error text (free text) into `actual_note`; it's now a fixed `NO_PRICE` string.
  - *Nits, left:* `paid-agent-eval` still writes only `actual_usd` (two spend-line shapes). `log_spend` takes both `actual_usd=` and `actual=`. No spec ACs for this fix.

## Limitations
- Embedding and rerank spend has no actuals yet, so for ask, agent and eval, `actual_usd` covers the answer model only.
- The eval and embed/permissions `main()` wiring has no unit harness, so it's covered by reading the code and the shared helpers' tests.
