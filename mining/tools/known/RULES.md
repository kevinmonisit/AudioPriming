# The known list: rules

The list of Spanish the learner already knows, taken from their Anki cards. It is used to find i+1 sentences, so a wrong root form or meaning makes a sentence look easier than it is.

## What counts as known (D62)

**Everything Spanish on a counted card is known:** every word and every expression, in the sentence, the front, the back and the notes. It doesn't matter what the card was made to teach.

- **Counted cards:** 21+ days, not suspended, in the decks chosen on the website.
- **In the meaning it has there.** *mano* = hand on a card doesn't make *mano* = bro known. A second meaning that the card's back teaches counts too.
- **"I don't know it" on the website wins** over any card. The sync never changes those marks.
- **When a card stops counting** (forgotten, suspended, deleted, deck turned off), its words and expressions stay known only if another counted card has them.
- **Not listed:** names, English words, typos, and dictionary labels such as *v.* or *adj.*

## Root forms

Follow the **lemma** rule and the **`expressions`** section (with the **form** rule) in `mining/prompts/ingest.md`, and:

- Verbs in the infinitive, nouns and adjectives in the masculine singular (*viuda* → *viudo*), no article. Diminutives go to the base word when only size or tone changes (*campanita* → *campana*).
- Pronominal verbs (*quejarse*, *dormirse*, *mamarse*) and patterns (*ir a + infinitivo*) are expressions. Object pronouns as *le*: *gustarle*, *olvidársele*.
- Slang interjections keep their own form (*va* = okay, not *ir*).
- Code gets these wrong (*infierno* → "infiernir", *mando* → *mar*). Decide root forms by reading.
- One entry per meaning. Near-synonyms are one meaning (*date, day*). Really different meanings are separate (*tratar* = to try; *tratar* = to treat).
- No second entry that differs only in punctuation or an article.

## How it runs

1. **On the Mac, by itself:** when Anki closes (or is left alone for half an hour), `sync.py` reads a copy, keeps the chosen decks, rebuilds the list and pushes to a private GitHub repo. Forgotten, suspended and deleted cards need no reading, so they are handled here.
2. **Claude, once a day and before a new batch:** copies the website's choices and reads the cards that became known: [read_anki_cards.md](read_anki_cards.md).

The private repo holds the learner's cards and the list. **Never put them in this repo.** What each file is: top of the three scripts. After changing a script or a rule, run `sync.py --install <clone>` again.
