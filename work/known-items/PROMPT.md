Build known_items.csv, a list of the Spanish I already know, from my mature Anki cards.

Everything is on the `gold-data` branch. If you're not on it, run: git fetch origin gold-data && git checkout gold-data

Read these first:
- work/known-items/RULES.md: how to read a card, with worked examples
- mining/prompts/ingest.md: the lemma rule and the "expressions" section, for root forms
- work/known-items/cards.jsonl: 3,255 cards, one per line

Read the cards yourself. Don't call any API, use an API key or install anything. Code is fine for splitting, merging and checking, but not for deciding what a card teaches.

1. Split cards.jsonl, in file order, into 9 batches of about 360 cards.
2. Run one subagent per batch, in parallel. Each reads RULES.md and the two ingest.md sections, reads every card in its batch, and writes one JSON line per card in the RULES.md output format. Keep batch files in a temporary folder outside the repo.
3. Check each batch: every card_id appears exactly once, every item has all its fields, and type and status use only the allowed values. Then re-read 20 random cards per batch against RULES.md. If more than 2 are wrong, redo that batch.
4. Merge. Make the same expression use the same item form everywhere (echarle ganas, never also echar ganas). Decide every "unsure" card yourself, by one standard. If you still can't tell what it teaches, use "seen".
5. Write known_items.csv (UTF-8, header row, properly quoted) with exactly these columns:
   item, type, meaning, example, status, card_id
   - example is the card's "sentence" from cards.jsonl, copied by code, unless the item has its own "example"
   - one row per meaning per card; the same item on different cards stays as separate rows
6. Check the CSV: all 3,255 cards have a row or are listed as having nothing to list, no meaning is empty, and there are no duplicate rows within a card.

Send me known_items.csv as a file I can download. Don't commit or push it.

Then tell me:
- how many rows are target and how many are seen
- which cards you were unsure about, with card_id and a short reason
- anything you skipped or couldn't check
