# Ingest at low vs medium effort (2026-12-04)

**Question:** can Sonnet 5.5 run the ingest step at low effort without losing quality?
**Answer:** not by the rule set in advance, but the gap is small. Medium is ahead by 2.7 points of expression F1, and the rule allowed 2.

## Setup

- **Prompt:** `mining/prompts/ingest.md`, the real ingest prompt.
- **Gold set:** 300 lines in 10 batches of 30, 2,386 words, cut with `mining/tools/gold_batches.py`:
  - Mextalki Lecumberri, lines 100–249 (casual chat);
  - Radio Ambulante "Antología centroamericana", lines 20–169 (narrated documentary).
- **Labels:** Opus at high effort, one subagent per batch.
  - 229 expressions: 25 Mexican slang, 204 other.
  - 39 collocations, scored apart.
  - Not yet reviewed by you.
- **Runs:** Sonnet at low and at medium effort, twice each, one subagent per batch.
- **Scoring:** `mining/tools/score_ingest.py`.
  - Expressions are matched by word overlap.
  - Single-word "expressions" are left out on both sides and counted as a format slip.
- **Files (local, gitignored):** everything is in `work/ingest-gold/`:
  - `batches/`, `gold/`, `runs/`;
  - `disagreements-<run>.md`;
  - `review.md`.

## Result (mean of two runs)

| | Low | Medium | Rule | Pass? |
|---|---|---|---|---|
| Expression F1 (no collocations) | 82.1 | 84.8 | within 2 | ✗ (2.7) |
| Lemma accuracy | 97.3 | 97.5 | within 1 | ✓ |
| Mexican slang: recall | 100 | 100 | no group −5 | ✓ |
| Other expressions: F1 | 82.1 | 86.0 | no group −5 | ✓ (3.9) |
| Broken output | 0 | 0 | no more | ✓ |
| Collocations: F1 | 36 | 60 | (counts less) | |
| Citation form: match / consistent | 91 / 100 | 93 / 95 | | |

**What the gap is made of:** six expressions that both low runs missed and at least one medium run found:
- *ves que*;
- *la voz de la experiencia*;
- *estar + gerundio*;
- *padre de familia*;
- *sueño americano*;
- *muchas veces*.

None of them is slang.

**What every run missed (25):** mostly items where gold is generous, such as:
- *ya no*, *por qué*, *hasta que*, *dentro de*;
- *un tiempo*, *algo así*, *poder + infinitivo*.

These lower recall equally at both efforts, so they don't affect the comparison.

## Weak spots at both efforts (prompt fixes, not effort)

- **Sense:** recall is ~50%. Sonnet leaves about half the non-standard meanings unmarked. This matters most, because senses are nuggets.
- **False friends:** flagged almost never (F1 0–22, 8 in gold).
- **Mentions:** F1 25–44.
- **Single-word "expressions":** 11–27 per run (*ahuevo*, *atorar*, *va*), although the prompt asks for multiword ones.
- **Cognates:** F1 ~65. The line between "guessable" and "not" is fuzzy.

## Caveats

- **Reference:** gold is Opus's labels, not yours. The review sheet (`work/ingest-gold/review.md`) lists each gold expression with how many of the 4 runs found it, plus items 2+ runs found that gold lacks.
- **Small slang group:** only 25 Mexican expressions.
- **Cost not measured:** runs were in Claude Code, so token counts aren't comparable to the API. Medium's extra cost is thinking tokens only.

## Prompt fix (same day)

**What changed:** the sense rule became a test. Would someone who knows only the word's first dictionary meaning misunderstand this line? The prompt then lists what gets a sense and what doesn't. Three more fixes went in:
- more false-friend examples;
- a definition of a mention;
- expressions must be at least two words.

**Example words:** the new examples come from outside the test lines. The old prompt's *ciscado* and *fachas* examples were removed, because they were in the test lines.

**Relabelled answer key:** Opus redid the gold senses and flags under the new rules (`work/ingest-gold-v2/`):
- senses fell from 187 to 91, mostly function uses such as *bien* = very and *como* = like;
- false friends rose from 8 to 17;
- expressions are unchanged apart from dropping the single-word ones.

