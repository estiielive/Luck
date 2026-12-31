// Fur, feathers, wood, cloth, bread, rubber, stone: the same light and the same steps as the meadow and the hero.
#include "common.glsl"
#define TRUE_NORMALS
#include "shadow.glsl"
#include "caustics.glsl"
#include "shine.glsl"
in vec3 vPos, vLocal, vNormal, vLocalN, vColor, vSpot; out vec4 oColor; uniform vec4 uTint[2]; uniform sampler2D uAO, uStrands, uKnit, uRock, uBark;   // uTint: colour, how strongly | glow, how old, state of the screen, pattern
const int PLAIN = 0, FUR = 1, FEATHER = 2, WOOD = 3, CLOTH = 4, METAL = 5, EYE = 6, SCREEN = 7, ROCK = 8, BREAD = 9, RUBBER = 10, WATER = 11, LITTER = 12, PAPER = 13, LEAFY = 14;
float cloud3(vec3 p, vec3 n) { vec3 w = n * n; return texture(uNoise, p.zy).g * w.x + texture(uNoise, p.xz).g * w.y + texture(uNoise, p.xy).g * w.z; }
vec3 slope(float height, vec3 n) { vec3 dx = dFdx(vPos), dy = dFdy(vPos), a = cross(dy, n), e = cross(n, dx); float d = dot(dx, a); return normalize(n - (a * dFdx(height) + e * dFdy(height)) * (sign(d) / max(abs(d), 1e-12))); }
void main() {
#ifdef MAT
    const int mat = MAT;   // all of this triangle is made of one thing
#else
    int mat = int(vSpot.x + 0.5);
#endif
    vec3 l = vLocal, ln = normalize(vLocalN), n = normalize(vNormal), eye = normalize(uEye - vPos), color = vColor * mix(vec3(1.0), uTint[0].rgb, uTint[0].a), glow = vec3(0.0); bool thin = mat == CLOTH || mat == LEAFY; if (dot(n, eye) < 0.0) n = -n;
    float patches = cloud3(l * 1.7, ln), bumps = cloud3(l * 7.0 + 0.3, ln), grains = cloud3(l * 41.0, ln), rough = 0.7, f0 = 0.04, fuzz = 0.0, height = 0.0, light_ = 0.0;
    if (mat == FUR) { float hairs = texture(uStrands, vec2(l.x * 9.0 + l.z * 2.0 + patches * 0.5, l.y * 3.2 - l.z * 3.0)).r * 0.6 + texture(uStrands, vec2(l.z * 11.0 + bumps * 0.3, l.y * 4.1)).r * 0.4; color *= mix(0.62, 1.42, hairs) * mix(0.82, 1.16, patches); height = hairs * 0.0032 + bumps * 0.0020; rough = 0.62; fuzz = 1.6; }
    else if (mat == FEATHER) { vec2 q = vec2(l.x * 60.0 + l.y * 24.0, l.z * 46.0 + l.y * 14.0); q.x += mod(floor(q.y), 2.0) * 0.5; float f = length(vec2(fract(q.x) - 0.5, fract(q.y) * 0.8)), edge = smoothstep(0.25, 0.72, f); color *= mix(1.05, 0.80, edge) * mix(0.90, 1.08, patches); height = -edge * 0.0009; rough = 0.55; fuzz = 0.8; }
    else if (mat == WOOD) { float g = texture(uBark, l.zy * vec2(3.0, 3.0) + l.x * vec2(0.13, 0.21)).r * 0.4 + texture(uStrands, vec2(l.y * 9.0 + l.z * 9.0, l.x * 0.9)).r * 0.6; color *= mix(0.55, 1.35, g) * mix(0.8, 1.15, patches); height = g * 0.0016; rough = mix(0.72, 0.42, smoothstep(0.4, 0.7, patches)); }
    else if (mat == CLOTH) { vec2 q = l.xy * 210.0; float weave = sin(q.x) * sin(q.y); color *= 1.0 + 0.10 * weave; color *= mix(0.86, 1.08, patches); rough = 0.75; fuzz = 0.5; }
    else if (mat == METAL) { rough = mix(0.22, 0.45, bumps); f0 = 0.45; color *= mix(0.8, 1.1, patches); }
    else if (mat == EYE) { rough = 0.05; f0 = 0.06; }
    else if (mat == SCREEN) {   // the phone: a call that is still running
        vec2 q = vec2(l.x / 0.0342, l.y / 0.0725); vec3 back = mix(vec3(0.05, 0.10, 0.20), vec3(0.22, 0.10, 0.20), q.y * 0.5 + 0.5); float px = max(length(fwidth(l.xy)), 0.0002), r = length(l.xy - vec2(0, 0.026)); vec3 c = back;
        c = mix(vec3(0.85, 0.42, 0.28), c, smoothstep(-px, px, r - 0.0150)); c = mix(vec3(0.95, 0.80, 0.66), c, smoothstep(-px, px, length(l.xy - vec2(0, 0.029)) - 0.0056)); c = mix(vec3(0.95, 0.80, 0.66), c, max(smoothstep(-px, px, length((l.xy - vec2(0, 0.014)) / vec2(1.25, 1.0)) - 0.0080), smoothstep(-px, px, r - 0.0148)));
        for (int k = 0; k < 2; k++) { vec2 b = abs(l.xy - vec2(0, k == 0 ? 0.0015 : -0.0060)) - vec2(k == 0 ? 0.0105 : 0.0065, k == 0 ? 0.0016 : 0.0011); c = mix(vec3(0.9), c, smoothstep(-px, px, max(b.x, b.y))); }
        c = mix(vec3(0.90, 0.06, 0.05), c, smoothstep(-px, px, length(l.xy - vec2(0, -0.045)) - 0.0090)); { vec2 b = abs(l.xy - vec2(0, -0.045)) - vec2(0.0050, 0.0014); c = mix(vec3(1.0), c, smoothstep(-px, px, max(b.x, b.y))); }
        glow = c * 1.9 * uTint[1].z; color = vec3(0.01); rough = 0.07; light_ = 0.05; }
    else if (mat == ROCK) { vec4 t = texture(uRock, l.xy * 1.9) * ln.z * ln.z + texture(uRock, l.zy * 1.9) * ln.x * ln.x + texture(uRock, l.xz * 1.9) * ln.y * ln.y; color *= mix(0.70, 1.22, t.r); height = t.g * 0.007; rough = t.a; }
    else if (mat == BREAD) { color *= mix(0.72, 1.20, bumps) * mix(0.85, 1.10, grains); height = -smoothstep(0.55, 0.75, cloud3(l * 13.0, ln)) * 0.0016 + bumps * 0.002; rough = 0.68; }
    else if (mat == RUBBER) { rough = mix(0.28, 0.45, bumps); color *= mix(0.88, 1.08, patches); }
    else if (mat == WATER) { rough = 0.03; f0 = 0.35; color = vec3(0.05, 0.08, 0.08); glow = skyColor(refract(-eye, n, 0.75)) * 0.5; }
    else if (mat == LITTER) { color *= mix(0.45, 1.4, cloud3(l * 5.0, ln)) * mix(0.6, 1.3, grains); rough = 0.8; height = cloud3(l * 3.0, ln) * 0.03; }
    else if (mat == LEAFY) {   // a middle rib, side ribs and a net between them; green in the middle, already yellow at the edge
        float x = abs(l.x), rib = 1.0 - smoothstep(0.003, 0.008, x), s = fract((l.y - x * 0.75) * 11.0), side = (1.0 - smoothstep(0.03, 0.09, min(s, 1.0 - s))) * smoothstep(0.30, 0.02, x), net = smoothstep(0.52, 0.60, cloud3(l * 9.0, ln)); color = mix(vec3(0.16, 0.30, 0.020), vec3(0.72, 0.40, 0.035), smoothstep(0.05, 0.85, x * 2.6 + abs(l.y + 0.1) * 0.9 + (patches - 0.5) * 1.2)); color *= mix(0.86, 1.15, bumps); color = mix(color, color * 1.7 + 0.03, max(rib, side * 0.6)); color *= 1.0 - 0.12 * net; height = (rib * 0.010 + side * 0.005 + bumps * 0.004) * 0.14; rough = 0.42; }
    else if (mat == PAPER) { color *= mix(0.92, 1.05, patches); rough = 0.8; if (ln.y > 0.6 && vColor.r > 0.4) color *= 1.0 - 0.55 * step(0.45, fract(l.z * 90.0)) * step(abs(abs(l.x) - 0.044), 0.034); }
    else { color *= mix(0.88, 1.1, patches); rough = 0.65; }
    vec3 g = n; if (height != 0.0) n = slope(height, n);
    float open = vSpot.y * vSpot.y * mix(1.0, texture(uAO, gl_FragCoord.xy / uSize).r, 0.7), q4 = max(abs((uCascade[4] * vec4(vPos, 1.0)).x - 0.5), abs((uCascade[4] * vec4(vPos, 1.0)).y - 0.5)), sun = dot(g, uSun) > -0.2 || thin ? (q4 < 0.48 ? cascadeShadow(4, vPos, g, thin) : sunShadow(vPos, g, thin)) : 0.0; 
#ifndef DRY
    if (vPos.y < 0.0) sun *= caustics(vPos);
#endif
    float wrap = fuzz > 1.0 ? 0.25 : 0.0, facing = saturate((dot(n, uSun) + wrap) / (1.0 + wrap)); vec3 light = SUN_COLOR * facing * sun * mix(0.70, 1.0, open) + skylight(n) * open;
    light += uFill * vec3(1.0, 0.84, 0.66) * open * saturate(dot(n, normalize(normalize(uEye - vPos) + vec3(0.0, 0.45, 0.0))) * 0.75 + 0.25);
    for (int i = 0; i < uLampCount; i++) { vec3 d = uLamps[i] - vPos; float r2 = dot(d, d); if (r2 < 64.0) light += open * vec3(1.0, 0.52, 0.20) * 1.7 * uLampPower * saturate(dot(n, d) / sqrt(r2) * 0.8 + 0.2) / (0.35 + r2) * (1.0 - r2 / 64.0); }
    vec3 c = color * light + glow; c += SUN_COLOR * sun * min(sunShine(n, eye, uSun, rough, f0), vec3(6.0)) * mix(0.5, 1.0, open); c += skyShine(n, eye, rough, f0) * open * open * (mat == EYE || mat == SCREEN || mat == WATER ? 1.0 : 0.75);
    if (fuzz > 0.0) { float grazing = pow(1.0 - saturate(dot(n, eye)), 2.5); c += (skylight(n) * open * 0.20 + SUN_COLOR * sun * saturate(dot(n, uSun) + 0.35) * 0.10) * grazing * fuzz * (0.4 + color); }
    if (thin) c += SUN_COLOR * sun * pow(color, vec3(0.8)) * saturate(dot(-n, uSun)) * 0.75;   // step 9: sunlight through the cloth
    float edge = 1.0 - saturate(dot(g, eye)), side = smoothstep(-0.55, 0.25, dot(g, uSun)); if (!thin && mat != EYE) c += SUN_COLOR * vec3(1.0, 0.80, 0.58) * pow(smoothstep(0.42, 0.88, edge), 1.7) * side * (0.18 + color) * mix(0.1, 1.0, sun > 0.02 ? 1.0 : (q4 < 0.48 ? cascadeShadow(4, vPos + g * 0.05 + uSun * 0.06, uSun, false) : 0.0)) * mix(0.3, 1.0, open) * 1.1;   // step 10
    if (mat == EYE) { float spark = smoothstep(0.90, 0.95, dot(reflect(-eye, n), normalize(uSun * vec3(1, 1, 1) + vec3(0, 0.9, 0) + eye * 0.9))); c += vec3(1.6, 1.4, 1.1) * spark; light_ = spark * 0.5; }
    c += uTint[1].x * color; oColor = vec4(c, max(light_, uTint[1].x * 0.3));
}
