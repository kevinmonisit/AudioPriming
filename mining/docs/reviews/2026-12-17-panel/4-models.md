# Panel 4: models and operations for ingest steps 1–4 (and what it means for cards)

Re-weighted for the user's latest input: 1–3 episodes a week, accuracy first, usage not a concern unless it actually blocks. Everything below runs in Claude Code (`claude -p` or in-session). The OpenAI Decisions API is dropped from the design.

## Ranked findings

### 1. Annotate with Opus at high effort; Sonnet was only ever the cheaper option
- **Evidence:** Sonnet medium scores expression F1 86 (R 81) against the fair Opus key. Opus re-run against its own key scores F1 91 (R 87), so roughly 5 points of real gap. Opus also catches bent and split forms (*nos vamos a casar* → *casarse*). Missed expressions and senses are the silent false-known errors the Dec 9 panel ranked most costly. D29 left Sonnet vs Opus open only because of allowance, and the user has now taken allowance off the table.
- **Caveat (circularity):** the key is Opus at high effort, so this gold set cannot show whether Opus at xhigh/max does better. Don't switch effort until the user has reviewed the gold (the 34 disputed misses). That human review is the only real accuracy check available.
- **Fix:** D29 resolved: Opus, high effort. Record the exact model ID from `--output-format json` with each batch.

### 2. Step 4 (review): a second Opus pass, not the Decisions API
- **Evidence against the API:** it can't write an open list (PLAN l.89), its Spanish is untested, and per the coordinator an Opus judge ranked it last (I couldn't find that result in the repo). The closest measured analogue is the Dec 16 narrow second check (Haiku): it recovered **1 of 14** misses and flipped **32 of 176** basic uses. A weak, narrow second opinion added noise, not recall.
- **Evidence for a second pass:** Opus-vs-Opus F1 91 / R 87 means two runs disagree on roughly 10% of items. Taking the union of two independent runs recovers items that a single run drops by chance.
- **Fix:** step 4 is a second, independent Opus annotation with the **batch boundaries shifted by 15 lines**. That also removes errors at batch edges. Code diffs the two runs, and step 5 (Opus, high) rules only on the disagreements, one call per batch that has any. New sense keys (step 6) are decided in the same ruling call against the D32 menu, and merged only when the ruling says "same". D30's goal (a different view) is kept, and the "different model" becomes the user reviewing disputes. **Test first** on b01, b03, b06 and b08: if items found only by the union and accepted by the ruling come to fewer than ~2 per 300 lines in the categories that can block (three-fix Test 2), drop the second pass.

### 3. Usage at 3 episodes a week: plausible but not certain to fit. Measure it; don't assume
- **Assumptions:** each batch is ~22k tokens (16k measured plus ~6k for the senses menu). Per episode: 36 batches × 2 passes = 1.6M, plus ruling ~0.4M, plus ratings ~0.1M ≈ **2M Opus tokens** (~6M a week at 3 episodes). The only data point on limits is that a subagent gold run (on the order of 1–3M tokens) hit one 5-hour cap. Opus uses 2.5–3× Sonnet's allowance, so one window likely holds ~0.4–1M Opus tokens.
- **Estimate:** **2–5 windows per episode, 6–15 a week.** One episode a week fits easily. Three fits if runs are spread over several days. The upper end may hit the weekly cap.
- **How to measure:** confirm `/model` offers Opus on this Pro plan. Read `/usage` before and after 3 batches, take the % per batch, then multiply by 36 × passes. If 3 episodes a week would use more than ~60% of the weekly limit, make the second pass Sonnet medium (still a second view, at ~⅓ the allowance) before cutting anything else.

