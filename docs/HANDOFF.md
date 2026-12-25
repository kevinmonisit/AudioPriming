# Handoff: continuing in the cloud (Dec 24, 2026)

Read `CLAUDE.md` first and follow its reading order. This note only says where the work stands.

## Where it stands
- **154 cards** are on the private website: 70 Cashless, 40 Loco México, 39 Mextalki #192, 5 Proyecto Escolar. All have the labelled layout and their conversation (D56).
- **Spanish first, English on a tap (D60)** is on trial on the five Proyecto Escolar cards (c171 to c175). The learner has steered the style twice: natural, like a Mexican friend, not simplified; then as short as a friend would say it.
- **Vulgar words** are treated like any others (D58).

## Next
1. **Ask the learner whether the five read right.** They haven't said yes yet. Don't start the other 149 before that.
2. **Then write `es` for the other 149** by "Spanish explanations" in `mining/prompts/cards.md` (step 10c in `mining/tools/episode/README.md`). `es` has `mean`, `scene`, `note` and `have`, each filled exactly when the English one is. The example is `ES` in `mining/episodes/politicos-3/cards.py`. The conversations already have their Spanish. No audio is needed.
3. **Offer cards for about 25 vulgar expressions** that have none yet (*a huevo*, *un chingo de*, *valer madre*, *hacerla de pedo*…). They're on the website under Cards, No card yet. The learner hasn't answered this.
4. When all cards have `es`, update D60 (no longer a trial) and the checks in `mining/site/test.js` that use a card without Spanish.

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
- The known list (`known_items.csv`) and the Anki collection. They're needed for the i+1 check on **new** cards, not for the Spanish.
- `secrets.env`. The learner adds keys.

## Not checked
- No native speaker has read the Spanish, and no second reader has checked the English of the conversations.
- The Show English button works in a browser, but hasn't been tried in the Anki app or on a phone.
