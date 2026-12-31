#include "common.glsl"
invariant gl_Position;
uniform float uAboveOnly;     // 1 while the river's mirror image is drawn: nothing under water
layout(location = 0) in vec4 aRoot;   // place, height
layout(location = 1) in vec4 aShape;  // turn, bend, hue, width
uniform int uRows;
#ifdef FILM
uniform float uWide;     // fewer blades far away, each a little wider
#else
const float uWide = 1.0;
#endif
out vec3 vPos, vNormal; out vec2 vUV, vExtra; out vec4 vColor;
#ifdef MOTION             // where was this corner one drawing ago? (film/motion.frag)
uniform mat4 uNow, uPast, uNext; uniform float uTimeBefore, uTimeNext; out vec4 vNow, vPast, vNext;
#endif
void main() {
    float t = float(gl_VertexID / 2) / float(uRows), side = float(gl_VertexID & 1) * 2.0 - 1.0; if (gl_VertexID == uRows * 2) { t = 1.0; side = 0.0; }
    vec3 across = vec3(cos(aShape.x), 0, sin(aShape.x)), ahead = vec3(-across.z, 0, across.x); float h = aRoot.w, bend = aShape.y; vec2 w = windAt(aRoot.xz) * 0.10 * h;
    vec3 lean = ahead * bend * h * 0.75 + vec3(w.x, 0, w.y); vec3 p = aRoot.xyz + vec3(0, h * t * (1.0 - 0.28 * bend * t), 0) + lean * t * t; float wide = uWide * aShape.w * (1.0 - pow(t, 2.4) * 0.92);
    vec3 dir = normalize(vec3(0, h * (1.0 - 0.56 * bend * t), 0) + lean * 2.0 * t), face = normalize(cross(across, dir)); vPos = p + across * side * wide; vNormal = normalize(face + across * side * 0.55); vUV = vec2(side, t); vExtra = vec2(h, 0); vColor = vec4(aShape.z, 0, 0, 1);
#ifdef MOTION
    { vec2 b = windAt(aRoot.xz, uTimeBefore) * 0.10 * h, c = windAt(aRoot.xz, uTimeNext) * 0.10 * h; vNext = uNext * vec4(vPos + vec3(c.x - w.x, 0, c.y - w.y) * t * t, 1.0); vNow = uNow * vec4(vPos, 1.0); vPast = uPast * vec4(vPos + vec3(b.x - w.x, 0, b.y - w.y) * t * t, 1.0); }
#endif
    gl_ClipDistance[0] = uAboveOnly > 0.5 ? vPos.y + 0.02 : 1.0; gl_Position = uViewProj * vec4(vPos, 1.0);
}
