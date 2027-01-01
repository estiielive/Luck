// The hero (and the other people of the film): skin, hair, knitted hoodie, twill trousers, leather shoes. The same 12 steps as the meadow, made for him; uHero says how many are on.
#include "common.glsl"
#include "shadow.glsl"
#include "caustics.glsl"
#include "shine.glsl"
in vec3 vPos, vLocal, vNormal, vAxis; in vec4 vPartsA, vPartsB, vSpot, vWrap, vTurn; out vec4 oColor;   // vSpot: open, thick, edge, rib
uniform vec4 uRiver, uFace[6]; uniform vec3 uColors[8], uIris, uBrow; 
// The film makes one program per part of the body (PART) and per kind of clothes (OUTFIT); NOFACE: skin, but not of the face; DRY: far from the river
#ifdef OUTFIT
const int uOutfit = OUTFIT;
#else
uniform int uOutfit;
#endif
// see src/person.h. uOutfit: 0 hoodie, 1 rubber raincoat, 2 cardigan, 3 wool coat
 uniform float uRiverHalf;
#ifdef FILM
const int uHero = 12;
#else
uniform int uHero;
#endif
uniform mat4 uEyesView; uniform sampler2D uAO, uEyes, uKnit, uKnitN, uTwill, uTwillN, uSkin, uSkinN, uStrands, uStrandsN;
const int SKIN = 0, HAIR = 1, BAND = 2, HOODIE = 3, PANTS = 4, SHOE = 5, SOLE = 6, CORD = 7;
const vec3 EARTH = vec3(0.165, 0.120, 0.072);

struct Look { vec3 color, n; float open, rough, f0, fuzz, eye, glint; };   // n: in the hero's own space. eye: 1 on the eyeball. glint: may glow
float cloud(vec2 p) { return texture(uNoise, p).r; }
float cloud3(vec3 p, vec3 n) { vec3 w = n * n; return texture(uNoise, p.zy).g * w.x + texture(uNoise, p.xz).g * w.y + texture(uNoise, p.xy).g * w.z; }

// ---- fabric: where are we on the threads? The pattern closes around the body without a visible join.
struct Cloth { vec2 uv, x, y; };
Cloth fabric(float tile) {
    float n = floor(vWrap.w + 0.5), a = atan(vWrap.y, vWrap.x) / 6.2831853, b = fract(a); vec2 da = vec2(dFdx(a), dFdy(a)), db = vec2(dFdx(b), dFdy(b)), d = dot(da, da) < dot(db, db) ? da : db; return Cloth(vec2(a * n, vWrap.z / tile), vec2(d.x * n, dFdx(vWrap.z) / tile), vec2(d.y * n, dFdy(vWrap.z) / tile));
}
// Mum's hair is combed back to her bun: the strands run over the head towards it. axis: along the strand
Cloth hairCloth(vec3 p, out vec3 axis) {
    axis = vAxis; if (uOutfit != 3 || length(p - vec3(0.0, 1.345, -0.205)) < 0.118) return fabric(0.10);
    const vec3 to = vec3(0.0, 0.724, -0.690), e2 = vec3(0.0, 0.690, 0.724); vec3 d = normalize(p - vec3(0.0, 1.12, 0.01)); axis = normalize(to - d * dot(to, d)); float a = atan(d.x, dot(d, e2)) / 6.2831853, b = fract(a), z = acos(clamp(dot(d, to), -0.999, 0.999)) * 1.5; vec2 da = vec2(dFdx(a), dFdy(a)), db = vec2(dFdx(b), dFdy(b)), k = dot(da, da) < dot(db, db) ? da : db; return Cloth(vec2(a * 9.0, z), vec2(k.x * 9.0, dFdx(z)), vec2(k.y * 9.0, dFdy(z)));
}
vec4 on(sampler2D t, Cloth c) { return textureGrad(t, c.uv, c.x, c.y); }
// Step 6: turn the surface's direction by a normal map. The shape itself stays as it is.
vec3 bumped(sampler2D map, Cloth c, vec3 n, float strength) {
    vec2 b = (on(map, c).rg * 2.0 - 1.0) * strength; vec3 dx = dFdx(vLocal), dy = dFdy(vLocal), a = cross(dy, n), e = cross(n, dx), t = a * c.x.x + e * c.y.x, s = a * c.x.y + e * c.y.y; float k = inversesqrt(max(max(dot(t, t), dot(s, s)), 1e-20)); return normalize(n + (t * b.x + s * b.y) * k);
}
vec3 slope(float height, vec3 n) {   // the same for a height known by formula (metres)
    vec3 dx = dFdx(vLocal), dy = dFdy(vLocal), a = cross(dy, n), e = cross(n, dx); float d = dot(dx, a); return normalize(n - (a * dFdx(height) + e * dFdy(height)) * (sign(d) / max(abs(d), 1e-12)));
}
float stitch(float edge, float at) { float along = (vLocal.x * 0.62 + vLocal.y + vLocal.z * 0.71) * 210.0; return (1.0 - smoothstep(0.0006, 0.0014, abs(edge - at))) * smoothstep(0.10, 0.30, abs(fract(along) - 0.5)); }

