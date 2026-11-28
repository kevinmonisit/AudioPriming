# Chunking algorithm

How the Spanish is cut into chunks. Input: Scribe words with start/end times, speaker, logprob, plus punctuation, clause-end marks and multi-word-expression (MWE) spans. Output: chunk boundaries. All weights are tunable; these are the starting values.

## 1. Boundary strength after word *i*

Pause, measured against the latest end so far (robust to overlapping words):

  d_i = max(0, s_{i+1} − max_{m≤i} e_m)

Strength, clipped to [0, 1]:

  S_i = clip( 0.55·(1 − e^{−d_i/0.3}) + 0.25·p_i + 0.30·c_i + 0.10·k_i )

- p_i: punctuation after word i (sentence end 1.0, comma/colon 0.5, none 0)
- c_i: clause end after word i (1 or 0)
- k_i: discourse-marker / turn cue (1 or 0)

## 2. Cost of cutting after word *i*

  C(i) = 3·(1 − S_i)² + 2·u_i + 6·m_i + 10·ovl_i + 4·unp_i

- u_i: cut leaves a semantic unit incomplete (e.g. after a preposition or article)
- m_i: cut splits an MWE / idiom
- ovl_i: cut falls inside overlapping speech
- unp_i: cut falls inside a low-confidence span that would make the prime unwritable

Short-gap clamp: when d_i < 0.15 s, the pause term contributes nothing (avoid cutting inside fluent speech, e.g. "árbol | colgando", "morra | para").

## 3. Cost of a chunk spanning words *j..k*

Length σ is measured in **Spanish syllables**. Bands per level (min / target / max):

| Level | σ_min | σ* | σ_max |
|---|---|---|---|
| beginner | 6 | 10 | 14 |
| intermediate | 8 | 14 | 22 |
| advanced | 10 | 20 | 32 |

  L(σ) = ((σ − σ*)/(σ_max − σ_min))² + 4·((σ_min − σ)₊ + (σ − σ_max)₊)/σ*

  G(j,k) = L(σ_{j..k}) + 5·speaker_changes(j..k) + 1·(dur_{j..k} − 15 s)₊

Backchannels shorter than 0.7 s don't count as speaker changes. Another speaker's backchannel becomes its own Spanish-only chunk (mode N).

## 4. Optimal segmentation (dynamic programming)

  F(0) = 0,  F(k) = min_{j ≤ k, k−j < W} [ F(j−1) + G(j,k) + C(k) ]

Back-track the argmin. O(n·W) with W the max words per chunk. All costs are soft, so a solution always exists; chunks forced outside the band are reported as fallbacks.

## 5. Final cuts by the prime writer (D14)

This algorithm makes a **draft**. The prime writer (Opus, `priming/prompts/primes.md` → Cutting) sees each draft chunk with its syllable count and the pauses inside and after it, and may move, split or merge cuts within its batch before writing primes. `priming/tools/primes.py apply` checks that the words are unchanged and in order and that cuts fall between words. It notes chunks over σ_max, and chunks holding two sentences that are each at least σ_min − 2 syllables. A chunk the writer can't prime honestly becomes mode N.

## Rule-based cues (v1, `priming/natural_interleave/cues.py`)

Until an LLM annotation pass supplies clause ends and idiom spans, these rules fill in:

- **u_i (unfinished):** cutting after an article, preposition, conjunction, clitic, possessive or subject pronoun. A comma does not finish it ("Total, le, | le pagamos": a false start); only a sentence end does. Cutting inside a quotation short enough to fit in one chunk also counts.
- **m_i (split idiom):** a fixed phrase ("de repente", "la neta", "a cambio", …) or an immediate repetition ("acercando, acercando", "sí, sí", "bla, bla").
- **c_i (clause end):** sentence-ending punctuation; a comma or colon before a discourse marker ("pero", "total", "bueno", …); a colon before an opening quote ("me dijo: «La neta…»"); before "porque / cuando / aunque / mientras / donde", or "para" + infinitive (a purpose clause).
- **k_i (cue):** the next word is a discourse marker, or the speaker changes.
- **Speakers:** a turn shorter than 0.7 s between the same other speaker is folded in. A turn up to 3 s between the same other speaker is a backchannel: its own chunk, mode N.
- **Sounds:** laughs and moans stay with the word before them; music is dropped.

## Known test cases (`priming/natural_interleave/tests/`)

- Example 01: no cut at "árbol | colgando" (0.12 s gap); "acercando, acercando" stays together.
- Example 02: "Ajá. Sí, sí, va, no sé." is its own Spanish-only chunk; «La neta, … dinero» stays whole; no cut inside "le, le" or "traducir | oficialmente". "morra | para" turned out to be a good cut after all: "para traducir…" opens a purpose clause.
