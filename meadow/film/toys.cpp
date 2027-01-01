#include "toys.h"
#include <cstring>
#include "parallel.h"

namespace {
struct Part { int kind; vec3 a, b, c; float r, r2; vec3 color; int material, bone; float melt; };   // kind 0: capsule a-b, 1: egg at a with radii b, turned by c, 2: box at a with half sizes b, turned by c, 3: ring at a with radius b.x, axis c
struct Recipe {
    std::string name; float cell = .005f; std::vector<Part> parts; int bone = 0, material = Plain; vec3 color{1, 1, 1}; float melt = 0, rough = 0; bool mirror = false; int mirrorBone = 0;
    Recipe& paint(vec3 c, int m) { color = c; material = m; return *this; }
    Recipe& on(int b, float soft = 0) { bone = b; melt = soft; return *this; }
    void put(Part p) { p.color = color; p.material = material; p.bone = bone; p.melt = melt; parts.push_back(p); }
    Recipe& stick(vec3 a, vec3 b, float r, float r2) { put({0, a, b, {}, r, r2, {}, 0, 0, 0}); return *this; }
    Recipe& egg(vec3 at, vec3 size, vec3 turn = {}) { put({1, at, size, turn, 0, 0, {}, 0, 0, 0}); return *this; }
    Recipe& box(vec3 at, vec3 half, float round, vec3 turn = {}) { put({2, at, half, turn, round, 0, {}, 0, 0, 0}); return *this; }
    Recipe& ring(vec3 at, float radius, float thick, vec3 axis) { put({3, at, {radius, 0, 0}, normalize(axis), thick, 0, {}, 0, 0, 0}); return *this; }
};
vec3 unturn(vec3 q, vec3 t) { if (t.z) q = rotate(q, {0, 0, 1}, -t.z); if (t.y) q = rotate(q, {0, 1, 0}, -t.y); if (t.x) q = rotate(q, {1, 0, 0}, -t.x); return q; }
float away(const Part& s, vec3 p) {
    if (s.kind == 0) { vec3 d = s.b - s.a, q = p - s.a; float t = clamp(dot(q, d) / dot(d, d), 0, 1); return length(q - d * t) - mix(s.r, s.r2, t); }
    vec3 q = unturn(p - s.a, s.c);
    if (s.kind == 1) { float k = length(vec3{q.x / s.b.x, q.y / s.b.y, q.z / s.b.z}), l = length(vec3{q.x / (s.b.x * s.b.x), q.y / (s.b.y * s.b.y), q.z / (s.b.z * s.b.z)}); return l > 1e-6f ? k * (k - 1) / l : -std::min(s.b.x, std::min(s.b.y, s.b.z)); }
    if (s.kind == 2) { vec3 e{std::fabs(q.x) - s.b.x + s.r, std::fabs(q.y) - s.b.y + s.r, std::fabs(q.z) - s.b.z + s.r}; return length(vec3{std::max(e.x, 0.f), std::max(e.y, 0.f), std::max(e.z, 0.f)}) + std::min(std::max(e.x, std::max(e.y, e.z)), 0.f) - s.r; }
    q = p - s.a; float h = dot(q, s.c), r = length(q - s.c * h) - s.b.x; return std::sqrt(h * h + r * r) - s.r;
}
float melted(float a, float b, float k) { if (k <= 0) return std::min(a, b); float h = std::max(k - std::fabs(a - b), 0.f) / k; return std::min(a, b) - h * h * k * .25f; }
float lumps(vec3 p, float s) { return fbm(p.x * s + p.z * 7.3f, p.y * s - p.z * 5.1f, 3, 5) + fbm(p.z * s + 3.7f, p.x * s * .9f + p.y * 4.3f, 3, 9) - 1.f; }

ToyMesh cook(const Recipe& R) {
    ToyMesh m; m.name = R.name; auto shape = [&](vec3 p) { float d = 1e3f; for (auto& s : R.parts) d = melted(d, away(s, p), s.melt); return R.rough > 0 ? d + lumps(p, .9f / std::max(R.rough * 8, .02f)) * R.rough : d; };
    vec3 lo{1e3f, 1e3f, 1e3f}, hi = -lo; for (auto& s : R.parts) { m.bones = std::max(m.bones, s.bone + 1); float r = s.kind == 0 ? std::max(s.r, s.r2) : s.kind == 3 ? s.b.x + s.r : length(s.b); for (vec3 c : {s.a, s.kind == 0 ? s.b : s.a}) { lo = {std::min(lo.x, c.x - r), std::min(lo.y, c.y - r), std::min(lo.z, c.z - r)}; hi = {std::max(hi.x, c.x + r), std::max(hi.y, c.y + r), std::max(hi.z, c.z + r)}; } }
    const float cell = R.cell, pad = cell * 3 + R.rough; lo = lo - vec3{pad, pad, pad}; hi = hi + vec3{pad, pad, pad}; const int nx = int((hi.x - lo.x) / cell) + 2, ny = int((hi.y - lo.y) / cell) + 2, nz = int((hi.z - lo.z) / cell) + 2;
    auto at = [&](int x, int y, int z) { return vec3{lo.x + x * cell, lo.y + y * cell, lo.z + z * cell}; }; auto id = [&](int x, int y, int z) { return (size_t(y) * nz + z) * nx + x; }; std::vector<float> f(size_t(nx) * ny * nz); std::vector<uint32_t> vert(f.size(), ~0u);
    parallelFor(ny, [&](int y) { for (int z = 0; z < nz; z++) for (int x = 0; x < nx;) { float d = shape(at(x, y, z)); f[id(x, y, z)] = d; int skip = std::max(0, int((std::fabs(d) - cell * 3 - R.rough) / (cell * 1.8f))); for (int k = 1; k <= skip && x + k < nx; k++) f[id(x + k, y, z)] = d; x += skip + 1; } });
    for (int y = 0; y + 1 < ny; y++) for (int z = 0; z + 1 < nz; z++) for (int x = 0; x + 1 < nx; x++) {
        float c[8]; int in = 0; for (int k = 0; k < 8; k++) { c[k] = f[id(x + (k & 1), y + (k >> 1 & 1), z + (k >> 2))]; in += c[k] < 0; } if (!in || in == 8) continue;
        vec3 s{}; int n = 0; for (int a = 0; a < 8; a++) for (int b : {1, 2, 4}) if (!(a & b) && (c[a] < 0) != (c[a | b] < 0)) { float t = c[a] / (c[a] - c[a | b]); vec3 pa{float(a & 1), float(a >> 1 & 1), float(a >> 2)}, pb{float((a | b) & 1), float((a | b) >> 1 & 1), float((a | b) >> 2)}; s += mix(pa, pb, t); n++; }
        vert[id(x, y, z)] = uint32_t(m.v.size()); ToyVertex v{}; v.pos = at(x, y, z) + s * (cell / n); m.v.push_back(v);
    }
    parallelFor(int(m.v.size() / 256 + 1), [&](int b) {
        for (size_t i = size_t(b) * 256; i < std::min(m.v.size(), size_t(b + 1) * 256); i++) {
            ToyVertex& v = m.v[i]; float e = cell * .4f; for (int k = 0; k < 3; k++) { vec3 p = v.pos; v.normal = normalize({shape(p + vec3{e, 0, 0}) - shape(p - vec3{e, 0, 0}), shape(p + vec3{0, e, 0}) - shape(p - vec3{0, e, 0}), shape(p + vec3{0, 0, e}) - shape(p - vec3{0, 0, e})}); if (k < 2) v.pos = p - v.normal * clamp(shape(p), -cell, cell); }
            float best = 1e9f; for (auto& s : R.parts) best = std::min(best, away(s, v.pos)); float all = 0, w[16] = {}, bones = 0; const Part* main = nullptr; for (auto& s : R.parts) { float d = away(s, v.pos) - best, k = std::exp(-d / (cell * .5f)), j = std::exp(-d / (.006f + s.melt * .22f)); v.color += s.color * k; all += k; w[s.bone] += j; bones += j; if (d <= 1e-7f && !main) main = &s; }
            v.color = v.color * (1 / all); v.material = float(main ? main->material : 0); for (int k = 0; k < 4; k++) { int q = 0; for (int a = 1; a < 16; a++) if (w[a] > w[q]) q = a; v.bone[k] = uint8_t(q); v.weight[k] = uint8_t(std::max(w[q], 0.f) / bones * 255 + .5f); w[q] = -1; }
            vec3 n = v.normal, s = sideways(n), u = cross(n, s); float see = 0, big = std::max(cell * 6, .02f); for (int k = 0; k < 7; k++) { float an = k * 2.39996f, r = std::sqrt((k + .3f) / 7.f) * .9f; vec3 dir = n * std::sqrt(1 - r * r) + s * (std::cos(an) * r) + u * (std::sin(an) * r); float o = 1; for (float h : {.4f, 1.f, 2.5f}) o = std::min(o, clamp(shape(v.pos + dir * (h * big)) / (h * big * .55f), 0, 1)); see += o / 7; } v.open = see; v.thick = .12f; for (float h = cell; h < .12f; h += cell) if (shape(v.pos - n * h) > 0) { v.thick = h; break; }
        }
    });
    for (int y = 1; y + 1 < ny; y++) for (int z = 1; z + 1 < nz; z++) for (int x = 1; x + 1 < nx; x++) {
        bool a = f[id(x, y, z)] < 0; auto face = [&](uint32_t p, uint32_t q, uint32_t r, uint32_t s) { if (p == ~0u || q == ~0u || r == ~0u || s == ~0u) return; for (uint32_t k : {p, q, r, p, r, s}) m.i.push_back(k); };
        if (a != (f[id(x + 1, y, z)] < 0)) face(vert[id(x, y - 1, z - 1)], vert[id(x, y, z - 1)], vert[id(x, y, z)], vert[id(x, y - 1, z)]);
        if (a != (f[id(x, y + 1, z)] < 0)) face(vert[id(x - 1, y, z - 1)], vert[id(x, y, z - 1)], vert[id(x, y, z)], vert[id(x - 1, y, z)]);
        if (a != (f[id(x, y, z + 1)] < 0)) face(vert[id(x - 1, y - 1, z)], vert[id(x, y - 1, z)], vert[id(x, y, z)], vert[id(x - 1, y, z)]);
    }
    return m;
}
// a thin sheet: every point from fn(u, v), two sides
template <class F> void sheet(ToyMesh& m, int nu, int nv, vec3 color, int material, int bone, F fn) {
    uint32_t base = uint32_t(m.v.size()); for (int j = 0; j <= nv; j++) for (int i = 0; i <= nu; i++) { float u = float(i) / nu, v = float(j) / nv, e = .01f; ToyVertex q{}; q.pos = fn(u, v); q.normal = normalize(cross(fn(u + e, v) - fn(u - e, v), fn(u, v + e) - fn(u, v - e))); q.color = color; q.material = float(material); q.open = 1; q.thick = .001f; q.bone[0] = uint8_t(bone); q.weight[0] = 255; m.v.push_back(q); }
    for (int j = 0; j < nv; j++) for (int i = 0; i < nu; i++) { uint32_t a = base + j * (nu + 1) + i; for (uint32_t k : {a, a + 1, a + nu + 2, a, a + nu + 2, a + nu + 1}) m.i.push_back(k); } m.bones = std::max(m.bones, bone + 1);
}
void join(ToyMesh& to, const ToyMesh& from) { uint32_t base = uint32_t(to.v.size()); to.v.insert(to.v.end(), from.v.begin(), from.v.end()); for (auto k : from.i) to.i.push_back(base + k); to.bones = std::max(to.bones, from.bones); }

const vec3 black{.012f, .010f, .010f};

Recipe dog() {   // Biscuit. Bones: body, head, four legs, tail, ears. He looks along +z and stands on y = 0
    Recipe r; r.name = "dog"; r.cell = .0052f; const vec3 gold{.50f, .235f, .070f}, cream{.78f, .64f, .45f}; r.melt = .05f;
    r.paint(gold, Fur).on(0, .06f).stick({0, .235f, -.13f}, {0, .245f, .10f}, .083f, .090f).egg({0, .265f, .115f}, {.082f, .090f, .080f}); r.paint(cream, Fur).egg({0, .225f, .165f}, {.062f, .085f, .052f}); r.paint(gold, Fur).egg({0, .235f, -.165f}, {.085f, .088f, .070f});
    r.on(1, .035f).stick({0, .30f, .14f}, {0, .375f, .185f}, .062f, .068f).egg({0, .415f, .195f}, {.090f, .082f, .086f}); r.paint(cream, Fur).egg({0, .388f, .268f}, {.043f, .034f, .058f}).egg({.047f, .378f, .235f}, {.040f, .036f, .040f}).egg({-.047f, .378f, .235f}, {.040f, .036f, .040f}).egg({0, .455f, .255f}, {.013f, .034f, .028f});
    r.paint(black, Rubber).on(1, .004f).egg({0, .407f, .322f}, {.017f, .012f, .013f}); r.paint(black, Eye).on(1, 0); for (float s : {-1.f, 1.f}) r.egg({s * .041f, .432f, .268f}, {.0125f, .0145f, .0105f});
    r.paint({.55f, .10f, .09f}, Rubber).on(1, .004f).egg({.006f, .352f, .300f}, {.015f, .007f, .034f}, {.45f, 0, 0});
    r.paint(gold * .72f, Fur); for (int s : {0, 1}) { float d = s ? -1.f : 1.f; r.on(7 + s, .018f).egg({d * .066f, .492f, .172f}, {.030f, .055f, .016f}, {-.10f, d * .25f, -d * .22f}); }
    for (int k = 0; k < 4; k++) { float d = k & 1 ? -1.f : 1.f, z = k < 2 ? .115f : -.150f; r.paint(gold, Fur).on(2 + k, .03f).stick({d * .056f, .20f, z}, {d * .058f, .10f, z + (k < 2 ? 0.f : -.018f)}, k < 2 ? .040f : .052f, .028f); r.paint(cream, Fur).stick({d * .058f, .10f, z + (k < 2 ? 0.f : -.018f)}, {d * .058f, .030f, z + .004f}, .027f, .024f).egg({d * .058f, .020f, z + .018f}, {.028f, .021f, .036f}); }
    r.paint(gold, Fur).on(6, .03f).stick({0, .285f, -.205f}, {0, .372f, -.262f}, .030f, .034f).stick({0, .372f, -.262f}, {0, .432f, -.222f}, .034f, .020f); r.paint(cream, Fur).stick({0, .420f, -.240f}, {0, .445f, -.205f}, .018f, .012f);
    r.paint({.03f, .16f, .42f}, Rubber).on(1, .002f).ring({0, .318f, .150f}, .066f, .0085f, {0, .86f, .5f}); r.paint({.8f, .55f, .14f}, Metal).egg({0, .272f, .212f}, {.012f, .013f, .004f}); return r;
}
Recipe duck() {   // bones: body, neck and head, two wings, two feet. The water line is y = .05
    Recipe r; r.name = "duck"; r.cell = .0036f; const vec3 white{.80f, .77f, .70f}, wing{.62f, .56f, .47f}, bill{.85f, .36f, .03f}; r.paint(white, Feather).on(0, .04f).egg({0, .090f, -.010f}, {.072f, .062f, .115f}, {-.10f, 0, 0}).egg({0, .100f, .060f}, {.058f, .058f, .058f}).stick({0, .112f, -.105f}, {0, .152f, -.158f}, .032f, .010f);
    r.on(0, .008f).stick({0, .146f, -.150f}, {.004f, .172f, -.140f}, .008f, .004f);
    r.on(1, .025f).stick({0, .125f, .075f}, {0, .200f, .098f}, .036f, .030f).egg({0, .230f, .108f}, {.040f, .041f, .045f}); r.on(1, .006f); for (int k = 0; k < 3; k++) r.stick({(k - 1) * .008f, .262f, .098f}, {(k - 1) * .024f, .290f + (k == 1 ? .012f : 0), .080f}, .0075f, .0030f);   // the tuft on his head
    r.paint(bill, Rubber).on(1, .006f).egg({0, .222f, .160f}, {.021f, .0085f, .034f}, {.10f, 0, 0}).egg({0, .212f, .154f}, {.017f, .006f, .028f}, {.10f, 0, 0}); r.paint(black, Eye).on(1, 0); for (float s : {-1.f, 1.f}) r.egg({s * .0315f, .240f, .130f}, {.0062f, .0080f, .0070f});
    for (int s : {0, 1}) { float d = s ? -1.f : 1.f; r.paint(wing, Feather).on(2 + s, .006f).egg({d * .066f, .108f, -.018f}, {.014f, .042f, .078f}, {-.16f, d * .10f, d * .18f}).egg({d * .064f, .116f, -.075f}, {.010f, .024f, .055f}, {-.32f, d * -.12f, d * .18f}); r.paint(bill, Rubber).on(4 + s, .008f).stick({d * .026f, .050f, .005f}, {d * .028f, .010f, .010f}, .0075f, .0065f).egg({d * .030f, .006f, .032f}, {.024f, .0058f, .032f}); } return r;
}
Recipe bench() {
    Recipe r; r.name = "bench"; r.cell = .0072f; for (int k = 0; k < 4; k++) r.paint(vec3{.235f, .125f, .060f} * (1 + .18f * (k % 2)), Wood).box({0, .395f, -.150f + k * .094f}, {.66f, .016f, .041f}, .008f); for (int k = 0; k < 3; k++) r.paint(vec3{.235f, .125f, .060f} * (1.1f - .14f * (k % 2)), Wood).box({0, .520f + k * .105f, -.205f - k * .022f}, {.66f, .043f, .014f}, .008f, {.21f, 0, 0});
    r.paint({.050f, .055f, .060f}, Metal); for (float s : {-1.f, 1.f}) { float x = s * .54f; r.on(0, .02f).stick({x, .375f, .150f}, {x, .012f, .185f}, .017f, .017f).stick({x, .375f, -.180f}, {x, .012f, -.250f}, .017f, .017f).stick({x, .372f, .150f}, {x, .372f, -.180f}, .015f, .015f).stick({x, .372f, -.190f}, {x, .770f, -.268f}, .015f, .013f).stick({x, .375f, .150f}, {x, .570f, .125f}, .014f, .013f).stick({x, .570f, .125f}, {x, .580f, -.225f}, .016f, .016f); } return r;
}
std::vector<ToyMesh> thin() {   // things made of cloth and paper
    std::vector<ToyMesh> out; const vec3 red{.62f, .007f, .012f}, deep{.36f, .004f, .010f}, yellow{.80f, .44f, .045f};
    {   // the kite hangs in the x-y plane, its nose at the top; the cloth bulges a little
        Recipe f; f.name = "kite"; f.cell = .0045f; f.paint({.30f, .18f, .09f}, Wood).stick({0, .42f, -.004f}, {0, -.48f, -.004f}, .0065f, .0065f).stick({-.34f, .13f, .0f}, {.34f, .13f, .0f}, .0060f, .0060f); ToyMesh m = cook(f);
        auto part = [&](float sx, vec2 top, vec2 side, vec2 mid, vec3 c) { sheet(m, 10, 10, c, Cloth, 0, [=](float u, float v) { vec2 a = top + (mid - top) * u, b = side + (mid - side) * u, p = a + (b - a) * v; float bulge = .05f * std::sin(PI * clamp(u, 0, 1)) * std::sin(PI * clamp(v, 0, 1)); return vec3{p.x * sx, p.y, .006f + bulge}; }); };
        for (float s : {-1.f, 1.f}) { part(s, {0, .42f}, {.34f, .13f}, {0, .13f}, s > 0 ? red : deep); part(s, {.34f, .13f}, {0, -.48f}, {0, .13f}, s > 0 ? deep : red); } out.push_back(std::move(m)); }
    {   // a leaf for close-ups: long axis y, 1 metre long before scaling, bent along the middle rib, with a stem
        ToyMesh m; auto half = [](float u) { return .30f * std::pow(std::sin(PI * std::pow(clamp(u, .001f, .999f), .78f)), .85f) * (1 + .055f * std::sin(u * 88)); }; sheet(m, 26, 48, {.34f, .40f, .035f}, Leafy, 0, [=](float u, float v) { float x = (u * 2 - 1) * half(v), y = v - .5f; return vec3{x, y, .22f * std::fabs(x) + .10f * y * y - .055f * std::sin(v * 5) + .012f * std::sin(v * 30) * std::fabs(x) * 4}; });
        Recipe b; b.cell = .010f; b.paint({.22f, .22f, .05f}, Plain).stick({.02f, -.74f, .06f}, {0, -.49f, .035f}, .013f, .010f); join(m, cook(b)); m.name = "leaf"; m.bones = 1; out.push_back(std::move(m)); }
    { ToyMesh m; m.name = "bow"; for (float s : {-1.f, 1.f}) sheet(m, 4, 4, yellow, Cloth, 0, [=](float u, float v) { return vec3{s * (.004f + u * .055f), (v - .5f) * (.012f + u * .050f), .012f * std::sin(u * 3 + v * 2)}; }); out.push_back(std::move(m)); }
    { ToyMesh m; m.name = "butterfly"; for (int s : {0, 1}) { float d = s ? -1.f : 1.f; sheet(m, 6, 6, {.85f, .52f, .10f}, Cloth, 1 + s, [=](float u, float v) { float a = (v - .35f) * 2.3f, r = u * (.030f + .010f * std::sin(v * PI * 2.6f)); return vec3{d * (.002f + r * std::cos(a)), .0f, r * std::sin(a)}; }); } Recipe b; b.cell = .0012f; b.paint(black, Fur).stick({0, 0, -.014f}, {0, .001f, .012f}, .0022f, .0026f); join(m, cook(b)); out.push_back(std::move(m)); }
    { ToyMesh m; m.name = "bird"; for (int s : {0, 1}) { float d = s ? -1.f : 1.f; sheet(m, 8, 3, {.030f, .034f, .048f}, Feather, 1 + s, [=](float u, float v) { return vec3{d * (.01f + u * .19f), .018f * std::sin(u * 2.6f), .035f - u * u * .085f - v * .062f * (1 - u * .82f)}; }); } Recipe b; b.cell = .0032f; b.paint({.035f, .038f, .050f}, Feather).on(0, .02f).stick({0, 0, .055f}, {0, 0, -.055f}, .019f, .009f).egg({0, .004f, .070f}, {.017f, .016f, .021f}).stick({0, 0, -.05f}, {.022f, 0, -.115f}, .006f, .002f).stick({0, 0, -.05f}, {-.022f, 0, -.115f}, .006f, .002f); join(m, cook(b)); out.push_back(std::move(m)); }
    { ToyMesh m; m.name = "poppy"; Recipe b; b.cell = .0018f; b.paint({.10f, .20f, .04f}, Plain).stick({0, -.11f, 0}, {.003f, 0, 0}, .0026f, .0022f); b.paint({.03f, .03f, .02f}, Fur).egg({.003f, .006f, 0}, {.0065f, .0055f, .0065f}); m = cook(b); m.name = "poppy"; for (int k = 0; k < 5; k++) sheet(m, 5, 5, {.78f, .045f, .020f}, Cloth, 0, [=](float u, float v) { float a = k * 1.2566f + (v - .5f) * 1.5f, r = u * .034f * (.8f + .2f * std::sin(v * PI)); return vec3{.003f + r * std::cos(a), .004f + u * u * .022f + (k % 2) * .001f, r * std::sin(a)}; }); out.push_back(std::move(m)); }
    { ToyMesh m; m.name = "book"; Recipe b; b.cell = .0028f; b.paint({.10f, .17f, .24f}, Paper).box({.047f, 0, 0}, {.048f, .004f, .066f}, .002f, {0, 0, .10f}).box({-.047f, 0, 0}, {.048f, .004f, .066f}, .002f, {0, 0, -.10f}); b.paint({.76f, .70f, .58f}, Paper).box({.044f, .009f, 0}, {.043f, .006f, .061f}, .003f, {0, 0, .10f}).box({-.044f, .009f, 0}, {.043f, .006f, .061f}, .003f, {0, 0, -.10f}); m = cook(b); m.name = "book"; out.push_back(std::move(m)); }
    return out;
}
}  // namespace

