#include "common.glsl"
invariant gl_Position;
uniform float uAboveOnly;     // 1 while the river's mirror image is drawn: nothing under water
layout(location = 0) in vec4 aPlace;  // place, size
layout(location = 1) in vec4 aDir;    // where the tip points, hue
layout(location = 2) in vec4 aFace;   // which way it faces, phase (0..1) + how open it sits in the tree (0..8)
#ifdef FILM
uniform float uWide, uBare;   // uBare: share of the leaves that is gone (needles, hue below 0, stay)
#else
const float uWide = 1.0, uBare = 0.0;
#endif
uniform int uFine;            // 1: leaves that fly past the camera. A stem, a curved blade with teeth along its edge, 12 strips of 12 corners each
out vec3 vPos, vNormal; out vec2 vUV, vExtra; out vec4 vColor;
float halfWidth(float z) { float u = clamp((z - 0.15) / 0.85, 0.0, 1.0); return max(0.012, 0.36 * pow(sin(3.14159 * pow(u, 0.70)), 0.85)) * (z > 0.999 ? 0.0 : 1.0); }
vec3 fineCorner(int id, float some) {
    int strip = id / 12, c = id % 12; float half_ = c < 6 ? -1.0 : 1.0; c %= 6; bool out_ = c == 1 || c == 4 || c == 5, top = c == 2 || c == 3 || c == 5;   // two triangles on each side of the middle rib: (0,0) (1,0) (0,1), (0,1) (1,0) (1,1)
    int k = strip + (top ? 1 : 0); float z = k == 0 ? 0.0 : 0.15 + 0.85 * float(k - 1) / 11.0, x = out_ ? halfWidth(z) * (strip == 0 ? 1.0 : top ? 0.90 : 1.07) : 0.0;
    return vec3(x * half_, x * mix(0.15, 0.75, fract(some * 7.3)) - 0.16 * z * z + 0.05 * sin(z * 9.0 + some * 20.0), z);
}
const vec3 V[5] = vec3[5](vec3(0, 0, 0), vec3(-0.33, 0.10, 0.44), vec3(0.33, 0.10, 0.44), vec3(0, -0.10, 1.0), vec3(0, 0, 0.42)); const int I[12] = int[12](0, 2, 4, 0, 4, 1, 4, 2, 3, 4, 3, 1);
#ifdef MOTION             // where was this corner one drawing ago? (film/motion.frag). uLoose: a flying leaf, with its old (b) and next (c) place, tip and face
uniform mat4 uNow, uPast, uNext; uniform float uTimeBefore, uTimeNext; uniform int uLoose; uniform float uFar; layout(location = 3) in vec4 bPlace; layout(location = 4) in vec4 bDir; layout(location = 5) in vec4 bFace; layout(location = 6) in vec4 cPlace; layout(location = 7) in vec4 cDir; layout(location = 8) in vec4 cFace; out vec4 vNow, vPast, vNext;
vec3 cornerAt(vec4 place, vec4 dir_, vec4 face, float time, vec3 v, bool petal) {
    vec2 w = windAt(place.xz * 0.6 + face.w * 0.7, time); float flutter = petal ? 0.0 : sin(time * 4.0 + face.w * 40.0) * 0.12 * uWind; vec3 dir = normalize(dir_.xyz + vec3(0, flutter, 0)), side = normalize(cross(dir, face.xyz + vec3(0.001, 0, 0))), n = cross(side, dir); return place.xyz + (side * v.x + n * v.y + dir * v.z) * place.w * uWide + vec3(w.x, 0, w.y) * (petal ? 0.03 : 0.035);
}
#endif
void main() {
    vec3 v = uFine == 1 ? fineCorner(gl_VertexID, aFace.w) : V[I[gl_VertexID]]; bool petal = aDir.w > 1.5; if (petal) v.x *= 1.35; vec2 w = windAt(aPlace.xz * 0.6 + aFace.w * 0.7); float flutter = petal ? 0.0 : sin(uTime * 4.0 + aFace.w * 40.0) * 0.12 * uWind;
    vec3 dir = normalize(aDir.xyz + vec3(0, flutter, 0)), side = normalize(cross(dir, aFace.xyz + vec3(0.001, 0, 0))), n = cross(side, dir); vPos = aPlace.xyz + (side * v.x + n * v.y + dir * v.z) * aPlace.w * (petal || aDir.w < 0.0 || fract(aPlace.x * 7.31 + aPlace.y * 13.7 + aPlace.z * 3.9) >= uBare ? uWide : 0.0) + vec3(w.x, 0, w.y) * (petal ? 0.03 : 0.035);
    vNormal = petal ? n : normalize(n * 0.45 + aFace.xyz + side * v.x * -0.7); vUV = vec2(v.x, v.z); vExtra = uFine == 1 ? vec2(1.0, halfWidth(v.z)) : vec2(0); vColor = vec4(aDir.w / 4.0, 0, 0, petal ? 1.0 : floor(aFace.w) / 8.0); 
#ifdef MOTION
    vNow = uNow * vec4(vPos, 1.0); vPast = uPast * vec4(uLoose == 1 && distance(aPlace.xyz, bPlace.xyz) < uFar ? cornerAt(bPlace, bDir, bFace, uTimeBefore, v, petal) : cornerAt(aPlace, aDir, aFace, uTimeBefore, v, petal), 1.0);
    vNext = uNext * vec4(uLoose == 1 && distance(aPlace.xyz, cPlace.xyz) < uFar ? cornerAt(cPlace, cDir, cFace, uTimeNext, v, petal) : cornerAt(aPlace, aDir, aFace, uTimeNext, v, petal), 1.0);
#endif
    gl_ClipDistance[0] = uAboveOnly > 0.5 ? vPos.y + 0.02 : 1.0; gl_Position = uViewProj * vec4(vPos, 1.0);
}
