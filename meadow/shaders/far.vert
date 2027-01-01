#include "common.glsl"
invariant gl_Position;
uniform float uAboveOnly;     // 1 while the river's mirror image is drawn: nothing under water
layout(location = 0) in vec3 aPos; layout(location = 1) in vec3 aNormal; layout(location = 2) in vec4 aPlace; layout(location = 3) in float aHue;
uniform int uRows;            // 1 = pine
out vec3 vPos, vNormal; out vec2 vUV, vExtra; out vec4 vColor;
void main() { float a = aHue * 40.0, c = cos(a), s = sin(a); mat3 turn = mat3(c, 0, -s, 0, 1, 0, s, 0, c); vPos = turn * aPos * aPlace.w + aPlace.xyz; vNormal = turn * aNormal; vUV = aPos.xy; vExtra = vec2(uRows, 0); vColor = vec4(aHue, 0, 0, 1); gl_ClipDistance[0] = uAboveOnly > 0.5 ? vPos.y + 0.02 : 1.0; gl_Position = uViewProj * vec4(vPos, 1.0); }
