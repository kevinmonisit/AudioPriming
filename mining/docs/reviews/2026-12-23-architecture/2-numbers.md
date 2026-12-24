# Supply, demand and error impact

**Verdict:** ingest accuracy is not the constraint. With today's Sonnet labels, 29 of the 30 top-ranked candidates teach something truly unknown. The known model and clip yield cost more, and neither is built.

**[M]** = measured on the 300 gold lines (2,386 words, 17 min). **[A]** = assumed. "Truth" is the unreviewed Opus gold minus items I judged too basic [A]. Errors Opus and Sonnet share are invisible here. The sample is small: 52/64 has a 95% range of about 70–89%.

## 1–2. Supply against demand

**Known words [A]:** the 4,000 commonest lemmas plus the A1–A2 seed. Using 3,000 or 5,000 barely changes supply.

| Per episode | Mextalki, 30 min | Radio Ambulante, 40 min |
|---|---|---|
| Nuggets with an i+1 span, in the sample [M] | 31 | 33 |
| Scaled to the episode [A: sublinear] | 71–80 | 100–118 |
| Finished cards at 44–67% yield [A] | 31–54 | 44–79 |

Yield: 44% is the red team's 8 good cards in 18; 67% is 22 of 33 nuggets with a guessable clip (Opus-judged, before audio cuts).

**Demand:** 70–105 cards a week [A: all new cards come from mining].

| Episodes a week | Cards needed per episode | Bottleneck |
|---|---|---|
| 1 | 70–105 | Supply |
| 2 | 35–52 | About even |
| 3 | 23–35 | Learner |

## 3. What each error does

Rates are per 4,000 words, scaled from [M].

| Error | Rate | Learner experiences | Caught by |
|---|---|---|---|
| Missed expression | ~74, ~10 card-worthy | Card never offered | Nobody |
| Missed sense | ~47, ~18 card-worthy | Card never offered, or a second unknown in the clip (2–3 of 60 cards) | Nobody; the gloss shows the second unknown |
| Wrong citation form | ~17 | Possible duplicate | Learner, code |
| Different sense key | 45 of 84 differ in wording, none clearly in meaning | Possible duplicate | Writer (gets the line, not the key) |
| False cognate | ~39, ~5 on uncommon words | Word silently skipped (*periplo*) | Nobody |
| Wrong "known" | Unmeasurable without Anki | Too-easy card, or item never offered | Learner sees only the first |

**Invisible and it matters:** unknown items treated as known.

**Too-easy cards are the bigger problem.** Even with perfect labels, the design without triage offers 29 easy cards in 90 [M, on my judgement of "easy"].

## 4. What better recall buys

Of 44 missed expressions, 38 are seeded, never block, or are transparent. Six are card-worthy.

| Nuggets offered, of 64 | Run 1 | Run 2 | Finished cards per episode |
|---|---|---|---|
| Today | 52 | 55 | |
| Expressions 81→95% | 54 | 59 | +1 to 4 |
| Senses 75→90% | 55 | 56 | +1 to 4 |
| Both perfect | 59 | 61 | +3 to 9 |
| Two runs merged, no ruling | 56 | | |

- **Extra labels also cost cards,** by pushing spans to i+2.
- **Senses barely reach the learner at 3 episodes a week:** 24–28 of the top 30 are expressions.
- **Clip yield matters more:** 44→67% adds 16–27 cards per episode. One more episode adds 31–79.

## The opposite case

Accuracy hurts most at one episode a week and 15 cards a day. Supply is short, so the 9–12 lost nuggets in 64 become about 4–15 lost cards a week.

Misses are also systematic. Both runs missed *Total,* (so anyway), *che*, and *parar* (pull over, 2 of 2). Run 1 missed *va* (okay) 3 of 3. No later step reveals them. A short hand-kept list and a "make a card for X" command would fix this more cheaply than a review pipeline.

## Which fixes survive

**Do now**
- Prompt edits: one definition of "basic", spelling normalisation, no cognate flag when unsure. No experiment.
- Format check with one retry.
- Known-item triage (section C).
- A short list of known misses, grown from use.

**Only if cards run short**
- A second pass, without the ruling.

**Drop or defer**
- The step-4 variants, the ruling and the two sense designs.
- Same-or-new check: ask at card writing.
- Held-out key.
- Scorer v2: this analysis answers its main question.
- 34-miss review: at most 4 nuggets of 64 depend on it.

**Next:** the walking skeleton. Counting rejected cards, and why, measures yield and known-model error, the two largest unknowns.
