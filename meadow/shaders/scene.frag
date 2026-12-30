// Every solid thing in the meadow. First its material (colour), then the light that falls on it.
#include "common.glsl"
#include "shadow.glsl"
#include "caustics.glsl"
in vec3 vPos, vNormal; in vec2 vUV, vExtra; in vec4 vColor; out vec4 oColor;
uniform int uMat; uniform vec3 uLamps[32]; uniform int uLampCount;
uniform sampler2D uPaving, uPavingN, uMasonry, uMasonryN, uRock, uRockN, uBark, uBarkN;
const int GROUND = 0, PAVING = 1, MASONRY = 2, STONE = 3, BARK = 4, IRON = 5, GLASS = 6, HERO = 7, GRASS = 8, LEAF = 9, FARTREE = 10;

uniform sampler2D uAO;
struct Material { vec3 color, glow; vec3 n; float open, rough, wet; };   // open: 1 = free, 0 = deep in a gap. rough: 0 = mirror, 1 = dull

vec4 triplanar(sampler2D t, vec3 p, vec3 n) { vec3 w = pow(abs(n), vec3(4.0)); w /= w.x + w.y + w.z; return texture(t, p.zy) * w.x + texture(t, p.xz) * w.y + texture(t, p.xy) * w.z; }

// Step 6. Normal maps: the surface stays flat, only the direction it seems to face changes, so bumps and cracks catch the light.
vec3 bumped(sampler2D map, vec2 uv, vec3 n, float strength) {
    vec2 b = (texture(map, uv).rg * 2.0 - 1.0) * strength; vec3 dx = dFdx(vPos), dy = dFdy(vPos), a = cross(dy, n), c = cross(n, dx); vec2 ux = dFdx(uv), uy = dFdy(uv);   // which way the picture lies on the surface
    vec3 t = a * ux.x + c * uy.x, s = a * ux.y + c * uy.y; float k = inversesqrt(max(max(dot(t, t), dot(s, s)), 1e-20)); return normalize(n * sqrt(max(1.0 - dot(b, b), 0.05)) + (t * b.x + s * b.y) * k);
}
vec3 bumpedRock(vec3 p, vec3 n, float strength) {   // the same from three sides, for boulders that have no unwrapped skin
    vec3 w = pow(abs(n), vec3(4.0)); w /= w.x + w.y + w.z; vec2 x = texture(uRockN, p.zy).rg * 2.0 - 1.0, y = texture(uRockN, p.xz).rg * 2.0 - 1.0, z = texture(uRockN, p.xy).rg * 2.0 - 1.0; return normalize(n + (vec3(0, x.y, x.x) * w.x + vec3(y.x, 0, y.y) * w.y + vec3(z.x, z.y, 0) * w.z) * strength);
}
void pavingMaterial(inout Material m, vec2 uv) {
    vec4 t = texture(uPaving, uv / 5.12); m.color = mix(vec3(0.105, 0.085, 0.062), mix(vec3(0.25, 0.225, 0.195), vec3(0.47, 0.42, 0.35), t.r), t.b); m.open = mix(1.0, texture(uPavingN, uv / 5.12).b, 0.45);
    float worn = exp(-uv.x * uv.x * 2.2) * smoothstep(0.45, 0.85, t.g); m.rough = mix(0.98, mix(t.a * 0.92, t.a * 0.56, worn), t.b);   // feet have polished the stones in the middle of the path
    if (uStep >= 6) m.n = bumped(uPavingN, uv / 5.12, m.n, 1.25);
}
// Step 3. Three sizes of noise. Patches (metres): moss, dry grass, bare earth. Bumps (hand size): clods that catch the light. Grains (millimetres): sand and crumbs.
float bumps(vec2 p) { return texture(uNoise, p * 0.21).b * 0.6 + texture(uNoise, p * 0.57 + 0.3).a * 0.4; }
vec3 tilt(vec3 n, vec2 slope) { return normalize(n - vec3(slope.x, 0, slope.y)); }
void groundMaterial(inout Material m) {
    float river = vExtra.x, side = abs(vUV.x), away = distance(vPos, uEye), far = smoothstep(14.0, 55.0, away), r = length(vPos.xz); vec2 p = vPos.xz;
    vec3 soil = vec3(0.105, 0.115, 0.040), field = vec3(0.225, 0.265, 0.075), sand = vec3(0.270, 0.235, 0.165); m.color = mix(soil, field, far);
    if (r > 90.0) { float s = texture(uNoise, p * 0.006).r, u = texture(uNoise, p * 0.031).g; vec3 hill = mix(vec3(0.075, 0.110, 0.035), vec3(0.150, 0.165, 0.050), s), rock = mix(vec3(0.20, 0.18, 0.165), vec3(0.33, 0.30, 0.27), u); m.color = mix(m.color, mix(rock, hill, smoothstep(0.66, 0.86, m.n.y + (u - 0.5) * 0.3)), smoothstep(90.0, 190.0, r)); }
    m.open = mix(1.0, 0.58, smoothstep(1.12, 1.55, side) * smoothstep(0.15, 0.4, vPos.y) * (1.0 - far));   // grass stands on it and takes its light
    if (uStep < 3) { m.color = mix(sand, m.color, smoothstep(0.16, 0.24, vPos.y)); if (side < 1.1 && river > 0.4) pavingMaterial(m, vUV); return; }

    float big = texture(uNoise, p * 0.035).r, big2 = texture(uNoise, p * 0.081 + 0.4).g, grain = texture(uNoise, p * 3.1).r, grain2 = texture(uNoise, p * 1.27 + 0.7).g, close = 1.0 - smoothstep(12.0, 40.0, away), e = 0.03, b = bumps(p);
    vec2 slope = vec2(bumps(p + vec2(e, 0)) - b, bumps(p + vec2(0, e)) - b) / e;
    vec3 earth = mix(vec3(0.120, 0.085, 0.050), vec3(0.205, 0.150, 0.092), smoothstep(0.35, 0.70, b)), moss = mix(vec3(0.060, 0.090, 0.022), vec3(0.120, 0.150, 0.036), b), dry = vec3(0.265, 0.215, 0.098);
    vec3 land = mix(earth, moss, smoothstep(0.40, 0.58, big + (b - 0.5) * 0.35)); land = mix(land, dry, smoothstep(0.54, 0.68, big2 + (b - 0.5) * 0.2) * 0.75); land = mix(land, m.color * mix(0.72, 1.28, big2) * mix(vec3(1.0), vec3(1.10, 0.98, 0.72), smoothstep(0.4, 0.7, big)), max(far, smoothstep(90.0, 120.0, r)));
    land *= 1.0 + ((grain - 0.5) * 0.95 + (grain2 - 0.5) * 0.55) * close; m.n = tilt(m.n, slope * (vPos.y < 0.0 ? 0.07 : 0.16) * close * (r < 90.0 ? 1.0 : 0.0));
    // the beach: its edge wanders, with small pebbles
    float beach = 1.0 - smoothstep(0.13, 0.25, vPos.y + (b - 0.5) * 0.20 + (big2 - 0.5) * 0.12), pebble = smoothstep(0.60, 0.68, texture(uNoise, p * 0.93 + 0.13).a) * close; vec3 shore = sand * mix(0.72, 1.22, b) * (1.0 + (grain - 0.5) * 0.7 * close); shore = mix(shore, mix(vec3(0.17, 0.165, 0.155), vec3(0.36, 0.33, 0.29), fract(big * 17.0)), pebble); m.color = mix(land, shore, beach); m.open = mix(m.open, 1.0, beach); m.rough = mix(0.96, mix(0.90, 0.60, pebble), beach); m.wet = beach * smoothstep(0.10, 0.03, vPos.y + (b - 0.5) * 0.10);
    // the path: stones at its edge stick out or are missing, earth and moss creep in
    if (side < 1.65 && river > 0.4) {
        Material s = m; s.n = normalize(vNormal); pavingMaterial(s, vUV); vec4 q = texture(uPaving, vUV / 5.12); float ragged = 1.06 - side + (texture(uNoise, p * 0.16 + 0.2).b - 0.5) * 0.75 + (b - 0.5) * 0.35, over = ragged + (q.b - 0.75) * 0.22 + (q.g - 0.5) * 0.15;
        vec3 gap = mix(earth * 0.72, moss * 0.95, smoothstep(0.42, 0.56, big2)) * (1.0 + (grain - 0.5) * 0.9 * close); s.color = mix(gap, s.color * mix(0.80, 1.16, big) * (1.0 + (grain - 0.5) * 0.42 * close), q.b);
        float dust = smoothstep(0.45, 0.0, ragged) * smoothstep(0.40, 0.62, b + (grain2 - 0.5) * 0.4); s.color = mix(s.color, earth * 1.15, dust * 0.72); s.color = mix(s.color, moss * 1.1, smoothstep(0.56, 0.66, big2 + (b - 0.5) * 0.3) * (1.0 - q.g) * 0.55);
        s.rough = mix(s.rough, 0.97, max(dust * 0.8, 1.0 - q.b)); float damp = smoothstep(0.57, 0.66, texture(uNoise, p * 0.052 + 0.63).a) * q.b; s.wet = damp * 0.8;
        float on = smoothstep(-0.03, 0.04, over); m.rough = mix(m.rough, s.rough, on); m.wet = max(m.wet, s.wet * on); m.color = mix(m.color, s.color, on); m.open = mix(m.open, s.open, on); m.n = normalize(mix(m.n, s.n, on * mix(1.0, q.b, 0.7) * (1.0 - dust * 0.6)));
    }
}
// the face is painted on: two eyes with lids, brows, a small smile
void face(inout Material m, vec3 p) {
    if (p.z < 0.12 || p.y < 0.9 || p.y > 1.25) return;
    float px = 0.0022; vec2 q = vec2(abs(p.x) - 0.092, p.y - 1.098); float white = length(q / vec2(0.046, 0.052)) - 1.0, look = 0.010; vec2 i = vec2(p.x - sign(p.x) * 0.092 - look, p.y - 1.094); float iris = length(i) - 0.0315, pupil = length(i) - 0.0175, spark = length(i - vec2(-0.011, 0.013)) - 0.0078, lid = q.y - 0.026 + q.x * 0.10;
    vec3 eye = vec3(0.86, 0.85, 0.82); eye = mix(vec3(0.085, 0.040, 0.020), eye, smoothstep(-px, px, iris)); eye = mix(vec3(0.008), eye, smoothstep(-px, px, pupil)); eye = mix(vec3(1.0), eye, smoothstep(-px, px, spark)); eye = mix(eye, m.color * 0.80, smoothstep(-px, px, lid));
    float in_ = 1.0 - smoothstep(-0.03, 0.03, white); vec3 base = m.color; m.color = mix(m.color, eye, in_); if (lid < 0.0) m.rough = mix(m.rough, 0.10, in_); float line_ = max(abs(white) * 0.048 - 0.0036, -(q.y - 0.004)); m.color = mix(vec3(0.012), m.color, smoothstep(-px * 0.6, px * 0.6, line_)); if (white < 0.02) m.color = mix(vec3(0.012), m.color, smoothstep(0.0, px, abs(lid) - 0.0030));
    vec2 b = vec2(abs(p.x) - 0.094, p.y - 1.176); float brow = max(abs(b.y - 0.006 + b.x * b.x * 5.0 - b.x * 0.10) - 0.0085 * (1.0 - smoothstep(0.02, 0.052, abs(b.x)) * 0.6), abs(b.x) - 0.050); m.color = mix(vec3(0.014, 0.011, 0.014), m.color, smoothstep(-px * 0.5, px * 0.5, brow));
    vec2 s = vec2(p.x - 0.006, p.y - 0.994); float smile = max(abs(s.y - s.x * s.x * 5.2 - s.x * 0.10) - 0.0040, abs(s.x) - 0.052); m.color = mix(vec3(0.090, 0.022, 0.016), m.color, smoothstep(-px * 0.5, px * 0.5, smile));
    float nose = length(vec2(p.x * 0.9, p.y - 1.044) / vec2(0.013, 0.007)) - 1.0; m.color = mix(base * 0.72, m.color, smoothstep(-0.5, 0.4, nose)); float blush = exp(-dot(vec2(abs(p.x) - 0.150, p.y - 1.030), vec2(abs(p.x) - 0.150, p.y - 1.030)) * 900.0); m.color = mix(m.color, vec3(0.74, 0.22, 0.12), blush * 0.28);
}

