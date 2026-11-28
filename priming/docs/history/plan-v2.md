# Natural Interleave Plan — v2

Changes from v1 are driven by the round-1 panel (listening, speech/audio, translation/judge, feasibility, outside practitioner). Every v1 blocking issue is mapped in §11.

## 1. Purpose and success metric
audioPrime turns native Spanish audio into study audio for an English-speaking learner. The English exists to make the **Spanish** comprehensible *while the learner is still processing the Spanish* — not to replace it.

**Primary success metric (learner outcome, not artifact):** "% of Spanish followed without help", measured by periodic unprimed probe stretches (§8.1), trending up over weeks.
**Secondary:** in-listening flag rates (didn't get it / bad cut / bad prime / too long) trending down.
Artifact metrics (§8.2–8.4) are guardrails, never the goal.

## 2. Presentation policy (per chunk, not a fixed pattern)
Each chunk gets one of these modes:
- **P — Prime-first:** EN → ES. (The user's original vision; kept as a first-class mode.)
- **S — Sandwich:** ES → EN → ES (attempt, resolve, re-hear with understanding — Dodson/Butzkamm).
- **T — Test:** ES → pause → EN (self-check / anticipation, Pimsleur-style).
- **N — None:** ES only.

Mode is chosen per chunk by a **policy** from: (a) the chunk's unknown-lemma density from the repo's existing lemma analyzer (`lemma_analyzer.py`) against the user's known-word list, (b) the user's past flags on similar chunks, (c) learner level, (d) a global fade schedule (the share of N chunks rises across sessions and across repeat passes of the same episode).
**The default mode for "needs help" chunks is not decided by assertion:** v1 ships P and S and runs a blind A/B listening comparison on the user (§8.1) — the user's ratings plus probe comprehension pick the default. Files whose overall unknown-lemma density is too high are flagged "too hard" instead of being over-primed.

## 3. Prime level and the prime contract
Prime level per chunk: **none / gist (a few key words or the topic) / aligned** — chosen by the same policy as §2.

**"Aligned-natural" rendering (default for full primes):** idiomatic English that keeps the Spanish *order of information* and its anchors (names, numbers, cognates, the key content words in roughly the same position), so the listener can map meaning onto the words they hear next. Not word-for-word: idioms are rendered by meaning, in place ("me da igual lo que digan" → "I don't care what they say", not "whatever").

**Prime contract** (enforced by prompt and checked by the judge):
- Allowed: drop fillers/false starts; compress; swap an idiom for its English equivalent; light reordering only when English grammar forces it.
- Forbidden: adding facts; explaining references; softening/removing profanity; resolving ambiguity the speaker left open; **leakage** — any content that only appears in later chunks.
- Sarcasm/wordplay: render the surface meaning; tone goes in delivery; at most one short bracketed cue only when the joke itself is the content.
- Keep tú/usted and register differences visible through word choice.
- **Low-confidence transcript spans** (§4) get a gist prime or none — never invented specifics.
- **Refusals** never become silent placeholders (unlike the current `_is_refusal` → `UNCLEAR_PLACEHOLDER` path): the chunk becomes mode N and is logged. Profanity-preservation and refusal rates are tracked on the gold set.
- Primes are delivered slightly flatter than the source so the Spanish stays the salient channel.

## 4. Transcription and robustness
- "Natural" mode **always** transcribes with ElevenLabs Scribe v2 (≈$0.20/hr) with `diarize`, word `timestamps_granularity`, and `tag_audio_events`; existing YouTube subtitles are passed to the LLM only as a hint.
- Raw Scribe JSON is persisted permanently per video; gold clips are never re-transcribed (outputs may change between runs). All gold labels are stored as **word indices**, not seconds.
- Per-word confidence (Scribe logprob where returned) flows through every layer. Layer 2 additionally flags "transcript doesn't make sense here" spans. Both reduce prime level (§3).
- Second-ASR disagreement check (local Whisper) runs on the gold set and on flagged chunks; disagreement → gist/none and a verifier entry.

## 5. Segmentation (joint with prime writing)

### 5.1 Boundary candidates and score (v1 — deliberately minimal)
Every inter-word gap is a candidate. v1 boundary strength = Scribe gap length + VAD speech-off inside the gap (Silero) + punctuation + Layer-2 linguistic marks. Pitch reset, pre-boundary lengthening, breath detection and source separation (Demucs) are **deferred** and each is added only if an ablation shows it improves agreement with the gold boundaries.

### 5.2 Layer 2 — linguistic annotation
LLM over ~5-minute windows with overlap; returns spans as **word-index ranges**, and code verifies each span's cited text matches the transcript. Marks: clause boundaries; semantic-unit completeness; multi-word expressions/idioms (soft "don't split" cost, unioned with a curated per-dialect MWE lexicon — ni modo, ¿a poco?, qué onda, ahorita, vale, chévere, boludo…); discourse markers ("o sea", "pues", "bueno", "che") as **preferred** cut points; false starts and fillers (never primed); per-speaker dialect and register.

### 5.3 DP (Knuth-Plass style) — all constraints soft
Segment cost =
- length penalty vs. a **syllable-based** band set by level (beginner ≈ 8–12 syllables; advanced up to a full clause)
- weak-boundary penalty (§5.1)
- **incomplete-semantic-unit** penalty (ends before the verb, dangling "que/si/porque", lead-in like "lo que pasa es que…")
- idiom/MWE split penalty
- speaker-change crossing: **large but finite** cost (diarization errors and backchannels exist)
- overlap regions: v1 heuristic (rapid speaker alternation with near-zero gaps) marks them uncuttable; pyannote overlapped-speech detection deferred.
Rules: backchannels < 0.7 s ("sí", "ajá", "claro") fold into the surrounding chunk; any word gap — even 0 ms — is always a legal cut at steep cost, so a feasible path always exists; a rapid exchange can become one multi-speaker chunk with one summarizing prime. **Fallback rate** (chunks forced through steep-cost cuts or outside the band) is reported as a metric.

### 5.4 Joint loop with prime writing
Primes are written in batches of ~20–30 chunks per call, with a rolling ±10-chunk window and a cached episode glossary (speakers, topics, running jokes). The prime writer may mark a chunk **unprimeable** (fragment that can't be primed without leakage) → that boundary's cost is raised and the DP re-runs locally; max 2 iterations, then the chunk gets mode N or a connective gist ("…and then when I got there—").

## 6. Voice and assembly
- **v1 voice:** one consistent English narrator voice (clearly the "helper" channel), ElevenLabs Flash v2.5 with `previous_text`/`next_text` stitching (parallelizable; no request-ID chaining). Per-speaker matched voices and Eleven v3 delivery tags are a **separate later experiment** (v3 does not support stitching — the two are mutually exclusive by design).
- **English rate:** fixed comfortable rate set by level; `speed` only as a ±15 % clamp. Fast Spanish is handled by shorter primes, never by speeding up English.
- **Timing:** ~300 ms before the Spanish; **post-Spanish processing gap**, level-dependent, default 500–800 ms (longer for beginners).
- **Audio engineering:** decode once to PCM; cut in PCM; snap each cut to the VAD speech-off point in the chosen gap + 50–80 ms padding; 10–30 ms raised-cosine fades at every cut; crossfade (don't hard-cut) where a music bed continues; encode once at the end.
- **Loudness:** measure the whole Spanish track once and leave slices untouched; bring each TTS clip to it with a static gain from speech-gated loudness (no per-slice dynamic `loudnorm`).

## 7. Integration into the existing code
- New pipeline mode "Natural interleave" alongside the current one; current mode untouched.
- New interchange `segments.json` per video: word span, src cut start/end, speaker(s), mode, prime level, prime text, voice, flags. Replaces SRT for this mode.
- New `interleave_segments()` reusing helpers in `audio.py`; bypasses `merge_to_sentences`, `_collapse_short_segments` (MIN 2 s), and SRT validators.
- **Layered cache**, each keyed by its inputs + a code/prompt version, in its own namespace (no collision with `{video_id}.en.srt`):
  Scribe JSON → acoustic features → Layer-2 annotation (transcript hash + prompt v) → segmentation (weights) → primes (chunk words + window + model + prompt v) → TTS (text + neighbours + voice + model + settings).
- Concurrency semaphore for ElevenLabs with 429 backoff; Scribe async for long files.
- Fix the stale `TTS_ENGINE_COST_PER_1M` ElevenLabs entry.

## 8. Verification

### 8.1 Learner-side (primary)
- **Listening player with one-tap flags** (didn't get it / bad cut / bad prime / too long) and replay counts, logged against chunk IDs in `segments.json`. v1: a minimal player in the app; later a private podcast feed for phone listening.
- **Unprimed probes:** every session includes a short stretch of mode N; user gives a 1–5 "how much did I follow" rating; occasionally a one-phrase dictation. Produces the primary trend line and drives the fade.
- **Blind A/B listening** for design choices (P vs S default, prime level, gap lengths): same passage rendered two ways, order randomized, user picks + probe score.

### 8.2 Segmentation (offline, $0 per cycle)
- **Gold boundaries from a native speaker** (one-time paid annotation of 5–10 clips incl. stress cases: sarcasm, profanity, overlap, Caribbean/Rioplatense speech, ASR-error clips), stored as word indices. The user supplies "which cut sounds better" A/B judgments rather than marking boundaries themselves.
- Metrics: boundary F1 vs gold, idiom splits, speaker crossings, fallback rate, band hit rate, prime-leakage rate. Weights are tuned offline by re-running only the DP (milliseconds); audio is rendered only for improved candidates.

### 8.3 Prime quality (independent judge, calibrated before it has power)
- Judge from a different provider marks **MQM-style error spans**: mistranslation, addition, omission, leakage, register shift, profanity shift, misalignment (order/anchor). Few-shot examples of colloquial Spanish across dialects. Pairwise comparisons run in both orders and only count when consistent.
- Runs as an offline report on a sample. It may gate on error *categories* (never a holistic score) and drive regeneration **only after** ≥150 user-rated primes show acceptable agreement (Kendall τ / κ), re-checked whenever prompts change.

### 8.4 Audio
- Whisper WER of each English clip vs. its prime text + truncation/silence check at clip ends (where stitching fails).
- Seam click/discontinuity detector; measured gap durations vs targets; TTS-vs-Spanish loudness delta; VAD-measured speech clipped at chunk edges.
- (UTMOS dropped: weak out-of-domain and compressed for strong TTS.)

## 9. Cost (honest, list prices)
Per audio hour: Scribe ≈ $0.20; TTS ≈ $2 (Flash) / ≈ $4 (v2/v3) + 10–20 % regeneration; LLM (batched annotation + primes + sampled judge) ≈ $0.5–1.5. **Total ≈ $3–4.5/hr on Flash, ≈ $5–7/hr on v2/v3.** Tuning cycles on the gold set cost ≈ $0 (DP only); listening renders ≈ $0.10–0.50 per batch of five 5-minute clips.

## 10. Phasing
- **v1 (tests the core hypothesis):** §4 Scribe+diarize; §5 minimal boundary score + Layer 2 + soft DP + joint loop; §3 contract with gist/aligned levels; P and S modes + N probes; one Flash narrator voice; §6 PCM assembly; §7 integration and caches; §8.1 player + flags + probes + A/B; §8.2 offline metrics; §8.3 judge as report only; §8.4 Whisper/seam checks. Content: single-speaker podcasts first, then two-person interviews; street interviews last.
- **v2 (each gated by evidence):** extra prosodic cues (ablation), pyannote overlap, per-speaker voices / v3 delivery, judge-driven regeneration (after calibration), repeat-pass episodes (heavy → sandwich-on-flagged → Spanish-only), flagged chunks → Anki and spaced resurfacing, podcast-feed delivery, mode T.

## 11. Round-1 blocking issues → resolution
| Reviewer | Issue | Resolved in |
|---|---|---|
| Listening | Fixed EN→ES lets listener skip Spanish | §2 modes + policy + A/B-decided default |
| Listening | Free paraphrase breaks mapping | §3 aligned-natural + misalignment judge category |
| Listening | No comprehension measure | §1, §8.1 probes, flags, A/B |
| Listening | Ungrounded band; gap in wrong place; rate tracking | §5.3 syllable band, §6 post-Spanish gap, fixed rate |
| Speech | Unvalidated prosodic cues | §5.1 minimal score, ablation-gated additions |
| Speech | Diarization as hard boundary; overlap | §5.3 finite cost, backchannel folding, overlap heuristic |
| Speech | DP infeasibility | §5.3 soft constraints, always-legal cuts, fallback metric |
| Speech | Clicks/drift from MP3 re-encode | §6 PCM pipeline, fades, VAD snap |
| Speech | Short-clip loudness | §6 whole-track measure + static gain |
| Speech / Feasibility | Stitching vs v3; speed range | §6 Flash + text stitching; v3 separate; ±15 % clamp |
| Translation | Chunk ≠ thought | §5.3 incomplete-unit cost, §5.4 joint loop, leakage rule |
| Translation | ASR errors → confident wrong primes | §4 confidence, nonsense flags, second-ASR check |
| Translation | Underspecified fidelity; refusal path | §3 contract, refusal → mode N, tracked rates |
| Translation | Unvalidated judge | §8.3 MQM spans, few-shot, both orders, calibration gate |
| Translation / Feasibility | Context cost | §5.2 windows, §5.4 batched rolling window, §9 |
| Feasibility | Cost understated | §9 |
| Feasibility | No integration point | §7 |
| Feasibility | Subtitled videos lack word timings | §4 always Scribe |
| Feasibility | No caching | §7 layered cache, §8.2 offline tuning |
| Practitioner | Fixed pattern | §2 |
| Practitioner | Ignores lemma engine | §2 policy, too-hard flag |
| Practitioner | No outcome metric; learner can't mark gold | §1, §8.1, §8.2 native gold + user A/B |

## 12. Decisions for the user
1. After the v1 A/B: default "needs help" mode, P (EN→ES) or S (ES→EN→ES).
2. Learner level (sets syllable band, gap, prime level defaults).
3. Budget at the honest figures in §9.
4. Willingness to pay a native annotator once for the gold set (or a substitute).
