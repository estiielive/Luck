// Step 1. Sun shadows: four maps, each covering a bigger area than the one before.
// The blur is measured in metres on the ground and always uses the same pattern, so nothing swims when the camera moves.
uniform sampler2DArrayShadow uShadow; uniform sampler2DArray uShadowRaw;
uniform mat4 uCascade[5]; uniform vec3 uCascadeInfo[5];   // size of one shadow pixel, width of the map, depth of the map (metres)
uniform vec3 uSunX, uSunY; uniform float uSpin;

#ifdef FILM
const int LOOK = 6, LOOK_OWN = 9, TAPS = 7;    // fewer samples, turned differently in every pixel and every frame
vec2 turned() { float a = uSpin + 6.2831853 * speckle(gl_FragCoord.xy, uFrame); return vec2(cos(a), sin(a)); }
#else
const int LOOK = 10, LOOK_OWN = 24, TAPS = 18;
vec2 turned() { return vec2(cos(uSpin), sin(uSpin)); }
#endif
// points on a disc, laid out like the seeds of a sunflower. The layout is always the same, only turned: that is much quicker than working it out for every pixel
const vec2 SEEDS[24] = vec2[](vec2(0.707107, 0.000000), vec2(-0.903086, 0.827306), vec2(0.138222, -1.575086), vec2(1.138299, 1.484680), vec2(-2.088898, -0.369469), vec2(1.978761, -1.258771), vec2(-0.661816, 2.462113), vec2(-1.262301, -2.430349), vec2(2.738594, 1.000050), vec2(-2.848990, 1.176119), vec2(1.373323, -2.934959), vec2(1.015036, 3.235692), vec2(-3.059052, -1.772625), vec2(3.588503, -0.789080), vec2(-2.189887, 3.115188), vec2(-0.506136, -3.904334), vec2(3.106154, 2.617596), vec2(-4.179718, 0.173074), vec2(3.048614, -3.034131), vec2(-0.203705, 4.411179), vec2(-2.901159, -3.476101), vec2(4.595442, 0.617993), vec2(-3.893480, 2.709393), vec2(1.063624, -4.729556));
vec2 diskPoint(int i, int n, vec2 t) { vec2 q = SEEDS[i]; return vec2(q.x * t.x - q.y * t.y, q.x * t.y + q.y * t.x) * inversesqrt(float(n)); }

float cascadeShadow(int c, vec3 p, vec3 n, bool thin) {   // map 4 is the hero's own: small, so its shadows can be much sharper where things touch
    bool own = c == 4;
    float px = uCascadeInfo[c].x, wide = uCascadeInfo[c].y, deep = uCascadeInfo[c].z; p += n * (own ? 0.006 : px * (thin ? 0.6 : 1.4)) + uSun * (px * 1.2 + (thin ? 0.012 : own ? 0.008 : 0.004));
    vec3 q = (uCascade[c] * vec4(p, 1.0)).xyz; vec2 slope = vec2(0.0);                                   // how the surface tilts away from the sun, so a wide blur does not shade itself
#ifdef TRUE_NORMALS   // thin things whose normals are those of the real surface, seen from either side
    if (thin) { float d = dot(n, uSun); slope = vec2(dot(n, uSunX), dot(n, uSunY)) / (d < 0.0 ? min(d, -0.08) : max(d, 0.08)); slope *= min(1.0, 5.0 / max(length(slope), 1e-4)); }
#endif
    if (!thin) { slope = vec2(dot(n, uSunX), dot(n, uSunY)) / max(dot(n, uSun), 0.08); slope *= min(1.0, 5.0 / max(length(slope), 1e-4)); }
    vec2 t = turned(); float found = 0.0, depth = 0.0, search = own ? 0.07 : max(0.16, px * 2.5);
    int look = own ? LOOK_OWN : LOOK; for (int i = 0; i < look; i++) { vec2 o = diskPoint(i, look, t) * search; float z = texture(uShadowRaw, vec3(q.xy + o / wide, c)).r, ref = q.z + dot(o, slope) / deep; if (z < ref) { depth += z; found += 1.0; } }
    if (found == 0.0) return 1.0;
    float gap = max(q.z - depth / found, 0.0) * deep, blur = own ? clamp(gap * 0.11, 0.0070, 0.05) : max(clamp(gap * 0.020, 0.010, 0.20), px * 1.3), lit = 0.0;   // far from what casts it, a shadow gets softer
    for (int i = 0; i < TAPS; i++) { vec2 o = diskPoint(i, TAPS, t) * blur; lit += texture(uShadow, vec4(q.xy + o / wide, c, q.z + dot(o, slope) / deep)); }
    return lit / float(TAPS);
}
float sunShadow(vec3 p, vec3 n, bool thin) {
    if (uStep < 1) return 1.0;
    for (int c = 0; c < 4; c++) {
        vec2 q = abs((uCascade[c] * vec4(p, 1.0)).xy - 0.5) * 2.0; float edge = max(q.x, q.y); if (edge > 0.97) continue;
        float s = cascadeShadow(c, p, n, thin), next = smoothstep(0.82, 0.97, edge); if (next > 0.0) s = mix(s, c < 3 ? cascadeShadow(c + 1, p, n, thin) : 1.0, next); return s;   // fade into the next map: no seam
    }
    return 1.0;
}
