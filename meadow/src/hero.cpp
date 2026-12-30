// The hero: the round-headed, spiky-haired host. The body is described by distances ("how far is this point from the skin?")
// and turned into triangles once, when the program starts. Every corner also learns what its material needs to know:
// how far it is from each part, which way the threads and hairs run, where the seams are, how open and how thick the spot is.
// The colours, the fabrics and the face are drawn by shaders/hero.frag.
#include "parallel.h"
#include "world.h"

namespace {
enum Part { Skin, Hair, Band, Hoodie, Pants, Shoe, Sole, Cord, Parts };
float capsule(vec3 p, vec3 a, vec3 b, float ra, float rb) { vec3 d = b - a, q = p - a; float t = clamp(dot(q, d) / dot(d, d), 0, 1); return length(q - d * t) - mix(ra, rb, t); }
float ellipsoid(vec3 p, vec3 c, vec3 r) { vec3 q = p - c; float k = length(vec3{q.x / r.x, q.y / r.y, q.z / r.z}), l = length(vec3{q.x / (r.x * r.x), q.y / (r.y * r.y), q.z / (r.z * r.z)}); return l > 1e-6f ? k * (k - 1) / l : -std::min(r.x, std::min(r.y, r.z)); }
float blend(float a, float b, float k) { float h = std::max(k - std::fabs(a - b), 0.f) / k; return std::min(a, b) - h * h * k * .25f; }
float carve(float a, float b, float k) { return -blend(-a, b, k); }
float folds(vec3 p, float s) { return std::sin(p.y * 46 * s + std::sin(p.x * 21 + p.z * 17) * 1.7f) * .5f + std::sin(p.y * 83 * s + p.z * 31 + p.x * 13) * .25f; }

struct Spike { vec3 a, b; float r; };
const std::vector<Spike> spikes = [] {
    std::vector<Spike> s; Rng r(8); vec3 c{0, 1.13f, 0};
    auto ring = [&](int n, float lift, float len, float rad, float turn) { for (int k = 0; k < n; k++) { float a = k * 2 * PI / n + turn + r(-.12f, .12f), e = lift + r(-.07f, .07f); vec3 d{std::sin(a) * std::cos(e), std::sin(e), std::cos(a) * std::cos(e)}; if (d.z > .45f && e < .75f) continue; vec3 tip = normalize(d + vec3{r(-.16f, .16f), .34f + r(0, .2f), -.10f}); s.push_back({c + d * .235f, c + d * .245f + tip * (len * r(.85f, 1.2f)), rad}); } };
    ring(13, .50f, .150f, .074f, 0); ring(10, .86f, .175f, .076f, .3f); ring(6, 1.18f, .19f, .074f, .1f); s.push_back({c + vec3{0, .24f, 0}, c + vec3{.015f, .45f, -.03f}, .072f});
    for (int k = 0; k < 8; k++) { float a = PI + (k - 3.5f) * .36f; vec3 d{std::sin(a) * .97f, .22f, std::cos(a) * .97f}; s.push_back({c + d * .235f, c + d * .27f + normalize(d + vec3{0, -.45f, 0}) * .105f, .068f}); }  // the back of the head
    for (int k = 0; k < 6; k++) { float a = (k - 2.5f) * .27f; vec3 d{std::sin(a) * .84f, .56f, std::cos(a) * .84f}; s.push_back({c + d * .245f, c + d * .262f + normalize(vec3{d.x * .7f + (k % 2 ? .10f : -.08f), .95f, d.z * .55f}) * r(.12f, .165f), .056f}); }  // the front
    return s;
}();

// the middle lines of the legs and the sleeves
const vec3 hipL{.072f, .52f, 0}, hipR{-.072f, .52f, 0}, kneeL{.092f, .30f, .018f}, kneeR{-.092f, .30f, .035f}, footL{.095f, .085f, .012f}, footR{-.105f, .085f, .045f};
const vec3 shL{.165f, .785f, 0}, elL{.232f, .625f, -.022f}, haL{.215f, .478f, .045f}, shR{-.165f, .785f, 0}, elR{-.245f, .640f, -.055f}, haR{-.165f, .545f, .095f};
vec3 inShoe(vec3 p) { return p.x > 0 ? rotate(p - vec3{.095f, 0, .02f}, {0, 1, 0}, -.22f) : rotate(p - vec3{-.105f, 0, .055f}, {0, 1, 0}, .30f); }
struct Sewn { float chest, hood, sleeve; };   // the pieces the hoodie is sewn from

void distances(vec3 p, float (&d)[Parts], Sewn* sewn = nullptr) {
    vec3 m{std::fabs(p.x), p.y, p.z}, head{0, 1.12f, .01f}; for (float& q : d) q = 1e3f;
    // shoes: a flat sole, a rounded toe
    vec3 f = inShoe(p);
    float shoe = blend(ellipsoid(f, {0, .052f, .055f}, {.060f, .050f, .098f}), ellipsoid(f, {0, .072f, -.022f}, {.052f, .062f, .060f}), .05f), cut = f.y - .026f; d[Shoe] = std::max(shoe, -cut); d[Sole] = std::max(std::max(ellipsoid(f, {0, .030f, .030f}, {.066f, .06f, .132f}), cut), -(f.y - .001f));
    // legs: the weight is on one side
    float w = folds(p, 1) * .0035f;
    d[Pants] = blend(blend(capsule(p, hipL, kneeL, .078f, .062f), capsule(p, kneeL, footL, .061f, .056f), .03f), blend(capsule(p, hipR, kneeR, .078f, .062f), capsule(p, kneeR, footR, .061f, .056f), .03f), .02f) + w;
    // hoodie: chest, hem, hood, sleeves, pocket
    float chest = blend(ellipsoid(p, {0, .70f, 0}, {.148f, .165f, .112f}), ellipsoid(p, {0, .555f, .004f}, {.150f, .085f, .118f}), .10f); chest = blend(chest, capsule(m, {.05f, .80f, 0}, {.125f, .785f, 0}, .058f, .056f), .06f); chest = std::max(chest, -(p.y - .487f));
    float hem = std::max(ellipsoid(p, {0, .505f, .004f}, {.150f, .060f, .117f}), std::fabs(p.y - .505f) - .018f); chest = blend(chest, hem, .012f);
    float hood = blend(capsule(p, {-.075f, .845f, -.055f}, {.075f, .845f, -.055f}, .062f, .062f), ellipsoid(p, {0, .80f, -.105f}, {.10f, .085f, .055f}), .06f); hood = blend(hood, capsule(m, {.075f, .845f, -.045f}, {.045f, .835f, .075f}, .050f, .034f), .05f);
    float sleeve = std::min(blend(capsule(p, shL, elL, .058f, .050f), capsule(p, elL, haL, .049f, .045f), .035f), blend(capsule(p, shR, elR, .058f, .050f), capsule(p, elR, haR, .049f, .046f), .035f)); float pocket = ellipsoid(m, {0, .575f, .112f}, {.092f, .052f, .022f});
    if (sewn) *sewn = {chest, hood, sleeve};
    d[Hoodie] = blend(blend(blend(chest, hood, .035f), sleeve, .035f), pocket, .012f) + folds(p, .9f) * .0032f; d[Hoodie] = carve(d[Hoodie], ellipsoid(p, {0, .90f, .035f}, {.062f, .075f, .062f}), .015f);
    d[Cord] = std::min(capsule(m, {.026f, .826f, .088f}, {.032f, .745f, .119f}, .0058f, .0058f), capsule(m, {.032f, .745f, .119f}, {.032f, .725f, .121f}, .0085f, .0080f));
    // one hand hangs down, the other is in the pocket
    vec3 h = p - vec3{.212f, .432f, .055f}; float hand = blend(ellipsoid(h, {}, {.030f, .040f, .036f}), capsule(h, {-.004f, -.022f, .006f}, {-.012f, -.058f, .014f}, .021f, .014f), .02f); hand = blend(hand, capsule(h, {-.012f, .010f, .026f}, {-.020f, -.026f, .045f}, .0125f, .0100f), .012f);
    float ears = ellipsoid(m, {.283f, 1.095f, -.012f}, {.026f, .046f, .036f}), skull = ellipsoid(p, head, {.288f, .272f, .278f}), neck = capsule(p, {0, .82f, 0}, {0, .92f, 0}, .056f, .056f); d[Skin] = blend(std::min(skull, blend(ears, skull, .015f)), neck, .03f); d[Skin] = std::min(d[Skin], hand);
    // hair: a cap above the headband, then spikes
    vec3 q = p - head; float tilt = q.y - .095f - q.z * .07f, shell = skull - .013f; float cap = std::max(shell, -(tilt - .02f)), nape = std::max(std::max(shell, -(q.y + .115f)), q.z + .055f - std::fabs(q.x) * .12f); d[Hair] = std::min(cap, nape);
    if (d[Hair] < .3f) for (auto& s : spikes) d[Hair] = blend(d[Hair], capsule(p, s.a, s.b, s.r, .004f), .016f);
    // headband with a knot and two ends that hang down behind
    float strip = std::fabs(tilt) - .033f, wrap = skull - .021f; d[Band] = blend(std::max(wrap, strip), std::max(wrap + .010f, strip - .004f), .01f); vec3 k{.02f, 1.192f, -.300f}; d[Band] = std::min(d[Band], ellipsoid(p, k, {.030f, .026f, .020f}));
    auto tail = [&](vec3 a, vec3 b, vec3 c) { auto flat = [](vec3 p, vec3 a, vec3 b, float w) { vec3 u = b - a, q = p - a; float t = clamp(dot(q, u) / dot(u, u), 0, 1); vec3 e = q - u * t; e.y *= .30f; e.x *= .75f; return length(e) - w; }; return std::min(flat(p, a, b, .0075f), flat(p, b, c, .0070f)); }; d[Band] = std::min(d[Band], tail(k, {.085f, 1.150f, -.345f}, {.105f, 1.045f, -.352f})); d[Band] = std::min(d[Band], tail(k, {-.035f, 1.135f, -.345f}, {-.060f, 1.015f, -.350f}));
}
float body(vec3 p, int* part = nullptr) { float d[Parts]; distances(p, d); int b = 0; for (int i = 1; i < Parts; i++) if (d[i] < d[b]) b = i; if (part) *part = b; return d[b]; }

// A thread or hair runs along a line: `along` in metres, and around it as a direction (cosine, sine). `repeat`: how often the fabric's pattern fits around.
void wrap(HeroVertex& v, vec3 a, vec3 b, float before, float repeat) {
    vec3 ax = normalize(b - a), q = v.pos - a; float t = dot(q, ax); vec3 r = normalize(q - ax * t), e1 = normalize(vec3{0, 0, 1} - ax * ax.z), e2 = cross(ax, e1); v.axis = ax; v.wrap[0] = dot(r, e1); v.wrap[1] = dot(r, e2); v.wrap[2] = before + t; v.wrap[3] = repeat;
}
bool second(vec3 p, vec3 a, vec3 b, vec3 c) { return capsule(p, b, c, 0, 0) < capsule(p, a, b, 0, 0); }
void limb(HeroVertex& v, vec3 a, vec3 b, vec3 c, float repeat) { if (second(v.pos, a, b, c)) wrap(v, b, c, length(b - a), repeat); else wrap(v, a, b, 0, repeat); }

// Everything the shader wants to know about one corner. edge: metres to the nearest seam. rib: 1 on cuffs and hem; how far along a hair; 1 on a cord's metal tip
void describe(HeroVertex& v) {
    float d[Parts]; Sewn s; vec3 p = v.pos, m{std::fabs(p.x), p.y, p.z}; distances(p, d, &s); int part = 0; for (int i = 1; i < Parts; i++) if (d[i] < d[part]) part = i; for (int i = 0; i < Parts; i++) v.parts[i] = clamp(d[i] - d[part], 0, .05f);
    v.edge = .05f; v.rib = 0; wrap(v, {0, 0, 0}, {0, 1, 0}, 0, 24); auto seam = [&](float e) { v.edge = std::min(v.edge, std::fabs(e)); };
    if (part == Hoodie) {
        float flat = std::sqrt(p.x * p.x + p.z * p.z);
        if (s.sleeve < std::min(s.chest, s.hood)) { bool left = p.x > 0; if (left) limb(v, shL, elL, haL, 9); else limb(v, shR, elR, haR, 9); float end = left ? length(elL - shL) + length(haL - elL) : length(elR - shR) + length(haR - elR); v.rib = smoothstep(end - .026f, end - .022f, v.wrap[2]); if (left) seam((v.wrap[2] - end + .024f)); }
        else { v.wrap[2] = p.y - .5f * flat; v.rib = smoothstep(.528f, .524f, p.y); seam(p.y - .526f); if (s.hood > .012f && p.z > .04f) seam(std::max(std::max(p.y - .624f, .533f - p.y), (m.x - .094f) * .86f + (p.y - .562f) * .51f)); }   // the front pocket
        seam((s.sleeve - std::min(s.chest, s.hood)) * .65f); if (s.sleeve > .02f) seam((s.hood - s.chest) * .65f);
    } else if (part == Pants) { if (p.x > 0) limb(v, hipL, kneeL, footL, 17); else limb(v, hipR, kneeR, footR, 17); if ((p.x > 0) == (v.wrap[1] * (v.axis.y < 0 ? -1 : 1) > 0)) seam(v.wrap[0] * .065f); }
    else if (part == Hair) {
        float best = 1e9f; size_t k = 0; for (size_t i = 0; i < spikes.size(); i++) { float e = capsule(p, spikes[i].a, spikes[i].b, spikes[i].r, .004f); if (e < best) { best = e; k = i; } }
        wrap(v, spikes[k].a, spikes[k].b, float(k) * .37f, 2); v.rib = clamp((v.wrap[2] - k * .37f) / length(spikes[k].b - spikes[k].a), 0, 1);
    } else if (part == Band) { float tilt = p.y - 1.215f - (p.z - .01f) * .07f; bool loose = p.z < -.305f; v.wrap[2] = tilt; v.wrap[3] = 56; v.rib = loose; if (!loose) seam(std::fabs(tilt) - .028f); }
    else if (part == Shoe || part == Sole) { vec3 f = inShoe(p); wrap(v, p, p + vec3{0, 1, 0}, f.y, 8); float a = std::atan2(f.x, f.z - .02f); v.wrap[0] = std::cos(a); v.wrap[1] = std::sin(a); v.rib = f.z; if (part == Shoe) seam(length(f - vec3{0, .035f, .110f}) - .058f); }
    else if (part == Cord) { vec3 a{.026f, .826f, .088f}, b{.032f, .745f, .119f}, c{.032f, .725f, .121f}; if (p.x < 0) { a.x = -a.x; b.x = -b.x; c.x = -c.x; } wrap(v, a, b, 0, 1); v.rib = smoothstep(.747f, .744f, p.y); (void)c; }
    // openness: a few wide cones, felt out with the distances themselves. The ground counts too
    auto free = [&](vec3 q) { return std::min(body(q), q.y); }; vec3 n = v.normal, a = sideways(n), b = cross(n, a); float sum = 0, all = 0;
    for (int k = 0; k < 9; k++) { float an = k * 2.39996f, r = std::sqrt((k + .2f) / 9.f) * .92f; vec3 dir = normalize(n * std::sqrt(1 - r * r) + a * (std::cos(an) * r) + b * (std::sin(an) * r)); float see = 1; for (float h : {.010f, .026f, .058f, .12f, .22f}) see = std::min(see, clamp(free(p + n * .002f + dir * h) / (h * .55f), 0, 1)); sum += see; all += 1; }
    v.open = sum / all;
    // thickness: how far until we come out at the back?
    v.thick = .10f; for (float h = .006f; h < .10f; h += .006f) if (body(p - n * h) > 0) { v.thick = h; break; }
}
}  // namespace

