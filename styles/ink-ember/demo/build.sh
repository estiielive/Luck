#!/bin/sh
# One command: the film, the vertical teaser, subtitles and posters.
#   LIB=/path/to/lemo-opuscar OUT=/path/to/output sh demo/build.sh
set -e
LIB=${LIB:?set LIB to the Lemo-Opuscar folder}; export LIB
HERE=$(cd "$(dirname "$0")" && pwd)
OUT=${OUT:-$(cd "$HERE/.." && pwd)/../../out/ink-ember}; mkdir -p "$OUT"; OUT=$(cd "$OUT" && pwd); export OUT
PY="$LIB/.venv/bin/python"; W=${WORKERS:-3}
[ -f "$LIB/core/render/video.mjs" ] || { echo "LIB is not the library folder: $LIB"; exit 1; }
cd "$LIB"
"$PY" "$HERE/mix.py"; "$PY" "$HERE/mix.py" short                                     # score, effects, voice -> $OUT/mix*.wav
[ -z "$CHECK" ] || node core/render/readcheck.mjs "$HERE"                                   # CHECK=1: reading time of every on-screen text (about 5 min)
node core/render/video.mjs "$HERE" --fps 24 --workers "$W" --out "$OUT/full-silent.mp4"
node core/render/video.mjs "$HERE" --fps 24 --workers "$W" --size 1080x1920 --q 'short=1' --out "$OUT/short-silent.mp4"
sh core/render/mux.sh "$OUT/full-silent.mp4" "$OUT/mix.wav" "$OUT/test.mp4" 24 0
sh core/render/mux.sh "$OUT/short-silent.mp4" "$OUT/mix_short.wav" "$OUT/short.mp4" 24 0
"$PY" core/render/srt.py "$HERE/voice/cues.json" "$OUT/test.srt"
ffmpeg -v error -y -ss 7.9 -i "$OUT/test.mp4" -frames:v 1 -q:v 2 "$OUT/test.jpg"
echo "done: $OUT"
