#!/usr/bin/env bash
# One-time setup for the free local English voice (Kokoro, D16). Safe to run again.
#   priming/tools/setup_kokoro.sh
#   KOKORO_MODEL_SRC=/some/dir priming/tools/setup_kokoro.sh    copy the model files from there instead of downloading
set -euo pipefail
cd "$(dirname "$0")/../.."   # repo root: .venv-kokoro/ and models/ live there

BASE=https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0
MODEL_DIR=models/kokoro
FILES=(kokoro-v1.0.onnx voices-v1.0.bin)

command -v uv >/dev/null || { echo "uv not found: brew install uv" >&2; exit 1; }

if [ ! -x .venv-kokoro/bin/python ]; then
  uv venv --python 3.12 .venv-kokoro
fi
uv pip install --quiet --python .venv-kokoro/bin/python kokoro-onnx soundfile

mkdir -p "$MODEL_DIR"
for f in "${FILES[@]}"; do
  if [ -s "$MODEL_DIR/$f" ]; then
    echo "have $MODEL_DIR/$f"
  elif [ -n "${KOKORO_MODEL_SRC:-}" ] && [ -s "$KOKORO_MODEL_SRC/$f" ]; then
    echo "copying $f from $KOKORO_MODEL_SRC"
    cp "$KOKORO_MODEL_SRC/$f" "$MODEL_DIR/$f"
  else
    size=$(curl -sIL "$BASE/$f" | tr -d '\r' | awk 'tolower($1)=="content-length:"{s=$2} END{printf "%.0f", s/1048576}')
    echo "downloading $f (~${size:-?} MB)"
    curl -L --fail --progress-bar -o "$MODEL_DIR/$f.part" "$BASE/$f"
    mv "$MODEL_DIR/$f.part" "$MODEL_DIR/$f"
  fi
done
echo "Kokoro is ready: .venv-kokoro/ and $MODEL_DIR/"
