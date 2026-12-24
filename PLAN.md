# audioPrime: the whole plan (v4, 2026-12-24)

**Goal:** understand more of the real Spanish you listen to, above all casual Mexican Spanish. Two tools work on the same podcasts and videos:

- **Priming** makes an episode you can follow now: a short English line, then the real Spanish.
- **Mining** makes Anki cards from the real audio, so you need less help later.

Accuracy and quality come before cost. You do about 1–3 episodes a week. The mistake to fear most is **missing an idiom, expression or word you don't know**, because you'd never notice.

Version 4 was checked by four readers against every document and test, and our conversation since Dec 17 (only summaries exist for the weeks before), then again by a fifth. What they found is in [the audit](docs/reviews/2026-12-24-plan-audit/README.md). Why things are the way they are: [docs/decisions.md](docs/decisions.md). The same plan as a clickable map: *audioPrime plan map*, a private page (ask Claude for the link). The Dec 9 plan explorer is retired.

**For Claude:** re-read this page before summarising the plan or building from it. When something is built, check it here line by line. When something is dropped, say so here with the reason. When this page changes, update the map.

## The whole thing in one picture

```
                  YOU PASTE A LINK
        "prime this" / "make cards from this" / both
                         |
        PART 1  Find the audio -> remove ads ->
                you OK the cost -> transcribe
                         |
          +--------------+---------------+
          |                              |
  PART 2  PRIMING                PART 3  MINING
          |                              |
  cut into natural chunks        Opus lists every word and
          |                      expression, with its meaning
  Opus fixes the cuts and                |
  writes each English line       compare with what you know
          |                              |
  free local voice               rank what's new
          |                              |
  build the episode              best clip -> card -> blind check
          |                              |
          |                      PART 4  WEBSITE: top 5 across
          |                      your shows: keep / bury / reject
          |                              |
  your private feed                 your Anki deck
  in Apple Podcasts                      |
          |                              |
          +------> PART 5  do you <------+
                   understand more?
```

## What you say, and what runs

| You say | Runs | Status |
|---|---|---|
| Paste a link, "prime this" (add a clip or a level if you like) | `prime-episode` skill | **Working** |
| "Delete the Lecumberri clip", "rename…", "what's in my feed?" | `manage-library` skill | **Working** |
| "Transcribe this for mining, don't prime it" | the shared step only | Works by hand (both No Hay Tos episodes) |
| "Make cards from this" | the mining steps | Works by hand; no skill yet |
| "Prime this and make cards" | both, from one transcript | Planned |
| "Make a card for X", or "from the part about the stamp, around 12:30" | Claude finds the line and makes the card | Planned |
| "I'm done grading" | Claude fixes rejects and makes the Anki file | Planned |
| "Show me my buried ones", "pause Mextalki" | the website, or Claude | Planned |
| "Update my known list" | Claude reads a fresh copy of your Anki | Planned; on your Mac |
| "Continue" | picks up after a usage limit; finished parts are kept | Works |

Clear speech by one or two people works best. Many voices at once works worst.

## Where things stand

| Part | Status |
|---|---|
| Link to transcript, ad removal | **Working** |
| Cost check | **Half working.** It shows minutes, not credits (see part 1) |
| Primed episodes, voice, private feed | **Working.** Built: a 30-second clip, 30 minutes of Mextalki #192, a full Radio Ambulante episode. Your reactions to the two long ones were never written down |
| Known list from Anki | **Made, checked by Claude only.** 3,255 cards read; 2,829 different items count as known |
| Reading an episode for cards | **Works by hand.** First: No Hay Tos, "¿Un México Cashless?", 181 new items |
| Clips, cards, blind check | **Works by hand.** 42 cards. You've graded 3 |
| Ranking | **Written down.** The 42 are rated; the other 139 aren't |
| Website | **First version is up** (Dec 24): Send, Shows, Cards, History. The word list and the grading page are retired |
| Anki file | **The website makes it.** The file is sound, but nobody has opened one in Anki yet |
| Does it help you understand more? | **Not measured,** for either tool |

---

# Part 1. From a link to a transcript (shared)

1. **Find the audio.** YouTube and Apple Podcasts links work directly. A Spotify link is matched to the same episode in Apple's directory, or else YouTube; Claude tells you which one it matched so you can stop a wrong one. Links to a whole show don't work (D11).
2. **Remove inserted ads** (podcasts). If the file is more than 5 seconds longer than the feed says, a second copy is downloaded, and whatever differs is an ad. An ad in both copies is found in the transcript. On the first Radio Ambulante episode this removed 9:01 of 9:02 (D17).
   - Stays in: ads the host reads aloud, and sponsor spots in YouTube videos.
   - If the ads can't be found, nothing is cut and you decide whether to go on.
