// How large does the largest out-of-focus disc get near here? One point for every 8 x 8 of the picture. First pass: inside the block, second: as far around as discs can reach
in vec2 vScreen; out vec4 oColor; uniform sampler2D uDepth, uBlocks; uniform vec4 uLens; uniform vec3 uFocus; uniform int uReach;
float disc(float d) { d = d * 2.0 - 1.0; float z = 2.0 * uLens.z * uLens.w / (uLens.w + uLens.z - d * (uLens.w - uLens.z)), off = abs(1.0 / max(z, 0.05) - 1.0 / uFocus.x) * uFocus.x; return min(max(off - uFocus.z, 0.0) * uFocus.y, uFocus.y * 1.5); }
void main() {
    float most = 0.0; ivec2 at = ivec2(gl_FragCoord.xy), top = textureSize(uBlocks, 0) - 1;
    if (uReach == 0) { ivec2 end = textureSize(uDepth, 0) - 1; float near_ = 1.0, far = 0.0; for (int y = 0; y < 8; y++) for (int x = 0; x < 8; x++) { float d = texelFetch(uDepth, min(at * 8 + ivec2(x, y), end), 0).r; near_ = min(near_, d); far = max(far, d); } most = max(disc(near_), disc(far)); }   // the size grows on both sides of the focus, so the nearest and the furthest point are enough
    else for (int y = -uReach; y <= uReach; y++) for (int x = -uReach; x <= uReach; x++) most = max(most, texelFetch(uBlocks, clamp(at + ivec2(x, y), ivec2(0), top), 0).r);
    oColor = vec4(most);
}
