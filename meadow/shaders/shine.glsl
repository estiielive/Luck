// The light that falls on things and bounces off them. Shared by the meadow and the hero.
uniform vec3 uLamps[32]; uniform int uLampCount;
vec3 skylight(vec3 n) { float side = dot(n, normalize(vec3(uSun.x, 0, uSun.z))) * 0.5 + 0.5; vec3 up = mix(vec3(0.30, 0.38, 0.56), vec3(0.50, 0.44, 0.44), side), down = vec3(0.150, 0.125, 0.075); return mix(down, up, n.y * 0.5 + 0.5) * 0.72 * uSkyTint; }
// Step 5. Shine: a smooth surface throws the sun and the sky back in one direction, a rough one spreads it until nothing is left.
vec3 sunShine(vec3 n, vec3 v, vec3 l, float rough, float f0) {
    vec3 h = normalize(v + l); float a = max(rough * rough, 0.012), a2 = a * a, nh = saturate(dot(n, h)), nl = saturate(dot(n, l)), nv = max(dot(n, v), 0.04), d = nh * nh * (a2 - 1.0) + 1.0;
    return vec3(min(a2 / (d * d) * 0.5 / mix(2.0 * nl * nv, nl + nv, a) * (f0 + (1.0 - f0) * pow(1.0 - saturate(dot(v, h)), 5.0)) * nl, 14.0));
}
float mirrorShare(vec3 n, vec3 v, float rough, float f0) {   // how much of what lies around is mirrored
    vec4 k = rough * vec4(-1.0, -0.0275, -0.572, 0.022) + vec4(1.0, 0.0425, 1.04, -0.04); float s = min(k.x * k.x, exp2(-9.28 * saturate(dot(n, v)))) * k.x + k.y; vec2 ab = vec2(-1.04, 1.04) * s + k.zw; return max(f0 * ab.x + ab.y, 0.0);
}
vec3 around(vec3 r, float rough) { return mix(vec3(0.075, 0.090, 0.050), skyColor(vec3(r.x, max(r.y, 0.02), r.z)), smoothstep(mix(0.10, -0.25, rough), mix(0.42, 0.85, rough), r.y)); }   // low down it is trees that are mirrored, not sky
vec3 skyShine(vec3 n, vec3 v, float rough, float f0) { return around(reflect(-v, n), rough) * mirrorShare(n, v, rough, f0); }
