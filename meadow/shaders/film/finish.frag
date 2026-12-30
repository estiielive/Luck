// From light to screen colours: a little sharpening, glow (step 7), the mood of the scene, film curve (step 12), dark corners and grain.
in vec2 vScreen; out vec4 oColor; uniform sampler2D uPicture, uBloom; uniform vec2 uTexel; uniform vec4 uGrade, uEdge; uniform int uFrame;   // uGrade: brightness, colour, warmth, contrast. uEdge: dark corners, to black, to white, grain
vec3 aces(vec3 c) {
    const mat3 into = mat3(0.59719, 0.07600, 0.02840, 0.35458, 0.90834, 0.13383, 0.04823, 0.01566, 0.83777), back = mat3(1.60475, -0.10208, -0.00327, -0.53108, 1.10813, -0.07276, -0.07367, -0.00605, 1.07602);
    c = into * c; c = (c * (c + 0.0245786) - 0.000090537) / (c * (0.983729 * c + 0.4329510) + 0.238081); return clamp(back * c, 0.0, 1.0);
}
void main() {
    vec3 c = texture(uPicture, vScreen).rgb, a = texture(uPicture, vScreen + vec2(uTexel.x, 0)).rgb, b = texture(uPicture, vScreen - vec2(uTexel.x, 0)).rgb, d = texture(uPicture, vScreen + vec2(0, uTexel.y)).rgb, e = texture(uPicture, vScreen - vec2(0, uTexel.y)).rgb;
    vec3 lo = min(c, min(min(a, b), min(d, e))), hi = max(c, max(max(a, b), max(d, e))); c = clamp(c + (c * 4.0 - a - b - d - e) * 0.16, lo, hi); c += texture(uBloom, vScreen).rgb * 0.13;
    vec2 q = (vScreen - 0.5) * vec2(1.0, 0.86); c *= 1.0 - uEdge.x * smoothstep(0.10, 0.52, dot(q, q) * 1.6);
    float grey = dot(c, vec3(0.2126, 0.7152, 0.0722)); c = max(mix(vec3(grey), c, 1.36 * uGrade.y), 0.0); c *= mix(vec3(0.86, 1.0, 1.20), vec3(1.16, 1.0, 0.82), uGrade.z * 0.5 + 0.5); c = aces(c * vec3(1.03, 1.0, 0.95) * 1.45 * uGrade.x); c = pow(c, vec3(1.0 / 2.2));
    c = mix(c, c * c * (3.0 - 2.0 * c), uGrade.w); float g = fract(sin(dot(gl_FragCoord.xy + float(uFrame % 97) * 17.3, vec2(12.9898, 78.233))) * 43758.5453) - 0.5; c += g * uEdge.w * (1.0 - abs(grey - 0.5) * 0.5); c = mix(mix(c, vec3(0.0), uEdge.y), vec3(1.0), uEdge.z); oColor = vec4(c, 1.0);
}
