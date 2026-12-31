#include "develop.h"
#include <algorithm>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#if (defined(__AVX2__) && defined(__FMA__) && defined(__F16C__)) || (defined(_MSC_VER) && defined(__AVX2__))
#include <immintrin.h>
bool Develop::works() { return true; }

namespace {
constexpr float ONE = 32767, INV = 1 / ONE;
struct Mat { double m[4][4]; };
Mat wide(const mat4& a) { Mat r; for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) r.m[i][j] = a.at(i, j); return r; }
Mat times(const Mat& a, const Mat& b) { Mat r; for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) { double s = 0; for (int k = 0; k < 4; k++) s += a.m[i][k] * b.m[k][j]; r.m[i][j] = s; } return r; }
Mat invert(Mat a) {
    Mat r{}; for (int i = 0; i < 4; i++) r.m[i][i] = 1;
    for (int c = 0; c < 4; c++) { int p = c; for (int i = c + 1; i < 4; i++) if (std::fabs(a.m[i][c]) > std::fabs(a.m[p][c])) p = i; for (int j = 0; j < 4; j++) { std::swap(a.m[c][j], a.m[p][j]); std::swap(r.m[c][j], r.m[p][j]); }
        double d = 1 / a.m[c][c]; for (int j = 0; j < 4; j++) { a.m[c][j] *= d; r.m[c][j] *= d; } for (int i = 0; i < 4; i++) if (i != c) { double f = a.m[i][c]; for (int j = 0; j < 4; j++) { a.m[i][j] -= f * a.m[c][j]; r.m[i][j] -= f * r.m[c][j]; } } }
    return r;
}
inline int fold(int i, int n) { return i < 0 ? 0 : i >= n ? n - 1 : i; }
// one row of a drawing: light -> brightness and two colour differences, squeezed so that very bright spots do not drown their surroundings
void squash(const uint16_t* from, float* to, int n) {
    const __m128 kr = _mm_setr_ps(.25f, .5f, -.25f, 0), kg = _mm_setr_ps(.5f, 0, .5f, 0), kb = _mm_setr_ps(.25f, -.5f, -.25f, 0), one = _mm_set1_ps(1), zero = _mm_setzero_ps();
    for (int i = 0; i < n; i++) {
        __m128 c = _mm_max_ps(_mm_cvtph_ps(_mm_loadl_epi64(reinterpret_cast<const __m128i*>(from + i * 4))), zero), r = _mm_permute_ps(c, 0x00), g = _mm_permute_ps(c, 0x55), b = _mm_permute_ps(c, 0xAA), top = _mm_max_ps(r, _mm_max_ps(g, b));
        __m128 y = _mm_div_ps(_mm_fmadd_ps(r, kr, _mm_fmadd_ps(g, kg, _mm_mul_ps(b, kb))), _mm_add_ps(top, one)); _mm_storeu_ps(to + i * 4, _mm_blend_ps(y, _mm_min_ps(c, one), 8));
    }
    for (int k = 1; k <= 2; k++) { std::memcpy(to - 4 * k, to, 16); std::memcpy(to + 4 * (n - 1 + k), to + 4 * (n - 1), 16); }
}
inline void cubic(float f, float* w) { w[0] = f * (-.5f + f * (1 - .5f * f)); w[1] = 1 + f * f * (-2.5f + 1.5f * f); w[2] = f * (.5f + f * (2 - 1.5f * f)); w[3] = f * f * (-.5f + .5f * f); }
struct Spot { int dx, dy; float wx[4], wy[4]; bool plain; };   // where a point comes from: whole pixels, and the weights of the 4 x 4 pixels around it
inline Spot spot(float x, float y) { Spot s; float fx = std::floor(x), fy = std::floor(y); s.dx = int(fx); s.dy = int(fy); fx = x - fx; fy = y - fy; s.plain = fx < .004f && fy < .004f; cubic(fx, s.wx); cubic(fy, s.wy); return s; }
inline __m128 load(const int16_t* p) { return _mm_cvtepi32_ps(_mm_cvtepi16_epi32(_mm_loadl_epi64(reinterpret_cast<const __m128i*>(p)))); }
inline void store(int16_t* p, __m128 v) { __m128i i = _mm_cvtps_epi32(v); _mm_storel_epi64(reinterpret_cast<__m128i*>(p), _mm_packs_epi32(i, i)); }
struct Sheet { const int16_t* p; int W, H;
    bool inside(int x, int y) const { return x >= 0 && y >= 0 && x < W && y < H; }
    __m128 at(int x, int y, const Spot& s) const {   // sharp look-up
        if (s.plain) return load(p + (size_t(fold(y, H)) * W + fold(x, W)) * 4);
        const int16_t* q; int row; int16_t edge[64];
        if (x >= 1 && y >= 1 && x + 2 < W && y + 2 < H) { q = p + (size_t(y - 1) * W + (x - 1)) * 4; row = W * 4; } else { for (int j = 0; j < 4; j++) for (int i = 0; i < 4; i++) std::memcpy(edge + (j * 4 + i) * 4, p + (size_t(fold(y - 1 + j, H)) * W + fold(x - 1 + i, W)) * 4, 8); q = edge; row = 16; }
        __m256 a = _mm256_setzero_ps(), b = a; for (int j = 0; j < 4; j++, q += row) { __m256 k = _mm256_broadcast_ss(s.wy + j); a = _mm256_fmadd_ps(_mm256_cvtepi32_ps(_mm256_cvtepi16_epi32(_mm_loadu_si128(reinterpret_cast<const __m128i*>(q)))), k, a); b = _mm256_fmadd_ps(_mm256_cvtepi32_ps(_mm256_cvtepi16_epi32(_mm_loadu_si128(reinterpret_cast<const __m128i*>(q + 8)))), k, b); }
        a = _mm256_fmadd_ps(a, _mm256_setr_m128(_mm_broadcast_ss(s.wx), _mm_broadcast_ss(s.wx + 1)), _mm256_mul_ps(b, _mm256_setr_m128(_mm_broadcast_ss(s.wx + 2), _mm_broadcast_ss(s.wx + 3)))); return _mm_add_ps(_mm256_castps256_ps128(a), _mm256_extractf128_ps(a, 1));
    }
    __m128 soft(float x, float y) const {   // plain look-up between four pixels; x, y: pixel centres at whole numbers
        x = std::min(std::max(x, 0.f), W - 1.001f); y = std::min(std::max(y, 0.f), H - 1.001f); int ix = int(x), iy = int(y); const int16_t *a = p + (size_t(iy) * W + ix) * 4, *b = a + W * 4;
        __m256 t = _mm256_cvtepi32_ps(_mm256_cvtepi16_epi32(_mm_loadu_si128(reinterpret_cast<const __m128i*>(a)))), u = _mm256_cvtepi32_ps(_mm256_cvtepi16_epi32(_mm_loadu_si128(reinterpret_cast<const __m128i*>(b)))); t = _mm256_fmadd_ps(_mm256_sub_ps(u, t), _mm256_set1_ps(y - iy), t); __m128 l = _mm256_castps256_ps128(t), r = _mm256_extractf128_ps(t, 1); return _mm_fmadd_ps(_mm_sub_ps(r, l), _mm_set1_ps(x - ix), l);
    }
};
// eight numbers at once
struct F { __m256 v; F() {} F(__m256 q) : v(q) {} F(float q) : v(_mm256_set1_ps(q)) {} static F at(const float* p) { return _mm256_loadu_ps(p); } void to(float* p) const { _mm256_storeu_ps(p, v); } };
inline F operator+(F a, F b) { return _mm256_add_ps(a.v, b.v); } inline F operator-(F a, F b) { return _mm256_sub_ps(a.v, b.v); } inline F operator*(F a, F b) { return _mm256_mul_ps(a.v, b.v); } inline F operator/(F a, F b) { return _mm256_div_ps(a.v, b.v); }
inline F least(F a, F b) { return _mm256_min_ps(a.v, b.v); } inline F most(F a, F b) { return _mm256_max_ps(a.v, b.v); } inline F size(F a) { return _mm256_andnot_ps(_mm256_set1_ps(-0.f), a.v); } inline F share(F a) { return least(most(a, 0.f), 1.f); }
inline F power(F x, float p) {   // quick, and good to four digits
    __m256i i = _mm256_castps_si256(most(x, 1e-7f).v); F e = _mm256_cvtepi32_ps(_mm256_sub_epi32(_mm256_srli_epi32(i, 23), _mm256_set1_epi32(127))), m = F(_mm256_castsi256_ps(_mm256_or_si256(_mm256_and_si256(i, _mm256_set1_epi32(0x7fffff)), _mm256_set1_epi32(0x3f800000)))) - 1.f;
    F y = (e + m * (F(1.4425449f) + m * (F(-.7181452f) + m * (F(.4575485f) + m * (F(-.2779042f) + m * (F(.1217970f) + m * F(-.0258413f))))))) * F(p), whole = _mm256_floor_ps(y.v), f = y - whole; F two = _mm256_castsi256_ps(_mm256_slli_epi32(_mm256_add_epi32(_mm256_cvtps_epi32(whole.v), _mm256_set1_epi32(127)), 23)); return two * (F(1) + f * (F(.6931472f) + f * (F(.2402265f) + f * (F(.0555041f) + f * (F(.0096181f) + f * F(.0015042f))))));
}
// eight points of a picture as separate lists, 0 to 1
inline void part(const int16_t* p, F& a, F& b, F& c, F& d) {
    __m256i x = _mm256_loadu_si256(reinterpret_cast<const __m256i*>(p)), y = _mm256_loadu_si256(reinterpret_cast<const __m256i*>(p + 16)); const __m256i pick = _mm256_setr_epi8(0, 1, 8, 9, 2, 3, 10, 11, 4, 5, 12, 13, 6, 7, 14, 15, 0, 1, 8, 9, 2, 3, 10, 11, 4, 5, 12, 13, 6, 7, 14, 15); x = _mm256_permutevar8x32_epi32(_mm256_shuffle_epi8(x, pick), _mm256_setr_epi32(0, 4, 1, 5, 2, 6, 3, 7)); y = _mm256_permutevar8x32_epi32(_mm256_shuffle_epi8(y, pick), _mm256_setr_epi32(0, 4, 1, 5, 2, 6, 3, 7));
    const __m256 k = _mm256_set1_ps(INV); __m256i ab = _mm256_unpacklo_epi64(x, y), cd = _mm256_unpackhi_epi64(x, y);
    a = _mm256_mul_ps(_mm256_cvtepi32_ps(_mm256_cvtepi16_epi32(_mm256_castsi256_si128(ab))), k); b = _mm256_mul_ps(_mm256_cvtepi32_ps(_mm256_cvtepi16_epi32(_mm256_castsi256_si128(cd))), k); c = _mm256_mul_ps(_mm256_cvtepi32_ps(_mm256_cvtepi16_epi32(_mm256_extracti128_si256(ab, 1))), k); d = _mm256_mul_ps(_mm256_cvtepi32_ps(_mm256_cvtepi16_epi32(_mm256_extracti128_si256(cd, 1))), k);
}
}  // namespace

