// shared by every shader: the frame's settings, the sky and the wind
uniform int uStep;            // how many of the 12 effects are on
uniform float uTime;
uniform vec3 uSun, uEye;      // direction to the sun, camera position
uniform mat4 uViewProj, uInvViewProj;
uniform vec2 uSize;
uniform sampler2D uNoise;     // four soft clouds in r, g, b, a

#ifdef FILM                   // the film can change the light, still the water and stop the wind
uniform vec3 uSunColor, uSkyTint; uniform float uCalm, uWind, uLampPower, uFill; uniform int uFrame;   // uFill: a soft reflector next to the camera, for faces against the sun
#define SUN_COLOR uSunColor
float speckle(vec2 p, int n) { return fract(52.9829189 * fract(dot(p + float(n % 64) * 5.588238, vec2(0.06711056, 0.00583715)))); }   // even noise that differs from frame to frame; the frames are averaged later
#else
const vec3 SUN_COLOR = vec3(4.30, 2.80, 1.50), uSkyTint = vec3(1.0); const float uWind = 1.0, uLampPower = 1.0, uFill = 0.0;
#endif
float saturate(float x) { return clamp(x, 0.0, 1.0); }

// colour of the open sky in a direction, without clouds
vec3 skyColor(vec3 d) {
    float up = max(d.y, 0.0), toSun = max(dot(d, uSun), 0.0), side = dot(normalize(d.xz + 1e-5), normalize(uSun.xz)) * 0.5 + 0.5;
    vec3 horizon = mix(vec3(0.50, 0.56, 0.68), vec3(1.02, 0.70, 0.44), side * side), high = mix(vec3(0.13, 0.27, 0.56), vec3(0.24, 0.36, 0.58), side);
    vec3 c = mix(horizon, high, 1.0 - exp(-up * 4.2)); c += vec3(1.0, 0.52, 0.20) * (pow(toSun, 9.0) * 0.32 + pow(toSun, 70.0) * 0.55); return c * uSkyTint;
}
vec2 windAt(vec2 p) { return vec2(sin(uTime * 1.3 + p.x * 0.55 + p.y * 0.31) + 0.5 * sin(uTime * 2.7 + p.x * 1.7 - p.y * 1.1), sin(uTime * 1.1 + p.y * 0.62 + 1.3) * 0.6) * 0.5 * uWind; }
