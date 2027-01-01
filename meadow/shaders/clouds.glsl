vec3 skyWithClouds(vec3 d) {
    vec3 c = skyColor(d); float up = max(d.y, 0.0); vec2 p = d.xz / (up + 0.16) * 0.085 + vec2(uTime * 0.0006, 0.31); float n = texture(uNoise, p).r * 0.62 + texture(uNoise, p * 2.7 + 0.2).g * 0.28 + texture(uNoise, p * 7.1).b * 0.10;
    float cover = smoothstep(0.50, 0.70, n) * smoothstep(0.02, 0.14, d.y), thick = smoothstep(0.56, 0.82, n), toSun = max(dot(d, uSun), 0.0);
    vec3 lit = mix(vec3(0.98, 0.80, 0.66), vec3(1.5, 1.02, 0.62), pow(toSun, 5.0)), dark = mix(vec3(0.44, 0.44, 0.52), vec3(0.74, 0.50, 0.40), pow(toSun, 3.0)); c = mix(c, mix(lit, dark, thick), cover * 0.82);
    c += vec3(26.0, 16.0, 7.0) * smoothstep(0.99962, 0.99984, dot(d, uSun)) * (1.0 - cover * 0.8); return c;
}
