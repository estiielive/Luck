#include "common.glsl"
out vec3 vPos;
void main() { vec2 p = vec2[6](vec2(-1, -1), vec2(1, -1), vec2(1, 1), vec2(-1, -1), vec2(1, 1), vec2(-1, 1))[gl_VertexID]; vPos = vec3(p.x * 400.0, 0.0, p.y * 400.0); gl_Position = uViewProj * vec4(vPos, 1.0); }
