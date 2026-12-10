# Adversarial panel on the mining plan (2026-12-09)

**Asked:** attack the whole plan: daily use, clunkiness, ways card generation fails. Add an investigation of turning your Anki collection into the known-items bank. Then plan how to verify all of it.

**Panel:** six read-only subagents:
- daily use (UX);
- card-generation failures;
- operations and limits;
- learning value;
- scope;
- Anki parsing (read a copy of your real collection).

Two claims were re-checked by hand: the transcript bug and the sense-key match rate.

## The verdict in one paragraph

After ~12 days of mining design there are 32 decisions and three rounds of answer keys, and **zero cards**. Every reviewer, from a different angle, landed on the same two points:
1. **Get 20 real cards into Anki before building most of the plan.** Many of the plan's dials (quality weights, judge threshold, dashboard pages, D30–D32) are being tuned before anyone has heard a card.
2. **The expensive errors are silent.** An item wrongly treated as *known* never gets a card, so it never gets feedback and never gets fixed. The plan's claim that "an over-eager ingest costs a little extra attention, never a bad card" only covers the visible half.

## Where reviewers agreed (3 or more)

| Finding | Who | Evidence | Proposed change |
|---|---|---|---|
| **No card exists yet; the first one arrives at build step 4** | scope, UX, learning | FEEDBACK.md is empty; steps 1–3 come first | A walking skeleton: 20 cards in ~5 steps (below) |
| **False "known" errors are silent and costly** | failures, learning, Anki | Sense recall 75%. Sonnet adds 23 cognate flags gold lacks (*periplo*, *firmar*), and cognates always count as known. Missed slang senses fall back to a plain lemma the CEFR floor marks known. | Lean toward unknown: no sense means basic sense; a cognate flag needs a second check; the CEFR floor doesn't apply to lemmas with a slang sense in casual speech |
| **Sense keys drift** | failures (verified) | Same sense, same key only **39 of 84** times (46%). *mano/bro* vs *mano/buddy*, two keys for *coyote*, three for *camioneta*. The scorer checked whether a sense was given, not whether keys match. | Ingest picks from a numbered menu of existing keys, or says "new". Score key matches. D32 is a requirement, not an extra. |
| **Basic expressions flood the ranking and block i+1** | failures, learning | Most frequent gold forms: *ir a + inf* (19), *casarse* (8), *poder/tener que + inf* (7). Which categories block i+1 isn't defined. | Decide once, per category, what can block. Seed A1–A2 constructions as known. Grammar features add a note, not a block. |
| **Pro limits stop ingest midway; nothing resumes** | ops, UX | ~36 calls per hour of audio; the subagent run already hit the 5-hour cap; "idempotent" has no mechanism | A `batches` table (status, prompt hash, model). Each batch saved on its own. A usage-limit failure pauses the run and never retries into the limit. |
| **Where card writing runs is unsettled** | ops, scope, UX | "Subscription over per-token" (D7, D29) vs "unattended top-up via the API" (D24, D26) | Write the first cards in a session. Decide on the always-running process only once hand-made batches become a chore. If it's API: a hard monthly cap plus alerts, and no `claude -p` inside the background process. |
| **Daily load and feedback friction** | UX, learning | "8 sends = 40 cards a day" works out to ~350–450 reviews a day. Tags and a free-text field are many taps on a phone. | Cap at 10–15 new cards a day. Anki **flags** (one tap) instead of tags. Send always queues, even with Anki closed. A compact list view. |

## Tensions with your own ideas

- **The D30 review (a second opinion via the Decisions API):** scope and learning say cut it. The gap it fixes is ~5 points, mostly basic items you shouldn't card anyway. Measuring it also risks reviewing the review forever. Your reason for it, that only another model or a human can find Opus's blind spots, still holds. Suggestion: defer it until real duds trace back to ingest.
- **Recurrence as the main value signal (0.55):** learning says that in a small library it measures topic, not usefulness. That supports your 1–5 rating idea (D31). It also argues for adding back a general frequency prior.
- **Fading primes:** learning says knowing every item in a chunk isn't the same as following it at speed. Keep it opt-in per show, and test it with dictation.

## Other findings worth keeping

- **Mishearings become nuggets.** A misheard word looks rare, so it looks unknown. Add a `suspect` flag in ingest, and check the audio around a nugget with a second transcription before a card is written.
- **One clip per item gets memorized.** You learn the recording, not the word. Store 2–3 clips per note and rotate them.
- **Discourse markers fail the guessability judge** (*la neta*, *órale*), so they'd never become cards. Give them their own threshold.
- **A bad feedback rule can damage many cards.** Replay each rule change on ~30 frozen written cards.
- **A new show type** (street interview, audiobook, Spain) can yield zero candidates. Track a funnel per source, with an alarm.
- **Backups:** `work/`, `ledger.json` and the future `mining.db` are on one laptop only. Paid transcripts, triage and dud labels can't be rebuilt.
- **Observability:** failures in the background process show up only as "no new cards". Add a heartbeat and a macOS notification.

## Bugs found in existing code

- **`shared/transcribe.py:33–34` (verified):** the cost is recorded before the transcript is saved. A crash between the two lines means you paid and have no file, and the "already exists" check then allows paying again. Fix: swap the two lines.
- **`shared/ledger.py`:** written with a plain `write_text`, which isn't atomic. That matters once several processes write it. Fix: write to a temp file, then `os.replace`.

## The Anki collection (read from a copy)

