#include "textures.h"
#include "parallel.h"

namespace {
struct Texel { float tint = .5f, height = 0, stone = 1, rough = .8f; };  // height in metres

GLuint upload(int n, const std::vector<uint8_t>& px) {
    GLuint t; glGenTextures(1, &t); glBindTexture(GL_TEXTURE_2D, t); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, n, n, 0, GL_RGBA, GL_UNSIGNED_BYTE, px.data()); glGenerateMipmap(GL_TEXTURE_2D);
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR);
    float most = 1; glGetFloatv(0x84FF, &most); if (!glGetError()) glTexParameterf(GL_TEXTURE_2D, 0x84FE, std::min(most, 8.f));  // sharper at shallow angles, where the driver can
    return t;
}
uint8_t byte(float x) { return uint8_t(clamp(x, 0, 1) * 255.f + .5f); }

// Evaluates `at(u, v)` for every texel, then derives the normal map from the heights.
template <class F> Surface bake(int n, float size, float heightRange, F at, float reach = .018f, float deep = 16) {
    std::vector<Texel> t(size_t(n) * n); parallelFor(n, [&](int y) { for (int x = 0; x < n; x++) t[size_t(y) * n + x] = at((x + .5f) / n, (y + .5f) / n); });
    std::vector<uint8_t> a(size_t(n) * n * 4), b(size_t(n) * n * 4); float d = size / n; auto h = [&](int x, int y) { return t[size_t((y + n) % n) * n + (x + n) % n].height; };
    parallelFor(n, [&](int y) {
        for (int x = 0; x < n; x++) {
            const Texel& q = t[size_t(y) * n + x]; size_t i = (size_t(y) * n + x) * 4; vec3 nn = normalize({(h(x - 1, y) - h(x + 1, y)) / (2 * d), (h(x, y - 1) - h(x, y + 1)) / (2 * d), 1});
            float open = 0; for (int k = 0; k < 8; k++) { float an = k * PI / 4; int r = int(reach / d) + 1; open += std::max(0.f, h(x + int(std::cos(an) * r), y + int(std::sin(an) * r)) - q.height); }
            a[i] = byte(q.tint); a[i + 1] = byte(q.height / heightRange); a[i + 2] = byte(q.stone); a[i + 3] = byte(q.rough);
            b[i] = byte(nn.x * .5f + .5f); b[i + 1] = byte(nn.y * .5f + .5f); b[i + 2] = byte(1 - open * deep); b[i + 3] = 255;
        }
    });
    Surface s; s.map = upload(n, a); s.normal = upload(n, b); s.size = size; return s;
}
// thin wandering lines: 1 on the line, 0 away from it
float crackLine(float x, float y, float width, int seed, int wrap) { float n = fbm(x, y, 4, seed, wrap); return 1 - smoothstep(0, width, std::fabs(n - .5f)); }