3. **You OK the cost,** in one question that also covers the ads. Nothing is spent before you say yes, and nothing is half-made (D12).
4. **Transcribe** with ElevenLabs Scribe: each word's time, confidence and speaker. The transcript is never edited. This is the only step that costs credits. Both tools use the same transcript (D18), but **a clip and the full episode are paid for separately,** so if you may want all of it, do all of it.

**Known about quality:** at least 1 error per 300 words in the first mined episode, mostly slang and names. That counts only mistakes that stood out (18). The transcriber's own confidence flagged only 2 or 3 of them, so errors are found by reading and by your ears.

**Known problems**
- **The cost check can't count credits.** The price per minute was never filled in, so it shows minutes, never lowers your balance and can't say "not enough". Fix: compare your ElevenLabs balance before and after one transcription.
- **You could pay twice.** A crash right after transcribing loses the transcript. Small fix, waiting for your yes.
- The credit record can be damaged if two things write to it at once.

**Improvements waiting**
- Give the transcriber a short list of words to expect (show and host names, places, slang), from the next new transcription on.
- Compare one episode with the show's own transcript. It would be the first check that isn't Claude checking Claude. Radio Ambulante links a free one; No Hay Tos sells theirs to supporters.

---

# Part 2. Priming: episodes you can follow

**What you hear:** a short English line (the prime), then the same thing in Spanish in the speaker's real voice, chunk by chunk. A primed episode runs about 1.7–1.9 times as long as the original. Full rules: [pipeline.md](priming/docs/pipeline.md).

1. **Draft the cuts.** Code scores every gap between words (pause, punctuation, end of a thought, change of speaker) and drafts chunks sized for your level: beginner 6–14 syllables, intermediate 8–22 (the default), advanced 10–32. The size is a target, not a hard limit. A level changes nothing else today.
2. **Opus fixes the cuts and writes the primes** by [primes.md](priming/prompts/primes.md) (D14). It recuts roughly a quarter to a third of the draft.
   - Cut at sentence ends and real pauses, never inside an idiom or after "de" or "la".
   - Natural English that keeps the Spanish order of ideas. If these clash: accuracy first, then natural English, then Spanish order.
   - Idioms by meaning, in the same place (*la neta* → honestly). Fillers and stutters are dropped. Slang, hints and references are never explained.
   - Never give away what comes later, add facts or soften swearing. *Tú* and *usted* stay visible in how polite the English is.
   - Sarcasm that a flat voice would lose gets a short cue like [sarcastic].
   - A word that looks misheard gets a vague prime, never a guess.
   - Short replies stay in Spanish only ("Ajá, sí").
3. **Code checks it.** Refused: changed Spanish, a missing line, one far too long, one that looks like Spanish. Pointed out: oversized chunks, two sentences together, numbers that don't match. **Not checked by anything:** whether a prime gives something away or gets the meaning wrong.
4. **Summary and chapters:** a short English summary without spoilers, and Spanish chapter titles.
5. **Voice:** Kokoro Fenrir, free, on your Mac (D16). You can still ask for the paid ElevenLabs voice (about 400 credits per minute of Spanish).
6. **Build:** English, 0.3 s, Spanish, 0.6 s, with even loudness. Music and long silences between chunks are left out.
7. **Publish** to your one private feed (D9, D13), with chapters, the video's picture as cover and the source's own title. Each episode has a private page with the full Spanish and English text; tap the link in the episode notes. The feed has no password, only an address nobody can guess, because podcast apps handle passwords badly.

**Managing episodes:** ask Claude to rename, delete or list them; it confirms the exact one first (D15). The same link at the same level replaces the old version. A clip is its own episode. Your own titles stay. A deleted episode can be remade for free.

**When a line or a cut sounds wrong:** say roughly where. Only that line is redone, and the new version replaces the old one. Every complaint goes in [FEEDBACK.md](mining/FEEDBACK.md), for both tools. The same one again becomes a rule in `primes.md`.

