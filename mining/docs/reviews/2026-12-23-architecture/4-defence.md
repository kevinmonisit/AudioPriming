# The defence: what breaks if we simplify

**Verdict:** ship the simple version now with five small guards. B, D and E can all be recomputed later from audio + transcript; the learner's reactions and the exact audio can't.

[V] = checked in files, [I] = inferred. "Trial" = another reviewer's one-pass run (`arch/simple/cards.md`).

## What fails, and when

At 15 cards an episode: 15–45 in week 1, 390–1,170 by month 6.

| Failure | Evidence | Bites | Visible? | Cost to add later |
|---|---|---|---|---|
| **Second unknown in clip** | *dizque*'s test clip also holds *coyote*; neither model objected, though nobody asked them to check (`model-compare`) [V]. 10 of 20 trial cards name another possible unknown [V] | Week 1 | Yes | Low: prompt line |
| **Cards for known words** | Writer can't see 3,700 mature cards | Week 1 | Yes | Low: export list, check in code |
| **Bad cuts** | 27% of Lecumberri chunks have an edge gap ≤50 ms [V]. Trial: 0 of 20 that bad, 6 under 200 ms [V] | Week 1 | Yes | Low, if audio kept |
| **Mishearings** | *Script* for *Scribd* (11-29 panel) | Month 1 | Partly | Low |
| **Duplicates** | *güey* 71, *mano* 69, *no mames* 15 uses in 30 minutes [V]; the next Mextalki repeats them [I] | Weeks 2–8 | Yes | Low: pass in past cards |
| **Senses merged** | *pedo*: "enorme pedo" (problem), "hacerla de a pedo" (make a fuss), same episode [V]; a bare-word "done" list hides the second | Month 2 | **No** | Low: list item + meaning |
| **Silent misses** | 54 non-basic items in 150 of 493 Lecumberri lines [V], for 15 slots | Month 2+ | **No** | Low: log runners-up |
| **Feedback lost** | `FEEDBACK.md` is empty; reasons fade | Day 1 | **No** | **Impossible** |
| **Lists outgrow prompt** | ~5,000 entries by month 6 [I] | Month 4–6 | Partly | Medium: a database earns its place |

## Record from day one

**Can't be rebuilt:**
1. **The exact audio with its `scribe.json`, backed up off the laptop.** Two downloads of one Radio Ambulante episode ran 2,760 s and 2,893 s, shared speech shifted 45–110 s (`ads.json`) [V]; a re-download won't match the word times, so you'd pay to transcribe again. `work/` is gitignored [V].
2. **The first-hearing reaction:** fine / 2+ unknowns (which?) / knew it / bad audio / wrong meaning. Anki keeps the grade, not the reason [I].
3. **Dropped cards: tag and suspend, never delete.** The workshop's `park` and `known` delete them (§5) [V].
4. **A baseline before card 1,** plus a few random held-back items (12-09 panel, Phase C). Only needed as proof it works.

**Awkward to rebuild, nearly free now:**
5. **Source on every card:** slug, start/end seconds, exact text, item, meaning, date, prompt version. Word numbers alone are unsafe: `card-algorithm.md` ("Why transcript sentences aren't enough") says they skip audio events and `i1` is exclusive; in `chunks.json` they count events and `i1` is inclusive [V].
6. **Items skipped,** with reasons.

`shared/transcribe.py` still runs `ffprobe` and the ledger before saving the paid transcript [V].

## What I concede as premature

- **Measuring B before any card exists:** scorer v2, held-out set, new answer key, step-4 variants, sense designs. They chase recall; with 54 items for 15 slots, precision is the limit.
- **The 34-miss review as a gate.** About 13 are debatable (12-17 panel); the first 20 cards don't depend on it.
- **Second pass (D30), rating (D31), senses table (D32).** Re-keying 1,170 cards later is a small batch job [I].
- **Annotating every word.** Check only the clip's words.
- **The value formula.** Recurrence weighs 0.55, yet the two shows share 0 of 127 non-basic gold items [V].
- **Candidates table, top-up, background process, dashboard, API writing.** Anki plus a text file covers this volume.
- **"Silent errors are the expensive ones"** (12-09 panel) is half true: a missed sense inside a card shows at review. A second trial (25 picks) contained 13 of the first's 15 on the same lines [V], so misses look modest.

**The five guards I defend:** known-word check, second-unknown check, a cutter that rejects unclean gaps, a past-cards list with meanings, a dud log.

**Add on evidence:** a database after repeated duplicates; a senses table after real wrong-sense duds; ranking once good clips pile up.
