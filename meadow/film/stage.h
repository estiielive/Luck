// The film camera. Plays "shot files" written by film/director.py: people that move, animals, things, flying leaves, a moving camera.
// Same meadow, same 12 steps as src/renderer.cpp, but made for many pictures: what stands still is drawn once and kept, what
// is out of sight is skipped, and every picture builds on the ones before it, so a half-size drawing becomes a sharp full-size frame.
#pragma once
#include <map>
#include <string>
#include "gl.h"
#include "textures.h"
#include "toys.h"
#include "world.h"

// One frame's settings. The order must match FRAME in film/director.py
struct Moment {
    vec3 eye, target; float roll, fov, focus, blur;                  // blur: how large out-of-focus spots get, in % of the picture's height
    float time, calm, bare, fog, fogFrom, exposure, colour, warmth, vignette, black, white, grain;   // calm: 0 = ripples as usual, 1 = a flat mirror. bare: share of the leaves that is gone
    vec3 near_; float nearSize;                                       // the ball that gets the sharp shadow map
    vec3 sun, sunColor, skyTint; float lamp, river, wind, contrast, focusWide, spare;
};
struct Shot {
    struct Thing { int mesh, bones; }; struct Rope { int points; float radius; vec3 color; bool moves; std::vector<float> still; }; struct Leaves { int count; bool moves; std::vector<float> still; };
    struct Sign { int w, h; bool ground; float corner[12]; std::vector<uint8_t> px; }; struct Card { int w, h; std::vector<uint8_t> px; };   // Sign: a picture on the ground or a wall. Card: a picture laid over the frame
    int frames = 0, stride = 0; std::vector<int> people; std::vector<Thing> things; std::vector<Rope> ropes; std::vector<Leaves> leaves; std::vector<Sign> signs; std::vector<Card> cards; std::vector<float> data;
    static Shot load(const std::string& file, const std::vector<ToyMesh>& toys);
};

struct Planes { vec4 p[6]; };

class Stage {
public:
    Stage(const World& w, int outWidth, int outHeight, int width, int height);
    void begin(const Shot& s);
    void draw(int frame, bool first);          // first: the shot starts here, nothing to build on
    void warm(int frame, int n);                // the same moment again, shifted a little: gives the first frame of a shot its sharpness
    void read(uint8_t* rgba); const int outW, outH; const std::vector<ToyMesh>& toys() const { return toyMeshes; }

private:
    enum Kind { Solid, GrassKind, LeafKind, FarKind, PersonKind, ToyKind, Kinds }; enum Pass { Main, DepthOnly };
    vec4 waterBox; std::vector<float> depths;   // the part of the picture where the river can be seen: left, bottom, right, top, 0 to 1
    static constexpr int Levels = 4, SolidLevels = 6;
    struct Chunk { vec3 mid; float r; int first, count; };
    struct Flock { Kind kind; int material; GLuint vao, vbo; int stride; std::vector<int> sizes; int slot; int vertices, rows; std::vector<Chunk> chunks; };
    struct Body { GLuint vao = 0; int count = 0; std::vector<Chunk> chunks; int first[Levels] = {}, size[Levels] = {}; vec3 mid; float r = 0; std::vector<Chunk> simple[SolidLevels]; };   // chunks: patches of a big mesh. first, size: the same figure with fewer and fewer triangles
    struct Target { GLuint fbo = 0, color = 0, depth = 0; int w = 0, h = 0; };
    struct View { mat4 vp; vec3 eye; float reach = 1e9f, grass = 1; int cascade = -1, texel = 0; bool leaves = true, part = false; };   // grass: share of the blades that is drawn
    Target makeTarget(int w, int h, GLenum format, bool depth, bool smooth = true); void full(); void common(const Program& p); void surfaces(const Program& p, bool person);
    void addSolid(const Mesh& m, int material); void addFlock(Kind k, int material, const float* data, size_t n, std::vector<int> sizes, int vertices, int rows, float cell, const Mesh* shape = nullptr);
    void world(Pass pass, const View& v); void actors(Pass pass, const View& v); void drawFigure(int figure, const float* bones, const View& v); void drawToy(int mesh, const float* bones, const View& v, const Planes& seen); float finest(vec3 mid, float r, const View& v) const; bool findWater(); void instance(const Flock& f, int first); void shadows(); void mirrorPass(); void eyesPass(); void fogPass(const Target& from, const Target& to); void signsPass(); void motionPass(); void scene(); void finish();
    const float* person(int frame, int i) const; const float* thing(int frame, int i) const; const float* loose(int frame) const;

    std::vector<Body> solids; std::vector<int> solidMaterial; std::vector<vec4> solidBall; std::vector<Flock> flocks; Body figures[int(Figure::Count)]; std::vector<Body> toyBody; std::vector<ToyMesh> toyMeshes; std::map<int, Program> programs; Program motion[2], fog, down, up, ao, aoBlur, sky, water, blurP, grow, finishP, sign, card;
    Textures tex; GLuint white = 0, empty = 0, looseVao = 0, looseVbo = 0, ropeVao = 0, ropeVbo[2] = {}; int ropeCount = 0; std::vector<GLuint> signTex, cardTex; GLuint signVao = 0, signVbo = 0; std::vector<int> signFirst; int signCount = 0;
    Target sceneT, behind, mirror, mirrorFog, fogged, blurred, aoA, aoB, move, past[2], bloom[6], last, eyes; int now = 0, w, h, drawn = 0;
    static constexpr int shadowSize = 2048, layers = 5; GLuint shadowStill = 0, shadowTex = 0, fboStill[layers] = {}, fboShadow[layers] = {}, rawSampler = 0; mat4 cascade[layers]; vec3 cascadeInfo[layers]; vec3 keptMid[layers]; float keptR[layers] = {}; bool kept[layers] = {};
    const Shot* shot = nullptr; Moment m; int frame = 0; mat4 viewProj, plainViewProj, pastViewProj, invViewProj, invPlain; vec4 lens; vec2 jitter; std::vector<vec3> lamps; mat4 eyesView; int eyesAge = 0; bool inMirror = false, inEyes = false, restart = false;
};
