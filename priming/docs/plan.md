# Natural Interleave Plan — v3

> **This is the November design, not what runs today.** What runs is in [pipeline.md](pipeline.md); the current plan is [PLAN.md](../../PLAN.md).
>
> | Part of this design | What became of it |
> |---|---|
> | English before Spanish, natural lines that keep the Spanish order, drafted cuts | Built |
> | Code tuned against hand-marked cuts, a native speaker's check | Replaced: Opus makes the final cuts (D14) |
> | ElevenLabs voice, web player, feed with a site | Replaced: Kokoro (D16), Apple Podcasts (D9), managing by asking (D15) |
> | Typing what you hear, the English-first or Spanish-first test | **Never built, never dropped.** Now in PLAN.md, part 5 |
> | A hint in place of the full line, repeat listens with less English, fading | **Never built, never dropped.** Now in PLAN.md as ideas |
> | A shared sheet for the whole episode | **Never built, never dropped.** Its absence caused real mistakes; a fix is in PLAN.md, part 2 |
> | Checks for giving things away and for bad audio, one voice per speaker | **Never built, never dropped.** Now in PLAN.md |
> | Second transcriber, second model as judge | Not now; PLAN.md says when |

v3 = v2 + round-2 panel fixes. Round-1 → v2 mapping is in history/plan-v2.md §11; round-2 → v3 mapping is in §11 below.

## 1. Purpose and success metric
audioPrime turns native Spanish audio into study audio for an English-speaking learner. The English exists to make the **Spanish** comprehensible *while the learner is still processing the Spanish* — not to replace it.

**Primary metric (learner outcome):** objective **probe dictation accuracy** (§8.1) on unprimed Spanish that is (a) chosen independently of the priming policy, (b) stratified by lemma density, and (c) partly never heard before — trending up over weeks. A 1–5 self-rating is reported next to it, never instead of it.
**Secondary:** in-listening flag rates trending down.
Artifact metrics (§8.2–8.4) are guardrails, never the goal.

