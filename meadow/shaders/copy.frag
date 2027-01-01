in vec2 vScreen; out vec4 oColor; uniform sampler2D uPicture; uniform float uScale;
void main() { oColor = texture(uPicture, vScreen) * uScale; }
