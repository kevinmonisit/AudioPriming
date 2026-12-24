# Adversarial review of the card algorithm (2026-11-29)

Five reviewers attacked [card-algorithm.md](../../history/card-algorithm.md), each from a different side:
- **Linguist:** second-language acquisition and Spanish.
- **Audio engineer:** ASR output and cutting, measured on the real Scribe data.
- **Red team:** 18 nuggets walked by hand through the Lecumberri and Radio Ambulante transcripts.
- **Algorithm skeptic:** scoring and system logic.
- **Learner, cost and complexity:** compared with Matt's workshop.

Claims marked ✔ were re-checked against the data by the main session.

**Red-team tally (18 nuggets):** 8 good cards, 4 bad cards, 6 with no card at all.

## 1. The known model counts the wrong thing (linguist, red team, learner)

An item is a lemma, so the model has no idea which meaning is meant.

- **Mexican senses are never mined.** *Padre* (cool), *ahorita*, *camión* (bus), *coyote* (people smuggler), *la bestia* (the freight train), *mano* (bro) and *Benito* (500-peso note) all count as known words, or are dropped as names.
- **i+1 is wrong in two ways.** Those senses also sit unnoticed inside spans certified as i+1. And "one card per nugget, ever" locks in whichever meaning came first.
- **The cognate cache misses false friends.** It is context-free, and the doc's own example is one: *decepcionado* means disappointed, not deceived. Others: *embarazada*, *actualmente*, *realizar*.
- **"Known" is too generous.**
  - The CEFR floor marks ~20% of each band as known by fiat.
  - Any lemma that appears in a deck counts, even on a new or leech card.
  - Morphology that defeats you at speed (*si me lo hubieras dicho*) still passes.

**Fix:**
- Make the item lemma + sense.
- At ingest, mark each word as "known in this sense, here, by ear", against a seeded false-friend list.
- Before the first run, do a one-time triage: click known or unknown on the top ~150 candidate nuggets.
- Count only mature Anki cards as known.

## 2. Step 2 and the speaker rules assume things Scribe doesn't do (audio engineer ✔, red team)

- **Overlaps never show up.** Scribe never lets word times cross (0 cases in either file ✔). Overlapping talk is put one after the other, with a gap of exactly 0 at the speaker change (27 of 206 changes in Lecumberri ✔). The 150 ms overlap rule can never fire.
- **Most Scribe gaps aren't silence.** Gaps of 50–200 ms are silent in the audio only 1–15% of the time. Gaps of 400 ms or more are silent ~80% of the time.
- **Word ends are late.** Audio stays loud for a median 200 ms after Scribe's word end in Lecumberri.
- **Real cut points are rarer than assumed:** about 1 per 7 words, so far fewer spans than "5–40 per occurrence".
- **Background music.** Radio Ambulante has an untagged music bed under 41% of its speech. A silence test relative to the noise floor would cut in the middle of the music.
- **The confidence filter does almost nothing.**
  - Only 30 and 26 words fall below −0.5 ✔ (5th percentile −0.05 / −0.02 ✔).
  - What it does catch is mostly names and numbers.
  - Real mishearings pass: *Script* for *Scribd*.
- **Backchannels come as their own turns.** Scribe writes them as A–B–A sandwiches (51 in Lecumberri). The most common one is *no mames*, which is a nugget itself.
- **A leading "..." isn't a cut-off.** It means a resumed turn (11 of 17), and it is the best interruption signal in the data.
- **`mining/cut.py` doesn't exist** ✔. The doc wrongly named it as existing.
- **Not reproduced:** the red team said there was 2.4 s of silence before chunk 475. I measured 0.36 s.

**Fix:**
- Compute cut points from the waveform: the noise floor plus a dB margin, a quiet run of at least ~80–100 ms, and an absolute floor so a music bed doesn't count as silence. Then snap them to Scribe gaps.
- Treat a speaker change with a gap of 50 ms or less as overlap, never as a cut.
- Define a backchannel as an A–B–A sandwich where B is 3 words or fewer and lasts under 1 s.
- Set the confidence threshold per episode at roughly the 2nd percentile. Claude checks for mishearings in step 7.

## 3. Making every card up front is the wrong time to make them (learner, algorithm skeptic)

- **Cost and speed.** 50–150 Opus calls per episode in step 7 take 45–90 minutes of a Claude Code session, and that can't run unattended.
- **Stale rules.** Cards already made keep the old rules after you give feedback.
- **First source wins.** Step 1 skips nuggets already waiting, so a perfect span in a later source is never even considered.
- **Stale scores.** The 7-day recency bonus, the library counts and the CEFR floor all drift. "Hide until i+1 again" has no defined heap operation.