std::vector<ToyMesh> makeToys() {
    std::vector<Recipe> r{dog(), duck(), bench()}; auto add = [&](const char* name, float cell) -> Recipe& { r.push_back({}); r.back().name = name; r.back().cell = cell; return r.back(); };
    add("ball", .0022f).paint({.70f, .025f, .020f}, Rubber).egg({}, {.040f, .040f, .040f}).paint({.80f, .76f, .66f}, Rubber).on(0, .002f).ring({}, .0375f, .0060f, {.3f, 1, .2f});
    add("phone", .0011f).paint({.018f, .018f, .022f}, Metal).box({}, {.0370f, .0760f, .0046f}, .0042f).paint({1, 1, 1}, Screen).box({0, 0, .0012f}, {.0342f, .0725f, .0042f}, .0030f);
    { Recipe& b = add("bread", .0030f); b.rough = .0035f; b.paint({.46f, .20f, .065f}, Bread).on(0, .02f).stick({-.060f, .036f, 0}, {.060f, .036f, 0}, .038f, .038f).egg({0, .046f, 0}, {.070f, .038f, .038f}); }
    { Recipe& b = add("slice", .0020f); b.rough = .0012f; b.paint({.44f, .20f, .07f}, Bread).box({0, 0, 0}, {.038f, .040f, .0070f}, .006f).paint({.80f, .66f, .44f}, Bread).on(0, 0).box({0, 0, 0}, {.034f, .036f, .0078f}, .005f); }
    add("cane", .0040f).paint({.13f, .060f, .028f}, Wood).on(0, .01f).stick({0, .015f, 0}, {0, .62f, 0}, .0095f, .0115f).stick({0, .62f, 0}, {.012f, .668f, 0}, .0115f, .0120f).stick({.012f, .668f, 0}, {.048f, .690f, 0}, .0120f, .0120f).stick({.048f, .690f, 0}, {.086f, .672f, 0}, .0120f, .0105f).paint({.02f, .02f, .02f}, Rubber).stick({0, .010f, 0}, {0, .030f, 0}, .013f, .012f);
    { Recipe& g = add("glasses", .0016f); g.paint({.42f, .30f, .13f}, Metal); for (float s : {-1.f, 1.f}) g.ring({s * .092f, 1.092f, .300f}, .058f, .0034f, {s * .24f, 0, 1}).stick({s * .150f, 1.100f, .283f}, {s * .286f, 1.112f, .030f}, .0032f, .0030f); g.stick({-.034f, 1.100f, .313f}, {.034f, 1.100f, .313f}, .0034f, .0034f); }
    for (int k = 0; k < 4; k++) { Recipe& s = add(("chunk" + std::to_string(k)).c_str(), .0060f); Rng q(90 + k); s.rough = .022f; s.paint(vec3{.50f, .46f, .40f} * q(.85f, 1.1f), Rock).on(0, .01f).box({}, {q(.05f, .09f), q(.035f, .06f), q(.045f, .08f)}, .012f, {q(-.5f, .5f), q(-.5f, .5f), q(-.5f, .5f)}).box({q(-.04f, .04f), q(-.02f, .02f), q(-.03f, .03f)}, {q(.03f, .05f), q(.03f, .05f), q(.03f, .06f)}, .01f, {q(-1, 1), q(-1, 1), 0}); }
    { Recipe& s = add("capstone", .0080f); s.rough = .008f; s.paint({.52f, .48f, .42f}, Rock).box({}, {.288f, .055f, .185f}, .022f); } { Recipe& s = add("capbroken", .0070f); s.rough = .016f; s.paint({.52f, .48f, .42f}, Rock).box({-.13f, 0, 0}, {.150f, .055f, .180f}, .022f, {0, .1f, -.05f}); }
    { Recipe& s = add("wallbit", .0080f); s.rough = .012f; s.paint({.50f, .46f, .40f}, Rock).box({}, {.290f, .110f, .128f}, .012f); }
    { Recipe& s = add("mound", .030f); s.rough = .05f; s.paint({.26f, .20f, .045f}, Litter).egg({0, 0, 0}, {1, 1, 1}); }
    { Recipe& s = add("drop", .0040f); s.paint({.85f, .95f, 1.f}, Water).egg({}, {.02f, .02f, .02f}); }
    { Recipe& s = add("stick", .0030f); s.rough = .002f; s.paint({.15f, .095f, .055f}, Wood).stick({0, 0, -.14f}, {.012f, .006f, .02f}, .0062f, .0055f).stick({.012f, .006f, .02f}, {0, 0, .15f}, .0055f, .0034f).stick({.010f, .005f, .0f}, {.036f, .016f, .05f}, .0036f, .0022f); }
    std::vector<ToyMesh> out; for (auto& k : r) out.push_back(cook(k)); for (auto& k : thin()) out.push_back(std::move(k)); return out;
}

const char* toyStamp() { return SHAPES_HASH; }