HeroMesh makeHero() {
    constexpr float cell = .0046f; const vec3 lo{-.42f, -.02f, -.44f}, hi{.42f, 1.68f, .40f}; const int nx = int((hi.x - lo.x) / cell) + 1, ny = int((hi.y - lo.y) / cell) + 1, nz = int((hi.z - lo.z) / cell) + 1; auto at = [&](int x, int y, int z) { return vec3{lo.x + x * cell, lo.y + y * cell, lo.z + z * cell}; };
    std::vector<float> f(size_t(nx) * ny * nz); auto id = [&](int x, int y, int z) { return (size_t(y) * nz + z) * nx + x; };
    parallelFor(ny, [&](int y) { for (int z = 0; z < nz; z++) for (int x = 0; x < nx;) { float d = body(at(x, y, z)); f[id(x, y, z)] = d; int skip = std::max(0, int((std::fabs(d) - cell * 3) / (cell * 1.6f))); for (int k = 1; k <= skip && x + k < nx; k++) f[id(x + k, y, z)] = d; x += skip + 1; } });
    // one point per cell that the surface runs through, joined into quads
    HeroMesh m; std::vector<uint32_t> vert(f.size(), ~0u);
    for (int y = 0; y + 1 < ny; y++) for (int z = 0; z + 1 < nz; z++) for (int x = 0; x + 1 < nx; x++) {
        float c[8]; int in = 0; for (int k = 0; k < 8; k++) { c[k] = f[id(x + (k & 1), y + (k >> 1 & 1), z + (k >> 2))]; in += c[k] < 0; } if (!in || in == 8) continue;
        vec3 s{}; int n = 0; for (int a = 0; a < 8; a++) for (int b : {1, 2, 4}) if (!(a & b) && (c[a] < 0) != (c[a | b] < 0)) { float t = c[a] / (c[a] - c[a | b]); vec3 pa{float(a & 1), float(a >> 1 & 1), float(a >> 2)}, pb{float((a | b) & 1), float((a | b) >> 1 & 1), float((a | b) >> 2)}; s += mix(pa, pb, t); n++; }
        s = s * (1.f / n); vec3 p = at(x, y, z) + s * cell; vert[id(x, y, z)] = uint32_t(m.v.size()); HeroVertex v{}; v.pos = p; m.v.push_back(v);
    }
    parallelFor(int(m.v.size() / 512 + 1), [&](int b) {
        for (size_t i = size_t(b) * 512; i < std::min(m.v.size(), size_t(b + 1) * 512); i++) {
            HeroVertex& v = m.v[i]; vec3 p = v.pos; float e = .0022f;
            for (int k = 0; k < 3; k++) { vec3 n{body(p + vec3{e, 0, 0}) - body(p - vec3{e, 0, 0}), body(p + vec3{0, e, 0}) - body(p - vec3{0, e, 0}), body(p + vec3{0, 0, e}) - body(p - vec3{0, 0, e})}; v.normal = normalize(n); if (k < 2) p = p - v.normal * clamp(body(p), -cell, cell); }   // onto the skin exactly
            v.pos = p; describe(v);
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