**Fix:** separate *candidates* from *cards*.
- When a source comes in, code runs steps 1–5 and stores every scored candidate per (nugget, source), with its score components.
- When the Send page loads, recompute the scores against the current known model, keep the best candidate per nugget across all sources, and sort. This replaces the per-show heaps; a few thousand rows sort instantly.
- Claude writes cards only to keep about 15 ready at the top. This is Matt's top-up design.
- **This changes D23, which needs your decision.**

## 4. The scoring math (algorithm skeptic, red team)

- **Frequency is counted three times** (library count, Zipf, CEFR band), and the log term has no upper bound. Value × quality lets a poor span of a frequent word beat a great span. If value goes negative, multiplying by quality reverses the order.
- **Top-3 near-duplicates.** The top 3 spans tend to be nested versions of one moment. If Claude rejects all three, a clean 4th from another occurrence is never seen.
- **The judge's question is too easy.** "Complete thought?" says yes to things like *"Mano, yo traigo el de Galatasaray, no son fachas tampoco"*, which only makes sense with the story. Its probability isn't calibrated either, so it shouldn't be a multiplier.
- **"Brief" fights "shows".** RA 119 *"Para ellos es lo de menos."* wins on brief, but you can't guess the meaning without the line before it.

**Fix:**
- Normalise value to 0–1 and drop either Zipf or level_fit.
- Score = value · (0.5 + 0.5 · quality).
- Take the best span from each of up to 3 *different* occurrences.
- Ask the judge "Could a learner guess *‹nugget›* from this clip alone?" and use the answer as a hard cutoff.
- Rank "shows" above "brief" for short spans.

## 5. Rules that are missing or wrong (red team, linguist)

- **Short set phrases can never become a card.** Step 3's 3-word / 1.2 s minimum removes *no mames*, *a huevo* and *son de chocolate* before step 4's exemption can apply. Allow 2 words / 0.6 s for set phrases, or attach the phrase to its neighbouring clause.
- **Talk about a word passes every filter.** Mextalki is a teaching show, so spans like *"¿Qué es eso de ahí me atoraron?"* and *"¿cómo podrías definir ciscado?"* get through. Drop spans where the nugget is quoted or asked about, but use definition spans as material for the explanation.
- **The "real" filter throws out *órale*, *híjole*, *chale* and *aguas*.** Exclude only hesitation sounds.
- **The restart rule is too broad.** 17% of Mextalki chunks repeat a word ("en, en, en"). Count a repetition as a restart only if it's marked with "-" or the repeat comes after a pause.
- **English inside a span** (*first class*, *sloppy clothing*) has no rule. Count English words as known.
- **The cold open repeats later audio.** Count identical audio as one occurrence.
- **Narrated spans are cleaner.** Give them a small bonus.

## 6. Casual speech is rarely i+1 (red team, learner)

- *güey* (71 uses) and *mano* (69) are the top two unknowns in Lecumberri. They sit in almost every slang span, so nothing passes i+1. They are also what the value formula pushes to the top.
- Pairs that always occur together block each other, for example *guindado* and *la bestia*.

**Fix:**
- Give tags and vocatives one early card each, or have the triage mark them. Until then, they don't count against i+1.
- Add a register field (vulgar / informal / regional) that Claude fills in step 7.

## 7. "One card per nugget, ever" (linguist)

Vocabulary is learned from many encounters, and a leech has nowhere to go.

**Fix:** allow one *active* card per item-sense. A new context comes in when the first card matures, or replaces a leech's clip.

## 8. Feedback (algorithm skeptic, learner)

- **You only see the survivors**, so a single complaint will end up retuning the weights.
- **Duds found during Anki reviews weeks later won't get typed reasons.**

**Fix:**
- Freeze a labelled set from the two seed sources and replay any change against it.
- Store each card's score breakdown and the judge's answers, so `why <card>` can explain it.
- Require several duds of the same kind before changing a weight.
- Log suspends, leeches and early lapses as implicit dud signals.

## Where the reviewers disagree

- **Clip length.** The learner reviewer wants clips of 6 s or less for daily review. The red team found that short clips lose the context you need to guess the nugget. Middle ground: about 10 s at most, with "shows" ranked above "brief".
- **Complexity.** The learner reviewer would cut the Decisions API judge, the cognate API, the merge and the funnel from v1. The others would make the judge stricter. Middle ground: keep one judge question (can the nugget be guessed from the clip?), and postpone the cognate API, the merge and the funnel.

## The first changes, in order

1. Key items by lemma + sense, judge "known" for each word in context at ingest, and run the one-time triage. (§1, §6)
2. Measure cut points from the audio, and treat zero-gap speaker changes as overlap. (§2)
3. Store candidates instead of making cards up front; recompute when the Send page loads; Claude tops up to about 15 cards (changes D23). (§3)
