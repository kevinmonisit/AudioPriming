---
name: prime-episode
description: Turn a pasted YouTube, Spotify or Apple Podcasts link into a primed episode in the private audioPrime feed. Use when the user pastes such a link in this project, or asks to "make", "prime" or "add" an episode.
---

# Make a primed episode from a link

Run everything from the project root with `.venv/bin/python`. `W` below is the work folder that intake prints (`work/<slug>`). Decisions behind this flow: `docs/decisions.md` (D7–D13).

## 1. Intake (free)

```
.venv/bin/python tools/intake.py "<link>" [--clip 8:00-13:00] [--level beginner|intermediate|advanced]
```

- Level: intermediate unless the user names another.
- Clip: only if the user asks for part of the source.
- If intake says "Can't make this one", tell the user that in one line and stop.
- If it printed a `matched:` line, tell the user what was matched so they can catch a wrong episode.

## 2. Confirm the cost (required)

Show the user the title, the show, the length and intake's `cost:` line (transcription only; the English voice is Kokoro, free), plus `.venv/bin/python tools/ledger.py show`.

Ask one yes/no question. Spend nothing until they say yes.

If the cost line says NOT ENOUGH, tell them it can't be made this month and stop. Never make part of an episode.

## 3. Transcribe and chunk (transcription costs credits)

```
.venv/bin/python tools/transcribe.py W/source.mp3 W/scribe.json
.venv/bin/python tools/chunk.py W/scribe.json --level <level> --out W/chunks.json
```

transcribe.py refuses to run twice, so a re-run after a later failure doesn't pay again.

## 4. Final cuts and primes, written on Opus (free)

```
.venv/bin/python tools/primes.py export W
```

This saves the chunker's cuts as a draft (`W/chunks.draft.json`) and writes `W/primes/in-01.md`, `in-02.md`, … (60 draft chunks each). The agents fix the draft's cuts where they're wrong, then write the primes.

Spawn one Agent per batch with `model: "opus"`, up to 4 at a time. Each gets this prompt:

> Read prompts/primes.md, then W/primes/in-NN.md. Write W/primes/out-NN.json exactly as prompts/primes.md says. Write the file and reply only "done" or the problem.

Then run:

```
.venv/bin/python tools/primes.py apply W
```

Apply rebuilds `W/chunks.json` from the draft plus the answers. Its `note:` lines are worth a look (a chunk over the size limit, two sentences left in one chunk); send real misses back like problems. If apply lists problems, send them back to that batch's agent (SendMessage) to fix, then apply again.

With the default Kokoro voice there is nothing more to confirm: the voice is free.

Only if the user asked for the ElevenLabs voice (`--voice elevenlabs`): apply prints the characters to voice. Check them against the cost:

```
.venv/bin/python tools/ledger.py estimate --chars <n>
```

If that cost is more than 25% above what the user approved, stop and ask again.

## 5. Episode details (free)

Read `W/chunks.json` and its primes yourself. Then fill `summary_en` and `chapters` in `W/episode.json` per the last section of `prompts/primes.md`, and run:

```
.venv/bin/python tools/primes.py check W
```

## 6. Build, publish

```
.venv/bin/python tools/build_example.py W
.venv/bin/python tools/library.py add W
.venv/bin/python tools/library.py upload
```

- `build_example.py` voices the primes with Kokoro (local, free, D16). If it says Kokoro isn't set up, tell the user to run `tools/setup_kokoro.sh` once. `--voice elevenlabs` uses the paid ElevenLabs voice instead (logged to the ledger; ask first). Voices are cached, so a re-run after a failure only voices what's missing.
- A re-make at the same level replaces the old episode.

## 7. Report

Tell the user:

- the episode title
- that it's in their audioPrime feed (pull to refresh in Apple Podcasts)
- the number of chunks and the length
- the credits left (`tools/ledger.py show`; only transcription used any)

Don't print the feed URL or the library token unless they ask. Don't commit anything under `work/` or `library/`.

## When something fails

- **Intake or download error:** report it.
- **ElevenLabs 401 or 402, or "quota":** tell the user and stop. Nothing is published.
- **Any later step:** fix the cause and re-run that step. Everything before it is kept in `W`.