**Results:** Sonnet at medium effort, scored against the relabelled gold.

| | Old prompt (2 runs) | New prompt (1 run) |
|---|---|---|
| Sense P / R | 51 / 75 | 62 / 79 |
| False friend F1 | 0–11 | 31 |
| Mention F1 | 36 | 42 |
| Mexican slang F1 | 74–83 | 98 |
| Single-word "expressions" | 21–27 | 0 |
| Citation form consistent | 95 | 100 |
| Other expressions: P / R | 97 / 77 | 99 / 69 |

**Trade-off:** the new prompt is more conservative about expressions. It drops:
- grammatical ones such as *hasta que*, *un poco*, *poder + infinitivo*;
- but also a few real ones: *estar de pinche*, *sin escrúpulos*, *padre de familia*, *sueño americano*, *estar + gerundio*.

## List-everything prompt (Dec 5, D28)

**What changed:** expressions became a listing task. Every multiword expression and construction is listed, however basic, and the known-words model decides what matters. The sense, false-friend and single-word rules from the fix above stay.

| | Old prompt (2 runs) | Strict prompt (1 run) | List-everything (1 run) |
|---|---|---|---|
| Expression F1 / recall | 85 / 80 | 83 / 72 | **87 / 82** |
| Other expressions F1 | 86 | 81 | **87** |
| Mexican slang F1 | 74–83 | 98 | 82 |
| Collocations F1 | 55–66 | 37 | 66 |
| Sense P / R | 51 / 75 | 62 / 79 | 61 / 80 |
| False friend F1 | 0–11 | 31 | **42** |
| Mention F1 | 36 | 42 | 25 |
| Single-word "expressions" | 21–27 | 0 | 6 |

**Mexican slang:** the drop is mostly not real misses.
- Four of the five misses are *estar cagado*. Gold lists it in one batch and not in another, and the prompt's "leave out *estar* + adjective" rule arguably excludes it. *Cagado* still gets its sense either way.
- The one clear miss is *pa' chingar*.
- **Fix:** gold and prompt should agree on whether *estar* + slang adjective is an expression.

**Mention:** the drop is one run's noise or a real regression. Re-run to know.

**Verdict:** list-everything is the best overall, and it's what D28 asks for. It's the ingest prompt from now on.

## Fair rebuild: same prompt for both models (Dec 5)

**What changed:** the answer key was rebuilt by Opus at high effort with the exact prompt Sonnet gets (`work/ingest-gold-v3/`). The old key had an extra expression nudge Sonnet never saw.

**Sonnet (medium) vs fair Opus key, 10 batches:**

| | Sonnet |
|---|---|
| Expression P / R / F1 | 92 / 81 / 86 |
| Mexican slang R / F1 | 95 / 86 |
| Collocations F1 | 62 |
| Sense P / R | 72 / 75 |
| False friend / mention F1 | 53 / 79 |
| Lemma accuracy | 96.8 |
| Single-word "expressions" | 8 |

**Noise floor:** Opus rerun on b01 + b06 against its own key gets expression F1 91 (R 87). Sonnet on the same two batches gets 72–81. On this small sample, about half of Sonnet's gap is real (it lists fewer expressions) and half is how much any run varies.

## Token measurement with `claude -p` (Pro plan, Dec 5)

One call per batch, no tools, the ingest prompt as system prompt.

| | Input | Output (thinking) | API-equivalent cost |
|---|---|---|---|
| Opus high, b01 | 7.1k | 9.1k (3.7k) | $0.24 |
| Opus high, b06 | 6.6k | 9.0k (4.8k) | $0.23 |
| Sonnet medium, b01 | 7.1k | 9.3k (4.3k) | $0.12 |
| Sonnet medium, b06 | 6.6k | 3.7k (0) | $0.06 |

**Per hour-long episode (~36 batches):**
- tokens: ~0.6M (Opus), ~0.4–0.6M (Sonnet);
- API list price: ~$8.5 (Opus), ~$2–4 (Sonnet); the Batch API halves this.
- The earlier estimates were about 2× too low: real output is ~9k tokens per batch, not ~3.3k.

**Lean calls vs subagents:** a lean call uses ~16k tokens per batch, against ~64k for a subagent.
