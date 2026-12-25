# Handoff: continuing the mining work in a cloud session

Written Dec 16, 2026, from a local Claude Code session. Read this first, then `mining/PLAN.md` and the review files listed below.

## Where the files are

- **Branch `gold-data`** (commit `0bcabc0`): `main` plus the `work/` folder, which is normally gitignored. It holds 311 files of working data: transcripts, the gold set, test batches and model runs. Audio files and `.env` files are left out.
- **Not on any branch yet:** recent edits to `mining/PLAN.md`, `docs/decisions.md`, `mining/docs/card-algorithm.md`, the two new review files below, and this note. They exist only on the laptop unless they get pushed (see the last section).
- **Not available in the cloud:**
  - The Anki collection copy and `anki_mature_forms.json` (15,295 word forms from mature cards). Both were in a temporary folder on the laptop. They're needed for `work/sense-tests/false_known.py`.
  - `secrets.env`.

## What has been decided and measured

**The pipeline:** transcript → batches of 30 lines → one Claude pass that labels every word (lemma, sense) and lists every multiword expression → checks → `mining.db` → i+1 audio cards in Anki.

**How it runs:** headless `claude -p` on the user's Pro plan, not the API.

```
claude -p --model sonnet|opus --effort medium|high --tools "" --no-session-persistence --output-format json --system-prompt "$(cat mining/prompts/ingest.md)" < batch.md
```

Score a run with `work/ingest-gold/check.py` and `mining/tools/score_ingest.py`.

**Measured cost:** about 16k tokens per batch, about 0.6M per hour-long episode. Opus uses 2.5–3× Sonnet's Pro allowance.

**Answer key:** v3, in `work/ingest-gold-v3/gold/`. It was written by Opus at high effort with the same prompt Sonnet gets.

| Measure | Result |
|---|---|
| Sonnet medium vs the key: expressions, precision / recall / F1 | 92 / 81 / 86 |
| Sonnet medium vs the key: Mexican slang recall | 95 |
| Sonnet medium vs the key: senses, precision / recall | 72 / 75 |
| Opus vs its own key (rerun) | F1 91 |

Most of Sonnet's expression misses are basic grammar (*ya no*, *por qué*, *poder* + infinitive) that the known-words model treats as known anyway.

**Sense tests** (written up in `mining/docs/reviews/2026-12-09-three-fix-tests.md`):

1. **A senses menu in the prompt.** It stops sense key drift: listed words got the same ID 45/45 times. It doesn't improve recall. The earlier good result came from hints that leaked from the answer key. A longer prompt also caused format problems: one broken batch, three skipped words, and one call that used ~170k tokens.
2. **An A1–A2 seed list counted as known.** It stops basic expressions from flooding the ranking.
3. **A targeted yes/no sense check with Haiku.** It failed: it recovered 1 of 14 misses and wrongly flipped 32 basic uses.
   - The flips came from the blind seed list giving *bueno*, *pues*, *bien*, *mira* and *este* special senses, which the ingest prompt forbids.
   - It also showed the answer key is stricter than the prompt's own test. So the measured rate of 12.6 false-knowns per 1,000 words is too high.

**Open review sheet:** `work/sense-tests/review-34-misses.md` lists the 34 gold senses Sonnet missed. Each one needs a keep or drop decision.

**Other reading:**
- Adversarial panel and verification plan: `mining/docs/reviews/2026-12-09-adversarial-panel.md`.
- Decision log: `docs/decisions.md`. D29–D32 are the newest.

## The task in progress (the user's latest request)

The user will use Claude Code with **Opus** and cares most about **accuracy**. The steps:

1. **Run an adversarial panel of subagents on the plan up to step 4.** The four steps:
   1. Settle the 34 misses (keep or drop).
   2. Fix the seed list so it follows the ingest rules, and add slang, acronyms and paperwork senses.
   3. Build a walking skeleton: one episode → `mining.db` → a few real cards in Anki.
   4. A 4–6 week trial (the user reviews at this step).
2. **Write the full plan and settle the models with the user before running more tests.** Since the user is on Opus, re-decide whether ingest runs on Opus at high effort.
3. **Then loop: test → have Opus at high effort check the results as the answer key → fix → retest.** Watch especially for sense drift, and for anything else that could make cards worse or slow learning. Keep going until the work reaches step 4, then stop for the user's verdict.

## The user's standing rules

- Explain the design first. Write code only after a go-ahead.
- Commit only when asked. Never commit `secrets.env`, the workshop mp3 or `.agents/`.
- Never enter or write API keys; the user adds them.
- Don't download or install software without asking.
- The Anki collection is private: read only copies, never write to it, never send it anywhere.
- Log every card critique in `mining/FEEDBACK.md` and turn it into a rule.
- `docs/decisions.md` style: summaries, not quotes; mark each decision's status; surface contradictions.
- "Jev" means the OpenAI Decisions API. Using it needs the user's OK, because it bills their OpenAI key.

## Caveat for the cloud

The tests call `claude -p` on the user's Pro login. A cloud session may not be able to run nested `claude -p` calls, or may bill differently. Check before running test batches. If it can't, run model calls as subagents instead and note that the token measurements won't be comparable.
