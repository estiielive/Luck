// Where was this corner one drawing ago, and (FORWARD) where will it be in the next one? The sums are exactly those of hero.vert, so that both cover the same points.
invariant gl_Position;
uniform mat4 uViewProj, uNow, uPast; uniform vec4 uBones[63], uBefore[63];
layout(location = 0) in vec3 aPos; layout(location = 7) in vec4 aBone; layout(location = 8) in vec4 aWeight;
out vec4 vNow, vPast;
#ifdef FORWARD
uniform mat4 uNext; uniform vec4 uAfter[63]; out vec4 vNext;
#endif
void main() {
    vec4 x, y, z, now, at, w = aWeight / (aWeight.x + aWeight.y + aWeight.z + aWeight.w), p = vec4(aPos, 1.0);
    x = vec4(0.0); y = vec4(0.0); z = vec4(0.0); for (int k = 0; k < 4; k++) { int b = int(aBone[k] + 0.5) * 3; x += uBones[b] * w[k]; y += uBones[b + 1] * w[k]; z += uBones[b + 2] * w[k]; } now = vec4(dot(x, p), dot(y, p), dot(z, p), 1.0);
    vNow = uNow * now; vec3 vPos = now.xyz; gl_Position = uViewProj * vec4(vPos, 1.0);
    x = vec4(0.0); y = vec4(0.0); z = vec4(0.0); for (int k = 0; k < 4; k++) { int b = int(aBone[k] + 0.5) * 3; x += uBefore[b] * w[k]; y += uBefore[b + 1] * w[k]; z += uBefore[b + 2] * w[k]; } at = vec4(dot(x, p), dot(y, p), dot(z, p), 1.0);
    vPast = uPast * at;
#ifdef FORWARD
    x = vec4(0.0); y = vec4(0.0); z = vec4(0.0); for (int k = 0; k < 4; k++) { int b = int(aBone[k] + 0.5) * 3; x += uAfter[b] * w[k]; y += uAfter[b + 1] * w[k]; z += uAfter[b + 2] * w[k]; } at = vec4(dot(x, p), dot(y, p), dot(z, p), 1.0);
    vNext = uNext * at;
#endif
}