**Known problems**
- **Each writer sees only its own part of the episode.** In Mextalki #192 a host explains that *cagado* means very annoyed, and later parts still say "shitting bricks" and "I'm shitting myself". Fix: one reader first makes a sheet for the whole episode (speakers, story, running jokes, words the hosts explain).
- **Some replies that mean something get no English,** like "muy molesto", which was the explanation. Fix: only empty replies (*ajá*, *sí*) stay Spanish.
- **Doubtful words are almost never marked** (3 in 10,202), so it depends on the writer noticing. Fix: mark words the transcriber was less than about 60% sure of (about 56 in those two episodes).
- **A second level of the same episode would overwrite the first.**
- **Running the hand-out step twice deletes finished answers.** Costs time, not credits.

**Built on paper in November, never made, never dropped:** the listening test (part 5), a hint in place of the full line, a second listen with less English, checks of the finished audio, a check for giving things away, one voice per speaker. They're in the tables below so they don't get lost again.

---

# Part 3. Mining: cards from the real audio

**What guards against missing something you don't know:** every word must be accounted for, unsure counts as new, a familiar word with an unusual meaning counts as new, a similar form counts as its own item, and the website shows you everything that was skipped and lets you add what you heard. **What doesn't:** anything Opus always misses. Both reading passes, the blind check and our answer key were all Opus, and we don't know how often it misses. Your ears are the only check that isn't Claude.

## What makes a good card

1. **One idea.** With its context line, it makes sense as a thought. A clip can be part of a sentence, a whole one, or run across several lines.
2. **i+1: one new thing, always** (D45). This counts single words **and** multi-word expressions. Everything else in the clip has to be on one of your cards, in that meaning. Otherwise the clip is cut shorter, another line is used, the other word's own card comes first, or this card goes **on hold**. Basic words without a card (*medicina*, *flor*) are shown on the card as assumptions; one tap says you don't know it.
3. **It shows the meaning,** or the context line fills the gap.
4. **It sounds clean:** starts and ends in real silence. One speaker is preferred.
5. **One active card per meaning.** *Banda* = people and *banda* = stripe are different things.

**Front:** the clip and its waveform, with the new word's place marked.
**Back:** the line with the new part marked, the meaning, natural English, what they're talking about, a short note (vulgar, Mexican, means something else elsewhere, "you have: y cachito"), and the show, episode and time. The rules: [cards.md](mining/prompts/cards.md).

## The steps

Starts from the transcript in part 1. Scripts and instructions: [tools/episode](mining/tools/episode/README.md).

### Once: your known list
- Opus reads a copy of your Anki cards that have reached 21 days, leaving out suspended ones and the conjugation deck. So far that means three decks: 1 Sentence Mining, 1.31 Spanish Vocab and 1.2 Audio Sentence Mining (3,255 cards). About 435 learned cards in other decks weren't read, so words that are only there will come up as new. It writes what each card **teaches**: root form, meaning, example. The rules: [known/RULES.md](mining/tools/known/RULES.md).
- **Known means a word in one meaning,** not the word alone. Other expressions in a card's sentence are "seen", which never counts as known.
- **Known on a card isn't the same as caught by ear.** Half of these cards were last reviewed over a year ago, and many were learned by reading. Bury and Too hard show where that matters.
- 292 cards were unclear. 206 of them count as known, 86 don't. If a word ever seems wrongly skipped, start there.
- **It grows from** "Too easy", anything you mark as known, and a fresh copy of your Anki now and then. **It shrinks** when you say you've forgotten something.
- A card you were sent isn't offered again, even before it counts as learned.

### 1. Read every line
- One Opus reader per section of about 95 lines lists **every** word and expression with what it means **in that line**. A script proves no word was skipped, apart from about 140 small ones like *ya*, *que* and *se*.
- **Misheard?** The reader says what was probably said. That item only becomes a card if you confirm it by ear.
- If the episode wasn't primed, Claude writes a short summary first, for the cards' context lines.
- Leave out intros, sponsors and songs. A moment replayed at the start counts once.
- One pass. In the first episode a second pass added 1 of 180 items, and you already had that one. **Second episode: read twice, one last time,** then one pass for good if it adds nothing.
- Before Mextalki: also mark where the hosts *explain* a word.

