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
| Known words from an old Anki deck | plan v1's known model (decks, CEFR floor, your marks) | Same, plus Anki **review state** (mature = known; suspended cards ignored, D27) and tags. CEFR floor as a fallback only. |
| Your own content is the frequency list | plan v1 idea 6, "learn next" | `unknown`: the most frequent unknown items across everything you've primed or ingested. Expressions count as items. |
| Comprehension % and i+1 counts per piece of content | none | `stats <slug>`: "you know 91% of the tokens; 48 i+1 sentences". Can also show *before* you prime, to pick a level or decide whether a source is worth it. |
| Agent harness: `i1`, `find`, numbered context, mine a word range | priming's harness: `primes.py export/apply`, chunks as `i0..i1` word indices | Same pattern. Scribe word indices are the numbering, and a mine command takes `slug w_from-w_to`. The span can cross chunk boundaries or trim a long chunk. |
| Forced alignment for exact word timing | Scribe gives start/end per word, but **measured tight**: on 626 clean pauses, its word ends are a median ~130 ms early and its starts ~100 ms late (p90 ~450 ms), with sound still present just past its edge 91–95% of the time | Scribe says *which* word and roughly *where*; it is not cut-ready. Cut points are **measured from the waveform** and snapped to Scribe's gaps ([card-algorithm](docs/card-algorithm.md) step 2). Add forced alignment only if that rejects too many good spans. |
| Grow to silence; reject if under ~50 ms of silence | priming pads a fixed 100/70 ms, clamped to the gap's midpoint (`build_example.py`); `deads.py` snaps cuts to the quietest point | A cutter for mining (`mining/cut.py`, planned): cut points from measured quiet runs (with an absolute floor so a music bed isn't "silence"), zero-gap speaker changes treated as overlap, and a span with no clean cut point is never offered. Priming keeps its fixed pads: you listened and its cuts sound fine (D19). |
| Episode summary for context | `episode.json` → `summary_en`, Spanish chapter titles | Reuse as-is for primed sources. For sources that were only ingested, Claude writes the summary while ingesting. |
| Scene explanation on the card | the primes around the chunk say what's going on | The card gets the scene from the summary + chapter + neighboring primes, written when the card is written: through the API in the unattended top-up (D24), or in Claude Code when you're in a session. |
| Real dictionary to ground the definition | none | Spanish Wiktionary (open licence) for words. For Mexican slang the LLM has to lean on context; flag low-confidence definitions. |
| Monolingual definition shown only if you know every word in it, else L2; `sync` flips them later | old app: Spanish explanation first, English behind a toggle; and the **prime** as a natural English gloss | Write both. Show the **Spanish** explanation when it's comprehensible under the known model, else the English one. `sync` re-checks as you learn. Same rule as fading primes (below). |
| Reject doubtful text ("abundance mindset") | Scribe confidence per word; primes "never surer than the transcript" | Scribe's confidence turned out to be overconfident (only ~0.5% of words below −0.5), so it's a **weak** filter: a per-episode floor in code, plus no `[…]` event inside a span. Mishearings are mainly caught by Claude when writing the card, only for spans it mines. |
| Waveform drawn on the card front | none | Peak values stored in a field, drawn by the note template. Cheap, and it helps you hear where the target is. |
| Tags `redo` / `park` (30 days) / `known`; Ray's "AI instructions" field | none (plan v1 had a review website) | `sync-anki` reads the tags and acts. Add an **AI instructions** field for free-form notes ("use a shorter sentence", "this is Spain Spanish"). |
| Nightly cron tops up to 30 new cards | Claude Code scheduled tasks; the `prime-episode` skill | The always-running process keeps **~15 finished cards** ready at the top of the ranking and tops up after each Send (D24). Same idea as his top-up (no pile-up on skipped days), but driven by your sending rather than a nightly cron. A `mine` skill still lets you do it by hand in Claude Code. |
| Jellyfin heartbeat: mine only what you actually watched | Apple Podcasts keeps your place, but we can't read it | No watch signal. Proxy: mine from what you *primed* recently, or what you say you listened to. You can also mine before you listen (plan v1's warm-up idea). |