Develop::Develop(int ow, int oh, int iw, int ih) : W(ow), H(oh), w(iw), h(ih) {
    const size_t in = size_t(w) * h, out = size_t(W) * H; color.resize(in * 4); move.resize(in * 4); depth.resize(in); for (auto& p : pic) { p.px.resize(out * 4); p.own.size(in); p.seen.size(in); p.raw.resize(in); p.rim.resize(in); p.goX.resize(in); p.goY.resize(in); } mid.resize(out * 4); work.resize(out * 4); seenMid.size(in); tmp.resize(in * 2); lendX.resize(in); lendY.resize(in); spoilt.resize(in); shareA.resize(in); shareB.resize(in); for (int k = 0; k < 2; k++) { splatZ[k].resize(in); splatI[k].resize(in); nearI[k].resize(in); }
    yuv.resize(out * 3 / 2); for (int i = 0; i < 6; i++) { gw[i] = std::max(2, 960 >> i); gh[i] = std::max(2, 540 >> i); for (auto& c : glow[i]) c.resize(size_t(gw[i]) * gh[i]); } for (auto& c : full) c.resize(1920 * 1080); noise.resize(512 * 512); Rng r(77); for (float& x : noise) x = r() - .5f;
}
// For every point: which of the 3 x 3 points around it is nearest to the camera?
void Develop::nearest(const float* z, int32_t* index) {
    std::vector<float> rz[3]; std::vector<int32_t> ri[3]; for (int k = 0; k < 3; k++) { rz[k].resize(size_t(w)); ri[k].resize(size_t(w)); }
    auto row = [&](int y) { const float* q = z + size_t(y) * w; float* a = rz[y % 3].data(); int32_t* b = ri[y % 3].data(); const int base = y * w; for (int x = 1; x < w - 1; x++) { float l = q[x - 1], m = q[x], r = q[x + 1]; int32_t i = base + x; bool s = l < m; m = s ? l : m; i = s ? base + x - 1 : i; s = r < m; a[x] = s ? r : m; b[x] = s ? base + x + 1 : i; } a[0] = q[0]; b[0] = base; a[w - 1] = q[w - 1]; b[w - 1] = base + w - 1; };
    row(0); row(1);
    for (int y = 0; y < h; y++) { if (y + 1 < h && y > 0) row(y + 1); const int u = std::max(y - 1, 0) % 3, m = y % 3, d = std::min(y + 1, h - 1) % 3; const float *za = rz[u].data(), *zb = rz[m].data(), *zc = rz[d].data(); const int32_t *ia = ri[u].data(), *ib = ri[m].data(), *ic = ri[d].data(); int32_t* o = index + size_t(y) * w;
        for (int x = 0; x < w; x++) { float t = zb[x]; int32_t i = ib[x]; bool s = za[x] < t; t = s ? za[x] : t; i = s ? ia[x] : i; o[x] = zc[x] < t ? ic[x] : i; } }
}

