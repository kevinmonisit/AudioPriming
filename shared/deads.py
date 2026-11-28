"""Remove inserted ads from a podcast download by comparing it with a second download of the same episode.

Usage:
  .venv/bin/python shared/deads.py work/<slug> --download          fetch a second copy (plain request), then remove ads
  .venv/bin/python shared/deads.py work/<slug> --copy2 other.mp3   use a second copy you already have
  ... --also-cut 0:00-0:20 [--also-cut ...]                       also remove these stretches (copy-1 time), after you looked at ads.json

Hosts insert ads per download: the episode itself is the same in both copies, the ads differ. In plain words:

 1. Both copies are decoded to 16 kHz mono and their real lengths counted from the samples.
 2. Each gets "landmarks": pairs of strong spectral peaks (like Shazam). Hashes that occur more than 3 times
    inside one copy (theme music, jingles) are ignored.
 3. Matching hashes vote for a time offset (copy 2 time minus copy 1 time). A stretch of shared audio is a run of
    votes with one constant offset, at least 10 s long. After an ad of a different length the offset jumps.
 4. From all runs, dynamic programming picks the chain (increasing in BOTH copies) that covers the most shared
    time, so a repeated theme can't pull the alignment backwards.
 5. Each chosen run's offset is refined to one sample (cross-correlation), then its edges are walked outward
    block by block (25 ms) while the two copies' waveforms still agree.
 6. What lies between two shared runs is an ad only if it holds at least 1 s of non-silent audio that matches
    nothing. Silence that matches nowhere is "unknown": it is kept (a pause at the same offset on both sides is
    simply part of the episode). Where the other copy also has a stretch there, it must be non-silent too.
 7. Each cut is moved to the quietest point, but only inside the margin between the last shared audio and the
    first ad audio, then given a 15 ms fade.
 8. Checks: the kept length (and the length of the decoded clean file) must equal the feed's length within 3 s,
    and in every kept minute at least 85 % of the non-silent audio must be matched in the other copy. If not,
    nothing is written except ads.json: it lists candidates (shared stretches next to cut points or the file's
    start or end that could be the same ad in both copies, silent stretches nobody could explain, poorly
    matched minutes) for you to decide, and exit code 2.

Writes (in the work folder): clean.mp3, source.mp3 pointing to it (re-cut from clean.mp3 if there is a clip, whose
times then refer to the ad-free timeline), ads.json. full.mp3 and copy2.mp3 are never changed.
Exit codes: 0 clean file written; 2 you must decide; 3 the two copies are identical; 4 can't be checked
(the feed gives no length); 5 the copies share too little audio to align.
"""
import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import MP3_ARGS, decoded_seconds, ffmpeg_path, reencode_mp3  # noqa: E402

UA = {"User-Agent": "audioPrime-natural/1.0"}
SR = 16000
HOP, NFFT = 256, 512                 # spectrogram: 16 ms steps, 32 ms windows
FB0, FB1 = 4, 200                    # frequency bins used (125 Hz to 6.2 kHz)
PEAK_T, PEAK_F = 4, 10               # a peak is the maximum of +-4 frames, +-10 bins
PEAKS_PER_SEC = 30
FAN, MAXDT, MAXDF = 6, 40, 40        # pair each peak with up to 6 following peaks
MAX_REPEAT = 3                       # hashes more frequent than this within one copy are ignored
MIN_VOTES, MIN_RUN_S, MIN_DENSITY, RUN_GAP_S = 20, 10.0, 2.0, 4.0
BL = 400                             # 25 ms blocks
CORR_OK = 0.5                        # block correlation that counts as "the same audio"
SIL_RMS = 10 ** (-50 / 20)           # below -50 dBFS a block is silent
MIN_AD_S = 1.0                       # an ad has at least this much non-silent unmatched audio
LEN_TOL_S = 3.0
MIN_DENSITY_PER_MIN = 0.85
FADE_S = 0.015
IDENTICAL_EXIT, CHECK_EXIT, UNCHECKED_EXIT, NOALIGN_EXIT = 3, 2, 4, 5


