#include "renderer.h"
#include <cstddef>
#include <cstdio>
#include <cstdlib>

// The sun stands low on the left, in front of the camera: long shadows, and light that shines through leaves and grass.
const vec3 sunDir = normalize({-.66f, .345f, -.67f});

namespace {
// must match the numbers in shaders/scene.frag
enum { Ground, Paving, Masonry, Stone, Bark, Iron, Glass, Hero, Grass, LeafMat, FarTreeMat };
}

Renderer::Renderer(const World& w, int width_, int height_, int antialias) : samples(antialias), lamps(w.lamps), heroPos(w.heroPos), heroTurn(w.heroTurn) {
    glEnable(GL_DEPTH_TEST); glDepthFunc(GL_LEQUAL); glGenVertexArrays(1, &empty); tex = makeTextures();
    addMesh(w.ground, Ground); addMesh(w.paving, Paving); addMesh(w.masonry, Masonry); addMesh(w.stone, Stone); addMesh(w.bark, Bark); addMesh(w.iron, Iron); addMesh(w.glass, Glass); addMesh(w.hero, Hero);
    // things that are drawn thousands of times: one small shape, a long list of places
    auto instances = [&](Kind kind, int material, const void* data, size_t n, size_t stride, std::vector<int> sizes, int count, int rows, int fromStep, const Mesh* shape = nullptr) {
        GLuint vao, b[3]; glGenVertexArrays(1, &vao); glBindVertexArray(vao); glGenBuffers(3, b); int slot = 0;
        if (shape) { glBindBuffer(GL_ARRAY_BUFFER, b[1]); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(shape->v.size() * sizeof(Vertex)), shape->v.data(), GL_STATIC_DRAW); for (size_t off : {offsetof(Vertex, pos), offsetof(Vertex, normal)}) { glEnableVertexAttribArray(slot); glVertexAttribPointer(slot++, 3, GL_FLOAT, GL_FALSE, sizeof(Vertex), (void*)off); } glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[2]); glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(shape->i.size() * 4), shape->i.data(), GL_STATIC_DRAW); count = int(shape->i.size()); }
        glBindBuffer(GL_ARRAY_BUFFER, b[0]); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(n * stride), data, GL_STATIC_DRAW); size_t off = 0; for (int s : sizes) { glEnableVertexAttribArray(slot); glVertexAttribPointer(slot, s, GL_FLOAT, GL_FALSE, GLsizei(stride), (void*)off); glVertexAttribDivisor(slot++, 1); off += s * 4; }
        batches.push_back({kind, material, vao, count, int(n), kind != FarKind, fromStep, rows});
    };
    instances(GrassKind, Grass, w.grassNear.data(), w.grassNear.size(), sizeof(Blade), {4, 4}, 11, 5, 0); instances(GrassKind, Grass, w.grassFar.data(), w.grassFar.size(), sizeof(Blade), {4, 4}, 5, 2, 0); instances(GrassKind, Grass, w.grassOverPath.data(), w.grassOverPath.size(), sizeof(Blade), {4, 4}, 9, 4, 3);
    instances(LeafKind, LeafMat, w.leaves.data(), w.leaves.size(), sizeof(Leaf), {4, 4, 4}, 12, 0, 0); instances(FarKind, FarTreeMat, w.roundTrees.data(), w.roundTrees.size(), sizeof(FarTree), {4, 1}, 0, 0, 0, &w.roundTree); instances(FarKind, FarTreeMat, w.pineTrees.data(), w.pineTrees.size(), sizeof(FarTree), {4, 1}, 0, 1, 0, &w.pineTree);
    size_t t = 0; for (auto& b : batches) t += size_t(b.kind == GrassKind ? b.count - 2 : b.count / 3) * std::max(1, b.instances); std::printf("%.1f million triangles, %zu blades of grass, %zu leaves and petals\n", t / 1e6, w.grassNear.size() + w.grassFar.size() + w.grassOverPath.size(), w.leaves.size());

    const char* vert[] = {"mesh.vert", "grass.vert", "leaf.vert", "far.vert"};
    for (int k = 0; k < 4; k++) programs[Main * 4 + k].load(vert[k], "scene.frag");
    sky.load("full.vert", "sky.frag"); water.load("water.vert", "water.frag"); finish.load("full.vert", "finish.frag"); copy.load("full.vert", "copy.frag"); resize(width_, height_);
}

