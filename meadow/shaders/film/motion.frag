// How far has this point moved on the picture since the drawing before (xy), and how far will it move until the next one (zw, only for the 4K film)?
in vec4 vNow, vPast; out vec4 oMove;
#ifdef FORWARD
in vec4 vNext;
void main() { vec2 now = vNow.xy / vNow.w; oMove = vec4(now - vPast.xy / vPast.w, vNext.xy / vNext.w - now) * 0.5; }
#else
void main() { oMove = vec4((vNow.xy / vNow.w - vPast.xy / vPast.w) * 0.5, 1.0, 1.0); }
#endif
