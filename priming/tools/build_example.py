"""Build an interleaved audio example from hand-written chunks.

Usage: .venv/bin/python priming/tools/build_example.py <example dir> [chunks file, default chunks.json]
                                                [--voice kokoro|elevenlabs]
Voice: kokoro (default) is local and free (set up once with priming/tools/setup_kokoro.sh, D16);
elevenlabs costs credits and is logged to the ledger.

The example dir must contain:
  source.mp3    the original audio
  scribe.json   ElevenLabs Scribe output with word timings
  chunks.json   (or another file named on the command line, e.g. a variant)
                {"chunks": [{"first", "last", "mode": "P"|"N"|"S", "prime"}...],
                 optional "intro": [start, dur], "outro": [start, dur]}
Each chunk spans the words from `first` to `last` (raw Scribe text), searched in
order from the end of the previous chunk.
Modes: P = English then Spanish, S = Spanish, English, Spanish again, N = Spanish only.
Chunks may give item indices ("i0"/"i1", from priming/tools/chunk.py) instead of first/last words.
Writes primes/*.mp3 (cached by text and voice, so lines from different voices never mix),
<output>.mp3, <output>.timing.json and <output>.voice.json (the voice name, read by library.py).
"""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

import kokoro_voice

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "shared"))  # common, ledger
import ledger  # noqa: E402
from common import ROOT, ffmpeg_path, secret  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("example")
ap.add_argument("spec", nargs="?", default="chunks.json")
ap.add_argument("--voice", choices=["kokoro", "elevenlabs"], default="kokoro")
args = ap.parse_args()
ex = Path(args.example).resolve()
spec_file = args.spec

FF = ffmpeg_path()
SR = 44100
VOICE_ID = "JBFqnCBsd6RMkjVDRZzb"  # George (standard voice; works on free ElevenLabs plans)
MODEL = "eleven_flash_v2_5"
PRE_ES, POST_ES = 0.30, 0.60
PAD_START, PAD_END = 0.10, 0.07
FADE = 0.015
EN_GAIN_OFFSET_DB = -1.0
HEADROOM = 10 ** (-1.5 / 20)
KOKORO_PY = ROOT / ".venv-kokoro" / "bin" / "python"
VOICE_NAMES = {"kokoro": "Kokoro Fenrir (local)", "elevenlabs": "George (ElevenLabs Flash v2.5)"}

spec = json.loads((ex / spec_file).read_text())
chunks = spec["chunks"]
items = [w for w in json.loads((ex / "scribe.json").read_text())["words"] if w["type"] != "spacing"]
src = ex / "source.mp3"


def decode(path, start=None, dur=None):
    cmd = [FF, "-v", "error"] + (["-ss", f"{start:.3f}"] if start is not None else []) + ["-i", str(path)]
    cmd += (["-t", f"{dur:.3f}"] if dur is not None else []) + ["-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, check=True, capture_output=True).stdout, np.float32).copy()


def fade(x, fin=FADE, fout=FADE):
    for n, rev in ((int(fin * SR), False), (int(fout * SR), True)):
        n = min(n, len(x) // 2)
        if n:
            ramp = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, n))
            if rev:
                x[-n:] *= ramp[::-1]
            else:
                x[:n] *= ramp
    return x


def silence(sec):
    return np.zeros(int(sec * SR), np.float32)