void Renderer::addMesh(const Mesh& m, int material) {
    GLuint vao, b[2]; glGenVertexArrays(1, &vao); glBindVertexArray(vao); glGenBuffers(2, b); glBindBuffer(GL_ARRAY_BUFFER, b[0]); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(m.v.size() * sizeof(Vertex)), m.v.data(), GL_STATIC_DRAW); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[1]); glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(m.i.size() * 4), m.i.data(), GL_STATIC_DRAW);
    auto attr = [](int i, int n, GLenum type, size_t off) { glEnableVertexAttribArray(i); glVertexAttribPointer(i, n, type, type == GL_UNSIGNED_BYTE, sizeof(Vertex), (void*)off); };
    attr(0, 3, GL_FLOAT, offsetof(Vertex, pos)); attr(1, 3, GL_FLOAT, offsetof(Vertex, normal)); attr(2, 2, GL_FLOAT, offsetof(Vertex, uv)); attr(3, 4, GL_UNSIGNED_BYTE, offsetof(Vertex, color)); attr(4, 2, GL_FLOAT, offsetof(Vertex, extra)); batches.push_back({MeshKind, material, vao, int(m.i.size()), 0, true, 0, 0});
}

Renderer::Target Renderer::makeTarget(int w, int h, GLenum format, bool depth, bool smooth) {
    Target t; t.w = w; t.h = h; glGenFramebuffers(1, &t.fbo); glBindFramebuffer(GL_FRAMEBUFFER, t.fbo);
    auto params = [](bool linear) { glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, linear ? GL_LINEAR : GL_NEAREST); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, linear ? GL_LINEAR : GL_NEAREST); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, GL_CLAMP_TO_EDGE); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, GL_CLAMP_TO_EDGE); };
    glGenTextures(1, &t.color); glBindTexture(GL_TEXTURE_2D, t.color); glTexImage2D(GL_TEXTURE_2D, 0, GLint(format), w, h, 0, GL_RGBA, GL_FLOAT, nullptr); params(smooth); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, t.color, 0);
    if (depth) { glGenTextures(1, &t.depth); glBindTexture(GL_TEXTURE_2D, t.depth); glTexImage2D(GL_TEXTURE_2D, 0, GL_DEPTH_COMPONENT32F, w, h, 0, GL_DEPTH_COMPONENT, GL_FLOAT, nullptr); params(false); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, t.depth, 0); }
    if (glCheckFramebufferStatus(GL_FRAMEBUFFER) != GL_FRAMEBUFFER_COMPLETE) { std::fprintf(stderr, "Could not create a %dx%d picture buffer\n", w, h); std::exit(1); } return t;
}

void Renderer::resize(int w, int h) {
    if (w == width && h == height) return;
    auto drop = [](Target& t) { if (!t.fbo) return; glDeleteFramebuffers(1, &t.fbo); glDeleteTextures(1, &t.color); if (t.depth) glDeleteTextures(1, &t.depth); t = {}; }; drop(opaque); drop(combined); drop(last); if (msFbo) { glDeleteFramebuffers(1, &msFbo); glDeleteRenderbuffers(1, &msColor); glDeleteRenderbuffers(1, &msDepth); }
    width = w; height = h; glGenFramebuffers(1, &msFbo); glBindFramebuffer(GL_FRAMEBUFFER, msFbo); int s = samples > 1 ? samples : 0;
    glGenRenderbuffers(1, &msColor); glBindRenderbuffer(GL_RENDERBUFFER, msColor); glRenderbufferStorageMultisample(GL_RENDERBUFFER, s, GL_RGBA16F, w, h); glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_RENDERBUFFER, msColor); glGenRenderbuffers(1, &msDepth); glBindRenderbuffer(GL_RENDERBUFFER, msDepth); glRenderbufferStorageMultisample(GL_RENDERBUFFER, s, GL_DEPTH_COMPONENT32F, w, h); glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_RENDERBUFFER, msDepth);
    opaque = makeTarget(w, h, GL_RGBA16F, true); combined = makeTarget(w, h, GL_RGBA16F, true); last = makeTarget(w, h, GL_RGBA16F, false); finalTexture = last.color;
}

void Renderer::fullscreen() { glBindVertexArray(empty); glDrawArrays(GL_TRIANGLES, 0, 3); }

