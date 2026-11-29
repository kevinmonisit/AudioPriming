# Mining: plan v2 (brainstorm, draft)

Status: **brainstorm.** Nothing is built and none of this is decided. Choices go into `docs/decisions.md` once you react.

This version combines three inputs:
- [history/plan-v1.md](history/plan-v1.md): the first mining plan (i+1, the known model, connections between cards and episodes).
- [mwe-anki-generator.md](mwe-anki-generator.md): your older app (MWEs with the PARSEME categories, explanations in context, the two card types).
- [the workshop notes](../docs/workshop-2026-10-03-auto-mining.md): Matt's auto-mining setup for Chinese (Weekly Workshop, 2026-10-03).

## The short version

Matt's setup and this repo have the **same shape**. Deterministic scripts do the exact work, and an agent makes the judgment calls. In his setup, the agent is called by cron. Here, it's Claude Code with a skill. His four best ideas fill the gaps in plan v1:

1. **A database outside Anki**: each source is parsed once, and Anki only holds the cards you actually study.
2. **A CLI harness**: the agent mines by naming a **word range**, never by touching audio.
3. **Cuts that sound hand-made**: exact word times, grow outward to real silence, **reject** the sentence if there's no clean gap.
4. **Anki itself as the feedback channel**: tags like `redo`, `park` and `known` replace the review website plan v1 had.

What this repo adds that he doesn't have:
- **Word timings for free:** Scribe gives them. They're accurate to about 0.1 s and run tight, so they're a starting point for the grow-to-silence step, not exact cut points.
- **Summaries and chapters already exist:** priming writes them, and they give the scene explanation.
- **Primes as an English gloss:** every chunk already has one, so it's a ready fallback definition.
- **Expressions, not only words:** MWEs as mining targets.
- **A second place to use what you know:** the episodes themselves. The scaffolding can fade in the audio, not only on the cards.

## Where the two meet

| Matt's piece | What's already here | What we take, what we add |
|---|---|---|
| Parse once into SQLite; Anki holds only real cards | `work/<slug>/scribe.json` + `chunks.json` (transcribed once, D12) | `mining/mining.db`: sources, sentences, tokens (lemma, POS, Scribe time and confidence), **items** (lemmas *and* MWEs), known state, cards. Filled by `ingest`, never re-parsed. |
| Known words from an old Anki deck | plan v1's known model (decks, CEFR floor, your marks) | Same, plus Anki **review state** (mature = known) and tags. CEFR floor as a fallback only. |
| Your own content is the frequency list | plan v1 idea 6, "learn next" | `unknown`: the most frequent unknown items across everything you've primed or ingested. Expressions count as items. |
| Comprehension % and i+1 counts per piece of content | none | `stats <slug>`: "you know 91% of the tokens; 48 i+1 sentences". Can also show *before* you prime, to pick a level or decide whether a source is worth it. |
| Agent harness: `i1`, `find`, numbered context, mine a word range | priming's harness: `primes.py export/apply`, chunks as `i0..i1` word indices | Same pattern. Scribe word indices are the numbering, and a mine command takes `slug w_from-w_to`. The span can cross chunk boundaries or trim a long chunk. |
| Forced alignment for exact word timing | Scribe gives start/end per word, but **measured tight**: on 626 clean pauses, its word ends are a median ~130 ms early and its starts ~100 ms late (p90 ~450 ms), with sound still present just past its edge 91–95% of the time | Scribe says *which* word and roughly *where*; it is not cut-ready. Grow to silence from its edges is **required**. Add forced alignment only if that step rejects too many good sentences. |
| Grow to silence; reject if under ~50 ms of silence | priming pads a fixed 100/70 ms, clamped to the gap's midpoint (`build_example.py`); `deads.py` snaps cuts to the quietest point | A cutter for mining (`mining/cut.py`): grow to silence, and reject so the agent picks another sentence. Priming keeps its fixed pads: you listened and its cuts sound fine (D19). |
| Episode summary for context | `episode.json` → `summary_en`, Spanish chapter titles | Reuse as-is for primed sources. For sources that were only ingested, Claude writes the summary while ingesting. |
| Scene explanation on the card | the primes around the chunk say what's going on | The card gets the scene from the summary + chapter + neighboring primes, written by Claude in Code (free, D7). |
| Real dictionary to ground the definition | none | Spanish Wiktionary (open licence) for words. For Mexican slang the LLM has to lean on context; flag low-confidence definitions. |
| Monolingual definition shown only if you know every word in it, else L2; `sync` flips them later | old app: Spanish explanation first, English behind a toggle; and the **prime** as a natural English gloss | Write both. Show the **Spanish** explanation when it's comprehensible under the known model, else the English one. `sync` re-checks as you learn. Same rule as fading primes (below). |
| Reject doubtful text ("abundance mindset") | Scribe confidence per word; primes "never surer than the transcript" | Hard rule in code: no low-confidence words in the mined span, and no `[risa]`/`[música]` in the middle. The agent only fixes obvious mistakes in sentences it mines. |
| Waveform drawn on the card front | none | Peak values stored in a field, drawn by the note template. Cheap, and it helps you hear where the target is. |
| Tags `redo` / `park` (30 days) / `known`; Ray's "AI instructions" field | none (plan v1 had a review website) | `sync-anki` reads the tags and acts. Add an **AI instructions** field for free-form notes ("use a shorter sentence", "this is Spain Spanish"). |
| Nightly cron tops up to 30 new cards | Claude Code scheduled tasks; the `prime-episode` skill | A `mine` skill = the workflow prompt. Run by hand ("mine 10 from the Lecumberri episode") or scheduled, topping up to N **new** cards so a skipped day doesn't pile up. |
| Jellyfin heartbeat: mine only what you actually watched | Apple Podcasts keeps your place, but we can't read it | No watch signal. Proxy: mine from what you *primed* recently, or what you say you listened to. You can also mine before you listen (plan v1's warm-up idea). |

