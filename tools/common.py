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
