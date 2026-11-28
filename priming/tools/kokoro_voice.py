"""Voice English primes with Kokoro (local, free). Run with .venv-kokoro/bin/python.

Usage: kokoro_voice.py <jobs.json | -> <ffmpeg path>
jobs: [{"text": "...", "out": "/path/prime.mp3"}, ...]. Loads the model once.
Imports are kept minimal on purpose: .venv-kokoro has only kokoro-onnx and soundfile.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # repo root (priming/tools/ -> ../..)
MODEL_DIR = ROOT / "models" / "kokoro"
VOICE, SPEED, LANG = "am_fenrir", 1.08, "en-us"
# podcast-voice treatment: cut rumble, lift presence and the top of what Kokoro has (it stops at 12 kHz),
# then compress so every line sits forward and even
TUNE = ("highpass=f=80,"
        "equalizer=f=200:t=q:w=1:g=-2,"
        "equalizer=f=3500:t=q:w=1:g=4,"
        "treble=g=3:f=7500,"
        "acompressor=threshold=-20dB:ratio=3:attack=5:release=60:makeup=3")


def main():
    import soundfile as sf
    from kokoro_onnx import Kokoro

    jobs = json.loads(sys.stdin.read() if sys.argv[1] == "-" else Path(sys.argv[1]).read_text())
    ff = sys.argv[2]
    k = Kokoro(str(MODEL_DIR / "kokoro-v1.0.onnx"), str(MODEL_DIR / "voices-v1.0.bin"))
    with tempfile.TemporaryDirectory() as tmp:
        for n, j in enumerate(jobs, 1):
            audio, sr = k.create(j["text"], voice=VOICE, speed=SPEED, lang=LANG)
            wav = Path(tmp) / "line.wav"
            sf.write(str(wav), audio, sr)
            subprocess.run([ff, "-v", "error", "-y", "-i", str(wav), "-af", TUNE, "-ar", "44100",
                            "-c:a", "libmp3lame", "-b:a", "192k", j["out"]], check=True)
            print(f"  kokoro {n}/{len(jobs)}", flush=True)


if __name__ == "__main__":
    main()