### 4. Resumability is required, not optional
- **Evidence:** at 2–5 windows per episode, almost every episode will be interrupted. "Idempotent" in PLAN has no mechanism behind it (Dec 9 panel).
- **Fix:** a `batches` table keyed `(slug, pass, batch_idx)` with: line range, prompt_sha (ingest.md + menu version + batch text), model, effort, status (`pending|done|failed|limited`), attempts, tokens, raw_path.
  - Save each raw reply atomically to `work/<slug>/ingest/<pass>/bNN.json` (temp file, then `os.replace`), then write it to the database in one transaction.
  - On rerun, skip any batch that is `done` with the same prompt_sha.
  - On a usage-limit error, mark it `limited`, **stop the whole run**, print the reset time, and never retry into the limit.
  - Call with `claude -p --output-format json --max-turns 1` and no tools. The cap on turns guards against b09's 170k-token spike, and the JSON output gives per-batch usage for the measurement above.
  - A source feeds candidates only when every batch in both passes plus the ruling is `done` (same spirit as D12: no half-finished episodes).

### 5. Step 3 (format check): code, one retry
- **Fix:** keep `check.py`. On failure, retry once with the same model and the checker's error message appended. On a second failure, mark the batch `failed` and continue with the next. The longer menu prompt broke 1 of 10 batches (b06), and 3 batches skipped a word, so a retry path is needed.

### 6. Step 1 (build prompt): code, with the D32 ID menu
- The menu fixed key consistency (45/45 menu words answered with an ID). It didn't help recall, so don't expect it to. Remove function-word senses from the seed list (*bueno*, *pues*, *bien*, *mira*, *este*) before using it, since they caused the 32 flips.

### 7. Card writing (D26/D20): Opus, in a session
- D25 ruled out Opus only on cost (~3¢ a card); on Pro that reason is gone. Haiku lost 0–6 to Sonnet on exactly the items that matter (vulgarity, regional meaning). **Sonnet vs Opus has never been tested for cards.** With accuracy first, default to Opus at high effort, 5 cards per call. Run a 13-nugget blind test of Opus vs Sonnet only if allowance becomes tight.
- Volume is trivial: 10–15 new cards a day is ~20 calls a week. Top-ups run in the `mine` skill or a local scheduled task, never `claude -p` inside the LaunchAgent (Dec 9 panel). The D20 guessability gate moves into the card writer's existing clip accept/reject, with its own rule for discourse markers.
- D31 ratings: Opus, 50–100 items per call, once per new item-sense.

### 8. transcribe.py: "swap the two lines" isn't enough
- **Bug:** after the paid POST (l.29), three things can still fail before the file exists: `ffprobe` (l.30, `check=True`), `ledger.record` (l.33) and a non-atomic `write_text` (l.34). If any of them fails, there's no file, so the next run pays again. A partial write leaves a corrupt file that blocks the rerun.
- **Fix:** run ffprobe **before** the POST (the D12 cost check needs the minutes anyway). Right after `raise_for_status`, write `r.content` to `out.tmp` and `os.replace` it to `out`. Only then call `ledger.record`. Make `ledger.save` atomic. The worst case becomes one missing ledger line instead of a double charge.

### 9. Batch size 30 vs 60: don't test now
- Output (~9k tokens) scales with the number of lines and dominates usage. At 60 lines, only the ~5–11k of shared prompt is amortised, roughly 15–25% of total tokens. Meanwhile, longer outputs raised format failures and skipped words in the menu run, and a failed 60-line batch costs twice as much to retry. With usage not a concern, the expected gain is negative for accuracy. Revisit only if finding 3's measurement shows the design doesn't fit.

## Model assignment

| Step | Who | Effort | Note |
|---|---|---|---|
| 1 Build prompt | code | n/a | D32 ID menu, cleaned seed |
| 2 Annotate | Opus | high | D29 resolved |
| 3 Format check | code | n/a | 1 retry, then `failed` |
| 4 Review | Opus (2nd pass, shifted batches) | high | Sonnet medium only if `/usage` says it won't fit; drop if the 4-batch test shows <2 blocking items per 300 lines |
| 5 Ruling | Opus | high | disagreements only; disputes go to the user |
| 6 Sense check | Opus (inside 5) | high | no Decisions API |
| 7 Save | code | n/a | per-batch transaction, resumable |
| 8 Rating 1–5 | Opus | high | batched |
| Cards | Opus | high | in session or a local scheduled task; replaces D26's API Sonnet |
| Guessability (D20) | inside the card writer | n/a | Decisions API dropped |
