// where was this corner one frame ago?
uniform mat4 uViewProj, uNow, uPast; uniform vec4 uBones[63], uBefore[63];
layout(location = 0) in vec3 aPos; layout(location = 7) in vec4 aBone; layout(location = 8) in vec4 aWeight;
out vec4 vNow, vPast;
void main() {
    vec4 w = aWeight / max(dot(aWeight, vec4(1.0)), 1.0), p = vec4(aPos, 1.0), a = vec4(0.0, 0.0, 0.0, 1.0), b = a;
    for (int k = 0; k < 4; k++) { int i = int(aBone[k] + 0.5) * 3; a.xyz += vec3(dot(uBones[i], p), dot(uBones[i + 1], p), dot(uBones[i + 2], p)) * w[k]; b.xyz += vec3(dot(uBefore[i], p), dot(uBefore[i + 1], p), dot(uBefore[i + 2], p)) * w[k]; }
    vNow = uNow * a; vPast = uPast * b; gl_Position = uViewProj * a;
}