constexpr uint16_t Still = 0x5640;   // 100: nothing moves here but the camera
void Develop::grow(const mat4& cam, const mat4& past, vec2 jit, bool restart, float nearest_, float farthest) {
    now ^= 1; Picture &p = pic[now], &old = pic[now ^ 1]; p.camera = cam; p.jitter = jit; p.alone = restart; age = restart ? 0 : age + 1; const float young = 1 / (.3f + .45f * float(age)); zn = nearest_; zf = farthest; const float zoomX = float(W) / w, zoomY = float(H) / h;
    // how far has everything moved since the drawing before?
    const Mat back = times(wide(past), invert(wide(cam))); float M[4][4]; for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) M[i][j] = float(back.m[i][j]); const float ka = 2 * zn * zf, kb = zf + zn, kc = zf - zn;
    for (int y = 0; y < h; y++) {
        const float *d = &depth[size_t(y) * w]; const uint16_t* mv = &move[size_t(y) * w * 4]; float *ox = &p.own.x[size_t(y) * w], *oy = &p.own.y[size_t(y) * w], *oz = &p.own.z[size_t(y) * w], *raw = &p.raw[size_t(y) * w]; const float ny = (y + .5f + jit.y) * 2 / h - 1;
        for (int x = 0; x < w; x++) { float nx = (float(x) + .5f + jit.x) * 2 / w - 1, nz = d[x] * 2 - 1, c = 1 / (M[3][0] * nx + M[3][1] * ny + M[3][2] * nz + M[3][3]); ox[x] = (nx - (M[0][0] * nx + M[0][1] * ny + M[0][2] * nz + M[0][3]) * c) * .5f * W; oy[x] = (ny - (M[1][0] * nx + M[1][1] * ny + M[1][2] * nz + M[1][3]) * c) * .5f * H; oz[x] = ka / (kb - nz * kc); raw[x] = d[x]; }
        if (restart) std::memset(ox, 0, size_t(w) * 4), std::memset(oy, 0, size_t(w) * 4);
        for (int x = 0; x < w; x++) if (mv[x * 4] != Still) { __m128 q = _mm_cvtph_ps(_mm_loadl_epi64(reinterpret_cast<const __m128i*>(mv + x * 4))); alignas(16) float f[4]; _mm_store_ps(f, q); ox[x] = f[0] * W; oy[x] = f[1] * H; raw[x] = -d[x]; p.goX[size_t(y) * w + x] = f[2] * W; p.goY[size_t(y) * w + x] = f[3] * H; }
    }
    nearest(p.own.z.data(), nearI[0].data()); for (size_t i = 0, n = size_t(w) * h; i < n; i++) { size_t k = size_t(nearI[0][i]); p.seen.x[i] = p.own.x[k]; p.seen.y[i] = p.own.y[k]; p.seen.z[i] = p.own.z[k]; }
    for (int y = 0; y < h; y++) { const float *a = &p.seen.z[size_t(std::max(y - 1, 0)) * w], *b = &p.seen.z[size_t(y) * w], *c = &p.seen.z[size_t(std::min(y + 1, h - 1)) * w]; float *t = tmp.data(), *o = &p.rim[size_t(y) * w]; for (int x = 0; x < w; x++) t[x] = std::min(a[x], std::min(b[x], c[x])); o[0] = std::min(t[0], t[1]); o[w - 1] = std::min(t[w - 1], t[w - 2]); for (int x = 1; x + 1 < w; x++) o[x] = std::min(t[x - 1], std::min(t[x], t[x + 1])); }
    // the new picture
    const float soft = restart ? .45f : 1.1f, unit = 1080.f / H; struct Col { int c; float w[3], best; }; std::vector<Col> col(static_cast<size_t>(W)); float allX = 0;
    auto weigh = [&](int i, float zoom, float j, int n) { Col k; float at = (i + .5f) / zoom; k.c = fold(int(std::floor(at - j)), n); float all = 0; k.best = 0; for (int q = 0; q < 3; q++) { float d = (k.c + q - 1 + .5f + j - at) * zoom; k.w[q] = std::exp(-d * d * soft); all += k.w[q]; k.best = std::max(k.best, k.w[q]); } for (float& q : k.w) q /= all; allX = all; return k; };
    for (int x = 0; x < W; x++) col[size_t(x)] = weigh(x, zoomX, jit.x, w);
    struct Cell { Spot s; __m128 mean, tight; float fresh; bool out; }; std::vector<Cell> cells(size_t(w) + 1); const size_t line = size_t(w + 4) * 4; std::vector<float> rows[3], sum(line), one(line), two(line); int have[3] = {-1, -1, -1}, cellRow = -1; for (auto& r : rows) r.resize(line);
    auto row = [&](int y) { y = fold(y, h); int k = y % 3; float* r = rows[k].data() + 8; if (have[k] != y) { squash(&color[size_t(y) * w * 4], r, w); have[k] = y; } return (const float*)r; };
    const Sheet from{old.px.data(), W, H}; const __m128 scale = _mm_set1_ps(ONE), sign = _mm_set1_ps(-0.f), least = _mm_setr_ps(.006f * ONE, .003f * ONE, .003f * ONE, 1e30f);
    for (int y = 0; y < H; y++) {
        const Col r = weigh(y, zoomY, jit.y, h); const float *a = row(r.c - 1), *b = row(r.c), *c = row(r.c + 1); float* s = sum.data() + 8; { __m256 k0 = _mm256_set1_ps(r.w[0] * ONE), k1 = _mm256_set1_ps(r.w[1] * ONE), k2 = _mm256_set1_ps(r.w[2] * ONE); for (int i = -8; i < w * 4 + 8; i += 8) _mm256_storeu_ps(s + i, _mm256_fmadd_ps(_mm256_loadu_ps(a + i), k0, _mm256_fmadd_ps(_mm256_loadu_ps(b + i), k1, _mm256_mul_ps(_mm256_loadu_ps(c + i), k2)))); }
        int16_t* o = &p.px[size_t(y) * W * 4];
        if (restart) { for (int x = 0; x < W; x++) { const Col& k = col[size_t(x)]; const float* q = s + (k.c - 1) * 4; store(o + x * 4, _mm_fmadd_ps(_mm_loadu_ps(q), _mm_set1_ps(k.w[0]), _mm_fmadd_ps(_mm_loadu_ps(q + 4), _mm_set1_ps(k.w[1]), _mm_mul_ps(_mm_loadu_ps(q + 8), _mm_set1_ps(k.w[2]))))); } continue; }
        if (cellRow != r.c) {   // what is around each point of the drawing: older pictures must fit in here
            cellRow = r.c; float *u = one.data() + 8, *v = two.data() + 8; for (int i = -8; i < w * 4 + 8; i += 8) { __m256 q0 = _mm256_loadu_ps(a + i), q1 = _mm256_loadu_ps(b + i), q2 = _mm256_loadu_ps(c + i); _mm256_storeu_ps(u + i, _mm256_add_ps(q0, _mm256_add_ps(q1, q2))); _mm256_storeu_ps(v + i, _mm256_fmadd_ps(q0, q0, _mm256_fmadd_ps(q1, q1, _mm256_mul_ps(q2, q2)))); }
            const float *fx = &p.seen.x[size_t(r.c) * w], *fy = &p.seen.y[size_t(r.c) * w]; const __m128 ninth = _mm_set1_ps(1 / 9.f);
            for (int x = 0; x < w; x++) {
                Cell& q = cells[size_t(x)]; float speed = std::sqrt(fx[x] * fx[x] + fy[x] * fy[x]) * unit, loose = 1.9f - .9f * std::min(speed * .25f, 1.f); q.s = spot(-fx[x], -fy[x]); q.fresh = std::max(.075f + .085f * std::min(speed * .12f, 1.f), young);   // right after a cut every drawing counts the same, so the picture is sharp as soon as possible
                const float *u4 = u + x * 4, *v4 = v + x * 4;
                __m128 mean = _mm_mul_ps(_mm_add_ps(_mm_loadu_ps(u4 - 4), _mm_add_ps(_mm_loadu_ps(u4), _mm_loadu_ps(u4 + 4))), ninth), sq = _mm_mul_ps(_mm_add_ps(_mm_loadu_ps(v4 - 4), _mm_add_ps(_mm_loadu_ps(v4), _mm_loadu_ps(v4 + 4))), ninth);
                __m128 dev = _mm_sqrt_ps(_mm_max_ps(_mm_fnmadd_ps(mean, mean, sq), _mm_setzero_ps())); q.mean = _mm_mul_ps(mean, scale); q.tight = _mm_div_ps(_mm_set1_ps(1), _mm_max_ps(_mm_mul_ps(dev, _mm_set1_ps(loose * ONE)), least));
            }
        }
        for (int x = 0; x < W; x++) {
            const Col& k = col[size_t(x)]; const Cell& q = cells[size_t(k.c)]; const float* t = s + (k.c - 1) * 4; __m128 fresh = _mm_fmadd_ps(_mm_loadu_ps(t), _mm_set1_ps(k.w[0]), _mm_fmadd_ps(_mm_loadu_ps(t + 4), _mm_set1_ps(k.w[1]), _mm_mul_ps(_mm_loadu_ps(t + 8), _mm_set1_ps(k.w[2]))));
            int hx = x + q.s.dx, hy = y + q.s.dy; if (!from.inside(hx, hy)) { store(o + x * 4, fresh); continue; }
            __m128 was = from.at(hx, hy, q.s), off = _mm_sub_ps(was, q.mean), rel = _mm_andnot_ps(sign, _mm_mul_ps(off, q.tight));
            rel = _mm_max_ps(rel, _mm_max_ps(_mm_permute_ps(rel, 0x55), _mm_permute_ps(rel, 0xAA))); float far = _mm_cvtss_f32(rel), share = std::min(std::max(r.best * k.best * q.fresh, .006f), 1.f);
            if (far > 1) { was = _mm_blend_ps(_mm_fmadd_ps(off, _mm_set1_ps(1 / far), q.mean), was, 8); if (far > 1.6f) share = std::max(share, .10f); }   // whatever does not fit in here any more is old news
            store(o + x * 4, _mm_fmadd_ps(_mm_sub_ps(fresh, was), _mm_set1_ps(share), was));
        }
    }
}

