// Step 8. Caustics: ripples act like lenses and gather the sunlight into a moving net on the river bed.
vec2 cellPoint(vec2 c) { vec3 q = fract(vec3(c.xyx) * vec3(0.1031, 0.1030, 0.0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
float lightNet(vec2 p, float t) {   // distance to the borders between slowly wandering points
    vec2 c = floor(p), f = p - c; float a = 9.0, b = 9.0; for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) { vec2 g = vec2(x, y), o = 0.5 + 0.42 * sin(t + 6.2832 * cellPoint(c + g)); float d = length(g + o - f); if (d < a) { b = a; a = d; } else b = min(b, d); }
    float e = b - a; return exp(-e * 15.0) + 0.30 * exp(-e * 4.5);
}
// how much brighter (or darker) the sun is at this point under water
float caustics(vec3 p) {
    float deep = -p.y; if (uStep < 8 || deep <= 0.0) return 1.0;
    vec2 q = p.xz + uSun.xz / max(uSun.y + 0.55, 0.1) * deep; q += (vec2(texture(uNoise, q * 0.13 + uTime * vec2(0.006, -0.011)).r, texture(uNoise, q * 0.13 + 0.5 - uTime * 0.008).g) - 0.5) * 0.85;   // light bends towards the vertical in water; the net sways with the ripples
    float net = lightNet(q * 2.4, uTime * 0.9) * 0.75 + lightNet(q * 3.7 + 7.3, uTime * 1.15 + 2.0) * 0.45; net *= net * 1.5 + 0.35;
    return 1.0 + (net * 3.3 - 0.50) * smoothstep(0.0, 0.10, deep) * exp(-deep * 1.15);   // strongest in the shallows, fading with depth
}
