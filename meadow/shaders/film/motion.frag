in vec4 vNow, vPast; out vec4 oMove;
void main() { oMove = vec4((vNow.xy / vNow.w - vPast.xy / vPast.w) * 0.5, 1.0, 1.0); }