// ---- the face is drawn by formulas: two eyes with heavy lids, brows, a small smile
// uFace says how it looks at this moment.
float eyeShape(vec2 q) { return length(q / uFace[4].xy) - 1.0; }
float lidLine(vec2 q) { float shut = smoothstep(0.0, -0.030, uFace[0].z); return q.y - uFace[0].z + q.x * 0.10 * (1.0 - shut) - shut * 7.0 * q.x * q.x; }   // above it: the upper lid
float lowLine(vec2 q) { return uFace[0].w + 0.010 - q.x * q.x * 7.0 - q.y; }                                                                     // above zero: the lower lid
vec2 lipLine(vec2 s) { float u = clamp(abs(s.x) / uFace[2].z, 0.0, 1.0), round_ = 1.0 - u * u; return vec2(uFace[2].y * 0.30, -uFace[2].y) * sqrt(round_); }   // how far the upper and the lower lip have moved
float mouthShape(vec2 s, float curve) { vec2 l = lipLine(s); return max(max(curve - l.x, l.y - curve), abs(s.x) - uFace[2].z); }
float faceHeight(vec2 p) {   // metres the skin stands out: nose, lids, lips, brows
    vec2 q = vec2(abs(p.x) - 0.092, p.y - 1.098), s = vec2(p.x - 0.006, p.y - 0.994); float lid = lidLine(q), white = eyeShape(q), curve = s.y - s.x * s.x * uFace[2].x - s.x * uFace[2].w, mouth = 1.0 - smoothstep(uFace[2].z * 0.58, uFace[2].z * 1.12, abs(s.x)); vec2 lips = lipLine(s);
    float h = 0.0098 * exp(-dot(p - vec2(0, 1.050), (p - vec2(0, 1.050)) * vec2(3600.0, 5200.0))) + 0.0012 * exp(-p.x * p.x * 3200.0 - pow(max(abs(p.y - 1.080) - 0.015, 0.0), 2.0) * 1500.0);
    h += 0.0032 * exp(-pow((white - 0.10) * 9.0, 2.0)) * smoothstep(-0.05, 0.02, abs(q.y)) + (lid > 0.0 && white < 0.0 ? 0.0045 * smoothstep(0.0, 0.006, lid) : 0.0) + (lowLine(q) > 0.0 && white < 0.0 ? 0.0030 * smoothstep(0.0, 0.006, lowLine(q)) : 0.0);
    h += mouth * (0.0040 * exp(-pow((curve - lips.x - 0.0085) / 0.0060, 2.0)) + 0.0052 * exp(-pow((curve - lips.y + 0.0100) / 0.0070, 2.0)) - 0.0035 * exp(-pow(mouthShape(s, curve) / 0.0026, 2.0)));
    if (uFace[3].z > 0.01) { vec2 w = vec2(q.x - 0.006 - 0.004 * sin(p.y * 90.0), p.y - 1.050); h += 0.0034 * exp(-w.x * w.x * 60000.0) * smoothstep(-0.115 * uFace[3].z - 0.004, -0.115 * uFace[3].z + 0.004, w.y) * step(w.y, 0.004); }   // a tear
    return h;
}
void face(inout Look m, vec3 p) {
    if (p.z < 0.12 || p.y < 0.88 || p.y > 1.25) return;
    float px = max(0.0011, length(fwidth(p.xy)) * 0.7), sgn = sign(p.x); vec2 q = vec2(abs(p.x) - 0.092, p.y - 1.098), i = vec2(p.x - sgn * 0.092 - uFace[0].x, p.y - 1.098 - uFace[0].y) / uFace[4].z; float white = eyeShape(q), r = length(i), lid = max(lidLine(q), lowLine(q)), inside = (1.0 - smoothstep(-0.02, 0.02, white));
    vec3 skin = m.color, iris = vec3(0.085, 0.040, 0.020), ball = vec3(0.80, 0.79, 0.76);
    if (uHero >= 3) {   // the finest noise makes the iris: threads that run to the pupil, a dark ring, veins in the white
        float an = atan(i.y, i.x), threads = texture(uNoise, vec2(an * 0.85, r * 1.6)).a, coarse = texture(uNoise, vec2(an * 0.32 + 0.3, 0.2)).b; iris = mix(vec3(0.050, 0.020, 0.009), vec3(0.260, 0.120, 0.045), smoothstep(0.30, 0.72, threads) * 0.8 + coarse * 0.25); iris *= mix(1.7, 0.65, smoothstep(-0.026, 0.022, i.y)); iris = mix(iris, iris * 0.18, smoothstep(0.0235, 0.0315, r)); iris *= mix(0.4, 1.0, smoothstep(0.0165, 0.0215, r)); iris *= uIris;
        float vein = 1.0 - smoothstep(0.0, 0.035, abs(texture(uNoise, p.xy * vec2(1.5, 3.2) + 0.21).a - 0.5)); ball = mix(ball, vec3(0.78, 0.60, 0.54), 0.35 * smoothstep(-0.35, 0.0, white)); ball = mix(ball, vec3(0.70, 0.30, 0.24), vein * 0.22 * smoothstep(-0.55, -0.05, white));
    }
    vec3 eye = mix(iris, ball, smoothstep(-px, px, r - 0.0315)); eye = mix(vec3(0.006), eye, smoothstep(-px, px, r - 0.0165 * uFace[3].x)); float spark = 1.0 - smoothstep(-px, px, length(i - vec2(-0.011, 0.013)) - 0.0068); eye = mix(eye, vec3(1.0), spark);
    if (uHero >= 2) eye *= mix(0.42, 1.0, smoothstep(0.0, 0.016, -lid)) * mix(0.55, 1.0, smoothstep(0.0, 0.16, -white));   // step 2: the lid shades the eye
    float open = lid < 0.0 ? inside : 0.0; m.color = mix(m.color, mix(eye, skin * 0.80, smoothstep(-px, px, lid)), inside); m.eye = open; m.glint = spark * open;
    if (uHero >= 4 && open > 0.5) {   // the eyeball is round, and the clear dome over the iris rounder still
        vec2 d = vec2(p.x - sgn * 0.092, q.y) / 0.074; if (r < 0.036) d = mix(i / 0.060, d, smoothstep(0.028, 0.036, r)); m.n = normalize(vec3(d + m.n.xy * 0.45, sqrt(max(1.0 - dot(d, d), 0.1))));
    }
    float crease = max(abs(white) * 0.048 - 0.0032, -(q.y - 0.004)); m.color = mix(vec3(0.012), m.color, smoothstep(-px * 0.6, px * 0.6, crease)); if (white < 0.02) m.color = mix(vec3(0.012), m.color, smoothstep(0.0, px, abs(lidLine(q)) - 0.0026 - 0.0016 * uFace[4].w)); if (white < 0.02 && uFace[0].w > -0.050) m.color = mix(skin * 0.45, m.color, smoothstep(0.0, px, abs(lowLine(q)) - 0.0012));
    if (uFace[4].w > 0.0) { float k = q.x - uFace[4].x * 0.72, ln = abs(lidLine(q) + max(uFace[0].z - uFace[4].y * 0.62, 0.0) - k * 0.55 - 0.002) - 0.0042 * (1.0 - smoothstep(0.0, 0.026, k)), lash = max(ln, max(-k, k - 0.026)); m.color = mix(vec3(0.012), m.color, max(smoothstep(-px * 0.5, px * 0.5, lash), 1.0 - uFace[4].w)); }   // lashes, swept outwards
    vec2 b = vec2(abs(p.x) - 0.094, p.y - 1.176 - uFace[1].x - uFace[1].z * sgn); float hairs = uHero >= 3 ? (texture(uStrands, vec2(b.x * 9.0 + b.y * 14.0, b.y * 3.0)).r - 0.5) * 0.0060 * smoothstep(-0.01, 0.03, abs(b.x) - 0.01) : 0.0, brow = max(abs(b.y - 0.006 + b.x * b.x * uFace[1].w - b.x * uFace[1].y) - 0.0085 * (1.0 - smoothstep(0.02, 0.052, abs(b.x)) * 0.6), abs(b.x) - 0.050) + hairs;
    float inBrow = 1.0 - smoothstep(-px * 0.5, px * 0.5, brow); m.color = mix(m.color, uBrow, inBrow);
    vec2 s = vec2(p.x - 0.006, p.y - 0.994); float curve = s.y - s.x * s.x * uFace[2].x - s.x * uFace[2].w, hole = mouthShape(s, curve), smile = max(hole - 0.0036, abs(s.x) - uFace[2].z); vec2 gapes = lipLine(s); float lips = (1.0 - smoothstep(uFace[2].z * 0.65, uFace[2].z * 0.96, abs(s.x))) * (1.0 - smoothstep(0.010, 0.017, max(curve - gapes.x, gapes.y - curve) + 0.002));
    if (uHero >= 3) m.color = mix(m.color, skin * vec3(0.90, 0.62, 0.58), lips * 0.75);
    m.color = mix(vec3(0.080, 0.020, 0.015), m.color, smoothstep(-px * 0.5, px * 0.5, smile));
    if (hole < -0.0015) {   // an open mouth: dark, with a row of teeth and a tongue
        vec3 inner = vec3(0.045, 0.008, 0.008); float tongue = length((s - vec2(0.0, uFace[2].x * s.x * s.x + gapes.y - 0.001)) / vec2(uFace[2].z * 0.62, max(uFace[2].y * 0.55, 0.004))) - 1.0; inner = mix(vec3(0.42, 0.085, 0.070), inner, smoothstep(-0.12, 0.12, tongue));
        inner = mix(inner, vec3(0.74, 0.71, 0.64), uFace[3].w * smoothstep(-px, px, curve - gapes.x + min(0.0075, uFace[2].y * 0.45)) * smoothstep(0.006, 0.012, uFace[2].y)); m.color = mix(m.color, inner, smoothstep(0.0, -px, hole + 0.0015)); m.rough = 0.35;
    }
    float nose = length(vec2(p.x * 0.9, p.y - 1.044) / vec2(0.013, 0.007)) - 1.0; if (uHero < 6) m.color = mix(skin * 0.72, m.color, smoothstep(-0.5, 0.4, nose)); vec2 cheek = vec2(abs(p.x) - 0.150, p.y - 1.030); m.color = mix(m.color, vec3(0.66, 0.18, 0.10), exp(-dot(cheek, cheek) * 900.0) * uFace[3].y * (1.0 - open));
    // step 5 on the face: forehead, nose and lips are a little oily, the cheeks are dull, the eyes are wet
    float oily = 0.55 * exp(-dot(p - vec3(0, 1.048, 0.29), p - vec3(0, 1.048, 0.29)) * 2600.0) + 0.40 * (1.0 - smoothstep(0.03, 0.10, abs(p.x))) * smoothstep(1.13, 1.17, p.y); m.rough = mix(m.rough, 0.34, saturate(oily)); m.rough = mix(m.rough, 0.27, lips); m.rough = mix(m.rough, 0.70, inBrow); m.rough = mix(m.rough, 0.06, open);
    if (uFace[3].z > 0.01) { vec2 w = vec2(q.x - 0.006 - 0.004 * sin(p.y * 90.0), p.y - 1.050); float wet = smoothstep(0.0062, 0.0042, abs(w.x)) * smoothstep(-0.115 * uFace[3].z - 0.003, -0.115 * uFace[3].z + 0.003, w.y) * step(w.y, 0.004); m.rough = mix(m.rough, 0.10, wet); m.color = mix(m.color, m.color * 1.25 + 0.05, wet); }
    if (uOutfit == 2) { float lines = 0.0; for (int k = 0; k < 3; k++) lines = max(lines, (1.0 - smoothstep(0.0, 0.0022, abs(length(q - vec2(-0.006, 0.012)) - 0.066 - float(k) * 0.009))) * smoothstep(0.35, 0.8, dot(normalize(q), normalize(vec2(k == 2 ? 0.2 : 1.0, k == 0 ? -0.35 : -0.9))))); m.color *= 1.0 - 0.30 * lines * (1.0 - open); }   // Abel has laughed a lot
    if (uHero >= 6 && open < 0.5) {   // nose, lids and lips catch the light, painted by direction only
        const float e = 0.0012; float h = faceHeight(p.xy); vec2 g = vec2(faceHeight(p.xy + vec2(e, 0)) - h, faceHeight(p.xy + vec2(0, e)) - h) / e; g *= 1.0 - inBrow * 0.5; m.n = normalize(m.n - vec3(g * 0.75, 0.0)); if (inBrow > 0.2) m.n = normalize(m.n + vec3((texture(uStrandsN, vec2(b.x * 9.0 + b.y * 14.0, b.y * 3.0)).rg - 0.5) * 1.2, 0.0));
    }
}

