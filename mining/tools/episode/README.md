# From one episode to cards you can grade

First used on No Hay Tos, "¿Un México Cashless?" (2026-12-24): 566 lines → 181 new items → 42 cards.

**Before you start:** `work/<slug>/` holds `scribe.json`, `source.json`, `full.mp3` and `chunks.json` (from `priming/tools/chunk.py`). The learner's known list is `work/known_items.csv` (made by following [read_anki_cards.md](read_anki_cards.md); private, never committed). Set `KNOWN` if it's somewhere else.

Run everything from `work/<slug>/cards/`:

| # | Step | Who | Command or instructions |
|---|---|---|---|
| 1 | Split into sections | code | `prep.py <last spoken line> "what it's about"` (leave out the outro song; add `2` for a second pass) |
| 2 | List every word and expression with its meaning in that line | Opus, one reader per section | [read_section.md](read_section.md); writes `out/A1.jsonl`… `check.py A1` proves no word was skipped |
| 3 | Compare meanings with the known list | Claude reads every match; `group.py` lines them up | unsure = new |
| 4 | Choose and group what's new | Claude | `pick.py` (**this episode's list**; write a new one each time). Anything not placed lands in "probably know", so nothing disappears |
| 5 | Measure the pauses | code | `silence.py` |
| 6 | Find every clip that starts and ends at a pause, scored | code | `spans.py` |
| 7 | Pick clips, write the cards | Claude | `cards.py` (**this episode's cards**) |
| 8 | Check the meanings blind | a fresh Opus | gets the clips without the meanings; fix any mismatch, and extend clips that stop before the explanation |
| 9 | Cut the audio | code | `cut.py` |
| 10 | Pages | code | `build.py` (word list), `build_grade.py` (grading page) |

Order cards with [prompts/ranking.md](../../prompts/ranking.md).

**Measured on the first episode:** a second reading pass added 1 of 180 items, so one pass is the default; check that once more on the next episode. About 1 likely transcript error per 300 words, mostly slang and names.
