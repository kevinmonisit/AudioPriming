# The pipeline: link → primed episode

You paste a link in Claude Code. The `prime-episode` skill (`.claude/skills/prime-episode/SKILL.md`) runs these steps in order. Every step writes into one work folder, `work/<slug>/`, so a failed step can be re-run without redoing (or re-paying for) the ones before it.

| # | Step | Tool | Costs credits? | Writes |
|---|---|---|---|---|
| 1 | Intake | `shared/intake.py` | no | `source.json`, `full.mp3`, `source.mp3`, `episode.json` |
| 1b | Remove ads (podcasts, when intake shows an `ads:` line) | `shared/deads.py` | no; **you say yes**, it downloads a second copy | `copy2.mp3`, `clean.mp3`, `ads.json`; `source.mp3` now points at `clean.mp3` |
| 2 | Cost check | `shared/ledger.py` | no; **you say yes or no** | — |
| 3 | Transcribe | `shared/transcribe.py` | yes (Scribe) | `scribe.json` |
| 4 | Draft cuts | `priming/tools/chunk.py` | no | `chunks.json` (draft) |
| 5 | Final cuts + translation | `priming/tools/primes.py` + Opus | no | `chunks.json` (final), `chunks.draft.json` |
| 6 | Summary + chapters | Claude | no | `episode.json` |
| 7 | Voice + build | `priming/tools/build_example.py` | no (Kokoro is local and free) | `primes/*.mp3`, `episode.mp3`, `episode.timing.json` |
| 8 | Publish | `priming/tools/library.py` | no | `library/…`, then R2 |
| 9 | Report | ledger | no | — |

## 1. Intake: find the audio

`.venv/bin/python shared/intake.py "<link>" [--clip 8:00-8:30] [--level intermediate]`

- **YouTube:** yt-dlp downloads the audio and reads the title, channel, description and thumbnail.
- **Apple Podcasts episode:** Apple's directory gives the episode's public audio file.
- **Spotify episode:** Spotify only gives the title (public oEmbed). That title is searched in Apple's podcast directory (needs ≥ 0.8 similarity), which gives the show's public feed and the audio. If that fails, the title is searched on YouTube (needs ≥ 0.6). If both fail: "Can't make this one." Spotify's own audio is never used (D11, ADR 0002).
- `--clip` cuts just that part out. The level defaults to intermediate (D12).
- **Ads (podcasts).** Hosts insert ads per download. If the real (decoded) length is more than 5 s over the feed's, intake prints `ads: ~9:02 inserted (file 46:00, feed 36:58); removing them needs a second copy (53 MB)` and bases the cost on the feed's length. A feed with no length prints "can't be checked" instead (never assumed to mean no ads).
- It estimates the cost from the length. The default voice (Kokoro) is free, so the estimate covers transcription only. With `--voice elevenlabs` it adds the voice: about 800 English characters per minute of Spanish, at 0.5 credits per character.

## 1b. Remove ads (D17)

Asked together with the cost, as one question. On yes: `.venv/bin/python shared/deads.py W --download`.

1. Download a second copy of the same enclosure (plain request). If it is byte-identical to the first, stop: nothing to compare.
2. Decode both to 16 kHz mono, fingerprint them (peak-pair landmarks; hashes repeated more than 3 times in one copy are ignored) and find stretches of shared audio: constant time offset, at least 10 s. Dynamic programming picks the chain of stretches increasing in both copies that covers the most time. Offsets are refined to one sample and edges walked out in 25 ms steps while the waveforms agree.
3. Between two shared stretches, non-silent audio that matches nowhere is an ad. Unmatched silence is "unknown" and kept. Cuts snap to the quietest point inside the margin next to the shared audio, with 15 ms fades.
4. Checks: the decoded clean length equals the feed's within 3 s, and every kept minute is at least 85 % matched in the other copy. If they pass, `clean.mp3` is written, `source.mp3` points at it (a clip is re-cut from it) and `ads.json` records the cuts. If not, only `ads.json` is written, with candidates (for instance the same ad present in both copies), and the exit code is 2: you decide, and `--also-cut m:ss-m:ss` removes what you choose.
5. **The same ad in both copies** (common: the first Radio Ambulante episode had 2:54 of them) can't be found by comparing. A short shared stretch with cuts on both sides is one, and is cut. For the rest you can choose `--keep-rest`: the clean file is written anyway (status `partial`), and after transcription Claude reads the transcript around each join, finds the leftover ads (sponsor reads, often in English, up to the show's "Estamos de vuelta"), and drops those chunks before the primes are written. They are recorded in `ads.json` as `transcript_cuts`. This costs only the leftover minutes of transcription.

