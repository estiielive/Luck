in vec2 vUV; out vec4 oColor; uniform sampler2D uPicture; uniform float uAlpha;
void main() { vec4 t = texture(uPicture, vUV); oColor = vec4(t.rgb, t.a * uAlpha); }
