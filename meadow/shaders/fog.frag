// Step 11. Volumetric fog: walks along each line of sight and collects the haze it passes through.
// The first metres stay clear. The haze lies low, drifts, takes the colour of the sky behind it, and glows where the sun reaches it between the trees.
#include "common.glsl"
#include "shadow.glsl"
in vec2 vScreen; out vec4 oColor; uniform sampler2D uPicture, uDepth; uniform int uPart;
#ifdef FILM
const int uHero = 12; uniform float uFogAmount, uFogFrom; const int N = 9;
#else
uniform int uHero; const float uFogAmount = 1.0, uFogFrom = 16.0; const int N = 20;
#endif
float sunAt(vec3 p) { for (int c = 1; c < 4; c++) { vec3 q = (uCascade[c] * vec4(p, 1.0)).xyz; if (max(abs(q.x - 0.5), abs(q.y - 0.5)) < 0.485) return texture(uShadow, vec4(q.xy, c, q.z - 0.002)); } return 1.0; }
float thickness(vec3 p, float away) {
    float drift = texture(uNoise, p.xz * 0.011 + uTime * vec2(0.0016, 0.0009)).r * 0.7 + texture(uNoise, vec2(p.x + p.z, p.y * 2.0) * 0.027 - uTime * 0.0012).g * 0.3;
    return (0.0135 * exp(-max(p.y - 1.0, 0.0) / 9.0) * smoothstep(0.30, 0.70, drift) * 1.5 + 0.0042 * exp(-max(p.y, 0.0) / 60.0)) * smoothstep(uFogFrom, uFogFrom + 44.0, away) * uFogAmount;
}
void main() {
#ifdef HALF                   // at half size, for one of each four points in turn; film/haze.frag lays it over the picture
    ivec2 at = ivec2(gl_FragCoord.xy) * 2 + ivec2(uPart & 1, (uPart >> 1) & 1); vec4 picture = vec4(0.0), w = uInvViewProj * vec4(vec3((vec2(at) + 0.5) / uSize, texelFetch(uDepth, at, 0).r) * 2.0 - 1.0, 1.0);
#else
    vec4 picture = texture(uPicture, vScreen); if (picture.a < -0.5 && uHero < 11) { oColor = picture; return; }   // the hero before his step 11
    vec4 w = uInvViewProj * vec4(vec3(vScreen, texture(uDepth, vScreen).r) * 2.0 - 1.0, 1.0);
#endif
    vec3 line = w.xyz / w.w - uEye; float far = min(length(line), 520.0); vec3 dir = normalize(line);
    vec3 sky = skyColor(normalize(vec3(dir.x, max(dir.y, 0.05), dir.z))); float glow = pow(saturate(dot(dir, uSun)), 5.0), clear = 1.0; vec3 haze = vec3(0.0);
    if (far > uFogFrom) {
        float shift = fract(52.9829 * fract(dot(gl_FragCoord.xy + float(uPart) * 5.588, vec2(0.06711, 0.00584)))), before = uFogFrom;
        for (int i = 0; i < N; i++) {
            float a = (float(i) + 1.0) / float(N), next = mix(uFogFrom, far, a * a), t = mix(before, next, shift), step_ = next - before; before = next; vec3 p = uEye + dir * t; float pass = exp(-thickness(p, t) * step_), lit = sunAt(p);
            haze += clear * (1.0 - pass) * (sky * mix(0.62, 0.98, lit) + SUN_COLOR * lit * glow * 0.16); clear *= pass;
        }
    }
#ifdef HALF
    oColor = vec4(haze, clear); return;
#endif
    oColor = vec4(picture.rgb * clear + haze, picture.a < 0.0 ? picture.a : picture.a * clear);
}
