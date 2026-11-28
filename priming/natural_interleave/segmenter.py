"""Cut a timed transcript into chunks. The math is in priming/docs/chunking.md.

Input is the item list from an ElevenLabs Scribe response (words and audio events; spacing
items removed). Output chunks refer back to those item indices, so a builder can slice audio.
"""
import math
from dataclasses import dataclass, field

from .cues import (GOOD_START, INCOMPLETE_AFTER, OPEN_QUOTES, bare, mwe_inside_cuts, opens_clause,
                   punctuation, quote_spans)
from .syllables import syllables

LEVELS = {  # (σ_min, σ*, σ_max) in Spanish syllables
    "beginner": (6, 10, 14),
    "intermediate": (8, 14, 22),
    "advanced": (10, 20, 32),
}


@dataclass
class Weights:
    pause: float = 0.55        # boundary strength terms
    pause_tau: float = 0.3
    punct: float = 0.25
    clause: float = 0.30
    cue: float = 0.10
    short_gap: float = 0.15    # pauses shorter than this count as no pause at all
    weak: float = 3.0          # cut cost terms
    incomplete: float = 2.0
    mwe: float = 6.0
    overlap: float = 10.0
    unprimeable: float = 4.0
    speaker_change: float = 5.0  # chunk cost terms
    max_dur: float = 15.0
    over_dur: float = 1.0
    backchannel_fold: float = 0.7  # turns shorter than this don't count as a speaker change
    backchannel_max: float = 3.0   # a short turn up to this long, between the same other speaker, is Spanish-only
    low_conf: float = 0.5
    max_words: int = 80


@dataclass
class Unit:
    """One spoken word, with any punctuation-only tokens and sound events glued on."""
    text: str
    start: float
    end: float
    speaker: str | None
    conf: float
    i0: int
    i1: int
    syl: int = 0


@dataclass
class Chunk:
    i0: int
    i1: int
    text: str
    start: float
    end: float
    syllables: int
    speaker: str | None
    mode: str = "P"
    fallback: bool = False
    cut_strength: float = 0.0  # S_i of the boundary that ends this chunk
    notes: list = field(default_factory=list)


def units_from_items(items: list[dict], lo: int = 0, hi: int | None = None) -> list[Unit]:
    """Group Scribe items[lo..hi] into word units. Music events are dropped; other events
    (laughs, moans) and lone punctuation stick to the word before them."""
    hi = len(items) - 1 if hi is None else hi
    units: list[Unit] = []
    for k in range(lo, hi + 1):
        it = items[k]
        is_punct = it["type"] == "word" and not bare(it["text"])
        if it["type"] == "audio_event" or is_punct:
            if "música" in it["text"].lower() or not units:
                continue
            u = units[-1]
            if is_punct:
                u.text += it["text"]
            u.i1 = k
            continue
        conf = math.exp(it["logprob"]) if it.get("logprob") is not None else 1.0
        units.append(Unit(it["text"], it["start"], it["end"], it.get("speaker_id"), conf, k, k))
    for u in units:
        u.syl = syllables(u.text)
    return units


def fold_short_turns(units: list[Unit], w: Weights) -> list[bool]:
    """Relabel very short turns to the surrounding speaker; return which units start a
    Spanish-only backchannel turn region (short turn between the same other speaker)."""
    n = len(units)
    turns, s = [], 0
    for k in range(1, n + 1):
        if k == n or units[k].speaker != units[s].speaker:
            turns.append((s, k - 1))
            s = k
    backchannel = [False] * n
    for t, (a, b) in enumerate(turns):
        if 0 < t < len(turns) - 1:
            prev_sp, next_sp = units[turns[t - 1][0]].speaker, units[turns[t + 1][0]].speaker
            dur = units[b].end - units[a].start
            if prev_sp == next_sp and prev_sp != units[a].speaker:
                if dur < w.backchannel_fold:
                    for k in range(a, b + 1):
                        units[k].speaker = prev_sp
                elif dur <= w.backchannel_max:
                    for k in range(a, b + 1):
                        backchannel[k] = True
    return backchannel