**What's there:**
- 66 decks, 10,712 notes; FSRS is on.
- **~3,690 mature Spanish cards outside the conjugation deck** (4,332 with it).
- Median last review 372 days ago, but FSRS still estimates 90% recall.

| Note type | Notes | How to read the target |
|---|---|---|
| Basic | 1,503 | bold/underlined words, else "x → y", else the model (mostly sentences; 149 English fronts) |
| Migaku | 957 | `Target Word`; every word already has lemma markup; 342 list more than one possible lemma |
| ES1Kv2 | 996 | one word + definition; leans toward Spain |
| Cloze (Kwizik, Chunking) | 373 | the cloze hint holds the lemma |
| Conjugation | 4,246 | verb *forms*, not meanings |

**How to read it:**
- Bulk reads come from a copy of the SQLite file. AnkiConnect is only for pushing cards.
- Mature = in review, not suspended, interval ≥ 21 days. Also require FSRS recall ≥ 0.8: 53 mature cards are below 0.7.
- Re-parse a note only when a hash of its target fields changes. Tag edits change `mod` all the time.

**Sonnet on every card?** Workable, but a hybrid is better:
- Clean notes (~2,000) are parsed by code.
- Sonnet labels the messy ones (~2,300), 100 notes per call.
- Total ≈ 0.6M tokens, the same as one hour-long episode, run once. Later syncs are tiny.

**Rules it proposes:**
- **Only the card's target becomes known.** Other words in a sentence card get a weaker "seen" status.
- **When the card doesn't say which sense, use the basic one, never "the most common".** "Most common" could make *ahorita* or *lana* slang look known. This changes card-algorithm.md.
- **The conjugation deck counts as grammar only, not vocabulary.**
- **Anki's expressions are seeded into ingest's expression list.** Ingest then reuses their citation forms.

**Top failure modes:**
- conjugation cards read as known meanings;
- ambiguous Migaku lemmas (*casado*/*casar*);
- Migaku lemmas that differ from ingest's (`me` → `yo`);
- a target word whose card really teaches an expression (*gallina* / *piel de gallina*);
- suspended cards that were "too easy";
- items learned by reading but not by ear.

Note: a copy of your Anki collection now sits in this session's scratch folder (`scratchpad/anki/`). It never left the machine and can be deleted.

## Verification plan

Three phases. Each test has a pass mark, and each result settles a specific decision.

### Phase A: tests on data you already have (no building; about a day)

| # | Test | Passes if | Decides |
|---|---|---|---|
| A1 | **False knowns:** on the 10 gold batches, find tokens where Sonnet missed a sense or added a cognate flag, and check whether the CEFR floor would then mark them known | under ~5 silent false-knowns per 1,000 words | how hard to lean toward "unknown" |
| A2 | **Key reuse:** seed a senses menu from b01–b05, rerun Sonnet on b06–b10 with the menu shown | exact key reuse ≥ 90% | whether the menu design of D32 works |
| A3 | **Expression flood:** run the value formula on the gold with an empty known set | basic MVC/IRV/locución not the bulk of the top 20 | the blocking list per category, and the A1–A2 seed |
| A4 | **Anki sample:** 100 notes across note types, labelled by you (or by Opus with you checking) | keys ≥ 97% right on code-parsed notes, ≥ 90% on model-parsed; wrongly known ≤ 2% | whether the hybrid Anki parse is trusted |
| A5 | **One full episode:** ingest with Sonnet, `/usage` checked before and after, killed at batch 10 and resumed | ≤ ~25% of a 5-hour window; resume skips finished batches | Sonnet vs Opus (D29); resumability |

### Phase B: the walking skeleton (about a week)

1. Ingest one Lecumberri episode into a bare `mining.db`.
2. Known = mature Anki targets (A4's rules) plus a `known.txt`.
3. Count i+1 chunks, using priming's chunks as spans. **Gate:** at least ~30 per episode. If fewer, fix the known model or pick an easier source before building ranking.
4. A crude cutter: grow from Scribe's times to the nearest quiet frame, skip the chunk if there's none. Listen to 10 clips. **Gate:** 8 or more sound clean.
5. Claude writes 20 cards in a session and pushes them to a test deck. Study them for a week, logging every dud in FEEDBACK.md. **Gate:** count how many duds trace back to ingest vs cutting vs the known model. Build next whatever the duds point at.

### Phase C: is it working? (4–6 weeks of use)

- **i+1 precision:** on first review of 50 cards, ≥ 70% have exactly one unknown.
- **Transfer:** for matured items, play a different, never-studied clip of the same item. ≥ 80% understood.
- **Control:** hold back a random 20% of top nuggets. At week 6, test both groups on fresh clips. The difference is what the system adds.
- **Anki health:** true retention 85–90%, leeches under 5%, seconds per review steady.
- **Listening:** a weekly 10-sentence dictation from an unprimed episode; comprehension of a fixed benchmark episode at weeks 0, 3 and 6.
- **Time ratio:** Anki plus dashboard time vs listening time stays at or below 1:2.

## Decisions this needs from you

1. **Walking skeleton first,** before the dashboard, the background process and D30–D32? (Every reviewer recommends it.)
2. **Which Anki decks count as known**, and is the conjugation deck grammar only? (PLAN question 2.)
3. **D30:** defer it until duds point at ingest?
4. **A daily cap** on new cards (10–15)?
5. **Do you study on your phone?** If yes, flags instead of tags.
6. **May I fix the `transcribe.py` order bug** (two lines)?
