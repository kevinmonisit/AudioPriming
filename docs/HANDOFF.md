# Handoff: continuing in the cloud (Dec 25, 2026)

Read `CLAUDE.md` first and follow its reading order. This note only says where the work stands.

## Where it stands
- **169 cards** are on the private website: 72 Cashless, 45 Loco México, 47 Mextalki #192, 5 Proyecto Escolar. All have the labelled layout and their conversation (D56).
- **15 of them are new since Dec 25** (c176 to c191; c184 was dropped): 14 vulgar expressions the learner said yes to, and *y más*, which has to come before *bien pinche caro*. Texts in `mining/episodes/<episode>/more.txt`, made with `tools/episode/more_cards.py`. That script checks the other words in a clip against the site's own word lists, so it doesn't need the known list.
- **Spanish first, English on a tap (D60)** is on all cards. The learner said the first five read well; they have not judged the others yet.
- **Vulgar words** are treated like any others (D58).

## Next
1. **Fix any Spanish the learner says sounds off,** in `mining/episodes/<episode>/es.txt`, then `es.py`, test, update the page. Log it in `mining/FEEDBACK.md`.
2. **Five new cards are on hold** because their clip has one more new word: *bien vergas* (*artesanal*), *valer madre* (*a cada rato*), *tener pedo con* (*igual y*), *metérsela* (*hacer una tranza*), *qué chingados* (*servirle*). A card for that word, or another line, would free them.
3. **Seven got no card** and moved to the waiting list: *el pedo de…*, *ese pedo*, *chingado tag*, *¡puta!*, *las bolas* and *los huevos* have no usable clip; *quedarse de huevos* has one, but its meaning is unsure. The learner's Anki already teaches the first two and *chingado*.

## Updating the website
- Find the artifact "audioPrime cards" by title. Its `index.html`, `app.js` and `anki.js` match `mining/site/` as of this commit. Check that they still do before changing anything.
- Take `data/`, `audio/`, `ctx/` and `img/` from the live page. They aren't in this repo. Keep the order and ids of the cards.
- Run all six parts of `test.js` (desk and phone, 1 to 3), at the same time. Then import a file from `make_apkg.js` into an empty Anki collection.
- Read the page's database (`cards`, `batches`, `words`, `feedback`, `settings`). Don't change the learner's decisions.

## Audio
Cutting new cards needs the exact file that was transcribed. If `work/<slug>/full.mp3` isn't in your checkout, ask the learner for it. Don't download the episode again: the ads can differ. Never commit audio while the repo is public. Fingerprints (start of the SHA-256):

| File | SHA-256 |
|---|---|
| `work/pod-1ff9fe53fd/full.mp3` | `6099476480d84324…` |
| `work/pod-11fc66b8d3/full.mp3` | `980e112760766947…` |
| `work/pgHs7-tnTbI-000_3000/full.mp3` | `c7b0b94391f30606…` |
| `work/67eXEOdhwBk/full.mp3` | `d76e17145c616162…` |
| `work/pod-8d624124a2/full.mp3` | `2c36085a3e00bb7d…` |

## Not in the cloud
- The known list (`known-list.json`, rebuilt Dec 25) and the Anki collection. They're needed for the i+1 check on **new** cards.
- `secrets.env`. The learner adds keys.

## Not checked
- No native speaker has read the Spanish, and no second reader has checked the English of the conversations.
- The Show English button works in a browser, but hasn't been tried in the Anki app or on a phone.
