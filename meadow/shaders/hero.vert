// The hero and the other people: every corner follows up to four bones. The numbers per corner are explained in src/hero.cpp, describe().
#include "common.glsl"
invariant gl_Position;
uniform float uAboveOnly; uniform vec4 uBones[63], uFront;   // three rows for each of the 21 bones: from the pose they were built in to where they are now
layout(location = 0) in vec3 aPos; layout(location = 1) in vec3 aNormal; layout(location = 2) in vec4 aPartsA; layout(location = 3) in vec4 aPartsB; layout(location = 4) in vec4 aSpot; layout(location = 5) in vec4 aWrap; layout(location = 6) in vec3 aAxis; layout(location = 7) in vec4 aBone; layout(location = 8) in vec4 aWeight;
out vec3 vPos, vLocal, vNormal, vAxis; out vec4 vPartsA, vPartsB, vSpot, vWrap, vTurn;   // vTurn: how this spot is turned, as a quaternion
void main() {
    vec4 x = vec4(0.0), y = vec4(0.0), z = vec4(0.0); vec4 w = aWeight / (aWeight.x + aWeight.y + aWeight.z + aWeight.w); for (int k = 0; k < 4; k++) { int b = int(aBone[k] + 0.5) * 3; x += uBones[b] * w[k]; y += uBones[b + 1] * w[k]; z += uBones[b + 2] * w[k]; }
    vec4 p = vec4(aPos, 1.0); vPos = vec3(dot(x, p), dot(y, p), dot(z, p)); vLocal = aPos; vNormal = aNormal; vAxis = aAxis; vPartsA = aPartsA; vPartsB = aPartsB; vSpot = aSpot; vWrap = aWrap;
    float size = 1.0 / max(length(cross(x.xyz, y.xyz)), 1e-6); size = sqrt(size); vec3 a = x.xyz * size, b = y.xyz * size, c = z.xyz * size; float t = a.x + b.y + c.z;   // rows of a turn -> quaternion
    vec4 q = t > 0.0 ? vec4(c.y - b.z, a.z - c.x, b.x - a.y, t + 1.0) : a.x > b.y && a.x > c.z ? vec4(1.0 + a.x - b.y - c.z, a.y + b.x, a.z + c.x, c.y - b.z) : b.y > c.z ? vec4(a.y + b.x, 1.0 + b.y - a.x - c.z, b.z + c.y, a.z - c.x) : vec4(a.z + c.x, b.z + c.y, 1.0 + c.z - a.x - b.y, b.x - a.y);
    vTurn = normalize(dot(q, uFront) < 0.0 ? -q : q);   // q and -q are the same turn; uFront (the turn of the chest) picks one for the whole body
    gl_ClipDistance[0] = uAboveOnly > 0.5 ? vPos.y + 0.02 : 1.0; gl_Position = uViewProj * vec4(vPos, 1.0);
}
