# Card feedback log

Every dud card you point out, and what changed because of it. Newest first.

**Where feedback comes from:** unchecking a card on the dashboard's Send page (with its reason), the AI-instructions field or a `redo` tag in Anki, or telling Claude in chat.

**What happens to it:** Claude reads this log whenever it makes cards. A one-off gets a fix for that card. A pattern becomes a rule in `mining/prompts/cards.md` (naming the entries it came from), a change to the score, or a change to the audio cut. Each entry says which, and later whether it worked (the dashboard tracks the dud rate per batch).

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

*No feedback yet: card-making isn't built.*
