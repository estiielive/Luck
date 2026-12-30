// Chalk and scratches. uReveal: how much of it has been written, from left to right, line by line (the green channel of the picture says when)
#include "common.glsl"
#include "shadow.glsl"
#include "shine.glsl"
in vec3 vPos; in vec2 vUV; out vec4 oColor; uniform sampler2D uPicture; uniform float uAlpha, uReveal;
void main() {
    vec4 t = texture(uPicture, vUV); float grain = texture(uNoise, vPos.xz * 6.0 + vPos.y * 5.0).r * 0.6 + texture(uNoise, vPos.xz * 21.0 + vPos.y * 9.0).g * 0.4; float a = t.a * uAlpha * mix(1.0, smoothstep(0.24, 0.46, grain + 0.22 * t.a), 0.35 + 0.65 * t.r) * (t.g <= uReveal ? 1.0 : 0.0); if (a < 0.01) discard;
    vec3 n = normalize(cross(dFdx(vPos), dFdy(vPos))); if (dot(n, uEye - vPos) < 0.0) n = -n; vec3 light = SUN_COLOR * saturate(dot(n, uSun)) * sunShadow(vPos, n, false) + skylight(n); oColor = vec4(mix(vec3(0.05, 0.04, 0.03), vec3(1.25, 1.20, 1.08), t.r) * light, a);
}
