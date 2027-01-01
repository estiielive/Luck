// From light to screen colours.
#include "common.glsl"
in vec2 vScreen; out vec4 oColor; uniform sampler2D uPicture, uBloom; uniform int uHero;

// Step 12. ACES filmic tone mapping (the curve fitted by Stephen Hill). Bright light rolls off softly towards white
// the way film does, instead of being cut off, and dark tones keep their depth.
vec3 aces(vec3 c) {
    const mat3 into = mat3(0.59719, 0.07600, 0.02840, 0.35458, 0.90834, 0.13383, 0.04823, 0.01566, 0.83777), back = mat3(1.60475, -0.10208, -0.00327, -0.53108, 1.10813, -0.07276, -0.07367, -0.00605, 1.07602);
    c = into * c; c = (c * (c + 0.0245786) - 0.000090537) / (c * (0.983729 * c + 0.4329510) + 0.238081); return clamp(back * c, 0.0, 1.0);
}
void main() {
    vec4 p = texture(uPicture, vScreen); vec3 c = p.rgb; if (uStep >= 7) c += texture(uBloom, vScreen).rgb * 0.13;
    if (uStep >= 12 && !(p.a < -0.5 && uHero < 12)) { float grey = dot(c, vec3(0.2126, 0.7152, 0.0722)); c = max(mix(vec3(grey), c, 1.36), 0.0); c = aces(c * vec3(1.03, 1.0, 0.95) * 1.45); } else c = clamp(c, 0.0, 1.0);
    oColor = vec4(pow(c, vec3(1.0 / 2.2)), 1.0);
}