## Where they pull against each other

- **Automation vs. confirming the cost first (D12).** Matt's loop downloads and processes everything on its own. Here, transcription spends ElevenLabs credits, so it stays manual and confirmed. Mining an **already transcribed** source costs nothing, so *that* part can run on a schedule.
- **Words vs. chunks.** Matt targets one unknown **word** per card. The old app and plan v1 target **expressions**. Keep both as one kind of thing ("item"): i+1 means exactly one unknown item, whether a lemma or an MWE. Don't count a word as unknown when the only reason is that it sits inside a known MWE.
- **Website vs. Anki.** Plan v1 had a local review site. Matt shows you don't need one: review happens in Anki, through tags. This also matches D15 (no website when chat is enough). Proposal: **no site in v1**. Maybe later, read-only, for stats (comprehension per source, "learn next", how much you've listened).
- **Mining needs Anki open.** AnkiConnect only works while Anki desktop is running. A scheduled run should make the cards and **queue** them in `mining.db`, then push them the next time Anki is open (or the skill opens Anki first).
- **Primed listening vs. untouched audio for cards.** The card plays the original Spanish only, never the prime. The prime goes on the back as the gloss.

## Parsing: one Sonnet pass (D21)

Ingest answers two questions for every sentence: **what are its words, in dictionary form** (lemmas), and **which multiword expressions are in it**. Both come from **one Sonnet pass** over each source, called from the ingest script through the Anthropic API. There's no spaCy and no separate first layer: Sonnet reads the casual speech in context, which is where a rule-based lemmatizer stumbles (attached pronouns, slang, spoken forms).

### First, what each item is

- **Word item = lemma + POS**, the dictionary form with no inflection: verbs → infinitive (*fui* → *ir*), nouns → singular, adjectives → masculine singular, clitics stripped (*dímelo* → *decir*).
- **A pronominal or idiomatic use is an MWE item, not a different lemma.** *Irse* ("to leave") is not just *ir*, and *darse cuenta* is not *dar*. Keep *ir* as the word and *irse* / *darse cuenta* as MWEs, so knowing *ir* doesn't make *irse* look known.
- **An MWE's citation form** follows the old normalization prompt: infinitive + *se*, clitics generalized (*se me olvidó* → *olvidársele*), periphrases as patterns (*ir a + infinitivo*).

