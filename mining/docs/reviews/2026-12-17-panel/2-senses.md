# Panel 2: sense-key drift and sense recall

Lens: items are lemma + sense. Evidence comes from the Dec 9–16 tests (`2026-12-09-three-fix-tests.md`). The gold data (`work/`) isn't in this checkout, and kaikki.org is blocked here, so nothing below was re-run. Every design comes with a test to run on the laptop.

## 1. Fix the answer key before tuning anything (highest leverage)

**Evidence:**
- Of the 34 misses in the fair run, about 13 are debatable gold labels: *pasar* = happen ×4–6, *papeles*, *parar* = pull over, *medio* = means, *mirar*.
- The gold is also inconsistent with itself (*pinche*, *pasar*).
- Haiku agreed with Sonnet on 13 of the 14 reachable misses.
- Dropping the 13 moves recall from 78/112 (70%) to 78/99 (79%), and cuts the measured 12.6 false-knowns per 1,000 to roughly 8 (estimate).
- No sense design can be judged while the target moves by about 9 points.

**Fix:**
- Add one clause to the prompt's test: *"…would an **English-speaking** learner misunderstand? If the English word for the basic meaning carries this meaning too (papers, stop, pass), no sense."* This is the real failure mode for this learner.
- Re-label the gold senses with the same prompt (D29).
- Then you adjudicate only the disagreements between Opus and a second labeller: about 40 tokens, about 15 minutes.
- Score **per item-sense** (a distinct lemma + sense found at least once), not per token. A missed occurrence costs nothing if another occurrence is caught. Misses cluster by lemma (*migración* ×4), so per-token recall overstates what independent repeats would buy.

## 2. Design A: no keys at ingest. Gloss now, identity by example later (recommended)

