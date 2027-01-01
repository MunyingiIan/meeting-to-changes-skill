#!/bin/bash
# One-time setup: Python environment and two speech models (about 4 GB). Safe to run again.
# The only step that needs the internet. Recordings are never uploaded.
set -e
home="${MEETING_HOME:-$HOME/.cache/meeting-to-changes}"; models="${MEETING_MODELS:-$home/models}"
command -v ffmpeg >/dev/null || { echo "Install ffmpeg first (Mac: brew install ffmpeg)"; exit 1; }
mkdir -p "$home"; [ -x "$home/.venv/bin/python" ] || python3 -m venv "$home/.venv"
"$home/.venv/bin/pip" install -q torch transformers numpy huggingface_hub
"$home/.venv/bin/python" - "$models" <<'P'
import sys
from huggingface_hub import snapshot_download
for repo, name in (("leophill/w2v-bert-2.0-afrivoices-ea-6l-asr", "afrivoices"), ("openai/whisper-large-v3-turbo", "whisper")):
    snapshot_download(repo, local_dir=f"{sys.argv[1]}/{name}", allow_patterns=["*.json", "*.txt", "model.safetensors"])
    print("ok", name)
P
