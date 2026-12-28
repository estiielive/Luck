#!/usr/bin/env bash
# One-time install. Needs Node 20+, Python 3.10+ and ffmpeg.
set -e; cd "$(dirname "$0")"
for c in node python3 ffmpeg; do command -v $c >/dev/null || { echo "Missing: $c"; exit 1; }; done
npm install --no-fund --no-audit --silent
[ -d .venv ] || python3 -m venv .venv
.venv/bin/pip install -q numpy scipy soundfile kokoro-onnx faster-whisper
node -e "import('./bin/lib.mjs').then(async l=>{const b=await l.browser();await b.close()}).catch(()=>process.exit(1))" 2>/dev/null || { npm install --no-save --silent playwright; npx playwright install chromium; }
echo "Ready. Try: node bin/whatif.mjs preview episodes/gravity"