// Flagstones: each stone is the area nearest to one scattered point.
Texel paving(float u, float v) {
    constexpr int N = 12; constexpr float S = 5.12f; float wx = (fbm(u * 24, v * 24, 3, 5, 24) - .5f) * .14f, wy = (fbm(u * 24, v * 24, 3, 9, 24) - .5f) * .14f, x = u * N + wx, y = v * N + wy; int cx = int(std::floor(x)), cy = int(std::floor(y));
    auto point = [&](int i, int j) { int a = ((i % N) + N) % N, b = ((j % N) + N) % N; return vec2{i + .5f + (hash(a, b, 1) - .5f) * .82f, j + .5f + (hash(a, b, 2) - .5f) * .82f}; };
    float best = 1e9f; int bi = 0, bj = 0; vec2 p{x, y}, c{};
    for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) { vec2 q = point(cx + i, cy + j); float d = dot(q - p, q - p); if (d < best) { best = d; bi = cx + i; bj = cy + j; c = q; } }
    float edge = 1e9f, soft = 0; for (int j = -2; j <= 2; j++) for (int i = -2; i <= 2; i++) if (i || j) { vec2 q = point(bi + i, bj + j), d = q - c; float e = dot((c + q) * .5f - p, d * (1 / length(d))); edge = std::min(edge, e); soft += std::exp(-e * 22); }
    edge = mix(edge, -std::log(soft) / 22, .8f) * S / N; int a = ((bi % N) + N) % N, b = ((bj % N) + N) % N;  // metres to the nearest edge, with rounded corners
    float r1 = hash(a, b, 3), r2 = hash(a, b, 4), r3 = hash(a, b, 5), grain = fbm(u * 256, v * 256, 3, 21, 256), lump = fbm(u * 48, v * 48, 4, 33, 48), chip = fbm(u * 96, v * 96, 3, 41, 96);
    float stone = smoothstep(.008f, .022f, edge + (chip - .5f) * .022f), dome = 1 - std::pow(1 - clamp(edge / .075f, 0, 1), 2.6f); vec2 q = (p - c) * (S / N);
    // a crack starts at one side of the stone, runs jagged across it, sends off a branch and dies out
    auto split = [&](float angle, float shift, float from, float to, float wide) { vec2 d{std::cos(angle), std::sin(angle)}; float l = dot(q, d), w = d.x * q.y - d.y * q.x - shift, jag = (fbm(l * 11 + r1 * 40, r2 * 30, 4, 60) - .5f) * .11f + (noise(l * 70 + r2 * 50, r1 * 9, 61) - .5f) * .010f; wide *= (l > from ? 1.f : 0.f) * smoothstep(to, to - .16f, l) * (.7f + .6f * noise(l * 40, r3 * 20, 62)); return wide > 1e-5f ? 1 - smoothstep(wide * .45f, wide, std::fabs(w - jag)) : 0.f; };
    float turn = r1 * 6.283f, crack = r3 > .52f ? std::max(split(turn, (r2 - .5f) * .10f, -.6f, .04f + r2 * .2f, .0066f), r2 > .45f ? split(turn + 1.0f + r2, 0, .0f, .16f, .0046f) : 0.f) * smoothstep(.0f, .02f, edge) : 0, pit = smoothstep(.63f, .72f, fbm(u * 160, v * 160, 3, 77, 160)) * smoothstep(.45f, .65f, lump);
    Texel t; t.height = stone * (.014f + .022f * dome + (r1 - .5f) * .012f + q.x * (r2 - .5f) * .07f + q.y * (r3 - .5f) * .07f + (lump - .5f) * .016f + (grain - .5f) * .0028f) - .013f * crack * stone - .0035f * pit * stone + (1 - stone) * (grain - .5f) * .010f;
    t.tint = .5f + (r1 - .5f) * .75f + (lump - .5f) * .5f + (grain - .5f) * .25f - crack * .5f - pit * .22f; t.stone = stone * (1 - .6f * crack);
    float worn = dome * smoothstep(.32f, .62f, lump + (r2 - .5f) * .4f); t.rough = mix(.96f, mix(.66f, .24f, worn) + (grain - .5f) * .22f, t.stone); return t;
}
// Cut blocks in courses, for the bridge.
Texel masonry(float u, float v) {
    constexpr int rows = 10; constexpr float S = 2.4f; float w = (fbm(u * 20, v * 20, 3, 13, 20) - .5f) * .012f, y = v * rows + w * 14; int r = int(std::floor(y)); int rr = ((r % rows) + rows) % rows; float x = fract(u + w * .8f + hash(rr, 0, 7)), cuts[8] = {}; int n = 5 + int(hash(rr, 1, 7) * 2.99f); float sum = 0;
    for (int i = 0; i < n; i++) sum += (cuts[i] = .7f + hash(rr, i, 8) * .9f);
    float a = 0; int k = 0; for (; k < n - 1; k++) { if (x < a + cuts[k] / sum) break; a += cuts[k] / sum; }
    float b = a + cuts[k] / sum, ex = std::min(x - a, b - x) * S, ey = std::min(y - r, r + 1 - y) * S / rows, soft = -std::log(std::exp(-ex * 90) + std::exp(-ey * 90)) / 90;
    float r1 = hash(rr, k, 3), r2 = hash(rr, k, 4), grain = fbm(u * 256, v * 256, 3, 22, 256), lump = fbm(u * 32, v * 32, 5, 34, 32), stone = smoothstep(.006f, .016f, soft + (lump - .5f) * .012f), dome = 1 - std::pow(1 - clamp(soft / .035f, 0, 1), 2.f), crack = r2 > .7f ? crackLine(u * 9, v * 9, .010f, 61, 9) : 0;
    Texel t; t.height = stone * (.006f + .014f * dome + (r1 - .5f) * .010f + (lump - .5f) * .020f + (grain - .5f) * .004f) - .010f * crack * stone + (1 - stone) * (grain - .5f) * .004f; t.tint = .5f + (r1 - .5f) * .7f + (lump - .5f) * .7f + (grain - .5f) * .25f - crack * .4f; t.stone = stone * (1 - .7f * crack);
    t.rough = mix(.97f, mix(.82f, .50f, dome * smoothstep(.45f, .75f, lump)) + (grain - .5f) * .2f, t.stone); return t;
}
Texel rock(float u, float v) {
    float a = fbm(u * 6, v * 6, 7, 71, 6), b = fbm(u * 14, v * 14, 6, 72, 14), g = fbm(u * 128, v * 128, 3, 73, 128), crack = crackLine(u * 5, v * 5, .014f, 74, 5) * smoothstep(.4f, .6f, a), facet = std::fabs(b - .5f) * 2;
    Texel t; t.height = a * .05f + facet * .022f + (g - .5f) * .004f - crack * .014f; t.tint = .5f + (a - .5f) * 1.5f + (g - .5f) * .35f - crack * .45f; t.stone = 1 - crack; t.rough = clamp(mix(.86f, .46f, smoothstep(.4f, .72f, b)) + (g - .5f) * .25f + crack * .3f, .2f, 1); return t;
}
Texel bark(float u, float v) {
    float warp = (fbm(u * 6, v * 6, 4, 81, 6) - .5f) * .16f, r = fbm((u + warp) * 14, v * 3, 5, 82, 14, 3), ridge = 1 - std::fabs(noise((u + warp) * 16, v * 3.f, 83, 16, 3) - .5f) * 2, g = fbm(u * 64, v * 64, 4, 84, 64);
    Texel t; t.height = ridge * .018f + r * .014f + (g - .5f) * .005f; t.tint = clamp(ridge * .6f + r * .5f + (g - .5f) * .5f, 0, 1); t.stone = smoothstep(.2f, .6f, ridge); t.rough = .95f - .2f * t.stone; return t;
}
// Knitted fabric: columns of little V-shaped loops. 8 columns and 10 rows on 3.4 cm
Texel knit(float u, float v) {
    float fuzz = fbm(u * 64, v * 64, 4, 91, 64), x = u * 8 + (fuzz - .5f) * .10f, y = v * 10 + (fuzz - .5f) * .12f, side = std::fabs(fract(x) - .5f) * 2, along = y + side * .85f, k = fract(along) * 2 - 1; int col = int(std::floor(x)) & 7, row = ((int(std::floor(along)) % 10) + 10) % 10;
    float yarn = std::sqrt(std::max(0.f, 1 - k * k)), leg = std::sqrt(std::max(0.f, 1 - std::pow(std::fabs(side - .52f) * 2.05f, 2.f))), twist = std::sin((along * 3 + side * 5) * 6.283f) * .5f + .5f, r = hash(col, row, 92);
    Texel t; t.height = (yarn * leg * (1 + (r - .5f) * .25f) + twist * .10f * leg + (fuzz - .5f) * .25f) * .00085f; t.tint = clamp(.30f + yarn * leg * .45f + (fuzz - .5f) * .8f + (r - .5f) * .25f, 0, 1); t.stone = yarn * leg; t.rough = .92f - .14f * yarn * leg; return t;
}
// Woven twill: fine slanting ribs. 2.4 cm
Texel twill(float u, float v) {
    float fuzz = fbm(u * 64, v * 64, 4, 95, 64), line = fract(u * 12 + v * 12 + (fuzz - .5f) * .25f), rib = std::sin(line * PI), cross = std::sin(fract(v * 36 - u * 12) * PI); int id = int(std::floor(u * 12 + v * 12)) % 12;
    Texel t; t.height = (rib * .7f + rib * cross * .3f + (fuzz - .5f) * .3f) * .00042f; t.tint = clamp(.35f + rib * .30f + (fuzz - .5f) * .9f + (hash(id, 3, 96) - .5f) * .15f, 0, 1); t.stone = rib; t.rough = .90f - .12f * rib; return t;
}
// Skin: pores, and a net of the finest lines between them. 6 cm
Texel skin(float u, float v) {
    constexpr int N = 30; float x = u * N, y = v * N, a = 9, b = 9; int cx = int(std::floor(x)), cy = int(std::floor(y)); float r = 0;
    for (int j = -1; j <= 1; j++) for (int i = -1; i <= 1; i++) { int p = ((cx + i) % N + N) % N, q = ((cy + j) % N + N) % N; float dx = cx + i + hash(p, q, 1) - x, dy = cy + j + hash(p, q, 2) - y, d = std::sqrt(dx * dx + dy * dy); if (d < a) { b = a; a = d; r = hash(p, q, 3); } else b = std::min(b, d); }
    float pore = smoothstep(.30f * (.5f + r), 0, a), line = 1 - smoothstep(0, .14f, b - a), soft = fbm(u * 12, v * 12, 4, 97, 12);
    Texel t; t.height = (-pore * .55f - line * .28f + (soft - .5f) * .9f) * .00030f; t.tint = clamp(.5f + (soft - .5f) * 1.2f - pore * .30f - line * .08f, 0, 1); t.stone = 1 - pore; t.rough = clamp(.5f + (soft - .5f) * .7f + pore * .25f + line * .1f, 0, 1); return t;
}
// Hair: many fine strands side by side, in locks. Across: u, along: v
Texel strands(float u, float v) {
    float sway = (fbm(u * 4, v * 2, 3, 98, 4, 2) - .5f) * .05f, w = u + sway, fine = fbm(w * 128, v * 2, 3, 99, 128, 2), lock = fbm(w * 18, v * 2, 3, 94, 18, 2), ridge = 1 - std::fabs(noise(w * 64, v * 2, 93, 64, 2) - .5f) * 2;
    Texel t; t.height = (ridge * .5f + (fine - .5f) * .7f + (lock - .5f) * 1.9f) * .0011f; t.tint = clamp(.5f + (fine - .5f) * 1.1f + (lock - .5f) * .9f, 0, 1); t.stone = smoothstep(.36f, .52f, lock); t.rough = .42f + (fine - .5f) * .35f; return t;
}
}  // namespace

bool inPavingGap(float across, float along) { auto wrap = [](float x) { return x - std::floor(x); }; return paving(wrap(across / 5.12f), wrap(along / 5.12f)).stone < .5f; }

Textures makeTextures() {
    Textures t; t.paving = bake(2048, 5.12f, .06f, paving); t.masonry = bake(1024, 2.4f, .04f, masonry); t.rock = bake(1024, 2.f, .08f, rock); t.bark = bake(512, 1.f, .04f, bark);
    t.knit = bake(512, .0336f, .0010f, knit, .0011f, 260); t.twill = bake(512, .024f, .0006f, twill, .0006f, 400); t.skin = bake(512, .06f, .0006f, skin, .0009f, 700); t.strands = bake(512, .10f, .0024f, strands, .0016f, 90);
    constexpr int n = 512; std::vector<uint8_t> px(n * n * 4);  // four independent clouds, each with detail from large to tiny
    parallelFor(n, [&](int y) { for (int x = 0; x < n; x++) for (int c = 0; c < 4; c++) px[(size_t(y) * n + x) * 4 + c] = byte((fbm(x * 8.f / n, y * 8.f / n, 6, 100 + c * 31, 8) - .5f) * 1.7f + .5f); });
    t.noise = upload(n, px); return t;
}