// Somewhere between the last two pictures. Every point of both drawings is moved a part of its way; the nearest one wins. Where only one of the
// two pictures has seen a spot (something has just uncovered it, or is about to cover it), only that one is used.
void Develop::between(float t) {
    const Picture &b = pic[now], &a = pic[now ^ 1]; const size_t n = size_t(w) * h; const float ix = float(w) / W, iy = float(h) / H; for (int k = 0; k < 2; k++) std::fill(splatZ[k].begin(), splatZ[k].end(), 1e9f);
    auto put = [&](int k, float x, float y, float z, int32_t i) { int cx = int(x), cy = int(y); if (x < 0 || y < 0 || cx >= w || cy >= h) return; size_t c = size_t(cy) * w + cx; if (z < splatZ[k][c]) { splatZ[k][c] = z; splatI[k][c] = i; } };
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) { size_t i = size_t(y) * w + x; put(1, x + .5f + b.jitter.x - (1 - t) * b.own.x[i] * ix, y + .5f + b.jitter.y - (1 - t) * b.own.y[i] * iy, b.own.z[i], int32_t(i)); }
    // the older drawing: where will its points go? For people and things the drawing says so, the rest follows from the camera
    const Mat on = times(wide(b.camera), invert(wide(a.camera))); float M[4][4]; for (int i = 0; i < 4; i++) for (int j = 0; j < 4; j++) M[i][j] = float(on.m[i][j]); std::vector<float>& gone = tmp; gone.resize(n * 2);
    for (int y = 0; y < h; y++) {
        const float ny = (y + .5f + a.jitter.y) * 2 / h - 1; float *gx = &gone[size_t(y) * w], *gy = gx + n; const float* d = &a.raw[size_t(y) * w];
        for (int x = 0; x < w; x++) { float nx = (float(x) + .5f + a.jitter.x) * 2 / w - 1, nz = std::fabs(d[x]) * 2 - 1, c = 1 / (M[3][0] * nx + M[3][1] * ny + M[3][2] * nz + M[3][3]); gx[x] = ((M[0][0] * nx + M[0][1] * ny + M[0][2] * nz + M[0][3]) * c - nx) * .5f * W; gy[x] = ((M[1][0] * nx + M[1][1] * ny + M[1][2] * nz + M[1][3]) * c - ny) * .5f * H; }
        for (int x = 0; x < w; x++) { size_t i = size_t(y) * w + x; if (d[x] < 0) { gx[x] = a.goX[i]; gy[x] = a.goY[i]; } put(0, x + .5f + a.jitter.x + t * gx[x] * ix, y + .5f + a.jitter.y + t * gy[x] * iy, a.own.z[i], int32_t(i)); }
    }
    for (int k = 0; k < 2; k++) nearest(splatZ[k].data(), nearI[k].data());
    for (size_t i = 0; i < n; i++) {
        size_t ca = size_t(nearI[0][i]), cb = size_t(nearI[1][i]); float za = splatZ[0][ca], zb = splatZ[1][cb], z = std::min(za, zb); if (z > 1e8f) { shareA[i] = shareB[i] = 1; seenMid.x[i] = seenMid.y[i] = 0; seenMid.z[i] = zf; continue; }
        float room = 1 / (.02f + .04f * z), wa = std::max(0.f, 1 - (za - z) * room), wb = std::max(0.f, 1 - (zb - z) * room); shareA[i] = wa; shareB[i] = wb; seenMid.z[i] = z; if (wb >= wa) { size_t q = size_t(splatI[1][cb]); seenMid.x[i] = b.own.x[q]; seenMid.y[i] = b.own.y[q]; } else { size_t q = size_t(splatI[0][ca]); seenMid.x[i] = gone[q]; seenMid.y[i] = gone[q + n]; }
    }
    // right beside the edge of something nearer, a picture has mixed colours, and under it none at all. The better of the two pictures wins there, or a pale copy of the edge would stay behind.
    // Where neither has seen the spot, it borrows the colour of the nearest clean one (lendX, lendY: how many points away)
    std::fill(lendX.begin(), lendX.end(), 0.f); std::fill(lendY.begin(), lendY.end(), 0.f);
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) {
        const size_t i = size_t(y) * w + x; const float z = seenMid.z[i], close = z - .02f - .04f * z, mx = seenMid.x[i] * ix, my = seenMid.y[i] * iy;
        auto grade = [&](const Picture& p, float k) { int sx = std::min(std::max(int(x + .5f + k * mx), 0), w - 1), sy = std::min(std::max(int(y + .5f + k * my), 0), h - 1); size_t q = size_t(sy) * w + sx; return p.rim[q] >= close ? 0 : p.seen.z[q] >= close ? 1 : p.own.z[q] >= close ? 2 : 3; };
        const int ga = grade(a, -t), gb = grade(b, 1 - t); if (ga > gb) shareA[i] = 0, shareB[i] = 1; else if (gb > ga) shareB[i] = 0, shareA[i] = 1; spoilt[i] = uint8_t(std::min(ga, gb));
    }
    for (int y = 0; y < h; y++) for (int x = 0; x < w; x++) {
        const size_t i = size_t(y) * w + x; if (spoilt[i] < 2) continue; const float close = seenMid.z[i] * .96f - .02f; int best = 1 << 20; size_t from = i;
        for (int v = std::max(y - 6, 0); v <= std::min(y + 6, h - 1); v++) for (int u = std::max(x - 6, 0); u <= std::min(x + 6, w - 1); u++) { const size_t q = size_t(v) * w + u; const int far = (u - x) * (u - x) + (v - y) * (v - y); if (far < best && spoilt[q] < 2 && seenMid.z[q] >= close) best = far, from = q, lendX[i] = float(u - x), lendY[i] = float(v - y); }
        if (from != i) { shareA[i] = shareA[from]; shareB[i] = shareB[from]; seenMid.x[i] = seenMid.x[from]; seenMid.y[i] = seenMid.y[from]; }
    }
    struct Cell { Spot a, b; float wa, wb; }; std::vector<Cell> cells(static_cast<size_t>(w)); std::vector<int> col(static_cast<size_t>(W)); for (int x = 0; x < W; x++) col[size_t(x)] = std::min(int((x + .5f) * ix), w - 1); int done = -1; const Sheet A{a.px.data(), W, H}, B{b.px.data(), W, H};
    for (int y = 0; y < H; y++) {
        int cy = std::min(int((y + .5f) * iy), h - 1); if (cy != done) { done = cy; for (int x = 0; x < w; x++) { size_t i = size_t(cy) * w + x; const float lx = lendX[i] / ix, ly = lendY[i] / iy; cells[size_t(x)] = {spot(lx - t * seenMid.x[i], ly - t * seenMid.y[i]), spot(lx + (1 - t) * seenMid.x[i], ly + (1 - t) * seenMid.y[i]), shareA[i] * (1 - t), shareB[i] * t}; } }
        int16_t* o = &mid[size_t(y) * W * 4];
        for (int x = 0; x < W; x++) {
            const Cell& c = cells[size_t(col[size_t(x)])]; int ax = x + c.a.dx, ay = y + c.a.dy, bx = x + c.b.dx, by = y + c.b.dy; float wa = A.inside(ax, ay) ? c.wa : 0, wb = B.inside(bx, by) ? c.wb : 0; if (wa + wb < .01f) wb = 1;
            __m128 v; if (wa <= 0) v = B.at(bx, by, c.b); else if (wb <= 0) v = A.at(ax, ay, c.a); else { float k = wa / (wa + wb); __m128 q = B.at(bx, by, c.b); v = _mm_fmadd_ps(_mm_sub_ps(A.at(ax, ay, c.a), q), _mm_set1_ps(k), q); } store(o + x * 4, v);
        }
    }
}

