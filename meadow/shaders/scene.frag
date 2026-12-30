// Every solid thing in the meadow. First its material (colour), then the light that falls on it.
#include "common.glsl"
#include "shadow.glsl"
in vec3 vPos, vNormal; in vec2 vUV, vExtra; in vec4 vColor; out vec4 oColor;
uniform int uMat; uniform vec3 uLamps[32]; uniform int uLampCount;
uniform sampler2D uPaving, uPavingN, uMasonry, uMasonryN, uRock, uRockN, uBark, uBarkN;
const int GROUND = 0, PAVING = 1, MASONRY = 2, STONE = 3, BARK = 4, IRON = 5, GLASS = 6, HERO = 7, GRASS = 8, LEAF = 9, FARTREE = 10;

uniform sampler2D uAO;
struct Material { vec3 color, glow; vec3 n; float open; };   // open: 1 = free, 0 = deep in a gap

vec4 triplanar(sampler2D t, vec3 p, vec3 n) { vec3 w = pow(abs(n), vec3(4.0)); w /= w.x + w.y + w.z; return texture(t, p.zy) * w.x + texture(t, p.xz) * w.y + texture(t, p.xy) * w.z; }

void pavingMaterial(inout Material m, vec2 uv) {
    vec4 t = texture(uPaving, uv / 5.12); m.color = mix(vec3(0.105, 0.085, 0.062), mix(vec3(0.25, 0.225, 0.195), vec3(0.47, 0.42, 0.35), t.r), t.b); m.open = mix(1.0, texture(uPavingN, uv / 5.12).b, 0.45);
}
void groundMaterial(inout Material m) {
    float river = vExtra.x, side = abs(vUV.x), far = smoothstep(14.0, 55.0, distance(vPos, uEye));
    vec3 soil = vec3(0.105, 0.115, 0.040), field = vec3(0.225, 0.265, 0.075), sand = vec3(0.270, 0.235, 0.165); m.color = mix(soil, field, far); { float r = length(vPos.xz), s = texture(uNoise, vPos.xz * 0.006).r, u = texture(uNoise, vPos.xz * 0.031).g; vec3 hill = mix(vec3(0.075, 0.110, 0.035), vec3(0.150, 0.165, 0.050), s), rock = mix(vec3(0.20, 0.18, 0.165), vec3(0.33, 0.30, 0.27), u); m.color = mix(m.color, mix(rock, hill, smoothstep(0.66, 0.86, m.n.y + (u - 0.5) * 0.3)), smoothstep(90.0, 190.0, r)); }
    m.color = mix(sand, m.color, smoothstep(0.16, 0.24, vPos.y));
    m.open = mix(1.0, 0.58, smoothstep(1.12, 1.55, side) * smoothstep(0.15, 0.4, vPos.y) * (1.0 - far));   // grass stands on it and takes its light
    if (side < 1.1 && river > 0.4) pavingMaterial(m, vUV);
}
// the face is painted on: two eyes with lids, brows, a small smile
void face(inout Material m, vec3 p) {
    if (p.z < 0.12 || p.y < 0.9 || p.y > 1.25) return;
    float px = 0.0022; vec2 q = vec2(abs(p.x) - 0.092, p.y - 1.098); float white = length(q / vec2(0.046, 0.052)) - 1.0, look = 0.010; vec2 i = vec2(p.x - sign(p.x) * 0.092 - look, p.y - 1.094); float iris = length(i) - 0.0315, pupil = length(i) - 0.0175, spark = length(i - vec2(-0.011, 0.013)) - 0.0078, lid = q.y - 0.026 + q.x * 0.10;
    vec3 eye = vec3(0.86, 0.85, 0.82); eye = mix(vec3(0.085, 0.040, 0.020), eye, smoothstep(-px, px, iris)); eye = mix(vec3(0.008), eye, smoothstep(-px, px, pupil)); eye = mix(vec3(1.0), eye, smoothstep(-px, px, spark)); eye = mix(eye, m.color * 0.80, smoothstep(-px, px, lid));
    float in_ = 1.0 - smoothstep(-0.03, 0.03, white); vec3 base = m.color; m.color = mix(m.color, eye, in_); float line_ = max(abs(white) * 0.048 - 0.0036, -(q.y - 0.004)); m.color = mix(vec3(0.012), m.color, smoothstep(-px * 0.6, px * 0.6, line_)); if (white < 0.02) m.color = mix(vec3(0.012), m.color, smoothstep(0.0, px, abs(lid) - 0.0030));
    vec2 b = vec2(abs(p.x) - 0.094, p.y - 1.176); float brow = max(abs(b.y - 0.006 + b.x * b.x * 5.0 - b.x * 0.10) - 0.0085 * (1.0 - smoothstep(0.02, 0.052, abs(b.x)) * 0.6), abs(b.x) - 0.050); m.color = mix(vec3(0.014, 0.011, 0.014), m.color, smoothstep(-px * 0.5, px * 0.5, brow));
    vec2 s = vec2(p.x - 0.006, p.y - 0.994); float smile = max(abs(s.y - s.x * s.x * 5.2 - s.x * 0.10) - 0.0040, abs(s.x) - 0.052); m.color = mix(vec3(0.090, 0.022, 0.016), m.color, smoothstep(-px * 0.5, px * 0.5, smile));
    float nose = length(vec2(p.x * 0.9, p.y - 1.044) / vec2(0.013, 0.007)) - 1.0; m.color = mix(base * 0.72, m.color, smoothstep(-0.5, 0.4, nose)); float blush = exp(-dot(vec2(abs(p.x) - 0.150, p.y - 1.030), vec2(abs(p.x) - 0.150, p.y - 1.030)) * 900.0); m.color = mix(m.color, vec3(0.74, 0.22, 0.12), blush * 0.28);
}