Material material() {
    Material m; m.n = normalize(vNormal); m.glow = vec3(0.0); m.color = vColor.rgb; m.open = 1.0; m.rough = 0.95; m.wet = 0.0;
    if (uMat == GROUND) groundMaterial(m);
    else if (uMat == PAVING) pavingMaterial(m, vUV);
    else if (uMat == MASONRY) { vec4 t = texture(uMasonry, vUV / 2.4); m.color = mix(vec3(0.15, 0.13, 0.105), vColor.rgb * mix(0.62, 1.12, t.r), t.b); m.rough = mix(0.97, t.a, t.b); m.wet = smoothstep(0.24, 0.06, vPos.y + (t.r - 0.5) * 0.2); if (uStep >= 6) m.n = bumped(uMasonryN, vUV / 2.4, m.n, 1.2); m.open = mix(1.0, texture(uMasonryN, vUV / 2.4).b, 0.5); }
    else if (uMat == STONE) { vec4 t = triplanar(uRock, vPos * 0.9, m.n); m.color *= mix(0.72, 1.18, t.r); m.rough = t.a; m.wet = smoothstep(0.17, 0.05, vPos.y + (t.r - 0.5) * 0.16); vec3 flat_ = m.n; if (uStep >= 6) m.n = bumpedRock(vPos * 0.9, m.n, 1.1); m.open = mix(1.0, triplanar(uRockN, vPos * 0.9, flat_).b, 0.55); }
    else if (uMat == BARK) { if (uStep >= 6) m.n = bumped(uBarkN, vec2(vUV.x, vUV.y * 0.6), m.n, 1.1); m.color *= mix(0.45, 1.25, texture(uBark, vec2(vUV.x, vUV.y * 0.6)).r), m.open = texture(uBarkN, vec2(vUV.x, vUV.y * 0.6)).b, m.rough = mix(0.98, 0.78, texture(uBark, vec2(vUV.x, vUV.y * 0.6)).g); }
    else if (uMat == IRON) m.rough = 0.36 + 0.30 * triplanar(uNoise, vPos * 1.7, m.n).r;
    else if (uMat == GLASS) { m.rough = 0.08; m.color = vec3(0.9, 0.7, 0.4); m.glow = vec3(9.0, 4.9, 1.75) * (0.75 + 0.5 * vUV.y * (1.0 - vUV.y)); }
    else if (uMat == HERO) { m.color = vColor.rgb * vColor.rgb; float k = vColor.a; m.rough = k > 0.9 ? 0.52 : k > 0.8 ? 0.40 : k > 0.6 ? 0.78 : k > 0.5 ? 0.90 : k > 0.3 ? 0.27 : 0.62; if (k > 0.9) face(m, vec3(vUV, vExtra.x)); }
    else if (uMat == GRASS) { float hue = vColor.r; m.color = mix(vec3(0.115, 0.215, 0.045), vec3(0.335, 0.365, 0.085), hue); m.open = mix(0.34, 1.0, smoothstep(0.0, 0.7, vUV.y)); m.rough = 0.50; }
    else if (uMat == LEAF) { float hue = vColor.r * 4.0; m.open = mix(0.42, 1.0, vColor.a * vColor.a); m.rough = 0.46; m.color = hue < 1.5 ? mix(vec3(0.085, 0.175, 0.030), vec3(0.260, 0.300, 0.055), hue) : hue < 2.5 ? vec3(0.80, 0.78, 0.72) : hue < 3.5 ? vec3(0.74, 0.075, 0.035) : vec3(0.80, 0.50, 0.06); }
    else if (uMat == FARTREE) { float s = texture(uNoise, vPos.xy * 0.06 + vPos.z * 0.041).g; m.color = mix(vec3(0.075, 0.130, 0.035), vec3(0.200, 0.215, 0.050), vColor.r * 0.7 + s * 0.5 - 0.1); if (vExtra.x > 0.5) m.color = mix(vec3(0.030, 0.065, 0.032), vec3(0.065, 0.100, 0.040), vColor.r); m.n = normalize(m.n + (vec3(s, texture(uNoise, vPos.zy * 0.11).r, texture(uNoise, vPos.xz * 0.09).b) - 0.5) * 1.4); }
    return m;
}

