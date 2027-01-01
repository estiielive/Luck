// The people: the round-headed, spiky-haired host, and the others of the film. A body is described by distances ("how far is this point from the skin?")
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
std::vector<Spike> spikyHair(float longer, float hang) {
    std::vector<Spike> s; Rng r(8); vec3 c{0, 1.13f, 0};
    auto ring = [&](int n, float lift, float len, float rad, float turn) { for (int k = 0; k < n; k++) { float a = k * 2 * PI / n + turn + r(-.12f, .12f), e = lift + r(-.07f, .07f); vec3 d{std::sin(a) * std::cos(e), std::sin(e), std::cos(a) * std::cos(e)}; if (d.z > .45f && e < .75f) continue; vec3 tip = normalize(d + vec3{r(-.16f, .16f), .34f + r(0, .2f), -.10f}); tip = normalize(tip + vec3{0, -hang, 0}); s.push_back({c + d * .235f, c + d * .245f + tip * (len * longer * r(.85f, 1.2f)), rad}); } };
    ring(13, .50f, .150f, .074f, 0); ring(10, .86f, .175f, .076f, .3f); ring(6, 1.18f, .19f, .074f, .1f); s.push_back({c + vec3{0, .24f, 0}, c + vec3{.015f, .45f, -.03f}, .072f});
    for (int k = 0; k < 8; k++) { float a = PI + (k - 3.5f) * .36f; vec3 d{std::sin(a) * .97f, .22f, std::cos(a) * .97f}; s.push_back({c + d * .235f, c + d * .27f + normalize(d + vec3{0, -.45f - hang, 0}) * (.105f * longer * longer), .068f}); }  // the back of the head
    for (int k = 0; k < 6; k++) { float a = (k - 2.5f) * .27f; vec3 d{std::sin(a) * .84f, .56f, std::cos(a) * .84f}; s.push_back({c + d * .245f, c + d * .262f + normalize(vec3{d.x * .7f + (k % 2 ? .10f : -.08f), .95f, d.z * .55f}) * r(.12f, .165f) * std::min(longer, 1.25f), .056f}); }  // the front
    return s;
}
struct Joints { vec3 hipL, kneeL, footL, hipR, kneeR, footR, shL, elL, haL, shR, elR, haR; };
struct Shape {   // one person
    Figure who; bool posed; Joints j; std::vector<Spike> spikes; float beard = 0, coat = 0;   // beard: metres long. coat: how far the coat reaches below the hips
    std::vector<vec3> buttons;
};

// the middle lines of the legs and the sleeves: the host as he stands in the pictures, one hand in his pocket ...
const Joints standing = [] { const vec3 hipL{.072f, .52f, 0}, hipR{-.072f, .52f, 0}, kneeL{.092f, .30f, .018f}, kneeR{-.092f, .30f, .035f}, footL{.095f, .085f, .012f}, footR{-.105f, .085f, .045f};
const vec3 shL{.165f, .785f, 0}, elL{.232f, .625f, -.022f}, haL{.215f, .478f, .045f}, shR{-.165f, .785f, 0}, elR{-.245f, .640f, -.055f}, haR{-.165f, .545f, .095f}; return Joints{hipL, kneeL, footL, hipR, kneeR, footR, shL, elL, haL, shR, elR, haR}; }();
// ... and everybody as they are built for the film: legs straight, arms held away from the body, ready to be bent (film/rig.py uses the same numbers)
const Joints ready = [] { const float s = .6428f, c = .7660f; vec3 hL{.074f, .50f, 0}, kL{.080f, .30f, .004f}, fL{.086f, .085f, 0}, sL{.150f, .785f, 0}, eL = sL + vec3{s, -c, 0} * .175f, wL = eL + vec3{s, -c, 0} * .165f; auto m = [](vec3 v) { return vec3{-v.x, v.y, v.z}; }; return Joints{hL, kL, fL, m(hL), m(kL), m(fL), sL, eL, wL, m(sL), m(eL), m(wL)}; }();
vec3 inShoe(const Shape& s, vec3 p) { if (!s.posed) return rotate(p - vec3{p.x > 0 ? .086f : -.086f, 0, 0}, {0, 1, 0}, p.x > 0 ? -.10f : .10f); return p.x > 0 ? rotate(p - vec3{.095f, 0, .02f}, {0, 1, 0}, -.22f) : rotate(p - vec3{-.105f, 0, .055f}, {0, 1, 0}, .30f); }
struct Sewn { float chest, hood, sleeve; };   // the pieces the hoodie is sewn from