// Motion blur: whatever moves is smeared along its way, for as long as the shutter is open. k: movement -> half of the smear.
// Works in blocks of 32 x 32 pixels. Blocks without quick things stay as they are; where everything moves alike, a plain average along the way will do.
const int16_t* Develop::smear(const int16_t* from, const Field& f, float k) {
    const int T = 32, tx = (W + T - 1) / T, ty = (H + T - 1) / T; const float ix = float(w) / W, iy = float(h) / H, longest = T - 2.f; bool any = false; struct Tile { float x0 = 1e9f, x1 = -1e9f, y0 = 1e9f, y1 = -1e9f, most = 0, x = 0, y = 0, mx = 0, my = 0; }; std::vector<Tile> own(size_t(tx) * ty), all(own.size());
    for (int j = 0; j < ty; j++) for (int i = 0; i < tx; i++) {
        Tile& t = own[size_t(j) * tx + i]; const int x0 = int(i * T * ix), x1 = std::min(w, int(std::ceil((i + 1) * T * ix))), y0 = int(j * T * iy), y1 = std::min(h, int(std::ceil((j + 1) * T * iy))); float sx = 0, sy = 0; for (int y = y0; y < y1; y++) { const float *fx = &f.x[size_t(y) * w], *fy = &f.y[size_t(y) * w]; for (int x = x0; x < x1; x++) { float a = fx[x], b = fy[x], l = a * a + b * b; sx += a; sy += b; t.x0 = std::min(t.x0, a); t.x1 = std::max(t.x1, a); t.y0 = std::min(t.y0, b); t.y1 = std::max(t.y1, b); if (l > t.most) { t.most = l; t.x = a; t.y = b; } } }
        const float n = 1.f / float(std::max(1, (x1 - x0) * (y1 - y0))); t.mx = sx * n; t.my = sy * n; }
    for (int j = 0; j < ty; j++) for (int i = 0; i < tx; i++) { Tile t = own[size_t(j) * tx + i]; for (int b = std::max(j - 1, 0); b <= std::min(j + 1, ty - 1); b++) for (int a = std::max(i - 1, 0); a <= std::min(i + 1, tx - 1); a++) { const Tile& q = own[size_t(b) * tx + a]; if (q.most > t.most) { t.most = q.most; t.x = q.x; t.y = q.y; } t.x0 = std::min(t.x0, q.x0); t.x1 = std::max(t.x1, q.x1); t.y0 = std::min(t.y0, q.y0); t.y1 = std::max(t.y1, q.y1); } t.most = std::sqrt(t.most) * k; all[size_t(j) * tx + i] = t; any |= t.most > .3f; }
    if (!any) return from; const Sheet S{from, W, H};
    for (int j = 0; j < ty; j++) for (int i = 0; i < tx; i++) {
        const Tile& t = all[size_t(j) * tx + i]; const int x0 = i * T, x1 = std::min(W, x0 + T), y0 = j * T, y1 = std::min(H, y0 + T); if (t.most <= .3f) { for (int y = y0; y < y1; y++) std::memcpy(&work[(size_t(y) * W + x0) * 4], from + (size_t(y) * W + x0) * 4, size_t(x1 - x0) * 8); continue; }
        const float spread = std::hypot(t.x1 - t.x0, t.y1 - t.y0) * k;
        if (spread < .5f + .3f * t.most) {
            float vx = t.mx * k, vy = t.my * k, L = std::max(std::fabs(vx), std::fabs(vy)); if (L > longest) { vx *= longest / L; vy *= longest / L; L = longest; } const int stride = L > 14 ? 2 : 1, n = int(L / stride) + 1; const float ex = L > 1e-6f ? vx / L : 0, ey = L > 1e-6f ? vy / L : 0; int dx[40], dy[40], count = 0; float part_[40], sum = 0;
            for (int q = -n; q <= n; q++) { float at = float(q * stride), share_ = std::min(1.f, (L - std::fabs(at)) / stride + 1.f); if (q && share_ <= .004f) continue; dx[count] = int(std::lround(ex * at)); dy[count] = int(std::lround(ey * at)); part_[count++] = q ? share_ : 1.f; sum += part_[count - 1]; }
            __m256i weight[40]; for (int q = 0; q < count; q++) weight[q] = _mm256_set1_epi16(int16_t(std::min(32767.f, part_[q] / sum * 32768.f + .5f)));
            const bool inner = x0 >= 32 && y0 >= 32 && x1 + 36 <= W && y1 + 32 <= H && x1 - x0 == T;
            for (int y = y0; y < y1; y++) {
                int16_t* o = &work[(size_t(y) * W + x0) * 4]; if (inner) for (int x = 0; x < T; x += 4) { __m256i s = _mm256_setzero_si256(); for (int q = 0; q < count; q++) s = _mm256_add_epi16(s, _mm256_mulhrs_epi16(_mm256_loadu_si256(reinterpret_cast<const __m256i*>(from + (size_t(y + dy[q]) * W + (x0 + x + dx[q])) * 4)), weight[q])); _mm256_storeu_si256(reinterpret_cast<__m256i*>(o + x * 4), s); }
                else for (int x = x0; x < x1; x++, o += 4) { __m128 s = _mm_setzero_ps(); for (int q = 0; q < count; q++) s = _mm_fmadd_ps(load(from + (size_t(fold(y + dy[q], H)) * W + fold(x + dx[q], W)) * 4), _mm_set1_ps(part_[q] / sum), s); store(o, s); }
            }
            continue;
        }
        const float R = std::min(t.most, longest), dx = t.x * k / t.most * R, dy = t.y * k / t.most * R; const int m = std::min(12, std::max(2, int(std::ceil(R / 1.3f))));
        for (int y = y0; y < y1; y++) { const size_t row = size_t((y + .5f) * iy) * w; for (int x = x0; x < x1; x++) {
            // What does this point see while the shutter is open? At every moment either something nearer that passes by, or whatever lies on its own way. All moments count the same, so an edge fades evenly on both sides
            size_t c = row + size_t((x + .5f) * ix); float vx = f.x[c] * k, vy = f.y[c] * k, r = std::sqrt(vx * vx + vy * vy); if (r > longest) { vx *= longest / r; vy *= longest / r; r = longest; } int16_t* o = &work[(size_t(y) * W + x) * 4]; const float z = f.z[c], room = 1 / (.02f + .03f * z), shift = m == 12 ? fract(52.9829189f * fract(x * .06711056f + y * .00583715f)) : .5f, step = R / m; float mine = 0; __m128 s = _mm_setzero_ps();
            auto cell = [&](float px, float py) { return size_t((py + .5f) * iy) * w + size_t((px + .5f) * ix); }; auto inside = [&](float px, float py) { return px >= 0 && py >= 0 && px <= W - 1 && py <= H - 1; };
            for (int q = -m; q < m; q++) {
                const float a = (q + shift) / m; float px = x + dx * a, py = y + dy * a, passing = 0;
                if (inside(px, py)) { size_t e = cell(px, py); float near_ = clamp((z - f.z[e]) * room, 0, 1); if (near_ > 0) { passing = near_ * clamp((std::sqrt(f.x[e] * f.x[e] + f.y[e] * f.y[e]) * k - std::fabs(a) * R) / step + .5f, 0, 1); if (passing > 0) s = _mm_fmadd_ps(S.soft(px, py), _mm_set1_ps(passing), s); } }
                const float rest = 1 - passing; if (rest <= 0) continue; px = x + vx * a; py = y + vy * a; if (r < .4f || !inside(px, py)) { mine += rest; continue; }
                const float open = clamp(2 - (z - f.z[cell(px, py)]) * room, 0, 1) * rest; if (open > 0) s = _mm_fmadd_ps(S.soft(px, py), _mm_set1_ps(open), s); mine += rest - open;
            }
            s = _mm_fmadd_ps(load(from + (size_t(y) * W + x) * 4), _mm_set1_ps(mine), s); store(o, _mm_mul_ps(s, _mm_set1_ps(.5f / m)));
        } }
    }
    return work.data();
}

