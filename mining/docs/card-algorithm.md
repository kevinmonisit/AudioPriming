# How a card is chosen and made

> **Dec 24:** the current method is in [PLAN.md](../../PLAN.md). This page is the older, more detailed design. Its notes on pauses, two speakers and interruptions are still useful; the known-word model, value formula, top-up process and API card writing are not used.

Status: **design draft v2**, nothing built. Revised after [the adversarial panel review](reviews/2026-11-29-card-algorithm-panel.md); the "Panel" tags (§1–§8) point to its sections. Part of [the mining plan](../history/plan-v2.md). Priming's equivalent is [priming/docs/chunking.md](../../priming/docs/chunking.md).

## What a good card is

A card is **one stretch of real speech** (a *span*) that you can play on its own, with these four properties:

1. **One idea.** Heard alone, it makes sense as a thought. It can be a whole sentence, half of a long one, or two short pieces of the same speaker's sentence joined. It doesn't have to match a transcript sentence or a priming chunk.
2. **One nugget.** It contains exactly **one** thing you don't know yet, and you know everything else in it. That's i+1. A nugget is an **item-sense**: a word or expression *in one meaning*. *Padre* meaning "cool" is a different nugget from *padre* meaning "father" (Panel §1).
3. **The nugget is new.** You don't know it, and it has no active card. One active card per item-sense (Panel §7).
4. **It sounds clean.** It starts and ends at real silence in the audio, nobody talks over it, and the words are right.

The span should also **show the nugget**: a learner could guess what it means from the clip, without the story around it.

### Why transcript sentences aren't enough

Real conversation doesn't come in tidy sentences. From the Lecumberri episode of Mextalki (chunks as priming cut them, 0-based):

| # | Speaker | Chunk |
|---|---|---|
| 15 | B | La neta, estoy pinche decepcionado del gobierno mexicano. |
| 203 | B | Y ya estaba de pinche, |
| 204 | B | así de: "Güey, en las pinches Vegas nos vamos |
| 205 | B | y ahí nos casamos en menos de dos horas. No mames. |
| 473 | B | Sí, no mames. O sea, vio nuestros documentos, |
| 474 | B | ni siquiera le hizo falta- |
| 475 | A | Revisar así bien |
| 476 | B | ...revisar. O sea, |

- **15** is already a good span, cut at clean pauses. It also holds three traps: *neta* and *pinche* are slang, and *decepcionado* is a false friend (disappointed, not deceived).
- **203** is half a thought. The idea runs across 203–205, so the right span joins chunks: "así de: 'Güey, en las pinches Vegas nos vamos y ahí nos casamos en menos de dos horas'" (204–205) is one idea; 203 alone is not.
- **474–476** is one idea that A completes and B echoes. No single-speaker span holds it. "O sea, vio nuestros documentos" before it can still be a card. The leading "..." on 476 is how Scribe marks a resumed turn (Panel §2).

So the algorithm works on **word ranges**, not on sentences or chunks. Word numbers are **word-only indexes**: positions among Scribe's `type: "word"` tokens, skipping spacing and audio-event tokens. These are the same indexes chunks.json uses (`i0`, end-exclusive `i1`).

## Two phases: candidates, then cards

The first draft made every card when a source came in. The panel showed three problems with that (Panel §3):
- it costs 45–90 minutes of Claude per episode;
- the backlog keeps old rules after you give feedback;
- the first source processed takes a nugget, even when a later source has a better span.

So making cards is split in two:

```
WHEN A SOURCE COMES IN  (code + one Sonnet pass; minutes, cents)
  ingest      every word: lemma, sense, flags; every expression        (step 0)
  1 nuggets   which unknown item-senses appear here
  2 cut points measured from the audio
  3 spans     every span between cut points around each occurrence
  4 filters   hard rules
  5 quality   score the survivors; store the best span per occurrence
              → candidates table (no cards yet)

WHEN THE SEND PAGE LOADS  (code, instant)
  rank        re-check every candidate against what you know now,
              keep the best per item-sense across all sources, sort

TOP-UP: KEEP ~15 FINISHED CARDS READY  (API: Sonnet; D25, D26)
  6 judge     Claude (card writer): could the meaning be guessed from this clip? (D33)
  7 Claude    pick / trim / reject, check for mishearings, write the card
  8 card      cut audio, waveform, fields
```

