# From one episode to cards

`tools/episode/` works for any episode. What belongs to one episode (its new words, its cards) is in [`mining/episodes/`](../../episodes).

**Set up** a private work folder outside the repo, `WORKDIR`:

```
WORKDIR/known-list.json     the learner's known list (private; made with ../known, D62)
WORKDIR/othernew.json       new words already found in earlier episodes: ["vato", ...]
WORKDIR/base/               cards.json and words.json from the live website
WORKDIR/site/               what goes to the website
WORKDIR/<episode>/          scribe.json, chunks.json, source.json, full.mp3
WORKDIR/<episode>/cards/    copy these tools and mining/episodes/<episode>/* here, and run the steps here
```

| # | Step | Who | How |
|---|---|---|---|
| 1 | Split into sections of about 95 lines | code | `prep.py <last spoken line> "what it's about"` (leave out thanks, credits and songs) |
| 2 | List every word and expression with its meaning in that line | Opus, one reader per section | [read_section.md](read_section.md) writes `out/A1.jsonl`…; `check.py A1` proves no word was skipped |
| 3 | Compare with the known list | code lines them up, Claude reads the meanings | `compare.py` writes `known.txt` and `new.txt`. Unsure = new. A near match is its own item |
| 4 | Choose the new items | Claude | `pick.py`, one per episode |
| 5 | Measure the pauses | code | `silence.py` |
| 6 | Find clips between two pauses, with everything else in them that isn't on a card | code | `clips.py` |
| 7 | Write the cards | Claude | `mycards.py`, by [cards.md](../../prompts/cards.md) and [ranking.md](../../prompts/ranking.md) |
| 8 | **i+1 check** | code lists, Claude judges | `review.py`. A second new thing: shorter clip, `after` or `hold` in `episode.json` |
| 9 | Check the meanings blind | a fresh Opus | [blind_check.md](blind_check.md). Every note gets fixed or answered |
| 10 | Cut the audio, build the lists | code | `WORKDIR=... add_episode.py <episode>` |
| 10b | The conversation around each line: as much as it takes to follow it, with English | Opus 5.6 writes `episodes/<episode>/talk.txt`, code copies the Spanish | `talk.py cards.json <episode> <work folder>`. It stops if the lines, speakers or marked words don't fit |
| 10c | The Spanish explanations (`es`), shown before the English (D60) | Opus 5.6 writes `episodes/<episode>/es.txt`, by "Spanish explanations" in [cards.md](../../prompts/cards.md) | `es.py cards.json <episode>`. It stops if a part has only one of the two languages. (`politicos-3` keeps its texts in `cards.py`) |
| 11 | One ranked line for all shows | code | `WORKDIR=... merge_shows.py <episode> ...`, from `episodes/shows.json` |
| 12 | Website | Claude | [mining/site](../../site/README.md): test, then update the live page |

**More cards from an episode that was already read:** write them in `episodes/<episode>/more.txt` and run `more_cards.py`, then `talk.py`, `es.py`, the blind check and the tests. It uses the live site's word lists in place of the readers' files and the known list, and stops if another word in the clip is new.

After each batch the learner studies: [after-a-batch.md](../../prompts/after-a-batch.md).

## The episodes so far

| Folder | Episode | Cards |
|---|---|---|
| `cashless` | No Hay Tos, "¿Un México Cashless?" | 72: 70 made with its own older scripts (`spans.py`, `cut.py`, `site_data.py`), 2 in `more.txt` |
| `loco` | No Hay Tos, "Loco México Mágico" | 45 (5 in `more.txt`) |
| `mextalki-192` | Mextalki #192, first 30 minutes | 47 (8 in `more.txt`) |
| `politicos-3` | Proyecto Escolar, "Incomodando Políticos 3" (YouTube) | 5, picked by hand with its own script (`cards.py`), each with a screenshot. The rest hasn't been read |

**Measured on the first episode:** a second reading pass added 1 of 180 items. The next two were read once. About 1 likely transcript error per 300 words, mostly slang and names.

**Known limits:** the pause finder uses one fixed loudness, so it finds few pauses under music. It can't hear people talking over each other. A clip next to a change of speaker can start loudly, so measure the edges. Speed counts laughter as talking.
