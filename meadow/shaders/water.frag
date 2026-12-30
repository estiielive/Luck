// The river: what lies under it, seen through green water, and the light on its surface.
#include "common.glsl"
#include "shadow.glsl"
#include "ripples.glsl"
in vec3 vPos; out vec4 oColor; uniform sampler2D uBehind, uBehindDepth, uMirror;
vec3 worldAt(vec2 uv) { vec4 p = uInvViewProj * vec4(vec3(uv, texture(uBehindDepth, uv).r) * 2.0 - 1.0, 1.0); return p.xyz / p.w; }
void main() {
    vec2 uv = gl_FragCoord.xy / uSize, slope = vec2(0.0), bent = uv; vec3 toEye = uEye - vPos, eye = normalize(toEye); float away = length(toEye), thick = min(distance(worldAt(uv), vPos), 8.0);
    vec2 ahead = normalize(-eye.xz), right = vec2(-ahead.y, ahead.x);
    if (uStep >= 4) {
        slope = rippleSlope(vPos.xz, away); vec2 lean = vec2(dot(slope, right), dot(slope, ahead));
        vec2 q = uv + lean * 0.35 * min(thick, 1.0) / (1.0 + away * 0.15); vec3 w = worldAt(q); if (w.y < 0.0) { bent = q; thick = min(distance(w, vPos), 8.0); }   // the bed wobbles too, but never picks up things above the water
    }
    vec3 clear = exp(-vec3(1.05, 0.42, 0.50) * thick), under = texture(uBehind, bent).rgb * clear + vec3(0.050, 0.115, 0.095) * mix(0.45, 1.0, sunShadow(vPos, vec3(0, 1, 0), false)) * (1.0 - clear);
    vec3 n = normalize(vec3(-slope.x, 1.0, -slope.y)); float shine = uStep < 4 ? 0.03 + 0.97 * pow(1.0 - saturate(eye.y), 5.0) : 0.05 + 0.95 * pow(1.0 - saturate(dot(n, eye)), 3.6); vec3 above = vec3(0.40, 0.50, 0.60); float glow = 0.0;
    if (uStep >= 4) { vec4 m = texture(uMirror, clamp(uv + vec2(dot(slope, right) * 0.13, dot(slope, ahead) * 0.36), 0.001, 0.999)); above = m.rgb; glow = m.a * shine; }   // step 4: the scene drawn upside down, bent by the ripples
    oColor = vec4(mix(under, above, shine), glow);
}
