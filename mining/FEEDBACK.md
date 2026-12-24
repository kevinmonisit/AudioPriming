# Feedback log

Everything you say sounds or looks wrong, and what changed because of it. Newest first. One log for **both tools**: cards, and primed episodes.

**Where feedback comes from:** the grading page (later the website), or telling Claude in chat.

**What happens to it:** Claude reads this log whenever it makes cards or primes. One complaint gets a fix for that card or line. The same complaint again becomes a rule in `mining/prompts/cards.md` or `priming/prompts/primes.md`, naming the entries it came from. A new rule is tried on the cards you kept before it's used, and checked again two batches later.

**Format of an entry:**

```
### F<n> — <short title> (<date>)
- **Card:** <target item> · "<sentence>" · <show, episode, time>
- **You said:** <your words>
- **Problem:** <what was actually wrong>
- **Change:** <rule in prompts/cards.md / score / cut setting / just this card>
- **Worked?** <not yet checked / yes: dud rate … / no: revisited in F<m>>
```

---

### F3 — i+1 counts words and expressions, no exceptions (2026-12-24)
- **Card:** all of them.
- **You said:** the cards should be i+1, and that includes both single words and multi-word expressions.
- **Problem:** after F2, Claude still let a second new thing through if it "looked easy to guess", and only compared clips with the new-words list, not with everything in the clip. Two errors of its own: *caerse con* was on hold although *feria* = money is on a card, and the longer *clavarse* clip brought in *puro* = only.
- **Change:** a check now goes through every word and every expression in each clip. Anything on the new-words list puts the card on hold. Basic words without a card (*medicina*, *flor*) and words your card teaches with another meaning (*agarrar*, *pues*) are shown on the card as assumptions; one tap says you don't know it, and the card goes on hold. Result: 24 ready, 12 on hold, 3 waiting for another card. *De morro* and *de cajón* were cut shorter, *clavarse* went back to its first clip.
- **Worked?** Not yet checked. Count the taps on assumed words, and the cards still marked too hard.

### F2 — Two new things in one clip (2026-12-24)
- **Card:** una madre · "jugando al abogado del diablo, por ejemplo, no sé si conozcas una madre que se llama Kigo o Parkimóvil" · ¿Un México Cashless?, 28:28
- **You said:** too hard; you'd never heard *abogado del diablo*, so the clip has more than one new thing.
- **Problem:** the clip score only took points off for a second new thing, so it still got through. The card explained it, which isn't enough. *Meter en pedos* was also too hard, so this is the second time.
- **Change:** now a hard rule (D45, card rule 8). *Una madre* has a new clip ("decía otra madre"). *Padre* and *estar en la pendeja* were cut shorter. Six cards are on hold because of a second new thing: this clip, *cobrar*, *el estacionamiento*, *si te contara*, *caerse con* and *un fajo*. Four wait until the card for their second word has been seen. "Too hard" now lets you tap a whole phrase, because you had to tap *abogado del diablo* word by word.
- **Worked?** Not yet checked. Look at how many of the next two batches are "too hard".

### F1 — Similar forms are separate items (2026-12-24)
- **Card:** y cacho · ¿Un México Cashless?
- **You said:** you want *y cacho* and *y cachito* separate; offering it was fine.
- **Problem:** none with the card. Claude had read your first remark as a complaint and planned to treat near matches as known.
- **Change:** a near match never hides or skips anything. The card only notes "you have: y cachito" (D44, card rule 6).
- **Worked?** Not yet checked.

### First grades (2026-12-24, from the old grading page, carried over to the website)
| Card | Grade | Note |
|---|---|---|
| ¿qué dice la vida? | too easy | counts as known |
| y cacho | keep | carried over to the website, ready for Anki |
| meter en pedos a alguien | too hard | no reason given. Starting it earlier would make it about 11 seconds, so the card's context line now says what came before |
