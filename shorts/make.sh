#!/usr/bin/env bash
# bash make.sh episodes/<name>   -> episodes/<name>/<name>.mp4
set -euo pipefail
cd "$(dirname "$0")"; ep="${1%/}"; name="$(basename "$ep")"; b="$ep/build"; py=.cache/venv/bin/python
$py engine/voice.py "$ep"; node engine/render.mjs "$ep"; if [ -f "$ep/sound.txt" ]; then $py engine/sound.py "$ep"; af=anull; else $py engine/mix.py "$ep"; af=loudnorm=I=-14:TP=-1.5:LRA=11; fi
ffmpeg -y -loglevel error -i "$b/video.mp4" -i "$b/mix.wav" -c:v copy -af $af -ar 48000 -c:a aac -b:a 192k -movflags +faststart "$ep/$name.mp4"
ffprobe -v error -show_entries stream=codec_name,width,height,duration -of csv=p=0 "$ep/$name.mp4"
