// the moving surface of the river: two layers of ripples that drift with the stream. Returns the slope of the water.
float rippleHeight(vec2 p) { return texture(uNoise, p * vec2(0.115, 0.085) + uTime * vec2(0.004, -0.021)).r * 0.70 + texture(uNoise, p * vec2(0.31, 0.24) + uTime * vec2(-0.013, -0.034)).b * 0.10; }
vec2 rippleSlope(vec2 p, float away) { float e = 0.09 + away * 0.008, h = rippleHeight(p); vec2 s = vec2(rippleHeight(p + vec2(e, 0)) - h, rippleHeight(p + vec2(0, e)) - h) / e * 0.062 / (1.0 + away * 0.03);
#ifdef FILM
    s *= 1.0 - uCalm;
#endif
    return s; }