void distances(const Shape& S, vec3 p, float (&d)[Parts], Sewn* sewn = nullptr) {
    const auto& [hipL, kneeL, footL, hipR, kneeR, footR, shL, elL, haL, shR, elR, haR] = S.j;
    vec3 m{std::fabs(p.x), p.y, p.z}, head{0, 1.12f, .01f}; for (float& q : d) q = 1e3f;
    // shoes: a flat sole, a rounded toe
    vec3 f = inShoe(S, p);
    float shoe = blend(ellipsoid(f, {0, .052f, .055f}, {.060f, .050f, .098f}), ellipsoid(f, {0, .072f, -.022f}, {.052f, .062f, .060f}), .05f), cut = f.y - .026f; if (S.who == Figure::Mila) shoe = blend(shoe, std::max(capsule(m, {.086f, .07f, 0}, {.082f, .19f, .002f}, .056f, .064f), p.y - .178f), .022f);   // rubber boots
    d[Shoe] = std::max(shoe, -cut); d[Sole] = std::max(std::max(ellipsoid(f, {0, .030f, .030f}, {.066f, .06f, .132f}), cut), -(f.y - .001f));
    // legs: the weight is on one side
    float w = folds(p, 1) * .0035f;
    d[Pants] = blend(blend(capsule(p, hipL, kneeL, .078f, .062f), capsule(p, kneeL, footL, .061f, .056f), .03f), blend(capsule(p, hipR, kneeR, .078f, .062f), capsule(p, kneeR, footR, .061f, .056f), .03f), .02f) + w;
    // hoodie: chest, hem, hood, sleeves, pocket
    const bool hoodie = S.who <= Figure::YouOld;
    float chest = blend(ellipsoid(p, {0, .70f, 0}, {.148f, .165f, .112f}), ellipsoid(p, {0, .555f, .004f}, {.150f, .085f, .118f}), .10f); chest = blend(chest, capsule(m, {.05f, .80f, 0}, {.125f, .785f, 0}, .058f, .056f), .06f); chest = std::max(chest, -(p.y - .487f));
    if (S.who == Figure::Abel) chest = blend(chest, ellipsoid(p, {0, .62f, .018f}, {.168f, .145f, .150f}), .06f);
    if (S.coat > 0) { float low = std::max(.56f - p.y, 0.f), rx = .138f + low * .42f, rz = .112f + low * .46f, k = std::sqrt(p.x * p.x / (rx * rx) + p.z * p.z / (rz * rz)); chest = blend(chest, std::max(std::max((k - 1) * rz * .9f, p.y - .60f), .487f - S.coat - p.y), .03f); }   // a coat widens towards its lower edge
    float hem = std::max(ellipsoid(p, {0, .505f, .004f}, {.150f, .060f, .117f}), std::fabs(p.y - .505f) - .018f); if (S.coat == 0) chest = blend(chest, hem, .012f);
    float hood = blend(capsule(p, {-.075f, .845f, -.055f}, {.075f, .845f, -.055f}, .062f, .062f), ellipsoid(p, {0, .80f, -.105f}, {.10f, .085f, .055f}), .06f); hood = blend(hood, capsule(m, {.075f, .845f, -.045f}, {.045f, .835f, .075f}, .050f, .034f), .05f);
    if (S.who == Figure::Abel || S.who == Figure::Mum) hood = blend(capsule(m, {0, .842f, -.066f}, {.070f, .842f, -.012f}, .034f, .034f), capsule(m, {.070f, .842f, -.012f}, {.034f, .808f, .090f}, .033f, .022f), .02f);   // only a collar
    float sleeve = std::min(blend(capsule(p, shL, elL, .058f, .050f), capsule(p, elL, haL, .049f, .045f), .035f), blend(capsule(p, shR, elR, .058f, .050f), capsule(p, elR, haR, .049f, .046f), .035f)); float pocket = ellipsoid(m, {0, .575f, .112f}, {.092f, .052f, .022f});
    if (sewn) *sewn = {chest, hood, sleeve};
    d[Hoodie] = blend(blend(chest, hood, .035f), sleeve, .035f); if (hoodie) d[Hoodie] = blend(d[Hoodie], pocket, .012f); d[Hoodie] += folds(p, .9f) * (S.who == Figure::Mila ? .0022f : .0032f); d[Hoodie] = carve(d[Hoodie], ellipsoid(p, {0, .90f, .035f}, {.062f, .075f, .062f}), .015f);
    if (!hoodie) for (vec3 b : S.buttons) d[Cord] = std::min(d[Cord], ellipsoid(p, b, {.0115f, .0115f, .0065f})); else d[Cord] = std::min(capsule(m, {.026f, .826f, .088f}, {.032f, .745f, .119f}, .0058f, .0058f), capsule(m, {.032f, .745f, .119f}, {.032f, .725f, .121f}, .0085f, .0080f));
    // one hand hangs down, the other is in the pocket
    vec3 h = p - vec3{.212f, .432f, .055f}; float hand = blend(ellipsoid(h, {}, {.030f, .040f, .036f}), capsule(h, {-.004f, -.022f, .006f}, {-.012f, -.058f, .014f}, .021f, .014f), .02f); hand = blend(hand, capsule(h, {-.012f, .010f, .026f}, {-.020f, -.026f, .045f}, .0125f, .0100f), .012f);
    if (!S.posed) {   // both hands open: palm, a pointing finger, the other fingers, a thumb. u: along the arm, w: towards the palm
        vec3 e = m - haL, dir{.6428f, -.7660f, 0}; vec3 q{dot(e, dir), dot(e, vec3{-.7660f, -.6428f, 0}), e.z}; hand = ellipsoid(q, {.036f, 0, 0}, {.044f, .0205f, .034f});
        for (float z : {.0185f, -.0010f, -.0195f}) { float l = z < -.01f ? .102f : .114f; hand = blend(hand, blend(capsule(q, {.055f, .001f, z}, {.088f, .003f, z * 1.12f}, .0128f, .0120f), capsule(q, {.088f, .003f, z * 1.12f}, {l, .010f, z * 1.12f}, .0120f, .0104f), .004f), .007f); }
        hand = blend(hand, blend(capsule(q, {.016f, .004f, .022f}, {.044f, .010f, .046f}, .0140f, .0128f), capsule(q, {.044f, .010f, .046f}, {.068f, .013f, .052f}, .0128f, .0108f), .004f), .010f);
    }
    float ears = ellipsoid(m, {.283f, 1.095f, -.012f}, {.026f, .046f, .036f}), skull = ellipsoid(p, head, {.288f, .272f, .278f}), neck = capsule(p, {0, .82f, 0}, {0, .92f, 0}, .056f, .056f); d[Skin] = blend(std::min(skull, blend(ears, skull, .015f)), neck, .03f); if (S.who == Figure::Abel) d[Skin] = blend(d[Skin], ellipsoid(p, {0, 1.048f, .286f}, {.027f, .024f, .030f}), .018f); d[Skin] = std::min(d[Skin], hand);
    // hair: a cap above the headband, then spikes
    vec3 q = p - head; float tilt = q.y - .095f - q.z * .07f, shell = skull - .013f; if (hoodie) { float cap = std::max(shell, -(tilt - .02f)), nape = std::max(std::max(shell, -(q.y + .115f + S.beard)), q.z + .055f - std::fabs(q.x) * .12f); d[Hair] = std::min(cap, nape); }
    else if (S.who == Figure::Abel) d[Hair] = std::max(std::max(skull - .016f, -(q.y + .11f)), std::max(q.z - .035f, q.y - .12f));
    else { float line = q.z > 0 ? .035f + .42f * q.z : .035f + .95f * q.z; d[Hair] = std::max(skull - .017f, (line - q.y) * .75f); if (S.who == Figure::Mum) d[Hair] = blend(d[Hair], ellipsoid(q, {0, .225f, -.215f}, {.105f, .092f, .100f}), .012f); }
    if (S.beard > 0) { float down = std::max(0.f, -.10f - q.y), rim = q.y + .055f + .55f * std::max(0.f, q.z - .02f) - .30f * std::max(0.f, .02f - q.z) + .010f * std::sin(std::atan2(q.x, q.z) * 23), full = std::max(std::max(skull + .004f - .020f * smoothstep(0, .055f, -rim) - std::min(down * .55f, .045f) - .006f * std::sin(std::atan2(q.x, q.z) * 31 + q.y * 20) * smoothstep(.02f, .09f, -rim), rim), -(q.z + .06f));   // thin at its upper edge, in locks below
         d[Hair] = blend(d[Hair], full * .85f, .01f); }
    if (d[Hair] < .3f) for (auto& s : S.spikes) d[Hair] = blend(d[Hair], capsule(p, s.a, s.b, s.r, .004f), .016f);
    if (S.beard > 0) {
        d[Hair] = carve(d[Hair], ellipsoid(p, {.003f, .990f, .27f}, {.066f, .030f, .12f}), .010f); float side = std::fabs(p.x); vec3 l{side - .034f, p.y - 1.0245f + side * side * 5.5f, p.z - .262f + side * side * 1.6f};   // the mouth stays free, the moustache hangs over it
        d[Hair] = blend(d[Hair], ellipsoid(l, {}, S.who == Figure::Abel ? vec3{.050f, .0165f, .028f} : vec3{.046f, .0095f, .022f}), .006f);
    }
    if (hoodie) {   // headband with a knot and two ends that hang down behind
        float strip = std::fabs(tilt) - .033f, wrap = skull - .021f; d[Band] = blend(std::max(wrap, strip), std::max(wrap + .010f, strip - .004f), .01f); vec3 k{.02f, 1.192f, -.300f}; d[Band] = std::min(d[Band], ellipsoid(p, k, {.030f, .026f, .020f}));
        auto tail = [&](vec3 a, vec3 b, vec3 c) { auto flat = [](vec3 p, vec3 a, vec3 b, float w) { vec3 u = b - a, q = p - a; float t = clamp(dot(q, u) / dot(u, u), 0, 1); vec3 e = q - u * t; e.y *= .30f; e.x *= .75f; return length(e) - w; }; return std::min(flat(p, a, b, .0075f), flat(p, b, c, .0070f)); }; d[Band] = std::min(d[Band], tail(k, {.085f, 1.150f, -.345f}, {.105f, 1.045f, -.352f})); d[Band] = std::min(d[Band], tail(k, {-.035f, 1.135f, -.345f}, {-.060f, 1.015f, -.350f}));
    } else if (S.who == Figure::Mila) d[Band] = ellipsoid(m, {.296f, 1.236f, -.030f}, {.026f, .034f, .034f});   // ties around her pigtails
    else if (S.who == Figure::Abel) { float crown = std::max(ellipsoid(q, {0, .128f, -.012f}, {.312f, .150f, .322f}), .092f + .10f * q.z - q.y); d[Band] = blend(crown, ellipsoid(rotate(q - vec3{0, .108f, .275f}, {1, 0, 0}, -.22f), {}, {.180f, .017f, .115f}), .022f); d[Band] = blend(d[Band], ellipsoid(q, {0, .280f, -.012f}, {.020f, .010f, .020f}), .006f); }   // a flat cap
    else { float r = std::sqrt(p.x * p.x + p.z * p.z * 1.1f), y = p.y - .868f + p.z * .22f; d[Band] = std::sqrt((r - .080f) * (r - .080f) + y * y) - .037f + folds(p, .6f) * .003f; vec3 e = p; e.z = (e.z - .128f) * 1.9f; d[Band] = blend(d[Band], capsule(e, {.045f, .84f, -.03f}, {.062f, .660f, .030f}, .030f, .036f) * .6f, .02f); }   // a scarf
}
float body(const Shape& S, vec3 p, int* part = nullptr) { float d[Parts]; distances(S, p, d); int b = 0; for (int i = 1; i < Parts; i++) if (d[i] < d[b]) b = i; if (part) *part = b; return d[b]; }

