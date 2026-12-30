#include "common.glsl"
invariant gl_Position;
uniform float uAboveOnly;     // 1 while the river's mirror image is drawn: nothing under water
layout(location = 0) in vec3 aPos; layout(location = 1) in vec3 aNormal; layout(location = 2) in vec2 aUV; layout(location = 3) in vec4 aColor; layout(location = 4) in vec2 aExtra;
uniform vec4 uMove;           // the hero: place and turn
out vec3 vPos, vNormal; out vec2 vUV, vExtra; out vec4 vColor;
void main() {
    float c = cos(uMove.w), s = sin(uMove.w); mat3 turn = mat3(c, 0, -s, 0, 1, 0, s, 0, c); vPos = turn * aPos + uMove.xyz; vNormal = turn * aNormal; vUV = aUV; vExtra = aExtra; vColor = aColor;
    gl_ClipDistance[0] = uAboveOnly > 0.5 ? vPos.y + 0.02 : 1.0; gl_Position = uViewProj * vec4(vPos, 1.0);
}
