// From light to screen colours.
#include "common.glsl"
in vec2 vScreen; out vec4 oColor; uniform sampler2D uPicture;
void main() { vec3 c = texture(uPicture, vScreen).rgb; oColor = vec4(pow(clamp(c, 0.0, 1.0), vec3(1.0 / 2.2)), 1.0); }
