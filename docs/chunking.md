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

## 5. Joint loop with the prime writer

If the prime writer marks a chunk unprimeable, re-run the DP locally around it with that boundary penalized. At most 2 retries, then fall back to mode N for that chunk.

## Known test cases

- Example 01, chunks 3/4 ("árbol | colgando"): 0.12 s gap. Should merge; the real pause (0.62 s) is after "tela".
- Example 02, chunks 7/8 ("morra | para"): no pause. Should not cut there.
