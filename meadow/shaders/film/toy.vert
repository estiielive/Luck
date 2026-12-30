// animals and things of the film (film/toys.cpp)
#include "common.glsl"
invariant gl_Position;
uniform float uAboveOnly; uniform vec4 uBones[48];
layout(location = 0) in vec3 aPos; layout(location = 1) in vec3 aNormal; layout(location = 2) in vec3 aColor; layout(location = 3) in vec3 aSpot; layout(location = 4) in vec4 aBone; layout(location = 5) in vec4 aWeight;
out vec3 vPos, vLocal, vNormal, vLocalN, vColor, vSpot;   // vSpot: material, openness, thickness
void main() {
    vec4 x = vec4(0.0), y = vec4(0.0), z = vec4(0.0), w = aWeight / max(dot(aWeight, vec4(1.0)), 1.0); for (int k = 0; k < 4; k++) { int b = int(aBone[k] + 0.5) * 3; x += uBones[b] * w[k]; y += uBones[b + 1] * w[k]; z += uBones[b + 2] * w[k]; }
    vec4 p = vec4(aPos, 1.0); vPos = vec3(dot(x, p), dot(y, p), dot(z, p)); vNormal = normalize(vec3(dot(x.xyz, aNormal), dot(y.xyz, aNormal), dot(z.xyz, aNormal))); vLocal = aPos; vLocalN = aNormal; vColor = aColor; vSpot = aSpot;
    gl_ClipDistance[0] = uAboveOnly > 0.5 ? vPos.y + 0.02 : 1.0; gl_Position = uViewProj * vec4(vPos, 1.0);
}
