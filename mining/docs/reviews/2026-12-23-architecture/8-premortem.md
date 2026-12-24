# Pre-mortem: why the simple version died

**Verdict:** it finds the right items reliably, but picking first and cutting second leaves about 9 sound cards out of 40. Measure the silences before Claude picks, and don't let this turn back into a building project.

I picked 40 items from "Un México cashless" (`pod-1ff9fe53fd`). Fresh `claude -p` calls (Opus 5.6) then picked again from both episodes.

## Measured

"Silent" means 80+ ms below −45 dBFS in full.mp3. "Grown" means extended to silence: one speaker, up to 25 words and 10 s.

| | My 40 | Fresh, same episode | Fresh, other episode |
|---|---|---|---|
| Silent at both ends as proposed | 10 | 8 | 12 |
| Usable after growing | 30 | 28 | 24 |
| …starts or ends on a fragment* | 13 | 10 | 11 |
| …holds a second likely unknown* | 11 | 13 | 11 |
| **None of these faults, no suspect words*** | **9** | **8** | **11** |
| Hosts explaining the item | 0 | 0 | 1 |

*Judged from text by Claude, blind to source; a second run differed by at most one. It is strict, counting politicians' names and English words. I'd put my fragments nearer 8.

- **At 150 ms,** 26 of mine survive growing. All 10 rejections run into the other host.
- **Scribe's gaps mislead:** gaps of 50–200 ms are truly silent 3–4% of the time; gaps over 400 ms, 90%.
- **Not problems here:** hosts explaining (a grammar episode could differ) and word numbers (all 160 fresh ranges matched their text).

**Picks are stable.** Two identical fresh calls shared 35 of 40 items, and 34 of 40 on the other episode. My list shared 33 and 34 with them. We're all Claude, so shared blind spots stay hidden.

**Mishearings:** I suspect 14 spots across both episodes, including the show's name ("No Hay Dos"). A 2% confidence cutoff catches 5. Two of my 40 *targets* look misheard. For "estaban a pendeja", three passes gave three dictionary forms (*a lo pendejo*, *a la pendeja*, *en la pendeja*).

## The fix I tested

I marked every measured silence in the transcript and told Claude to start and end clips there, without fragments. Sound cards out of 40:

| | Pick, then grow | Silences marked first |
|---|---|---|
| This episode | 8 | 16 |
| Other episode | 11 | 22 |

**Cost:** about 15 of 40 picks changed. Two marked runs both lost *aguantar vara*, *meter al bote* and *verle la cara*, and added weaker items (*tag*, *copal*). The no-fragment rule explains part of the gain.

## Why it was abandoned

Percentages are my guess at the main cause.

1. **It went back to being a building project (35%).** 25 days, ~29,000 words of docs, no cards in Anki. Thirteen written cards sit unused; the Dec 9 advice to make 20 first wasn't followed. **Guard:** no new mining docs or features until 20 cards are reviewed. Ask why the older card app was dropped; the repo doesn't say.
2. **Too much sifting for too few good cards (25%).** **Guard:** mark silences before picking; save good items with no clean clip for later episodes.
3. **Too many handoffs (15%).** Anki is on the Mac; cloud sessions lack it. **Guard:** run on the Mac, with one command to cut and push.
4. **Cards too easy, or gaps hidden (10%).** *Pasarse de lanza* is in every list, yet the older app's notes already use it as an example. *Cuate*, *chela* and *a cada rato* were never offered or mentioned as skipped. **Guard:** check picks against an Anki export; print an "assumed you know" list.
5. **One wrong card broke trust (8%).** **Guard:** the learner plays any suspect clip before its card is written.
6. **Reviews piled up (7%).** Three episodes could add 50–65 cards a week. **Guard:** cap at 10–15 an episode.

## What it needs from the full plan

**Cut points measured from the waveform, before picking** (step D). Not the labelling, database or scoring.

## Limits

I can't hear overlaps, murmurs, clipped endings or mishearings, so "silent" isn't "sounds good". The same detector made and checked the marks; at 150 ms, 25–30 of 40 still pass. Without Anki data, "unknown" is a guess.