// A thread or hair runs along a line: `along` in metres, and around it as a direction (cosine, sine). `repeat`: how often the fabric's pattern fits around.
void wrap(HeroVertex& v, vec3 a, vec3 b, float before, float repeat) {
    vec3 ax = normalize(b - a), q = v.pos - a; float t = dot(q, ax); vec3 r = normalize(q - ax * t), e1 = normalize(vec3{0, 0, 1} - ax * ax.z), e2 = cross(ax, e1); v.axis = ax; v.wrap[0] = dot(r, e1); v.wrap[1] = dot(r, e2); v.wrap[2] = before + t; v.wrap[3] = repeat;
}
bool second(vec3 p, vec3 a, vec3 b, vec3 c) { return capsule(p, b, c, 0, 0) < capsule(p, a, b, 0, 0); }
void limb(HeroVertex& v, vec3 a, vec3 b, vec3 c, float repeat) { if (second(v.pos, a, b, c)) wrap(v, b, c, length(b - a), repeat); else wrap(v, a, b, 0, repeat); }

// Everything the shader wants to know about one corner. edge: metres to the nearest seam. rib: 1 on cuffs and hem; how far along a hair; 1 on a cord's metal tip
void describe(const Shape& S, HeroVertex& v) {
    const auto& [hipL, kneeL, footL, hipR, kneeR, footR, shL, elL, haL, shR, elR, haR] = S.j; const bool hoodie = S.who <= Figure::YouOld;
    float d[Parts]; Sewn s; vec3 p = v.pos, m{std::fabs(p.x), p.y, p.z}; distances(S, p, d, &s); int part = 0; for (int i = 1; i < Parts; i++) if (d[i] < d[part]) part = i; for (int i = 0; i < Parts; i++) v.parts[i] = clamp(d[i] - d[part], 0, .05f);
    v.edge = .05f; v.rib = 0; wrap(v, {0, 0, 0}, {0, 1, 0}, 0, 24); auto seam = [&](float e) { v.edge = std::min(v.edge, std::fabs(e)); };
    if (part == Hoodie) {
        float flat = std::sqrt(p.x * p.x + p.z * p.z);
        if (s.sleeve < std::min(s.chest, s.hood)) { bool left = p.x > 0; if (left) limb(v, shL, elL, haL, 9); else limb(v, shR, elR, haR, 9); float end = left ? length(elL - shL) + length(haL - elL) : length(elR - shR) + length(haR - elR); v.rib = smoothstep(end - .026f, end - .022f, v.wrap[2]); if (left) seam((v.wrap[2] - end + .024f)); }
        else { v.wrap[2] = p.y - .5f * flat; if (S.coat == 0) { v.rib = smoothstep(.528f, .524f, p.y); seam(p.y - .526f); } else seam(p.y - .500f + S.coat); if (!hoodie && p.z > 0 && s.hood > .004f) seam(p.x - .022f); if (hoodie && s.hood > .012f && p.z > .04f) seam(std::max(std::max(p.y - .624f, .533f - p.y), (m.x - .094f) * .86f + (p.y - .562f) * .51f)); }   // the front pocket
        seam((s.sleeve - std::min(s.chest, s.hood)) * .65f); if (s.sleeve > .02f) seam((s.hood - s.chest) * .65f);
    } else if (part == Pants) { if (p.x > 0) limb(v, hipL, kneeL, footL, 17); else limb(v, hipR, kneeR, footR, 17); if ((p.x > 0) == (v.wrap[1] * (v.axis.y < 0 ? -1 : 1) > 0)) seam(v.wrap[0] * .065f); }
    else if (part == Hair) {
        float best = 1e9f; size_t k = 0; for (size_t i = 0; i < S.spikes.size(); i++) { float e = capsule(p, S.spikes[i].a, S.spikes[i].b, S.spikes[i].r, .004f); if (e < best) { best = e; k = i; } }
        wrap(v, S.spikes[k].a, S.spikes[k].b, float(k) * .37f, 2); v.rib = clamp((v.wrap[2] - k * .37f) / length(S.spikes[k].b - S.spikes[k].a), 0, 1);
    } else if (part == Band) { float tilt = p.y - 1.215f - (p.z - .01f) * .07f; bool loose = p.z < -.305f || !hoodie; v.wrap[2] = tilt; v.wrap[3] = 56; v.rib = loose; if (!loose) seam(std::fabs(tilt) - .028f); }
    else if (part == Shoe || part == Sole) { vec3 f = inShoe(S, p); wrap(v, p, p + vec3{0, 1, 0}, f.y, 8); float a = std::atan2(f.x, f.z - .02f); v.wrap[0] = std::cos(a); v.wrap[1] = std::sin(a); v.rib = f.z; if (part == Shoe) seam(length(f - vec3{0, .035f, .110f}) - .058f); }
    else if (part == Cord && !hoodie) v.rib = 1; else if (part == Cord) { vec3 a{.026f, .826f, .088f}, b{.032f, .745f, .119f}, c{.032f, .725f, .121f}; if (p.x < 0) { a.x = -a.x; b.x = -b.x; c.x = -c.x; } wrap(v, a, b, 0, 1); v.rib = smoothstep(.747f, .744f, p.y); (void)c; }
    // openness: a few wide cones, felt out with the distances themselves. The ground counts too
    auto free = [&](vec3 q) { return std::min(body(S, q), q.y); }; vec3 n = v.normal, a = sideways(n), b = cross(n, a); float sum = 0, all = 0;
    for (int k = 0; k < 9; k++) { float an = k * 2.39996f, r = std::sqrt((k + .2f) / 9.f) * .92f; vec3 dir = normalize(n * std::sqrt(1 - r * r) + a * (std::cos(an) * r) + b * (std::sin(an) * r)); float see = 1; for (float h : {.010f, .026f, .058f, .12f, .22f}) see = std::min(see, clamp(free(p + n * .002f + dir * h) / (h * .55f), 0, 1)); sum += see; all += 1; }
    v.open = sum / all; if (!S.posed && part == Skin && m.x > .24f && p.y < .72f) v.open = mix(v.open, 1, .8f);   // hands move away from the legs they hang beside here: they must not carry that shade along
    // thickness: how far until we come out at the back?
    v.thick = .10f; for (float h = .006f; h < .10f; h += .006f) if (body(S, p - n * h) > 0) { v.thick = h; break; }
    // which bones move this corner, and how much
    float w[BoneCount] = {}; if (S.posed) w[0] = 1; else {
        const float left = smoothstep(-.02f, .02f, p.x); const int side = p.x > 0 ? 0 : ThumbR - ThumbL; vec3 dir{.6428f, -.7660f, 0}; const float arm = dot(m - shL, dir), lower = smoothstep(-.035f, .035f, arm - .175f);
        auto legs = [&](float share, float knee) { w[LegL] += share * left * (1 - knee); w[ShinL] += share * left * knee; w[LegR] += share * (1 - left) * (1 - knee); w[ShinR] += share * (1 - left) * knee; };
        if (part == Sole || part == Shoe) { float up = smoothstep(.085f, .125f, p.y); w[p.x > 0 ? FootL : FootR] = 1 - up; w[p.x > 0 ? ShinL : ShinR] = up; }
        else if (part == Pants) { float h = smoothstep(.545f, .455f, p.y); w[Hips] = 1 - h; legs(h, smoothstep(.045f, -.045f, p.y - .30f)); }
        else if (part == Skin && m.x > .24f && p.y < .72f) {   // a hand
            float u = arm - .340f, z = p.z, on = smoothstep(-.014f, .012f, u); w[ForeL + side] = 1 - on; float thumb = smoothstep(.024f, .036f, z) * smoothstep(.012f, .034f, u) * smoothstep(.084f, .076f, u), bend = smoothstep(.050f, .070f, u) * (1 - thumb), index = smoothstep(.006f, .012f, z); w[ThumbL + side] = on * thumb; w[IndexL + side] = on * bend * index; w[FingersL + side] = on * bend * (1 - index); w[HandL + side] = on * (1 - thumb - bend);
        } else if (part == Skin) { w[Head] = smoothstep(.835f, .885f, p.y); w[Chest] = 1 - w[Head]; }
        else if (part == Hair || (part == Band && S.who != Figure::Mum)) w[Head] = 1; else if (part == Band) w[Chest] = 1;
        else {
            float a = part == Cord ? 0 : smoothstep(.030f, -.020f, s.sleeve - std::min(s.chest, s.hood)) * smoothstep(-.035f, .045f, arm); const float cuff = part == Hoodie ? smoothstep(-.014f, .012f, arm - .340f) : 0; w[ArmL + side] = a * (1 - lower); w[ForeL + side] = a * lower * (1 - cuff); w[HandL + side] = a * lower * cuff;   // the end of the sleeve goes with the hand, or it tears when the hand turns
            float up = smoothstep(.54f, .67f, p.y), skirt = S.coat > 0 ? smoothstep(.52f, .36f, p.y) * .62f : 0; w[Chest] = (1 - a) * up; w[Hips] = (1 - a) * (1 - up) * (1 - skirt); legs((1 - a) * (1 - up) * skirt, 0);
        }
    }
    for (int k = 0; k < 4; k++) { int b2 = 0; for (int i = 1; i < BoneCount; i++) if (w[i] > w[b2]) b2 = i; v.bone[k] = uint8_t(b2); v.weight[k] = uint8_t(clamp(w[b2], 0, 1) * 255 + .5f); w[b2] = -1; }
}

