# audioPrime: the whole plan (v3, 2026-12-24)

**Goal:** understand more of the real Spanish you listen to. Two tools work on the same podcasts and videos:

- **Priming** makes an episode you can follow now: a short English line, then the real Spanish.
- **Mining** makes Anki cards from the real audio, so you need less help later.

Accuracy and quality come before cost. You do about 1–3 episodes a week.

This one page covers both. It replaces [mining plan v2](mining/history/plan-v2.md) and is the current picture for priming too; the [priming design](priming/docs/plan.md) from November has ideas that were never built. Why things are the way they are: [docs/decisions.md](docs/decisions.md).

**For Claude:** re-read this page before summarising the plan or building anything from it. When something is built, check it against this page line by line.

## The whole thing in one picture

```
                  YOU PASTE A LINK
        "prime this" / "make cards from this" / both
                         |
        PART 1  Find the audio -> remove ads ->
                you OK the cost -> transcribe ONCE
                         |
          +--------------+---------------+
          |                              |
  PART 2  PRIMING                PART 3  MINING
          |                              |
  cut into natural chunks        Opus lists every word and
          |                      expression, with its meaning
  Opus fixes the cuts and                |
  writes each English line       compare with what you know
          |                      (your Anki cards)
  free local voice               |
          |                      clips between real pauses
  build the episode                      |
          |                      cards -> blind check -> rank
          |                              |
          |                      PART 4  WEBSITE: top 5 across
          |                      your shows: keep / bury / reject
          |                              |
  your private feed                 your Anki deck
  in Apple Podcasts                      |
          |                              |
          +------> you understand <------+
                   more next time
```

## What you say, and what runs

| You say | Runs | Status |
|---|---|---|
| Paste a link, "prime this" (add a clip or a level if you like) | `prime-episode` skill | **Working** |
| "Delete the Lecumberri clip", "rename…", "what's in my feed?" | `manage-library` skill | **Working** |
| "Make cards from this" | the mining steps | Works by hand; **no skill yet** |
| "Prime this and make cards" | both, from one transcript | Planned |
| "I'm done grading" | Claude fixes rejects and makes the Anki file | Planned |
| "Pause Mextalki" | that show stops giving cards | Planned |

## Where things stand

| Part | Status |
|---|---|
| Link to transcript, ad removal, cost check | **Working** |
| Primed episodes, voice, private feed | **Working.** Built so far: a 30-second clip, 30 minutes of Mextalki #192, and a full Radio Ambulante episode |
| Known list from Anki | **Done.** 3,255 cards read; 2,829 different items count as known |
| Reading an episode for cards | **Works.** First: No Hay Tos, "¿Un México Cashless?", 181 new items |
| Clips, cards, blind check | **Works.** 42 cards with audio. You've graded 3 |
| Ranking | **Written down.** 42 rated |
| Website (Send, Shows, Cards, History) | Not built. Only the grading page exists |
| Anki file | Not built |
| Does any of this help you understand more? | **Not measured yet,** for priming or mining |

---

# Part 1. From a link to a transcript (shared)

An episode is transcribed once, and both tools use it (D18).

1. **Find the audio.** YouTube and Apple Podcasts links work directly. A Spotify link is matched to the same episode in Apple's directory, or else YouTube. If neither has it, it can't be made (D11).
2. **Remove inserted ads** (podcasts). If the file is longer than the feed says, a second copy is downloaded and whatever differs is an ad. An ad that is in both copies is found in the transcript (D17).
3. **You OK the cost.** Claude shows the title, length, credits and your balance. Nothing is spent before you say yes, and nothing is half-made (D12).
4. **Transcribe** with ElevenLabs Scribe: each word's time, confidence and speaker. The transcript is never edited. This is the only step that costs credits.

**Known about quality:** about 1 likely error per 300 words in the first mined episode, mostly slang and names.

**Improvements waiting:**
- Give the transcriber a short list of words to expect (show and host names, places, slang).
- Fix `shared/transcribe.py` so a paid transcript is saved before anything else runs. Today, a crash at that moment would lose it, and you'd pay again.

---

# Part 2. Priming: episodes you can follow

**What you hear:** a short English line (the prime), then the same thing in Spanish in the speaker's real voice, chunk by chunk, through the whole episode. Full rules: [pipeline.md](priming/docs/pipeline.md).

