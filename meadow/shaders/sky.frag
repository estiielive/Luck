#include "common.glsl"
#include "clouds.glsl"
in vec2 vScreen; out vec4 oColor;
void main() { vec4 a = uInvViewProj * vec4(vScreen * 2.0 - 1.0, 1.0, 1.0); oColor = vec4(skyWithClouds(normalize(a.xyz / a.w - uEye)), 0.0); }