Nothing is lost compared with v1: every i+1 span is still found and kept for every source, as a **candidate**. Only the expensive writing waits until a card is about to be shown. A rule you add today applies to the next card written.

## Step 0. Ingest: what each word is, in context

The one Sonnet pass from D21 does more than lemmas. For every word it returns:

- **lemma** and **sense**. The sense is a short key (`padre/cool`, `coyote/smuggler`, `bestia/train`, `mano/bro`), and is only needed when the meaning differs from the most common dictionary sense. A seeded list of ~200 words whose meaning differs in Mexico (Panel §1) tells Sonnet where to look.
- **flags**:
  - `false_friend`: an English look-alike that means something else here (*decepcionado*, *embarazada*, *actualmente*, *realizar*). Checked against a seeded list plus Sonnet's judgment in context.
  - `guessable_cognate`: an English speaker would get the right meaning *here*, by ear (*gobierno*, *documento*). It is a judgment about this sentence, not a property of the word.
  - `name` / `number` / `hesitation` (*eh*, *mm*, *este* as a filler) / `english`. A name used as slang (*un Benito* = a 500-peso note) gets a sense instead of `name`.
  - `register`: vulgar / informal / regional.
  - `mention`: the word is being talked about rather than used (*¿cómo podrías definir ciscado?*). Mextalki is a teaching show, so this is common (Panel §5).
- **grammar features** that make a sentence hard to follow at speed: past subjunctive, the conditional perfect, clitic clusters (*se lo*), and a few others. These count toward i+1 (Panel §1, §9).

**Expressions** come with a category. Only non-compositional ones are items that can block i+1 (Panel §1, §4):
- idioms;
- reflexive verbs whose meaning shifts;
- *mexicanismos*;
- discourse markers;
- set phrases.

Transparent collocations (*tomar una decisión*) are recorded but never count as unknown. Split expressions (*echarle … ganas*) are stored as a set of word positions, not a range.

Ingest **lists** every multiword expression, however basic (D28); this list of categories decides which can block i+1. The full ingest pipeline (review, ruling, sense check, rating) is in [PLAN.md](../history/plan-v2.md).

**Sense keys come from one list (D32).** An item is lemma + sense: `fresa` (strawberry) and `fresa/posh` are different items, so an old *fresa* = strawberry card doesn't make `fresa/posh` known. Keys are reused from a shared `senses` table, and merged keys become aliases, so the same meaning always gets the same key across episodes. Anki cards are matched to keys from the same table.

**Words inside an expression don't count on their own.** When a span is checked, a word whose position belongs to an expression in that span (a known one, or the nugget itself) isn't counted as a separate unknown. It works by position: *ganas* elsewhere in the span still counts. Collocations don't cover their words.

## The known model

You know an item-sense if one of these is true:
1. **Anki:** a **mature** card (21+ days) teaches it. The card's text decides the sense; if it can't be told, the most common sense. **Suspended cards are ignored** everywhere Anki is read: they never make anything known (D27).
2. **Triage:** you marked it known in the **one-time triage**. Before the first run, the dashboard lists the top ~150 candidate nuggets, and you click known or unknown on each. That fixes most of the model's errors for the price of a few minutes (Panel §1).
3. **Mark:** you marked it `known` later (Anki tag or dashboard).
4. **CEFR floor:** it's in a CEFR band you cover at ≥ 95% (v1 used 80%, which marked too much as known).

These always count as known, so they never block i+1:
- English words;
- words flagged `guessable_cognate` in that sentence.

These never count as known from the floor or a cognate guess: false friends, and senses that differ from the textbook meaning.

**Tag words don't block.** A short list of very frequent tags and vocatives (*güey*, *mano*, *o sea*, *no mames*, *la neta*) doesn't count against i+1 until each has had its own card. Otherwise almost no casual span is i+1: *güey* (71 uses) and *mano* (69) are the top two unknowns in Lecumberri (Panel §6). Each tag word is still a nugget and gets its card early.

## Step 1. Nuggets: what is worth a card