## 2. Cost check

Claude shows the title, show, length (ad-free length when ads are expected), estimated credits (transcription) and your balance, and waits for a yes. Not enough credits means "can't make it": no partial episodes (D12). **Today this check can't trigger:** the credit price per minute was never filled in, so only minutes are shown (see PLAN.md, part 1).

## 3. Transcribe

ElevenLabs Scribe v2, Spanish, with:
- a start and end time for every word
- a confidence score (log-probability) for every word
- speakers (diarization)
- sounds such as `[risa]` or `[música]`

The raw transcript is kept as-is and never edited.

## 4. Draft cuts (the algorithm)

`priming/natural_interleave/` cuts the transcript into chunks using `priming/docs/chunking.md`:

- **Boundary strength:** every gap between words gets a strength score. It combines the pause length, the punctuation, whether a clause ends there, and discourse markers or speaker changes.
- **Cut cost:** cutting gets more expensive when it would:
  - leave the meaning unfinished (after "de", "la", "y")
  - split an idiom or a repetition ("de repente", "sí, sí")
  - fall inside overlapping speech
- **Length:** measured in Spanish syllables per level:

  | Level | Minimum | Target | Maximum |
  |---|---|---|---|
  | Beginner | 6 | 10 | 14 |
  | Intermediate | 8 | 14 | 22 |
  | Advanced | 10 | 20 | 32 |

- **Best set of cuts:** dynamic programming picks the cheapest overall set.
- **Speakers:** another speaker's short reply ("Ajá. Sí, sí.") becomes its own Spanish-only chunk.

This is only a **draft**: it gets the pauses right but sometimes misses meaning.

## 5. Final cuts and translation (Claude Opus)

`primes.py export` sends the draft out in batches of 60 chunks. For each chunk the writer sees:
- the speaker, the syllable count and the Spanish
- pauses of 0.25 s or more, marked inline as `‖0.4`, plus the pause after the chunk
- words Scribe wasn't sure of, marked `⟨like this?⟩`
- three chunks of context on each side

One Opus agent per batch follows `priming/prompts/primes.md`.

**Re-cutting.** The agent may move, split or merge the draft's cuts, copying the Spanish word for word:
- Cut at every sentence end, unless one of the sentences is under the level's minimum − 2 syllables (6 for intermediate).
- Keep chunks inside the level's syllable range.
- Cut at real pauses.
- Never cut after an article, preposition or conjunction, inside an idiom, a repetition or a short quote.
- One speaker per chunk; filler goes with the chunk it belongs to.

**Translating (the "prime").** Each chunk gets one English line, heard right before its Spanish:

- **Aligned-natural:** idiomatic English that follows the Spanish order of information and keeps names, numbers and key words where they fall. When these conflict, the priority is fidelity > natural English > alignment.
- **Idioms:** translated by meaning, in place ("la neta" → "honestly").
- **Allowed:** drop fillers and false starts; compress a little; reorder where English grammar requires it.
- **Forbidden:**
  - giving away anything said in a later chunk
  - adding facts or explaining references
  - softening profanity
  - resolving an ambiguity the speaker left open
  - losing tú/usted or slang register
- **Tone:** sarcasm that would be lost in a flat voice gets a cue, like `[sarcastic]`.
- **Unsure or wrong-looking words:** this covers a marked word, an English word in the middle of Spanish, a name nobody introduced, or a number that contradicts the story.
  - If the meaning is clear from context, translate it normally.
  - Otherwise, leave that part vague: "y Script te da…" → "and they give you…".
  - If the whole chunk is unclear, give the gist or leave it Spanish-only.
  - Never invent a replacement.