### The pass

- **Input:** batches of sentences (chunks), each with its Scribe word numbers, plus the neighboring lines and the episode summary for context. Also sent: the list of **expression types already in `mining.db`**, so Sonnet reuses their citation forms instead of inventing variants.
- **Output (fixed JSON format, checked by the script):** for each word, its lemma and part of speech; for each expression, its word positions, PARSEME category, citation form and a one-line note. The script rejects an answer whose words don't match the transcript, as `primes.py apply` does today.
- **Consistency:** a small table in `mining.db` remembers the lemma given to each word form. The script flags any form that gets a different lemma later (it may be right, e.g. *vino* the noun vs. *vino* from *venir*), rather than silently storing both.
- **Recall over precision:** ingest errs toward including a possible expression. Nothing reaches a card without Opus checking it in context at mining time, so an over-eager ingest costs a little extra attention, never a bad card.

### Cost (rough, API list prices)

One 30-minute episode is about 4,000 words (~21,500 characters). Writing a lemma for every word dominates: roughly **20–30 cents per episode** with Sonnet 5.5 ($2 / $10 per million input / output tokens), about half that through the Batch API. That's small next to the ElevenLabs transcription of the same episode.

### Measure before trusting it

- **A gold set, made once:** about 300 sentences from example-02 and the Lecumberri episode, labeled by Opus at high effort (lemmas, expression spans, citation forms). You spot-check 50.
- **Score Sonnet's pass against it** at low and medium effort: lemma accuracy, expression recall and precision, how often citation forms match. Keep the gold set for re-checking whenever the prompt or model changes.

### Quick decisions at mining time (Decisions API, D20 as revised by D21)

The OpenAI Decisions API answers bounded questions with probabilities, up to 400 per request (GA, $0.10 per million input tokens, output free). With Sonnet reading every sentence in ingest, a quick gate there would save nothing, so it moves to mining, where its answer types fit:

- **The guessability check before a card is written** (a *predicate*, used as a hard cutoff): "A learner hears only this clip. Could they guess what *‹nugget›* means here, without the story around it?" (card-algorithm step 6).
- Other yes/no checks where they help ("is this a backchannel?"). Probabilities are used as thresholds tuned on a labelled set, not as weights, until they're shown to be calibrated.

TypeSafe's Jev (a "System One" model: typed answers with calibrated probabilities, early access, Spanish not stated) can be compared later behind the same small interface: question + allowed answers in, probabilities out.

### Where it runs

- **Ingest** is one script: Sonnet through the Anthropic API (needs `ANTHROPIC_API_KEY` in `secrets.env`, D21).
- **Quick mining decisions** go through the OpenAI Decisions API (needs `OPENAI_API_KEY`, D20).
- **Judgment** (Opus checking meanings, writing explanations, choosing the final span) stays in Claude Code, as with the primes (D7).

## The loop, end to end

```
link ─► prime-episode ─► work/<slug>/ (scribe, chunks, primes, summary)      [confirmed cost]
                              │
                       mine.py ingest ─► mining.db (tokens, lemmas, MWEs, sentences)   [Sonnet, ~cents]
                              │
   "mine 15" / nightly ─► mine skill (Claude) ─ unknown / i1 / find / show ─► picks item + word range
                              │
                       mine.py make ─► mining/cut.py (grow to silence, reject?) ─► note ─► Anki
                              │
              you review in Anki; tag redo / park / known; optional AI-instructions field
                              │
                       mine.py sync-anki ─► known state updated ─► next mining run
                              │
                       priming reads the known state ─► known chunks lose their prime / switch to sandwich
```

The last line is the connection only this repo can make. Matt's `sync` switches a card's definition to Chinese once it becomes comprehensible. The same rule applied to the episodes: **a chunk whose items you all know plays Spanish-only, without the prime.** The scaffolding fades on the cards and in the audio, driven by the same database.