// Step 5. Shine: a smooth surface throws the sun and the sky back in one direction, a rough one spreads it until nothing is left.
vec3 sunShine(vec3 n, vec3 v, vec3 l, float rough, float f0) {
    vec3 h = normalize(v + l); float a = max(rough * rough, 0.012), a2 = a * a, nh = saturate(dot(n, h)), nl = saturate(dot(n, l)), nv = max(dot(n, v), 0.04), d = nh * nh * (a2 - 1.0) + 1.0;
    return vec3(min(a2 / (d * d) * 0.5 / mix(2.0 * nl * nv, nl + nv, a) * (f0 + (1.0 - f0) * pow(1.0 - saturate(dot(v, h)), 5.0)) * nl, 14.0));
}
vec3 skyShine(vec3 n, vec3 v, float rough, float f0) {
    vec3 r = reflect(-v, n); vec3 around = mix(vec3(0.075, 0.090, 0.050), skyColor(vec3(r.x, max(r.y, 0.02), r.z)), smoothstep(mix(0.10, -0.25, rough), mix(0.42, 0.85, rough), r.y));   // low down it is trees that are mirrored, not sky
    vec4 k = rough * vec4(-1.0, -0.0275, -0.572, 0.022) + vec4(1.0, 0.0425, 1.04, -0.04); float s = min(k.x * k.x, exp2(-9.28 * saturate(dot(n, v)))) * k.x + k.y; vec2 ab = vec2(-1.04, 1.04) * s + k.zw; return around * max(f0 * ab.x + ab.y, 0.0);
}
// Step 9. Subsurface scattering: a leaf or a blade of grass is thin. Sunlight goes in at the back, turns yellow-green inside and comes out towards you.
vec3 sunThrough(Material m, vec3 n, vec3 eye, float thin) {
    float behind = saturate(dot(-n, uSun)), towards = pow(saturate(dot(-eye, normalize(uSun + n * 0.25))), 3.0);   // most when you look towards the sun
    vec3 inside = pow(m.color, vec3(0.72)) * (m.color.r > m.color.g * 1.25 ? vec3(1.15, 0.75, 0.55) : vec3(1.02, 1.08, 0.40)); return inside * thin * (behind * 0.34 + towards * (0.30 + 0.70 * behind) * 0.95);
}
vec3 skylight(vec3 n) { float side = dot(n, normalize(vec3(uSun.x, 0, uSun.z))) * 0.5 + 0.5; vec3 up = mix(vec3(0.30, 0.38, 0.56), vec3(0.50, 0.44, 0.44), side), down = vec3(0.150, 0.125, 0.075); return mix(down, up, n.y * 0.5 + 0.5) * 0.72; }

