# audioPrime Natural

Turns a Spanish podcast or video into a listening episode where each natural chunk of Spanish is **primed by a short, natural English line first**, then plays in the speaker's real voice. Episodes are published to a **private podcast feed** so your podcast app keeps your place and shows chapters.

## Setup

```bash
brew install ffmpeg
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp secrets.example.env secrets.env   # then fill in ELEVENLABS_API_KEY
```

`secrets.env` holds your API keys. It is git-ignored and must never be committed. A key set as an environment variable takes priority over the file.

## What's here

| Path | What it is |
|---|---|
| `GLOSSARY.md` | The words we use: source, primed episode, show, recipe, chunk, prime, chapter, credit ledger |
| `docs/adr/` | Decision records for choices that are hard to undo (hosting, Spotify links) |
| `docs/pipeline.md` | Every step from a pasted link to a published episode, including how the translation is written |
| `docs/plan.md` | The design (v3), which passed the 5-reviewer panel |
| `docs/decisions.md` | Every preference you've stated, with the inferred *why*. **Read this first when shaping anything.** |
| `docs/history/` | Earlier plan versions |
| `examples/example-01/` | "La araña": kids' story, 14 hand-made chunks, two audio versions |
| `examples/example-02/` | Mextalki #192, 8:02–8:43: two-speaker podcast, 12 chunks |
| `natural_interleave/` | The chunker: cuts a timed transcript into natural chunks ([docs/chunking.md](docs/chunking.md)); stdlib only, with tests |
| `.claude/skills/prime-episode/` | The one-link skill: paste a link in Claude Code and it walks every step below, asking before anything costs credits |
| `prompts/primes.md` | The rules Claude follows to make the final cuts and write the primes |
| `tools/intake.py` | Link → work folder: finds the audio (YouTube, Spotify, Apple Podcasts), clips it, estimates the cost |
| `tools/primes.py` | Hands the draft chunks to the prime writer and checks what comes back |
| `tools/chunk.py` | Runs the chunker on a transcript and prints or saves the chunks |
| `tools/build_example.py` | Builds an example's audio from `source.mp3` + `scribe.json` + `chunks.json` |
| `tools/transcribe.py` | Word timings and speakers from ElevenLabs Scribe |
| `tools/library.py` | Packages a primed episode (M4A with chapters, art, episode page) into its show and rebuilds the feed |
| `tools/ledger.py` | The credit ledger: balance, monthly reset, cost estimates, what each episode used |
| `tools/common.py` | Reads `secrets.env` and finds ffmpeg and yt-dlp |
| `work/` | *(local only)* One folder per episode in progress: audio, transcript, chunks, primes, voices |
| `library/` | *(local only)* The feed and your primed episodes, laid out exactly as they are in R2 |

## How an episode is made

In short (the full version, with every rule, is [docs/pipeline.md](docs/pipeline.md)):

1. **Fetch:** YouTube and Apple Podcasts links directly; Spotify links via the same episode in Apple's directory, else on YouTube. Spotify-only shows won't work.
2. **Transcribe:** ElevenLabs Scribe, with word timings, speakers and confidence.
3. **Chunk:** the chunker drafts cuts where the speech naturally breaks (pauses, punctuation, clause ends), within length limits for your level.
4. **Prime:** Claude Code (Opus) fixes the draft's cuts (one sentence per chunk, nothing too long) and writes natural English for each chunk: no giving away what comes later, vague wording where the transcript is unsure, short replies left Spanish-only.
5. **Voice:** ElevenLabs (George) speaks the primes. Each prime is cached, so it's only paid for once.
6. **Build:** English prime → Spanish chunk, matched loudness, chapters titled by topic.
7. **Publish:** upload to Cloudflare R2 and update `feed.xml`, which you follow in Apple Podcasts.

## Build plan

| Step | What | Check |
|---|---|---|
| 0 | Cloudflare account, `npx wrangler login`, bucket `audioprime` with its public address ✅ | Done once |
| 1 | Packaging, the feed and upload to R2 ✅ (`library.py`, `ledger.py`) | Example 02 plays in Apple Podcasts, remembers your place and shows chapters |
| 1b | Management site on Cloudflare, behind your email login | Rename and delete from your phone |
| 2 | `natural_interleave/`, the chunking algorithm, with tests ✅ | Fixes the weak cuts in Examples 01 and 02 |
| 3 | One-link Claude Code skill: link → finished episode in your feed ✅ | A 30-second Mextalki clip made from its link |
| 4 | First full episode; your reactions logged in `docs/decisions.md` | — |

**Defaults:**
- English → Spanish for every chunk
- intermediate level (8–22 syllables)
- George as the English voice
- the other host's backchannels left Spanish-only

**Later:** the separate-model judge, dictation probes, Spanish-first "sandwich" mode, and a second transcriber for cross-checking.

## Rebuilding an example

```bash
.venv/bin/python tools/build_example.py examples/example-02
```

Add a chunks file name to build a variant, e.g. `examples/example-01 chunks-sandwich-ending.json`. Primes already in `primes/` are reused and never regenerated. `source.mp3` (the original clip) stays local and is needed to rebuild. To transcribe new audio: `.venv/bin/python tools/transcribe.py <audio.mp3> <out.json>`.

## The library

```bash
.venv/bin/python tools/library.py add examples/example-02   # package a primed episode into the feed
.venv/bin/python tools/library.py upload                     # send new or changed files to R2
.venv/bin/python tools/library.py list                       # the feed address and primed episodes
.venv/bin/python tools/ledger.py                             # credits left
```

`add` needs an `episode.json` next to the chunks: the source link, level, English summary, and chapters (chunk number plus Spanish title). Re-adding the same source at the same level replaces the primed episode. Every primed episode goes into one feed; its show (the channel it came from) is only used to group episodes on the management site. `upload` mirrors the library: files deleted locally are deleted from R2 too.

## The chunker

```bash
.venv/bin/python tools/chunk.py examples/example-02/scribe.json --from Pero --to dinero.   # print chunks
python3 -m unittest discover -s natural_interleave/tests -t .                            # run the tests
```
