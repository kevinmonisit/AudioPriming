# Natural Interleave Plan — v1

## Purpose
audioPrime turns native Spanish audio (YouTube, podcasts, TV) into study audio for an English-speaking learner:
`[English prime] → [original Spanish chunk] → [English prime] → [Spanish chunk] …`
The prime exists so the listener *understands the Spanish as it plays* — the Spanish becomes comprehensible input instead of noise. Success = the listener follows the Spanish, the alternation feels natural (not robotic, not choppy), and over time they need the primes less.

## Current state (what exists in the repo today, ~/Projects/audioPrime)
- ElevenLabs Scribe v2 transcription returns word-level timestamps, but `words_to_srt` collapses them to SRT blocks; word timing is discarded. Diarization is not requested.
- `srt_parser.merge_to_sentences` merges subtitle blocks on sentence punctuation (max 30 s / 200 chars); interleaver then collapses segments shorter than 2 s.
- Each sentence is translated independently by OpenAI (literal-ish), spoken by Piper (offline, robotic), speed-adjusted and loudness-normalized, then concatenated with ffmpeg.

## Proposed algorithm

### Layer 1 — Acoustic/timing map
- Request Scribe word timestamps + speaker diarization + audio-event tags; keep words, not SRT.
- For every inter-word gap compute: pause length, F0 (pitch) reset across the gap, energy dip, pre-boundary syllable lengthening, breath detection.
- Combine into a per-gap **prosodic boundary strength** score.

### Layer 2 — Linguistic map (LLM over the full transcript, not per sentence)
- Annotate: clause boundaries; multi-word expressions / idioms / colloquialisms that must not be split (e.g. "me da igual", "ni modo", "¿a poco?"); discourse markers ("o sea", "pues", "bueno"); false starts & fillers; per-speaker register and emotion.

### Layer 3 — Segmentation as global optimization
- Dynamic programming over all gap candidates (Knuth-Plass style). No fixed N.
- Segment cost = duration penalty vs. target band (learner setting, default 2–6 s)
  + weak-boundary penalty (low prosodic score / mid-clause)
  + idiom-split penalty
  + speaker-change crossing = infinite cost (hard boundary).
- All weights are tunable; user feedback adjusts them.

### Layer 4 — Prime generation
- LLM gets full conversation context + the current chunk; writes a natural English line: meaning not gloss, may be shorter than the Spanish, matches register (slang→slang), keeps names/numbers, keeps emotion.
- Also outputs a delivery note for TTS ("amused, quick").

### Layer 5 — Realistic voice & assembly
- ElevenLabs TTS instead of Piper; one English voice per Spanish speaker, matched on gender/energy.
- Request stitching (previous/next text context) so intonation flows.
- English speaking rate matched to the source speaker's rate.
- Cut Spanish slices at energy minima near the chosen gap (never mid-breath); ~300 ms gap before each Spanish chunk; loudness matching between voices.

## Verification (outside verifiers; generator never grades itself)
| Verifier | Catches |
|---|---|
| Objective metrics: % boundaries on real pauses, idiom splits, speaker crossings, % chunks in duration band | bad segmentation |
| Independent LLM judge from a different provider scores each prime (naturalness, fidelity, register); low scores regenerated | stiff/wrong primes |
| ASR round-trip on English TTS | TTS glitches / dropped words |
| Automatic MOS predictor (e.g. UTMOS) on TTS clips | robotic voice |
| Human gold set: user hand-marks ideal boundaries on 3–5 clips and rates output | the real target; tunes weights |

Loop: change → rerun gold clips → compare metrics vs. previous version → user listens to the diffs.

## Open questions
1. Learner level (sets duration band and how much the prime gives away).
2. Prime style: full natural paraphrase vs. gist, possibly a slider.
3. Budget: ~$1–3 per audio hour for cloud TTS + LLMs acceptable?
4. Priority content: podcasts, TV, street interviews (overlapping speech hardest).
