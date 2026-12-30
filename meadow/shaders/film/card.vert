uniform vec4 uPlace; out vec2 vUV;   // middle and size, as shares of the frame, from the top left
void main() { vec2 c = vec2[6](vec2(0, 0), vec2(1, 0), vec2(1, 1), vec2(0, 0), vec2(1, 1), vec2(0, 1))[gl_VertexID]; vUV = c; vec2 p = uPlace.xy + (c - 0.5) * uPlace.zw; gl_Position = vec4(p.x * 2.0 - 1.0, 1.0 - p.y * 2.0, 0.0, 1.0); }
