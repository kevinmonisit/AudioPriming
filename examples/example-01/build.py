"""Build the Example 01 audio from scribe.json + the original MP3.

Usage: <audioPrime venv python> build.py <audioPrime repo> <source.mp3>
Writes primes/*.mp3 (cached: never re-generated if present) and two versions:
  example-01-prime-first.mp3   every chunk EN -> ES
  example-01-sandwich-ending.mp3   same, but the punchline is ES -> EN -> ES
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import requests

HERE = Path(__file__).resolve().parent
repo, src_mp3 = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(repo))
from src.bin_paths import ffmpeg_path  # noqa: E402
from src.config import get_elevenlabs_api_key, get_elevenlabs_voice, get_elevenlabs_tts_model  # noqa: E402

FF = ffmpeg_path()
SR = 44100

# (English prime, raw Scribe text of the chunk's last word) — from notes.md
CHUNKS = [
    ("It was night, and she was out in the garden.", "jardín"),
    ("And everything was really dark.", "oscuro."),
    ("Suddenly, a huge spider started coming down from a tree,", "árbol"),
    ("hanging from its web,", "tela"),
    ("and she realized it was going to land right on top of her.", "ella."),
    ("She tried to move, but she couldn't.", "pudo."),
    ("Had she frozen with fear?", "miedo."),
    ("The spider kept coming down. It was black and hairy.", "peluda."),
    ("The horrible spider came closer, and closer,", "acercando"),
    ("and she stayed frozen, not knowing what to do.", "hacer."),
    ("Until the horrible spider landed right on her.", "ella."),
    ("She didn't know what to do. She couldn't scream.", "gritar."),
    ("Then she thought, and said to herself:", "misma."),
    ("“What do I care? I'm just a flower in the garden anyway.”", "jardín."),
]
PRE_ES, POST_ES = 0.30, 0.60      # silence before / after each Spanish chunk (s)
PAD_START, PAD_END = 0.10, 0.07   # padding around the first/last word of a chunk (s)
FADE = 0.015                      # raised-cosine fade at every Spanish cut (s)
EN_GAIN_OFFSET_DB = -1.0          # primes slightly quieter/flatter than the Spanish


def decode(path, start=None, dur=None):
    cmd = [FF, "-v", "error"]
    if start is not None:
        cmd += ["-ss", f"{start:.3f}"]
    cmd += ["-i", str(path)]
    if dur is not None:
        cmd += ["-t", f"{dur:.3f}"]
    cmd += ["-f", "f32le", "-ac", "1", "-ar", str(SR), "-"]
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


def lufs(x):
    p = subprocess.run([FF, "-hide_banner", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-af", "ebur128", "-f", "null", "-"], input=x.tobytes(), capture_output=True)
    lines = [l for l in p.stderr.decode().splitlines() if l.strip().startswith("I:")]
    return float(lines[-1].split()[1])


def trim_silence(x, thresh_db=-45):
    thr = 10 ** (thresh_db / 20)
    idx = np.where(np.abs(x) > thr)[0]
    return x[max(idx[0] - int(0.02 * SR), 0): idx[-1] + int(0.04 * SR)] if len(idx) else x


# ---- 1. map chunks to word spans --------------------------------------------
items = [w for w in json.loads((HERE / "scribe.json").read_text())["words"] if w["type"] != "spacing"]
spans, i = [], 0
for _, last in CHUNKS:
    first = i
    while items[first]["type"] != "word":
        first += 1
    j = first
    while not (items[j]["type"] == "word" and items[j]["text"] == last):
        j += 1
    end = j
    if end + 1 < len(items) and items[end + 1]["type"] == "audio_event" \
            and "gimiendo" in items[end + 1]["text"]:
        end += 1                                  # keep a moan with the chunk it follows
    spans.append((first, end))
    i = end + 1

# ---- 2. Spanish slices (cut at word boundaries, padding clamped to gap midpoints)
def cut_times(first, end):
    a, b = items[first], items[end]
    prev_end = items[first - 1]["end"] if first > 0 else 0.0
    next_start = items[end + 1]["start"] if end + 1 < len(items) else b["end"] + 1
    start = max(a["start"] - PAD_START, (prev_end + a["start"]) / 2)
    stop = min(b["end"] + PAD_END, (b["end"] + next_start) / 2)
    return start, stop

es = []
for first, end in spans:
    s, e = cut_times(first, end)
    es.append(fade(decode(src_mp3, s, e - s)))

# ---- 3. English primes via ElevenLabs (cached) ------------------------------
pdir = HERE / "primes"
pdir.mkdir(exist_ok=True)
# Free ElevenLabs plans can't use library voices (e.g. the saved "Rachel") via the API.
# George is a standard voice; male, to contrast with the female Spanish narrator.
voice = {"name": "George", "voice_id": "JBFqnCBsd6RMkjVDRZzb"}
model = get_elevenlabs_tts_model()
texts = [c[0] for c in CHUNKS]
for k, text in enumerate(texts):
    out = pdir / f"{k + 1:02d}.mp3"
    if out.exists():
        continue
    body = {"text": text, "model_id": model,
            "previous_text": " ".join(texts[max(0, k - 2):k]) or None,
            "next_text": " ".join(texts[k + 1:k + 3]) or None}
    r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{voice['voice_id']}",
                      headers={"xi-api-key": get_elevenlabs_api_key()},
                      params={"output_format": "mp3_44100_128"}, json=body, timeout=60)
    if r.status_code == 400 and "previous_text" in r.text:
        body.pop("previous_text"), body.pop("next_text")
        print("note: stitching rejected, retrying without previous/next text")
        r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{voice['voice_id']}",
                          headers={"xi-api-key": get_elevenlabs_api_key()},
                          params={"output_format": "mp3_44100_128"}, json=body, timeout=60)
    r.raise_for_status()
    out.write_bytes(r.content)
    print(f"prime {k + 1:02d} generated ({len(text)} chars)")
en = [fade(trim_silence(decode(pdir / f"{k + 1:02d}.mp3")), 0.005, 0.02) for k in range(len(texts))]

# ---- 4. loudness: one static gain for all primes, matched to the Spanish -----
gain_db = lufs(np.concatenate(es)) - lufs(np.concatenate(en)) + EN_GAIN_OFFSET_DB
print(f"prime gain {gain_db:+.1f} dB")


def limit(x, gain_db):
    """Apply gain through a peak limiter (instead of hard clipping)."""
    p = subprocess.run([FF, "-v", "error", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-af", f"volume={gain_db:.2f}dB,alimiter=limit=0.95:attack=2:release=40:level=disabled",
                        "-f", "f32le", "-"], input=x.tobytes(), capture_output=True, check=True)
    return np.frombuffer(p.stdout, np.float32).copy()


en = [limit(x, gain_db) for x in en]
MIX_HEADROOM = 10 ** (-1.5 / 20)   # source Spanish is mastered to 0 dBFS; leave room for MP3 overshoot

# ---- 5. intro / outro music --------------------------------------------------
intro = fade(decode(src_mp3, 12.2, 2.6), 0.4, 0.8)
outro = fade(decode(src_mp3, 79.0, 4.5), 0.05, 2.0)


def render(name, sandwich_last):
    parts, tmap, t = [intro, silence(0.4)], [], 0.0
    t = sum(len(p) for p in parts) / SR
    for k, (e_clip, s_clip) in enumerate(zip(en, es)):
        seq = ["es", "post", "en", "pre", "es", "post"] if (sandwich_last and k == len(en) - 1) \
            else ["en", "pre", "es", "post"]
        for piece in seq:
            clip = {"en": e_clip, "es": s_clip, "pre": silence(PRE_ES), "post": silence(POST_ES)}[piece]
            if piece in ("en", "es"):
                tmap.append({"chunk": k + 1, "part": piece, "start": round(t, 3), "end": round(t + len(clip) / SR, 3)})
            parts.append(clip)
            t += len(clip) / SR
    parts.append(outro)
    pcm = np.concatenate(parts)
    pcm = pcm * (MIX_HEADROOM / max(1e-9, float(np.abs(pcm).max())))  # true peak -> -1.5 dBFS
    out = HERE / f"{name}.mp3"
    subprocess.run([FF, "-v", "error", "-y", "-f", "f32le", "-ar", str(SR), "-ac", "1", "-i", "-",
                    "-c:a", "libmp3lame", "-b:a", "192k", str(out)], input=pcm.tobytes(), check=True)
    (HERE / f"{name}.timing.json").write_text(json.dumps(tmap, indent=1))
    print(f"wrote {out.name}: {len(pcm) / SR:.1f} s")


render("example-01-prime-first", sandwich_last=False)
render("example-01-sandwich-ending", sandwich_last=True)
