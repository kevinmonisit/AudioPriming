# Priming: primed episodes

One of the two projects in this repo (see the [top-level README](../README.md)). Paths below are from the repo root, where every command runs.

Turns a Spanish podcast or video into a **primed episode**: each natural **chunk** of Spanish is first introduced by a short, natural English line (the **prime**), then plays in the speaker's real voice. Primed episodes go into one private **feed** that you follow in Apple Podcasts, so the app keeps your place and shows chapters.

## How you use it

You work in Claude Code, in this folder.

1. **Paste a link** (YouTube, Spotify or Apple Podcasts). Optionally say "just 8:00 to 8:30" or "beginner level".
2. **Confirm the cost.** Claude shows the title, the length, the estimated ElevenLabs credits (transcription only; the voice is free) and your balance, then asks yes or no. Nothing is spent before you say yes.
3. **Wait.** Claude runs every step below. When it's done it tells you the title, the length and your credits left.
4. **Listen.** The primed episode is in your private feed in Apple Podcasts. Pull down to refresh.

**Rename, delete or list.** Name an episode loosely: "delete the Lecumberri clip", "rename the spider story to La araña". Claude finds the match, asks you to confirm it by full title, does it, and uploads the change. Nothing is renamed or deleted before you say yes. (There is no management website; D15 dropped it.)

## How an episode is made

Two steps. In step 1, scripts do the mechanical work and make a **draft**. In step 2, Claude reviews the draft and writes the primes. Then the primes are voiced and the episode is published.

```mermaid
flowchart TD
    link(["Link: YouTube, Spotify or Apple Podcasts"])

    subgraph S1["STEP 1 - Scripts make a draft"]
        direction TB
        intake["intake.py<br/>find audio, clip it, estimate cost<br/>(deads.py removes podcast ads)"]
        confirm{{"You confirm the cost"}}
        transcribe["transcribe.py<br/>ElevenLabs Scribe<br/>COSTS CREDITS"]
        chunk["chunk.py<br/>chunking algorithm<br/>DRAFT chunks"]
        intake --> confirm --> transcribe --> chunk
    end

    subgraph S2["STEP 2 - Claude reviews and rewrites"]
        direction TB
        recut["Claude Opus fixes the cuts<br/>and writes each English prime<br/>(rules: priming/prompts/primes.md)"]
        check["primes.py checks the result"]
        details["Claude writes the summary<br/>and Spanish chapters"]
        recut --> check --> details
    end

    subgraph S3["Voice, package, publish"]
        direction TB
        build["build_example.py<br/>Kokoro voices the primes<br/>(local, free)"]
        assemble["English prime, then Spanish,<br/>chunk by chunk"]
        package["library.py<br/>M4A with chapters, art, text page"]
        r2["Upload to Cloudflare R2"]
        build --> assemble --> package --> r2
    end

    feed(["Your feed in Apple Podcasts"])

    link --> intake
    chunk --> recut
    details --> build
    r2 --> feed

    classDef paid fill:#ffe8cc,stroke:#d9480f,color:#000
    classDef ask fill:#d3f9d8,stroke:#2b8a3e,color:#000
    class transcribe paid
    class confirm ask
```

The orange step costs credits. The green step is where Claude stops and asks you.

### Step 1: scripts make a draft

- **Intake** finds the audio. YouTube and Apple Podcasts links work directly. A Spotify link is matched to the same episode in Apple's directory, else on YouTube; Spotify-only shows can't be made. It clips the audio if you asked, and estimates the cost. For podcasts whose file is longer than the feed says, it reports the inserted ads; with your yes, `deads.py` downloads a second copy and cuts what differs between the two (the ads), before anything is transcribed (D17).
- **Confirm.** You say yes or no. If you don't have enough credits, the answer is "can't make it": no partial episodes.
- **Transcribe.** ElevenLabs Scribe gives every word a start, an end, a confidence and a speaker. The transcript is never edited.
- **Chunk.** The chunking algorithm scores every gap between words (pause, punctuation, clause end, speaker change) and picks the cheapest set of cuts that keeps each chunk inside the level's syllable range. It is good at pauses and sometimes wrong about meaning, so its output is only a draft.

### Step 2: Claude reviews and rewrites

Claude Opus reads the draft in batches of 60 chunks and follows `priming/prompts/primes.md`. In short:

