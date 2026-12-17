# Panel 3: expression recall and the review step (step 4)

Lens: are we measuring the right recall, and how should step 4 catch misses without flooding? Cost is no longer a constraint (1–3 episodes a week), so designs are ranked on accuracy only.

Note: `work/` (gold keys, runs) is not in this checkout, so I could not re-score by category. The numbers below come from the review docs; the protocol says what to compute.

## 1. 81% is the wrong number, and it is measured too generously and too harshly at once (fix first)

**Too harsh:** the 81% counts every gold expression. Test 2 (three-fix-tests) shows the blocking table plus the A1–A2 seed cuts expression nuggets from 146 to 75. Roughly half the gold can never block i+1 or become a card, and the doc says Sonnet's misses are "mostly basic" (*lo que*, *de…a*). Recall on what matters is probably higher than 81%, but nobody has computed it.

**Too generous, three ways:**
- **The key is one Opus pass.** Opus against itself gets recall 87. So about 13% of what one Opus run lists, the next run doesn't. Any single run, Opus included, is missing things the key also misses. The true recall of every arm is lower than reported.
- **`score_ingest.py` matches on word overlap only (Jaccard ≥ 0.5).** It ignores `form` and `category`. A hit with the wrong citation form becomes a different item in `mining.db`. A hit with the wrong category (an idiom labelled `colocacion` or `MVC`) never blocks. Either one is a silent false-known that the scorer counts as a success.
- **It's type-blind on tokens.** An expression found at one occurrence and missed at the next makes that second span look i+1 (*ir* and *guindado* both look known). That's the expensive silent error from the 12-09 panel.

**Fix: report card-worthy recall (CW-R).**
- **Scope:** gold items in blocking categories (VID, shifted IRV, VPC, mexicanismo, marcador_discursivo, locucion, expresion_fija) and not in the A1–A2 seed.
- **Two numbers:** token recall (each occurrence) and type recall (each distinct item).
- **What counts as a match:** the same normalized form and a blocking category, not word overlap alone.
- **The reference:** an adjudicated pooled key (section 4), not a single Opus pass.

## 2. Recommended step 4: two independent passes, union, then a targeted ruling (rank 1)

**Evidence that unions work.**
- In the effort test, 4 Sonnet runs together missed only 25 of 229 gold items (89% recall). Single runs got ~80%.
- The items all four missed were the generous basic ones (*ya no*, *por qué*).
- So misses are correlated on basic items and much less so on real ones. That's the case where a union pays off.
- Opus-vs-Opus disagreement (F1 91) is the same signal from the other side.

**Design, per batch:**
1. **Pass A:** Opus, the current prompt.
2. **Pass B:** an independent second annotation. Test Opus×2 against Opus+Sonnet; a different model gives more diverse misses.
3. **Code merges the two passes:**
   - items both passes found (same form, overlapping words) are accepted without a ruling;
   - items only one pass found, in non-blocking categories, are accepted without a ruling: they can't block, so a false positive costs nothing.
4. **Ruling:** Opus sees only the card-worthy items one pass found and the other didn't, plus the lexicon candidates (rank 2).
   - It answers keep, drop or ask-you, with the reason.
   - **When unsure, keep.** A false card-worthy item costs one rejected card at writing time; a miss is silent.
5. **Ask you:** only for ruler "unsure" on mexicanismo or VID items. Cap it at about 10 per episode.

**Why this doesn't flood:**
- The ruling sees only the symmetric difference: about 13% of ~23 expressions per batch, so ~3–6 items, plus candidates.
- Basic items never reach the ruling or the ranking (blocking table plus seed).

**Cost:** ~16k tokens per pass and ~10–12k for the ruling, so ~45k per batch against 16k, and ~1.6M per hour-long episode (~$22 API-equivalent; ~3 Opus "batches" of ~9k output each per batch). Fine at 1–3 episodes a week. It needs the resumable `batches` table.

## 3. Lexicon and propagation candidates, judged in the same ruling (rank 2, a complement)

