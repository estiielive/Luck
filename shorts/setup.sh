#!/usr/bin/env bash
# One-time setup: JS deps, plus free offline voice (Kokoro) and word-timing models.
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p .cache; npm install --silent
[ -x .cache/venv/bin/python ] && .cache/venv/bin/python -c 'import sherpa_onnx, cv2' 2>/dev/null || {
  rm -rf .cache/venv; python3 -m venv .cache/venv
  .cache/venv/bin/python -m pip -q install 'sherpa-onnx==1.12.40' numpy soundfile scipy opencv-python-headless; }
R=https://github.com/k2-fsa/sherpa-onnx/releases/download
get(){ [ -d ".cache/$2" ] || { curl -fsSL "$R/$1/$2.tar.bz2" -o ".cache/$2.tbz"; tar xjf ".cache/$2.tbz" -C .cache; rm ".cache/$2.tbz"; }; }
get tts-models kokoro-multi-lang-v1_0 & get asr-models sherpa-onnx-zipformer-small-en-2023-06-26 & wait