A **nugget** is an item-sense that occurs in this source and is:
- **unknown** (above);
- **available**: not `park`ed (30 days), and it has no active card in Anki (a suspended card isn't active, D27);
- **real**: not a name, number, hesitation sound, audio event or English word. Interjections and discourse markers (*órale*, *híjole*, *chale*, *aguas*, *¿mande?*) **are** nuggets (Panel §5);
- **not only mentioned**: at least one occurrence where it's used rather than talked about.

> **Replaced (D34):** the order now comes from the four-level scale in [prompts/ranking.md](../prompts/ranking.md), not from this formula. Kept for the record.

Each nugget's **value** is between 0 and 1. It's computed at **rank time**, because its inputs change (Panel §3, §4):

```
value = 0.55 · recurrence     how many of YOUR sources/episodes it occurs in:
                              min(1, log2(1 + sources) / log2(9)), so 8+ sources = 1
      + 0.20 · expression     1 for an expression, 0 for a single word
      + 0.15 · level fit      1 one CEFR band above your floor, 0.5 two above, 0 further;
                              0.5 for mexicanismos and discourse markers (CEFR lists don't have them)
      + 0.10 · recent         1 if you listened to it in the last 7 days
```

Recurrence counts **distinct sources**, not tokens, so one host's verbal tic doesn't dominate. General Spanish frequency (Zipf) is left out: your library already measures what matters to you, and counting both double-counted frequency.

## Step 2. Cut points, measured from the audio

The panel measured the real data. Scribe's gaps between words are mostly *not* silence: gaps of 50–200 ms are silent only 1–15% of the time. Audio stays loud for a median 200 ms past Scribe's word end in Lecumberri. And Radio Ambulante has an untagged music bed under 41% of its speech (Panel §2). So cut points come from the waveform, and Scribe's times are only a guide.

1. **Measure:** compute loudness (RMS in 10 ms frames) over the source.
2. **Find quiet runs:** a quiet run is ≥ 80 ms within 6 dB of the local noise floor (a 5 s window).
3. **Absolute floor:** a quiet run only counts if that floor is below −50 dBFS. Under a music bed it isn't, so the cut needs a fade long enough to hide the bed, or there is no cut point there.
4. **Snap to words:** each quiet run is matched to the Scribe word gap it falls in. A gap with no quiet run is not a cut point, whatever Scribe's times say.
5. **Speaker changes:** a speaker change with a gap ≤ 50 ms is **overlap or a mislabel**, never a cut point. Scribe never lets two speakers' word times cross; overlapping talk is put one after the other with a zero gap (27 of 206 speaker changes in Lecumberri).
6. **Unreliable edges:** words with zero duration or under 60 ms are never used as span edges.

Each cut point gets a **boundary strength** (0–1): how much it sounds like the end of a thought. It combines the pause length, punctuation (. ? ! strongest, then , and :), a clause ending, and a discourse marker starting the next word (*o sea*, *pero*, *bueno*). This is the same signal priming's chunker uses. The function would move to `shared/` so both projects use one copy.

Roughly one cut point per 7 words in Lecumberri, more in narration. The cutter is planned as `mining/cut.py` (not written yet).

## Step 3. Spans: every candidate around each occurrence

For each occurrence of a nugget, list every span that:

- **starts and ends at cut points.** It can't start on a word with a leading "..." (a resumed turn);
- **contains the whole nugget** (every position of an expression);
- **stays within one speaker's turn.** A **backchannel sandwich** doesn't end a turn: A, then B for ≤ 3 words and < 1 s, then A carrying on. The backchannel stays in the clip and is greyed out in the text. A sandwich whose middle is a nugget, a completion or an echo is not a backchannel;
- **is 3–25 words and 1.2–10 s.** **Set phrases** (*no mames*, *a huevo*, *son de chocolate*) may be 2 words and 0.6 s, but a span that also holds the neighbouring clause is preferred (Panel §5).

**Repeated audio** counts once: a cold open that replays a later moment gives one occurrence, not two.

## Step 4. Filters: hard rules

A span is dropped if any of these hold:

| Rule | Why |
|---|---|
| Another unknown item-sense or unknown grammar feature besides the nugget. Tag words, English and guessable cognates don't count | not i+1 |
| A speaker change with a gap ≤ 50 ms inside it, other than a backchannel sandwich | overlapping voices or a wrong speaker label |
| A `[…]` event inside (any bracketed token: `[música]`, `[musica]`, `[risas]`, `[se ríe]`, `[melodía suave]`) | noise in the clip; laughter is dropped in v1 |
| A word below this episode's confidence floor (its 2nd percentile of logprob, about −0.2) | possible mishearing. Weak on its own: Scribe is overconfident, so step 7 also checks |
| It **ends** on a word that can't end a thought (*de*, *la*, *y*, *que*), or on a trailing cut-off ("-", "--", "…") | half a thought |
| It **starts** with a lone *que*, a dangling object pronoun, or a leading "..." | depends on what came before |
| A **restart** inside it: a word marked "-", or a repeat that comes after a pause (*es que- es que*) | start at the restart instead. Plain repetition without a pause (*en, en, en*) is just speech and stays |
| The nugget is flagged `mention` here | talk about the word, not use of it. Kept as material for the explanation |
| No finite verb and fewer than 3 content words, unless it's a set phrase | too thin to be an idea |

## Step 5. Quality, and storing candidates

Each surviving span gets a **quality** between 0 and 1:

```
quality = 0.35 · idea        start and end boundary strength; has a finite verb
        + 0.30 · shows       known content words around the nugget, nugget not first;
                             a span that reaches back for the clause that explains it wins
        + 0.15 · brief       best 6–14 words, gentle fall-off up to 10 s
        + 0.20 · clear       confidence, speaking rate vs this speaker's average,
                             small bonus for narration
```

*Shows* outweighs *brief*. In RA 119, "Para ellos es lo de menos." is short, but only with 118 before it can you guess *lo de menos* (Panel §4).

**What's stored:** the best span **per occurrence** goes into the `candidates` table, with every score component. Different occurrences are kept separate, so a nugget's top choices aren't three nested versions of one moment (Panel §4). That's the end of the work done when a source comes in.

## Ranking, when the Send page loads

There's a few thousand candidates at most, so they're re-scored and sorted from scratch every time. No heaps (Panel §3):

1. **Re-check i+1** for every candidate against today's known model. Candidates whose nugget is now known, or that are no longer i+1, drop out. They come back if that changes again.
2. **Score each candidate:** `score = value · (0.5 + 0.5 · quality)`. Value comes first; quality can at most halve it. So a great span of a modest nugget can beat a poor span of a frequent one.
3. **Keep the best candidate per item-sense** across **all** sources. The best moment wins, not the first one processed.
4. **Leave out** paused shows and episodes, and items with an active card.
5. **Sort.** The optional variety penalty (a show that just gave several cards drops a little) stays a dashboard switch, off by default.

The ranking stops at the top. The first ~15 that already have finished cards are what the Send page shows, 5 at a time.

## Top-up: keeping ~15 cards ready

Whenever fewer than ~15 finished cards are waiting at the top of the ranking, the always-running process makes the next ones (steps 6–8). One send of 5 triggers 5 more in the background, so you can keep sending.

### Step 6. Quick judge

Since D33 this is done by the card writer itself, not the Decisions API (D20, replaced). For each nugget being topped up, take its **best candidate from up to 3 different occurrences** (from any source) and ask one predicate:

> "A learner hears only this clip. Could they guess what *‹nugget›* means here, without the story around it?"

The answer is used as a **hard cutoff**: below the threshold, the span is out. The threshold is tuned on the labelled set (see "Measuring it"). The probability is not used as a weight, because nothing shows it's calibrated (Panel §4).

This catches clips like *"Mano, yo traigo el de Galatasaray, no son fachas tampoco"*. It's grammatically complete, but meaningless without the jersey joke.

### Step 7. Claude makes the call

Claude writes the cards through the API, because the process runs unattended (D25, D26):

- **Model:** **Sonnet 5.5**. It beat Haiku 5.5 in a blind test on 13 real nuggets (6–0, 7 ties), mainly on register and gloss fixes for crude Mexican slang ([write-up](reviews/2026-12-02-haiku-vs-sonnet.md)). Opus is used only to redo a card you flagged as a dud.
- **Batched:** 5 nuggets per call (one top-up), so the instructions, rules and episode summary are sent once per call, and they're **prompt-cached** across calls.
- **Reused, not rewritten:** for a primed source, the English gloss is the primes over the span and the scene note comes from the episode summary and chapter, so the model writes only the choice, the explanation and the register. For a source that was only ingested, it writes the gloss and scene note too.
- **Lean input:** the best 1–2 candidates that passed the judge, not 3; only the candidates' own words are numbered.
- **Cost, estimated** (~1,800 new input tokens and ~250 output per card):

  | Model | Per card | 15 cards | 10 cards/day for a month |
  |---|---|---|---|
  | Sonnet | ~0.6¢ | ~9¢ | ~$1.80 |

  These are estimates until the first real calls are logged; the ledger records actual token use per card.
- **In a Claude Code session,** the same step can run there instead, at no extra cost.

For each nugget, the model sees:
- the judge's survivors (the best 1–2; the next ones if it rejects them), each with the line before and after;
- the episode summary and chapter;
- **a dictionary entry** for the item (Wiktionary, via `dict`). Every explanation is grounded in it, so Claude doesn't invent meanings for slang (Panel §8, the "wrong meaning" dud);
- any `mention` spans of the same nugget, which are often the hosts defining it;
- `mining/prompts/cards.md` and the rules distilled from [FEEDBACK.md](../FEEDBACK.md). The rules are read, not the whole log.

It then:

1. **Checks for mishearings.** The confidence filter barely catches them (e.g. *Script* for *Scribd*). A wrong word is either fixed in the card text, when the audio clearly says something else, or the span is rejected.
2. **Picks** the best span, or **trims** it at existing cut points (the cutter checks this), or **rejects all**, with a reason. If all are rejected, the next 3 candidates are tried **once**, then the nugget is skipped for now and logged.
3. **Writes the card:**
   - the explanation (English in practice, Spanish when comprehensible);
   - the **register** (vulgar / informal / regional) where it applies;
   - for a source that wasn't primed: a natural English gloss of the span in priming's aligned style, and a one-line scene note.

### Step 8. The card

- **Front:**
  - the clip, cut at the measured cut points, with short fades. Longer fades are used under a music bed;
  - the waveform with the nugget's region marked.
- **Back:**
  - the sentence with the nugget highlighted;
  - one line of meaning, plus the register when there is one;
  - collapsed below it: the explanation, gloss, scene note and source (show, episode, time).

## Two speakers and interruptions

What Scribe actually does, measured on the two seed sources (Panel §2):
- **Overlap.** It never lets word times cross. Overlapping talk comes out one after the other, with a **zero gap** at the speaker change.
- **Backchannels.** They come out as their own short turns: A–B–A sandwiches, 51 of them in Lecumberri.
- **Leading "...".** A leading "..." marks a speaker resuming after an interruption. It's the best interruption signal in the data.
- **Clean turn changes are a minority in conversation:** about 39% of Lecumberri's speaker changes have real silence. Narration does far better (84% in Radio Ambulante).

| Case | Example | How it's handled |
|---|---|---|
| **Clean turn-taking** | A finishes, a pause, B answers | Each turn is its own source of spans. A speaker change in measured silence is a cut point. |
| **Backchannel** | B says *ajá* between two parts of A's sentence | A backchannel sandwich: A's turn continues across it, and the *ajá* stays in the clip, greyed out in the text. The list of backchannel words comes from real data (*sí*, *ajá*, *ándale*, *claro*, *mhm*, …). A nugget is never treated as a backchannel. |
| **One speaker interrupts the other** (either direction) | B: "ni siquiera le hizo falta-" A: "Revisar así bien" | The cut-off fragment fails step 4 (trailing "-"). The part before it is still a good span. A zero-gap switch is not a cut point, so the interrupter's span starts at their next measured silence. The interrupted speaker's resumption ("...revisar") can't start a span. |
| **Overlapping talk** | both talk at once | A zero-gap speaker change. There's no cut point, and it can't sit inside a span. |
| **Self-interruption, restart** | "es que- es que no sabía" | The span starts at the restart (step 4). |
| **Idea finished by the other speaker** | 474–476 | Not a card in v1. It needs exchange cards (see "Later"). |
| **Wrong speaker label** | RA 482–486: Percy labelled as another voice mid-sentence | Shows up as a zero-gap "speaker change" inside a sentence, so the span is dropped. Claude may also notice in step 7. |

**Exchange cards wait for a count.** Run steps 0–5 on the Lecumberri episode and count the nuggets whose only occurrences are inside two-speaker stretches. If that's a lot, exchange cards move into v1. They are preferred over **stitching** (cutting the other speaker out and joining the pieces), which produces speech nobody said that way.

## A second card for the same item

An item-sense has **one active card** at a time. Two cases bring in a new one:
- **The card becomes a leech** (8 lapses): its clip is replaced by the next-best candidate from a different source.
- **The card matures** (21 days): optionally, a second card with a different context. This is a switch, off by default.

So a word can be met in several contexts, as vocabulary research recommends, without the queue filling up with repeats (Panel §7).

## What feedback changes

Each dashboard removal reason points at a likely step:

| You said | Likely step | Typical change |
|---|---|---|
| Bad cut | 2 | quiet-run length, dB margin, fade |
| Doesn't make sense alone | 4, 6 | a new start/end rule, the judge threshold |
| Wrong meaning | 0, 7 | the sense list, a rule in `prompts/cards.md`, the dictionary lookup |
| Too easy | known model | triage, tag-word list, cognate flag |
| Too hard | known model, 4 | asks *which word*, then demotes it |
| Boring | 7 (the span), then value | Claude may reject dull spans; the weights only change after a pattern |
| Transcription error | 7 | the mishearing check |

Guards against over-tuning (Panel §8):

- **Every card stores why it was chosen:** the score components, the judge's answer, Claude's reason, and the model and prompt versions. `mine.py why <card>` prints it, so a dud can be traced to the term that ranked it.
- **Duds you notice in Anki weeks later** are logged as implicit feedback: suspending a mined card, leeches, and three or more lapses in the first week. (This only logs feedback; a suspended card still counts for nothing in the known model.)
- **A weight changes only after 3+ duds of the same kind,** and only if the labelled set doesn't get worse.
- **Claude condenses FEEDBACK.md into rules in `cards.md`** (the log stays, but Claude reads the rules).

## Defaults

| Setting | Default |
|---|---|
| Cut point | quiet run ≥ 80 ms within 6 dB of a 5 s floor; floor below −50 dBFS |
| Speaker change counts as overlap | gap ≤ 50 ms |
| Backchannel | the middle of an A–B–A sandwich, ≤ 3 words, < 1 s, not a nugget |
| Span length | 3–25 words, 1.2–10 s (best 6–14 words); set phrases from 2 words, 0.6 s |
| Confidence floor | this episode's 2nd percentile of logprob (≈ −0.2) |
| CEFR floor | bands with ≥ 95% coverage |
| Known from Anki | mature cards (21+ days); suspended cards ignored |
| Candidates per nugget sent to the judge | best of up to 3 different occurrences |
| If Claude rejects all | try the next 3 once |
| Finished cards kept ready | ~15 |
| Active cards per item-sense | 1 (a second context when mature: off) |
| Weight change | after 3+ duds of the same kind |

## Measuring it

1. **Labelled set.**
   - Run steps 0–5 on the two seed sources (Lecumberri and Radio Ambulante).
   - Take ~100 top candidates and label each with you: good card, bad card (and why), or no card should exist.
   - This set is frozen. It tunes the judge threshold, and every later change to a weight or rule is replayed against it before it's accepted.
2. **Red-team baseline.** On the panel's 18 hand-walked nuggets, v1's rules gave 8 good cards, 4 bad cards and 6 with no card. v2 should turn most of the "no card" results (*coyote*, *la bestia*, *Benito*, *no mames*) into candidates, and drop the bad ones in steps 4 or 6.
3. **Which model writes cards:** settled for now (D26, Sonnet). Re-run the blind Haiku-vs-Sonnet comparison on the labelled set when the card rules change a lot, or once writers get a dictionary entry; Haiku would save ~$2 a month.
4. **After launch:** the dud rate per batch on the dashboard, alongside the labelled-set score. Batches alone mix changes in the algorithm with changes in which sources are queued.

## Questions for you

1. **Tag words** (*güey*, *mano*, *o sea*, *no mames*, *la neta*) don't block i+1 and get their own cards early. Agree, or have you already learned them?
2. **The one-time triage** of ~150 nuggets before the first run: a few minutes of clicking. Worth it?
3. **A second context when a card matures:** off by default. Do you want it on?
4. **Backchannels left in the clip,** greyed out in the text: OK?

## Later

- **Exchange cards:** a short back-and-forth as one clip with speaker labels, i+1 across both speakers and ≤ 25 words. Covers ideas finished by the other speaker, and question-and-answer pairs where the question gives context for a nugget in the answer. Comes in once the Lecumberri count says it's worth it.
- **Grammar cards:** a tense or mood (*hubieran dicho*) as the one new thing. Grammar features already count toward i+1 (step 0); this would make them cards too.
- **Laughter:** spans with `[risas]` are dropped in v1; they may be fine once fades are tuned.
