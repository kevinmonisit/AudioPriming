# From one episode to cards you can grade

First used on No Hay Tos, "¿Un México Cashless?" (2026-12-24): 566 lines → 181 new items → 71 cards, in two sets.

**Before you start:** `work/<slug>/` holds `scribe.json`, `source.json`, `full.mp3` and `chunks.json` (from `priming/tools/chunk.py`). The learner's known list is `work/known_items.csv` (made by following [known/read_anki_cards.md](../known/read_anki_cards.md); private, never committed). Set `KNOWN` if it's somewhere else.

Run everything from `work/<slug>/cards/`:

| # | Step | Who | Command or instructions |
|---|---|---|---|
| 1 | Split into sections | code | `prep.py <last spoken line> "what it's about"` (leave out the outro song; add `2` for a second pass) |
| 2 | List every word and expression with its meaning in that line | Opus, one reader per section | [read_section.md](read_section.md); writes `out/A1.jsonl`… `check.py A1` proves no word was skipped |
| 3 | Compare meanings with the known list | Claude reads your card's meaning next to the line; `group.py` lines them up | unsure = new. a near match (*cacho / cachito*) is its own item and is never skipped; the card notes "you have: …" |
| 4 | Choose and group what's new | Claude | `pick.py` (**this episode's list**; write a new one each time). Anything not placed lands in "probably know", so nothing disappears |
| 5 | Measure the pauses | code | `silence.py` |
| 6 | Find every clip that starts and ends at a pause, scored | code | `spans.py` |
| 6b | **i+1 check:** every word and expression in the clip against the known list | code lists them, Claude judges the meanings | `iplus1.py`; `site_data.py` stops if a clip has a second new thing |
| 7 | Pick clips, write the cards | Claude | `cards.py` and `cards2.py` (**this episode's cards**, first and second set) |
| 8 | Check the meanings blind | a fresh Opus | [blind_check.md](blind_check.md) |
| 9 | Cut the audio | code | `cut.py` |
| 10 | Website | code | `site_data.py` builds the data for [mining/site](../../site): cards in order, waveforms, ten seconds of context, and the lists of skipped, probably known and waiting words. Levels and reasons come from `rated.py` (**this episode's**), speed from `speed.py`. `build.py` and `build_grade.py` made the older pages |

Order cards with [prompts/ranking.md](../../prompts/ranking.md). After each batch: [prompts/after-a-batch.md](../../prompts/after-a-batch.md).

**Measured on the first episode:** a second reading pass added 1 of 180 items, so one pass is the default; check that once more on the next episode. About 1 likely transcript error per 300 words, mostly slang and names.

**Written fresh for each episode:** the word list, the chosen clips and the cards themselves are typed into `pick.py`, `cards.py` and the fix maps in `cut.py`. That is what "works by hand" means.

**Known limits of the clip finder:** it uses one fixed loudness limit, so it will find few pauses under music. It can't hear people talking over each other, and it only takes points off for a second speaker. Speed isn't used to pick a clip yet, only to sort the finished cards (`speed.py`).

## From the second episode on (Dec 24: *Loco México Mágico*, Mextalki #192)

The same steps, with less typed by hand. Each episode has a folder with its own `pick.py` (new items) and `mycards.py` (cards): `2026-12-24-loco`, `2026-12-24-mex`.

1. `prep.py`, readers, `check.py`, `silence.py` as above.
2. `compare.py` lists what's on a card and what isn't.
3. `clips.py` finds clips for each item and shows every other new thing in them. `review.py` does the same for the finished cards.
4. A blind check by a fresh Opus.
5. `add_episode.py <folder>` cuts the clips; `merge_shows.py` puts all shows in one ranked line, with no more than two in a row from one show where a level allows it.

**Audio for a YouTube show:** look for its podcast feed first. Mextalki's feed file matched the YouTube transcript to within 0.06 s.