def mmss(s: float) -> str:
    s = int(round(s))
    return f"{s // 60}:{s % 60:02d}"


# ---- decoding and fingerprints ---------------------------------------------------------------
def decode(path) -> np.ndarray:
    raw = subprocess.run([ffmpeg_path(), "-v", "error", "-nostdin", "-i", str(path), "-vn", "-ac", "1",
                          "-ar", str(SR), "-f", "f32le", "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype="<f4").copy()


def _dilate(a: np.ndarray, r: int, axis: int) -> np.ndarray:
    out = a.copy()
    for k in range(1, r + 1):
        s0, s1 = [slice(None)] * 2, [slice(None)] * 2
        s0[axis], s1[axis] = slice(k, None), slice(None, -k)
        np.maximum(out[tuple(s0)], a[tuple(s1)], out=out[tuple(s0)])
        s0[axis], s1[axis] = slice(None, -k), slice(k, None)
        np.maximum(out[tuple(s0)], a[tuple(s1)], out=out[tuple(s0)])
    return out


def find_peaks(x: np.ndarray, chunk: int = 4000):
    """Strong local spectral peaks as (frame, bin) arrays, at most PEAKS_PER_SEC per second."""
    nfr = 1 + (len(x) - NFFT) // HOP
    win = np.hanning(NFFT).astype(np.float32)
    ts, fs, ls = [], [], []
    for c0 in range(0, max(nfr, 0), chunk):
        c1 = min(nfr, c0 + chunk)
        lo, hi = max(0, c0 - PEAK_T), min(nfr, c1 + PEAK_T)
        fr = sliding_window_view(x[lo * HOP:(hi - 1) * HOP + NFFT], NFFT)[::HOP]
        rms = np.sqrt((fr ** 2).mean(1))
        L = 20 * np.log10(np.abs(np.fft.rfft(fr * win, axis=1))[:, FB0:FB1] + 1e-3)
        m = _dilate(_dilate(L, PEAK_T, 0), PEAK_F, 1)
        ok = (L == m) & (L > np.median(L, axis=1, keepdims=True) + 15) & (rms[:, None] > SIL_RMS)
        ti, fi = np.nonzero(ok)
        ti = ti + lo
        keep = (ti >= c0) & (ti < c1)
        ts.append(ti[keep]); fs.append(fi[keep]); ls.append(L[ti[keep] - lo, fi[keep]])
    if not ts:
        return np.zeros(0, np.int64), np.zeros(0, np.int64)
    t, f, l = (np.concatenate(v).astype(np.int64 if v is not ls else np.float64) for v in (ts, fs, ls))
    sec = t // int(SR / HOP)                                  # keep the strongest peaks of every second
    order = np.lexsort((-l, sec))
    s_sorted = sec[order]
    first = np.r_[0, np.nonzero(np.diff(s_sorted))[0] + 1]
    rank = np.arange(len(order)) - np.repeat(first, np.diff(np.r_[first, len(order)]))
    keep = order[rank < PEAKS_PER_SEC]
    o = np.lexsort((f[keep], t[keep]))
    return t[keep][o], f[keep][o]


def landmarks(x: np.ndarray):
    """Landmark hashes (peak pairs) and the frame of each one's first peak."""
    t, f = find_peaks(x)
    hs, ts = [], []
    for k in range(1, FAN + 1):
        if len(t) <= k:
            break
        dt, df = t[k:] - t[:-k], f[k:] - f[:-k]
        i = np.nonzero((dt >= 1) & (dt <= MAXDT) & (np.abs(df) <= MAXDF))[0]
        hs.append((f[i] * (2 * MAXDF + 1) + df[i] + MAXDF) * MAXDT + dt[i] - 1)
        ts.append(t[i])
    if not hs:
        return np.zeros(0, np.int64), np.zeros(0, np.int64)
    return np.concatenate(hs), np.concatenate(ts)


def _drop_frequent(h, t):
    _, inv, cnt = np.unique(h, return_inverse=True, return_counts=True)
    keep = cnt[inv] <= MAX_REPEAT
    return h[keep], t[keep]


def match_landmarks(hA, tA, hB, tB):
    """Frames (in A, in B) of every pair of equal hashes, repeated hashes excluded."""
    hA, tA = _drop_frequent(hA, tA)
    hB, tB = _drop_frequent(hB, tB)
    o = np.argsort(hB, kind="stable")
    hB, tB = hB[o], tB[o]
    lo, hi = np.searchsorted(hB, hA, "left"), np.searchsorted(hB, hA, "right")
    n = hi - lo
    ia = np.repeat(np.arange(len(hA)), n)
    ib = np.arange(n.sum()) - np.repeat(np.cumsum(n) - n, n) + np.repeat(lo, n)
    return tA[ia], tB[ib]


# ---- runs of shared audio ----------------------------------------------------------------------
def find_runs(ta, tb):
    """Candidate stretches of shared audio: (a0, a1, offset) in samples, offset = B sample - A sample."""
    if len(ta) == 0:
        return []
    d = tb - ta
    dmin = int(d.min())
    cnt = np.bincount(d - dmin)
    sm = cnt.copy()
    sm[1:] += cnt[:-1]
    sm[:-1] += cnt[1:]
    mx = sm.copy()
    for k in (1, 2, 3):
        np.maximum(mx[k:], sm[:-k], out=mx[k:])
        np.maximum(mx[:-k], sm[k:], out=mx[:-k])
    peaks = [int(i) for i in np.nonzero((sm == mx) & (sm >= MIN_VOTES))[0]]
    peaks.sort(key=lambda i: -sm[i])
    taken, runs = [], []
    fps = SR / HOP
    for i in peaks[:300]:
        if any(abs(i - j) <= 3 for j in taken):
            continue
        taken.append(i)
        d0 = i + dmin
        times = np.unique(ta[np.abs(d - d0) <= 1])
        cuts = np.r_[0, np.nonzero(np.diff(times) > RUN_GAP_S * fps)[0] + 1, len(times)]
        for p, q in zip(cuts[:-1], cuts[1:]):
            piece = times[p:q]
            span = (piece[-1] - piece[0]) / fps
            if span >= MIN_RUN_S and len(piece) / span >= MIN_DENSITY:
                runs.append((int(piece[0]) * HOP, int(piece[-1]) * HOP + NFFT, d0 * HOP))
    return runs


def best_chain(runs):
    """The chain of runs, increasing in both copies, that covers the most shared time (dynamic programming)."""
    runs = sorted(runs)
    best, prev = [], []
    for i, (a0, a1, d) in enumerate(runs):
        w, bj = a1 - a0, -1
        score = w
        for j in range(i):
            b0, b1, e = runs[j]
            if b1 <= a0 and b1 + e <= a0 + d and best[j] + w > score:
                score, bj = best[j] + w, j
        best.append(score)
        prev.append(bj)
    if not runs:
        return []
    i, chain = int(np.argmax(best)), []
    while i >= 0:
        chain.append(runs[i])
        i = prev[i]
    return chain[::-1]


# ---- waveform level: offsets, edges, silence -----------------------------------------------------
def block_rms(x):
    n = len(x) // BL
    return np.sqrt((x[:n * BL].reshape(n, BL).astype(np.float64) ** 2).mean(1))


def block_corr(a, b, d, nb0, nb1):
    """Correlation of A's blocks nb0..nb1 with B shifted by d samples."""
    n = nb1 - nb0
    if n <= 0:
        return np.zeros(0)
    A = a[nb0 * BL:nb1 * BL].reshape(n, BL).astype(np.float64)
    B = b[nb0 * BL + d:nb1 * BL + d].reshape(n, BL).astype(np.float64)
    return (A * B).sum(1) / (np.sqrt((A * A).sum(1) * (B * B).sum(1)) + 1e-9)


def refine_offset(a, b, a0, a1, d0, lag=700, win=SR, count=6):
    """The offset to the exact sample: sum the cross-correlation of a few loud windows inside the run."""
    total = None
    for s in np.linspace(a0, max(a0, a1 - win), count).astype(int):
        if s < 0 or s + win > len(a) or s + d0 - lag < 0 or s + d0 + win + lag > len(b):
            continue
        sa, sb = a[s:s + win].astype(np.float64), b[s + d0 - lag:s + d0 + win + lag].astype(np.float64)
        n = 1 << int(np.ceil(np.log2(len(sb) + win)))
        c = np.fft.irfft(np.fft.rfft(sb, n) * np.conj(np.fft.rfft(sa, n)), n)[:2 * lag + 1]
        total = c if total is None else total + c
    return d0 if total is None else d0 + int(np.argmax(total)) - lag


def extend(a, b, sil, lo, hi, a0, a1, d):
    """Walk a run's edges outward while the copies still agree; silent blocks neither help nor stop the walk."""
    lo, hi = max(lo, -d, 0), min(hi, len(b) - d, len(a))
    nb0, nb1 = -(-lo // BL), hi // BL
    corr = block_corr(a, b, d, nb0, nb1)
    s0, s1 = max(nb0, -(-a0 // BL)), min(nb1, a1 // BL)

    def walk(rng, last):
        fails = 0
        for i in rng:
            if sil[i]:
                continue
            if corr[i - nb0] >= CORR_OK:
                last, fails = i, 0
            else:
                fails += 1
                if fails >= 3:
                    break
        return last

    left = walk(range(s0 - 1, nb0 - 1, -1), s0)
    right = walk(range(s1, nb1), s1 - 1) + 1 if s1 < nb1 else s1
    return left * BL, max(right, s1) * BL


def quietest(x, s, e):
    """Sample of the quietest 10 ms in x[s:e] (the middle of a flat quiet stretch)."""
    w = 160
    if e - s <= w:
        return (s + e) // 2
    c = np.concatenate([[0.0], np.cumsum(x[s:e].astype(np.float64) ** 2)])
    m = c[w:] - c[:-w]
    idx = np.nonzero(m <= m.min() * 1.0001 + 1e-12)[0]
    return s + int(idx[len(idx) // 2]) + w // 2


def align(a, b):
    """Shared stretches of A and B as dicts a0, a1 (A samples) and d (B sample = A sample + d)."""
    ha, ta = landmarks(a)
    hb, tb = landmarks(b)
    ma, mb = match_landmarks(ha, ta, hb, tb)
    chain = best_chain(find_runs(ma, mb))
    sil = block_rms(a) < SIL_RMS
    segs = [{"a0": a0, "a1": a1, "d": refine_offset(a, b, a0, a1, d)} for a0, a1, d in chain]
    for i, s in enumerate(segs):                      # extend each run toward its neighbours' seeds
        lo = chain[i - 1][1] if i else 0
        hi = chain[i + 1][0] if i + 1 < len(segs) else len(a)
        s["a0"], s["a1"] = extend(a, b, sil, lo, hi, s["a0"], s["a1"], s["d"])
    for p, s in zip(segs, segs[1:]):                  # runs that grew into each other
        if s["a0"] < p["a1"]:
            mid = (s["a0"] + p["a1"]) // 2
            p["a1"] = s["a0"] = mid
    return segs, sil


# ---- decisions -----------------------------------------------------------------------------------
def find_cuts(a, b, segs, sil_a):
    """Ads are the gaps between shared runs that hold non-silent audio matching nothing. Returns (cuts, unknown)."""
    sil_b = block_rms(b) < SIL_RMS
    cuts, unknown = [], []
    n = len(segs)
    for k in range(n + 1):
        g0 = segs[k - 1]["a1"] if k else 0
        g1 = segs[k]["a0"] if k < n else len(a)
        if g1 <= g0:
            continue
        b0, b1 = -(-g0 // BL), g1 // BL
        ns = np.nonzero(~sil_a[b0:b1])[0] + b0
        nonsilent = len(ns) * BL / SR
        if nonsilent < MIN_AD_S:
            if g1 - g0 >= SR:
                unknown.append({"start": g0 / SR, "end": g1 / SR, "why": "silent in copy 1, matches nowhere"})
            continue
        bg0 = segs[k - 1]["a1"] + segs[k - 1]["d"] if k else 0
        bg1 = segs[k]["a0"] + segs[k]["d"] if k < n else len(b)
        if bg1 - bg0 >= SR // 2:
            nb = np.count_nonzero(~sil_b[-(-bg0 // BL):bg1 // BL]) * BL / SR
            if nb < MIN_AD_S:
                unknown.append({"start": g0 / SR, "end": g1 / SR, "why": "copy 2 is silent there"})
                continue
        start = quietest(a, g0, int(ns[0]) * BL) if k else 0
        end = quietest(a, (int(ns[-1]) + 1) * BL, g1) if k < n else len(a)
        cuts.append({"start": start, "end": end, "method": "landmark-alignment+waveform-edge"})
    return cuts, unknown


def merge_cuts(cuts, n):
    out = []
    for c in sorted(cuts, key=lambda c: c["start"]):
        c = dict(c, start=max(0, c["start"]), end=min(n, c["end"]))
        if out and c["start"] <= out[-1]["end"]:
            out[-1]["end"] = max(out[-1]["end"], c["end"])
            out[-1]["method"] += "+" + c["method"] if c["method"] not in out[-1]["method"] else ""
        else:
            out.append(c)
    return out


def kept_ranges(cuts, n):
    out, pos = [], 0
    for c in cuts:
        if c["start"] > pos:
            out.append((pos, c["start"]))
        pos = c["end"]
    if pos < n:
        out.append((pos, n))
    return out


def match_labels(a, b, segs, sil):
    """Per block of A: 1 matched in the other copy, 2 silent, 0 non-silent and unmatched."""
    lab = np.zeros(len(sil), np.int8)
    for s in segs:
        nb0, nb1 = -(-max(s["a0"], -s["d"]) // BL), min(s["a1"], len(b) - s["d"]) // BL
        lab[nb0:nb1][block_corr(a, b, s["d"], nb0, nb1) >= CORR_OK] = 1
    lab[sil] = 2
    return lab


def density_per_minute(lab, cuts, n_samples):
    """Matched share of the non-silent kept audio in each kept minute: [(start s, end s, share), ...]."""
    cutmask = np.zeros(len(lab), bool)
    for c in cuts:
        cutmask[int(round(c["start"] / BL)):int(round(c["end"] / BL))] = True
    idx = np.nonzero(~cutmask)[0]
    per = 60 * SR // BL
    edges = list(range(0, len(idx), per))
    if len(edges) > 1 and len(idx) - edges[-1] < per // 3:
        edges.pop()
    out = []
    for i, e0 in enumerate(edges):
        e1 = edges[i + 1] if i + 1 < len(edges) else len(idx)
        w = lab[idx[e0:e1]]
        nonsil = np.count_nonzero(w != 2)
        out.append((idx[e0] * BL / SR, (idx[e1 - 1] + 1) * BL / SR, 1.0 if nonsil == 0 else float(np.count_nonzero(w == 1)) / nonsil))
    return out


def candidates(a, cuts, kept, surplus, sil, poor):
    """Stretches the user might want to cut as well: shared audio next to a cut or the file's ends that could be
    an ad present in both copies, silent stretches nobody could explain, and kept minutes that matched poorly."""
    out = []
    flags = np.r_[0, sil.astype(np.int8), 0]            # centres of silent stretches of at least 0.3 s
    quiet = [(s + e) * BL // 2 for s, e in zip(np.nonzero(np.diff(flags) == 1)[0], np.nonzero(np.diff(flags) == -1)[0])
             if (e - s) * BL >= 0.3 * SR]
    max_len = min(surplus + LEN_TOL_S, 180.0) * SR
    for s, e in kept:
        picks = []
        for side, anchor in (("after", s), ("before", e)):
            # ends at a quiet point, or exactly as long as the surplus
            lengths = [abs(q - anchor) for q in quiet if s < q < e and 5 * SR <= abs(q - anchor) <= max_len]
            for ln in lengths + [min(int(surplus * SR), e - s)]:
                if ln < 5 * SR:
                    continue
                st_, en_ = (anchor, anchor + ln) if side == "after" else (anchor - ln, anchor)
                picks.append((abs(ln / SR - surplus), {
                    "kind": "shared_stretch", "start": st_ / SR, "end": en_ / SR, "length": ln / SR,
                    "next_to": "start of a kept part" if side == "after" else "end of a kept part",
                    "fits_surplus": abs(ln / SR - surplus) <= LEN_TOL_S}))
        picks.sort(key=lambda p: p[0])
        out += [p[1] for p in picks[:4]]
    out.sort(key=lambda c: (not c["fits_surplus"], abs(c["length"] - surplus)))
    out = out[:12]
    out += [dict(kind="poorly_matched", start=s, end=e, length=e - s, share=round(sh, 3)) for s, e, sh in poor]
    return out


# ---- output ----------------------------------------------------------------------------------------
def write_clean(full: Path, kept, dst: Path, n_samples: int):
    """Cut the kept stretches out of the original file (full quality) with short fades at every cut."""
    if len(kept) == 1 and kept[0] == (0, n_samples):
        shutil.copyfile(full, dst)
        return
    parts = []
    for i, (s, e) in enumerate(kept):
        s, e = s / SR, e / SR
        f = ""
        if s > 0:
            f += f",afade=t=in:d={FADE_S}"
        if e < n_samples / SR - 1e-6:
            f += f",afade=t=out:st={max(0.0, e - s - FADE_S):.6f}:d={FADE_S}"
        parts.append(f"[0:a]atrim=start={s:.6f}:end={e:.6f},asetpts=PTS-STARTPTS{f}[s{i}]")
    graph = ";".join(parts) + ";" + "".join(f"[s{i}]" for i in range(len(kept))) + f"concat=n={len(kept)}:v=0:a=1[out]"
    subprocess.run([ffmpeg_path(), "-v", "error", "-y", "-i", str(full), "-filter_complex", graph, "-map", "[out]",
                    *MP3_ARGS, str(dst)], check=True)


def parse_time(t: str) -> float:
    parts = [float(x) for x in t.split(":")]
    return sum(v * 60 ** (len(parts) - 1 - k) for k, v in enumerate(parts))


def sha256(path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(1 << 20):
            h.update(chunk)
    return h.hexdigest()


def download_copy2(src: dict, folder: Path) -> tuple[Path, str]:
    """A plain second request for the same enclosure; returns the re-encoded copy and the raw file's hash."""
    url = (src.get("audio") or {}).get("url")
    if not url:
        raise SystemExit("This source has no podcast audio URL, so there is no second copy to download.")
    raw, copy2 = folder / "copy2.download", folder / "copy2.mp3"
    h = hashlib.sha256()
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r, raw.open("wb") as f:
        while chunk := r.read(1 << 20):
            f.write(chunk)
            h.update(chunk)
    reencode_mp3(raw, copy2)
    raw.unlink()
    return copy2, h.hexdigest()


def save(folder: Path, report: dict):
    # numpy scalars (np.bool_, np.float64) creep in from the analysis; write them as plain values
    (folder / "ads.json").write_text(json.dumps(report, ensure_ascii=False, indent=1,
                                                default=lambda o: o.item() if hasattr(o, "item") else str(o)))


def run(folder: Path, copy2: Path | None = None, download: bool = False, also_cut=(), keep_rest=False) -> int:
    folder = Path(folder)
    src = json.loads((folder / "source.json").read_text())
    full = folder / "full.mp3"
    feed = src.get("duration")
    if not feed:
        save(folder, {"status": "unchecked", "reason": "the feed gives no length"})
        print("ads: can't be checked (the feed gives no episode length), so nothing was removed. "
              "Say so if you want to go on with the ads in.")
        return UNCHECKED_EXIT
    raw_hash = None
    if download:
        copy2, raw_hash = download_copy2(src, folder)
    if copy2 is None:
        raise SystemExit("Give --download or --copy2 <file>.")
    copy2 = Path(copy2)

    first = {sha256(full), (src.get("audio") or {}).get("download_sha256")} - {None}
    a, b = decode(full), decode(copy2)
    if (raw_hash and raw_hash in first) or sha256(copy2) in first or (len(a) == len(b) and np.abs(a - b).max() < 1e-4):
        save(folder, {"status": "identical", "reason": "the second copy is the same file as the first"})
        print("ads: the second copy is identical to the first (the host served the same stitched file), so there is "
              "nothing to compare. Ads can't be removed this way; try again later or give up on removing them.")
        return IDENTICAL_EXIT

    segs, sil = align(a, b)
    report = {"status": "needs_decision", "feed_seconds": feed, "copy1_seconds": len(a) / SR,
              "copy2_seconds": len(b) / SR, "copy2": copy2.name}
    covered = sum(s["a1"] - s["a0"] for s in segs) / SR
    if not segs or covered < 0.3 * min(len(a), len(b)) / SR:
        report.update(status="no_alignment", shared_seconds=covered)
        save(folder, report)
        print(f"ads: the two copies share only {mmss(covered)} of audio, too little to tell episode from ads. Nothing removed.")
        return NOALIGN_EXIT

    cuts, unknown = find_cuts(a, b, segs, sil)
    for t in also_cut:
        s, e = (parse_time(x) * SR for x in t.split("-"))
        cuts.append({"start": int(s), "end": int(e), "method": "you asked"})
    cuts = merge_cuts(cuts, len(a))
    kept = kept_ranges(cuts, len(a))
    kept_s = sum(e - s for s, e in kept) / SR
    lab = match_labels(a, b, segs, sil)
    dens = density_per_minute(lab, [c for c in cuts], len(a))
    poor = [d for d in dens if d[2] < MIN_DENSITY_PER_MIN]
    surplus = kept_s - feed
    len_ok = abs(surplus) <= LEN_TOL_S
    checks = {"length": {"ok": len_ok, "kept_seconds": round(kept_s, 3), "feed_seconds": feed,
                         "surplus_seconds": round(surplus, 3), "tolerance": LEN_TOL_S},
              "match_density_per_kept_minute": {"ok": not poor, "minimum_allowed": MIN_DENSITY_PER_MIN,
                                                "minutes": [{"start": round(s, 1), "end": round(e, 1), "matched": round(v, 3)} for s, e, v in dens]}}
    report.update(cuts=[{"start": round(c["start"] / SR, 3), "end": round(c["end"] / SR, 3),
                         "length": round((c["end"] - c["start"]) / SR, 3), "method": c["method"]} for c in cuts],
                  shared=[{"start": round(s["a0"] / SR, 3), "end": round(s["a1"] / SR, 3),
                           "offset_in_copy2": round(s["d"] / SR, 4)} for s in segs],
                  unknown_silent=[{k: (round(v, 3) if isinstance(v, float) else v) for k, v in u.items()} for u in unknown],
                  kept_seconds=round(kept_s, 3), removed_seconds=round(len(a) / SR - kept_s, 3), checks=checks)
    # keep_rest: you chose to go on with a known surplus (leftover ads get dropped later from the transcript)
    ok = (len_ok or (keep_rest and surplus > 0)) and not poor
    if ok:
        tmp = folder / "clean.tmp.mp3"
        write_clean(full, kept, tmp, len(a))
        real = decoded_seconds(tmp)
        checks["clean_file_length"] = {"ok": abs(real - kept_s) <= LEN_TOL_S if keep_rest else abs(real - feed) <= LEN_TOL_S,
                                       "decoded_seconds": round(real, 3)}
        ok = checks["clean_file_length"]["ok"]
        if not ok:
            tmp.unlink()
    if not ok:
        report["candidates"] = candidates(a, cuts, kept, max(surplus, 0.0), sil, poor)
        for c in report["candidates"]:
            for k in ("start", "end", "length"):
                c[k] = round(c[k], 2)
        save(folder, report)
        why = []
        if not len_ok:
            why.append(f"the cleaned length ({mmss(kept_s)}) is {abs(surplus):.1f} s {'longer' if surplus > 0 else 'shorter'} than the feed's ({mmss(feed)})")
        if poor:
            why.append(f"{len(poor)} kept minute(s) are poorly matched in the other copy")
        print("ads: NOT removed, you need to decide: " + "; ".join(why) + ". Candidates are in ads.json:")
        for c in report["candidates"][:6]:
            print(f"  {c['kind']}: {mmss(c['start'])}-{mmss(c['end'])} ({c['length']:.0f} s)")
        print("Cut some with --also-cut m:ss-m:ss (copy-1 time), or say to go on with the ads in.")
        return CHECK_EXIT

    (folder / "clean.tmp.mp3").replace(folder / "clean.mp3")
    point_source_at_clean(folder, src)
    report["status"] = "ok" if len_ok else "partial"
    save(folder, report)
    if not len_ok:
        print(f"ads: removed {len(cuts)} ({mmss(len(a) / SR - kept_s)}); {surplus:.0f} s more than the feed's length is left in, as you chose")
        return 0
    print(f"ads: removed {len(cuts)} ad{'s' if len(cuts) != 1 else ''} ({mmss(sum(c['end'] - c['start'] for c in cuts) / SR)}); "
          f"clean length {mmss(kept_s)} matches the feed's {mmss(feed)}")
    return 0


def point_source_at_clean(folder: Path, src: dict):
    """source.mp3 becomes the ad-free file (a clip is re-cut from it; its times then mean the ad-free timeline)."""
    source, clean = folder / "source.mp3", folder / "clean.mp3"
    source.unlink(missing_ok=True)
    ep = folder / "episode.json"
    clip = json.loads(ep.read_text()).get("clip") if ep.exists() else None
    if clip:
        start, end = (parse_time(x) for x in clip.replace("–", "-").split("-"))
        subprocess.run([ffmpeg_path(), "-v", "error", "-y", "-ss", f"{start:.3f}", "-t", f"{end - start:.3f}",
                        "-i", str(clean), *MP3_ARGS, str(source)], check=True)
        src["clip_timeline"] = "ad-free"
        (folder / "source.json").write_text(json.dumps(src, ensure_ascii=False, indent=1))
    else:
        source.symlink_to(clean.name)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("work", help="work/<slug>")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--download", action="store_true", help="download a second copy from the feed's enclosure URL")
    g.add_argument("--copy2", help="a second copy you already have")
    ap.add_argument("--also-cut", action="append", default=[], metavar="M:SS-M:SS",
                    help="also remove this stretch (copy-1 time); repeatable")
    ap.add_argument("--keep-rest", action="store_true",
                    help="write the clean file even though it's longer than the feed (you chose to find the rest in the transcript)")
    a = ap.parse_args(argv)
    return run(Path(a.work), copy2=a.copy2, download=a.download, also_cut=a.also_cut, keep_rest=a.keep_rest)


if __name__ == "__main__":
    sys.exit(main())
