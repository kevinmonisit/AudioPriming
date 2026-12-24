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

### F1 — Offered a word you already have (2026-12-24)
- **Card:** y cacho · ¿Un México Cashless?
- **You said:** it's already in your Anki as *y cachito*.
- **Problem:** items were compared by their exact form, so near matches slipped through. The same happened with *aprovecharse*, *neta*, *carecer de* and *el pedo de…*.
- **Change:** a near-match check before cards are made, and a line on the card ("you have: y cachito"). In the plan and the card rules; **not built yet.**
- **Worked?** Not yet checked.

### Grades so far (2026-12-24, 3 of 42)
| Card | Grade | Note |
|---|---|---|
| ¿qué dice la vida? | too easy | counts as known |
| y cacho | keep | graded before we saw F1; ask again |
| meter en pedos a alguien | too hard | no reason given. The blind check had already said to start this clip earlier, and that wasn't done |
