#!/bin/sh
# LIB=/path/to/lemo-opuscar sh build.sh      needs the library (with .venv, Chromium, the vsco2ce samples) and ffmpeg 7+. About an hour and a half on 4 cores.
set -e; D=$(cd "$(dirname "$0")" && pwd); PY="$LIB/.venv/bin/python"; export LIB; mkdir -p "$D/out/seg"; cd "$D"
for f in voice/flac/*.flac; do w=voice/$(basename "$f" .flac).wav; [ -f "$w" ] || ffmpeg -v error -i "$f" "$w"; done
seq 1 17 | xargs -P 4 -I{} "$PY" mix.py chapter {}; "$PY" mix.py; "$PY" mix.py teaser l19 l32; "$PY" srt.py out/film.srt; "$PY" srt.py out/teaser.srt l19 l32
span() { "$PY" -c "import json;s=[x for x in json.load(open('timeline.json'))['shots'] if $1];print(f\"from={s[0]['t']}&to={s[-1]['t']+s[-1]['d']}\")"; }
# the camera book: how each shot is staged, then a move for every set-up
node scout.mjs out/scout.json; "$PY" moves.py out/scout.json moves.json; node scout.mjs out/scout-short.json 180x320 short=1; "$PY" moves.py out/scout-short.json moves-short.json short
cd "$LIB"; : > "$D/out/seg/list.txt"
for c in $(seq 1 17); do q=$(cd "$D"; span "x['ch']==$c"); node core/render/video.mjs "$D" --fps 24 --workers 4 --q "$q" --out "$D/out/seg/$c.mp4"; echo "file '$c.mp4'" >> "$D/out/seg/list.txt"; done
ffmpeg -v error -y -f concat -safe 0 -i "$D/out/seg/list.txt" -i "$D/out/mix.wav" -map 0:v -map 1:a -c:v libx264 -preset medium -crf 24.8 -vf 'scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p' -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 192k -movflags +faststart "$D/out/film.mp4"
q=$(cd "$D"; span "'l19'<=x['id']<='l32' and x['ch']==12 and len(x['id'])==3"); node core/render/video.mjs "$D" --fps 24 --workers 4 --size 1080x1920 --q "short=1&$q" --out "$D/out/seg/t.mp4"; node core/render/video.mjs "$D" --fps 24 --workers 2 --size 1080x1920 --q "art=end" --out "$D/out/seg/u.mp4"
printf "file 't.mp4'\nfile 'u.mp4'\n" > "$D/out/seg/tl.txt"; ffmpeg -v error -y -f concat -safe 0 -i "$D/out/seg/tl.txt" -i "$D/out/mix_teaser.wav" -map 0:v -map 1:a -c:v libx264 -preset slow -crf 18 -vf 'scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=yuv420p' -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af "aresample=192000,alimiter=limit=0.75:level=false:attack=2:release=60,aresample=48000" -c:a aac -b:a 256k -movflags +faststart "$D/out/teaser.mp4"
