---
name: prime-episode
description: Turn a pasted YouTube, Spotify or Apple Podcasts link into a primed episode in the private audioPrime feed. Use when the user pastes such a link in this project, or asks to "make", "prime" or "add" an episode.
---

# Make a primed episode from a link

Run everything from the project root with `.venv/bin/python`. `W` below is the work folder that intake prints (`work/<slug>`). Decisions behind this flow: `docs/decisions.md` (D7–D13).

## 1. Intake (free)

```
.venv/bin/python shared/intake.py "<link>" [--clip 8:00-13:00] [--level beginner|intermediate|advanced]
```

- Level: intermediate unless the user names another.
- Clip: only if the user asks for part of the source.
- If intake says "Can't make this one", tell the user that in one line and stop.
- If it printed a `matched:` line, tell the user what was matched so they can catch a wrong episode.
- If it printed an `ads:` line saying ads were inserted, they are removed in step 2 (below). If it says the ads can't be checked (the feed gives no length), tell the user and carry on: nothing is removed.

## 2. Confirm the cost (required)

Show the user the title, the show, the length and intake's `cost:` line (transcription only; the English voice is Kokoro, free), plus `.venv/bin/python shared/ledger.py show`.

If intake printed an `ads:` line with inserted ads, make it ONE combined question: the ad minutes, the second download (its size, and that it comes from the same podcast feed), and the transcription cost for the ad-free length. Never transcribe the version with ads unless the user says so.

Ask one yes/no question. Spend nothing until they say yes.

On yes, with ads, before transcribing:

```
.venv/bin/python shared/deads.py W --download
```

Exit 0: `W/source.mp3` is now the ad-free file; go on. Any other exit: nothing was changed. Tell the user what it printed. For exit 2, read `W/ads.json` and show the `candidates` (times, lengths) and the unknown silent stretches, and let them decide: cut some (`.venv/bin/python shared/deads.py W --copy2 W/copy2.mp3 --also-cut m:ss-m:ss`, copy-1 time), or go on with the ads in. Exit 3 (the host served the same file twice) and exit 5 (too little shared audio): say so; the user chooses whether to transcribe with the ads. An `--also-cut` clip refers to the ad-free timeline afterwards.

**Exit 2 because the same ad is in both copies (the usual case).** The `shared_stretch` candidates are just windows the length of the surplus next to each cut; they are mostly episode, so never offer them as cuts. Instead:
- A shared stretch shorter than ~2 min with a cut on both sides (look at `shared` and `cuts` in `ads.json`) is an ad that landed in both copies: include it with `--also-cut`.
- Offer the user to find the rest in the transcript (costs only the leftover minutes of transcription). On yes, write the clean file anyway: `.venv/bin/python shared/deads.py W --copy2 W/copy2.mp3 [--also-cut …] --keep-rest`. Its `ads.json` status is `partial`.
- After step 3 (transcribe and chunk), and before `primes.py export`: work out where each cut joins in the clean timeline (sum of the kept stretches before it), and read `W/scribe.json` for a minute or two around each join and the very start and end. Leftover ads sit right next to the joins: sponsor reads (often in English), "visit ….com", promo codes, network promos. The episode resumes at the show's own cue ("Esto es Radio Ambulante", "Estamos de vuelta…").
- Remove the chunks that lie entirely inside those ad spans from `W/chunks.json` (the build only plays chunks, so the audio between them is skipped). Record each span in `ads.json` as `transcript_cuts` (`clean_start`, `clean_end`, `what`), and tell the user what was dropped. Check that the removed total roughly closes the gap between the file and the feed.

If the cost line says NOT ENOUGH, tell them it can't be made this month and stop. Never make part of an episode.

## 3. Transcribe and chunk (transcription costs credits)

```
.venv/bin/python shared/transcribe.py W/source.mp3 W/scribe.json
.venv/bin/python priming/tools/chunk.py W/scribe.json --level <level> --out W/chunks.json
```

transcribe.py refuses to run twice, so a re-run after a later failure doesn't pay again.

## 4. Final cuts and primes, written on Opus (free)

```
.venv/bin/python priming/tools/primes.py export W
```

This saves the chunker's cuts as a draft (`W/chunks.draft.json`) and writes `W/primes/in-01.md`, `in-02.md`, … (60 draft chunks each). The agents fix the draft's cuts where they're wrong, then write the primes.

First read `mining/FEEDBACK.md` for complaints about primed episodes, and add any that apply to each agent's prompt.

Spawn one Agent per batch with `model: "opus"`, up to 4 at a time. Each gets this prompt:

> Read priming/prompts/primes.md, then W/primes/in-NN.md. Write W/primes/out-NN.json exactly as priming/prompts/primes.md says. Write the file and reply only "done" or the problem.

Then run:

```
.venv/bin/python priming/tools/primes.py apply W
```

Apply rebuilds `W/chunks.json` from the draft plus the answers. Its `note:` lines are worth a look (a chunk over the size limit, two sentences left in one chunk); send real misses back like problems. If apply lists problems, send them back to that batch's agent (SendMessage) to fix, then apply again.

With the default Kokoro voice there is nothing more to confirm: the voice is free.

Only if the user asked for the ElevenLabs voice (`--voice elevenlabs`): apply prints the characters to voice. Check them against the cost:

```
.venv/bin/python shared/ledger.py estimate --chars <n>
```

If that cost is more than 25% above what the user approved, stop and ask again.

## 5. Episode details (free)

Read `W/chunks.json` and its primes yourself. Then fill `summary_en` and `chapters` in `W/episode.json` per the last section of `priming/prompts/primes.md`, and run:

```
.venv/bin/python priming/tools/primes.py check W
```

## 6. Build, publish

```
.venv/bin/python priming/tools/build_example.py W
.venv/bin/python priming/tools/library.py add W
.venv/bin/python priming/tools/library.py upload
```

- `build_example.py` voices the primes with Kokoro (local, free, D16). If it says Kokoro isn't set up, tell the user to run `priming/tools/setup_kokoro.sh` once. `--voice elevenlabs` uses the paid ElevenLabs voice instead (logged to the ledger; ask first). Voices are cached, so a re-run after a failure only voices what's missing.
- A re-make at the same level replaces the old episode.

## 7. Report

Tell the user:

- the episode title
- that it's in their audioPrime feed (pull to refresh in Apple Podcasts)
- the number of chunks and the length
- the credits left (`shared/ledger.py show`; only transcription used any)
- if ads were removed: "Removed N ads (m:ss)" (from `W/ads.json`: the number of cuts and `removed_seconds`, plus any `transcript_cuts`)

Don't print the feed URL or the library token unless they ask. Don't commit anything under `work/` or `library/`.

## When a line or a cut sounds wrong

Find it from where the user says it was. Fix that entry in its `W/primes/out-NN.json`, run `primes.py apply W` and `primes.py check W`, then step 6 again: only the changed line is voiced, and the new version replaces the old one. Write the complaint in `mining/FEEDBACK.md` (one log for both tools). The second time the same complaint comes up, propose a rule for `priming/prompts/primes.md`.

## When something fails

- **Intake or download error:** report it.
- **ElevenLabs 401 or 402, or "quota":** tell the user and stop. Nothing is published.
- **Any later step:** fix the cause and re-run that step. Everything before it is kept in `W`.
