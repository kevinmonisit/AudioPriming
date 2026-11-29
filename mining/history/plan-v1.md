# Mining: Anki cards from your sources (brainstorm plan, draft)

Status: **brainstorm only.** Nothing is built and none of this is a decision yet. Once you've reacted, the choices go into `docs/decisions.md` as D18 onward.

Background: [mwe-anki-generator.md](../mwe-anki-generator.md) analyzes the older MWE Anki Generator app, which this plan borrows ideas from.

## What you said you want

- Paste a link and say **"prime this"** (what happens today), or **"prime this and make Anki cards"**.
- A **local website** that also works with AnkiConnect.
- Find the **i+1** material, make the cards, and have **really good connections** between things.
- Reuse what's already here, especially the ElevenLabs (Scribe) transcription.

## The key insight: a primed episode is already most of a card

`work/<slug>/` already holds everything a good sentence card needs, paid for once:

| Card needs | Already in the work folder |
|---|---|
| Spanish sentence | `chunks.json` → `text` (one sentence per chunk, cut by Opus) |
| Natural English | `chunks.json` → `prime` (aligned-natural, no leaks) |
| Native audio clip | `scribe.json` word times for `i0..i1` → cut from `source.mp3` |
| English audio | `primes/*.mp3` (Kokoro, cached) |
| Context | the chunks before and after |
| Doubtful words to avoid | Scribe confidence per word |
| Where it came from | episode title, chapter, timestamp |

So making cards costs **no extra ElevenLabs credits**, and it works on any episode that's already primed ("make cards from the Lecumberri episode"). The old app spent most of its effort on transcribing, aligning and translating. Here that's already done, and done better.

## How it would flow

```
link ─► prime-episode (today, unchanged) ─► work/<slug>/ (chunks + primes + audio)
                                              │
                       "and make cards" ───────┤
                                              ▼
                     mine.py  ── lemmas (spaCy) + MWEs (Claude, PARSEME prompt)
                              ── compare each chunk against what you know
                              ── score: i+1 chunks first
                                              ▼
                     candidates.json ─► local site (localhost) ─► you review
                                              ▼
                              AnkiConnect ─► your decks
                                              ▼
              your Anki reviews ──► the "what you know" model (feeds the next episode)
```