void Renderer::setCommon(const Program& p) {
    p.use(); p.set("uStep", step); p.set("uTime", time); p.set("uSun", sunDir); p.set("uEye", cam.eye); p.set("uViewProj", viewProj); p.set("uInvViewProj", invViewProj); p.set("uSize", vec2{float(width), float(height)});
    float l[32 * 3] = {}; int n = std::min<int>(int(lamps.size()), 32); for (int i = 0; i < n; i++) { l[i * 3] = lamps[i].x; l[i * 3 + 1] = lamps[i].y; l[i * 3 + 2] = lamps[i].z; } glUniform3fv(p.loc("uLamps"), n, l); p.set("uLampCount", n); p.set("uNoise", 0); bindTexture(0, tex.noise);
}

void Renderer::drawBatches(Pass pass, const mat4& vp) {
    for (int kind = 0; kind < 4; kind++) {
        const Program& p = programs[pass * 4 + kind]; setCommon(p); p.set("uViewProj", vp);
        const Surface* s[] = {&tex.paving, &tex.masonry, &tex.rock, &tex.bark}; const char* names[] = {"uPaving", "uMasonry", "uRock", "uBark"}; const char* normals[] = {"uPavingN", "uMasonryN", "uRockN", "uBarkN"}; for (int i = 0; i < 4; i++) { bindTexture(1 + i, s[i]->map); p.set(names[i], 1 + i); bindTexture(5 + i, s[i]->normal); p.set(normals[i], 5 + i); }
        for (auto& b : batches) {
            if (b.kind != kind || step < b.fromStep) continue;
            glBindVertexArray(b.vao); p.set("uMat", b.material); p.set("uRows", b.rows); bool hero = b.material == Hero; p.set("uMove", hero ? vec4{heroPos.x, heroPos.y, heroPos.z, heroTurn} : vec4{});
            if (kind == MeshKind) glDrawElements(GL_TRIANGLES, b.count, GL_UNSIGNED_INT, nullptr); else if (kind == GrassKind) glDrawArraysInstanced(GL_TRIANGLE_STRIP, 0, b.count, b.instances); else if (kind == LeafKind) glDrawArraysInstanced(GL_TRIANGLES, 0, b.count, b.instances); else glDrawElementsInstanced(GL_TRIANGLES, b.count, GL_UNSIGNED_INT, nullptr, b.instances);
        }
    }
}

void Renderer::draw(const Camera& c, int step_, float time_, vec2 jitter) {
    cam = c; step = step_; time = time_; mat4 view = lookAt(cam.eye, cam.target, {0, 1, 0}), proj = perspective(cam.fovY * PI / 180, float(width) / height, .15f, 900); proj.at(0, 2) += jitter.x * 2 / width; proj.at(1, 2) += jitter.y * 2 / height; viewProj = proj * view; invViewProj = inverse(viewProj);
    // everything solid
    glBindFramebuffer(GL_FRAMEBUFFER, msFbo); glViewport(0, 0, width, height); glClearColor(0, 0, 0, 1); glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT); drawBatches(Main, viewProj);
    setCommon(sky); glDepthMask(GL_FALSE); fullscreen(); glDepthMask(GL_TRUE);
    auto resolve = [&](Target& t) { glBindFramebuffer(GL_READ_FRAMEBUFFER, msFbo); glBindFramebuffer(GL_DRAW_FRAMEBUFFER, t.fbo); glBlitFramebuffer(0, 0, width, height, 0, 0, width, height, GL_COLOR_BUFFER_BIT, GL_NEAREST); glBlitFramebuffer(0, 0, width, height, 0, 0, width, height, GL_DEPTH_BUFFER_BIT, GL_NEAREST); };
    // the river sees the solid picture behind it
    resolve(opaque); glBindFramebuffer(GL_FRAMEBUFFER, msFbo); setCommon(water); bindTexture(1, opaque.color); water.set("uBehind", 1); bindTexture(2, opaque.depth); water.set("uBehindDepth", 2); glBindVertexArray(empty); glDrawArrays(GL_TRIANGLES, 0, 6); resolve(combined);
    // finishing
    glDisable(GL_DEPTH_TEST); glBindFramebuffer(GL_FRAMEBUFFER, last.fbo); setCommon(finish); bindTexture(1, combined.color); finish.set("uPicture", 1); fullscreen(); glEnable(GL_DEPTH_TEST);
}

void Renderer::show(GLuint fbo, int w, int h) { glBindFramebuffer(GL_FRAMEBUFFER, fbo); glViewport(0, 0, w, h); glDisable(GL_DEPTH_TEST); copy.use(); bindTexture(0, finalTexture); copy.set("uPicture", 0); copy.set("uScale", 1.f); fullscreen(); glEnable(GL_DEPTH_TEST); }
