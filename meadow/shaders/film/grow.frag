// From half size to full size. Every frame looks at the scene from a slightly different spot inside each pixel; what earlier frames
// have seen is moved to where it is now and added up. Still things become razor sharp after a few frames, edges become smooth.
in vec2 vScreen; out vec4 oColor; uniform sampler2D uPicture, uDepth, uMove, uPast; uniform vec2 uJitter, uIn, uOut; uniform mat4 uInvNow, uPastViewProj; uniform int uRestart; uniform float uBlur;
vec3 squash(vec3 c) { return c / (1.0 + max(c.r, max(c.g, c.b))); } vec3 widen(vec3 c) { return c / max(1.0 - max(c.r, max(c.g, c.b)), 0.02); }
vec3 split(vec3 c) { return vec3(0.25 * c.r + 0.5 * c.g + 0.25 * c.b, 0.5 * c.r - 0.5 * c.b, -0.25 * c.r + 0.5 * c.g - 0.25 * c.b); } vec3 join_(vec3 c) { return vec3(c.x + c.y - c.z, c.x + c.z, c.x - c.y - c.z); }
vec4 pastAt(vec2 uv) {   // a sharp look-up (Catmull-Rom in five samples)
    vec2 p = uv * uOut, c = floor(p - 0.5) + 0.5, f = p - c, w0 = f * (-0.5 + f * (1.0 - 0.5 * f)), w1 = 1.0 + f * f * (-2.5 + 1.5 * f), w2 = f * (0.5 + f * (2.0 - 1.5 * f)), w3 = f * f * (-0.5 + 0.5 * f), w12 = w1 + w2, t0 = (c - 1.0) / uOut, t3 = (c + 2.0) / uOut, t12 = (c + w2 / w12) / uOut;
    vec4 s = texture(uPast, vec2(t12.x, t0.y)) * w12.x * w0.y + texture(uPast, vec2(t0.x, t12.y)) * w0.x * w12.y + texture(uPast, t12) * w12.x * w12.y + texture(uPast, vec2(t3.x, t12.y)) * w3.x * w12.y + texture(uPast, vec2(t12.x, t3.y)) * w12.x * w3.y; float all = w12.x * w0.y + w0.x * w12.y + w12.x * w12.y + w3.x * w12.y + w12.x * w3.y; return max(s / all, 0.0);
}
void main() {
    vec2 p = vScreen * uIn; ivec2 c = ivec2(floor(p - uJitter)), top = ivec2(uIn) - 1; vec3 sum = vec3(0.0), m1 = vec3(0.0), m2 = vec3(0.0); float all = 0.0, best = 0.0, glow = 0.0, near_ = 2.0; ivec2 at = c; vec2 zoom = uOut / uIn; float soft = uRestart == 1 ? 0.45 : 1.1;
    for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) {
        ivec2 q = clamp(c + ivec2(x, y), ivec2(0), top); vec4 s = texelFetch(uPicture, q, 0); vec3 k = split(squash(s.rgb)); vec2 d = (vec2(c + ivec2(x, y)) + 0.5 + uJitter - p) * zoom; float w = exp(-dot(d, d) * soft); sum += k * w; glow += s.a * w; all += w; best = max(best, w); m1 += k; m2 += k * k; float z = texelFetch(uDepth, q, 0).r; if (z < near_) { near_ = z; at = q; }
    }
    sum /= all; glow /= all; vec4 move = texelFetch(uMove, at, 0); vec2 was;
    if (move.a > 0.5) was = vScreen - move.xy; else { vec4 w = uInvNow * vec4(vec3(vScreen, near_) * 2.0 - 1.0, 1.0); w = uPastViewProj * vec4(w.xyz / w.w, 1.0); was = w.xy / w.w * 0.5 + 0.5; }
    if (uRestart == 1 || was.x < 0.0 || was.y < 0.0 || was.x > 1.0 || was.y > 1.0) { oColor = vec4(widen(join_(sum)), glow); return; }
    vec4 old = pastAt(was); vec3 o = split(squash(old.rgb)), mean = m1 / 9.0, dev = sqrt(max(m2 / 9.0 - mean * mean, 0.0)); float speed = length((vScreen - was) * uOut), loose = mix(1.9, 1.0, clamp(speed * 0.25, 0.0, 1.0));
    vec3 off = (o - mean) / max(dev * loose, vec3(0.006, 0.003, 0.003)); float far = max(abs(off.x), max(abs(off.y), abs(off.z))); if (far > 1.0) o = mean + (o - mean) / far;   // whatever does not fit in here any more is old news
    float share = clamp(best * mix(0.075, 0.16, clamp(speed * 0.12, 0.0, 1.0)), 0.006, 1.0); if (far > 1.6) share = max(share, 0.12 * all / 3.0); vec3 r = mix(o, sum, share); oColor = vec4(widen(join_(r)), mix(old.a, glow, share));
}
