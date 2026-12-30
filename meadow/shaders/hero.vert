// The hero: his own shape, placed and turned. The numbers per corner are explained in src/hero.cpp, describe().
#include "common.glsl"
invariant gl_Position;
uniform float uAboveOnly; uniform vec4 uMove;   // uMove: place and turn
layout(location = 0) in vec3 aPos; layout(location = 1) in vec3 aNormal; layout(location = 2) in vec4 aPartsA; layout(location = 3) in vec4 aPartsB; layout(location = 4) in vec4 aSpot; layout(location = 5) in vec4 aWrap; layout(location = 6) in vec3 aAxis;
out vec3 vPos, vLocal, vNormal, vAxis; out vec4 vPartsA, vPartsB, vSpot, vWrap;
void main() {
    float c = cos(uMove.w), s = sin(uMove.w); vPos = mat3(c, 0, -s, 0, 1, 0, s, 0, c) * aPos + uMove.xyz; vLocal = aPos; vNormal = aNormal; vAxis = aAxis; vPartsA = aPartsA; vPartsB = aPartsB; vSpot = aSpot; vWrap = aWrap;
    gl_ClipDistance[0] = uAboveOnly > 0.5 ? vPos.y + 0.02 : 1.0; gl_Position = uViewProj * vec4(vPos, 1.0);
}
