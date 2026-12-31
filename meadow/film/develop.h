// The darkroom: turns the drawings of the film camera (stage.cpp) into finished 4K pictures, without the graphics card.
//   grow     every drawing sees the scene from a slightly different spot inside each pixel; what earlier drawings have seen is moved to
//            where it is now and added up (the same idea as shaders/film/grow.frag). A 1920 x 1080 drawing becomes a sharp 3840 x 2160 picture
//   between  a picture between the last two, from the exact movement of everything: 20 or 30 drawings per second become 60 pictures
//   finish   motion blur along that movement, sharpening, glow, colours, film curve, letters, and the format the video encoder wants
// Written for processors with AVX2 (almost all since 2013). Elsewhere works() says no, and the film can still be made the plain way.
#pragma once
#include <cstdint>
#include <vector>
#include "math3d.h"

struct Look { vec4 grade, edge; float sharpen = .3f, shutter = .8f; int number = 0; };       // grade, edge: as in finish.frag. shutter: how long it is open, as a share of the time between two pictures
struct Overlay { const uint8_t* px; int w, h; float x, y, wide, high, alpha; };                // letters: a picture (RGBA) with its middle at x, y, in pixels of the finished frame from the top left

class Develop {
public:
    Develop(int outWidth, int outHeight, int width, int height); static bool works();
    std::vector<uint16_t> color, move; std::vector<float> depth;      // one drawing, as the graphics driver hands it over: colours and movement as half floats, bottom row first
    void grow(const mat4& now, const mat4& past, vec2 jitter, bool restart, float nearest, float farthest);   // now, past: camera of this drawing and of the one before
    void between(float t);                     // t: 0 = the older of the last two pictures, 1 = the newer
    void finish(bool half, float steps, const Look& look, const std::vector<Overlay>& over);                   // half: the picture made by between(). steps: how many pictures lie from one drawing to the next
    const std::vector<uint8_t>& film() const { return yuv; }          // the finished frame as YUV 4:2:0, BT.709
    void rgba(uint8_t* to) const;                                      // the same as RGBA, bottom row first

private: int age = 0;   // drawings since the last cut
   
    struct Field { std::vector<float> x, y, z; void size(size_t n) { x.resize(n); y.resize(n); z.resize(n); } };   // per point of the drawing: movement in pixels of the finished frame, distance in metres
    struct Picture { std::vector<int16_t> px; Field own, seen; std::vector<float> goX, goY, raw, rim; mat4 camera; vec2 jitter; bool alone = true; };   // px: brightness, two colour differences, glow. own: this point. go: how far it will move until the next drawing (people and things). seen: the nearest thing around it. rim: the nearest distance within two points. raw: depth as drawn, below 0 for people and things
    const int W, H, w, h; Picture pic[2]; int now = 0; std::vector<int16_t> mid, work; Field seenMid; std::vector<uint8_t> spoilt; std::vector<float> lendX, lendY, shareA, shareB, splatZ[2]; std::vector<int32_t> splatI[2], nearI[2]; float zn = .05f, zf = 900;
    std::vector<uint8_t> yuv; std::vector<float> glow[6][3], full[3], noise, tmp; int gw[6], gh[6];
    void nearest(const float* z, int32_t* index); const int16_t* smear(const int16_t* from, const Field& f, float k); void shine(const int16_t* from);
};