## 2. Presentation policy
Modes:
- **P — Prime-first:** EN → ES (the user's original vision; first-class).
- **S — Sandwich:** ES → EN → ES (the replay is the *identical* PCM slice; the post-Spanish gap precedes the English).
- **T — Test:** ES → pause → EN (deferred to v2).
- **N — None:** ES only.

**Modes switch only at block level, never per chunk.** A block is ≥ 4 chunks or a topic stretch. Each block-mode change is marked by a short earcon (used sparingly), and the narrator's role is constant within a block — so the listener always knows whether an English line glosses the Spanish just heard or the Spanish about to play. Within a block, chunks the policy deems easy are N (Spanish only), which doesn't break pairing. Per-chunk mode switching is ruled out until a blind test shows listeners pair EN/ES correctly.

**Policy (in v1, crude on purpose):** block mode from block-average unknown-lemma density (`lemma_analyzer.py`, simplemma lemmas spot-checked on gold clips) + the user's past flags; within-block "easy → N" by per-chunk density threshold; **fade:** the share of N rises by a fixed step each week and on each repeat pass. **Known-word list grows** from probe chunks dictated correctly, chunks marked understood, and Anki reviews. Files whose density is too high are flagged "too hard" instead of over-primed.

**Default P vs S is decided by evidence, not assertion** (§8.1 A/B): scored on *transfer* to new, unprimed, difficulty-matched Spanish and on a delayed Spanish-only re-listen — not on preference. If P wins on that measure, P is the default.

## 3. Prime level and the prime contract
Prime level per chunk: **none / gist / aligned**. **Gist words are chosen with the lemma analyzer to exclude the learner's target unknown lemmas** — the gist frames the chunk without handing over the words the learner should get from the Spanish.

**Aligned-natural rendering:** idiomatic English that keeps the Spanish order of information and its anchors (names, numbers, cognates, key content words). Idioms by meaning, in place ("me da igual lo que digan" → "I don't care what they say").
**Priority order (in prompt and judge rubric): fidelity > natural English grammar > alignment.** Reordering forced by English grammar (post-verbal subjects "Llegó tu hermano", gustar-type verbs, "se le olvidó", dropped subject pronouns) is never a misalignment error.

**Contract:**
- Allowed: drop fillers/false starts; compress; idiom → English equivalent; grammar-forced reordering.
- Forbidden: adding facts; explaining references; softening/removing profanity; resolving ambiguity the speaker left open; **leakage** (content only in later chunks).
- **Sarcasm/irony:** because v1's narrator is flat, a short bracketed cue (e.g. "[sarcastic]") is required whenever tone reverses or changes the meaning.
- Keep tú/usted and register distinctions visible in word choice.
- Low-confidence or cross-ASR-disputed spans (§4) → gist or none, never invented specifics.
- **Refusals** → the chunk becomes N and is logged (no silent placeholder). Profanity-preservation and refusal rates tracked.
- Delivery slightly flatter than the source; narrator timbre clearly distinct from the source speakers.

**Batch integrity:** primes are produced as structured output keyed by chunk ID, each echoing its Spanish chunk; code verifies the echo matches and rejects drifted batches. The leakage check runs on **every** chunk (code-side, n-gram/entity overlap with later chunks), not just the judge's sample.

## 4. Transcription and robustness
- Natural mode always transcribes with Scribe v2 (≈ $0.20/hr) with `diarize`, word timestamps, `tag_audio_events`; existing subtitles are only an LLM hint.
- Raw Scribe JSON persisted permanently; gold labels stored as **word indices**.
- **Verify, before building on it, that Scribe returns per-word logprobs.** If it does, confidence flows through every layer; if not, the confidence signal is the cross-ASR check below plus Layer-2 "nonsense span" flags — never a silent no-op.
- **Cross-ASR check on every Natural-mode file in v1:** local Whisper (no API cost) via `scripts/asr_crosscheck.py`, outside the packaged app (the user runs from source; bundling torch/ctranslate2 into the PyInstaller build is deferred). Word-level disagreement spans lower the prime level (§3).

## 5. Segmentation (joint with prime writing)

### 5.1 Boundary score (v1 minimal)
Every inter-word gap is a candidate. Score = Scribe gap + Silero VAD (ONNX) speech-off inside the gap + punctuation + Layer-2 marks. Pitch reset, lengthening, breath, Demucs: deferred, each added only if ablation vs gold improves agreement. **Per-file fallback rate** is tracked; a high rate (e.g. VAD marking a music bed as speech) is the trigger to bring Demucs forward.

### 5.2 Layer 2 — linguistic annotation
LLM over ~5-minute overlapping windows; spans as word-index ranges verified by code. Marks: clause boundaries; semantic-unit completeness; MWEs/idioms (soft cost, unioned with a curated per-dialect lexicon); discourse markers ("o sea", "pues", "bueno", "che") as **preferred** cuts; false starts/fillers (never primed); per-speaker dialect and register.

### 5.3 DP — all constraints soft
> **Exact formulas and weights: [chunking.md](chunking.md).** This section describes the ingredients.

Segment cost = syllable-band penalty (level: beginner ≈ 8–12 syllables, advanced ≈ full clause) + weak-boundary penalty + incomplete-semantic-unit penalty + MWE-split penalty + speaker-change crossing (large, finite).
- Backchannels < 0.7 s fold into the surrounding chunk.
- **Overlap:** words from different speakers whose timestamps overlap, or rapid alternation with near-zero gaps → uncuttable region. (pyannote OSD deferred.)
- Any word gap is always a legal cut at steep cost → a feasible path always exists; rapid exchanges may become one multi-speaker chunk with one summarizing prime. Fallback rate reported.

### 5.4 Joint loop
Primes in batches of ~25 chunks, rolling ±10-chunk window + cached episode glossary. The writer may mark a chunk **unprimeable** → that boundary's cost rises and the DP re-runs **locally, capped at 2 iterations per batch, never crossing into the next batch**; still unprimeable → N or a connective gist ("…and then when I got there—").

## 6. Voice and assembly
- **v1 voice:** one consistent English narrator, ElevenLabs Flash v2.5 with `previous_text`/`next_text` (**verify Flash accepts these before building**; if not, no stitching in v1). Per-speaker voices and v3 delivery tags: later, separate experiment (v3 has no stitching).
- **Rate:** fixed comfortable rate by level; `speed` only as a ±15 % clamp; fast Spanish → shorter primes.
- **Timing:** ~300 ms before Spanish; **post-Spanish gap** level-dependent, default 500–800 ms.
- **Cuts (PCM, encode once):** chunk **end** snaps to VAD speech-off + 50–80 ms; chunk **start** snaps to VAD speech-on − 80–120 ms (protects plosive/unvoiced onsets); forced 0 ms cuts search ±40 ms for the lowest-energy point / zero crossing with a 5–10 ms fade; otherwise 10–30 ms raised-cosine fades. Under a continuing music bed, crossfade and lay a low-level copy of the source's room tone / bed under the prime so the music doesn't drop out.
- **Loudness:** measure the whole Spanish track once, leave slices untouched; TTS clips get a static gain from speech-gated loudness.

## 7. Integration into the existing code
- New "Natural interleave" mode; current mode untouched.
- `segments.json` per video: word span, src cut start/end, speaker(s), block id, mode, prime level, prime text, voice, flags, **and a timing map** (each chunk's EN / ES / gap offsets in the final file) so player flags resolve to chunk IDs.
- New `interleave_segments()` reusing `audio.py` helpers; bypasses `merge_to_sentences`, `_collapse_short_segments`, SRT validators.
- Layered cache in its own namespace, each keyed by inputs + code/prompt version: Scribe JSON → features → Layer-2 → segmentation (weights) → primes (chunk words + window + model + prompt v) → TTS (text + neighbours + voice + model + settings). A/B variants get their own keys.
- ElevenLabs concurrency semaphore + 429 backoff; Scribe async for long files. Fix stale `TTS_ENGINE_COST_PER_1M` ElevenLabs entry.

## 8. Verification

### 8.1 Learner-side (primary)
- **Player:** a local web page (works on desktop and on the phone over the home network) that plays the rendered file and reads `segments.json`; one-tap flags (didn't get it / bad cut / bad prime / too long) and replays logged to chunk IDs via the timing map. Podcast-feed delivery later.
- **Probes:** every session includes unprimed probe stretches **drawn independently of the policy**, stratified by lemma density, with a share from never-heard material. **Every probe ends with a one-phrase dictation** (typed), auto-scored locally by WER against the Scribe words; plus a 1–5 self-rating.
- **A/B (P vs S, prime level, gaps):** several passages per arm, order counterbalanced across sessions. Scored on (1) dictation on **new difficulty-matched unprimed Spanish** right after each block and (2) a **delayed Spanish-only re-listen** (later that session or next day). Preference is a tie-breaker only.
- **Prime rating protocol (for judge calibration):** a random sample of primes, rated by the user on a 3-point scale (good / ok / wrong) in the player, until ≥ 150 are rated.

### 8.2 Segmentation (offline, $0 per tuning cycle)
- **v1 gold:** the LLM proposes boundaries on 5–10 clips (incl. stress cases), the user corrects them in a simple review page, plus the user's "which cut sounds better" A/B picks. Stored as word indices.
- **v1.1 gold:** a one-time paid native-speaker annotation validates/replaces the v1 gold.
- Metrics: boundary F1, idiom splits, speaker crossings, fallback rate, band hit rate, leakage rate. Weights tuned by re-running only the DP; audio rendered only for improved candidates.

### 8.3 Prime quality (independent judge; report-only until calibrated)
Different-provider judge marks MQM error spans: mistranslation, addition, omission, leakage, register shift, profanity shift, *unforced* misalignment, missing sarcasm cue. Few-shot dialect examples; pairwise in both orders. Gates only on categories, and drives regeneration only after agreement with the §8.1 rating protocol (Kendall τ / κ) is acceptable; re-checked on prompt changes.

### 8.4 Audio
Whisper WER of each English clip vs its prime (clips ≥ 6 words); short gist clips are gated on truncation/empty-output checks instead. Seam click detector; measured gaps vs targets; TTS-vs-Spanish loudness delta; VAD-measured clipped speech at chunk edges. UTMOS dropped.

## 9. Cost (list prices)
Per audio hour: Scribe ≈ $0.20; TTS ≈ $2 (Flash) / ≈ $4 (v2/v3) + 10–20 % regeneration; LLM ≈ $0.5–1.5; Whisper cross-check $0 (local compute). **≈ $3–4.5/hr on Flash.** At ~1 h/day that's ≈ $100–135/month, so v1 leans on **repeat passes of the same episode** (TTS cached → near-free) rather than always generating new content. Tuning cycles ≈ $0.

## 10. Phasing
- **v1a — tests the core hypothesis:** Scribe (+ logprob check) → minimal boundary score + Layer 2 → soft DP → joint batched primes with contract and integrity checks → Flash narrator → PCM assembly + timing map → `segments.json` → web player with flags, probes + dictation, rating protocol; block-level P/S/N with the crude policy and weekly fade; offline segmentation metrics on LLM-proposed/user-corrected gold; Whisper cross-check script. Content: single-speaker podcasts first, then two-person interviews.
- **v1b (dev scripts under `scripts/`, not in the app):** A/B harness, seam/Whisper-clip checks, judge report.
- **v1.1:** native-speaker gold set.
- **v2 (each gated by evidence):** extra prosodic cues (ablation), Demucs, pyannote overlap, per-speaker voices / v3, judge-driven regeneration, repeat-pass episode generator, flagged chunks → Anki + spaced resurfacing, podcast feed, mode T, street interviews.

## 11. Round-2 issues → resolution
| Reviewer | Issue | Resolved in |
|---|---|---|
| Listening (blocker) | Per-chunk mode switching breaks EN/ES pairing | §2 block-level modes + earcon; per-chunk switching ruled out pending blind test |
| Listening | A/B biased toward P (preference, same-passage probe) | §2, §8.1 transfer + delayed re-listen scoring |
| Listening | Probes confounded with policy; self-rating unreliable | §1, §8.1 independent stratified probes, dictation every probe |
| Feasibility (blocker) | v1 too big; native gold on critical path; Whisper in app; missing timing map | §10 v1a/v1b/v1.1; §8.2 user-corrected gold; §4 script outside app; §7 timing map |
| Feasibility | DP re-run cascade; A/B cache keys; Flash stitching unverified | §5.4 cap; §7; §6 verify |
| Translation | Cross-ASR only on flagged chunks; logprobs may not exist | §4 every file + verify logprobs |
| Translation | No rating protocol for calibration | §8.1, §8.3 |
| Translation | Alignment vs naturalness priority | §3 priority order; judge counts only unforced misalignment |
| Translation | Sarcasm with a flat narrator; batch drift; gist gives away hard words | §3 cue, echo check, lemma-aware gist |
| Practitioner | Policy/fade not explicit in v1; known-word growth; phone use; cost habit; probe rotation | §2, §8.1 web player, §9 repeat passes, §8.1 never-heard probes |
| Speech | Start-cut snapping, forced cuts, VAD under music, bed dropout, short-clip WER, identical replay, overlap timestamps | §6, §5.1, §8.4, §2, §5.3 |

## 12. Decisions for the user
1. After the v1 A/B: default "needs help" mode, P (EN→ES) or S (ES→EN→ES).
2. Learner level (sets syllable band, gaps, prime-level defaults).
3. Budget at ≈ $3–4.5 per audio hour (≈ $100–135/month at 1 h/day, less with repeat passes).
4. Whether to pay a native annotator once for the v1.1 gold set.

## 13. Pre-build refinements (round-3 non-blocking items, all reviewers PASS on v3)
Pin these down before coding; none changes the design.
- **Cross-ASR integration (§4):** a pipeline stage between Scribe and Layer 2. Runs in-process if the optional Whisper dependency imports (prefer mlx-whisper turbo on Apple Silicon; report seconds per audio hour); otherwise skipped and recorded as "no crosscheck" in `segments.json`, which forces gist on low-confidence spans. Cached by audio hash.
- **Leakage check (§3):** compare each prime against later chunks' *primes* (English↔English) plus entity/number matching against the Spanish; flag only content that is new in the later chunk. Recall-limited; the judge's leakage category is the backstop.
- **Probe scoring (§8.1):** draw probes only from spans where Scribe and Whisper agree; normalize accents, punctuation, case and fillers before WER. Allow "dictate later" (queue probe audio, score at the desk) and require typed dictation on 1–2 probes per session, not every probe.
- **Fade (§2):** each weekly step is gated on the probe-dictation trend: hold or reverse it if accuracy drops in a lemma stratum. Self-marked "understood" grows the known-word list with lower weight than correct dictations.
- **Repeat passes (§9, §10):** a minimal re-assembly with a higher N share moves into v1a. Prime and TTS cache keys must ignore block mode and fade step so passes don't re-pay.
- **Gold (§8.2):** v1 boundary proposals come from a different model/prompt than Layer 2; v1 F1 and weights tuned on it are labelled provisional and re-tuned on the v1.1 native gold.
- **Cuts (§6):** when a gap is shorter than the combined padding (≈ 200 ms), clamp both cuts to the gap's lowest-energy point / midpoint so no audio is duplicated.
- **Timing map / player (§7, §8.1):** compute offsets from PCM sample counts and account for encoder delay; serve CBR MP3, M4A or Opus (not VBR MP3) so browser seeking matches. Bind the player to the LAN with a random URL token; log flags to an append-only JSONL per video.
- **Earcon (§2):** under 300 ms, own fades, same speech-gated loudness as the TTS; user-selectable or off.
