// smooths the ambient occlusion without running over edges
#include "common.glsl"
in vec2 vScreen; out vec4 oColor; uniform sampler2D uAO, uDepth; uniform vec2 uAxis; uniform vec4 uLens;
float metres(vec2 uv) { float d = texture(uDepth, uv).r * 2.0 - 1.0; return 2.0 * uLens.z * uLens.w / (uLens.w + uLens.z - d * (uLens.w - uLens.z)); }
void main() { float z = metres(vScreen), sum = 0.0, all = 0.0; for (int i = -3; i <= 3; i++) { vec2 q = vScreen + uAxis * float(i) / uSize; float w = exp(-float(i * i) * 0.13) * max(0.0, 1.0 - abs(metres(q) - z) * 14.0 / (0.5 + z * 0.4)); sum += texture(uAO, q).r * w; all += w; } oColor = vec4(all > 0.0 ? sum / all : 1.0); }
