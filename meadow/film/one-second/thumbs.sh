#!/bin/bash
# thumbs.sh DIR name ... : draws thumbnail scenes in full quality with depth, one at a time (memory). First write them: thumbs.py DIR name ...
# Works in a folder of its own (build_look) with its own copy of the shaders: a film that is being drawn at the same time is not touched.
# Only there beard and long hair are dark brown with fine strands and little rim light, and no red light comes through the fingers: the thumbnail is lit from the front, the film from behind.
cd "$(dirname "$0")/../.."; T=$(realpath "$1"); shift; EXE=$PWD/${MEADOW:-build/meadow_film}; L=build_look; mkdir -p $L; rm -rf $L/shaders; cp -r shaders $L/; [ -f $L/figures.cache ] || cp figures.cache $L/ 2>/dev/null
python3 - $L/shaders/hero.frag <<'P' || exit 1
import sys; p = sys.argv[1]; s = open(p).read()
def put(a, b):
    global s; assert s.count(a) == 1, a; s = s.replace(a, b)
low = 'a == HAIR && uOutfit == 0 && (p.y < 1.206 || abs(p.x) > 0.24 && p.y < 1.25)'   # beard and long hair: everything below the headband
put('vec2(atan(p.x, p.z + 0.06) * 2.1 + (bumps - 0.5) * 0.10, p.y * 5.0 +', 'vec2(atan(p.x, p.z + 0.06) * 5.2 + (bumps - 0.5) * 0.05, p.y * 3.4 +')
put('if (uOutfit != 3 && p.z > 0.0 && p.y < 1.06) {', 'if (uOutfit == 0 ? p.z > -0.25 && p.y < 1.206 : uOutfit != 3 && p.z > 0.0 && p.y < 1.06) {')   # the same strands from the headband down to the beard
put('m.color *= mix(0.35, 1.75, t.r) *', 'if (uOutfit == 0 && (p.y < 1.206 || abs(p.x) > 0.24 && p.y < 1.25)) m.color *= vec3(0.28, 0.255, 0.25); m.color *= mix(0.35, 1.75, t.r) *')
put('if (a == HAIR) {   // hair shines in bands across the strands', 'if (' + low + ') { color += SUN_COLOR * sun * open * vec3(0.010, 0.006, 0.004); } else if (a == HAIR) {')
put('exp(-thick * vec3(24.0, 42.0, 60.0)) * 0.42;', 'exp(-thick * vec3(24.0, 42.0, 60.0)) * 0.10;')   # no red light through the fingers
put('if (thin * side > 0.004) color +=', 'thin *= ' + low.replace('a == HAIR', '(a == HAIR') + ' ? 0.16 : a == SKIN ? 0.45 : a == HOODIE && uOutfit == 0 ? 0.10 : 1.0); if (thin * side > 0.004) color +=')   # hardly any golden edge: on a beard it looks like carved wood
put('if (uHero >= 12) { float grey = dot(color', 'if (' + low + ') color = mix(vec3(dot(color, vec3(0.2126, 0.7152, 0.0722))), color, 0.60) * vec3(0.90, 0.80, 0.74) * (p.z < 0.06 ? 0.72 : 1.0); if (a == HOODIE && uOutfit == 0) color *= 1.25 * (1.0 - 0.85 * smoothstep(0.69, 0.77, p.y) * smoothstep(0.20, 0.12, abs(p.x))); if (a == SKIN && uOutfit == 0) color *= vec3(0.78, 0.70, 0.74); if (uHero >= 12) { float grey = dot(color')
put('ownShadow(vPos, g) : 0.0;', 'ownShadow(vPos, g) : 0.0; if (a == SKIN && abs(p.x) > 0.30) sun = max(sun, 0.85); if (a == HOODIE && uOutfit == 0) sun = 0.30;')   # one light on the whole hand, and no spots of sun on the hoodie
put('m.color = mix(m.color, inner, smoothstep(0.0, -px, hole + 0.0015)); m.rough', 'if (uOutfit == 0) inner *= 1.9; m.color = mix(m.color, inner, smoothstep(0.0, -px, hole + 0.0015)); m.rough')
put('min(0.0075, uFace[2].y * 0.45)', 'min(uOutfit == 0 ? 0.0145 : 0.0075, uFace[2].y * 0.45)')   # a mouth in a dark beard: a broad row of teeth and a red tongue, or it looks like a dog's nose
put('inner = mix(vec3(0.42, 0.085, 0.070), inner, smoothstep(-0.12, 0.12, tongue));', 'inner = mix(vec3(0.42, 0.085, 0.070), inner, smoothstep(-0.12, 0.12, uOutfit == 0 ? length((s - vec2(0.0, uFace[2].x * s.x * s.x + gapes.y - 0.001)) / vec2(uFace[2].z * 0.80, max(uFace[2].y * 0.62, 0.004))) - 1.0 : tongue));')
put('if (uHero >= 8) light += waterLight', 'if (false) light += waterLight')   # no net of light from the river on their faces
put('d[BAND] += fray * 0.0035;', 'd[BAND] += fray * 0.0035; if (abs(p.x) > 0.30) d[HOODIE] -= 0.0045;')   # the wrist lies inside the sleeve
open(p, 'w').write(s)
P
cd $L; for n in "$@"; do MEADOW_LAYERS=1 LP_NUM_THREADS=${THREADS:-2} xvfb-run -a $EXE ${HOW:---fine} --warm ${WARM:-4} --stills $T $T/$n.bin:8 2>&1 | grep -E "rror|jpg" | cut -c1-200; done