Shape shapeOf(Figure who) {
    Shape s{who, who == Figure::Posed, who == Figure::Posed ? standing : ready, {}, 0, 0, {}}; Rng r(50 + int(who)); const vec3 c{0, 1.13f, 0}; auto on = [](float a, float e, float k) { return vec3{0, 1.13f, 0} + vec3{std::sin(a) * std::cos(e), std::sin(e), std::cos(a) * std::cos(e)} * k; };
    if (who <= Figure::YouOld) s.spikes = spikyHair(who == Figure::YouLater ? 1.35f : who == Figure::YouOld ? 1.22f : 1, who == Figure::YouLater ? .30f : who == Figure::YouOld ? .42f : 0);
    if (who == Figure::YouOld) for (int k = 0; k < 11; k++) { float a = PI + (k - 5) * .335f; vec3 d{std::sin(a), 0, std::cos(a)}, b = c + d * .262f + vec3{0, .03f + r(-.02f, .02f), 0}; s.spikes.push_back({b, b + d * r(.03f, .07f) + vec3{0, -r(.24f, .33f), 0}, r(.062f, .074f)}); }   // ten years without a hairdresser
    if (who == Figure::YouOld || who == Figure::Abel) { bool old = who == Figure::Abel; s.beard = old ? .055f : .085f; for (int k = 0; k < 13; k++) { float a = (k - 6) * .17f, e = -.72f + .30f * std::fabs(a); vec3 b = on(a, e, .262f); s.spikes.push_back({b, b + vec3{std::sin(a) * .035f, -s.beard * r(.85f, 1.35f) * (1.1f - .45f * std::fabs(a)), std::cos(a) * .025f}, .046f}); } }
    if (who == Figure::Mila) {
        s.coat = .085f; for (int k = 0; k < 6; k++) { float a = (k - 2.5f) * .235f, e = .82f + r(-.04f, .04f); s.spikes.push_back({on(a * .8f, e, .262f), on(a * 1.25f + .06f, .40f + r(-.04f, .06f), .292f), .050f}); }   // her fringe
        for (float d : {-1.f, 1.f}) for (int k = 0; k < 7; k++) { float t = k * 2 * PI / 7; vec3 a{d * .312f, 1.236f, -.030f}; s.spikes.push_back({a + vec3{0, std::sin(t), std::cos(t)} * .022f, a + vec3{d * r(.075f, .115f), -.155f + .035f * std::sin(t) + r(-.03f, .02f), .060f * std::cos(t)}, .048f}); }
        for (int k = 0; k < 6; k++) { float a = PI + (k - 2.5f) * .34f; s.spikes.push_back({on(a, -.30f, .262f), on(a, -.62f, .285f), .050f}); }
    }
    if (who == Figure::Abel) for (int k = 0; k < 10; k++) { float a = PI + (k - 4.5f) * .36f; s.spikes.push_back({on(a, .02f, .268f), on(a, -.34f, .322f) + vec3{0, r(-.01f, .02f), 0}, .042f}); }
    if (who == Figure::Mum) {
        s.coat = .150f;
        for (int k = 0; k < 7; k++) { float t = k / 6.f, a = mix(-1.15f, .55f, t); s.spikes.push_back({on(.42f, 1.05f, .275f), on(a, mix(.18f, .50f, t), .294f), .050f}); }
        for (int k = 0; k < 4; k++) s.spikes.push_back({on(.50f, 1.05f, .275f), on(.95f + k * .22f, .42f - k * .10f, .294f), .050f});
        for (float d : {-1.f, 1.f}) s.spikes.push_back({on(d * 1.35f, .20f, .284f), on(d * 1.12f, -.34f, .306f), .026f}); for (int k = 0; k < 9; k++) { float t = k * 2 * PI / 9; vec3 b = c + vec3{0, .215f, -.205f}; s.spikes.push_back({b + vec3{std::cos(t) * .085f, std::sin(t) * .075f, 0}, b + vec3{std::cos(t + 1.2f) * .075f, std::sin(t + 1.2f) * .07f, -.085f}, .034f}); }
    }
    if (who > Figure::YouOld) for (float y : {.755f, .675f, .595f, .515f}) { if (y < .53f && who != Figure::Mum) continue; float z = .30f; float d[Parts]; for (int k = 0; k < 40; k++) { distances(s, {0, y, z}, d); if (d[Hoodie] < .0004f) break; z -= d[Hoodie] * .8f; } s.buttons.push_back({0, y, z + .001f}); }
    return s;
}
}  // namespace

