// Step 2. Ambient occlusion: how much of the open sky does a spot see? Corners, gaps and the feet of plants see less, so they get less skylight.
// Looks at the picture's depth around each pixel, once close by (cracks, corners) and once further away (under bushes, beside walls).
#include "common.glsl"
in vec2 vScreen; out vec4 oColor; uniform sampler2D uDepth; uniform vec4 uLens; uniform int uPart;   // uLens: half width and height of the view at 1 m, near, far
float metres(vec2 uv) { float d = texture(uDepth, uv).r * 2.0 - 1.0; return 2.0 * uLens.z * uLens.w / (uLens.w + uLens.z - d * (uLens.w - uLens.z)); }
vec3 place(vec2 uv) { return vec3((uv * 2.0 - 1.0) * uLens.xy, -1.0) * metres(uv); }
#ifdef FILM
const int N = 8;
vec2 direction(int i, float turn, vec2 t) { vec2 q = AROUND[i]; return vec2(q.x * t.x - q.y * t.y, q.x * t.y + q.y * t.x); }
#else
const int N = 11;
vec2 direction(int i, float turn, vec2 t) { float a = turn + float(i) * 2.39996; return vec2(cos(a), sin(a)); }
#endif
void main() {
    vec3 p = place(vScreen); if (-p.z > 160.0) { oColor = vec4(1.0); return; } vec2 e = 1.0 / uSize;
    vec3 r = place(vScreen + vec2(e.x, 0)) - p, l = p - place(vScreen - vec2(e.x, 0)), u = place(vScreen + vec2(0, e.y)) - p, d = p - place(vScreen - vec2(0, e.y)); vec3 n = normalize(cross(abs(r.z) < abs(l.z) ? r : l, abs(u.z) < abs(d.z) ? u : d));
    float turn = 6.2832 * fract(52.9829 * fract(dot(gl_FragCoord.xy + float(uPart) * 5.588, vec2(0.06711, 0.00584)))), open = 1.0; vec2 t = vec2(cos(turn), sin(turn));
    for (int k = 0; k < 2; k++) {
        float R = k == 0 ? 0.16 : 0.75, px = min(R / (uLens.y * -p.z) * 0.5, 0.22), sum = 0.0; if (px * uSize.y < 1.5) continue;
        for (int i = 0; i < N; i++) { float s = (float(i) + 0.5) / float(N); vec2 q = direction(i, turn, t); vec3 v = place(vScreen + vec2(q.x * uLens.y / uLens.x, q.y) * s * px) - p; float vv = dot(v, v), vn = dot(v, n) - 0.004 - 0.0012 * -p.z, f = max(1.0 - vv / (R * R), 0.0); sum += f * f * f * max(vn, 0.0) / (vv + 0.0004) * R; }
        open *= max(0.0, 1.0 - sum * (k == 0 ? 0.32 : 0.42) / float(N) * 5.0 * 0.5);
    }
    oColor = vec4(open);
}