## Delivery: the queue, the drip feed and the dashboard

What you described: you send a link and say "prime this", "make cards from this", or both. From then on, cards arrive in Anki by themselves, a few new ones a day, chosen from **all** your shows. A local dashboard shows what's going on.

### What you say → what runs

| You say | Runs |
|---|---|
| "Prime this" | `prime-episode` (as today) |
| "Make cards from this" | intake → transcribe (cost confirmed, D12) → `ingest` → every i+1 span becomes a scored candidate; cards are written as they near the top of the ranking (D24) |
| "Prime this and make cards" | Both. The source is transcribed **once** and both use `work/<slug>/` |
| "Pause Mextalki" / "no more cards from the Lecumberri episode" | That show or episode stops feeding the queue (its cards already in Anki stay) |

### Two stages: candidates per source, then one ranking (D24, revising D23)

1. **When a source comes in, every candidate it has is found, once.** "Make cards from this" ingests the source and finds **every unknown word or expression in a given meaning** (an *item-sense*, a *nugget*). For each place it occurs, it finds the best **span** of speech: one idea, exactly one unknown, clean audio measured from the waveform. A span can be a whole sentence, part of a long one, or two pieces of the same speaker's sentence joined, so half-sentences and run-ons are handled. Each span is stored as a scored **candidate**. That's code plus the Sonnet ingest: minutes and cents, no card writing. **How this works step by step: [docs/card-algorithm.md](docs/card-algorithm.md).**
2. **You send cards, five at a time, from the dashboard** (D22). When the Send page loads, every candidate from every show is re-checked against what you know *now*, the best candidate per item-sense is kept, whichever source it's from, and the list is sorted. Claude writes finished cards only for the top ~15 and tops up after each Send, so you can send 5 or 200 in a sitting. An automatic drip feed (keep N new cards waiting in Anki) stays possible as an option.

**Why not make every card up front (as D23 said):** with 50–150 nuggets an episode, that's 45–90 minutes of Claude per episode. Cards already made keep the old rules after you give feedback. And whichever source is processed first claims a nugget, even when a later one has a better moment. Candidates keep everything D23 wanted (every i+1 moment found, as many as the source has), without those costs.

**Nothing goes stale,** because the ranking is recomputed every time:

- **Nugget now known** (from another card, or marked `known`): its candidates drop out.
- **A span is no longer i+1** (another word became unknown, e.g. after a reset): it drops out until it's i+1 again.
- **A span that was i+2 becomes i+1** once you learn one of its words: it shows up on its own, with no new "make cards" needed.
- **Already has an active card** (from any show): the item-sense is left out. One active card per item-sense; a leech gets a new clip from another candidate.

### The ranking: one sorted list, viewable per show

Your heap idea turned into one simpler thing: a few thousand candidates are re-scored and sorted from scratch when the Send page loads, which takes milliseconds. Per-show lists and a k-way merge would give the same order, but the stored scores would go stale and the hidden-card case would be awkward.

- **The score** is `value · (0.5 + 0.5 · quality)`:
  - **value** is how much the nugget is worth: how many of **your** sources it occurs in (your content is the frequency list), an expression bonus, level fit, and a recency bonus computed today;
  - **quality** is how good this span is: one idea, the meaning is guessable, brief, clear.
  
  Formulas in [docs/card-algorithm.md](docs/card-algorithm.md).
- **Per show:** the Shows page filters the same ranking to one show, so you still see each show's own sorted list.
- **Variety:** a plain ranking lets a strong show fill most batches. A small optional penalty for a show that just contributed several cards is a dashboard switch, off by default.
- **Paused** shows and episodes drop out of the ranking. `park`ed items wait 30 days, and `known` items never come back.

### Who writes the cards

**Claude, through the API** (Opus, about 3¢ a card), started by the always-running process whenever fewer than ~15 finished cards are waiting at the top. That way it works unattended, and every card is written under the latest rules from your feedback. When you're working in Claude Code, the same step can run in the session instead. Before writing, a quick Decisions API check drops spans whose meaning can't be guessed from the clip alone.