### 2. Compare with what you know
- For every word you have a card for, Claude reads your card's meaning next to the line. If it isn't clearly the same, it counts as new.
- **A near match is its own item.** *Y cacho* and *y cachito* are separate, and so are *aprovecharse* and *aprovecharse de*. Being close to a card you have never hides anything; the new card just says "you have: *y cachito*" (your decision, D44).
- Also compare with every earlier item: already a card, skip; buried, waiting or too hard, offer it if this clip is better; boring, one level lower.
- A word that looks English but means something else goes on the new list.
- **Two lists on the website:** *skipped as known* (260 in the first episode, each with your card's meaning next to the line) and *probably know* (606 words with no card that look basic). Tap one and it joins your list.
- **Never tested:** before the second episode, about 30 tricky pairs (two meanings of *pedo*, *mano*, *parar*); none may be merged.

### 3. Rank everything new
- Level 1 Core (every day), 2 Common (most weeks), 3 Occasional, 4 Rare. Slang and standard words share one scale. Claude judges by [ranking.md](mining/prompts/ranking.md), and you can overrule any level.
- Up one level: two different shows use it, or you say you missed it while listening. Down one: Boring.
- Order: level, expressions before single words, easier clip (one speaker, 6 seconds or less, nothing else new, no broken words), then variety (no more than two vulgar cards in a row, no three on one topic).
- After about 10 episodes, real counts replace the guess.
- Levels come first. The clip finder then runs on every new item, and its result settles the order inside each level.
- **Cards are written for the best ones first,** about 20 an episode (suggested). The rest keep their level and wait; ask for more any time. *The first episode was done the other way round: 42 picked by hand, then ranked.*

### 4. Find the clip
- Pauses are measured in the audio before anything is picked. In tests this doubled the usable clips (8 to 16, and 11 to 22, out of 40). The price: some good idioms have no clean clip.
- Every stretch between two pauses around the new item is tried (2–24 words, 0.9–10 seconds) and scored: sentence-like start and end, 5–16 words, no other new word or expression (a hard rule, checked for every word in the clip), one speaker, no broken-off words, no laughter. Claude may go a little longer when the explanation comes right after.
- Claude picks the one that makes sense alone. **No good clip: the item goes on the waiting list,** with the reason. Eight are waiting from the first episode.
- **Limits:** code can't hear people talking over each other, and 5 of the 42 clips have two speakers. It finds few pauses under music, and Radio Ambulante has music under 41% of its speech. It doesn't measure speed yet; it should, so that Bury can lead to slower clips.
- Clean clips are easier than real speech. If you follow the cards but not the episodes, let faster ones in.

### 5–6. Write, then check blind
- Opus writes the card. For slang it isn't sure of, it looks the meaning up, or says it isn't sure.
- A second Opus gets the clip without the answer and works out the meaning ([how](mining/tools/episode/blind_check.md)). Every note gets fixed or answered.
- First episode: all 42 meanings matched. Alone, 5 clips fully show the meaning, 29 partly, 8 not at all. Seven notes were left open at first. One clip was recut (*clavarse*). For the others there is no real pause where the checker wanted the cut, so the card explains what's missing.

### 7. You choose, and it goes to Anki
That's the website, part 4.

---

# Part 4. The website

**The first version is up since Dec 24.** It's a private page only you can open, on your phone or Mac; ask Claude for the link. It replaces the program that plan v2 wanted running on your Mac. You give feedback by using it. The code is in [mining/site](mining/site), without your cards or audio.

### Send (the home page)
- **The top 5 cards across all your shows,** best first. You can change 5 to another number.
- **Where they come from:** each show and how many of the 5 it gave. Tap a show to see its own ranked list. Until more shows are mined, all of them come from No Hay Tos.
- **Each card in full:** play the clip, **hear about 10 seconds before and after**, the line, meaning, English, context, note, level.
- **Why is this ranked here?** The level and the reason.
- **Decide on each card:** Keep, Bury, or reject with a reason: bad cut, makes no sense alone, wrong meaning, transcription error, too easy, too hard, boring. A note is optional. "Too hard" lets you tap the words or whole phrases you didn't know, and they join your list. Cards you skip stay in the list.
- **What do you hear?** A garbled line asks this first, with the likely versions as buttons.
- **Listen first:** hides the text until you ask for it.
- **At least as fast as the grading page:** the next clip plays by itself, one tap decides, Skip, Back, a key for each of the nine choices and space to replay, starts where you left off, says whether it saved, and lets you copy your grades if saving fails.
- **Send:** saves your decisions as a batch, and the next 5 appear, re-ranked. The same meaning never shows up twice, even from two shows.
- **Get Anki file:** one file with every kept card since your last file, so eight Sends don't mean eight files. A card counts as sent once it's in a file; the page can't see whether you opened it.
- **A counter** of new cards this week. It never stops you.

### Shows
- Each show and its episodes: new items, cards ready, sent, buried, not made yet, no clean clip.
- The show's own ranked list.
- **Skipped because you know it,** each with your card's meaning next to the line.
- **Pause** a show or an episode. Its cards already in Anki stay.

### Cards
- Every card and what happened to it: waiting, sent, buried, rejected and why, known.
- **On hold:** cards whose clip has a second new thing, and what it is.
- Lists: **probably know**, **waiting for a better clip** (and why), **buried**. Bring anything back.
- Search, play, change your mind. If the card is already in Anki, the page tells you what to do there.

### History
- Every batch: when, which cards, which shows, what you rejected and why. The share of rejected cards shows whether changes help.
- Words you added that Claude had missed, per episode. **This is the only count of what Claude misses.**
- Any earlier Anki file, to download again.

### On every page
- A box for feedback, for a word you heard that isn't there, and for "I missed this one while listening".

### When something is empty
- No cards left: "You've seen every card. N more words from this episode have no card yet. Ask Claude for more."
- Fewer than 5: show what there is. A show not mined yet: say so. Everything paused: list them with a button to resume. A clip won't load: say so and let you skip.

### Later, in this order
- **Library:** your primed episodes with links to their text pages. Claude updates it when it publishes. Renaming and deleting still happen by asking Claude (D15).
- **Progress:** how many Core and Common words you've learned, cards per week.

### What it records
Your decisions and notes, how often you replay a clip, how long you take, and whether you needed the text. Many replays means the audio is hard, even if you keep the card. Each card also keeps its exact times, level and reason, so a bad one can be traced. Not recorded yet: which version of the card rules made it.

### What it can't do
- Reach Anki on your Mac, see whether Anki is open, or read your reviews.
- Make new cards. That happens when you ask Claude here.

### Done when
Ticked means tested on Dec 24, on a computer and at phone size, with a stand-in for the saved data.
- [x] Send shows the top 5 across shows, with a count per show; 5 can be changed
- [x] Tapping a show gives its own ranked list
- [x] Every card plays, and plays its context
- [x] Waveform on each card, with the new word's place marked
- [x] Level and reason shown for each card
- [x] Keep, Bury, Skip, Back and all seven reject reasons work, with notes
- [x] "Too hard" can add the words you didn't know
- [x] Garbled lines ask what you hear
- [x] Listen first works, the next clip plays by itself, and the keys work
- [x] The next 5 appear after Send, re-ranked, with no repeated meaning
- [x] The weekly counter counts
- [x] Shows and episodes can be paused
- [x] Skipped, probably know, waiting and buried lists are there, and anything can be brought back
- [x] Cards can be searched, and a decision can be changed
- [x] History lists every batch and the misses per episode
- [x] The feedback box works on every page
- [x] Every "empty" case above says something useful
- [ ] The Anki file opens in Anki, in the right deck, with sound; opening it twice makes no doubles
- [x] Carried over: your 3 grades and *aguantar vara* as known
- [x] The notes still open on 7 cards are fixed, or explained on the card
- [x] Replays, time taken and whether you needed the text are recorded
- [x] Shows lists the counts: new, waiting, sent, buried, no card yet, no clean clip, skipped
- [x] History shows the share of rejected cards, and an earlier Anki file can be made again
- [x] On every page you can add a word you heard, or say you missed one while listening
- [x] You can copy your decisions if saving fails
- [x] A card that's already in a file says what to do in Anki
- [x] Only you can open it
- [ ] Each card records which card rules made it
- [x] It says when something wasn't saved
- [x] It works on a phone

## What your feedback changes

| You choose | The card | The word | What Claude changes |
|---|---|---|---|
| **Keep** | goes to Anki | one active card | |
| **Bury** | waits | not known; returns with a clearer clip, or when you ask | picks slower clips if you bury many |
| **Bad cut** | recut or replaced | stays | how clips are cut |
| **Makes no sense alone** | longer clip or better context line | stays | which clips get picked |
| **Wrong meaning** | fixed | stays | the card rules; similar cards are rechecked |
| **Transcription error** | fixed or dropped | stays | the word list given to the transcriber |
| **Too easy** | dropped | known | the known list |
| **Too hard** | dropped | back in the list, lower; needs a simpler clip, or for you to learn the other word in it | how much new a clip may hold |
| **Boring** | dropped | back in the list, one level lower | which clips and words get picked |
| **"I missed this while listening"** | | up one level | |
| **You add a word** | Claude finds it and makes a card | new | logged as a miss |

- Everything is written in [FEEDBACK.md](mining/FEEDBACK.md). One complaint fixes one card. **The same complaint again becomes a rule** in `cards.md`.
- **Before a new rule is used, Claude tries it on the cards you kept,** to see that it wouldn't have spoiled them. After two more batches it checks whether the complaint stopped.
- Nothing changes by itself. It happens when you tell Claude you're done.

## Getting cards into Anki

1. **First: a file.** One tap on the website, or ask Claude for it in the chat. You open it, and Anki adds the cards with sound, best first, to the deck named in the file. A web page may only save it with the ending .zip, so in Anki choose File, Import. Claude's version ends in .apkg and opens with a double-click. Your other cards and card designs aren't touched.
   - Suggested: a subdeck "Podcast cards" inside 1.2 Audio Sentence Mining. You still study it with 1.2, it can have its own daily limit, and deleting it undoes everything. If the name is wrong, Anki quietly makes a new deck. You can change the name in the website's settings.
   - A fixed card should update the old one, not make a second. To be tested first.
2. **Later, if the file gets annoying: one command on your Mac** that sends the kept cards through AnkiConnect. It needs Anki open and the add-on installed.

**When a card turns out bad while you study:** change it on the website's Cards page, or tell Claude "card X, bad cut". Later, when Claude reads your Anki on the Mac, it also looks at cards you suspend or keep failing. A card you fail 8 times gets a new clip from another moment.

---

# Part 5. Is it working?

Not measured yet. This was in both older plans and had quietly disappeared. None of it is decided; see [the list](#waiting-for-your-decision).

| Test | What it tells you | When |
|---|---|---|
| **A listening check:** about 10 minutes of clips picked at random, fast and messy ones included, from an episode you haven't heard | a starting point to compare with later | **before you study the first cards; it can't be done afterwards** |
| The same kind of check with **new** clips, from an episode you haven't heard or had cards from | whether you understand more | after 4–6 weeks |
| **What stops you?** 40 clips, each miss sorted into "didn't know the word", "knew it but didn't hear it", "lost the thread" | whether cards are the right fix. If unknown words cause under a third of the misses, dictation and relistening would help more | together with the first check |
| **Hold a few good words back** and compare them later with the ones you studied | whether the cards did it | from the first batch |
| **Type what you hear,** 10 short lines a week without English | whether primed episodes help | any time |
| **English first or Spanish first:** two passages each way, then new Spanish without English, then the same passages the next day | which order teaches more. Which one you like better only breaks ties | any time |

**After the first 20 cards:** at least 8 in 10 clips should sound clean. Count the bad ones by cause; the biggest cause gets fixed first.

---

# How the two tools help each other

| Idea | Status |
|---|---|
| **One transcript for both** | Working |
| **A primed episode gives its cards a head start:** the primes and the summary help write the English and the context line | Planned |
| **Prime "¿Un México Cashless?"** for free, since it's already transcribed | Any time you ask |
| **Primes fade as you learn:** English drops out where you know everything in a chunk. Per show, in small steps, and it goes back if you follow less. English-first and Spanish-first are never mixed from one chunk to the next, unless you choose it for punchlines (question 21) | Needs your yes |
| **A hint in place of the full line,** leaving out the new word | Idea, needs your yes |
| **Second listen:** the same episode with less English | Idea; free |
| **Warm-up:** meet an episode's 5 most useful clips before you listen | Idea, later |
| **Other moments:** the card also plays 2–3 other times the expression was said | Idea, once several shows are in |
| **Learn next:** what you hear most and don't know yet | Idea, after several episodes |

The clips are cut differently on purpose. In an episode, chunks play in context, so fixed edges are fine (D19). A card plays alone, so it has to start and end in real silence.

---

# Running it

**Everything Claude does runs inside Claude Code on your plan,** with Opus for reading and writing (D7, D35). No API. Only transcription costs money. On your Mac, don't set an `ANTHROPIC_API_KEY`, or scripts may bill it in place of your plan.

| Where | What has to happen there |
|---|---|
| **Your Mac** | transcribing (your key), the Kokoro voice, publishing to your feed, Anki. New Mac: see [priming/README.md](priming/README.md#setup) |
| **Mac or cloud** | reading, comparing, writing and checking cards, cutting clips |
| **Online** | your feed and the website, both working with the Mac off |

**If something fails,** only that step is redone, and nothing half-made is published. After a usage limit, say "continue"; finished parts are kept.

| What | Where it's kept | Private? |
|---|---|---|
| Plan, rules, scripts | this repo, branch `main-3br4vi` | public |
| Transcripts, primes, earlier tests, your card text | branch `gold-data` | public (D41) |
| Primed episodes | `library/` on your Mac, copied to Cloudflare | yes, at an address only you have |
| Keys, and the feed's address | `secrets.env` on your Mac | yes, never in the repo |
| Known list | `known_items.csv`, sent to you. Suggested home: the website's private storage; you decide (question 9) | yes |
| Cards, clips, your decisions | the website; Claude also saves a copy each time you're done | yes |
| The two short hand-made examples, with audio | `priming/examples/` in this repo | public |
| Episode audio | your Mac. Both No Hay Tos files are also in the current cloud session | yes |
| Working files of the first mined episode | the current cloud session only; they can be remade | yes |

**Four things can't be recreated:** paid transcripts, your reasons for rejecting cards, the exact audio that goes with a transcript (a second download can have different ads, and the times no longer match), and a listening check from before the first cards. **No second copy yet:** the episode audio on your Mac, `secrets.env`, and any new transcript until it's pushed. After each new episode, Claude pushes its transcript and primes to `gold-data`. Lose `secrets.env` and the feed starts again at a new address.

## How Claude works with you

- Explain the design first. Write code after you say go.
- Never enter or write keys. Never install software without asking.
- Your Anki collection is read from copies and never written to.
- Commit when asked. Never commit `secrets.env`, `.agents/`, the workshop audio or your known list.
- Every card complaint goes in the log and leads to a change.
- Reviewers' suggestions are listed for you first. They enter the plan after you choose.
- Short answers, plain words, real examples from your episodes, and a picture when there's a flow.

---

# Not building now

Only the rows with a D-number, the OpenAI row and the always-running program were your decisions. The rest are Claude's suggestions about what can wait. If you want one sooner, say so.

| Left out | Bring it back when |
|---|---|
| **Priming** | |
| A second transcriber, or a second model grading the primes | errors keep reaching what you hear |
| Your own player with flags | Apple Podcasts isn't enough |
| Automatic checks of the finished audio (cut-off lines, clicks) | you hear one |
| Finding ads the host reads aloud, a list of known ads, a third download | those ads bother you |
| A check that the English doesn't give away something said later | you hear it happen. Until then only the writer's rule prevents it |
| A longer pause or slower voice for beginners | you use another level |
| **Mining** | |
| A program always running on your Mac, automatic top-ups | asking for the next batch becomes a chore |
| A database, shared sense labels | you see duplicate cards, or a new meaning gets skipped |
| A second reading pass after episode 2, more tests on reading | you add words that Claude missed |
| A fresh answer key. The old one (300 lines, labelled by Opus) only shows if things get worse | the same |
| OpenAI's Decisions API | you find wrong skips in the skipped list; then only to recheck those words, after a test on 30 pairs. Catch: the word and its short meaning would go to OpenAI |
| A second transcriber, compared where the two disagree | errors keep reaching your cards |
| Choosing cards by ear: hear 30 clips, and only "missed just this" becomes a card | after the first 20 cards, or if many turn out too easy |
| A second clip for a word you've learned, from another speaker | you know the card but miss the word in a new episode |
| "You understand 91% of this episode" | you want help choosing what to listen to |
| Cards from two speakers' exchanges | good items keep landing on the waiting list for that reason |
| Avoiding clips with hard verb forms, and grammar cards | Too hard keeps being about grammar |
| Making sure no show fills every batch | one does |
| A short list of words Claude has missed before, shown to every reader | you've added a few |
| Region tags on every word | the card note isn't enough |
| **Dropped** | |
| Ready-made card apps (Anki Miner, subs2cia) | you turned this down (D42) |
| Fill-in-the-blank cards | dropped to keep it simple (D27) |
| Gluing pieces of a sentence together by cutting out the other speaker | it makes speech nobody said |
| Guessing what you know from an official level | it hides words, and slang isn't on those lists (D34) |

---

# What happens next

1. ~~Build the website.~~ **Done:** the first version is up. **You use it and say what's off.** The reviewers' warning, for balance: nothing more gets added until 20 cards are in Anki.
2. **The listening check,** if you want one. Before step 4.
3. **You review on the website.** Say when you're done; Claude fixes the rejects and logs the reasons.
4. **Study the first 20 cards** for a week.
5. **Second episode** ("Loco México Mágico"): the 30 tricky pairs first, and two fixes to the reading rules (one clear definition of a word's ordinary meaning, and one spelling per word: *a huevo*, *güey*, *pues*). Then two reading passes one last time. If you want this episode for the listening check, that comes first.
6. **Turn mining into a skill,** so "make cards from this" and "prime this and make cards" work the way "prime this" does. You asked for this on Dec 24.
7. **More shows,** so the top 5 really comes from several. Needs their audio from your Mac. Radio Ambulante also needs a pause finder that copes with music.

---

# Waiting for your decision

**Only you can do these**
- Download `known_items.csv` and `unsure_cards.csv` if you haven't; the cloud copies disappear.
- Five of your own cards look wrong: *mamalona* (usually awesome), *mora* (blackberry), *plebes* (kids, guys), *pendiente* (suitor is *pretendiente*), *de mala suerte* (sketchy is *de mala muerte*).
- On your iPhone: does the feed keep your place, show chapters and pick up new episodes?
- Keep a copy of `secrets.env` in a password manager.
- Delete the old OpenAI key on OpenAI's website if you haven't yet. Nothing uses it any more.

**Before the first cards go to Anki**
1. **Do you want the listening check first?** About 10 minutes, and it can't be done later. If yes, don't listen to "Loco México Mágico" before it.
2. **How many new cards a week, and how many per episode?** Suggested: about 15 a week, and about 20 written per episode so you have some to reject. 15 a week is roughly 30–50 minutes of reviews a week. At 10 a day it could be 20–35 minutes every day within months. (A simulation that guessed your speed.)
3. **The deck's exact name.** Is 1.2 Audio Sentence Mining inside another deck?
4. ~~OK to install a package for the Anki file?~~ Not needed: the website makes it by itself. **Does the first file open in your Anki?**

**Before the second episode**

5. **The skill:** before the second episode, or after it?
6. **Clips where the host explains the word:** good cards, or only the word in use? Mextalki is full of them.
7. **Which shows should feed your cards?** Radio Ambulante is narrated and mostly not Mexican. You once asked for more Mextalki.
8. **Only episodes you've already heard,** or also as a warm-up?
9. **How do audio and transcripts reach Claude?** Make cards on your Mac, where everything already is, or upload them each time? A third way is transcribing in the cloud with your Mac off; tried on Dec 23, but the secure form for your key wasn't available. **And may your full known list be kept in the website's private storage,** so new episodes can be compared without you sending it each time?
10. **Buy one No Hay Tos transcript,** to measure how often the transcription and meanings are wrong? Or have a Mexican tutor or friend look over the first 40 cards? Both are checks that aren't Claude.

**Any time**

11. **Fix the small bugs:** paying twice, credits not counted, levels overwriting each other, finished work deleted? **And the three things that make English lines wrong:** one sheet per episode, English for replies that mean something, more doubtful words marked. Before your next primed episode?
12. **Where does a second copy of your audio go?**
13. **Should these working rules go in a `CLAUDE.md`,** so every new session reads them by itself?
14. **Explanations** in English only, or both languages with Spanish first once you know the words?
15. **Pausing** by show, by episode, or both? The plan assumes both.
16. **Are you still reviewing your old cards?** If not, should words you haven't seen for a year still count as known?
17. **Why did you stop using your older card app?** The same thing could end this one.
18. **Should buried cards also come back by themselves,** after about two months? (The older plan had 30 days.)
19. **Should your other Anki decks count too?** About 435 learned cards weren't read.

**Priming**

20. **What did the two long episodes sound like to you?**
21. **English first or Spanish first?** And should jokes and twists play Spanish first? A review warned that switching for one line makes it unclear which Spanish the English belongs to. Listen to the two versions of *La araña* and judge.
22. **How close should the English stay to the Spanish (D2)?** For *¿Qué me importa? Si total, yo solo soy una flor en el jardín*: close, "What do I care? I'm just a flower in the garden anyway", or looser, "Eh, whatever. I'm only a flower"?
23. **Slang:** match its tone only, or explain it? **Hints** ("he wants money" for a bribe): keep them as hints? **Repetition:** keep it?
24. **One English voice for everyone, or one per speaker?** The voice is free, so trying costs nothing.
25. **Should episodes change** as you learn, dropping English for parts you know?
