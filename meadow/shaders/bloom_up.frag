// Step 7. Bloom, second half: grow the small pictures back and add them up, softly.
in vec2 vScreen; out vec4 oColor; uniform sampler2D uPicture; uniform vec2 uTexel; uniform float uShare;
void main() { vec3 s = vec3(0.0); for (int y = -1; y <= 1; y++) for (int x = -1; x <= 1; x++) s += texture(uPicture, vScreen + vec2(x, y) * uTexel).rgb * float((2 - abs(x)) * (2 - abs(y))); oColor = vec4(s / 16.0 * uShare, 1.0); }
