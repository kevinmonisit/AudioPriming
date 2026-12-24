# Scope: right path or rabbit hole?

**Verdict:** The goal and card design are right, but the current work is a rabbit hole: it perfects an automatic judge of what the learner knows, when at 1–3 episodes a week they can judge from a list.

## Keep / defer / cut

| Part | Call | Build only if… |
|---|---|---|
| A. Transcribe | **Keep** | Fix `shared/transcribe.py:33–34` first: it still records the cost before saving the paid file |
| B1–3. Label every word | Defer | 5+ of 20 cards have a second unknown, or you want comprehension % or fading primes (PLAN l.146–149) |
| B4–5. Second pass, ruling | Defer | over 25% of what you missed while listening was never offered |
| B6. Sense keys, seed list | Defer | cards duplicate, or a new meaning gets skipped |
| B7. mining.db | Defer | a flat card log stops being enough |
| B8. 1–5 rating; C. CEFR floor | **Cut** | – |
| C. Anki known model | Defer | you strike over half the list as known |
| D. Cutter | **Keep, simple** | Waveform rules if under 8 of 10 clips sound clean |
| D–E. All spans, scoring formulas | **Cut** | – |
| F. Claude writes cards, in session | **Keep** | – |
| G. Push to Anki | **Keep** | – |
| G. Dashboard, background process | Defer | doing it by hand becomes a chore |
| H. FEEDBACK.md | **Keep** | – |
| Fix: 34-miss review | **Cut as a gate** | Neither result changes the next step |
| Fix: prompt fixes | Defer with B | Spelling and register rules move to the pick prompt |
| Fix: scorer v2, held-out key, variants, model choice | **Cut** | B returns |

## Verified

- **13 cards are already written** (`work/model-compare/out-y.json`, Dec 2). They lack only a cutter and a push.
- **One reading finds plenty.** I picked 25 items from Lecumberri lines 100–249. By the gold labels, 22 had no second card-worthy item in the clip. Caveats: I'm the same model family as the gold, the docs had named some items, and ordinary unknown words weren't checked.
- **Easy clips exist.** 128 of 493 chunks are 3–25 words with Scribe gaps of 400 ms+ on both sides. The Nov 29 panel found such gaps silent ~80% of the time.

## Advice given, and what happened

- **Dec 9, l.18: "Get 20 real cards into Anki before building most of the plan."** Not followed, and I found no decision saying why. PLAN still makes its first card at step 4 (l.278).
- **Dec 9, l.35: defer the second review "until real duds trace back to ingest."** Dec 17 (l.36) made it a full second pass plus a ruling.
- **Dec 17 added** five pass marks, four variants, two sense designs and 1–3 hours of labelling. None of its six steps makes a card. Its remit was steps 1–4, so it couldn't question the order.
- **Nov 29, l.120: postpone the funnel.** PLAN l.280 still has it in the first dashboard pages.

**Work supporting work:** checkpoints are "required" (Dec 17, l.38) because two Opus passes span several usage windows. The scorer serves a model choice that existed only to save usage, which you've said doesn't matter.

**Tuned before observation:** every scoring weight and all five pass marks.

## Smallest system

1. Claude reads the whole numbered transcript and lists ~40 items: word range, meaning, other likely unknowns.
2. **You** strike what you know and flag second unknowns.
3. A cutter grows each range to real silence or rejects it.
4. Claude writes the cards; a script pushes them and appends to a log the next pick reads.
5. **You** play every clip, and note duds and anything you missed while listening.

**Size (estimate):** 250–300 lines of code, two prompts.

**Gives up:** ranking across episodes, comprehension %, fading primes, unattended top-up, automatic i+1.

## Where complexity earns its place

- **The cutter:** text can't reveal a bad cut, and Scribe's edges are measurably off.
- **One meaning per card, with register:** Haiku's worst errors were here. It belongs on the card, not in a key system.

## What would prove me wrong

Study the 13 written cards plus 7 new ones for a week. If one trigger fires, build that part; if several do, the fuller plan was right. The strongest test is your list of things you missed while listening: it checks recall against your ears, where every ingest score so far compares Claude with Claude.
