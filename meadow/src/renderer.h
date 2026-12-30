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
    void draw(const Camera& cam, int step, float time, vec2 jitter = {});   // the picture ends up in `finalTexture`
    void show(GLuint framebuffer, int width, int height);                    // copies it to the window
    GLuint finalTexture = 0; int width = 0, height = 0;

private:
    enum Kind { MeshKind, GrassKind, LeafKind, FarKind };
    enum Pass { Main };
    struct Batch { Kind kind; int material; GLuint vao; int count, instances; bool shadow; int fromStep; int rows; };
    struct Target { GLuint fbo = 0, color = 0, depth = 0; int w = 0, h = 0; };
    void addMesh(const Mesh& m, int material);
    void drawBatches(Pass pass, const mat4& viewProj);
    void fullscreen();
    void setCommon(const Program& p);
    Target makeTarget(int w, int h, GLenum format, bool depth, bool smooth = true);

    std::vector<Batch> batches; std::map<int, Program> programs; Program sky, water, finish, copy;
    Textures tex; GLuint empty = 0, waterVao = 0;
    Target opaque, combined, last; GLuint msFbo = 0, msColor = 0, msDepth = 0; int samples = 1;
    // of the frame being drawn
    Camera cam; int step = 0; float time = 0; mat4 viewProj, invViewProj; std::vector<vec3> lamps; vec3 heroPos; float heroTurn;
};
extern const vec3 sunDir;
