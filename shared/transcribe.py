"""Get word-level timings (with speakers) from ElevenLabs Scribe and save the raw JSON.

Usage: .venv/bin/python shared/transcribe.py <audio.mp3> <out.json>
"""
import json
import sys
from pathlib import Path

import subprocess

import requests

import ledger
from common import ffmpeg_path, secret

audio, out = (Path(a) for a in sys.argv[1:3])
if out.exists():
    sys.exit(f"{out} already exists; not paying to transcribe again.")

with open(audio, "rb") as f:
    r = requests.post(
        "https://api.elevenlabs.io/v1/speech-to-text",
        headers={"xi-api-key": secret("ELEVENLABS_API_KEY")},
        data={"model_id": "scribe_v2", "language_code": "spa",
              "timestamps_granularity": "word", "tag_audio_events": "true", "diarize": "true"},
        files={"file": (audio.name, f, "audio/mpeg")},
        timeout=300,
    )
r.raise_for_status()
minutes = float(subprocess.run([ffmpeg_path().replace("ffmpeg", "ffprobe"), "-v", "error", "-show_entries",
                                "format=duration", "-of", "csv=p=0", str(audio)],
                               capture_output=True, text=True, check=True).stdout) / 60
ledger.record(f"{audio.parent.name}: transcription", 0, round(minutes, 2))
out.write_text(json.dumps(r.json(), ensure_ascii=False, indent=1))
words = [w for w in r.json()["words"] if w.get("type") == "word"]
print(f"saved {out.name}: {len(words)} words")
print("fields on a word:", sorted(words[0].keys()))
