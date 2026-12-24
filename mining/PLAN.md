# Mining plan (v3, 2026-12-24)

**Goal:** turn the podcasts you listen to into a small number of good Anki cards, made from the real audio, so you understand more of what you hear. Accuracy and card quality come before cost. You do about 1–3 episodes a week.

This replaces [plan v2](history/plan-v2.md). It describes what we actually do now, what comes next, and what's waiting for your decision.

**For Claude:** re-read this page before summarising the plan or building anything from it. When something is built, check it against this page line by line.

## The whole thing in one picture

```
 YOUR ANKI                    A PODCAST EPISODE
     |                               |
 known list                    1. Transcribe
 (word + meaning)                    |
     |                         2. Opus reads every line: each word
     |                            and expression, with its meaning there
     |                               |
     +------------------------> 3. Compare meanings -> what's new to you
     |                               |
     |                         4. Find clips that start and end
     |                            at a real pause and make sense alone
     |                               |
     |                         5. Write the cards
     |                         6. A fresh Opus checks them blind
     |                               |
     |                         7. Rank them: Core, Common,
     |                            Occasional, Rare
     |                               |
     |                         8. WEBSITE: top 5 across your shows
     |                            keep / bury / reject + why
     |                               |            |
     |                         9. Anki file    feedback changes
     |                               |         steps 3 to 7
     +---- learned or "too easy" ----+
```

## Where things stand

| Part | Status |
|---|---|
| Known list from Anki | **Done.** 3,255 cards read; 2,829 different items count as known |
| Reading an episode | **Works.** First episode: No Hay Tos, "¿Un México Cashless?", 181 new items |
| Clips, cards, blind check | **Works.** 42 cards with audio |
| Ranking | **Written down.** 42 rated ([ranking.md](prompts/ranking.md)) |
| Grading page | **Works.** You've graded 3 of 42 |
| Website from this plan (Send, Shows, Cards, History) | Not built |
| Anki file | Not built |
| Other shows | Mextalki and Radio Ambulante are transcribed. Their audio is on your Mac |

Nobody has listened to the clips yet except you, so how good the audio is remains unknown until you've graded.

## What makes a good card

1. **One idea.** Heard alone, it makes sense as a thought. A clip can be part of a sentence, a whole one, or run across several transcript lines.
2. **One new thing,** and you know the rest.
3. **It shows the meaning,** or the card's context line fills the gap.
4. **It sounds clean:** starts and ends in real silence, with nobody talking over it.
5. **One active card per meaning.** *Banda* = people and *banda* = stripe are different things.

**Front:** the clip and its waveform.
**Back:** the line with the new part marked, the meaning, natural English, what they're talking about, a short note (vulgar, Mexican, how it differs from a card you have), the show, episode and time, and a field where you can write a note to Claude.

## The steps

Everything runs inside Claude Code on your plan. No API. Only transcription costs money. Scripts and instructions: [tools/episode](tools/episode/README.md).

### Once: your known list
- Opus reads a copy of your mature, non-suspended Spanish cards and writes what each one **teaches**: root form, meaning, example. The conjugation deck is left out.
- **Known means a word in one meaning,** not the word alone.
- Other expressions in a card's sentence are "seen", which never counts as known.
- If it isn't clear what a card teaches, it's "seen".
- It grows from: cards you learn, "Too easy", and anything you mark as known. New Anki cards are read now and then, only the new ones.

### 1. Transcribe
- ElevenLabs Scribe, on your Mac, after you confirm the cost.
- **Next episode:** give it a short list of words to expect (show and host names, places, slang), because its mistakes are mostly slang and names.
- About 1 likely error per 300 words in the first episode. Lines that look misheard are marked, and you decide by ear.

### 2. Read every line
- One Opus reader per section of about 95 lines lists **every** word and expression with what it means **in that line**. A script proves no word was skipped.
- One pass. In the first episode a second pass added 1 of 180 items. Check this once more on the next episode.

### 3. Compare with what you know
- By meaning. Same word with a different meaning is new. **Unsure counts as new.**
- Words with no card that look basic go into a "probably know" group. Nothing is silently dropped.

### 4. Find the clip
- Pauses are measured in the audio, not taken from the transcript.
- Every stretch between two pauses around the new item is tried (2–24 words, 1–10 seconds) and scored: sentence-like start and end, 5–16 words, no other new item, one speaker, no broken-off words.
- Claude picks the one that makes sense alone. **No good clip: the item goes on the waiting list** for a later episode.

### 5–6. Write, then check blind
- Opus writes the card. A second Opus gets the clip without the answer and works out the meaning. Any mismatch is fixed before you see it, and so are clips that stop just before the explanation.

### 7. Rank
- Level 1 Core (every day), 2 Common (most weeks), 3 Occasional, 4 Rare. Slang and standard words share one scale. Claude judges by [ranking.md](prompts/ranking.md).
- Order: level, then easier clip, then variety.
- After about 10 episodes, real counts replace the guess.

### 8–9. You choose, and it goes to Anki
That's the website, next.

## The website

A private page only you can open, on your phone or Mac. It replaces the plan's program running on your Mac.

### Send (the home page)
- **The top 5 cards across all your shows,** best first. You can change 5 to another number.
- **Where they come from:** each show and how many of the 5 it gave. Tap a show to see its own ranked list.
- **Each card in full:** play the clip, **hear what came before and after**, the line, meaning, English, context, note, level.
- **Why is this ranked here?** The level and the reason.
- **Decide on each card:** Keep, Bury, or reject with a reason: bad cut, wrong meaning, transcription error, too easy, too hard, boring. A note is optional.
- **Listen first:** hides the text until you ask for it.
- **Send:** the kept cards go into the Anki file, and the next 5 appear, re-ranked. The same meaning never shows up twice, even from two shows.
- **A counter** of new cards this week.

