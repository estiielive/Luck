// Depth of field: what is nearer or further than the focus melts into soft discs, as in a real camera.
#include "common.glsl"
in vec2 vScreen; out vec4 oColor; uniform sampler2D uPicture, uDepth; uniform vec4 uLens; uniform vec3 uFocus;   // uFocus: distance, largest disc in pixels, how much around it stays sharp
float metres(vec2 uv) { float d = texture(uDepth, uv).r * 2.0 - 1.0; return 2.0 * uLens.z * uLens.w / (uLens.w + uLens.z - d * (uLens.w - uLens.z)); }
float disc(float z) { float off = abs(1.0 / max(z, 0.05) - 1.0 / uFocus.x) * uFocus.x; return min(max(off - uFocus.z, 0.0) * uFocus.y, uFocus.y * 1.5); }
uniform sampler2D uWidest;   // the largest disc around here (film/widest.frag). Where everything is sharp there is nothing to do; where discs are small, few samples close by are enough
void main() {
    vec4 mid = texture(uPicture, vScreen); float big = texelFetch(uWidest, ivec2(gl_FragCoord.xy) / 8, 0).r; if (big < 0.55) { oColor = mid; return; }
    float z = metres(vScreen), own = disc(z), all = 1.0, turn = 6.2831853 * speckle(gl_FragCoord.xy, uFrame); vec4 sum = mid; vec2 t = vec2(cos(turn), sin(turn)); big += 0.5; int N = int(clamp(big * 2.6, 7.0, 22.0)); float each = 1.0 / float(N);
    for (int i = 0; i < N; i++) {
        float r = sqrt((float(i) + 0.5) * each) * big; vec2 a = AROUND[i], uv = vScreen + vec2(a.x * t.x - a.y * t.y, a.x * t.y + a.y * t.x) * r / uSize; float q = metres(uv), c = disc(q); if (q > z + 0.05) c = min(c, own * 1.2);   // what lies behind never spills over what is sharp
        float w = smoothstep(r - 1.0, r + 1.0, c) / max(c * c * 0.05, 0.6); vec4 s = texture(uPicture, uv); s.rgb = min(s.rgb, vec3(14.0)); sum += s * w; all += w; }
    float self = 1.0 / max(own * own * 0.05, 0.6); sum += mid * (self - 1.0); all += self - 1.0; oColor = sum / max(all, 1e-4);
}
