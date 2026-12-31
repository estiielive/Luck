#!/bin/bash
# thumbs.sh DIR name ... : draws thumbnail scenes in full quality with depth, one at a time (memory). First write them: thumbs.py DIR name ...
# Works in a folder of its own (build_look) with its own copy of the shaders: a film that is being drawn at the same time is not touched.
# Only there the beard is dark brown with finer strands: the thumbnail is lit from the front, the film from behind.
cd "$(dirname "$0")/../.."; T=$(realpath "$1"); shift; EXE=$PWD/${MEADOW:-build/meadow_film}; L=build_look; mkdir -p $L; rm -rf $L/shaders; cp -r shaders $L/; [ -f $L/figures.cache ] || cp figures.cache $L/ 2>/dev/null
python3 - $L/shaders/hero.frag <<'P'
import sys; p = sys.argv[1]; s = open(p).read()
def put(a, b):
    global s; assert s.count(a) == 1, a; s = s.replace(a, b)
put('vec2(atan(p.x, p.z + 0.06) * 2.1 +', 'vec2(atan(p.x, p.z + 0.06) * 3.6 +')
put('m.color *= mix(0.35, 1.75, t.r) *', 'if (p.z > 0.0 && p.y < 1.06) m.color *= vec3(0.56, 0.42, 0.33); m.color *= mix(0.35, 1.75, t.r) *')
put('if (a == HAIR) {   // hair shines in bands across the strands', 'if (a == HAIR && p.z > -0.1 && p.y < 1.06) { color += SUN_COLOR * sun * open * vec3(0.010, 0.006, 0.004); } else if (a == HAIR) {')
put('if (uHero >= 12) { float grey = dot(color', 'if (a == HAIR && p.y < 1.06) color *= vec3(0.88, 0.70, 0.58); if (uHero >= 12) { float grey = dot(color')
open(p, 'w').write(s)
P
cd $L; for n in "$@"; do MEADOW_LAYERS=1 LP_NUM_THREADS=${THREADS:-2} xvfb-run -a $EXE ${HOW:---fine} --warm ${WARM:-4} --stills $T $T/$n.bin:8 2>&1 | grep -E "rror|jpg" | cut -c1-200; done
