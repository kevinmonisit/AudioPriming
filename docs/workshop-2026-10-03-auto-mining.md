# Auto-mining notes: Weekly Workshop, 2026-10-03 ("Matt vs Japan's Immersion")

Transcribed locally with Whisper large-v3-turbo (mlx). Full timestamped transcript:
`work/workshop-2026-10-03/transcript.txt` (gitignored). The auto-mining part is
roughly **0:01–0:40**. The rest of the 2h37m covers pitch accent and spectrograms,
personal agents, the app, and general chat. Timestamps below are h:mm.

Matt built this for Chinese, as a rough personal version of the all-in-one app he's
building. He uses it himself to find where the friction is. He calls it his own take
on Ray's mining skill.

## 1. Architecture: the database lives outside Anki (0:03–0:06)

- Every piece of content is parsed **once** by his AI-based Chinese parser (about
  98–99% accurate). The sentences and the words in each sentence go into a
  **local SQLite database**, not into Anki.
- This is his critique of AnkiMorphs: it re-parses every sentence on each recalc,
  which wastes compute, especially when the parser is an AI model.
- He imported his old Chinese Anki deck to get his known words (about 3,000). From
  that he gets Migaku-style stats: how much of a piece of content he understands,
  and how many i+1 sentences it has.
- **Audio is only cut when a card is actually made.** The old Subs2SRS + AnkiMorphs
  route had real costs: pre-cutting every line of a show, Anki bloated to hundreds
  of thousands of cards, juggling which media folder syncs, and storing context in a
  separate DB. A SQLite database plus on-demand audio "just solves" all of that
  (0:25).

## 2. The agent harness idea (0:06–0:14)

- A frontier model with a terminal can "pretty much do anything." You *could* just
  say "go through this subtitle file and make Anki cards."
- The problem: done from scratch each time it burns **tokens**, it's **inconsistent**
  ("if it does it 10 times, one of them is going to be messed up"), and it's more
  work for the model.
- **A harness is just a CLI program the agent calls.** The fiddly, exact steps sit
  in deterministic Python, and the agent only makes the judgment calls. The process
  is the same every time and costs few tokens.
- The commands he described (he can run them by hand too):
  - **Unknown-words list:** the most frequent words in *his own processed content*
    that he doesn't know. The content is the frequency list. The agent picks a word
    to teach from here.
  - `zh i1`: lists i+1 sentences.
  - `zh find <word>`: lists the i+1 sentences that teach that word.
  - **Context display:** each candidate shows the line **before, the line itself,
    and the line after**, with **every word numbered**.
  - **Mine by word range:** the agent says "mine words 2 to 15." It can mix lines,
    for example the end of one line plus the start of the next, or trim a subtitle
    line that is too long. The best sentence often isn't one subtitle line.
  - **Episode summary + nearby sentences** for a sentence ID. Every episode gets a
    summary from a cheap model at processing time.
  - **Dictionary lookup:** pulls a real (human-made) monolingual Chinese dictionary
    entry so the definition is grounded rather than made up.

## 3. Better audio cuts (0:10–0:13, 0:24)

This was the part he was most excited about. Bad cuts were the thing he knew would
make him want to re-cut cards by hand.

1. **Rough cut** comes from the subtitle timings (where old tools stop, with
   padding that's too long or too short).
2. **Forced alignment:** a model that takes text plus audio and returns the exact
   millisecond timing of each word. Since the agent chose exact words, the script
   knows the precise start and end.
3. **Grow to silence:** Python + ffmpeg extend the clip outward on both ends until
   the audio actually goes silent, and cut there.
4. **Reject awkward cuts:** if there's no clean silence (he mentioned **at least
   about 50 ms** after the cut), or the speaker runs straight into the next
   sentence, the script **rejects the sentence** and the agent picks another.
   This means you never hear the first syllable of the next line or a clipped word.
5. Result: "it sounds like I manually cut the audio at the perfect place while
   looking at the waveform."

The agent never touches ffmpeg. It only names a word range, and the deterministic
script does the rest.

## 4. What goes on the card (0:14–0:18)

- **Front: audio only**, plus a **waveform drawing**. When the card is made, a script
  uses ffmpeg to pull the peak levels into a series of numbers stored in the
  field, and the note type redraws the waveform from those numbers. (He noted this
  would be an easy standalone Anki add-on.)
- **Definition of the target word**, written using the episode summary, the nearby
  lines, and the real dictionary entry, in **two versions: Chinese (monolingual)
  and Japanese** (his strong L2).
  - The Chinese version shows by default **only if he knows every word in it**,
    otherwise the Japanese one. A hotkey flips between them.
  - A **sync** command switches definitions to Chinese as they become
    comprehensible.
- **Scene explanation:** what was happening in the scene, so a sentence from a show
  he hasn't seen yet (or forgot) still makes sense.

## 5. Talking to the agent through Anki tags (0:20)

- `redo`: keep the card/word, but find a new sentence.
- `park`: too hard or not now. The card is deleted and the word held for **30 days**,
  then retried.
- `new`/known: "I already knew it." The card is deleted and the word marked known in
  the DB.
- (In the real app these become buttons.) Ray's variant: an **"AI instructions"**
  field on the note type for free-form feedback. Matt: "maybe I should have just
  done that."

## 6. Fully automatic mining loop (0:21–0:23, 0:38–0:40)

- YouTube videos are auto-downloaded to his server and served through **Jellyfin**.
  He watches on his phone or computer.
- On top of Jellyfin he added a Python layer that sends a **heartbeat every 20 s**
  while he's watching. It records which segments were really watched, not just the
  last position (Jellyfin alone can't tell "watched half" from "skipped to half").
  Immersion time can be queried from the DB: "how many minutes from X to Y?"
- **Nightly cron:** run the agent with a **workflow prompt** that explains how to use
  the harness. It finds what he watched in the last 24 h, parses it into the DB, and
  mines until there are **30 new cards waiting**. It tops up rather than piling on,
  so skipped Anki days don't cause a backlog.
- The aim: "watch content on my phone, wake up and there will be new cards in my
  Anki." He calls it a homemade version of the "old world's holy grail." The new
  world's grail is something like AI-generated comprehensible input.

## 7. Handling transcription errors (0:23–0:27)

- The miner is a frontier LLM with the surrounding lines and the episode summary.
  It can spot and fix obvious transcription mistakes, and **only bothers for
  sentences it's actually mining** (cheaper than having a model clean the whole
  transcript, which someone in chat said used a lot of tokens).
- The prompt tells it to have an **"abundance mindset"**: with millions of
  sentences, throw out anything borderline (doubtful text, imperfect cut) and pick
  a clearly good one. The audio check enforces this in code.

## Relevance to audioPrime (my read, not from the talk)

- The **harness pattern** (deterministic CLI + agent for judgment) is what our
  `tools/` already does. His "mine by word-index range" is a neat way to let an
  agent choose spans cheaply.
- **Forced alignment + grow-to-silence + reject-if-no-gap** maps straight onto our
  cutting. We already have word timings from Scribe. The "reject if less than
  about 50 ms of silence" rule and padding out to real silence are worth stealing.