1. **Draft the cuts.** Code scores every gap between words (pause, punctuation, end of a thought, change of speaker) and drafts chunks sized for your level. The default is intermediate, 8–22 syllables.
2. **Opus fixes the cuts and writes the primes** by [primes.md](priming/prompts/primes.md) (D14):
   - Cut at sentence ends and real pauses, never inside an idiom or after "de" or "la".
   - Natural English that keeps the Spanish order of ideas.
   - Never give away what comes later, add facts or soften swearing.
   - A word that looks misheard gets a vague prime, never a guess.
   - Small replies like "Ajá, sí" stay in Spanish only.
3. **Code checks it:** the Spanish must match the transcript exactly, in order.
4. **Summary and chapters:** a short English summary without spoilers, and Spanish chapter titles.
5. **Voice:** Kokoro Fenrir, free, on your Mac (D16).
6. **Build:** English, 0.3 s, Spanish, 0.6 s, with even loudness.
7. **Publish** to your one private feed, with chapters and the full text (D9, D13). Apple Podcasts keeps your place.

**Managing episodes:** ask Claude to rename, delete or list them. It confirms the exact episode first (D15).

**When a prime or a cut sounds wrong:** tell Claude. One complaint fixes that spot. The same complaint again becomes a rule in `primes.md`.

**Still open:**
- **Is English first the right order?** The worry is that hearing English lets you stop working out the Spanish. The other option is Spanish, English, Spanish. Never tested on you (D1).
- **How literal should the English be?** (D2)
- Your check on the iPhone: does it keep your place, show chapters and pick up new episodes?

---

# Part 3. Mining: cards from the real audio

## What makes a good card

1. **One idea.** Heard alone, it makes sense as a thought. A clip can be part of a sentence, a whole one, or run across several transcript lines.
2. **One new thing,** and you know the rest.
3. **It shows the meaning,** or the card's context line fills the gap.
4. **It sounds clean:** starts and ends in real silence, with nobody talking over it.
5. **One active card per meaning.** *Banda* = people and *banda* = stripe are different things.

**Front:** the clip and its waveform.
**Back:** the line with the new part marked, the meaning, natural English, what they're talking about, a short note (vulgar, Mexican, how it differs from a card you have), the show, episode and time, and a field where you can write a note to Claude.

## The steps

Starts from the transcript in part 1. Scripts and instructions: [tools/episode](mining/tools/episode/README.md).

### Once: your known list
- Opus reads a copy of your mature, non-suspended Spanish cards and writes what each one **teaches**: root form, meaning, example. The conjugation deck is left out.
- **Known means a word in one meaning,** not the word alone.
- Other expressions in a card's sentence are "seen", which never counts as known.
- If it isn't clear what a card teaches, it's "seen".
- It grows from: cards you learn, "Too easy", and anything you mark as known. New Anki cards are read now and then, only the new ones.

### 1. Read every line
- One Opus reader per section of about 95 lines lists **every** word and expression with what it means **in that line**. A script proves no word was skipped.
- One pass. In the first episode a second pass added 1 of 180 items. Check this once more on the next episode.

### 2. Compare with what you know
- By meaning. Same word with a different meaning is new. **Unsure counts as new.**
- Words with no card that look basic go into a "probably know" group. Nothing is silently dropped.

### 3. Find the clip
- Pauses are measured in the audio, not taken from the transcript.
- Every stretch between two pauses around the new item is tried (2–24 words, 1–10 seconds) and scored: sentence-like start and end, 5–16 words, no other new item, one speaker, no broken-off words.
- Claude picks the one that makes sense alone. **No good clip: the item goes on the waiting list** for a later episode.

### 4–5. Write, then check blind
- Opus writes the card. A second Opus gets the clip without the answer and works out the meaning. Any mismatch is fixed before you see it, and so are clips that stop just before the explanation.

### 6. Rank
- Level 1 Core (every day), 2 Common (most weeks), 3 Occasional, 4 Rare. Slang and standard words share one scale. Claude judges by [ranking.md](mining/prompts/ranking.md).
- Order: level, then easier clip, then variety.
- After about 10 episodes, real counts replace the guess.

### 7. You choose, and it goes to Anki
That's the website, part 4.

---

# Part 4. The website

A private page only you can open, on your phone or Mac. It replaces the program that plan v2 wanted running on your Mac.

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
- **Library:** your primed episodes with their summaries, to look at. Renaming and deleting still happen by asking Claude (D15).
- **Progress:** words learned over time, cards per week.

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

- Everything is written in [FEEDBACK.md](mining/FEEDBACK.md). One complaint fixes one card. **The same complaint again becomes a rule** in `mining/prompts/cards.md`, which starts with your first grades.
- Nothing changes by itself. It happens when you tell Claude you're done.

## Getting cards into Anki