**Modes for each chunk:**
- **P:** English, then Spanish (the default).
- **N:** Spanish only (backchannels, pure filler, chunks that can't be translated honestly).
- **S:** Spanish, English, Spanish again (not used yet).

`primes.py apply` checks the answer before anything is spent:
- **Refused if:**
  - the Spanish isn't exactly the transcript, in order
  - a cut falls inside a word
  - a chunk is missing or appears twice
  - a mode is wrong
  - a line is much longer than its Spanish
  - a line looks like Spanish
- **Flagged for a look:** chunks over the size limit, two sentences still in one chunk, and numbers that don't match.

## 6. Summary and chapters

Claude reads the final chunks and writes:
- a two- or three-sentence English summary, with no spoilers
- chapters where the topic changes, titled in Spanish, roughly one per 3–6 minutes, the first at chunk 1

`primes.py check` validates them.

## 7. Voice and build

- **Voice (default):** Kokoro, voice `am_fenrir`, speed 1.08, US English, run locally by `priming/tools/kokoro_voice.py` (D16). One batch for all missing lines; the model loads once.
  - Each line then goes through a tuning filter: cut rumble below 80 Hz, a little less at 200 Hz, more presence at 3.5 kHz and above 7.5 kHz, and gentle compression. It is saved as a 44.1 kHz MP3.
  - Each line is saved by its voice, settings and text (`primes/kokoro-fenrir-<settings>-<text>.mp3`), so changing the voice or the filter re-voices, and ElevenLabs lines never mix in.
  - Free, so nothing goes in the ledger. If Kokoro isn't set up, the build stops and says to run `priming/tools/setup_kokoro.sh`.
- **Voice (optional, `--voice elevenlabs`):** ElevenLabs Flash v2.5, voice "George". Costs credits. Each line is spoken with its neighbours as context, so the intonation flows.
  - Two requests at a time, retried when the service is busy.
  - Each line is saved by its text (`primes/<hash>.mp3`), so the same line is never paid for twice.
  - The ledger is updated even if the run stops partway.
- **Recipe:** the build writes the voice name to `<output>.voice.json`, and `library.py add` shows it in the recipe. A build with no such file (made before D16) is shown as George.
- **Spanish:** each chunk is cut from the original audio at word boundaries, with a little padding and short fades.
- **Order:**
  - Mode P: English → 0.3 s → Spanish → 0.6 s.
  - Mode N: Spanish → 0.6 s.
  - The source's intro and outro are kept if the chunks file names them.
- **Loudness:**
  - The English is set 1 dB below the Spanish.
  - The whole episode goes to −16 LUFS, the podcast standard, with peaks limited to −1.5 dBFS.

The output is `episode.mp3`, plus a timing file recording where each English and Spanish piece starts.

## 8. Publish

`library.py add` packages the episode:
- **Audio:** AAC in M4A with the chapters embedded.
- **Chapters:** also a `chapters.json` file in the Podcasting 2.0 format.
- **Art:** the thumbnail squared over a blurred copy.
- **Episode page:** the source link, the English summary, the recipe, the chapters, and the full Spanish and English text chunk by chunk.

It then rebuilds the single private feed (D13). The show is kept as a label (the episode's author in Podcasts).

A re-make at the same level replaces the episode, as a new audio version. A different level should be a separate episode, but today it overwrites the first one (see PLAN.md, part 2).

`library.py upload` sends only the files that changed to Cloudflare R2 and deletes files that were removed. Apple Podcasts picks the episode up from the feed.

## 9. Report

Claude reports:
- the episode title
- the number of chunks and the length
- your credits left

The feed address and the token in it stay private.

## Where each rule lives

| What | File |
|---|---|
| How the draft is cut | `priming/docs/chunking.md`, `priming/natural_interleave/` |
| How Claude re-cuts and translates | `priming/prompts/primes.md` |
| The steps and when to ask you | `.claude/skills/prime-episode/SKILL.md` |
| Why it's built this way | `docs/decisions.md` (D1–D17), `priming/docs/adr/` |
