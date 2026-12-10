# Haiku vs Sonnet as the card writer (2026-12-02)

**Question:** can Haiku 5.5 write cards as well as Sonnet 5.5 (D25)?
**Answer:** not quite. Sonnet is used (D26).

## Setup

- **Nuggets:** 13 real ones, 7 from Mextalki Lecumberri and 6 from Radio Ambulante "Antología centroamericana":
  - *la neta*, *cagado*, *a huevo*, *atorar*, *de chocolate*, *ciscado*, *en fachas*;
  - *periplo*, *coyote*, *dizque*, *guindado*, *lo de menos*, *desgarbado*.
- **Inputs:** each nugget had 1–2 candidate clips with the line before and after, the existing English gloss (the priming primes), the episode summary, and any spans where the hosts talk about the word.
- **No dictionary entry** was given, although the real design gives one.
- **Same brief for both:** each model chose a clip or rejected both, then wrote a mishearing check, a one-line meaning, an explanation, the register, a gloss fix and a confidence.
- **How they ran:** as Claude Code subagents (`model: haiku` / `model: sonnet`), not through the API.
- **Judging:** a third subagent judged blind. It saw only the brief and a sheet with Card 1/Card 2 in random order per nugget.
- **Files (local, gitignored):** `work/model-compare/` holds `brief.md`, `out-x.json` (Haiku), `out-y.json` (Sonnet), `sheet.md` and `key.json`.

## Result

| Winner | Nuggets |
|---|---|
| Sonnet (6) | *la neta*, *cagado*, *a huevo*, *de chocolate*, *dizque*, *guindado* |
| Tie (7) | *atorar*, *ciscado*, *en fachas*, *periplo*, *coyote*, *lo de menos*, *desgarbado* |
| Haiku (0) | — |

The judge called the gap "small". Neither model invented a false meaning, and neither rejected a clip. The judge found no clip that clearly needed rejecting; *a huevo* was the closest call.

## Errors

**Haiku:**
- *a huevo*: it said the register was "informal" when it's vulgar, and translated it "hell yes", which misreads the "of course, I knew it" tone.
- *de chocolate*: its gloss fix ("like a 'de chocolate' wedding") changed what was said. The line says the weddings themselves are fake.
- *cagado*: high confidence, with no warning that the meaning changes by country (scared, or often "funny").
- *guindado*: the explanation mentions "the other candidate", which means nothing on a finished card.

**Sonnet:**
- *guindado*: it picked the weaker clip, justified by a line outside the clip.
- Two gloss fixes that weren't needed (*ciscado*, *desgarbado*).

## What carries into the card rules (`prompts/cards.md`, when written)

- **No leaks:** the explanation must never refer to candidates, clips or anything else the learner won't see.
- **Register:** mark vulgar slang as vulgar, even when it's common. *A huevo*, *cagado* and *no mames* are vulgar.
- **Regional meanings:** say when a word's meaning differs by country.
- **Gloss fixes:** only fix a gloss when it gets the nugget wrong, and never change what was said.
- **Clip choice:** justify the pick only by what's inside the clip.

## Caveats

- **Sample:** only 13 nuggets.
- **Judge:** a model, not you.
- **No dictionary:** neither writer had one.
- **Not through the API:** the models ran inside Claude Code, which puts a different system prompt around them than the API would.
- **Re-test:** worth re-running on the labelled set once there's a dictionary step. Haiku would save about $2 a month.