1. **First: a file.** One tap on the website, or Claude sends it. You open it, and Anki adds the cards with sound to the deck named in the file. Your other cards and card designs aren't touched.
2. **Later, if the file gets annoying: one command on your Mac** that sends the kept cards through AnkiConnect. It needs Anki open and the add-on installed.

---

# How the two tools help each other

| Idea | Status |
|---|---|
| **One transcript for both** | Working |
| **A primed episode gives its cards a head start:** the primes and the summary help write the English and the context line. The card still gets its own clip and its own check | Planned |
| **Primes fade as you learn:** English drops out for parts you already know | Needs your yes, since it changes how episodes sound |
| **Warm-up:** meet the most useful cards of an episode before you listen to it | Idea, later |

The clips are cut differently on purpose. In an episode, chunks play in context, so fixed edges are fine (D19). A card plays alone, so it has to start and end in real silence.

---

# Running it

**Everything Claude does runs inside Claude Code on your plan,** with Opus for reading and writing (D7, D35). No API. Only transcription costs money.

| Where | What has to happen there |
|---|---|
| **Your Mac** | transcribing (your key), the Kokoro voice, publishing to your feed, Anki |
| **Mac or cloud** | reading, comparing, writing and checking cards, cutting clips |
| **Online** | your feed and the website, both working with the Mac off |

| What | Where it's kept | Private? |
|---|---|---|
| Plan, rules, scripts | this repo, branch `main-3br4vi` | public |
| Transcripts, primes, earlier tests, your card text | branch `gold-data` | public (you said that's fine) |
| Primed episodes | `library/` on your Mac, copied to Cloudflare | yes, at an address only you have |
| Keys, and the feed's address | `secrets.env` on your Mac | yes, never in the repo |
| Known list (`known_items.csv`) | sent to you; not in the repo | yes |
| Cards, clips, your decisions | the website | yes |
| Episode audio | your Mac. Both No Hay Tos files are also in the current cloud session, and they match their transcripts | yes |
| Working files of the first mined episode (the readers' notes, clip options) | the current cloud session only; they can be remade | yes |

Three things can't be recreated, so they must be kept: **paid transcripts, your reasons for rejecting cards,** and **the exact audio that goes with a transcript.** A second download can contain different ads, and then the times no longer match.

# Not building now

| Left out | Bring it back when |
|---|---|
| **Priming** | |
| A second transcriber, or a second model grading the primes | errors keep reaching the primes you hear |
| Spanish first, or Spanish-English-Spanish | you want to test the order (D1) |
| Your own player with flags and dictation tests | Apple Podcasts isn't enough |
| **Mining** | |
| A program always running on your Mac, automatic top-ups | asking for the next batch becomes a chore |
| A database, shared sense labels | you see duplicate cards, or a new meaning gets skipped |
| A second reading pass, more accuracy tests on ingest | your rejects trace back to reading mistakes |
| "You understand 91% of this episode" | you want help choosing what to listen to |
| Cards from two speakers' exchanges | good items keep landing on the waiting list for that reason |
| OpenAI's Decisions API | words you didn't know keep getting skipped as known; then only to recheck skipped words, after a small test |

# What happens next

1. **Build the website** and tick off its list.
2. **You review.** Claude fixes the rejects, logs the reasons and makes the Anki file.
3. **Study the first 20 cards** for a week. That tells us more than any test so far.
4. **Second episode** ("Loco México Mágico"): one pass, clips chosen with what your feedback taught us.
5. **Turn mining into a skill,** so "make cards from this" and "prime this and make cards" work the way "prime this" does.
6. **Bring in Mextalki and Radio Ambulante,** so the top 5 really comes from several shows. Both already have primes. This needs their audio from your Mac.

Priming needs no new work for this. Keep using it, and say when something sounds off.

# Waiting for your decision

**Mining**
1. **How many new cards a week?** The panel suggested about 15. At 10 a day, reviews could take 20–35 minutes daily within a few months (a simulation that guessed your speed).
2. **Is vocabulary the real problem?** The panel suggested a test: 40 random clips from an episode you haven't heard, sorting each miss into "didn't know the word", "knew it but didn't hear it" or "lost the thread". If you want it, **don't listen to "Loco México Mágico" first.**
3. **Which deck?** Suggested: a subdeck of 1.2 Audio Sentence Mining. The exact full name is needed.
4. **Explanations in Spanish** when you'd understand them, or always in English?
5. **Pausing:** by show, by episode, or both? This plan assumes both.

**Priming**

6. **English first, or Spanish first?** Worth a short listening test some day.
7. **Should primed episodes change** as you learn, dropping English for parts you know?
