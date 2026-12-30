#pragma once
#include <map>
#include <string>
#include "gl.h"
#include "textures.h"
#include "world.h"

struct Camera { vec3 eye, target; float fovY = 40; };  // degrees

// Draws the meadow. `step` says how many of the 12 effects are on: 0 = plain scene, 12 = everything.
class Renderer {
public:
    Renderer(const World& w, int width, int height, int antialias);
    void resize(int width, int height);
    // Draws one picture into `finalTexture`. part > 0: another version of the same moment, shifted by less than a pixel (for smooth stills).
    void draw(const Camera& cam, int step, float time, vec2 jitter = {}, int part = 0);
    void show(GLuint framebuffer, int width, int height);                    // copies it to the window
    void read(uint8_t* rgba);                                                // the picture as plain numbers
    GLuint finalTexture = 0; int width = 0, height = 0;

    const Camera* shadowCamera = nullptr; bool snapShadows = true;   // only for the shadow test

private:
    enum Kind { MeshKind, GrassKind, LeafKind, FarKind };
    enum Pass { Main, ShadowPass };   // ShadowPass writes depth only
    struct Batch { Kind kind; int material; GLuint vao; int count, instances; int firstCascade, lastCascade; int fromStep; int rows; };
    struct Target { GLuint fbo = 0, color = 0, depth = 0; int w = 0, h = 0; };
    void addMesh(const Mesh& m, int material);
    void drawBatches(Pass pass, const mat4& viewProj, bool shadowMap = false);
    void drawShadows();
    void drawMirror();
    void drawBloom(const Target& from);
    void drawFog(const Target& from, const Target& to);
    void fullscreen();
    void setCommon(const Program& p);
    Target makeTarget(int w, int h, GLenum format, bool depth, bool smooth = true);

    std::vector<Batch> batches; std::map<int, Program> programs; Program fog, bloomDown, bloomUp, ao, aoBlur, sky, water, finish, copy;
    Textures tex; GLuint white = 0, empty = 0, waterVao = 0;
    Target before, aoA, aoB, mirror, mirrorFog, fogged, bloom[6], opaque, combined, last; GLuint msFbo = 0, msColor = 0, msDepth = 0; int samples = 1;
    static constexpr int shadowSize = 2048, cascades = 4; GLuint shadowTex = 0, shadowFbo[cascades] = {}, rawSampler = 0; mat4 cascade[cascades]; vec3 cascadeInfo[cascades]; int shadowLayer = 0; bool inMirror = false;
    // of the frame being drawn
    Camera cam; vec4 lens; int step = 0, part = 0; float time = 0; mat4 viewProj, invViewProj; std::vector<vec3> lamps; vec3 heroPos; float heroTurn;
};
extern const vec3 sunDir;