1. **Prime** as today. Nothing in the episode pipeline changes.
2. **Mine** (free; Claude writes it in Code, as with the primes, per D7):
   - lemmatize every chunk (spaCy, plus the old repo's fixes for clitics and imperatives);
   - Claude extracts MWEs with the old PARSEME + Mexican-categories prompt and normalizes them (*me di cuenta* → *darse cuenta*);
   - check each lemma and MWE against the **known model** (below);
   - mark each chunk **i+1** (exactly one unknown item), i+0 (all known) or i+2 or more (too hard for a card).
3. **Review** on the local site: candidate cards with play buttons for the clip; accept, edit or skip each; then push.
4. **Push** to Anki through AnkiConnect. If Anki isn't open, fall back to an `.apkg` made with genanki.

## i+1: how to decide what's "new"

The **known model** is one SQLite file (`mining/known.db`). An item counts as known when it is:

- **In your Anki decks.** Read through AnkiConnect, including **review state**: a card with an interval over 21 days is *mature* = known, one still in learning = "learning". This replaces the old app's one-off deck import with something that keeps itself up to date.
- **Below your level.** CEFR band coverage, as in the old app (`cefr_spanish.json`, an 80% floor). This is the fallback that keeps you from getting cards for *casa*.
- **Marked by you** on the site ("I know this").

Lemmas and MWEs are tracked **separately**. A chunk where you know every word but not *caer el veinte* is still i+1. That's the whole point of the old project.

**Ranking i+1 chunks:** prefer ones whose new item
- comes up often in **your own library** (a personal frequency list built from every transcript you've primed, which beats general Zipf for the shows you actually listen to),
- is an MWE rather than a single word,
- has high Scribe confidence for all its words (never make a card from a mishearing),
- comes in a chunk of a sensible length (the chunks already are).

## "Really good connections": ideas

These are the ideas I find most interesting. You pick.

1. **Cards and episodes talk to each other (the big one).** Anki review data flows back into priming. When the next episode is made, chunks that are fully known can **skip the English prime** and play Spanish-only, or switch to the "sandwich" (Spanish first). The scaffolding fades as you learn, and it fades from *your* reviews, not from guesses. This links the two halves of the project into one loop.
2. **One expression, many real moments.** Each MWE *type* has *instances* in every episode where it was said. The card's back shows the 2–3 other times you heard it (with play buttons, from other episodes and other speakers). Over time *darse cuenta* stops being one sentence and becomes a feel for how people use it.
3. **Card → moment in the episode.** Every card stores the episode, chapter and timestamp. On the local site you can play the 30 seconds around it. (Apple Podcasts can't reliably jump to a timestamp from a link, so the site is where you go back to the moment.)
4. **Mine from memory after listening.** You listen in Apple Podcasts, then say "make a card from the part about the stamp around 12:30". Claude finds the chunk by time or meaning and adds it to the candidates. No need to flag anything while you're walking.
5. **Warm-up before an episode.** Before you listen, the site (or a short first chapter) shows the 5 most useful i+1 chunks from that episode. You meet them once in Anki, then hear them for real in context.
6. **Library-wide view.** A page listing the MWEs you've *heard* most but don't know yet, across all episodes, each with how many times and where. That's your personal "learn next" list.
7. **No duplicates.** Before pushing, check the deck for the same lemma or MWE, and offer to *add an example* to the existing card instead of making a new one.

## Card types (borrowed from the old app, adjusted)

| Type | Front | Back | Trains |
|---|---|---|---|
| **Listen** | Spanish clip (real voice) | Sentence, the new item highlighted, a short explanation (Spanish first, English toggle), the prime, other instances | Listening comprehension |
| **Chunk cloze** | Sentence with the MWE blanked out, short English hint | Full sentence + clip | Producing the chunk |
| *(new)* **Prime → Spanish** | English prime (Kokoro audio) | Spanish clip + text | Speaking: say it before you hear it. Optional; fits the primed-listening habit |

The explanations are written by Claude in Code (free) instead of the OpenAI API: same rules as the old prompt (under 100 words, like explaining to a friend, the meaning *here*). Images: the episode's artwork by default. YouTube frames would need the video downloaded, which intake doesn't do today.

## The local website

- **What it is:** a small Python server on `localhost` (FastAPI or stdlib + HTMX), sitting in `mining/`, started with one command. It talks to AnkiConnect (`localhost:8765`) from the server, which avoids AnkiConnect's browser-origin (CORS) setup.
- **Pages:** *Candidates* (review, edit, push), *Episode* (transcript with known/new coloring; click a chunk to make a card), *Learn next* (idea 6), *Known* (your level profile).
- **What it doesn't do:** run priming or spend credits. That stays in Claude Code, where the cost confirmation lives (D12).
- **Note on D15:** you dropped the library-management site because its jobs fit in a chat. This site is different: reviewing cards with audio is visual and clicky, and it's local only (no Cloudflare, no login). Still worth stating it as its own decision.

## What to reuse

| From | What |
|---|---|
| This repo | `work/` folders, `scribe.json`, `chunks.json`, `primes/`, Kokoro, `common.py`, the skill pattern |
| MWE Anki Generator | PARSEME + Mexican MWE prompt and normalization prompt; `cefr_spanish.json` / ELELex; spaCy clitic and imperative fixes; level-floor logic; Anki note templates; Migaku parsing (if your decks use it) |
| Leave behind | Electron/TypeScript, Whisper, OpenAI calls, per-video localStorage |

Proposed layout inside `mining/` (one of the repo's two projects, D18; link → transcript comes from `shared/`):

```
mining/
  PLAN.md              this file
  mwe-anki-generator.md
  mine.py              chunks → lemmas, MWEs, i+1 candidates
  known.py             known model: Anki sync, CEFR floor, your marks
  push.py              AnkiConnect / genanki export
  site/                local review website
  data/                cefr_spanish.json etc.
  prompts/mwe.md       extraction + normalization rules for Claude
```

Plus a skill change: `prime-episode` gains "and make cards", and a new `make-cards` skill works on episodes that are already primed.

## Suggested order

1. `known.py`: sync your Anki decks into `known.db` and show your level profile. Useful on its own, and it tells us early whether the known model is sane.
2. `mine.py` on one existing work folder: i+1 candidates printed as a table. No site yet.
3. `push.py`: one note type (Listen) into a test deck.
4. The site, for reviewing candidates.
5. The connections: instances across episodes, then known-chunk prime fading.

## Questions for you

1. **Which decks count as "known"?** Your main sentence deck, Migaku, a frequency deck? And is "mature" (21+ days) the right bar?
2. **What's the site for, mostly?** Just reviewing and pushing candidates, or also browsing episodes and the "learn next" list?
3. **Which card types?** Listen only to start, or Listen + Cloze?
4. **Should Anki feed back into the episodes** (idea 1: known chunks lose their prime)? It's the biggest connection, and it changes the episodes themselves.
5. **How many cards per episode?** All i+1 candidates, or a cap (say the top 10) so Anki doesn't flood?
6. Your message ended with "Also somehow use I don't know." What were you thinking of?