The point is candidates that don't come from the model, so its blind spots don't hide them. Code matches on ingest's lemmas, allowing up to 3 inserted tokens, clitic and pronoun variants, and reordering for verbal idioms.

**Sources, in value order:**
1. **Propagation within the episode:** every form found anywhere in this episode is searched across all its lines. Instances the passes didn't list become candidates. This targets the token-level silent error and bent repeats directly (*nos vamos a casar* found once, missed later).
2. **`mining.db` expression types** from earlier episodes and Anki-seeded expressions. This grows with the library, and Mexican forms recur.
3. **Open lexicons:**
   - English Wiktionary's Spanish idioms and phrases categories, and es.wiktionary's *locuciones adverbiales / preposicionales / verbales* categories. Bulk JSON comes from kaikki.org (Wiktextract), CC BY-SA.
   - PARSEME 1.1 Spanish verbal-MWE annotations, for VID, LVC and IRV patterns.
   - The DEM (Colegio de México) and the AML *Diccionario de mexicanismos* are good for checking but not licensed for bulk use. Use them for spot checks only.

**Limits:**
- Lexicons won't have new slang (*ir guindado*); that's what rank 1 is for.
- Literal matches (*en pleno* in its free sense) are why every candidate needs the ruling. Never auto-accept one.

## 4. A "what did you miss?" pass by Opus (rank 3: test as an arm, don't adopt blind)

**For:** it's cheaper than a full second pass and focused on gaps.

**Against:** it's anchored to the first list. Models tend to treat a given list as complete, or to pad the answer to show effort (collocations, basic items). Unlike rank 1, nothing has measured it yet. Run it as arm C in the protocol. It wins only if it matches rank 1 on CW-R.

## 5. Decisions API (rank last, drop it)

An Opus judge already ranked it last, it's a non-Claude bill, its Spanish is untested, and the user wants Claude only. The ruling in rank 1 does its job.

## Split and bent expressions

- **Score them apart.** Tag each pooled gold item as contiguous, split (inserted words) or reordered/clitic-moved, and report CW-R for each group. The doc says Opus catches bent forms and implies Sonnet doesn't, but nobody has measured it.
- **Format check (step 3):** a split expression's word set must include its verb and fixed part. Reject sets that hold only the inserted words.
- **Propagation (rank 2) is the main fix for bent repeats.**

## Test protocol (on the 10 gold batches, then a held-out episode)

**Pooled key:**
- Pool the items from Opus ×3, Sonnet ×2 (existing runs) and the lexicon/propagation candidates.
- An Opus ruling labels the pool.
- **You** label the card-worthy items where the passes disagree. An estimated 40–80 items, about 20 minutes. This is the first key that isn't Opus graded by Opus.

**Arms:**
- A: one Opus pass;
- B: Opus + Opus, union, ruling;
- B′: Opus + Sonnet, union, ruling;
- C: Opus plus a what-did-you-miss pass;
- D: the best of B/B′ plus lexicon and propagation.

**Pass thresholds** (pick the cheapest arm within 1 point of the best):

| Metric | Pass |
|---|---|
| CW token recall vs the pooled key | ≥ 95% |
| CW type recall | ≥ 97% |
| CW precision after the ruling | ≥ 90% |
| Split/reordered CW recall | ≥ 90% |
| Form match on hits (normalized) | ≥ 95% |
| Blocking-category agreement on hits | ≥ 95% |
| Stability: two full runs of the arm agree on CW items | ≥ 95% |
| Items sent to you | ≤ 10 per episode |
| Basic items reaching the top 50 of the ranking | 0 |

**Sample size:** with ~75 CW types, one miss moves recall 1.3 points, and the 95% CI at 95% is ±5. Add ~10 batches from a **new** episode as a held-out set. That gives ~150 CW items and ±3.5, and it also removes the leak in the seed list, which was fitted to these batches.

**Before building anything:** change `score_ingest.py` to report CW-R with form and category matching, and re-score the existing runs. If Sonnet's CW-R is already ≥ 95%, the user's "86%" worry is mostly the basic items, and step 4 can stay lean.