Look dress(int part, vec3 p) {
    Look m = Look(uColors[part], normalize(vNormal), vSpot.x, 0.9, 0.04, 0.0, 0.0, 0.0); vec3 n = m.n; float edge = vSpot.z, rib = vSpot.w, patches = cloud3(p * 0.9, n), bumps = cloud3(p * 5.0 + 0.3, n), grains = cloud3(p * 31.0, n);
    // step 3: earth from the path sticks to shoes and trouser legs, with a ragged upper edge
    float dust = uHero < 3 ? 0.0 : smoothstep(0.0, 1.0, (0.115 - p.y) / 0.10 + (bumps - 0.5) * 1.7 + (patches - 0.5) * 1.2) * (0.35 + 0.65 * grains);
    if (part == SKIN) {
        if (uHero >= 3) { float ear = smoothstep(0.272, 0.290, abs(p.x)) * step(0.95, p.y); m.color *= mix(vec3(0.86, 0.80, 0.76), vec3(1.10, 1.12, 1.14), patches); m.color *= mix(vec3(0.94, 0.90, 0.88), vec3(1.05), bumps); m.color = mix(m.color, m.color * vec3(1.10, 0.66, 0.58), ear * 0.7); m.color *= mix(0.92, 1.06, grains);
            vec2 q = vec2(abs(p.x) - 0.10, p.y - 1.035); float where = exp(-dot(q, q * vec2(260.0, 900.0))) * step(0.1, p.z); vec2 c = floor(p.xy * 95.0), f = fract(p.xy * 95.0) - 0.5; vec3 h = fract(sin(vec3(dot(c, vec2(127.1, 311.7)), dot(c, vec2(269.5, 183.3)), dot(c, vec2(419.2, 371.9)))) * 43758.5); m.color *= 1.0 - 0.30 * uFace[5].z * where * step(0.62, h.z) * (1.0 - smoothstep(0.10, 0.24, length(f - (h.xy - 0.5) * 0.5))); }   // freckles
        vec4 t = texture(uSkin, p.xy / 0.06) * n.z * n.z + texture(uSkin, p.zy / 0.06) * n.x * n.x + texture(uSkin, p.xz / 0.06) * n.y * n.y; m.rough = mix(0.46, 0.64, t.a); m.f0 = 0.030;
        if (uHero >= 6) { vec2 x = texture(uSkinN, p.zy / 0.06).rg - 0.5, y = texture(uSkinN, p.xz / 0.06).rg - 0.5, z = texture(uSkinN, p.xy / 0.06).rg - 0.5; m.n = normalize(n + (vec3(0, x.y, x.x) * n.x * n.x + vec3(y.x, 0, y.y) * n.y * n.y + vec3(z, 0) * n.z * n.z) * 0.85); }
        m.color *= mix(vec3(1.0), vec3(0.50, 0.40, 0.36), uFace[5].y * smoothstep(-0.012, 0.012, p.x + (bumps - 0.5) * 0.010));   // sun from one side only, for years
#ifndef NOFACE
        face(m, p);
#endif
    } else if (part == HAIR) {
        vec3 along; Cloth c = hairCloth(p, along); if (uOutfit != 3 && p.z > 0.0 && p.y < 1.06) { vec2 q = vec2(atan(p.x, p.z + 0.06) * 2.1 + (bumps - 0.5) * 0.10, p.y * 5.0 + abs(p.x) * 2.0); c = Cloth(q, dFdx(q), dFdy(q)); }   // a beard hangs down
        vec4 t = on(uStrands, c); if (uHero >= 3) m.color *= mix(0.35, 1.75, t.r) * mix(vec3(1.0), vec3(1.9, 1.35, 0.95), smoothstep(0.45, 1.0, rib) * 0.7) * mix(0.8, 1.2, patches); m.rough = t.a; if (uHero >= 6) { m.n = bumped(uStrandsN, c, n, 1.15); m.open *= mix(0.55, 1.0, t.b); } m.f0 = 0.045;
    } else if (part == HOODIE && uOutfit == 1) {   // a rubber raincoat: smooth, a little shiny, creased
        float h = 0.0040 * cloud3(p * 1.7 + 0.2, n) + 0.0012 * bumps, seam = 1.0 - smoothstep(0.0, 0.0022, edge); if (uHero >= 3) m.color *= mix(0.80, 1.16, patches) * mix(0.94, 1.05, grains); m.rough = mix(0.26, 0.46, bumps); m.f0 = 0.045; m.open *= 1.0 - 0.45 * seam; if (uHero >= 6) { m.n = normalize(n + (slope(h - 0.0018 * seam, n) - n) * 1.0); m.color = mix(m.color, vec3(0.62, 0.70, 0.74), stitch(edge, 0.0046) * 0.7); }
    } else if (part == BAND && uOutfit == 1) { m.rough = 0.42; m.color *= mix(0.8, 1.15, patches);
    } else if (part == HOODIE || part == BAND) {
        bool band = part == BAND; Cloth c = fabric(uOutfit == 3 ? 0.0150 : 0.0336); vec4 t = on(uKnit, c); float ribs = sin(atan(vWrap.y, vWrap.x) * floor(vWrap.w + 0.5) * 5.0);
        if (uHero >= 3) {
            float worn = smoothstep(0.50, 0.85, patches * 0.7 + bumps * 0.4) * (0.5 + 0.5 * smoothstep(0.70, 0.82, p.y)); m.color *= mix(0.62, 1.42, t.r) * mix(0.80, 1.16, patches); m.color = mix(m.color, m.color * 1.9 + (band ? vec3(0.05, 0.02, 0.015) : vec3(0.010, 0.011, 0.013)), worn * (band ? 0.25 : 0.65));
        }
        m.rough = mix(0.97, 0.80, t.b * smoothstep(0.35, 0.75, patches)); m.fuzz = band ? 0.7 : 1.0; float seam = 1.0 - smoothstep(0.0, 0.0022, edge); if (uHero >= 2) m.open *= 1.0 - 0.45 * seam;
        if (uHero >= 6) { m.n = bumped(uKnitN, c, n, band ? 0.85 : 1.0); m.open *= on(uKnitN, c).b; float h = -0.0022 * (1.0 - smoothstep(0.0, 0.0030, edge)) + rib * ribs * (band ? 0.0 : 0.00095); m.n = normalize(m.n + slope(h, n) - n); if (rib > 0.5 && !band) m.open *= 0.72 + 0.28 * ribs; float s = stitch(edge, 0.0042); m.color = mix(m.color, m.color * 2.6 + 0.012, s * (band ? 0.2 : 0.7)); }
        if (uOutfit == 2 && band) { float check = step(0.5, fract(p.x * 14.0)) * 0.5 + step(0.5, fract((p.z + p.y) * 14.0)) * 0.5; m.color *= mix(0.72, 1.35, check); }   // tweed
        if (uFace[5].x > 0.0 && !band) {   // years in the same hoodie: bleached, dusty, with holes and loose threads
            float old = uFace[5].x, hole = cloud3(p * 2.3 + 0.61, n) + (grains - 0.5) * 0.10, at_ = mix(0.92, 0.775, old); m.color = mix(m.color, m.color * 1.6 + vec3(0.016, 0.015, 0.014), old * smoothstep(0.25, 0.8, patches)); m.color = mix(m.color, EARTH * 0.45, old * 0.22 * smoothstep(0.50, 0.80, bumps)); float in_ = smoothstep(at_, at_ + 0.012, hole); m.color = mix(m.color, vec3(0.15, 0.145, 0.14), smoothstep(at_ - 0.035, at_, hole) * 0.6); m.color = mix(m.color, uColors[SKIN] * 0.16, in_); m.open *= 1.0 - 0.45 * in_;
        }
    } else if (part == PANTS) {
        Cloth c = fabric(0.024); vec4 t = on(uTwill, c); float knee = exp(-pow((p.y - 0.30) / 0.055, 2.0)) * smoothstep(0.0, 0.5, n.z);
        if (uHero >= 3) { m.color *= mix(0.65, 1.38, t.r) * mix(0.78, 1.18, patches); m.color = mix(m.color, m.color * 2.0 + 0.010, saturate(knee * (0.35 + bumps) + smoothstep(0.60, 0.8, bumps) * 0.4) * 0.6); m.color = mix(m.color, EARTH * 0.8, dust * 0.55); }
        m.rough = mix(0.95, 0.74, t.b * mix(0.4, 1.0, knee)); m.fuzz = 0.55; if (uHero >= 2) m.open *= 1.0 - 0.4 * (1.0 - smoothstep(0.0, 0.0018, edge));
        if (uHero >= 6) { m.n = bumped(uTwillN, c, n, 0.95); m.open *= on(uTwillN, c).b; float h = -0.0018 * (1.0 - smoothstep(0.0, 0.0026, edge)) + 0.0011 * (bumps - 0.5); m.n = normalize(m.n + slope(h, n) - n); m.color = mix(m.color, m.color * 2.4 + 0.012, max(stitch(edge, 0.0036), stitch(edge, 0.0062)) * 0.6); }
    } else if (part == SHOE) {
        float crease = smoothstep(0.35, 0.65, bumps) * smoothstep(0.035, 0.055, rib) * (1.0 - smoothstep(0.075, 0.095, rib)), scuff = uHero < 3 ? 0.0 : smoothstep(0.52, 0.80, bumps * 0.85 + patches * 0.25) * smoothstep(0.07, 0.13, rib);
        if (uHero >= 3) { m.color *= mix(0.70, 1.18, patches); m.color = mix(m.color, vec3(0.42, 0.10, 0.08), scuff * 0.40); m.color = mix(m.color, EARTH, dust * 0.60 * smoothstep(0.075, 0.03, p.y)); }
        m.rough = mix(mix(0.24, 0.42, grains), 0.80, max(scuff * 0.8, dust * 0.7 * smoothstep(0.075, 0.03, p.y))); m.f0 = 0.05; if (uHero >= 2) m.open *= 1.0 - 0.5 * (1.0 - smoothstep(0.0, 0.0016, edge)); if (uHero >= 6) { float h = -0.0016 * (1.0 - smoothstep(0.0, 0.0020, edge)) - 0.0022 * crease * sin(rib * 520.0 + bumps * 9.0) + 0.0005 * grains; m.n = slope(h, n); m.color = mix(m.color, vec3(0.75, 0.62, 0.52), max(stitch(edge, 0.0034), stitch(edge, 0.0058)) * 0.85); }
    } else if (part == SOLE) {
        if (uHero >= 3) { m.color *= mix(0.78, 1.10, patches) * mix(0.90, 1.06, grains); m.color = mix(m.color, EARTH, saturate(dust * 0.85)); } m.rough = 0.72; if (uHero >= 6) { float h = 0.0011 * sin(p.y * 1150.0); m.n = slope(h, n); }
    } else if (uOutfit != 0) { m.rough = 0.35; m.f0 = 0.05; m.color *= mix(0.8, 1.15, patches);
    } else { float twist = sin(vWrap.z * 900.0 + atan(vWrap.y, vWrap.x) * 2.0); if (uHero >= 3) m.color *= mix(0.62, 1.05, twist * 0.5 + 0.5) * mix(0.8, 1.1, grains); m.rough = 0.85; if (uHero >= 6) m.n = normalize(n + vAxis * twist * 0.35); if (rib > 0.5) { m.n = n; if (uHero >= 5) { m.rough = 0.22; m.f0 = 0.55; m.color = vec3(0.16, 0.155, 0.15); } } }
    return m;
}

