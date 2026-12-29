#!/usr/bin/env bash
# One-time install. Needs Node 20+, Python 3.10+ and ffmpeg.   bash setup.sh voices   adds the acting voices
set -e; cd "$(dirname "$0")"
for c in node python3 ffmpeg; do command -v $c >/dev/null || { echo "Missing: $c"; exit 1; }; done
if [ "$1" = voices ]; then
  [ -d .venv-voice ] || python3 -m venv .venv-voice
  .venv-voice/bin/pip install -q torch torchaudio --extra-index-url https://download.pytorch.org/whl/cpu || .venv-voice/bin/pip install -q torch torchaudio
  .venv-voice/bin/pip install -q qwen-tts librosa soundfile faster-whisper
  echo "Acting voices ready. The models (about 13 GB) download on the first: node bin/whatif.mjs voice episodes/<name>"; exit 0
fi
npm install --no-fund --no-audit --silent
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q numpy scipy soundfile kokoro-onnx faster-whisper opencv-python-headless
node -e "import('./bin/lib.mjs').then(async l=>{const b=await l.browser();await b.close()}).catch(()=>process.exit(1))" 2>/dev/null || { npm install --no-save --silent playwright; npx playwright install chromium; }
echo "Ready. Try: node bin/whatif.mjs preview episodes/gravity"
