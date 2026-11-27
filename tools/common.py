"""Shared helpers: secrets and ffmpeg. No dependency on the audioPrime app."""
import os
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SECRETS_FILE = ROOT / "secrets.env"


def secret(name: str) -> str:
    """Read a secret from the environment, else from secrets.env (KEY=value lines)."""
    if os.environ.get(name):
        return os.environ[name]
    if SECRETS_FILE.exists():
        for line in SECRETS_FILE.read_text().splitlines():
            key, sep, value = line.partition("=")
            if sep and key.strip() == name:
                return value.strip()
    raise SystemExit(f"{name} not set: add it to {SECRETS_FILE.name} (see secrets.example.env)")


def ffmpeg_path() -> str:
    path = shutil.which("ffmpeg")
    if not path:
        raise SystemExit("ffmpeg not found: brew install ffmpeg")
    return path


def ytdlp_path() -> str:
    """The project's own yt-dlp (kept current in .venv); YouTube breaks old versions quickly."""
    import sys
    local = Path(sys.executable).parent / "yt-dlp"
    return str(local) if local.exists() else (shutil.which("yt-dlp") or "yt-dlp")


MP3_ARGS = ["-c:a", "libmp3lame", "-q:a", "2"]   # how every mp3 in a work folder is encoded


def reencode_mp3(src, dst):
    """Re-encode any audio file to the project's mp3 (used for downloads)."""
    import subprocess
    subprocess.run([ffmpeg_path(), "-v", "error", "-y", "-i", str(src), "-vn", *MP3_ARGS, str(dst)], check=True)


def decoded_seconds(path) -> float:
    """Real length of an audio file: decode it and read how far ffmpeg got (never the header's estimate)."""
    import re
    import subprocess
    err = subprocess.run([ffmpeg_path(), "-nostdin", "-i", str(path), "-vn", "-f", "null", "-"],
                         capture_output=True, text=True, check=True).stderr
    t = re.findall(r"time=(\d+):(\d+):(\d+\.\d+)", err)[-1]
    return int(t[0]) * 3600 + int(t[1]) * 60 + float(t[2])