**Evidence:**
- Keys drift only because the model writes key text: same key 39/84 (46%).
- The menu fixes this (45/45 IDs copied) but adds nothing to recall (26/41 found with the fair menu, 29/41 without).
- Its costs: about 6k input tokens per batch (+35% on an episode's ~0.6M), one broken batch, three skipped words, and a 170k-token spike on b09.
- It also makes the ingest prompt differ from the gold's prompt.
- So the menu buys consistency at a high price, and that consistency can be had after ingest.

**Design:**
- **Ingest:** `sense` is `null` or a free English gloss (`"documents, paperwork"`). No key and no menu. The prompt stays identical to the gold's.
- **The `senses` table:** opaque IDs. Each sense is defined by **anchor examples** (2–3 sentences plus a gloss), not by a string. Anki cards become anchors too: a Migaku sentence, or the definition on an ES1K card. Every lemma gets an explicit **BASIC** anchor.
- **The resolver** (replaces D32 step 6) runs after the format check, only on tokens with a gloss whose lemma already has senses. That's about 5% of tokens, about 200 per episode, 2–3 Haiku calls of 100 items each. Question: *"which listed sense, BASIC, or NEW?"*
  - **Split-biased:** a merge into an existing sense or into BASIC needs **two votes to agree** (Haiku plus a second sample or Sonnet). `claude -p` gives no probabilities, so agreement stands in for "merge only when sure".
  - Otherwise the token becomes a NEW provisional sense.
- **Lazy consolidation:** when a lemma that's a nugget candidate has 2 or more provisional senses, one call sees all of that lemma's examples and proposes merges. Same two-vote rule.
- **Costs:** a wrong merge is a silent false-known (you never see it). A wrong split is one duplicate "too easy" card, which is visible and fixed by a merge on feedback. Thresholds follow from that.
- **The card writer is a second detector.** It outputs the nugget's gloss in context. If that differs from the item's sense, the item is re-keyed before the card exists. Otherwise a *papeles* card would be filed under basic *papel*, and maturing it would wrongly mark *papel* = paper as known.

**Test A** (on data the anchors never saw):
- **Data:** 20 new batches (one new Lecumberri episode, one new Radio Ambulante episode), cut with `gold_batches.py`.
- **Anchors:** the adjudicated 10 gold batches plus the seed.
- **Gold identity:** Opus high labels each glossed token as an anchor ID, BASIC or NEW. You settle the disagreements.
- **Hard negatives:** add 30 pairs (*pedo* problem/drunk, *coyote* animal/smuggler, *padre* cool/father, *papel* role/paperwork, *mano* hand/bro).
- **Run:** Sonnet medium ingest → resolver (`claude -p --model haiku`, then the second vote).

| Measure | Pass mark |
|---|---|
| Wrong merges (into an anchor or BASIC) | ≤ 1% of resolved tokens, **and 0/30** on the hard negatives |
| Same item-sense → same ID (pairwise) | ≥ 95% (free keys: 46%) |
| Wrong splits | ≤ 10% |
| Added tokens per episode | ≤ 50% of the menu's (~216k) |
| Format failures | no more than ingest without a menu |

## 3. Design B: recall comes from coverage and elicitation, not from second-guessing

**Evidence:**
- The targeted yes/no check recovered 1/14.
- The menu listed *papel*, *sacar*, *parar*, *jalar* and Sonnet still said basic.
- The real remaining misses are lemmas no list covered: *che*, *INE*, *Total*, *Ahuevo*, *federales*, *forma*.
- The blind seed covered only 19 of 48 special-sense words (40%).

**Design:**
1. **Risk inventory from a dictionary, not invented:**
   - Take the Spanish entries of English Wiktionary (kaikki.org JSONL). Keep senses tagged *Mexico*, *Latin America*, *colloquial*, *slang*, *vulgar*, *figurative*, *law*, *initialism*.
   - Use it only as a list of **risky lemmas**, plus anchors for the card writer. Never offer it as a menu: *pasar* has 20+ senses and would create spurious splits.
2. **Forced gloss for risky lemmas:** ingest glosses every content word whose lemma is on the risk list, about 100 tokens per batch, about 400 output tokens. Code (or the resolver) then compares the gloss with the BASIC anchor. Writing out a meaning is a different act from judging "special?", which is the question that failed.
3. **The card writer** reports any *other* word in the span used in a non-basic sense (no extra call). That catches misses exactly where they would cause an i+2 dud.

**Test B:**
- **Coverage** (code only): the Wiktionary risk list covers ≥ 60% of the adjudicated gold special-sense words (blind seed: 40%).
- **Recall:** ingest the 20 new batches with and without forced gloss.

| Measure | Pass mark |
|---|---|
| Item-sense recall (adjudicated gold) | ≥ 90% |
| Sense precision | falls ≤ 5 points from 72 |
| Silent false-knowns (Test 3 definition) | ≤ 5 per 1,000 |

If forced gloss misses the mark, keep only part 3 and accept the rate.

## 4. Fix the seed conflict mechanically

**Evidence:**
- Nearly all of the 32 wrong flips came from seed entries the prompt forbids: *bueno*/*pues* = well (12), *bien* = very (7), *mira* (5), *este*.

**Fix:**
- Keep one rules file (`mining/prompts/sense-rules.yaml`) holding the don't-give list (function uses, slang-only lemmas, tags) and render it into `ingest.md`.
- A lint fails any seed or anchor entry whose lemma and meaning are on that list.
- Those uses become **BASIC anchors** (*bueno* "well" → BASIC; *este* "um" → hesitation), so the resolver is steered *away* from them.
- Every surviving seed entry must pass the prompt's own test on an example sentence (one batched Haiku call). Target: 0 lint violations.

## 5. Rejected

- **Embeddings or clustering:** a few examples per lemma, slang, no calibrated threshold. A wrong merge is the expensive error, and an LLM with anchors is easier to bias toward splitting.
- **A Wiktionary sense menu at ingest:** too fine-grained. It recreates the strict-gold problem.
- **The targeted yes/no re-check:** measured at 1/14 recovered and 32/176 wrong flips.
- **Lazy *detection*:** a sense never detected never becomes a candidate. Only *identity* can be lazy.