void main() {
    Material m = material(); vec3 eye = normalize(uEye - vPos); bool plant = uMat == GRASS || uMat == LEAF; if (uMat != GROUND && dot(m.n, eye) < 0.0) m.n = -m.n; vec3 shade = plant ? normalize(m.n + vec3(0, 1.1, 0)) : m.n;
    float facing = saturate(dot(shade, uSun)), sun = facing > 0.0 || plant ? sunShadow(vPos, plant ? shade : normalize(vNormal), plant) : 0.0; if (vPos.y < 0.0) sun *= caustics(vPos);
    float open = uStep < 2 ? 1.0 : m.open * texture(uAO, gl_FragCoord.xy / uSize).r;   // step 2: less skylight in corners and gaps, and a little less sun
    vec3 light = SUN_COLOR * facing * sun * mix(0.72, 1.0, open) + skylight(shade) * open;
    for (int i = 0; i < uLampCount; i++) { vec3 d = uLamps[i] - vPos; float r2 = dot(d, d); if (r2 < 64.0) light += open * vec3(1.0, 0.52, 0.20) * 1.7 * saturate(dot(shade, d) / sqrt(r2) * 0.8 + 0.2) / (0.35 + r2) * (1.0 - r2 / 64.0); }
    vec3 c = m.color * light + m.glow;
    if (uStep >= 5 && vPos.y < 0.0) c *= 1.0 - 0.30 * m.wet;   // under water nothing shines
    else if (uStep >= 5 && uMat != GLASS && uMat != FARTREE) {
        float rough = mix(m.rough, 0.13, m.wet * 0.9), f0 = uMat == IRON ? 0.10 : plant ? 0.025 : 0.04, sky = open * open * (uMat == GROUND || uMat == PAVING ? 0.85 : 0.75) * (plant ? 0.5 : 1.0);
        c = m.color * (1.0 - 0.45 * m.wet) * light + m.glow + SUN_COLOR * sun * mix(0.5, 1.0, open) * (plant ? 0.45 : 1.0) * min(sunShine(m.n, eye, uSun, rough, f0), vec3(plant ? 0.5 : 5.0)) + skyShine(m.n, eye, rough, f0) * sky;
        for (int i = 0; i < uLampCount; i++) { vec3 d = uLamps[i] - vPos; float r2 = dot(d, d); if (r2 < 36.0) c += open * vec3(1.0, 0.52, 0.20) * 1.7 * sunShine(m.n, eye, d / sqrt(r2), max(rough, 0.16), f0) / (0.35 + r2) * (1.0 - r2 / 36.0); }
    }
    if (uStep >= 9 && plant) c += SUN_COLOR * sun * sunThrough(m, m.n, eye, uMat == GRASS ? smoothstep(0.05, 0.9, vUV.y) * 0.66 : 1.0) * mix(0.45, 1.0, open);
    if (uStep >= 10 && uMat == HERO) {   // step 10. Fresnel rim: where the hero's surface turns away from you, a thin warm edge lights up, strongest towards the sun
        vec3 rn = normalize(vNormal); float edge = 1.0 - saturate(dot(rn, eye)), thin = pow(smoothstep(0.30, 0.88, edge), 2.0), side = smoothstep(-0.32, 0.48, dot(rn, normalize(uSun + vec3(0, 0.15, 0))));
        c += SUN_COLOR * vec3(1.0, 0.80, 0.58) * thin * mix(0.04, 1.75, side) * smoothstep(-0.8, 0.0, rn.y) * mix(0.55, 1.0, m.open) * (0.45 + 0.9 * sqrt(max(m.color.r, 0.05)));
    }
    if (uStep >= 9 && uMat == FARTREE) c += SUN_COLOR * sun * m.color * vec3(1.5, 1.4, 0.5) * pow(saturate(dot(-eye, uSun)), 2.0) * pow(1.0 - saturate(dot(m.n, eye)), 2.0);
    oColor = vec4(c, uMat == GLASS ? 1.0 : 0.0);   // alpha: does this give light by itself? (step 7)
}
