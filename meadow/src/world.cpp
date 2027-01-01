#include "world.h"
#include <tuple>
#include "parallel.h"
#include "textures.h"

namespace {
// ---- lines on the map: the river and the path are smooth curves through a few points
struct Line {
    std::vector<vec2> p; std::vector<float> len;
    explicit Line(std::vector<vec2> k) {
        k.insert(k.begin(), k[0] * 2 - k[1]); k.push_back(k.back() * 2 - k[k.size() - 2]); constexpr int steps = 24;
        for (size_t i = 1; i + 2 < k.size(); i++) for (int s = 0; s < steps; s++) { float t = float(s) / steps, t2 = t * t, t3 = t2 * t; p.push_back((k[i] * 2 + (k[i + 1] - k[i - 1]) * t + (k[i - 1] * 2 - k[i] * 5 + k[i + 1] * 4 - k[i + 2]) * t2 + (k[i] * 3 - k[i - 1] - k[i + 1] * 3 + k[i + 2]) * t3) * .5f); }
        len.push_back(0); for (size_t i = 1; i < p.size(); i++) len.push_back(len.back() + length(p[i] - p[i - 1]));
    }
    struct Hit { float side, along; vec2 dir; };  // side: metres from the line, minus on the left
    Hit nearest(vec2 q) const {
        int n = int(p.size()), b = 0; float best = 1e18f; for (int i = 0; i < n; i += 6) { float d = dot(p[i] - q, p[i] - q); if (d < best) { best = d; b = i; } }
        best = 1e18f; Hit h{}; for (int i = std::max(0, b - 7); i < std::min(n - 1, b + 7); i++) { vec2 a = p[i], d = p[i + 1] - a; float t = clamp(dot(q - a, d) / dot(d, d), 0, 1); vec2 e = q - (a + d * t); float dd = dot(e, e); if (dd < best) { best = dd; float l = length(d); h = {(d.x * e.y - d.y * e.x) > 0 ? std::sqrt(dd) : -std::sqrt(dd), len[i] + l * t, d * (1 / l)}; } }
        return h;
    }
    vec2 at(float s) const { size_t i = std::lower_bound(len.begin(), len.end(), s) - len.begin(); i = std::min(std::max<size_t>(i, 1), p.size() - 1); return p[i - 1] + (p[i] - p[i - 1]) * ((s - len[i - 1]) / (len[i] - len[i - 1])); }
};
const Line river({{10, 60}, {7.2f, 30}, {4.9f, 14}, {3.9f, 6}, {3.7f, 0}, {3.3f, -7}, {1.4f, -15}, {-2.8f, -25}, {-9, -38}, {-13, -56}, {-10, -80}, {-20, -120}, {-60, -190}, {-90, -300}});
const Line path({{-6, 40}, {-3.6f, 22}, {-2.0f, 10}, {-1.5f, 3}, {-1.9f, -3}, {-3.0f, -8}, {-3.3f, -12.2f}, {-1.6f, -14.4f}, {1.3f, -15.2f}, {4.2f, -16.0f}, {7.2f, -17.6f}, {10.5f, -23}, {11.5f, -32}, {8, -48}, {12, -80}, {30, -130}});
const vec2 bridgeMid{1.36f, -15.2f};
const float bridgeAlong = path.nearest(bridgeMid).along;
const vec2 bridgeDir = [] { vec2 a = path.at(bridgeAlong - 2.5f), b = path.at(bridgeAlong + 2.5f), d = b - a; return d * (1 / length(d)); }();
constexpr float bridgeHalf = 4.7f, bridgeWide = 1.35f, pathHalf = 1.1f;

float riverWidth(float along) { return 2.35f + .55f * (noise(along * .13f, 3) - .5f) * 2 + smoothstep(90, 200, along) * 2; }
float peaks(float x, float z) {  // sharp ridges: noise folded in half
    float s = 0, a = 1, f = .0052f, keep = 1; x += (fbm(x * .01f, z * .01f, 3, 31) - .5f) * 60; for (int i = 0; i < 6; i++) { float n = 1 - std::fabs(noise(x * f + i * 7.3f, z * f - i * 3.1f, 3 + i) * 2 - 1); n *= n; s += n * a * keep; keep = clamp(n * 1.4f, 0, 1); a *= .48f; f *= 2.07f; } return std::pow(s / 1.7f, 1.35f) * 165;
}
float meadow(float x, float z) {  // the land without river and path
    float r = std::sqrt(x * x + z * z), h = .66f + (fbm(x * .07f, z * .07f, 4, 1) - .5f) * .75f + smoothstep(-7, -30, x) * 2.2f + smoothstep(12, 40, x) * 1.6f;
    h += smoothstep(45, 190, r) * (fbm(x * .012f + 9, z * .012f, 4, 2) * 30 - 5) + smoothstep(190, 460, r) * peaks(x, z) * mix(.30f, 1, smoothstep(.06f, .42f, std::fabs(x / (r + 1) + .02f))); return h;
}
bool forFilm = false;   // the film needs a gap in the parapet, rocks below it, and dense grass in more places
constexpr float gapAt = .29375f;   // where the stone broke out (capstone number 8 on the front side)
float bridgeDeck(float s) { return .64f + 1.02f * std::pow(std::max(0.f, std::cos(clamp(s / bridgeHalf, -1, 1) * PI / 2)), 1.3f); }
float bridgeSide(vec2 q, float& s) { vec2 d = q - bridgeMid; s = dot(d, bridgeDir); return bridgeDir.x * d.y - bridgeDir.y * d.x; }
struct Ground { float h, river, path, along; };
Ground ground(float x, float z) {
    vec2 q{x, z}; auto r = river.nearest(q); auto p = path.nearest(q); float rd = std::fabs(r.side), pd = std::fabs(p.side), w = riverWidth(r.along), h = meadow(x, z);
    float level = .64f + .22f * (noise(p.along * .07f, 11) - .5f) * smoothstep(6, 14, std::fabs(p.along - bridgeAlong)) + smoothstep(35, 90, std::fabs(p.along - bridgeAlong)) * (meadow(x, z) - .64f);
    h = mix(level + .015f * (1 - pd * pd), h + .03f, smoothstep(pathHalf + .02f, pathHalf + 1.6f, pd));                                            // the path is flat, the meadow rises gently beside it
    h = std::min(h, .72f + std::max(0.f, rd - w - 1.f) * .30f + std::max(0.f, rd - w - 6.f) * .5f); h = std::min(h, level + .06f + std::max(0.f, pd - 1.6f) * .34f + std::max(0.f, pd - 7.f) * .5f);  // no cliffs beside them
    float bed = -.12f - .78f * (1 - (rd / w) * (rd / w)) + (fbm(x * .9f, z * .9f, 3, 6) - .5f) * .22f, bank = smoothstep(w - .5f, w + 1.05f, rd); h = mix(bed, h, bank);  // the river cuts into the land
    float s, side = std::fabs(bridgeSide(q, s)); if (side < bridgeWide + .3f && std::fabs(s) < bridgeHalf) h = std::min(h, bridgeDeck(s) - .12f);
    return {h, rd - w, p.side, p.along};
}

// ---- mesh tools
uint32_t add(Mesh& m, vec3 p, vec3 n, vec2 uv, vec3 c, float a = 1, vec2 e = {}) { auto b = [](float x) { return uint8_t(clamp(x, 0, 1) * 255 + .5f); }; m.v.push_back({p, n, uv, {b(c.x), b(c.y), b(c.z), b(a)}, e}); return uint32_t(m.v.size() - 1); }
void tri(Mesh& m, uint32_t a, uint32_t b, uint32_t c) { m.i.insert(m.i.end(), {a, b, c}); }
void quad(Mesh& m, vec3 a, vec3 b, vec3 c, vec3 d, vec2 ua, vec2 ub, vec2 uc, vec2 ud, vec3 col, float al = 1) { vec3 n = normalize(cross(b - a, d - a)); uint32_t i = add(m, a, n, ua, col, al); add(m, b, n, ub, col, al); add(m, c, n, uc, col, al); add(m, d, n, ud, col, al); tri(m, i, i + 1, i + 2); tri(m, i, i + 2, i + 3); }
// a box with softly worn corners: each face is a small grid, pushed towards a rounded shape and roughened
void stoneBlock(Mesh& m, vec3 c, vec3 ax, vec3 ay, vec3 az, vec3 half, float round, float rough, int seed, vec3 col, int n = 5) {
    float H[3] = {half.x, half.y, half.z};
    for (int f = 0; f < 6; f++) {
        int k = f / 2, u = (k + 1) % 3, v = (k + 2) % 3; float sg = f % 2 ? 1.f : -1.f; uint32_t base = uint32_t(m.v.size());
        for (int j = 0; j <= n; j++) for (int i = 0; i <= n; i++) {
            float q[3]; auto spread = [&](int a) { float t = float(a) / n * 2 - 1; return (t < 0 ? -1 : 1) * (1 - std::pow(1 - std::fabs(t), 1.6f)); }; q[k] = sg * H[k]; q[u] = spread(i) * H[u]; q[v] = spread(j) * sg * H[v]; float in[3], d[3]; for (int e = 0; e < 3; e++) { in[e] = clamp(q[e], -(H[e] - round), H[e] - round); d[e] = q[e] - in[e]; }
            float l = std::sqrt(d[0] * d[0] + d[1] * d[1] + d[2] * d[2]); for (int e = 0; e < 3; e++) { d[e] = l > 1e-6f ? d[e] / l : 0; q[e] = in[e] + d[e] * round; }
            vec3 nn = ax * d[0] + ay * d[1] + az * d[2], p = c + ax * q[0] + ay * q[1] + az * q[2]; float bump = (fbm(p.x * 5 + seed, p.y * 5 + p.z * 5, 3, seed) - .5f) * rough; add(m, p + nn * bump, nn, {q[u], q[v]}, col);
        }
        for (int j = 0; j < n; j++) for (int i = 0; i < n; i++) { uint32_t a = base + j * (n + 1) + i; tri(m, a, a + 1, a + n + 2); tri(m, a, a + n + 2, a + n + 1); }
    }
}
Mesh ball(int level) {  // a sphere made of even triangles
    Mesh m; float t = 1.618034f; vec3 p[12] = {{-1, t, 0}, {1, t, 0}, {-1, -t, 0}, {1, -t, 0}, {0, -1, t}, {0, 1, t}, {0, -1, -t}, {0, 1, -t}, {t, 0, -1}, {t, 0, 1}, {-t, 0, -1}, {-t, 0, 1}}; int f[60] = {0, 11, 5, 0, 5, 1, 0, 1, 7, 0, 7, 10, 0, 10, 11, 1, 5, 9, 5, 11, 4, 11, 10, 2, 10, 7, 6, 7, 1, 8, 3, 9, 4, 3, 4, 2, 3, 2, 6, 3, 6, 8, 3, 8, 9, 4, 9, 5, 2, 4, 11, 6, 2, 10, 8, 6, 7, 9, 8, 1};
    struct T { vec3 a, b, c; }; std::vector<T> s; for (int i = 0; i < 60; i += 3) s.push_back({normalize(p[f[i]]), normalize(p[f[i + 1]]), normalize(p[f[i + 2]])});
    while (level--) { std::vector<T> n; for (auto& q : s) { vec3 a = normalize(q.a + q.b), b = normalize(q.b + q.c), c = normalize(q.c + q.a); n.push_back({q.a, a, c}); n.push_back({a, q.b, b}); n.push_back({c, b, q.c}); n.push_back({a, b, c}); } s.swap(n); }
    for (auto& q : s) { uint32_t i = add(m, q.a, q.a, {}, {1, 1, 1}); add(m, q.b, q.b, {}, {1, 1, 1}); add(m, q.c, q.c, {}, {1, 1, 1}); tri(m, i, i + 1, i + 2); } return m;
}
float noise3(vec3 p, int seed) { return (fbm(p.x + p.z * .37f, p.y - p.z * .61f, 3, seed) + fbm(p.y + 5.2f + p.x * .43f, p.z * 1.1f, 3, seed + 5) + fbm(p.z - 3.1f, p.x * 1.07f + p.y * .3f, 3, seed + 9)) / 3; }
template <class F> void place(Mesh& to, const Mesh& shape, F fn) {  // copies a ball-shaped mesh, moving every point with fn(direction); the slopes are measured afterwards
    uint32_t base = uint32_t(to.v.size()); for (auto& v : shape.v) { vec3 d = v.pos, s = sideways(d), u = cross(d, s); Vertex q = fn(d); vec3 a = fn(normalize(d + s * .06f)).pos - fn(normalize(d - s * .06f)).pos, b = fn(normalize(d + u * .06f)).pos - fn(normalize(d - u * .06f)).pos, n = normalize(cross(a, b)); q.normal = dot(n, d) < 0 ? -n : n; to.v.push_back(q); }
    for (auto i : shape.i) to.i.push_back(base + i);
}
void boulder(Mesh& m, const Mesh& shape, vec3 c, vec3 size, float turn, int seed, vec3 col) {
    place(m, shape, [&](vec3 d) { float r = 1 + (noise3(d * 1.3f + vec3{seed * 3.1f, 0, 0}, seed) - .5f) * 1.5f + (noise3(d * 3.7f, seed + 3) - .5f) * .35f; vec3 q = d * r; for (float* k : {&q.x, &q.y, &q.z}) *k = clamp(*k, -.86f, .86f) + .3f * (*k - clamp(*k, -.86f, .86f)); vec3 p = rotate(q * size, {0, 1, 0}, turn); Vertex v{}; v.pos = c + p; auto b = [](float x) { return uint8_t(clamp(x, 0, 1) * 255); }; v.color[0] = b(col.x); v.color[1] = b(col.y); v.color[2] = b(col.z); v.color[3] = 255; return v; });
}
void tube(Mesh& m, const std::vector<vec3>& p, const std::vector<float>& r, int sides, vec3 col, float vScale = 1) {
    vec3 s = sideways(normalize(p[1] - p[0])); float along = 0; uint32_t base = uint32_t(m.v.size());
    for (size_t i = 0; i < p.size(); i++) {
        vec3 d = normalize(p[std::min(i + 1, p.size() - 1)] - p[i ? i - 1 : 0]); s = normalize(s - d * dot(s, d)); vec3 t = cross(d, s); if (i) along += length(p[i] - p[i - 1]);
        for (int k = 0; k <= sides; k++) { float a = k * 2 * PI / sides; vec3 n = s * std::cos(a) + t * std::sin(a); add(m, p[i] + n * r[i], n, {float(k) / sides, along * vScale}, col); }
    }
    for (uint32_t i = 0; i + 1 < p.size(); i++) for (int k = 0; k < sides; k++) { uint32_t a = base + i * (sides + 1) + k; tri(m, a, a + 1, a + sides + 2); tri(m, a, a + sides + 2, a + sides + 1); }
}

// ---- things
void buildGround(World& w) {
    constexpr int N = 640; constexpr float k = 5.5f, c = 4.1f; auto warp = [&](int i) { return c * std::sinh(k * (2.f * i / N - 1)); };  // small squares near the path, big ones far away
    std::vector<Ground> g(size_t(N + 1) * (N + 1)); parallelFor(N + 1, [&](int j) { for (int i = 0; i <= N; i++) g[size_t(j) * (N + 1) + i] = ground(warp(i), warp(j) - 4); });
    w.ground.v.resize(g.size());
    parallelFor(N + 1, [&](int j) {
        for (int i = 0; i <= N; i++) {
            size_t q = size_t(j) * (N + 1) + i; float x = warp(i), z = warp(j) - 4; int a = std::max(i - 1, 0), b = std::min(i + 1, N), e = std::max(j - 1, 0), f = std::min(j + 1, N); vec3 n = normalize({-(g[size_t(j) * (N + 1) + b].h - g[size_t(j) * (N + 1) + a].h) / (warp(b) - warp(a)), 1, -(g[size_t(f) * (N + 1) + i].h - g[size_t(e) * (N + 1) + i].h) / (warp(f) - warp(e))});
            Vertex v{}; v.pos = {x, g[q].h, z}; v.normal = n; v.uv = {g[q].path, g[q].along}; v.color[0] = v.color[1] = v.color[2] = v.color[3] = 255; v.extra = {g[q].river, g[q].path}; w.ground.v[q] = v;
        }
    });
    for (uint32_t j = 0; j < N; j++) for (uint32_t i = 0; i < N; i++) { uint32_t a = j * (N + 1) + i; tri(w.ground, a, a + N + 1, a + 1); tri(w.ground, a + 1, a + N + 1, a + N + 2); }
}

vec3 onBridge(float s, float side, float y) { return {bridgeMid.x + bridgeDir.x * s - bridgeDir.y * side, y, bridgeMid.y + bridgeDir.y * s + bridgeDir.x * side}; }
void lantern(World& w, vec3 p, float size) {  // four thin bars, a roof, a floor and the glass with the light in it
    vec3 iron{.045f, .05f, .055f}; float a = .085f * size, b = .125f * size, h = .30f * size;
    for (int k = 0; k < 4; k++) { float sx = k & 1 ? 1.f : -1.f, sz = k & 2 ? 1.f : -1.f; tube(w.iron, {p + vec3{sx * a, 0, sz * a}, p + vec3{sx * b, h, sz * b}}, {.011f * size, .011f * size}, 5, iron); }
    stoneBlock(w.iron, p + vec3{0, -.01f, 0}, {1, 0, 0}, {0, 1, 0}, {0, 0, 1}, vec3{a + .02f, .014f, a + .02f}, .008f, 0, 1, iron, 3);
    for (int k = 0; k < 4; k++) { float t0 = k * PI / 2 + PI / 4, t1 = t0 + PI / 2, r = b * 1.62f; vec3 q0 = p + vec3{std::cos(t0) * r, h, std::sin(t0) * r}, q1 = p + vec3{std::cos(t1) * r, h, std::sin(t1) * r}, top = p + vec3{0, h * 1.42f, 0}; vec3 n = normalize(cross(q1 - q0, top - q0)); if (n.y < 0) n = -n; uint32_t i = add(w.iron, q0, n, {}, iron); add(w.iron, q1, n, {}, iron); add(w.iron, top, n, {}, iron); tri(w.iron, i, i + 1, i + 2); vec3 m = p + vec3{0, h, 0}; i = add(w.iron, q0, {0, -1, 0}, {}, iron); add(w.iron, q1, {0, -1, 0}, {}, iron); add(w.iron, m, {0, -1, 0}, {}, iron); tri(w.iron, i, i + 1, i + 2); }
    tube(w.iron, {p + vec3{0, h * 1.38f, 0}, p + vec3{0, h * 1.6f, 0}}, {.018f * size, .008f * size}, 6, iron);
    for (int k = 0; k < 4; k++) { float t0 = k * PI / 2 + PI / 4, t1 = t0 + PI / 2, q = 1.32f; vec3 b0{std::cos(t0) * a * q, .012f, std::sin(t0) * a * q}, b1{std::cos(t1) * a * q, .012f, std::sin(t1) * a * q}, u0{std::cos(t0) * b * q, h - .01f, std::sin(t0) * b * q}, u1{std::cos(t1) * b * q, h - .01f, std::sin(t1) * b * q}; quad(w.glass, p + b0, p + b1, p + u1, p + u0, {0, 0}, {1, 0}, {1, 1}, {0, 1}, {1, .72f, .34f}); }
    w.lamps.push_back(p + vec3{0, h * .5f, 0});
}
void lampPost(World& w, float x, float z, float tall) {
    float y = ground(x, z).h; vec3 b{x, y, z}, iron{.045f, .05f, .055f}; stoneBlock(w.stone, b + vec3{0, .05f, 0}, {1, 0, 0}, {0, 1, 0}, {0, 0, 1}, {.17f, .14f, .17f}, .03f, .02f, int(x * 9), {.42f, .40f, .37f});
    std::vector<vec3> p; std::vector<float> r; for (float t : {.18f, .24f, .30f, .36f, 1.0f, 1.04f, 1.08f, tall - .05f, tall}) { p.push_back(b + vec3{0, t, 0}); r.push_back(t < .25f ? .075f : t < .33f ? .05f : t > .99f && t < 1.05f ? .048f : .034f); } tube(w.iron, p, r, 10, iron); lantern(w, b + vec3{0, tall + .02f, 0}, 1);
}
void buildBridge(World& w) {
    constexpr int N = 48; vec3 c{.50f, .46f, .40f}; auto under = [](float s) { float k = std::fabs(s) / 2.75f; return k < 1 ? -.35f + 1.62f * std::sqrt(1 - k * k) : -1.5f; }; Mesh& m = w.masonry;
    float run = 0;
    for (int i = 0; i < N; i++) {
        float a = bridgeHalf * (2.f * i / N - 1), b = bridgeHalf * (2.f * (i + 1) / N - 1), ya = bridgeDeck(a), yb = bridgeDeck(b), step = std::hypot(b - a, yb - ya);
        for (float sd : {-1.f, 1.f}) {  // the two faces, from the arch up to the top of the parapet
            for (int j = 0; j < 8; j++) { auto y = [&](float s, float d, int q) { bool gap = forFilm && sd > 0 && std::fabs(s - gapAt) < .30f; return mix(under(s), d + .42f - (gap ? .20f + .05f * hash(int(s * 40), 3) : 0.f), q / 8.f); }; vec3 p0 = onBridge(a, sd * bridgeWide, y(a, ya, j)), p1 = onBridge(b, sd * bridgeWide, y(b, yb, j)), p2 = onBridge(b, sd * bridgeWide, y(b, yb, j + 1)), p3 = onBridge(a, sd * bridgeWide, y(a, ya, j + 1)); if (sd > 0) quad(m, p0, p1, p2, p3, {a, p0.y}, {b, p1.y}, {b, p2.y}, {a, p3.y}, c); else quad(m, p1, p0, p3, p2, {-b, p1.y}, {-a, p0.y}, {-a, p3.y}, {-b, p2.y}, c); }
            float in = sd * (bridgeWide - .26f); auto top = [&](float s) { return .42f - (forFilm && sd > 0 && std::fabs(s - gapAt) < .30f ? .20f + .05f * hash(int(s * 40), 3) : 0.f); }; vec3 q0 = onBridge(a, in, ya), q1 = onBridge(b, in, yb), q2 = onBridge(b, in, yb + top(b)), q3 = onBridge(a, in, ya + top(a));
            if (forFilm && sd > 0 && std::fabs((a + b) / 2 - gapAt) < .34f) quad(m, onBridge(a, bridgeWide - .26f, ya + top(a)), onBridge(b, bridgeWide - .26f, yb + top(b)), onBridge(b, bridgeWide, yb + top(b)), onBridge(a, bridgeWide, ya + top(a)), {a, 1.2f}, {b, 1.2f}, {b, 1.46f}, {a, 1.46f}, c);   // the broken top
            if (sd < 0) quad(m, q0, q1, q2, q3, {a, .1f}, {b, .1f}, {b, .52f}, {a, .52f}, c); else quad(m, q1, q0, q3, q2, {b, .1f}, {a, .1f}, {a, .52f}, {b, .52f}, c);  // inside of the parapet
        }
        vec3 d0 = onBridge(a, -bridgeWide + .2f, ya), d1 = onBridge(a, bridgeWide - .2f, ya), d2 = onBridge(b, bridgeWide - .2f, yb), d3 = onBridge(b, -bridgeWide + .2f, yb); float L = bridgeAlong; uint32_t base = uint32_t(w.paving.v.size());
        quad(w.paving, d0, d1, d2, d3, {-bridgeWide + .2f, L - bridgeHalf + run}, {bridgeWide - .2f, L - bridgeHalf + run}, {bridgeWide - .2f, L - bridgeHalf + run + step}, {-bridgeWide + .2f, L - bridgeHalf + run + step}, {1, 1, 1}); for (uint32_t k = base; k < w.paving.v.size(); k++) { auto& v = w.paving.v[k]; if (v.normal.y < 0) v.normal = -v.normal; v.extra = {5, 0}; } run += step;
        if (std::fabs(a) <= 2.76f && std::fabs(b) <= 2.76f) { float ua = under(a), ub = under(b); quad(m, onBridge(a, -bridgeWide, ua), onBridge(b, -bridgeWide, ub), onBridge(b, bridgeWide, ub), onBridge(a, bridgeWide, ua), {a, 0}, {b, 0}, {b, 2 * bridgeWide}, {a, 2 * bridgeWide}, c); }
    }
    vec3 along{bridgeDir.x, 0, bridgeDir.y}, across{-bridgeDir.y, 0, bridgeDir.x}, up{0, 1, 0};
    for (int k = 0; k < 19; k++) for (float sd : {-1.f, 1.f}) {  // the ring of wedge stones around the arch
        float an = PI * (k + .5f) / 19, s = -std::cos(an) * 2.86f, y = -.35f + 1.73f * std::sin(an); vec3 out = normalize(along * (-std::cos(an) / 2.75f) + up * (std::sin(an) / 1.62f)), t = cross(across, out); vec3 col = c * (.86f + .3f * hash(k, int(sd), 5));
        stoneBlock(w.stone, onBridge(s, sd * (bridgeWide + .015f), y) + out * .06f, t, out, across, {.225f + .035f * std::fabs(std::cos(an)), .17f + (k == 9 ? .05f : 0), .06f + (k == 9 ? .02f : 0)}, .025f, .015f, k * 7 + 3, col);
    }
    for (float sd : {-1.f, 1.f}) for (int k = 0; k < 16; k++) {  // cap stones on the parapet
        if (forFilm && sd > 0 && k == 8) continue;
        float s = bridgeHalf * (2 * (k + .5f) / 16 - 1), e = .02f, sl = (bridgeDeck(s + e) - bridgeDeck(s - e)) / (2 * e); vec3 t = normalize(along + up * sl), o = normalize(cross(across, t)); if (o.y < 0) o = -o; stoneBlock(w.stone, onBridge(s, sd * (bridgeWide - .13f), bridgeDeck(s) + .47f), t, o, across, {bridgeHalf / 16 * std::sqrt(1 + sl * sl) - .008f, .055f, .185f}, .022f, .014f, 100 + k + int(sd) * 40, c * (.9f + .3f * hash(k, int(sd), 6)));
    }
    for (float sd : {-1.f, 1.f}) for (float e : {-1.f, 1.f}) {  // four end posts with a lantern each
        float y = bridgeDeck(bridgeHalf); vec3 p = onBridge(e * (bridgeHalf + .12f), sd * (bridgeWide - .13f), y); for (int k = 0; k < 4; k++) stoneBlock(w.stone, p + vec3{0, -.1f + k * .27f, 0}, along, up, across, {.24f, .13f, .24f}, .03f, .02f, int(k * 5 + sd * 2 + e), c * (.85f + .3f * hash(k, int(sd * 2 + e), 7))); stoneBlock(w.stone, p + vec3{0, .90f, 0}, along, up, across, {.30f, .05f, .30f}, .025f, .01f, 9, c * 1.1f); lantern(w, p + vec3{0, .97f, 0}, 1.15f);
    }
}
void buildWallAndRocks(World& w) {
    Rng r(41); vec3 up{0, 1, 0};
    float from = path.nearest({-2.4f, -4.4f}).along;
    for (int row = 0; row < 4; row++) for (float s = row * .13f; s < 7.4f - row * .22f;) {  // a low dry wall beside the path
        float half = r(.13f, .27f), at = from + s + half; auto pos = [&](float a) { vec2 p = path.at(a), d = path.at(a + .2f) - path.at(a - .2f); d = d * (1 / length(d)); return std::pair<vec2, vec2>{p + vec2{d.y, -d.x} * 2.05f, d}; }; auto [p, d] = pos(at); float hh = r(.078f, .092f), y = ground(p.x, p.y).h + .06f + row * .172f; vec3 t{d.x, r(-.05f, .05f), d.y}; t = normalize(t); vec3 z = normalize(cross(t, up)); float g = r(.75f, 1.2f);
        stoneBlock(w.stone, {p.x + z.x * r(-.025f, .025f), y, p.y + z.z * r(-.025f, .025f)}, t, cross(z, t), z, {half - .004f, hh, r(.15f, .19f)}, r(.035f, .055f), .05f, int(r(0, 900)), vec3{.47f, .45f, .41f} * g, 6); s += half * 2 + .006f;
    }
    Mesh fine = ball(3), plain = ball(2);
    for (int k = 0; k < 150; k++) {  // boulders along the water
        float a = r(18, 90), side = r() < .62f ? 1.f : -1.f; vec2 c = river.at(a), d = river.at(a + .5f) - river.at(a - .5f); d = d * (1 / length(d)); float off = riverWidth(a) + (r() < .5f ? r(-.7f, .5f) : r(-.1f, 1.1f)); vec2 p = c + vec2{d.y, -d.x} * (side * off); float s = .07f + .42f * std::pow(r(), 2.6f), bs; if (std::fabs(path.nearest(p).side) < pathHalf + .5f + s || (std::fabs(bridgeSide(p, bs)) < bridgeWide + .6f && std::fabs(bs) < bridgeHalf + .5f)) continue;
        boulder(w.stone, s > .22f ? fine : plain, {p.x, ground(p.x, p.y).h + s * .12f, p.y}, {s * r(.9f, 1.35f), s * r(.55f, .8f), s * r(.8f, 1.1f)}, r(0, 6.3f), k, vec3{.40f, .39f, .37f} * r(.75f, 1.2f));
    }
    if (forFilm) for (auto [s, out, big] : {std::tuple{.05f, 2.05f, .34f}, {.62f, 2.30f, .30f}, {.38f, 1.72f, .24f}, {-.35f, 2.42f, .22f}, {.95f, 1.80f, .20f}}) { vec3 p = onBridge(s, out, 0); boulder(w.stone, fine, {p.x, -.02f, p.z}, {big * 1.2f, big * .78f, big}, s * 5, int(out * 90), {.40f, .385f, .36f}); }   // the rocks she would fall on
    for (auto [x, z, s] : {std::tuple{1.05f, 3.3f, .30f}, {1.55f, 2.55f, .19f}, {.75f, 1.3f, .16f}, {5.9f, 1.2f, .5f}, {6.5f, -1.6f, .38f}, {-4.4f, 1.6f, .34f}, {-4.9f, .9f, .2f}}) boulder(w.stone, fine, {x, ground(x, z).h + s * .15f, z}, {s * 1.2f, s * .72f, s}, x * 3 + z, int(x * 17 + z * 5) + 300, {.42f, .405f, .38f});
}

struct TreeSpec { float x, z, tall; int seed; int leavesPerTwig; float leaf; bool full; };
void grow(World& w, std::vector<Leaf>& leaves, Rng& r, const TreeSpec& t, vec3 heart, vec3 p, vec3 d, float len, float rad, int level) {
    constexpr int seg = 5; std::vector<vec3> pts{p}; std::vector<float> rs{level ? rad : rad * 1.75f}; std::vector<vec3> dirs{d};
    for (int i = 1; i <= seg; i++) { d = normalize(d + vec3{r(-1, 1), r(-1, 1), r(-1, 1)} * (level ? .22f : .10f) + vec3{0, level == 0 ? .05f : level == 1 ? .09f : -.03f, 0}); p += d * (len / seg); pts.push_back(p); rs.push_back(rad * mix(1, level < 2 ? .5f : .25f, float(i) / seg)); dirs.push_back(d); }
    tube(w.bark, pts, rs, t.full ? (level == 0 ? 14 : level == 1 ? 8 : 5) : (level ? 4 : 7), {.23f, .17f, .12f}, level ? 1.f : .8f);
    if (level < 3) { int kids = level == 0 ? 8 : level == 1 ? 6 : 4; for (int k = 0; k < kids; k++) { float f = level == 0 ? mix(.52f, 1, (k + r()) / kids) : mix(.28f, 1, (k + r()) / kids); int i = std::min(seg, int(f * seg)); vec3 s = rotate(sideways(dirs[i]), dirs[i], k * 2.4f + r(-.5f, .5f)); float open = level == 0 ? mix(1.25f, .45f, f) : r(.6f, 1.05f); vec3 c = normalize(dirs[i] * std::cos(open) + s * std::sin(open)); grow(w, leaves, r, t, heart, pts[i], c, len * (level == 0 ? mix(.95f, .62f, f) : r(.52f, .68f)), rs[i] * .62f, level + 1); } }
    if (level >= 2) { int n = level == 3 ? t.leavesPerTwig : t.leavesPerTwig / 2; for (int k = 0; k < n; k++) { float f = r(.15f, 1.06f); int i = std::min(seg, int(f * seg)); vec3 q = pts[i] + vec3{r(-1, 1), r(-1, 1), r(-1, 1)} * (t.leaf * 1.15f), out = normalize(q - heart), dir = normalize(vec3{r(-1, 1), r(-1.1f, .35f), r(-1, 1)} + out * .5f), n1 = normalize(vec3{r(-1, 1), r(-.2f, 1), r(-1, 1)} * .55f + out); leaves.push_back({q, t.leaf * r(.7f, 1.2f), dir, clamp(.38f + .35f * (fbm(q.x * .5f, q.y * .5f + q.z * .3f, 2, t.seed) - .5f) * 2 + r(-.25f, .25f), 0, 1), n1, r(0, .99f) + std::floor(8 * clamp(length(q - heart) / (t.tall * .36f), 0, 1))}); } }
}
// The film goes into the forest, right up to the trees: there a simple shape is not enough.
void fir(World& w, const FarTree& f, int seed, float detail) {   // trunk, tiers of hanging branches, and on both sides of each branch flat sprays of needles
    Rng r(seed); const float H = f.size * 1.04f; const vec3 b = f.pos, up{0, 1, 0}; tube(w.bark, {b, b + vec3{r(-.02f, .02f), .5f, r(-.02f, .02f)} * H, b + up * (H * .97f)}, {H * .021f, H * .012f, .008f}, 7, {.17f, .125f, .095f}, .8f);
    const int tiers = int(H * 2.7f); for (int i = 0; i < tiers; i++) { const float t = (i + r()) / tiers, y = mix(.07f, .975f, t) * H, reach = (H * .235f * std::pow(1 - t, .85f) + .10f) * r(.80f, 1.12f), a0 = r(0, 2 * PI), slope = mix(-.50f, .55f, t * t); const int n = int(mix(10, 5, t));
        for (int k = 0; k < n; k++) { const float a = a0 + k * 2 * PI / n + r(-.28f, .28f), l = reach * r(.78f, 1.14f), light = r(-.10f, .10f); const vec3 out{std::cos(a), 0, std::sin(a)}, side{-out.z, 0, out.x}, from = b + up * y; auto at = [&](float s) { return from + out * (l * s) + up * (l * s * (slope + .26f * s)); };
            if (l > .5f) tube(w.bark, {from, at(.5f), at(.9f)}, {.012f + l * .011f, .010f + l * .005f, .004f}, 3, {.16f, .12f, .09f}, 1);
            const float gap = .125f / detail; for (float s = .10f + r(0, gap); s < l; s += gap) for (int e = -1; e <= 1; e += 2) { const float q = s / l, size = std::min(.46f, .17f + .34f * l * (1 - q)) * r(.8f, 1.15f) * (detail < 1 ? 1.25f : 1); const vec3 dir = normalize(out * r(.55f, .95f) + side * (e * r(.55f, .95f)) + up * (slope * .5f + r(-.35f, .12f))), n1 = normalize(up * .75f + out * .75f + vec3{r(-1, 1), r(-1, 1), r(-1, 1)} * .3f);
                w.leaves.push_back({at(q) + up * r(-.03f, .03f), size, dir, std::min(-.05f, -.42f + .26f * q + light + r(-.06f, .06f)), n1, r(0, .99f) + std::floor(8 * clamp(.12f + .88f * q * std::min(1.f, l), 0, 1))}); }
            w.leaves.push_back({at(.93f), .24f, normalize(out + up * (slope * .4f)), std::min(-.05f, -.12f + light), normalize(up + out), r(0, .99f) + 8}); } }
    w.leaves.push_back({b + up * (H * .955f), .34f, up, -.12f, normalize({1, .3f, 1}), 8}); w.leaves.push_back({b + up * (H * .945f), .30f, up, -.12f, normalize({-1, .3f, 1}), 8});
}
void crown(World& w, const FarTree& f, int seed) {   // a leafy tree of the second row: a trunk, and small leaves in heaps around a few hearts
    Rng r(seed); const vec3 b = f.pos, up{0, 1, 0}; const float H = f.size; tube(w.bark, {b, b + vec3{r(-.03f, .03f), .3f, r(-.03f, .03f)} * H, b + up * (H * .6f)}, {H * .026f, H * .018f, H * .008f}, 7, {.20f, .15f, .11f}, .8f);
    const vec3 mid = b + up * (H * .60f); for (int h = 0; h < 13; h++) { const float a = h * 2.4f + r(-.4f, .4f), lift = h ? 1 - (h - .5f) / 6.f : 1; vec3 o = h ? vec3{std::cos(a) * std::sqrt(std::max(0.f, 1 - lift * lift)), lift, std::sin(a) * std::sqrt(std::max(0.f, 1 - lift * lift))} : vec3{0, .2f, 0}; const vec3 c = mid + vec3{o.x * .27f, o.y * .22f, o.z * .27f} * H; const float rad = H * r(.13f, .19f), hue = r(.05f, .55f);
        tube(w.bark, {b + up * (H * .34f), c}, {H * .010f, H * .003f}, 3, {.20f, .15f, .11f}, 1);
        for (int k = 0; k < 230; k++) { vec3 d = normalize({r(-1, 1), r(-1, 1), r(-1, 1)}); const vec3 q = c + d * (rad * std::pow(r(), .35f)), n1 = normalize(d + normalize(q - mid)); w.leaves.push_back({q, r(.17f, .30f), normalize(vec3{r(-1, 1), r(-1.1f, .3f), r(-1, 1)} + d * .5f), clamp(hue + r(-.2f, .2f), 0, 1), n1, r(0, .99f) + std::floor(8 * clamp(length(q - mid) / (H * .38f), 0, 1))}); } }
}
void buildTrees(World& w) {
    std::vector<TreeSpec> spec = {{-6.3f, .5f, 6.4f, 5, 24, .15f, true}, {-8.6f, -9.4f, 7.6f, 9, 24, .16f, true}, {-12.5f, -17, 8.6f, 12, 20, .18f, true}, {8.8f, -5.6f, 6.8f, 21, 24, .16f, true}, {12.6f, -11.5f, 8, 23, 20, .18f, true}, {-7.4f, -20.5f, 7, 31, 20, .18f, true}, {8.0f, -26, 7.6f, 33, 18, .2f, true}, {16, -21, 8.4f, 37, 18, .2f, true}, {13.5f, -1.5f, 7.6f, 39, 18, .2f, true}};
    Rng r(77); for (int k = 0; k < 900 && spec.size() < 70; k++) { float a = r(0, 2 * PI), d = r(27, 78); vec2 p{std::cos(a) * d, std::sin(a) * d - 4}; bool ok = p.y < 6 && std::fabs(path.nearest(p).side) > 4 && std::fabs(river.nearest(p).side) > riverWidth(0) + 4.5f && fbm(p.x * .05f, p.y * .05f, 2, 91) > .47f; for (auto& s : spec) ok = ok && std::hypot(s.x - p.x, s.z - p.y) > 5; if (ok) spec.push_back({p.x, p.y, r(6.5f, 10), 100 + k, 5, .42f, false}); }
    if (forFilm) for (auto& t : spec) if (!t.full && std::hypot(t.x - 9.5f, t.z + 59) < 32) { t.full = true; t.leavesPerTwig = 16; t.leaf = .21f; }
    std::vector<World> part(spec.size()); std::vector<std::vector<Leaf>> lv(spec.size());
    parallelFor(int(spec.size()), [&](int i) { auto& s = spec[i]; Rng q(s.seed); vec3 b{s.x, ground(s.x, s.z).h - .15f, s.z}; grow(part[i], lv[i], q, s, b + vec3{0, s.tall * .62f, 0}, b, normalize({q(-.08f, .08f), 1, q(-.08f, .08f)}), s.tall * .52f, s.tall * .026f, 0); });
    for (size_t i = 0; i < spec.size(); i++) { uint32_t base = uint32_t(w.bark.v.size()); w.bark.v.insert(w.bark.v.end(), part[i].bark.v.begin(), part[i].bark.v.end()); for (auto k : part[i].bark.i) w.bark.i.push_back(base + k); w.leaves.insert(w.leaves.end(), lv[i].begin(), lv[i].end()); }
    // far away: simple shapes, thousands of them
    Mesh b2 = ball(3); place(w.roundTree, b2, [&](vec3 d) { Vertex v{}; float q = 1 + (noise3(d * 2.1f, 5) - .5f) * .8f + (noise3(d * 4.6f, 6) - .5f) * .55f; v.pos = vec3{d.x * .42f, d.y * .40f + .58f, d.z * .42f} * q; v.pos.y = std::max(v.pos.y, .12f); v.color[0] = v.color[1] = v.color[2] = v.color[3] = 255; return v; });
    for (int k = 0; k < 5; k++) { float y0 = k ? .1f + k * .16f : .015f, y1 = .40f + k * .16f, rr = .24f * (1 - k * .17f); uint32_t c = 0; for (int s = 0; s <= 12; s++) { float a = s * PI / 6 + k, q = rr * (s % 2 ? 1 : .72f); vec3 o{std::cos(a), .5f, std::sin(a)}; uint32_t i = add(w.pineTree, {std::cos(a) * q, y0, std::sin(a) * q}, normalize(o), {}, {1, 1, 1}); add(w.pineTree, {0, y1, 0}, normalize(o), {}, {1, 1, 1}); if (s) tri(w.pineTree, c, i, i + 1); c = i; } }
    for (int k = 0; k < 9000 && w.roundTrees.size() + w.pineTrees.size() < 2600; k++) { float a = r(0, 2 * PI), d = 72 + 330 * std::pow(r(), 1.3f); vec2 p{std::cos(a) * d, std::sin(a) * d}; if (p.y > 40 || std::fabs(river.nearest(p).side) < 9 || std::fabs(path.nearest(p).side) < 4) continue; float n = fbm(p.x * .016f, p.y * .016f, 3, 95); if (n < .46f) continue; FarTree f{{p.x, ground(p.x, p.y).h - .3f, p.y}, r(7, 13), r()}; bool pine = n + r(-.05f, .05f) > .57f; if (forFilm && std::hypot(p.x - 9.5f, p.y + 59) < (pine ? 15 : 34)) continue;   // the film stands here: simple shapes would be seen from close by
        float near = forFilm ? std::hypot(p.x - 9.5f, p.y + 59) : 1e9f; if (pine && near < 60) { fir(w, f, 5000 + k, near < 34 ? 1.f : .55f); w.pineTrees.push_back({f.pos + vec3{0, -99, 0}, f.size, f.hue}); continue; } if (!pine && near < 60) { crown(w, f, 5000 + k); w.roundTrees.push_back({f.pos + vec3{0, -99, 0}, f.size, f.hue}); continue; }   // (the simple one goes under the ground, so that all others keep their places)
        (pine ? w.pineTrees : w.roundTrees).push_back(f); }
}
void buildGrass(World& w) {
    struct Cell { std::vector<Blade> near_, far_, over; std::vector<Leaf> flowers; }; constexpr int R = 110; std::vector<Cell> cells(size_t(2 * R));
    parallelFor(2 * R, [&](int row) {
        Cell& c = cells[row]; Rng r(1000 + row); int cz = row - R - 4;
        for (int cx = -R; cx < R; cx++) {
            float mx = cx + .5f, mz = cz + .5f, d = std::hypot(mx, mz - 6); if (d > R || cz > 16) continue; if (forFilm) for (auto [x, z, less] : {std::tuple{1.4f, -13.5f, 2.f}, {-1.f, -6.f, 1.f}, {9.5f, -34.f, 4.f}, {-3.f, -10.f, 3.f}}) d = std::min(d, std::hypot(mx - x, mz - z) + less); float dens = d < 9 ? 460 : d < 17 ? mix(460, 210, (d - 9) / 8) : d < 34 ? mix(210, 70, (d - 17) / 17) : d < 62 ? mix(70, 22, (d - 34) / 28) : 9; float wide = std::pow(460 / dens, .52f);
            for (int k = 0; k < int(dens); k++) {
                float x = cx + r(), z = cz + r(); Ground g = ground(x, z); float bs, side = std::fabs(bridgeSide({x, z}, bs)); if (g.h < .13f || (side < bridgeWide + .12f && std::fabs(bs) < bridgeHalf + .45f)) continue; float pd = std::fabs(g.path); bool overPath = pd < pathHalf + .06f; float cover = fbm(x * 1.1f, z * 1.1f, 3, 51);
                if (overPath && (pd < pathHalf - .42f * smoothstep(.45f, .75f, cover) - r(0, .06f) - .02f || !inPavingGap(g.path, g.along))) continue;                                      // only at its ragged edge does grass grow into the path
                if (pd < pathHalf + .3f && !overPath && r() < .3f) continue;
                float clump = fbm(x * .55f, z * .55f, 3, 52), shore = smoothstep(.45f, .13f, g.h), tall = mix(.19f, .46f, smoothstep(.3f, .75f, clump)) * mix(.5f, 1, smoothstep(pathHalf, pathHalf + 1.5f, pd)) * r(.65f, 1.2f); if (overPath) tall *= .75f; if (shore > .3f && cover > .55f) tall = r(.45f, .95f);  // reeds in the wet spots
                Blade b{{x, g.h - .01f, z}, tall * (d > 34 ? 1.25f : 1), r(0, 2 * PI), r(.15f, .75f), clamp(.45f + (fbm(x * .23f, z * .23f, 3, 53) - .5f) * 1.8f + r(-.22f, .22f), 0, 1), r(.0045f, .0075f) * wide}; (overPath ? c.over : d < 15 ? c.near_ : c.far_).push_back(b);
            }
            if (d < 40) for (int k = 0; k < 5; k++) { float x = cx + r(), z = cz + r(), f = fbm(x * .35f, z * .35f, 2, 57); if (f < .56f || r() > .55f) continue; Ground g = ground(x, z); float bs; if (g.h < .3f || std::fabs(g.path) < pathHalf + .35f || (std::fabs(bridgeSide({x, z}, bs)) < bridgeWide + .4f && std::fabs(bs) < bridgeHalf + 1)) continue;
                float h = r(.26f, .46f), type = fbm(x * .2f + 7, z * .2f, 2, 58) > .52f ? 2.f : 3.f, s = type > 2.5f ? r(.034f, .046f) : r(.024f, .032f); vec3 top{x, g.h + h, z}, up = normalize({r(-.5f, .5f), 1, r(-.2f, .7f)}); c.near_.push_back({{x, g.h, z}, h * 1.02f, r(0, 6.3f), .02f, .4f, .004f}); int n = type > 2.5f ? 6 : 9; vec3 s0 = sideways(up); float a0 = r(0, 6), ph = r();
                for (int q = 0; q < n; q++) { vec3 o = rotate(s0, up, a0 + q * 2 * PI / n); c.flowers.push_back({top, s, normalize(o + up * (type > 2.5f ? .55f : .2f)), type, up, ph}); } for (int q = 0; q < 3; q++) c.flowers.push_back({top + up * .004f, s * .42f, rotate(s0, up, q * 2.1f), 4, up, ph}); }
        }
    });
    for (auto& c : cells) { w.grassNear.insert(w.grassNear.end(), c.near_.begin(), c.near_.end()); w.grassFar.insert(w.grassFar.end(), c.far_.begin(), c.far_.end()); w.grassOverPath.insert(w.grassOverPath.end(), c.over.begin(), c.over.end()); w.leaves.insert(w.leaves.end(), c.flowers.begin(), c.flowers.end()); }
}
}  // namespace

float groundHeight(float x, float z) { return ground(x, z).h; }
RiverSpot riverNear(float x, float z) { auto r = river.nearest({x, z}); return {river.at(r.along), r.dir, riverWidth(r.along)}; }

World makeWorld(bool film) {
    forFilm = film; World w; buildGround(w); buildBridge(w); buildWallAndRocks(w); buildTrees(w); buildGrass(w);
    lampPost(w, -3.35f, -1.0f, 2.25f); lampPost(w, 7.0f, -7.2f, 2.25f); lampPost(w, -4.9f, -9.6f, 2.25f); lampPost(w, 9.0f, -16.6f, 2.25f); lampPost(w, 12.9f, -27, 2.25f);
    w.heroPos = {-1.35f, ground(-1.35f, 2.3f).h, 2.3f}; w.heroTurn = .35f; w.hero = makeFigure(Figure::Posed); return w;
}
