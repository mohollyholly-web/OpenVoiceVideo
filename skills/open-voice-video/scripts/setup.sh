#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ $(uname -s) != Darwin || $(uname -m) != arm64 ]]; then
  echo 'MLX synthesis requires an Apple Silicon Mac; existing-audio rendering can use other platforms.' >&2; exit 1
fi
if [[ -n ${OVV_PYTHON:-} ]]; then
  PY=$OVV_PYTHON
else
  command -v python3.12 >/dev/null || { echo 'Install Python 3.12 (e.g. brew install python@3.12) first.' >&2; exit 1; }
  [[ -x .venv/bin/python ]] || python3.12 -m venv .venv
  PY=.venv/bin/python
fi
"$PY" -m pip install 'mlx-audio[tts]==0.6.9' Pillow numpy scipy soundfile imageio-ffmpeg
"$PY" -m mlx_audio.tts.generate --help >/dev/null
"$PY" -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())'
printf 'Setup complete; model downloads on first synthesis. Python: %s\n' "$PY"
