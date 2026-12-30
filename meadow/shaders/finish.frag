// From light to screen colours.
#include "common.glsl"
in vec2 vScreen; out vec4 oColor; uniform sampler2D uPicture, uBloom;
void main() {
    vec3 c = texture(uPicture, vScreen).rgb; if (uStep >= 7) c += texture(uBloom, vScreen).rgb * 0.13;
    oColor = vec4(pow(clamp(c, 0.0, 1.0), vec3(1.0 / 2.2)), 1.0);
}
