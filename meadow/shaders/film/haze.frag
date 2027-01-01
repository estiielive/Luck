// Lays the fog, worked out at half size, over the picture. Each point takes it from those neighbours that are as far away as itself, so no edge gets a halo.
in vec2 vScreen; out vec4 oColor; uniform sampler2D uPicture, uDepth, uHaze; uniform int uPart; uniform vec4 uLens;
float metres(float d) { d = d * 2.0 - 1.0; return 2.0 * uLens.z * uLens.w / (uLens.w + uLens.z - d * (uLens.w - uLens.z)); }
void main() {
    ivec2 at = ivec2(gl_FragCoord.xy), in_ = ivec2(uPart & 1, (uPart >> 1) & 1), top = textureSize(uHaze, 0) - 1; vec4 picture = texelFetch(uPicture, at, 0), sum = vec4(0.0); float z = metres(texelFetch(uDepth, at, 0).r), all = 0.0; vec2 p = (vec2(at - in_)) * 0.5, f = fract(p); ivec2 c = ivec2(floor(p));
    for (int k = 0; k < 4; k++) { ivec2 o = ivec2(k & 1, k >> 1), q = clamp(c + o, ivec2(0), top); float d = metres(texelFetch(uDepth, q * 2 + in_, 0).r), w = ((o.x == 1 ? f.x : 1.0 - f.x) * (o.y == 1 ? f.y : 1.0 - f.y) + 0.02) / (0.004 + abs(d - z) / z); sum += texelFetch(uHaze, q, 0) * w; all += w; }
    sum /= all; oColor = vec4(picture.rgb * sum.a + sum.rgb, picture.a < 0.0 ? picture.a : picture.a * sum.a);
}
