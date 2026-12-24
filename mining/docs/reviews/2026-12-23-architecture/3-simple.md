# The simple version, actually run

**Verdict:** one pass over 250 lines found the right words but was careless about clips: 8 good cards, 6 borderline, 6 bad. The failures look fixable with a few prompt rules and a small timing check, so build this version first.

I wrote the 20 cards in about 3 minutes, before opening card-algorithm.md or the gold set; they're unchanged (`simple/cards.md`).

## Results

"Good" means it meets the doc's four properties, as far as text and timing show.

| | Cards |
|---|---|
| Good (8) | una morra, el folio, no le hace, poner peros, esta es la buena, estar cagado, esas madres, el juzgado |
| Borderline (6) | sin tapujos, al chile, atorar, un Benito (a cut with only a 0.14–0.22 s gap); derramarse (same, and 1.18 s long); sellar (opens on "Lo", with nothing to refer to) |
| Bad (6) | ciscado, retén, de chocolate (the host is defining the word, which the doc bans); roce, apendejarse (can't be guessed from the clip); igual y (trails off in "O sea…") |

- **By section:** lines 100–249 gave 8 good, 3 borderline, 4 bad. Lines 0–99 gave no good cards out of 5.
- **Definition clips:** if the learner likes hearing hosts define words, up to 3 bad cards become usable.
- **Timing script:** no clip contains two speakers or a noise event, but only 10 of 20 have 0.4 s gaps at both ends. The doc's literal confidence rule would also drop al chile.

**What timing can't tell me:** whether a gap is silent. The panel measured sound continuing a median 200 ms past Scribe's word ends, so a 0.2 s gap may be no gap. I also can't hear music, a murmured "mhm" or mishearings.

## Against the gold, lines 100–249

The gold marks 13 of my 15 targets as slang, a special sense or an expression. It labels juzgado "court" at only one of its three uses.

**Missed because I stopped at 20 (on my left-out list):** Total (= so anyway), verse pendejo, para chingar, varo, a huevo, ya ni modo, ahí te va, a cambio, comprobante de domicilio, agendar, tener validez. Asking for 30 should catch most.

**Never considered:** así de / como de (introducing a quote), por decir algo, ni las gracias, solo que, operativo, INE, che.

**Assumed known without checking:** mano, güey, no mames, pinche. This is the real hole: one pass can't see what the learner knows.

## What the full pipeline adds, and when

| Need | Starts to matter | Simple answer |
|---|---|---|
| Knowing what's known | Episode 1 | Search Anki for each target and doubtful word |
| Not repeating a card | Episode 2 | Search the mined deck |
| Recurrence across episodes | About 5–10 episodes (estimate) | Text search over transcripts |
| Consistent labels | When tuning a formula or joining a database | Not needed for cards |

Recurrence is 55% of the value formula, but only 1 of my 20 targets (derramar) also appears in the Radio Ambulante episode. Text search will miss senses (madre, cagado) and split expressions. That's the best case for labels, later.

## Bias

- I graded my own cards. The least certain "good" ones are folio (is it guessable?) and esas madres (0.28 s after an "eh").
- My task named the timing checks before I chose. I dropped para chingar because another speaker cuts in at 0.02 s; a naive pass might have kept it.
- The gold is also Opus work, so our agreement partly reflects shared taste.
- One run, one slang-heavy show; consistency between runs wasn't measured.
- The full pipeline has made no cards, so this doesn't show that simple beats it.

## Recommendation

1. Add four prompt rules (untested): no definition clips, guessable from the clip alone, no trailing ends, about 0.4 s of gap at both ends.
2. Ask for 30 cards, run the timing script, and search Anki for each target.
3. Cut the audio and have the learner grade the survivors.

Build per-word labelling only if those grades show failures it would fix.