// Step 4: what do the eyes (and, blurred, everything shiny on him) mirror? The picture from the camera in his eyes, and the sky where that picture ends.
vec3 mirrored(vec3 r, float rough) {
    vec3 far = around(r, rough); vec4 q = uEyesView * vec4(r, 0.0); if (q.w <= 0.0) return far; vec2 uv = q.xy / q.w * 0.5 + 0.5; float edge = max(abs(uv.x - 0.5), abs(uv.y - 0.5)); return mix(min(textureLod(uEyes, uv, rough * 7.5).rgb, vec3(6.0)), far, smoothstep(0.38, 0.49, edge));
}
// Step 8: the river throws the sun back up. Ripples turn it into a moving net of light on whoever stands beside it, brightest near the water.
vec3 waterLight(vec3 p, vec3 n) {
    float up = max(p.y, 0.0) / uSun.y; vec2 w = p.xz + uSun.xz * up; vec2 d = w - uRiver.xy; float across = abs(uRiver.z * d.y - uRiver.w * d.x), on_ = 1.0 - smoothstep(uRiverHalf - 0.75, uRiverHalf - 0.30, across); if (on_ <= 0.0 || p.y < -0.02) return vec3(0.0);
    vec2 q = w * vec2(1.0, 0.8) + (vec2(texture(uNoise, w * 0.11 + uTime * vec2(0.007, -0.012)).r, texture(uNoise, w * 0.11 + 0.5 - uTime * 0.009).g) - 0.5) * 1.1; float net = lightNet(q * 2.1, uTime * 1.1) * 0.8 + lightNet(q * 3.3 + 4.7, uTime * 1.4) * 0.4; net *= net * 1.5 + 0.3;
    float facing = saturate(dot(n, normalize(vec3(uSun.x, -uSun.y, uSun.z))) * 0.75 + 0.25); return SUN_COLOR * net * facing * on_ * exp(-up * 0.32) * 0.75 * sunShadow(vec3(w.x, 0.02, w.y), vec3(0, 1, 0), false);
}
float ownShadow(vec3 p, vec3 n) { vec2 q = abs((uCascade[4] * vec4(p, 1.0)).xy - 0.5); return max(q.x, q.y) < 0.48 ? cascadeShadow(4, p, n, false) : sunShadow(p, n, false); }