- **One sentence per chunk.** Cut at every sentence end, at real pauses, and never after "de", "la", "y" or inside an idiom.
- **Aligned-natural English.** The prime is idiomatic English that keeps names, numbers and key words in the same order as the Spanish, so you can follow the Spanish as it plays.
- **No leaks.** A prime never gives away what is said in a later chunk.
- **Never surer than the transcript.** Where Scribe was unsure or a word looks wrong, the prime stays vague.
- **Backchannels stay Spanish-only.** The other speaker's "Ajá. Sí, sí." gets no prime.

Then `primes.py apply` refuses any answer where the Spanish isn't exactly the transcript, in order. Claude writes a short English summary and Spanish chapter titles, and `primes.py check` validates them.

**Example, from the 30-second Mextalki clip.** The chunker's draft joined two sentences in one chunk:

| | Chunk | Prime |
|---|---|---|
| Draft | "para traducir oficialmente el documento. Lo selló, lo firmó" | (none yet) |
| After Claude | "para traducir oficialmente el documento." | "to officially translate the document." |
| | "Lo selló, lo firmó" | "She stamped it, she signed it" |

And one with a doubtful word. Scribe was only about 50% sure of "Script" in "y Script te da el documento a cambio" (almost certainly a mishearing), so the prime doesn't repeat it: "and they give you the document in return."

### Voice, package, publish

`build_example.py` speaks each prime with Kokoro (voice Fenrir, tuned; local and free, D16) and cuts the Spanish out of the original audio. It plays English, then Spanish, for every chunk, and sets loudness to the podcast standard. Each prime is cached by its text and voice, so it's never voiced twice. `--voice elevenlabs` uses the old ElevenLabs voice (George) instead, which costs credits. `library.py` packages the result into the **library** and rebuilds the feed. `library.py upload` sends only what changed to Cloudflare R2.

The full rules, thresholds and prompts for every step are in [docs/pipeline.md](docs/pipeline.md). The principles Claude follows when it writes primes are in [prompts/primes.md](prompts/primes.md). The chunking algorithm is in [docs/chunking.md](docs/chunking.md).

## Setup

```bash
brew install ffmpeg
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
cp secrets.example.env secrets.env   # then fill in ELEVENLABS_API_KEY (used for transcription)
priming/tools/setup_kokoro.sh        # once: the free local English voice (~350 MB download)
npx wrangler login                   # once, for uploads to Cloudflare R2
```

`secrets.env` holds your keys. It is git-ignored and must never be committed. The library settings in it come from the Cloudflare setup (public address, bucket) or are created by the tools on first use (the token). A key set as an environment variable takes priority over the file. The feed address and token are private: don't paste them anywhere.

## Costs and credits

- **ElevenLabs credits** now pay only for Scribe transcription. The English voice is Kokoro, local and free (D16).
- **Optional ElevenLabs voice.** `build_example.py --voice elevenlabs` voices the primes with George instead: 0.5 credits per character, about 800 characters (400 credits) per minute of Spanish. Only then does intake's estimate include the voice (`intake.py --voice elevenlabs`).
- **Confirmed first.** Claude shows the estimate and waits for your yes before transcribing. With the ElevenLabs voice, after the primes are written it checks the real character count, and asks again if the cost is more than 25% above what you approved.
- **Credit ledger.** `shared/ledger.py` keeps your stated balance, the monthly reset and what each primed episode used, in `ledger.json` (local only, git-ignored). Your stated balance always wins. `.venv/bin/python shared/ledger.py` shows it.
- **Everything else is free:** intake, chunking, the primes (written in Claude Code, D7) and publishing.

## What's here

