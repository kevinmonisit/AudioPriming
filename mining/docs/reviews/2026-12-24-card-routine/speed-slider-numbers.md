# Speed slider: check of the numbers (N)
The data and site code changed at 15:30, while I worked: 51 ready cards now, not 52 (*luego*, *ahora sí que* gone; *agarrarle hate* new: 9.1, asked for, so always first). The plan's table is right for the older data; I rebuilt every row. New table below.

## 1. Is the speed right? Mostly. The worst ones look slower than they are
I can't listen. I counted syllables from the text and measured sound and silence in the clip files.
| Clip | Plan | Mine | Why |
|---|---|---|---|
| ser un pedo (c46) | 3.1, slowest of all | about 5 to 7 | 1.7 s of laughter counted as talking |
| una madre (c43) | 5.1 | 6.7, maybe 7.5 | two silences around/inside "ado.com.mx" missed; its 8 syllables are a guess |
| según yo (c60) | 4.0 | 5.5 for the phrase | a long "esteee" first |
| de morro (c13) | 4.5 | about 6 after "De..." | a drawn-out "De" |
| ándale (c48), two speakers | 7.1 | 5.6 to 7.1 | sound before and after the words |
| luego (c49), 1.3 s | 8.9 | 7.8 | 0.1 s at the edge = 10% |
| ahora sí que (c56), 1.6 s | 10.2 | 9.7; about 8 as heard | short; "ahora", "que un" melt together |
| se cae (c07), two speakers | 9.8 | 9.3 | really fast; second voice comes straight in |
| la catrina (c70), "32" | 6.7 | 6.5 | fine, 32 = 4 is right |
| efectivo (c22) | 8.1 | 8.0 | fine |
- All ready cards: typical gap 0.3, largest 1.6 (3 or more for c46). Order mostly holds (match 0.94).
- Other shows: "2026" is set to 8 syllables, it is 5. Silence = under a fixed -45 dB, so with music (Radio Ambulante) pauses are missed and clips look slow: *no hay de otra* would be 4.6, not 7.4.
- The shows line in the plan (6.2 / 7.3 / 7.5) uses another way of measuring; this episode is 6.2 by the clip way. The gap is over one level. Don't mix them.
- **Is speed what makes it hard? Not shown.** The two "too hard" cards were marked with the button that means "too much I don't know". Hard sound has its own button (Bury). One had an unknown phrase, the other no reason. So there are no marks yet that tie speed to "hard".
- The average also hides fast bits: *castigar* (4.6), *el vato* (5.6), *robarse* (5.9) have a run of 6 words at 9 or more (rough, from word times).

## 2. The rule: corrected table (first 20 of 51, data of 15:30)
| Slider | Average | Fastest | Over 7 | Levels | In | Out |
|---|---|---|---|---|---|---|
| Any speed (today) | 6.2 | 9.1 | 7 | 8/11/1/0 | | |
| 7.5 | 6.0 | 9.1 | 6 | 8/11/1/0 | loco | ya ahorita |
| **6.5** | 5.7 | 9.1 | 3 | 7/12/1/0 | loco, la tortillería, chingarse algo, la pareja, la banda | efectivo, a finales de, y cacho, ya ahorita, tener pedos con algo |
| 5 | 5.2 | 9.1 | 1 | 5/10/5/0 | + quitarle seriedad, castigar, la ofrenda, pendejez | + ¿qué pedo?, padre, no claro |
| Speed only | 4.9 | 5.7 | 0 | 3/7/6/4 | twelve | twelve |
| *6.5, one in five kept* | 6.0 | 9.1 | 5 | 8/11/1/0 | loco, la tortillería | ya ahorita, tener pedos con algo |
| *5, one in five kept* | 5.7 | 9.1 | 4 | 8/10/2/0 | loco, la banda, chingarse algo, la pareja, quitarle seriedad | a finales de, y cacho, ya ahorita, tener pedos con algo, no claro |
- **10% off** (random): 2 of 20 cards change at 6.5 (worst 5), 3 at 5 (worst 6), 1 to 2 at 7.5, where the slider itself moves only 1. With my better speeds: 1 to 2 cards.
- **6.5 has no special reason.** 5.5, 6 and 6.5 give the same 20 cards. It is just above the middle (6.3). Use three stops: Any, 6.5, 5.
- **The first batch of 5 is the same at 6.5 as today.** A Core card only falls behind Common when it is a full syllable over: *padre* (7.3) and *¿qué pedo?* (7.2) stay in the first ten. So "how fast speech may be before a card waits" is not true for Core.
- One level per syllable is sensible: usual spread is 1.3, usual error 0.3. Half a level is weak: 4 of 20 change at 6.5 and still 4 at 5. "One level back, never more" still leaves *efectivo* 21st at 6.5, behind the slower Common cards.
- **Pick: the plan's rule, plus one place in every five for the most useful card left, at any speed.** *Efectivo* comes 10th instead of 24th at 6.5, 20th instead of 31st at 5.

## 3. Edge cases
- **Core for ever: yes.** With one episode like this a week and 15 cards a week, *efectivo* never came in 12 weeks at 6.5; at 5 also *padre* and *¿qué pedo?*. One place in five fixes it (96 of 96 Core cards at 6.5, 94 at 5). With 2 or 3 episodes a week, some Core cards wait even today.
- **Cards that come after another:** *no hay de otra* and *írsele* (5.8, slow) wait for *efectivo*, so they get stuck with it.
- **Two vulgar in a row:** never more than 2. Same topic goes from 2 to 3 in a row, because that mixing is baked into `rank`.
- **Slower second show** (made up: same cards, 15% slower): 10 of 20 at 6.5, 11 at 5. 30% slower at 5: 4 of the first 5, 12 of 20. It doesn't fill the batch; level still leads.
- **Moved mid-batch:** safe if the slider leaves `batch` alone. If it clears it, as "How many?" does, undecided cards swap. Skipped cards stay last at any setting.
- **No slow ones left:** only 10 of 51 are at 5 or under. At "slow first" the third five already has a 6.5 and the seventh an 8.1. Say so on the page.

## 4. What to change (line numbers of 15:30)
- `app.js` 11: add `pace: 99` to `set()`. 26 `ranked`: use `lv(c) + Math.max(0, (c.spd || 6.3) - set().pace)` for level. The live page's 43 cards have no `spd`; without the fallback, levels the learner set by hand are ignored.
- 28 `best` and 81-82 `start`: the one place in five, in one shared function. 27 `pool`: nothing. 62: say why a card waits. 99-100: the slider. 377: save on "change", not on every move.
- `ranked` also orders the Shows list (177) and Cards page (199): they would move too.
- `sitedata.py` 104: right since 15:30 (no speed in `rank`; the 15:15 version had it, and 6.5 then moved 1 card). `speed.py` `rate`: take out laughter, and every silence, not only the longest between two words.
