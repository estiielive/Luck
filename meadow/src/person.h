// What the hero shader needs to know about one person: colours, eyes, and the face of this moment.
#pragma once
#include "gl.h"
#include "world.h"

// 24 numbers draw a face (hero.frag: face()). These are the host's when he stands and smiles.
//   look x, look y, upper lid, lower lid  |  brow height, brow slope, one brow up, brow bend  |  smile, mouth open, half its width, skew
//   pupil, blush, tears, teeth  |  eye half width, half height, iris, lashes  |  worn clothes, tanned side, freckles, sweat
constexpr float restingFace[24] = {.010f, -.004f, .026f, -.060f, 0, .10f, 0, 5.0f, 5.2f, 0, .052f, .10f, 1, .28f, 0, 1, .046f, .052f, 1, 0, 0, 0, 1, 0};

inline void dressPerson(const Program& p, Figure who, const float* face) {
    struct Look { float color[8][3]; vec3 iris, brow; int outfit; };   // skin, hair, band, top, trousers, shoe, sole, cord
    static const Look you{{{.600f, .285f, .140f}, {.022f, .018f, .024f}, {.720f, .007f, .008f}, {.026f, .031f, .046f}, {.022f, .025f, .040f}, {.620f, .004f, .014f}, {.560f, .520f, .450f}, {.780f, .760f, .700f}}, {1, 1, 1}, {.014f, .011f, .014f}, 0};
    static const Look mila{{{.700f, .385f, .240f}, {.360f, .105f, .024f}, {.820f, .500f, .040f}, {.040f, .185f, .420f}, {.300f, .270f, .230f}, {.800f, .430f, .025f}, {.560f, .500f, .400f}, {.850f, .720f, .420f}}, {.55f, 1.25f, .70f}, {.150f, .045f, .014f}, 1};
    static const Look abel{{{.620f, .335f, .215f}, {.600f, .575f, .530f}, {.150f, .108f, .064f}, {.215f, .040f, .038f}, {.105f, .088f, .072f}, {.115f, .050f, .022f}, {.060f, .045f, .035f}, {.380f, .230f, .095f}}, {.60f, 1.15f, 2.40f}, {.500f, .480f, .440f}, 2};
    static const Look mum{{{.570f, .275f, .140f}, {.034f, .020f, .017f}, {.640f, .012f, .014f}, {.420f, .265f, .130f}, {.035f, .034f, .050f}, {.100f, .036f, .024f}, {.060f, .045f, .035f}, {.100f, .060f, .032f}}, {.95f, .95f, .95f}, {.022f, .014f, .012f}, 3};
    const Look& l = who == Figure::Mila ? mila : who == Figure::Abel ? abel : who == Figure::Mum ? mum : you; glUniform3fv(p.loc("uColors"), 8, &l.color[0][0]); p.set("uIris", l.iris); p.set("uBrow", l.brow); p.set("uOutfit", l.outfit); glUniform4fv(p.loc("uFace"), 6, face ? face : restingFace);
}

// The bones of one person: 21 times three rows. `front` is the turn of the chest as a quaternion
inline vec4 turnOf(const float* rows) {
    float s = 1 / std::sqrt(rows[0] * rows[0] + rows[1] * rows[1] + rows[2] * rows[2]), a = rows[0] * s, b = rows[5] * s, c = rows[10] * s, t = a + b + c; auto r = [&](int i, int k) { return rows[i * 4 + k] * s; };
    if (t > 0)
        return {r(2, 1) - r(1, 2), r(0, 2) - r(2, 0), r(1, 0) - r(0, 1), t + 1};
    if (a > b && a > c)
        return {1 + a - b - c, r(0, 1) + r(1, 0), r(0, 2) + r(2, 0), r(2, 1) - r(1, 2)};
    if (b > c)
        return {r(0, 1) + r(1, 0), 1 + b - a - c, r(1, 2) + r(2, 1), r(0, 2) - r(2, 0)};
    return {r(0, 2) + r(2, 0), r(1, 2) + r(2, 1), 1 + c - a - b, r(1, 0) - r(0, 1)};
}
inline void setBones(const Program& p, const float* rows) { glUniform4fv(p.loc("uBones"), BoneCount * 3, rows); p.set("uFront", turnOf(rows + 12)); }

inline void heroAttributes() {   // tells OpenGL how a HeroVertex is laid out
    int slot = 0; size_t off = 0; for (int n : {3, 3, 4, 4, 4, 4, 3}) { glEnableVertexAttribArray(slot); glVertexAttribPointer(slot++, n, GL_FLOAT, GL_FALSE, sizeof(HeroVertex), (void*)off); off += size_t(n) * 4; }
    for (int k = 0; k < 2; k++) { glEnableVertexAttribArray(slot); glVertexAttribPointer(slot++, 4, GL_UNSIGNED_BYTE, GL_FALSE, sizeof(HeroVertex), (void*)(off + size_t(k) * 4)); }
}
