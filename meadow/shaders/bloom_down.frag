// Step 7. Bloom, first half: keep only what glows, then shrink it again and again. Every size becomes one ring of the glow.
in vec2 vScreen; out vec4 oColor; uniform sampler2D uPicture; uniform vec2 uTexel; uniform int uFirst;
vec4 tap(vec2 o) {
    vec4 c = texture(uPicture, vScreen + o * uTexel); if (uFirst == 0) return c;
    float top = max(c.r, max(c.g, c.b)), glow = max(c.a < -0.5 ? -1.0 - c.a : c.a, c.a < -0.5 ? 0.0 : smoothstep(4.0, 10.0, top)); return vec4(min(c.rgb, vec3(12.0)) * glow, 1.0);   // alpha marks things that give light; anything else must be very bright. Below -0.5: the hero before his last step, he decides for himself
}
void main() {   // 13 soft samples, so small lights do not flicker
    vec4 a = tap(vec2(-2, 2)), b = tap(vec2(0, 2)), c = tap(vec2(2, 2)), d = tap(vec2(-2, 0)), e = tap(vec2(0)), f = tap(vec2(2, 0)), g = tap(vec2(-2, -2)), h = tap(vec2(0, -2)), i = tap(vec2(2, -2)), j = tap(vec2(-1, 1)), k = tap(vec2(1, 1)), l = tap(vec2(-1, -1)), m = tap(vec2(1, -1));
    oColor = vec4((e * 0.125 + (a + c + g + i) * 0.03125 + (b + d + f + h) * 0.0625 + (j + k + l + m) * 0.125).rgb, 1.0);
}