Material material() {
    Material m; m.n = normalize(vNormal); m.glow = vec3(0.0); m.color = vColor.rgb; m.open = 1.0;
    if (uMat == GROUND) groundMaterial(m);
    else if (uMat == PAVING) pavingMaterial(m, vUV);
    else if (uMat == MASONRY) { vec4 t = texture(uMasonry, vUV / 2.4); m.color = mix(vec3(0.15, 0.13, 0.105), vColor.rgb * mix(0.62, 1.12, t.r), t.b); m.open = mix(1.0, texture(uMasonryN, vUV / 2.4).b, 0.5); }
    else if (uMat == STONE) { m.color *= mix(0.72, 1.18, triplanar(uRock, vPos * 0.9, m.n).r); m.open = mix(1.0, triplanar(uRockN, vPos * 0.9, m.n).b, 0.55); }
    else if (uMat == BARK) m.color *= mix(0.45, 1.25, texture(uBark, vec2(vUV.x, vUV.y * 0.6)).r), m.open = texture(uBarkN, vec2(vUV.x, vUV.y * 0.6)).b;
    else if (uMat == GLASS) { m.color = vec3(0.9, 0.7, 0.4); m.glow = vec3(9.0, 4.9, 1.75) * (0.75 + 0.5 * vUV.y * (1.0 - vUV.y)); }
    else if (uMat == HERO) { m.color = vColor.rgb * vColor.rgb; if (vColor.a > 0.9) face(m, vec3(vUV, vExtra.x)); }
    else if (uMat == GRASS) { float hue = vColor.r; m.color = mix(vec3(0.115, 0.215, 0.045), vec3(0.335, 0.365, 0.085), hue); m.open = mix(0.34, 1.0, smoothstep(0.0, 0.7, vUV.y)); }
    else if (uMat == LEAF) { float hue = vColor.r * 4.0; m.open = mix(0.42, 1.0, vColor.a * vColor.a); m.color = hue < 1.5 ? mix(vec3(0.085, 0.175, 0.030), vec3(0.260, 0.300, 0.055), hue) : hue < 2.5 ? vec3(0.80, 0.78, 0.72) : hue < 3.5 ? vec3(0.74, 0.075, 0.035) : vec3(0.80, 0.50, 0.06); }
    else if (uMat == FARTREE) { float s = texture(uNoise, vPos.xy * 0.06 + vPos.z * 0.041).g; m.color = mix(vec3(0.075, 0.130, 0.035), vec3(0.200, 0.215, 0.050), vColor.r * 0.7 + s * 0.5 - 0.1); if (vExtra.x > 0.5) m.color = mix(vec3(0.030, 0.065, 0.032), vec3(0.065, 0.100, 0.040), vColor.r); m.n = normalize(m.n + (vec3(s, texture(uNoise, vPos.zy * 0.11).r, texture(uNoise, vPos.xz * 0.09).b) - 0.5) * 1.4); }
    return m;
}

vec3 skylight(vec3 n) { float side = dot(n, normalize(vec3(uSun.x, 0, uSun.z))) * 0.5 + 0.5; vec3 up = mix(vec3(0.30, 0.38, 0.56), vec3(0.50, 0.44, 0.44), side), down = vec3(0.150, 0.125, 0.075); return mix(down, up, n.y * 0.5 + 0.5) * 0.72; }

void main() {
    Material m = material(); vec3 eye = normalize(uEye - vPos); bool plant = uMat == GRASS || uMat == LEAF; if (uMat != GROUND && dot(m.n, eye) < 0.0) m.n = -m.n; vec3 shade = plant ? normalize(m.n + vec3(0, 1.1, 0)) : m.n;
    float facing = saturate(dot(shade, uSun)), sun = facing > 0.0 ? sunShadow(vPos, plant ? shade : normalize(vNormal), plant) : 0.0;
    float open = uStep < 2 ? 1.0 : m.open * texture(uAO, gl_FragCoord.xy / uSize).r;   // step 2: less skylight in corners and gaps, and a little less sun
    vec3 light = SUN_COLOR * facing * sun * mix(0.72, 1.0, open) + skylight(shade) * open;
    for (int i = 0; i < uLampCount; i++) { vec3 d = uLamps[i] - vPos; float r2 = dot(d, d); if (r2 < 64.0) light += open * vec3(1.0, 0.52, 0.20) * 1.7 * saturate(dot(shade, d) / sqrt(r2) * 0.8 + 0.2) / (0.35 + r2) * (1.0 - r2 / 64.0); }
    oColor = vec4(m.color * light + m.glow, 1.0);
}
