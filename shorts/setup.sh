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
# Sound: earshot (makes and listens to sounds, MIT) + the index of FSD50K (51,000 real recordings from Freesound)
[ -x .cache/ear/bin/earshot ] || { python3 -m venv .cache/ear; .cache/ear/bin/pip -q install 'torch==2.16.0' --index-url https://download.pytorch.org/whl/cpu || .cache/ear/bin/pip -q install 'torch==2.16.0'; .cache/ear/bin/pip -q install 'transformers==5.27.1' 'earshot[measure,images] @ git+https://github.com/Leonxlnx/earshot@613c86743cc912c1dbbbf7a8c54ac472184b5b05'; }
mkdir -p .cache/fsd; M=https://huggingface.co/datasets/Fhrozen/FSD50k/resolve/main/metadata
for f in dev_clips_info_FSD50K.json eval_clips_info_FSD50K.json collection/collection_dev.csv collection/collection_eval.csv; do [ -s ".cache/fsd/${f##*/}" ] || curl -fsSL --retry 2 "$M/$f" -o ".cache/fsd/${f##*/}"; done
