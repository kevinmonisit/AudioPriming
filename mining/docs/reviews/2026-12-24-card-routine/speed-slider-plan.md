# The speed slider: a plan (not built, for the learner to look at)

**What they asked for:** "a dial … push it to the left or right … to prioritize slower cards in the sorting … a merged sorted list of the different shows and the sources." They want to *see how it would work and what would change*, in an animation. Nothing gets built yet. The audio itself is never slowed down.

**The learner:** learns casual Mexican Spanish by ear, from podcasts. Cards have a real audio clip on the front (1 to 10 seconds) with exactly one new thing in it. They take 5, 10 or 20 cards at a time into Anki. Speaks and dictates in English, wants short and plain words. Fears missing expressions most of all.

## How it would work (draft)
- A slider above the batch: **Slow first … Medium … Any speed.** It says how fast speech may be before a card has to wait.
- Every clip has a speed: syllables per second, without the pauses. In this episode the slowest tenth is under 4.9, the middle is 6.2, the fastest tenth over 8.0. The ready clips run from 3.1 to 10.2.
- **Cards up to the chosen speed keep today's order:** useful words first (level 1 Core, 2 Common, 3 Occasional, 4 Rare).
- **Faster ones move back:** one level for every syllable per second above the limit. So a Core word can wait behind a Common one, but never disappears.
- **One line for all shows.** The same rule for every card, so a slow clip from one show goes ahead of an equally useful fast one from another.
- Far right = exactly today's order.
- It works from the next batch on. Cards in Anki stay. i+1, holds and numbers don't change.

## What would change, with the real 52 ready cards (first 20)
| Slider | Average speed | Fastest | Clips over 7 | Levels (1/2/3/4) | Moves in | Waits |
|---|---|---|---|---|---|---|
| Any speed (today) | 6.3 | 10.2 | 7 | 8/12/0/0 | | |
| Up to 7.5 | 5.8 | 8.1 | 5 | 8/12/0/0 | la banda, loco | ahora sí que, ya ahorita |
| **Up to 6.5 (medium)** | 5.5 | 7.3 | 2 | 7/13/0/0 | la banda, loco, chingarse algo, la pareja, la tortillería | efectivo, ahora sí que, a finales de, ya ahorita, tener pedos con algo |
| Up to 5 (slow first) | 5.1 | 7.2 | 1 | 6/10/4/0 | + quitarle seriedad, la ofrenda, castigar, pendejez | + padre, y cacho, no claro |
| Speed only, no levels | 4.9 | 5.7 | 0 | 3/7/6/4 | ten rare words | most Core words |

**The shows, measured the same way** (from transcripts, so higher numbers than above): Mextalki 6.2 in the middle, No Hay Tos 7.3 and 7.5, Radio Ambulante 7.3. So Mextalki's hosts are about 15% slower, and its cards would move up once it has some.

**Real feedback so far:** the two cards the learner called "too hard" were 6.9 and 7.6. One of them also had a second unknown expression.

## Files
- Real cards: (a working file) (`lv` level, `spd` speed, `d` seconds, `text`, `turns`, `hold`, `after`, `kind` e = expression, `v` vulgar, `topic`). Sound: `site/audio/<id>.mp3`.
- How speed is measured: (a working file) (transcript word times: `/home/user/AudioPriming/work/pod-1ff9fe53fd/scribe.json`, pauses: `ep/pauses.json`).