def boundary(units: list[Unit], w: Weights, marks: dict, band: tuple[int, int, int]) -> tuple[list[float], list[float]]:
    """Boundary strength S_i and cut cost C(i) after each unit i (C of the last unit is 0)."""
    n = len(units)
    mwe = mwe_inside_cuts([u.text for u in units]) | set(marks.get("mwe_inside", ()))
    clause_marks = set(marks.get("clause_end", ()))
    # cuts inside a short quotation (one that fits in a chunk) leave the quote hanging
    in_quote = {i for a, b in quote_spans([u.text for u in units])
                if sum(u.syl for u in units[a:b + 1]) <= band[2] for i in range(a, b)}
    latest_end, S, C = -1e9, [], []
    for i in range(n):
        latest_end = max(latest_end, units[i].end)
        if i == n - 1:
            S.append(1.0), C.append(0.0)
            continue
        nxt = units[i + 1]
        d = max(0.0, nxt.start - latest_end)
        pause = 0.0 if d < w.short_gap else 1 - math.exp(-d / w.pause_tau)
        p = punctuation(units[i].text)
        nxt_word = bare(nxt.text)
        quote_opens = p > 0 and nxt.text[:1] in OPEN_QUOTES        # dijo: «La neta…»
        c = 1.0 if (p == 1.0 or i in clause_marks or quote_opens or (p > 0 and nxt_word in GOOD_START)
                    or opens_clause([u.text for u in units[i + 1:i + 3]])) else 0.0
        k = 1.0 if (nxt_word in GOOD_START or nxt.speaker != units[i].speaker) else 0.0
        s = min(1.0, max(0.0, w.pause * pause + w.punct * p + w.clause * c + w.cue * k))
        # a comma doesn't finish "le," (false start) — only a sentence end does
        u = 1.0 if (p < 1.0 and bare(units[i].text) in INCOMPLETE_AFTER) or i in in_quote else 0.0
        m = 1.0 if i in mwe else 0.0
        ovl = 1.0 if (units[i].end > nxt.start + 0.05 and units[i].speaker != nxt.speaker) else 0.0
        unp = 1.0 if (units[i].conf < w.low_conf and nxt.conf < w.low_conf) else 0.0
        cost = w.weak * (1 - s) ** 2 + w.incomplete * u + w.mwe * m + w.overlap * ovl + w.unprimeable * unp
        cost += marks.get("extra_cut_cost", {}).get(i, 0.0)
        S.append(s), C.append(cost)
    return S, C


def length_penalty(sigma: int, band: tuple[int, int, int]) -> float:
    lo, target, hi = band
    return ((sigma - target) / (hi - lo)) ** 2 + 4 * (max(0, lo - sigma) + max(0, sigma - hi)) / target


def segment(items: list[dict], level: str = "intermediate", lo: int = 0, hi: int | None = None,
            marks: dict | None = None, weights: Weights | None = None) -> list[Chunk]:
    """Optimal chunking of items[lo..hi] (Scribe item indices, spacing removed).

    marks (optional, e.g. from an LLM pass), keyed by unit index:
      clause_end: indices of units that end a clause
      mwe_inside: indices whose following cut would split an idiom
      extra_cut_cost: {index: cost} to discourage specific cuts (joint loop with the prime writer)
    """
    w = weights or Weights()
    band = LEVELS[level]
    units = units_from_items(items, lo, hi)
    n = len(units)
    if n == 0:
        return []
    backchannel = fold_short_turns(units, w)
    S, C = boundary(units, w, marks or {}, band)

    syl_prefix = [0]
    for u in units:
        syl_prefix.append(syl_prefix[-1] + u.syl)
    change_prefix = [0, 0]
    for t in range(1, n):
        change_prefix.append(change_prefix[-1] + (units[t].speaker != units[t - 1].speaker))

    def chunk_cost(j: int, k: int) -> float:  # units j..k inclusive
        sigma = syl_prefix[k + 1] - syl_prefix[j]
        changes = change_prefix[k + 1] - change_prefix[j + 1]
        dur = units[k].end - units[j].start
        return (length_penalty(sigma, band) + w.speaker_change * changes
                + w.over_dur * max(0.0, dur - w.max_dur))

    F = [0.0] + [math.inf] * n
    back = [0] * (n + 1)
    for k in range(1, n + 1):          # F[k]: best cost for units[0..k-1]
        for j in range(max(0, k - w.max_words), k):
            f = F[j] + chunk_cost(j, k - 1) + C[k - 1]
            if f < F[k]:
                F[k], back[k] = f, j
    cuts, k = [], n
    while k > 0:
        cuts.append((back[k], k - 1))
        k = back[k]
    cuts.reverse()

    chunks = []
    for j, k in cuts:
        us = units[j:k + 1]
        sigma = syl_prefix[k + 1] - syl_prefix[j]
        speakers = [u.speaker for u in us]
        main = max(set(speakers), key=speakers.count)
        mode = "N" if all(backchannel[t] for t in range(j, k + 1)) else "P"
        chunks.append(Chunk(
            i0=us[0].i0, i1=us[-1].i1, text=" ".join(u.text for u in us), start=us[0].start, end=us[-1].end,
            syllables=sigma, speaker=main, mode=mode,
            fallback=mode == "P" and not (band[0] <= sigma <= band[2]), cut_strength=round(S[k], 2)))
    return chunks