| Path | What it is |
|---|---|
| `GLOSSARY.md` | The words we use: source, primed episode, feed, show, library, recipe, chunk, prime, chapter, credit ledger |
| `priming/docs/pipeline.md` | Every step from a pasted link to a published episode, with all the rules |
| `priming/docs/chunking.md` | The chunking algorithm in detail |
| `docs/decisions.md` | Every preference you've stated, with the inferred why (D1 onward). **Read this first when shaping anything.** |
| `priming/docs/plan.md` | The design (v3), which passed the 5-reviewer panel |
| `priming/docs/adr/` | Decision records for choices that are hard to undo (hosting, Spotify links) |
| `priming/docs/history/` | Earlier plan versions |
| `priming/prompts/primes.md` | The principles Claude follows to make the final cuts and write the primes |
| `.claude/skills/prime-episode/` | The one-link skill: link in, primed episode out, asking before anything costs credits |
| `.claude/skills/manage-library/` | The skill for renaming, deleting and listing primed episodes by naming them loosely |
| `priming/natural_interleave/` | The chunker (stdlib only), with tests |
| `shared/intake.py` | Link to work folder: finds the audio, clips it, estimates the cost |
| `shared/deads.py` | Removes inserted podcast ads by comparing two downloads (`clean.mp3`, `ads.json`) |
| `shared/transcribe.py` | Word timings and speakers from ElevenLabs Scribe |
| `priming/tools/chunk.py` | Runs the chunker on a transcript and prints or saves the draft chunks |
| `priming/tools/primes.py` | Hands the draft to the prime writer, checks what comes back, validates summary and chapters |
| `priming/tools/build_example.py` | Voices the primes (Kokoro by default) and builds the episode audio |
| `priming/tools/kokoro_voice.py` | The Kokoro voice and its tuning filter, run by `build_example.py` |
| `priming/tools/setup_kokoro.sh` | One-time setup for the Kokoro voice (`.venv-kokoro/`, `models/`) |
| `priming/tools/library.py` | Packages a primed episode, rebuilds the feed, uploads to R2, and finds, renames, deletes and lists |
| `shared/ledger.py` | The credit ledger (transcription; the ElevenLabs voice if you choose it) |
| `shared/common.py` | Reads `secrets.env`; finds ffmpeg and yt-dlp |
| `priming/examples/` | The two hand-made examples (below) |
| `work/` | *(local only)* One folder per episode in progress: audio, transcript, chunks, primes, voices |
| `library/` | *(local only)* The feed and your primed episodes, laid out exactly as they are in R2. This is the master copy; R2 mirrors it. |

## Examples

- `priming/examples/example-01/`: "La araña", a kids' story. 14 hand-made chunks, two audio versions (prime first, and a "sandwich" ending).
- `priming/examples/example-02/`: Mextalki #192, 8:02 to 8:43. A two-speaker podcast, 12 chunks, built with the tools and already in the library format. Each has a `notes.md` explaining every cut.

Rebuild one:

```bash
.venv/bin/python priming/tools/build_example.py priming/examples/example-02
```

Add a chunks file name to build a variant, e.g. `priming/examples/example-01 chunks-sandwich-ending.json`. Primes already in `primes/` are reused and never regenerated. `source.mp3` (the original clip) stays local and is needed to rebuild. A rebuild voices any missing primes with Kokoro, which is free. The committed examples were voiced with ElevenLabs: rebuild them with `--voice elevenlabs` to get the same audio (their primes are cached, so it costs nothing).

## Running the chunker and its tests

```bash
.venv/bin/python priming/tools/chunk.py priming/examples/example-02/scribe.json --from Pero --to dinero.   # print draft chunks
python3 -m unittest discover -s priming/natural_interleave/tests -t priming     # chunker tests
.venv/bin/python -m unittest discover -s shared/tests -t shared                # ad-removal tests
```

## Status

**Done**
- Packaging, the feed and upload to Cloudflare R2 (`library.py`, `ledger.py`). Example 02 plays in Apple Podcasts.
- The chunker, with tests, as a draft step (D14).
- The one-link skill, `prime-episode`: a 30-second Mextalki clip was made from its link.
- Claude makes the final cuts and writes the primes (D7, D14).
- Library management by asking Claude: find, rename, delete (D15).

**Remaining**
- Your check of the feed on your iPhone: your place is kept, chapters show, pull-to-refresh picks up new episodes.
- Your reactions to the first long primed episodes (30 minutes of Mextalki #192, and a full Radio Ambulante episode). They go in `docs/decisions.md`.

**Later:** a separate-model judge, dictation probes, Spanish-first "sandwich" mode for every chunk, and a second transcriber for cross-checking.

**Defaults:** English then Spanish for every chunk; intermediate level (8 to 22 syllables); Kokoro Fenrir (tuned, local, free) as the English voice; the other speaker's backchannels left Spanish-only.
