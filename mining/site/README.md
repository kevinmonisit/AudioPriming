# The card website

A private page for choosing which cards go to Anki. What it must do is in [PLAN.md, part 4](../../PLAN.md#part-4-the-website). The live page is private; ask Claude for the link. **Your clips, word lists and decisions aren't in this repo.**

| File | What it does |
|---|---|
| `index.html`, `app.js` | The page: Send, Shows, Cards, History, Tell Claude |
| `anki.js` | Makes the Anki file, with no extra software. The page and Claude both use it |
| `make_apkg.js` | Claude makes a file by hand: `node make_apkg.js <site folder> "<deck>" out.apkg c02 c25` |
| `test.js` | 47 checks: `node test.js <site folder> <screenshots folder> desk` (or `phone`) |
| `shows.example.json` | What `data/shows.json` looks like |

**To add an episode:** `../tools/episode/site_data.py` writes `data/cards.json`, `data/words.json` and the sound files. Card ids must stay unique across episodes (the first one uses c01 to c42), because your decisions are saved under them.

**Saved on the page:** `cards` (decision, note, words you didn't know, replays, time, level you set, batch, when it went into a file), `batches`, `words` (known or wanted), `feedback`, `settings`. Claude reads these when you say you're done.