// Step 7, bloom: what gives light by itself, or is very bright, is shrunk again and again; every size becomes one ring of the glow
void Develop::shine(const int16_t* from) {
    const int fw = 1920, fh = 1080; const float sx = float(W) / fw, sy = float(H) / fh;
    const bool twice = W == fw * 2 && H == fh * 2;
    for (int y = 0; y < fh; y++) for (int x = 0; x < fw; x += 8) {
        F c[4]; size_t i = size_t(y) * fw + x;
        if (twice) { const int16_t *a = from + (size_t(y) * 2 * W + size_t(x) * 2) * 4, *b = a + W * 4; F q[4][4]; part(a, q[0][0], q[0][1], q[0][2], q[0][3]); part(a + 32, q[1][0], q[1][1], q[1][2], q[1][3]); part(b, q[2][0], q[2][1], q[2][2], q[2][3]); part(b + 32, q[3][0], q[3][1], q[3][2], q[3][3]); for (int k = 0; k < 4; k++) c[k] = F(_mm256_castpd_ps(_mm256_permute4x64_pd(_mm256_castps_pd(_mm256_hadd_ps((q[0][k] + q[2][k]).v, (q[1][k] + q[3][k]).v)), 0xD8))) * F(.25f); }
        else { int16_t near_[32]; for (int k = 0; k < 8; k++) std::memcpy(near_ + k * 4, from + (size_t((y + .5f) * sy) * W + size_t((x + k + .5f) * sx)) * 4, 8); part(near_, c[0], c[1], c[2], c[3]); }
        const F r = c[0] + c[1] - c[2], g = c[0] + c[2], b = c[0] - c[1] - c[2], top = most(r, most(g, b)), wide_ = F(1) / most(F(1) - top, .02f); F t = share((top * wide_ - F(4)) * F(1 / 6.f)); t = most(c[3], t * t * (F(3) - F(2) * t)); auto put = [&](F q, std::vector<float>& to) { (least(most(q * wide_, 0.f), 12.f) * t).to(&to[i]); }; put(r, full[0]); put(g, full[1]); put(b, full[2]);
    }
    static const float P[6] = {.125f, .125f, .25f, .25f, .125f, .125f}, Q[6] = {0, .25f, .25f, .25f, .25f, 0};
    for (int i = 0; i < 6; i++) for (int c = 0; c < 3; c++) {
        const float* s = i ? glow[i - 1][c].data() : full[c].data(); const int aw = i ? gw[i - 1] : fw, ah = i ? gh[i - 1] : fh, bw = gw[i], bh = gh[i]; std::vector<float> p(size_t(aw) + 8), q(p); float* o = glow[i][c].data();
        for (int y = 0; y < bh; y++) {
            const float* r[6]; for (int k = 0; k < 6; k++) r[k] = s + size_t(fold(y * 2 - 2 + k, ah)) * aw; float *a = p.data() + 4, *b = q.data() + 4; for (int x = 0; x < aw; x++) { float in = r[2][x] + r[3][x]; a[x] = (r[0][x] + r[1][x] + r[4][x] + r[5][x]) * .125f + in * .25f; b[x] = (r[1][x] + r[4][x] + in) * .25f; }
            for (int k = 1; k <= 4; k++) { a[-k] = a[0]; b[-k] = b[0]; a[aw - 1 + k] = a[aw - 1]; b[aw - 1 + k] = b[aw - 1]; } for (int x = 0; x < bw; x++) { const float *u = a + x * 2 - 2, *v = b + x * 2 - 2; float t = 0; for (int k = 0; k < 6; k++) t += u[k] * P[k] + v[k] * Q[k]; o[size_t(y) * bw + x] = t * .5f; }
        }
    }
    for (int i = 5; i > 0; i--) for (int c = 0; c < 3; c++) {
        const int aw = gw[i], ah = gh[i], bw = gw[i - 1], bh = gh[i - 1]; const float* s = glow[i][c].data(); float* o = glow[i - 1][c].data(); std::vector<float> p(size_t(aw) + 4);
        for (int y = 0; y < bh; y++) {
            float at = (y + .5f) * ah / bh - .5f; int j = int(std::floor(at)); float f = at - j; const float* r[4]; for (int k = 0; k < 4; k++) r[k] = s + size_t(fold(j - 1 + k, ah)) * aw; float k0 = (1 - f) * .25f, k1 = (2 - f) * .25f, k2 = (1 + f) * .25f, k3 = f * .25f, *a = p.data() + 2; for (int x = 0; x < aw; x++) a[x] = r[0][x] * k0 + r[1][x] * k1 + r[2][x] * k2 + r[3][x] * k3; a[-1] = a[-2] = a[0]; a[aw] = a[aw + 1] = a[aw - 1];
            for (int x = 0; x < bw; x++) { int m = (x + 1) / 2 - 1; float g = x & 1 ? .25f : .75f; m = std::min(m, aw - 2); o[size_t(y) * bw + x] += .85f * ((a[m - 1 + (m < 0)] + 0) * (1 - g) + a[m] * (2 - g) + a[m + 1] * (1 + g) + a[std::min(m + 2, aw + 1)] * g) * .25f; }
        }
    }
}