void main() {
    // which part of him is this? The corners know their distance to every part, so the border runs smoothly between them
#ifdef PART
    const int a = PART; vec3 p = vLocal; Look m = dress(PART, p);   // all of this triangle belongs to one part
#else
    float d[8] = float[8](vPartsA.x, vPartsA.y, vPartsA.z, vPartsA.w, vPartsB.x, vPartsB.y, vPartsB.z, vPartsB.w); vec3 p = vLocal;
    if (uHero >= 3) { float lock = texture(uStrands, vec2(atan(p.x, p.z) * 2.2, p.y * 3.0)).r - 0.5, fray = cloud(p.xy * 9.0 + p.z * 7.0) - 0.5; d[HAIR] += lock * 0.007; d[BAND] += fray * 0.0035; d[SOLE] += fray * 0.0025; }   // step 3: hairs reach into the skin, the band's edge is worn
    int a = 0, b = 1; for (int i = 1; i < 8; i++) if (d[i] < d[a]) a = i; if (a == 1) b = 0; for (int i = 0; i < 8; i++) if (i != a && d[i] < d[b]) b = i;
    Look m = dress(a, p); m.color = mix(m.color, uColors[b], saturate(0.5 - (d[b] - d[a]) / (2.5 * length(fwidth(p)))));
#endif

    vec4 t4 = normalize(vTurn); mat3 turn = mat3(1.0 - 2.0 * (t4.y * t4.y + t4.z * t4.z), 2.0 * (t4.x * t4.y + t4.z * t4.w), 2.0 * (t4.x * t4.z - t4.y * t4.w), 2.0 * (t4.x * t4.y - t4.z * t4.w), 1.0 - 2.0 * (t4.x * t4.x + t4.z * t4.z), 2.0 * (t4.y * t4.z + t4.x * t4.w), 2.0 * (t4.x * t4.z + t4.y * t4.w), 2.0 * (t4.y * t4.z - t4.x * t4.w), 1.0 - 2.0 * (t4.x * t4.x + t4.y * t4.y)); vec3 n = turn * normalize(m.n), g = turn * normalize(vNormal), eye = normalize(uEye - vPos); if (dot(g, eye) < 0.0) { g = -g; n = -n; }
    float facing = saturate(dot(n, uSun)), sun = uHero < 1 ? 1.0 : dot(g, uSun) > -0.25 ? ownShadow(vPos, g) : 0.0; 
#ifndef DRY
    if (uHero >= 8 && vPos.y < 0.0) sun *= caustics(vPos);
#endif
    float open = uHero < 2 ? 1.0 : m.open * m.open * mix(1.0, texture(uAO, gl_FragCoord.xy / uSize).r, 0.6);
    vec3 diffuse = SUN_COLOR * 0.80 * facing * sun * mix(0.70, 1.0, open);
    if (uHero >= 9 && a == SKIN && m.eye < 0.5) {   // step 9: light wanders under the skin before it comes out. Red goes furthest, so the edge between light and shade is warm and soft
        float w = dot(g, uSun), l = dot(n, uSun); vec3 far = vec3(0.15, 0.080, 0.045), soft = max(vec3(0.0), (vec3(mix(l, w, 0.7), mix(l, w, 0.35), l) + far) / (1.0 + far)); diffuse = SUN_COLOR * 0.80 * pow(soft, vec3(1.25, 1.12, 1.05)) * vec3(pow(sun, 0.80), pow(sun, 0.93), sun) * mix(0.70, 1.0, open);
    }
    vec3 light = diffuse + skylight(n) * open;
    light += uFill * vec3(1.0, 0.84, 0.66) * open * saturate(dot(n, normalize(normalize(uEye - vPos) + vec3(0.0, 0.45, 0.0))) * 0.75 + 0.25);
    for (int i = 0; i < uLampCount; i++) { vec3 l = uLamps[i] - vPos; float r2 = dot(l, l); if (r2 < 64.0) light += open * vec3(1.0, 0.52, 0.20) * 1.7 * uLampPower * saturate(dot(n, l) / sqrt(r2) * 0.8 + 0.2) / (0.35 + r2) * (1.0 - r2 / 64.0); }
#ifndef DRY
    if (uHero >= 8) light += waterLight(vPos, n) * mix(0.4, 1.0, open);
#endif
    vec3 color = m.color * light; float glow = 0.0; bool wet = vPos.y < 0.0;

    if (uHero >= 4 && m.eye > 0.5) color += mirrored(reflect(-eye, n), 0.0) * (0.05 + 0.95 * pow(1.0 - saturate(dot(n, eye)), 4.0)) * 2.2 * mix(0.5, 1.0, open);   // step 4
    if (uHero >= 5 && !wet) {
        float sky = open * open;
        if (a == HAIR) {   // hair shines in bands across the strands
            vec3 along; Cloth hc = hairCloth(p, along); vec3 t = normalize(turn * along + n * (on(uStrands, hc).r - 0.5) * 0.5), h = normalize(eye + uSun); float th = dot(t, h), sh = sqrt(max(1.0 - th * th, 0.0)); color += SUN_COLOR * sun * saturate(dot(g, uSun) * 0.7 + 0.3) * (pow(sh, 90.0) * 0.10 + pow(sh, 22.0) * vec3(0.060, 0.042, 0.030)) * open; vec3 up = normalize(eye + vec3(0, 1, 0)); float tu = dot(t, up); color += mirrored(reflect(-eye, n), 0.55) * (0.020 + 0.075 * pow(sqrt(max(1.0 - tu * tu, 0.0)), 14.0)) * sky;
        } else {
            color += SUN_COLOR * sun * min(sunShine(n, eye, uSun, m.rough, m.f0), vec3(6.0)) * mix(0.5, 1.0, open); if (m.eye < 0.5) color += mirrored(reflect(-eye, n), m.rough) * mirrorShare(n, eye, m.rough, m.f0) * sky * (m.f0 > 0.3 ? 1.4 : 0.8);
            if (m.fuzz > 0.0) { float grazing = pow(1.0 - saturate(dot(n, eye)), 3.0); color += (skylight(n) * open * 0.055 + SUN_COLOR * sun * saturate(dot(n, uSun) + 0.25) * 0.030) * grazing * m.fuzz; }   // fine hairs on the fabric catch the light at its edge
        }
        for (int i = 0; i < uLampCount; i++) { vec3 l = uLamps[i] - vPos; float r2 = dot(l, l); if (r2 < 36.0) color += open * vec3(1.0, 0.52, 0.20) * 1.7 * uLampPower * sunShine(n, eye, l / sqrt(r2), max(m.rough, 0.12), m.f0) / (0.35 + r2) * (1.0 - r2 / 36.0); }
    }
    if (uHero >= 9) {   // the thin parts let the sun through: ears and fingers glow red, hair tips brown, the ends of the headband bright red
        float behind = saturate(dot(-g, uSun) * 0.75 + 0.25), towards = pow(saturate(dot(-eye, uSun)), 2.0), thick = vSpot.y; vec3 through = vec3(0.0);
        if (a == SKIN) through = vec3(1.0, 0.24, 0.09) * exp(-thick * vec3(24.0, 42.0, 60.0)) * 0.42; else if (a == HAIR) through = (uOutfit == 0 ? vec3(0.34, 0.15, 0.055) : uColors[HAIR] * 0.8 + vec3(0.10, 0.05, 0.02)) * smoothstep(0.30, 1.0, vSpot.w) * 0.24 * (0.55 + 0.9 * on(uStrands, fabric(0.10)).r); else if (a == BAND && uOutfit == 0) through = vec3(0.95, 0.03, 0.02) * exp(-thick * 45.0) * 0.55;
        if (through.r > 0.004) color += SUN_COLOR * through * behind * (0.45 + 0.9 * towards) * ownShadow(vPos + uSun * (min(thick, 0.06) + 0.02), uSun);
    }
    if (uHero >= 10) {   // step 10. Fresnel rim: a thin warm edge where he turns away from you, strongest on the sun's side
        float edge = 1.0 - saturate(dot(g, eye)), thin = pow(smoothstep(0.42, 0.84, edge), 1.6) * 1.9, side = smoothstep(-0.62, 0.22, dot(g, normalize(uSun + vec3(0, 0.15, 0))));
        if (thin * side > 0.004) color += SUN_COLOR * vec3(1.0, 0.80, 0.58) * thin * side * smoothstep(-0.8, 0.0, g.y) * mix(0.12, 1.0, ownShadow(vPos + g * 0.07 + uSun * 0.09, uSun)) * mix(0.4, 1.0, open) * (1.0 - 0.6 * facing * sun) * (a == HAIR ? vec3(0.55, 0.42, 0.30) : a == SKIN ? vec3(0.95, 0.62, 0.42) : 0.30 + m.color * 0.9);
    }
    if (uHero >= 7) { float top = max(color.r, max(color.g, color.b)); glow = max(m.glint * 0.9, smoothstep(2.6, 5.5, top) * 0.8); if (m.glint > 0.0) color += vec3(2.6, 2.1, 1.5) * m.glint; }   // step 7: only the glints in his eyes, on wet leather and metal are bright enough to glow
    if (uHero >= 12) { float grey = dot(color, vec3(0.2126, 0.7152, 0.0722)); color = mix(vec3(grey), color, a == SKIN ? 0.78 : 0.90) * (a == HOODIE || a == PANTS || a == HAIR ? 1.80 : a == SKIN ? 1.18 : 1.0); }   // step 12: the film curve deepens dark cloth and pushes skin towards orange. Meet it half way, so skin stays skin and the hoodie keeps its folds
    oColor = vec4(color, uHero < 12 ? -1.0 - glow : glow);   // below zero: "this is the hero, and he is not finished yet" for the fog and the last pass
}
