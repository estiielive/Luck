// The river: what lies under it, seen through green water, and the light on its surface.
#include "common.glsl"
#include "shadow.glsl"
in vec3 vPos; out vec4 oColor; uniform sampler2D uBehind, uBehindDepth;
vec3 worldAt(vec2 uv) { vec4 p = uInvViewProj * vec4(vec3(uv, texture(uBehindDepth, uv).r) * 2.0 - 1.0, 1.0); return p.xyz / p.w; }
void main() {
    vec2 uv = gl_FragCoord.xy / uSize; vec3 eye = normalize(uEye - vPos); float thick = min(distance(worldAt(uv), vPos), 8.0);
    vec3 clear = exp(-vec3(1.05, 0.42, 0.50) * thick), under = texture(uBehind, uv).rgb * clear + vec3(0.050, 0.115, 0.095) * mix(0.45, 1.0, sunShadow(vPos, vec3(0, 1, 0), false)) * (1.0 - clear); float shine = 0.03 + 0.97 * pow(1.0 - saturate(eye.y), 5.0);
    oColor = vec4(mix(under, vec3(0.40, 0.50, 0.60), shine), 1.0);
}