void Develop::finish(bool half, float steps, const Look& look, const std::vector<Overlay>& over) {
    const int16_t* src = half ? mid.data() : pic[now].px.data(); if (steps > 0 && look.shutter > 0) src = smear(src, half ? seenMid : pic[now].seen, look.shutter * .5f / steps); shine(src);
    std::vector<float> buf(size_t(W + 32) * 24); float* r_[24]; for (int i = 0; i < 24; i++) r_[i] = &buf[size_t(W + 32) * i + 16]; int have[3] = {-1, -1, -1};
    auto row = [&](int y) {   // one row as separate lists
        y = fold(y, H); int k = y % 3; if (have[k] == y) return k; have[k] = y; const int16_t* p = src + size_t(y) * W * 4; float *a = r_[k * 3], *b = r_[k * 3 + 1], *c = r_[k * 3 + 2]; for (int x = 0; x < W; x += 8) { F q0, q1, q2, q3; part(p + x * 4, q0, q1, q2, q3); q0.to(a + x); q1.to(b + x); q2.to(c + x); } a[-1] = a[0]; a[W] = a[W - 1]; return k; };
    float* g_[2][3] = {{r_[9], r_[10], r_[11]}, {r_[12], r_[13], r_[14]}}; int haveG[2] = {-1, -1}; const int bw = gw[0], bh = gh[0]; std::vector<int> bx(static_cast<size_t>(W)); std::vector<float> bf(static_cast<size_t>(W)); for (int x = 0; x < W; x++) { float at = clamp((x + .5f) * bw / W - .5f, 0, bw - 1.001f); bx[size_t(x)] = int(at); bf[size_t(x)] = at - int(at); }
    auto ring = [&](int j) { int k = j & 1; if (haveG[k] == j) return k; haveG[k] = j; for (int c = 0; c < 3; c++) { const float* s = &glow[0][c][size_t(j) * bw]; float* o = g_[k][c]; for (int x = 0; x < W; x++) { int i = bx[size_t(x)]; o[x] = s[i] + (s[i + 1] - s[i]) * bf[size_t(x)]; } } return k; };
    float *R = r_[15], *G = r_[16], *B = r_[17], *qx = r_[18], *U0 = r_[19], *V0 = r_[20], *U = r_[21], *V = r_[22]; for (int x = 0; x < W; x++) { float q = (x + .5f) / W - .5f; qx[x] = q * q; }
    const float expo = 1.45f * look.grade.x, warm = look.grade.z * .5f + .5f, kr = mix(.86f, 1.16f, warm) * 1.03f * expo, kg = expo, kb = mix(1.20f, .82f, warm) * .95f * expo, colour = 1.36f * look.grade.y, curve = look.grade.w, vig = look.edge.x, black = look.edge.y, white = look.edge.z, grain = look.edge.w * (H > 1200 ? .45f : 1.f), sharp = look.sharpen;
    Rng rnd(uint32_t(look.number) * 7919u + 13u); const int nx = int(rnd() * 511), ny = int(rnd() * 511);
    for (int t = 0; t < H; t++) {
        const int y = H - 1 - t, m = row(y), u = row(y + 1), d = row(y - 1); const float *Y = r_[m * 3], *Co = r_[m * 3 + 1], *Cg = r_[m * 3 + 2], *Yu = r_[u * 3], *Yd = r_[d * 3]; float at = clamp((y + .5f) * bh / H - .5f, 0, bh - 1.001f); int j = int(at); const float gf = at - j; const int g0 = ring(j), g1 = ring(j + 1); const float *a0 = g_[g0][0], *a1 = g_[g0][1], *a2 = g_[g0][2], *b0 = g_[g1][0], *b1 = g_[g1][1], *b2 = g_[g1][2];
        float q = (y + .5f) / H - .5f; q *= .86f; q *= q; float* no = r_[23]; { const float* one = &noise[size_t((t + ny) & 511) * 512]; for (int x = 0; x < W;) { int from = (x + nx) & 511, k = std::min(512 - from, W - x); std::memcpy(no + x, one + from, size_t(k) * 4); x += k; } }
        for (int x = 0; x < W; x += 8) {
            const F e = F::at(Y + x), l1 = F::at(Y + x - 1), l2 = F::at(Y + x + 1), l3 = F::at(Yu + x), l4 = F::at(Yd + x), lo = least(e, least(least(l1, l2), least(l3, l4))), hi = most(e, most(most(l1, l2), most(l3, l4))), v = least(most(e + (F(4) * e - l1 - l2 - l3 - l4) * F(sharp), lo), hi), co = F::at(Co + x), cg = F::at(Cg + x);
            F r = v + co - cg, g = v + cg, b = v - co - cg, wide_ = F(1) / most(F(1) - most(r, most(g, b)), .02f); auto lit = [&](F c, const float* p, const float* q) { F a = F::at(p + x); return c * wide_ + (a + (F::at(q + x) - a) * F(gf)) * F(.13f); }; r = lit(r, a0, b0); g = lit(g, a1, b1); b = lit(b, a2, b2);
            F s = share((F::at(qx + x) + F(q)) * F(1.6f / .42f) - F(.10f / .42f)), k = F(1) - F(vig) * s * s * (F(3) - F(2) * s); r = r * k; g = g * k; b = b * k; const F grey = F(.2126f) * r + F(.7152f) * g + F(.0722f) * b; auto tint = [&](F c, float by) { return most(grey + (c - grey) * F(colour), 0.f) * F(by); }; r = tint(r, kr); g = tint(g, kg); b = tint(b, kb);
            auto film_ = [](F c) { return (c * (c + F(.0245786f)) - F(.000090537f)) / (c * (F(.983729f) * c + F(.4329510f)) + F(.238081f)); }; const F i0 = film_(F(.59719f) * r + F(.35458f) * g + F(.04823f) * b), i1 = film_(F(.07600f) * r + F(.90834f) * g + F(.01566f) * b), i2 = film_(F(.02840f) * r + F(.13383f) * g + F(.83777f) * b);
            const F n = F::at(no + x) * F(grain) * (F(1) - size(grey - F(.5f)) * F(.5f)), keep((1 - black) * (1 - white)); auto screen = [&](F c) { c = power(share(c), 1 / 2.2f); return (c + (c * c * (F(3) - F(2) * c) - c) * F(curve) + n) * keep + F(white); };
            screen(F(1.60475f) * i0 - F(.53108f) * i1 - F(.07367f) * i2).to(R + x); screen(F(-.10208f) * i0 + F(1.10813f) * i1 - F(.00605f) * i2).to(G + x); screen(F(-.00327f) * i0 - F(.07276f) * i1 + F(1.07602f) * i2).to(B + x);
        }
        for (auto& c : over) {   // letters
            float v = (t + .5f - (c.y - c.high * .5f)) / c.high * c.h - .5f; if (v < -.5f || v > c.h - .5f || c.alpha < .004f) continue; v = clamp(v, 0, c.h - 1.001f); int j0 = int(v); float f = v - j0; const uint8_t *p0 = c.px + size_t(j0) * c.w * 4, *p1 = p0 + c.w * 4; const float left = c.x - c.wide * .5f, step = c.w / c.wide;
            for (int x = std::max(0, int(left)); x < std::min(W, int(left + c.wide) + 1); x++) { float s = (x + .5f - left) * step - .5f; if (s < -.5f || s > c.w - .5f) continue; s = clamp(s, 0, c.w - 1.001f); int i = int(s) * 4; float g = s - int(s), o[4]; for (int k = 0; k < 4; k++) { float a = p0[i + k] + (p0[i + 4 + k] - p0[i + k]) * g, b = p1[i + k] + (p1[i + 4 + k] - p1[i + k]) * g; o[k] = (a + (b - a) * f) * (1 / 255.f); } float a = o[3] * c.alpha; R[x] += (o[0] - R[x]) * a; G[x] += (o[1] - G[x]) * a; B[x] += (o[2] - B[x]) * a; }
        }
        uint8_t* o = &yuv[size_t(t) * W]; const float* di = &noise[size_t((t * 7 + nx) & 511) * 512];
        for (int x = 0; x < W; x += 8) { const F r = share(F::at(R + x)), g = share(F::at(G + x)), b = share(F::at(B + x)), l = F(.2126f) * r + F(.7152f) * g + F(.0722f) * b; __m256i q = _mm256_cvttps_epi32((F(16.5f) + F(219) * l + F::at(di + (x & 511)) * F(.9f)).v); __m128i h = _mm_packs_epi32(_mm256_castsi256_si128(q), _mm256_extracti128_si256(q, 1)); _mm_storel_epi64(reinterpret_cast<__m128i*>(o + x), _mm_packus_epi16(h, h)); ((b - l) * F(224 / 1.8556f)).to(U0 + x); ((r - l) * F(224 / 1.5748f)).to(V0 + x); }
        if (!(t & 1)) { std::memcpy(U, U0, size_t(W) * 4); std::memcpy(V, V0, size_t(W) * 4); continue; }
        for (int x = 0; x < W; x++) { U[x] = (U[x] + U0[x]) * .125f; V[x] = (V[x] + V0[x]) * .125f; } U[-1] = U[0]; V[-1] = V[0]; uint8_t *cu = &yuv[size_t(W) * H + size_t(t / 2) * (W / 2)], *cv = cu + size_t(W / 2) * (H / 2); for (int x = 0; x < W / 2; x++) { cu[x] = uint8_t(int(128.5f + U[x * 2 - 1] + 2 * U[x * 2] + U[x * 2 + 1])); cv[x] = uint8_t(int(128.5f + V[x * 2 - 1] + 2 * V[x * 2] + V[x * 2 + 1])); }
    }
}
void Develop::rgba(uint8_t* to) const {
    const uint8_t *cu = &yuv[size_t(W) * H], *cv = cu + size_t(W / 2) * (H / 2);
    for (int y = 0; y < H; y++) for (int x = 0; x < W; x++) { size_t c = size_t(y / 2) * (W / 2) + x / 2; float l = (yuv[size_t(y) * W + x] - 16) / 219.f, u = (cu[c] - 128) / 224.f, v = (cv[c] - 128) / 224.f, r = l + 1.5748f * v, b = l + 1.8556f * u, g = (l - .2126f * r - .0722f * b) / .7152f; uint8_t* o = to + (size_t(H - 1 - y) * W + x) * 4; o[0] = uint8_t(clamp(r, 0, 1) * 255 + .5f); o[1] = uint8_t(clamp(g, 0, 1) * 255 + .5f); o[2] = uint8_t(clamp(b, 0, 1) * 255 + .5f); o[3] = 255; }
}
#else
bool Develop::works() { return false; }
Develop::Develop(int ow, int oh, int iw, int ih) : W(ow), H(oh), w(iw), h(ih) { std::fprintf(stderr, "This part of the program was built without AVX2\n"); std::exit(1); }
void Develop::grow(const mat4&, const mat4&, vec2, bool, float, float) {} void Develop::between(float) {} void Develop::finish(bool, float, const Look&, const std::vector<Overlay>&) {} void Develop::rgba(uint8_t*) const {}
#endif