## Where they pull against each other

- **Automation vs. confirming the cost first (D12).** Matt's loop downloads and processes everything on its own. Here, transcription spends ElevenLabs credits, so it stays manual and confirmed. Mining an **already transcribed** source costs nothing, so *that* part can run on a schedule.
- **Words vs. chunks.** Matt targets one unknown **word** per card. The old app and plan v1 target **expressions**. Keep both as one kind of thing ("item"): i+1 means exactly one unknown item, whether a lemma or an MWE. Don't count a word as unknown when the only reason is that it sits inside a known MWE.
- **Website vs. Anki.** Matt shows reviewing doesn't need a website: it happens in Anki, through tags, and that stays true here. But you asked for a local dashboard for **choosing and sending** cards and seeing what's going on (D22), so there is one. Reviewing stays in Anki.
- **Mining needs Anki open.** AnkiConnect only works while Anki desktop is running. A scheduled run should make the cards and **queue** them in `mining.db`, then push them the next time Anki is open (or the skill opens Anki first).
- **Primed listening vs. untouched audio for cards.** The card plays the original Spanish only, never the prime. The prime goes on the back as the gloss.

## Parsing: one Claude pass, then checks (D21, revised by D29–D32)

Ingest answers two questions for every sentence: **what are its words, in dictionary form** (lemmas), and **which multiword expressions are in it**. Both come from **one Claude pass** over each batch, run headless in Claude Code (`claude -p`) on the Pro plan rather than through the API (D29). There's no spaCy and no separate first layer: the model reads the casual speech in context, which is where a rule-based lemmatizer stumbles (attached pronouns, slang, spoken forms). Since Dec 5 the pass is followed by a review, a ruling and a sense check (below).

### First, what each item is

- **Word item = lemma + POS**, the dictionary form with no inflection: verbs → infinitive (*fui* → *ir*), nouns → singular, adjectives → masculine singular, clitics stripped (*dímelo* → *decir*).
- **A pronominal or idiomatic use is an MWE item, not a different lemma.** *Irse* ("to leave") is not just *ir*, and *darse cuenta* is not *dar*. Keep *ir* as the word and *irse* / *darse cuenta* as MWEs, so knowing *ir* doesn't make *irse* look known.
- **An MWE's citation form** follows the old normalization prompt: infinitive + *se*, clitics generalized (*se me olvidó* → *olvidársele*), periphrases as patterns (*ir a + infinitivo*).

### The pass

- **Input:** batches of sentences (chunks), each with its Scribe word numbers, plus the neighboring lines and the episode summary for context. Also sent: the list of **expression types already in `mining.db`**, so Sonnet reuses their citation forms instead of inventing variants.
- **Output (fixed JSON format, checked by the script):** for each word, its lemma and part of speech; for each expression, its word positions, PARSEME category, citation form and a one-line note. The script rejects an answer whose words don't match the transcript, as `primes.py apply` does today.
- **Consistency:** a small table in `mining.db` remembers the lemma given to each word form. The script flags any form that gets a different lemma later (it may be right, e.g. *vino* the noun vs. *vino* from *venir*), rather than silently storing both.
- **Recall over precision:** ingest errs toward including a possible expression. Nothing reaches a card without the card-writing model checking it in context at mining time, so an over-eager ingest costs a little extra attention, never a bad card.

### The ingest pipeline, per batch (designed Dec 5–7)