### The always-running process

- **One small local program**, started automatically at login (a macOS LaunchAgent), at `http://localhost:<port>`.
- **What it does:**
  - **Serves the dashboard.**
  - **Tops up cards.** Keeps ~15 finished cards ready at the top of the ranking, writing new ones through the API after each Send.
  - **Watches Anki.** Every few minutes while Anki is open, it reads review states and tags (`redo` / `park` / `known`, the AI-instructions field), and logs them as feedback. Suspends, leeches and early lapses count as implicit dud signals. (If you turn on the optional drip feed, it also pushes new cards.)
  - **Writes an event log** of everything that happens.
- **If Anki is closed,** nothing is lost: ready cards wait, and sending works the next time it's open.

### The dashboard

Mostly for looking, plus one real job: **sending card batches** (below). Library changes still happen by asking Claude (D15).

- **Send:** the current batch of 5, the funnel from shows into it, and the Send button (below).
- **Today:** new cards waiting in Anki, how many cards are ready to send (per show), and whether Anki is connected.
- **Shows:** each show with its episodes, how much of it you understand (%), how many candidates and ready cards it has, its slice of the ranking, and a **pause switch**.
- **Library:** primed episodes, with links to the feed, chapters and summaries.
- **Cards:** every card made, its source moment (play the clip and its context), its status in Anki, and what happened to it (redo, park, known).
- **Progress:** known words and expressions over time, your CEFR level profile, cards per week.
- **History:** one readable timeline of events: linked, transcribed (credits), primed, ingested (API cost), cards made, released, reviewed, tagged.

It reads what's already there: `library/`, `ledger.json`, `work/`, `mining.db`, plus a new event log. Because it covers **both** projects, it would live at the top level as a third small folder, `dashboard/`, next to `priming/` and `mining/`.

### Sending batches (D22)

How you'd actually use it, e.g. on a Sunday:

1. **Open the dashboard.** The **Send** page shows the **top 5 ready cards across all shows**, from the ranking.
2. **See where they come from.** A funnel on the left: each show (and its episodes) flowing into the batch, with how many of the 5 it contributed. Click a show to see its slice of the ranking, and why each card ranks where it does (`why`).
3. **Look at each card in full:** play the clip, the sentence with the target highlighted, the explanation, the gloss, the scene note and the source moment.
4. **Uncheck what you don't want.** Removing a card asks *why*, with one click: bad cut, wrong meaning, too easy, too hard, boring, transcription error, or a short note. That's your dud feedback, captured right where you see the problem (see "Getting better from your feedback").
5. **Send.** The checked cards go to Anki through AnkiConnect. The next 5 come up at once. Do it eight times and that's 40 new cards that day.

A few details:

- **Unchecked ≠ deleted.** A card removed for "boring" or "too hard" goes back into its show's list with a lower score (or waits, like `park`). One removed for "bad cut" or "wrong meaning" is discarded, and its sentence won't be offered for that item again.
- **The batch re-ranks after every send:** sending a card for *darse cuenta* removes the other candidates for it, and a show that just gave you three cards drops a little, so the next batch is more varied.
- **History** logs every batch: when, which cards, which shows, what you removed and why.
- **Anki must be open** for Send to work. If it isn't, the page says so; nothing is lost.

### Getting better from your feedback

Some cards will be duds. Every reason you give, whether by unchecking on the dashboard, tagging in Anki (the AI-instructions field, `redo`), or telling me in chat, goes into **[FEEDBACK.md](FEEDBACK.md)** in this folder, and leads to a change:

- **The log:** each entry records the card, what was wrong in your words, what changed because of it (a card rule, the score, a cut setting), and whether it fixed it.
- **The rules:** card-making follows `mining/prompts/cards.md` (like priming's `prompts/primes.md`). A pattern in the feedback becomes a rule there, and the rule names the feedback it came from.
- **Checking it works:** the dashboard shows the dud rate per batch over time. If a change doesn't lower it, it gets revisited.


## The harness (CLI sketch)

`mining/mine.py`, run from the repo root like everything else:

| Command | Does |
|---|---|
| `ingest <work dir>` | Parse once: one Sonnet pass gives every word's lemma and every expression (see "Parsing"). Sentences = chunks. Idempotent. |
| `sync-anki` | Pull decks + review state + tags into `mining.db`; act on `redo`/`park`/`known`; push queued cards if Anki is open. |
| `stats [slug]` | Comprehension % and i+1 count, per source or overall. |
| `unknown [--n 50]` | The most frequent unknown items in your own content. |
| `i1 [slug]` / `find <item>` | i+1 sentences overall, or ones that teach a given item. |
| `show <slug> <word idx>` | Line before, the line, line after, **every word numbered**, plus chapter and summary. |
| `cut <slug> <a>-<b>` | Dry-run the cut: OK with times, or rejected and why. |
| `dict <lemma>` | Wiktionary entry. |
| `make <slug> <a>-<b> --item <x> …` | Cut, waveform, note fields → queue (and push if Anki is open). Explanations are written by Claude and passed in. |
| `queue` | How many new cards are waiting, and how many unreviewed ones are in Anki. |
| `why <card>` | Why a card was chosen: its score components, the judge's answer, Claude's reason, model and prompt versions. |

The `mine` skill at the top level holds the workflow: "check `queue`; pick from `unknown`; `find`; `show`; choose the cleanest span; `make`; if rejected, pick another; stop at N."

## Card (one note type to start)

Which span becomes a card, how it's cut and what goes on it: [docs/card-algorithm.md](docs/card-algorithm.md).

- **Front:** the Spanish clip + waveform.
- **Back:** the sentence with the target highlighted · explanation (Spanish if comprehensible, else English; the other one behind a toggle) · the prime as a gloss · scene note · source, chapter and timestamp · an AI-instructions field.
- **Later:** a cloze version for expressions (from the old app), and other moments where the same expression came up (plan v1 idea 2).

## Build order

1. **`ingest` + `sync-anki` + `stats`** on one primed episode, with senses and flags in the ingest, and the one-time triage (~150 nuggets, known or unknown). First real answer: "how much of this do I understand, and how many i+1 spans are there?" Then label ~100 candidates from the two seed sources together: the frozen set every later change is checked against.
2. **`mining/cut.py`**: cut points measured from the waveform (quiet runs, absolute floor for music beds, zero-gap speaker changes = overlap), tested on Lecumberri and Radio Ambulante.
3. **`show` / `find` / `i1` / `unknown`**, and the `mine` skill by hand: "mine 5 from X".
4. **`make`** → ready cards, with the waveform; push by hand to a test deck.
5. **The candidates table and the ranking** (re-checked on every load, best candidate per item-sense, the ~15-card top-up), then the **always-running process**: tags loop (`redo`/`park`/`known`, AI instructions).
6. **The dashboard** (`dashboard/`): Send (batch of 5, funnel, uncheck with a reason, Send), Shows (with pause), Cards, History first; Library and Progress after.
7. **Known chunks lose their prime** in new episodes (priming side; needs your yes, since it changes how episodes sound).

## Questions for you

1. **Reviewing stays in Anki** (tags `redo` / `park` / `known`), and the dashboard is for choosing and sending. OK?
2. **Which decks count as known,** and is "mature" (21+ days) the bar?
3. **Definition language:** Spanish-first when comprehensible, else English, the way Matt does it?
4. **Batch size** (5?). Should the ranking have the optional variety penalty, and should an automatic drip feed exist at all, or only manual sending?
5. **Pausing:** by show, by episode, or both?
6. **Card writing:** through the API (about 3¢ a card, unattended top-up, D24) as now planned, or only in Claude Code?
7. **The removal reasons** on the dashboard: are bad cut, wrong meaning, too easy, too hard, boring and transcription error the right one-click list?
8. **Fading primes** (build step 7): do you want episodes to change based on what you know?
