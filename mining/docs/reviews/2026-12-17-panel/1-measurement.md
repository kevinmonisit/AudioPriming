# Panel 1: measurement validity of ingest steps 1–4

Short verdict: no number so far can choose between Sonnet and Opus. Each one measures agreement with Opus, mostly on items that can't block a card. Run-to-run noise is as big as the gaps being compared, and the test batches have been used for development.

## Findings (most severe first)

**1. The headline metric doesn't measure harm to cards (critical).**
- Expression F1 counts *ir a + inf* (19 tokens in gold) the same as *no mames*. By card-algorithm.md, MVC, LVC and colocación never block. So most of the misses behind F1 86 (*lo que*, *ya no*, *hasta que*) can't hurt a card.
- `score_ingest.py` counts a match as a TP even when the citation form differs. But the form *is* the item's identity. Forms matched only 91–93%, so ~8% of "hits" become a different item, which means a split or a false known.
- Sense "TP" means both sides gave *some* sense. The key isn't compared. That's how 46% key agreement hid behind a recall of 75.
- The costly error is the **silent false-known**: a missed blocking expression or sense, a spurious cognate (23 extra cognate flags, and every cognate is treated as known), or a lemma that lands on a known Anki lemma. Except in Test 3, it's never measured directly.
- **Fix:** replace F1 with the two metrics in the protocol below.

**2. Circularity: there is no truth, only Opus (critical).**
- The key is Opus, with the same prompt. A shared Claude blind spot scores as correct for both models.
- The "noise floor" (F1 91) is Opus agreeing with itself on expressions. It's not accuracy, and it was never measured for senses, the field that matters most.
- The key is inconsistent. *estar cagado* is in one batch and not another, and *pinche* and *pasar* vary. About 13 of the 34 "missed senses" are arguably gold errors.
- So 12.6 false-knowns per 1,000 words has an unknown error, in both directions: gold strictness pushes it up, shared misses push it down.
- **Fix:** adjudicated truth (protocol steps 1–3).

**3. Noise is as large as every effect measured (high).**
- 95% intervals, treating items as independent (clustering by batch widens them about 1.5×):
  - expression recall 81 on 276: ±4.6 points;
  - sense recall ~75 on ~112: ±8;
  - slang recall 95 on ~25: roughly 76–99;
  - false friends (8–17 items): uninterpretable.
- Sonnet scored 72 and 81 on the **same two batches**. That 9-point swing is bigger than the Opus–Sonnet gap (~5) and the effort gap (2.7, judged against a 2-point rule).
- "Half the gap is real" rests on 2 batches and one Opus rerun. Strict vs list-everything was one run each. The menu's recall drop (84 to 78 of 112) is also within noise.
- **Fix:** at least 2 runs per arm. Paired comparisons on the items the two models disagree on (McNemar). Bootstrap CIs over batches. Never report a single F1 without its interval.

**4. The test set is a development set, and half of it is off-domain (high).**
- Three prompt rewrites, three key rebuilds, the A1–A2 seed and the leaked menu all used these 10 batches.
- Five of the 10 batches are narrated Central American documentary, not casual Mexican chat.
- Scores are optimistic for the target domain.
- **Fix:** freeze a held-out set from a new casual Mexican episode before looking at it.

**5. Scorer defects (medium).**
- If a run skips a word, the word drops out of sense TP/FN entirely (`if r is None: continue`). So broken batches (b06 in the fair run) *raise* sense recall.
- `prf` returns P = 1.0 when there are no predictions.
- Jaccard ≥ 0.5 lets a 2-word gold item match a 4-word run item.
- Lemma accuracy (96.8) includes function words and isn't split into silent and visible errors.
- **Fix:** count missing words as FN. Require a form match for an identity TP. Report content-word lemma errors by consequence.

**6. Unmeasured inputs to "known" (medium).**
- Precision of cognate flags is unmeasured.
- Ingest lemmas don't always match Anki's (Migaku `me` → `yo`).
- Wrong sense merges (D32) are untested.
- Each can create silent false-knowns that no metric above would see.

## Protocol (~3 hours of your time, under $3)

**Sources:**
- Opus key v3;
- 2 Sonnet runs and 1 Opus rerun (Pro allowance);
- **one non-Claude model** (a GPT- or Gemini-class chat model, same prompt, ~160k tokens, about $1–2). It's a candidate generator, not a key.

**Scope:** only *blocking-relevant* labels:
- expressions in the categories that can block, with citation form;
- special senses;
- cognate and false-friend flags;
- content-word lemmas.

**What you label:**
1. **Pooled disagreements (~150 items, ~1 h).** Every blocking-relevant item where the sources disagree, including the 34 sense misses. Decide each by the prompt's own test: *would I misunderstand this line knowing only the first meaning?* As the target learner, you are the right judge of that. Use the DEM or the AMM *Diccionario de mexicanismos* for slang. Send about 10 items you're truly unsure of to a native speaker.
2. **All agree (40 random items, 15 min).** This estimates the error rate in agreed labels.
3. **All missed (60 random lines, 6 per batch, ~45 min).** List every blocking item yourself, blind to the labels. This measures the shared blind spot that circularity hides.
4. **Held-out set (4 new batches, ~1,000 words, ~45 min).** Same steps 1–3 on a fresh Lecumberri-style episode.

**Metrics** (computed against your real mature-Anki known set):
- **A. Silent false-knowns per 1,000 words:** blocking items the model's labels make look known that truth says are unknown.
- **B. Card-candidate precision:** of the lines the model calls i+1, the share where truth agrees on both exactly one unknown **and the same nugget**. This is the best single predictor of card quality.
- **C. False-unknowns per 1,000 words** (visible duds). Secondary.

**Pass/fail** (pooled ~3,400 words, about 100–150 candidate lines):

| Check | Pass |
|---|---|
| Opus key vs adjudicated truth, blocking items | ≥ 92% correct (below 85%: re-baseline every earlier number) |
| Chosen model, A | ≤ 3 per 1,000, with the upper 95% bound ≤ 5 |
| Chosen model, B | ≥ 90%, with the lower 95% bound ≥ 83% |
| Sonnet over Opus | Sonnet's A no more than 1.5 per 1,000 above Opus's, B within 4 points, paired, mean of 2 runs. Otherwise Opus. |
| Held-out vs dev set, B | drop ≤ 5 points (more means overfitting: fix the prompt on dev only) |
| Format | 0 broken batches after one retry, in 40 calls |

**Afterwards:** a model change, a prompt change or a D30 reviewer is accepted only if it improves A or B on the **held-out set**, using the paired test.