| # | Step | Who | What | Status |
|---|---|---|---|---|
| 1 | Build the prompt | code | `prompts/ingest.md` + the **existing senses** for word forms in the batch, looked up through a form → lemma map from earlier episodes | designed |
| 2 | Annotate | Claude (Sonnet or Opus, open) | every word: lemma, POS, sense, flags; every expression however basic (D28), including bent and split ones; hard grammar | **built, tested** |
| 3 | Format check | code | every word once, no context words, valid expressions; retry if broken (`work/ingest-gold/check.py`) | **built** |
| 4 | Review | Decisions API judges candidates; a chat model for an open review | code proposes possible missed expressions (pieces of known expressions near each other, Claude's unlisted n-grams); the Decisions API answers "is this an expression here?" with a probability | designed (D30) |
| 5 | Ruling | Claude | accepts or rejects each flag against the prompt's rules; **one round**; disputes go to you | designed (D30) |
| 6 | Sense check | Decisions API (Haiku as fallback) | only when a **new** sense key appears for a lemma that already has senses: same or new? Merges only when sure | designed (D32) |
| 7 | Save | code | tokens and expressions (word positions) into `mining.db`; new items added | designed |
| 8 | Rate new items | Decisions API | once per new item-sense: how common in everyday speech, 1–5, plus region | designed (D31) |

**Batches:** 30 lines each plus 2 context lines either side, header with the episode summary (`tools/gold_batches.py`). 50–60 lines may be cheaper per word; untested.

**Senses list (D32).** A `senses` table: lemma, key, meaning (with synonyms), one example sentence. Seeded with the ~200 words whose meaning differs in Mexico. Step 1 shows it so the model reuses keys (`fresa/posh`, never a new `fresa/snobby`); step 6 repairs what slips through by comparing **example sentences**, not labels. A merge turns the old key into an **alias**, so cards, known state and candidates follow it. A wrong merge is worse than a wrong split (you'd be treated as knowing a meaning you don't), so when unsure, keep it new and flag it. Same word ≠ same sense: *pedo* has `pedo/problem` and `pedo/drunk`.

**Why the Decisions API fits steps 4, 6 and 8.** It answers bounded questions (yes/no, or one of 1–5) with probabilities, up to 400 per request, for almost nothing. So "merge only when sure" becomes a probability threshold, and a rating comes with how confident it is. What it can't do is write an open list, so the review can't be "what did Claude miss?": code proposes the candidates and the API judges each one. Spanish quality is untested.

**Usefulness rating (D31).** Recurrence across *your* sources can't rank anything while the library is small, and frequency lists don't cover expressions or slang. A 1–5 rating with fixed anchors (5 = daily in casual Mexican speech, *o sea*; 1 = a one-off) plus a region tag fills that gap. Stored once per item-sense; its weight in the nugget value is still to be set.

### Cost and tokens (measured Dec 5, `claude -p`, no tools)

| Per batch (~30 lines) | Input | Output (thinking) | API-equivalent |
|---|---|---|---|
| Opus, high effort | ~7k | ~9k (4–5k) | $0.23–0.24 |
| Sonnet, medium effort | ~7k | 4–9k (0–4k) | $0.06–0.12 |

An hour-long episode is ~36 batches: ~0.6M tokens either way, ~$8.5 (Opus) or ~$2–4 (Sonnet) at API prices. On the Pro plan there's no bill; what's spent is the usage allowance, and Opus uses ~2.5–3× Sonnet's. A lean `claude -p` call uses ~16k tokens per batch, against ~64k for a subagent. Not yet measured: what share of a 5-hour window one episode takes (check `/usage` before and after one Sonnet episode).

### Measured against a gold set

The gold set exists: 10 batches, 300 lines, 2,386 words from Lecumberri and Radio Ambulante, labelled by Opus at high effort with **the same prompt** the tested model gets (`work/ingest-gold-v3/`). Results so far ([review](docs/reviews/2026-12-04-ingest-effort.md)):

- **Effort:** Sonnet medium beats low by 2.7 points of expression F1.
- **Sonnet medium vs Opus:** expression F1 86 (P 92, R 81), Mexican slang recall 95, sense P/R 72/75, lemma accuracy 96.8.
- **Noise floor:** Opus re-run against its own key scores F1 91 (2 batches), so the true gap is ~5 points. Sonnet's misses are mostly basic items (*lo que*, *de … a*), plus a few real ones (*ir guindado*, *en pleno*, *con morbo*).
- **Opus catches bent and split forms** (*nos vamos a casar* → *casarse*, *les tomó afecto a* → *tomarle afecto a alguien*).
- **Still unchecked by you:** the gold itself. Only a human or a different model can find Opus's own blind spots.

### Verifying the new steps before building them

| Step | Test | Passes if |
|---|---|---|
| Review + ruling | run on the 10 gold batches; you check accepted items, skim rejections | most accepted items are real misses (80%+) |
| Senses list | ingest both seed episodes with and without it | near-zero duplicate keys with it |
| Sense check | ~50 same/different sentence pairs from the gold | almost no wrong merges |
| Rating | two models rate the same ~200 items; single words vs frequency data | most within 1 level; you look at 2+ gaps |
| Whole pipeline | the frozen ~100-candidate set | good cards rank above duds |

### Quick decisions at mining time (Decisions API, D20 as revised by D21)

The OpenAI Decisions API answers bounded questions with probabilities, up to 400 per request (GA, $0.10 per million input tokens, output free). With Sonnet reading every sentence in ingest, a quick gate there would save nothing, so it moves to mining, where its answer types fit:

- **The guessability check before a card is written** (a *predicate*, used as a hard cutoff): "A learner hears only this clip. Could they guess what *‹nugget›* means here, without the story around it?" (card-algorithm step 6).
- Other yes/no checks where they help ("is this a backchannel?"). Probabilities are used as thresholds tuned on a labelled set, not as weights, until they're shown to be calibrated.

TypeSafe's Jev (a "System One" model: typed answers with calibrated probabilities, early access, Spanish not stated) can be compared later behind the same small interface: question + allowed answers in, probabilities out.

### Where it runs

- **Ingest** is one script that calls `claude -p` per batch on your Pro plan (D29, replacing D21's API route); the OpenAI Decisions API for the review, sense-check and rating steps (D30–D32).
- **Quick mining decisions** go through the OpenAI Decisions API (needs `OPENAI_API_KEY`, D20).
- **Judgment** (checking meanings, writing explanations, choosing the final span) is the card-writing step: Sonnet through the API in the unattended top-up (D26), or Claude Code when you're in a session.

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

**Claude, through the API**: Sonnet 5.5, which beat Haiku in a blind test (D26). Estimated at ~0.6¢ a card: 5 cards per call with the shared prompt cached, and for primed sources the gloss and scene note reused from the primes and summary. It's started by the always-running process whenever fewer than ~15 finished cards are waiting at the top. That way it works unattended, and every card is written under the latest rules from your feedback. When you're working in Claude Code, the same step can run in the session instead. Before writing, a quick Decisions API check drops spans whose meaning can't be guessed from the clip alone.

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
| `sync-anki` | Pull decks + review state + tags into `mining.db`, skipping suspended cards (D27); act on `redo`/`park`/`known`; push queued cards if Anki is open. |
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
- **Later:** other moments where the same expression came up (plan v1 idea 2). No cloze card for now (D27).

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
2. **Which decks count as known,** and is "mature" (21+ days) the bar? (Suspended cards never count, D27.)
3. **Definition language:** Spanish-first when comprehensible, else English, the way Matt does it?
4. **Batch size** (5?). Should the ranking have the optional variety penalty, and should an automatic drip feed exist at all, or only manual sending?
5. **Pausing:** by show, by episode, or both?
6. ~~Card writing~~: decided in D26 (Sonnet, through the API).
7. **The removal reasons** on the dashboard: are bad cut, wrong meaning, too easy, too hard, boring and transcription error the right one-click list?
8. **Fading primes** (build step 7): do you want episodes to change based on what you know?