HeroMesh makeFigure(Figure who) {
    const Shape S = shapeOf(who); constexpr float cell = .0046f; const float wide = S.posed ? .42f : .54f; const vec3 lo{-wide, -.02f, S.posed ? -.44f : -.47f}, hi{wide, S.posed ? 1.68f : 1.74f, S.posed ? .40f : .44f}; const int nx = int((hi.x - lo.x) / cell) + 1, ny = int((hi.y - lo.y) / cell) + 1, nz = int((hi.z - lo.z) / cell) + 1; auto at = [&](int x, int y, int z) { return vec3{lo.x + x * cell, lo.y + y * cell, lo.z + z * cell}; };
    std::vector<float> f(size_t(nx) * ny * nz); auto id = [&](int x, int y, int z) { return (size_t(y) * nz + z) * nx + x; };
    parallelFor(ny, [&](int y) { for (int z = 0; z < nz; z++) for (int x = 0; x < nx;) { float d = body(S, at(x, y, z)); f[id(x, y, z)] = d; int skip = std::max(0, int((std::fabs(d) - cell * 3) / (cell * 1.6f))); for (int k = 1; k <= skip && x + k < nx; k++) f[id(x + k, y, z)] = d; x += skip + 1; } });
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
            for (int k = 0; k < 3; k++) { vec3 n{body(S, p + vec3{e, 0, 0}) - body(S, p - vec3{e, 0, 0}), body(S, p + vec3{0, e, 0}) - body(S, p - vec3{0, e, 0}), body(S, p + vec3{0, 0, e}) - body(S, p - vec3{0, 0, e})}; v.normal = normalize(n); if (k < 2) p = p - v.normal * clamp(body(S, p), -cell, cell); }   // onto the skin exactly
            v.pos = p; describe(S, v);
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

const char* figureStamp() { return SHAPES_HASH; }
