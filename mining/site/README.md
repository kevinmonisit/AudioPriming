# The card website

A private page for choosing which cards go to Anki. What it must do is in [PLAN.md, part 4](../../PLAN.md#part-4-the-website). The live page is private; ask Claude for the link. **Your clips, word lists and decisions aren't in this repo.**

| File | What it does |
|---|---|
| `index.html`, `app.js` | The page: Send, Flow, Shows, Cards, History, Tell Claude |
| `anki.js` | Makes the Anki file, with no extra software. The page and Claude both use it |
| `make_apkg.js` | Claude makes a file by hand: `node make_apkg.js <site folder> "<deck>" out.apkg <batch> <first number> c02 c25` |
| `test.js` | Checks in three parts: `node test.js <site folder> <screenshots folder> desk 1` (or `phone`; `2`, `3`). Part 3 fakes 15 and 50 shows (D57) |
| [`../episodes/shows.json`](../episodes/shows.json) | The shows and episodes, copied to `data/shows.json` |

**To add an episode:** follow [the steps](../tools/episode/README.md). They write `data/` and the sound files. A card with `"img": 1` also needs `img/<id>.jpg` (800 × 450). Every card needs `talk`, the conversation around its line (D56): see `tools/episode/talk.py`. Card ids must stay unique across episodes, because your decisions are saved under them.

**Numbers:** each batch is one saved record, with its cards in order and the number of its first card. It's saved online before the file is made, so a number never means two cards. A card that was ever in a batch stays in `cards.json`; a fixed card is a new card with a new id and number. `data/site.json` holds the page's own address, for the link on the Anki card (not in this repo).

**Saved on the page:** `cards` (decision, note, words you didn't know, replays, time, level you set, batch, when it went into a file), `batches`, `words` (known or wanted), `feedback`, `settings`. Claude reads these when you say you're done.