def run_af(x, af):
    p = subprocess.run([FF, "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-af", af, "-f", "f32le", "-"], input=x.tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()


def lufs(x):
    p = subprocess.run([FF, "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-af", "ebur128", "-f", "null", "-"], input=x.tobytes(), capture_output=True)
    return float([l for l in p.stderr.decode().splitlines() if l.strip().startswith("I:")][-1].split()[1])


def trim_silence(x, thresh_db=-45):
    idx = np.where(np.abs(x) > 10 ** (thresh_db / 20))[0]
    return x[max(idx[0] - int(0.02 * SR), 0): idx[-1] + int(0.04 * SR)] if len(idx) else x


# 1. chunks -> item spans: chunker output gives item indices (i0/i1); hand-written chunks give words
spans, cur = [], 0
for c in chunks:
    if "i0" in c:
        a, b = c["i0"], c["i1"]
    else:
        a = next(k for k in range(cur, len(items)) if items[k]["type"] == "word" and items[k]["text"] == c["first"])
        b = next(k for k in range(a, len(items)) if items[k]["type"] == "word" and items[k]["text"] == c["last"])
        nxt = items[b + 1] if b + 1 < len(items) else None
        if nxt and nxt["type"] == "audio_event" and "música" not in nxt["text"] and nxt["start"] - items[b]["end"] < 0.15:
            b += 1  # keep a moan/laugh with the words it follows
    spans.append((a, b))
    cur = b + 1

# 2. Spanish slices at word boundaries; padding clamped to the middle of each gap
es = []
for a, b in spans:
    prev_end = items[a - 1]["end"] if a > 0 else 0.0
    next_start = items[b + 1]["start"] if b + 1 < len(items) else items[b]["end"] + 1
    s = max(items[a]["start"] - PAD_START, (prev_end + items[a]["start"]) / 2)
    e = min(items[b]["end"] + PAD_END, (items[b]["end"] + next_start) / 2)
    es.append(fade(decode(src, s, e - s)))

# 3. English primes, cached by text and voice so an edited prime is re-voiced and nothing is voiced twice
import hashlib  # noqa: E402
import time  # noqa: E402
from concurrent.futures import ThreadPoolExecutor  # noqa: E402

pdir = ex / "primes"
pdir.mkdir(exist_ok=True)
texts = [c.get("prime") for c in chunks]
# Kokoro names carry a hash of the voice settings too, so changing voice, speed or tuning re-voices
KOKORO_TAG = hashlib.sha1(f"{kokoro_voice.VOICE}|{kokoro_voice.SPEED}|{kokoro_voice.LANG}|{kokoro_voice.TUNE}".encode()).hexdigest()[:6]


def prime_path(k: int, text: str) -> Path:
    """Keyed by the text alone, so re-cutting (which renumbers chunks) never voices the same line twice."""
    h = hashlib.sha1(text.encode()).hexdigest()[:12]
    if args.voice == "kokoro":
        return pdir / f"kokoro-fenrir-{KOKORO_TAG}-{h}.mp3"
    legacy = pdir / f"{k + 1:02d}.mp3"   # examples 01/02 were voiced (ElevenLabs) before hashing
    return legacy if legacy.exists() else pdir / f"{h}.mp3"


def voice_kokoro(todo):
    if not KOKORO_PY.exists() or not (kokoro_voice.MODEL_DIR / "kokoro-v1.0.onnx").exists():
        raise SystemExit("Kokoro voice isn't set up: run priming/tools/setup_kokoro.sh once (about 350 MB)")
    jobs = [{"text": texts[k], "out": str(prime_path(k, texts[k]))} for k in todo]
    subprocess.run([str(KOKORO_PY), str(Path(kokoro_voice.__file__)), "-", FF],
                   input=json.dumps(jobs).encode(), check=True)


def voice_elevenlabs(todo):
    import requests
    key = secret("ELEVENLABS_API_KEY")
    new_chars = 0

    def voice(k: int):
        nonlocal new_chars
        text = texts[k]
        out = prime_path(k, text)
        before = [t for t in texts[:k] if t][-2:]
        after = [t for t in texts[k + 1:] if t][:2]
        for attempt in range(5):
            r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}",
                              headers={"xi-api-key": key}, params={"output_format": "mp3_44100_128"},
                              json={"text": text, "model_id": MODEL,
                                    "previous_text": " ".join(before) or None, "next_text": " ".join(after) or None},
                              timeout=60)
            if r.status_code == 429 or r.status_code >= 500:   # busy or rate-limited: back off and retry
                time.sleep(2 * (attempt + 1))
                continue
            r.raise_for_status()
            out.write_bytes(r.content)
            new_chars += len(text)
            return
        r.raise_for_status()

    try:
        with ThreadPoolExecutor(max_workers=2) as pool:   # free ElevenLabs plans allow 2 requests at a time
            for n, _ in enumerate(pool.map(voice, todo), 1):
                if n % 25 == 0 or n == len(todo):
                    print(f"  voiced {n}/{len(todo)}")
    finally:
        if new_chars:   # record what was spent even if the run stopped partway
            ledger.record(f"{ex.name}: English primes", new_chars)
            print(f"ledger: {new_chars} new characters voiced")


todo = [k for k, t in enumerate(texts) if t and not prime_path(k, t).exists()]
print(f"{len(todo)} prime(s) to voice ({args.voice}), {sum(1 for t in texts if t) - len(todo)} cached")
if todo:
    (voice_kokoro if args.voice == "kokoro" else voice_elevenlabs)(todo)
en = [fade(trim_silence(decode(prime_path(k, t))), 0.005, 0.02) if t else None for k, t in enumerate(texts)]

# 4. one static gain for all primes, matched to the Spanish, through a limiter
if any(x is not None for x in en):
    gain_db = lufs(np.concatenate(es)) - lufs(np.concatenate([x for x in en if x is not None])) + EN_GAIN_OFFSET_DB
    en = [run_af(x, f"volume={gain_db:.2f}dB,alimiter=limit=0.95:attack=2:release=40:level=disabled")
          if x is not None else None for x in en]
    print(f"prime gain {gain_db:+.1f} dB")

# 5. assemble
parts = [fade(decode(src, *spec["intro"]), 0.4, 0.8), silence(0.4)] if "intro" in spec else [silence(0.3)]
t = sum(len(p) for p in parts) / SR
tmap = []
for k, c in enumerate(chunks):
    seq = {"P": ["en", "pre", "es", "post"], "S": ["es", "post", "en", "pre", "es", "post"],
           "N": ["es", "post"]}[c["mode"]]
    for piece in seq:
        clip = {"en": en[k], "es": es[k], "pre": silence(PRE_ES), "post": silence(POST_ES)}[piece]
        if piece in ("en", "es"):
            tmap.append({"chunk": k + 1, "part": piece, "start": round(t, 3), "end": round(t + len(clip) / SR, 3)})
        parts.append(clip)
        t += len(clip) / SR
parts.append(fade(decode(src, *spec["outro"]), 0.05, 2.0) if "outro" in spec else silence(0.5))
pcm = np.concatenate(parts)
# bring the whole mix to podcast loudness; a limiter keeps peaks at -1.5 dBFS
pcm = run_af(pcm, f"volume={-16.0 - lufs(pcm):.2f}dB,alimiter=limit={HEADROOM:.3f}:attack=2:release=60:level=disabled")
name = spec.get("output", "example")
subprocess.run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                "-c:a", "libmp3lame", "-b:a", "192k", str(ex / f"{name}.mp3")], input=pcm.tobytes(), check=True)
(ex / f"{name}.timing.json").write_text(json.dumps(tmap, indent=1))
(ex / f"{name}.voice.json").write_text(json.dumps({"voice": VOICE_NAMES[args.voice]}))
print(f"wrote {name}.mp3: {len(pcm) / SR:.1f} s")