### Shows
- Each show and its episodes: how many new items, cards ready, sent, buried.
- The show's own ranked list.
- **Pause** a show or an episode. Its cards already in Anki stay.

### Cards
- Every card and what happened to it: waiting, sent, buried, rejected and why, known.
- Search, play, change your mind. Buried cards can be brought back here.

### History
- Every batch: when, which cards, which shows, what you rejected and why. The share of rejected cards per batch shows whether changes help.

### Later, in this order
- **Library:** your primed episodes. **Progress:** words learned over time, cards per week.

### On every page
- A box for feedback, and a way to add a word you heard that isn't there.

### What it records
Your decisions and notes, how often you replay a clip, how long you take, and whether you needed the text. Many replays means the audio is hard, even if you keep the card.

### What it can't do
- Reach Anki on your Mac, see whether Anki is open, or read your reviews.
- Make new cards. That happens when you ask Claude here.

### Done when
- [ ] Send shows the top 5 across shows, with a count per show
- [ ] Tapping a show gives its own ranked list
- [ ] Every card plays, and plays its context
- [ ] Waveform on each card
- [ ] Level and reason shown for each card
- [ ] Keep, Bury and all six reject reasons work, with notes
- [ ] The next 5 appear after Send, re-ranked, with no repeated meaning
- [ ] Shows and episodes can be paused
- [ ] Cards can be searched, and a decision can be changed
- [ ] History lists every batch
- [ ] The Anki file opens in Anki, in the right deck, with sound
- [ ] The 3 grades already given are carried over
- [ ] It works on a phone

## What your feedback changes

| You choose | The card | The word | What Claude changes |
|---|---|---|---|
| **Keep** | goes to Anki | one active card | |
| **Bury** | waits | not known; returns with a clearer clip, or when you ask | picks slower clips if you bury many |
| **Bad cut** | recut or replaced | stays | how clips are cut |
| **Wrong meaning** | fixed | stays | the card rules; similar cards are rechecked |
| **Transcription error** | fixed or dropped | stays | the word list given to the transcriber |
| **Too easy** | dropped | known | the known list |
| **Too hard** | dropped | back in the list, lower; needs a simpler clip | how much new a clip may hold |
| **Boring** | dropped | back in the list, one level lower | which clips and words get picked |

- Everything is written in [FEEDBACK.md](FEEDBACK.md). One complaint fixes one card. **The same complaint again becomes a rule** in `prompts/cards.md`, which starts with your first grades.
- Nothing changes by itself. It happens when you tell Claude you're done.

## Getting cards into Anki

1. **First: a file.** One tap on the website, or Claude sends it. You open it, and Anki adds the cards with sound to the deck named in the file. Your other cards and card designs aren't touched.
2. **Later, if the file gets annoying: one command on your Mac** that sends the kept cards through AnkiConnect. It needs Anki open and the add-on installed.

## Where everything is kept

| What | Where | Private? |
|---|---|---|
| Plan, rules, scripts | this repo, branch `main-3br4vi` | public |
| Transcripts, earlier tests, your card text | branch `gold-data` | public (you said that's fine) |
| Known list (`known_items.csv`) | sent to you; not in the repo | yes |
| Cards, clips, your decisions | the website | yes |
| Episode audio | your Mac | yes |

Two things can't be recreated, so they must be kept: **your reasons for rejecting cards,** and **the exact audio that goes with a transcript.** A second download can contain different ads, and then the times no longer match.

## Not building now

| Left out | Bring it back when |
|---|---|
| A program always running on your Mac, automatic top-ups | asking for the next batch becomes a chore |
| A database, shared sense labels | you see duplicate cards, or a new meaning gets skipped |
| A second reading pass, more accuracy tests on ingest | your rejects trace back to reading mistakes |
| "You understand 91% of this episode" | you want help choosing what to listen to |
| Primes that fade as you learn | the cards have worked for a while |
| Cards from two speakers' exchanges | good items keep landing on the waiting list for that reason |
| OpenAI's Decisions API | words you didn't know keep getting skipped as known; then only to recheck skipped words, after a small test |

## What happens next

1. **Build the website** and tick off the list above.
2. **You review.** Claude fixes the rejects, logs the reasons and fills the Anki file.
3. **Study the first 20 cards** for a week. That tells us more than any test so far.
4. **Second episode** ("Loco México Mágico"): one pass, clips chosen with what your feedback taught us.
5. **Bring in Mextalki and Radio Ambulante,** so the top 5 really comes from several shows. This needs their audio from your Mac.

## Waiting for your decision

1. **How many new cards a week?** The panel suggested about 15. At 10 a day, reviews could take 20–35 minutes daily within a few months (a simulation that guessed your speed).
2. **Is vocabulary the real problem?** The panel suggested a test: 40 random clips from an episode you haven't heard, sorting each miss into "didn't know the word", "knew it but didn't hear it" or "lost the thread". If you want it, **don't listen to "Loco México Mágico" first.**
3. **Which deck?** Suggested: a subdeck of 1.2 Audio Sentence Mining. The exact full name is needed.
4. **Explanations in Spanish** when you'd understand them, or always in English?
5. **Pausing:** by show, by episode, or both? This plan assumes both.
6. **Should primed episodes change** as you learn, dropping English for parts you know?
