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
    glEnable(GL_DEPTH_TEST); glDepthFunc(GL_LEQUAL); glGenVertexArrays(1, &empty); tex = makeTextures(); const uint8_t one[4] = {255, 255, 255, 255}; glGenTextures(1, &white); glBindTexture(GL_TEXTURE_2D, white); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, 1, 1, 0, GL_RGBA, GL_UNSIGNED_BYTE, one); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST);
    addMesh(w.ground, Ground); addMesh(w.paving, Paving); addMesh(w.masonry, Masonry); addMesh(w.stone, Stone); addMesh(w.bark, Bark); addMesh(w.iron, Iron); addMesh(w.glass, Glass); addMesh(w.hero, Hero);
    // things that are drawn thousands of times: one small shape, a long list of places
    auto instances = [&](Kind kind, int material, const void* data, size_t n, size_t stride, std::vector<int> sizes, int count, int rows, int fromStep, const Mesh* shape = nullptr) {
        GLuint vao, b[3]; glGenVertexArrays(1, &vao); glBindVertexArray(vao); glGenBuffers(3, b); int slot = 0;
        if (shape) { glBindBuffer(GL_ARRAY_BUFFER, b[1]); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(shape->v.size() * sizeof(Vertex)), shape->v.data(), GL_STATIC_DRAW); for (size_t off : {offsetof(Vertex, pos), offsetof(Vertex, normal)}) { glEnableVertexAttribArray(slot); glVertexAttribPointer(slot++, 3, GL_FLOAT, GL_FALSE, sizeof(Vertex), (void*)off); } glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[2]); glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(shape->i.size() * 4), shape->i.data(), GL_STATIC_DRAW); count = int(shape->i.size()); }
        glBindBuffer(GL_ARRAY_BUFFER, b[0]); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(n * stride), data, GL_STATIC_DRAW); size_t off = 0; for (int s : sizes) { glEnableVertexAttribArray(slot); glVertexAttribPointer(slot, s, GL_FLOAT, GL_FALSE, GLsizei(stride), (void*)off); glVertexAttribDivisor(slot++, 1); off += s * 4; }
        batches.push_back({kind, material, vao, count, int(n), kind == FarKind ? 3 : 0, kind == GrassKind ? (rows > 2 ? 1 : 2) : 3, fromStep, rows});
    };
    instances(GrassKind, Grass, w.grassNear.data(), w.grassNear.size(), sizeof(Blade), {4, 4}, 11, 5, 0); instances(GrassKind, Grass, w.grassFar.data(), w.grassFar.size(), sizeof(Blade), {4, 4}, 5, 2, 0); instances(GrassKind, Grass, w.grassOverPath.data(), w.grassOverPath.size(), sizeof(Blade), {4, 4}, 9, 4, 3);
    instances(LeafKind, LeafMat, w.leaves.data(), w.leaves.size(), sizeof(Leaf), {4, 4, 4}, 12, 0, 0); instances(FarKind, FarTreeMat, w.roundTrees.data(), w.roundTrees.size(), sizeof(FarTree), {4, 1}, 0, 0, 0, &w.roundTree); instances(FarKind, FarTreeMat, w.pineTrees.data(), w.pineTrees.size(), sizeof(FarTree), {4, 1}, 0, 1, 0, &w.pineTree);
    size_t t = 0; for (auto& b : batches) t += size_t(b.kind == GrassKind ? b.count - 2 : b.count / 3) * std::max(1, b.instances); std::printf("%.1f million triangles, %zu blades of grass, %zu leaves and petals\n", t / 1e6, w.grassNear.size() + w.grassFar.size() + w.grassOverPath.size(), w.leaves.size());

    const char* vert[] = {"mesh.vert", "grass.vert", "leaf.vert", "far.vert"};
    for (int k = 0; k < 4; k++) { programs[Main * 4 + k].load(vert[k], "scene.frag"); programs[ShadowPass * 4 + k].load(vert[k], "depth.frag"); }
    fog.load("full.vert", "fog.frag"); bloomDown.load("full.vert", "bloom_down.frag"); bloomUp.load("full.vert", "bloom_up.frag"); ao.load("full.vert", "ao.frag"); aoBlur.load("full.vert", "ao_blur.frag"); sky.load("full.vert", "sky.frag"); water.load("water.vert", "water.frag"); finish.load("full.vert", "finish.frag"); copy.load("full.vert", "copy.frag");
    glGenTextures(1, &shadowTex); glBindTexture(GL_TEXTURE_2D_ARRAY, shadowTex); glTexImage3D(GL_TEXTURE_2D_ARRAY, 0, GL_DEPTH_COMPONENT32F, shadowSize, shadowSize, cascades, 0, GL_DEPTH_COMPONENT, GL_FLOAT, nullptr);
    for (GLenum q : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D_ARRAY, q, GL_LINEAR);
    for (GLenum q : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D_ARRAY, q, GL_CLAMP_TO_EDGE);
    glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_COMPARE_MODE, GL_COMPARE_REF_TO_TEXTURE); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_COMPARE_FUNC, GL_LEQUAL);
    glGenSamplers(1, &rawSampler); for (GLenum q : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glSamplerParameteri(rawSampler, q, GL_NEAREST); for (GLenum q : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glSamplerParameteri(rawSampler, q, GL_CLAMP_TO_EDGE);
    glGenFramebuffers(cascades, shadowFbo); for (int i = 0; i < cascades; i++) { glBindFramebuffer(GL_FRAMEBUFFER, shadowFbo[i]); glFramebufferTextureLayer(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, shadowTex, 0, i); glDrawBuffer(GL_NONE); glReadBuffer(GL_NONE); }
    resize(width_, height_);
}

// Step 1. Each shadow map covers a ball around one slice of the view. A ball keeps its size when the camera turns,
// and its middle only ever moves by whole shadow pixels: the same spot in the world always gets the same shadow.
void Renderer::drawShadows() {
    const Camera& c = shadowCamera ? *shadowCamera : cam; const float ends[cascades + 1] = {.15f, 8.5f, 22, 62, 240}; vec3 look = normalize(c.target - c.eye), sx = sideways(sunDir), sy = cross(sunDir, sx); float t = std::tan(c.fovY * PI / 360), a = float(width) / height, k = t * t * (1 + a * a);
    glEnable(GL_DEPTH_CLAMP); glViewport(0, 0, shadowSize, shadowSize);
    for (int i = 0; i < cascades; i++) {
        float n = ends[i], f = ends[i + 1], mid = std::min(f, (n + f) * .5f * (1 + k)), r = std::ceil(std::sqrt((f - mid) * (f - mid) + f * f * k) * 8) / 8, px = 2 * r / (shadowSize - 2), wide = px * shadowSize, near_ = r + 90, deep = near_ + r + 40; vec3 m = c.eye + look * mid;
        float x = dot(m, sx), y = dot(m, sy), z = dot(m, sunDir); if (snapShadows) { x = std::floor(x / px) * px; y = std::floor(y / px) * px; z = std::floor(z / 4) * 4; }
        mat4 s{}; vec3 ax[3] = {sx * (1 / wide), sy * (1 / wide), sunDir * (-1 / deep)}; float off[3] = {-x / wide + .5f, -y / wide + .5f, (z + near_) / deep}; for (int q = 0; q < 3; q++) { s.at(q, 0) = ax[q].x; s.at(q, 1) = ax[q].y; s.at(q, 2) = ax[q].z; s.at(q, 3) = off[q]; } s.at(3, 3) = 1;
        cascade[i] = s; cascadeInfo[i] = {px, wide, deep}; mat4 clip{}; for (int q = 0; q < 3; q++) { clip.at(q, q) = 2; clip.at(q, 3) = -1; } clip.at(3, 3) = 1;
        glBindFramebuffer(GL_FRAMEBUFFER, shadowFbo[i]); glClear(GL_DEPTH_BUFFER_BIT); shadowLayer = i; drawBatches(ShadowPass, clip * s, true);
    }
    glDisable(GL_DEPTH_CLAMP);
}

void Renderer::addMesh(const Mesh& m, int material) {
    GLuint vao, b[2]; glGenVertexArrays(1, &vao); glBindVertexArray(vao); glGenBuffers(2, b); glBindBuffer(GL_ARRAY_BUFFER, b[0]); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(m.v.size() * sizeof(Vertex)), m.v.data(), GL_STATIC_DRAW); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[1]); glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(m.i.size() * 4), m.i.data(), GL_STATIC_DRAW);
    auto attr = [](int i, int n, GLenum type, size_t off) { glEnableVertexAttribArray(i); glVertexAttribPointer(i, n, type, type == GL_UNSIGNED_BYTE, sizeof(Vertex), (void*)off); };
    attr(0, 3, GL_FLOAT, offsetof(Vertex, pos)); attr(1, 3, GL_FLOAT, offsetof(Vertex, normal)); attr(2, 2, GL_FLOAT, offsetof(Vertex, uv)); attr(3, 4, GL_UNSIGNED_BYTE, offsetof(Vertex, color)); attr(4, 2, GL_FLOAT, offsetof(Vertex, extra)); batches.push_back({MeshKind, material, vao, int(m.i.size()), 0, 0, material == Glass ? -1 : 3, 0, 0});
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
    auto drop = [](Target& t) { if (!t.fbo) return; glDeleteFramebuffers(1, &t.fbo); glDeleteTextures(1, &t.color); if (t.depth) glDeleteTextures(1, &t.depth); t = {}; }; drop(mirror); drop(mirrorFog); drop(fogged); for (auto& b : bloom) drop(b); drop(before); drop(aoA); drop(aoB); drop(opaque); drop(combined); drop(last); if (msFbo) { glDeleteFramebuffers(1, &msFbo); glDeleteRenderbuffers(1, &msColor); glDeleteRenderbuffers(1, &msDepth); }
    width = w; height = h; glGenFramebuffers(1, &msFbo); glBindFramebuffer(GL_FRAMEBUFFER, msFbo); int s = samples > 1 ? samples : 0;
    glGenRenderbuffers(1, &msColor); glBindRenderbuffer(GL_RENDERBUFFER, msColor); glRenderbufferStorageMultisample(GL_RENDERBUFFER, s, GL_RGBA16F, w, h); glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_RENDERBUFFER, msColor); glGenRenderbuffers(1, &msDepth); glBindRenderbuffer(GL_RENDERBUFFER, msDepth); glRenderbufferStorageMultisample(GL_RENDERBUFFER, s, GL_DEPTH_COMPONENT32F, w, h); glFramebufferRenderbuffer(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_RENDERBUFFER, msDepth);
    for (int i = 0; i < 6; i++) { bloom[i] = makeTarget(std::max(2, w >> (i + 1)), std::max(2, h >> (i + 1)), GL_RGBA16F, false); }
    mirrorFog = makeTarget(std::max(1, w / 2), std::max(1, h / 2), GL_RGBA16F, false); fogged = makeTarget(w, h, GL_RGBA16F, false);
    mirror = makeTarget(std::max(1, w / 2), std::max(1, h / 2), GL_RGBA16F, true); before = makeTarget(w, h, GL_R8, true); aoA = makeTarget(w, h, GL_R8, false); aoB = makeTarget(w, h, GL_R8, false); opaque = makeTarget(w, h, GL_RGBA16F, true); combined = makeTarget(w, h, GL_RGBA16F, true); last = makeTarget(w, h, GL_RGBA16F, false); finalTexture = last.color;
}

void Renderer::fullscreen() { glBindVertexArray(empty); glDrawArrays(GL_TRIANGLES, 0, 3); }

void Renderer::setCommon(const Program& p) {
    p.use(); p.set("uStep", step); p.set("uTime", time); p.set("uSun", sunDir); p.set("uEye", cam.eye); p.set("uViewProj", viewProj); p.set("uInvViewProj", invViewProj); p.set("uSize", vec2{float(width), float(height)});
    float l[32 * 3] = {}; int n = std::min<int>(int(lamps.size()), 32); for (int i = 0; i < n; i++) { l[i * 3] = lamps[i].x; l[i * 3 + 1] = lamps[i].y; l[i * 3 + 2] = lamps[i].z; } glUniform3fv(p.loc("uLamps"), n, l); p.set("uLampCount", n); p.set("uNoise", 0); bindTexture(0, tex.noise);
    if (p.loc("uCascade") >= 0) { glUniformMatrix4fv(p.loc("uCascade"), cascades, GL_FALSE, &cascade[0].at(0, 0)); glUniform3fv(p.loc("uCascadeInfo"), cascades, &cascadeInfo[0].x); p.set("uSunX", sideways(sunDir)); p.set("uSunY", cross(sunDir, sideways(sunDir))); p.set("uSpin", part * 2.4f); }
    // two shadow samplers on units of their own: they must never share a unit with an ordinary picture
    if (p.loc("uShadow") >= 0) { bindTexture(14, shadowTex, GL_TEXTURE_2D_ARRAY); bindTexture(15, shadowTex, GL_TEXTURE_2D_ARRAY); glBindSampler(15, rawSampler); p.set("uShadow", 14); p.set("uShadowRaw", 15); }
}

void Renderer::drawBatches(Pass pass, const mat4& vp, bool shadowMap) {
    for (int kind = 0; kind < 4; kind++) {
        const Program& p = programs[pass * 4 + kind]; setCommon(p); p.set("uViewProj", vp); p.set("uAboveOnly", inMirror ? 1.f : 0.f);
        const Surface* s[] = {&tex.paving, &tex.masonry, &tex.rock, &tex.bark}; const char* names[] = {"uPaving", "uMasonry", "uRock", "uBark"}; const char* normals[] = {"uPavingN", "uMasonryN", "uRockN", "uBarkN"}; for (int i = 0; i < 4; i++) { bindTexture(1 + i, s[i]->map); p.set(names[i], 1 + i); bindTexture(5 + i, s[i]->normal); p.set(normals[i], 5 + i); } bindTexture(9, inMirror ? white : aoA.color); p.set("uAO", 9);
        for (auto& b : batches) {
            if (b.kind != kind || step < b.fromStep || (shadowMap && (shadowLayer < b.firstCascade || shadowLayer > b.lastCascade))) continue;
            glBindVertexArray(b.vao); p.set("uMat", b.material); p.set("uRows", b.rows); bool hero = b.material == Hero; p.set("uMove", hero ? vec4{heroPos.x, heroPos.y, heroPos.z, heroTurn} : vec4{});
            if (kind == MeshKind) glDrawElements(GL_TRIANGLES, b.count, GL_UNSIGNED_INT, nullptr); else if (kind == GrassKind) glDrawArraysInstanced(GL_TRIANGLE_STRIP, 0, b.count, b.instances); else if (kind == LeafKind) glDrawArraysInstanced(GL_TRIANGLES, 0, b.count, b.instances); else glDrawElementsInstanced(GL_TRIANGLES, b.count, GL_UNSIGNED_INT, nullptr, b.instances);
        }
    }
}

// Step 4. The same scene seen by a camera under the water that looks up: everything above the surface, upside down, at half size.
void Renderer::drawMirror() {
    mat4 keepVP = viewProj, keepInv = invViewProj, flip{}; vec3 keepEye = cam.eye; for (int i = 0; i < 4; i++) flip.at(i, i) = i == 1 ? -1.f : 1.f; viewProj = viewProj * flip; invViewProj = inverse(viewProj); cam.eye.y = -cam.eye.y; inMirror = true;
    glBindFramebuffer(GL_FRAMEBUFFER, mirror.fbo); glViewport(0, 0, mirror.w, mirror.h); glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT); glEnable(GL_CLIP_DISTANCE0);
    glColorMask(GL_FALSE, GL_FALSE, GL_FALSE, GL_FALSE); drawBatches(ShadowPass, viewProj); glColorMask(GL_TRUE, GL_TRUE, GL_TRUE, GL_TRUE); drawBatches(Main, viewProj); glDisable(GL_CLIP_DISTANCE0); setCommon(sky); glDepthMask(GL_FALSE); fullscreen(); glDepthMask(GL_TRUE);
    if (step >= 11) drawFog(mirror, mirrorFog);
    inMirror = false; cam.eye = keepEye; viewProj = keepVP; invViewProj = keepInv; glViewport(0, 0, width, height);
}

// Step 11. Lays the fog over a finished picture (the river's mirror image gets the same fog).
void Renderer::drawFog(const Target& from, const Target& to) {
    glDisable(GL_DEPTH_TEST); glBindFramebuffer(GL_FRAMEBUFFER, to.fbo); setCommon(fog); bindTexture(1, from.color); fog.set("uPicture", 1); bindTexture(2, from.depth); fog.set("uDepth", 2); fog.set("uPart", part); fullscreen(); glEnable(GL_DEPTH_TEST);
}

// Step 7. Bright spots are shrunk six times, then grown back and added together.
void Renderer::drawBloom(const Target& picture) {
    bloomDown.use(); bloomDown.set("uPicture", 1); for (int i = 0; i < 6; i++) { const Target& from = i ? bloom[i - 1] : picture; glBindFramebuffer(GL_FRAMEBUFFER, bloom[i].fbo); glViewport(0, 0, bloom[i].w, bloom[i].h); bindTexture(1, from.color); bloomDown.set("uTexel", vec2{1.f / from.w, 1.f / from.h}); bloomDown.set("uFirst", i == 0 ? 1 : 0); fullscreen(); }
    glEnable(GL_BLEND); glBlendFunc(GL_ONE, GL_ONE); bloomUp.use(); bloomUp.set("uPicture", 1); bloomUp.set("uShare", .85f); for (int i = 5; i > 0; i--) { glBindFramebuffer(GL_FRAMEBUFFER, bloom[i - 1].fbo); glViewport(0, 0, bloom[i - 1].w, bloom[i - 1].h); bindTexture(1, bloom[i].color); bloomUp.set("uTexel", vec2{1.f / bloom[i].w, 1.f / bloom[i].h}); fullscreen(); }
    glDisable(GL_BLEND); glViewport(0, 0, width, height);
}

void Renderer::draw(const Camera& c, int step_, float time_, vec2 jitter, int part_) {
    part = part_; cam = c; step = step_; time = time_; mat4 view = lookAt(cam.eye, cam.target, {0, 1, 0}), proj = perspective(cam.fovY * PI / 180, float(width) / height, .15f, 900); proj.at(0, 2) += jitter.x * 2 / width; proj.at(1, 2) += jitter.y * 2 / height; viewProj = proj * view; invViewProj = inverse(viewProj); float tall = std::tan(cam.fovY * PI / 360); lens = {tall * width / height, tall, .15f, 900};
    if (step >= 1 && !part) drawShadows();
    if (step >= 4) drawMirror();
    // everything solid, first only its depth: then every pixel is lit just once, and step 2 knows the shape of the scene
    glBindFramebuffer(GL_FRAMEBUFFER, msFbo); glViewport(0, 0, width, height); glClearColor(0, 0, 0, 1); glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT); glColorMask(GL_FALSE, GL_FALSE, GL_FALSE, GL_FALSE); drawBatches(ShadowPass, viewProj, false); glColorMask(GL_TRUE, GL_TRUE, GL_TRUE, GL_TRUE);
    if (step >= 2) {
        glBindFramebuffer(GL_READ_FRAMEBUFFER, msFbo); glBindFramebuffer(GL_DRAW_FRAMEBUFFER, before.fbo); glBlitFramebuffer(0, 0, width, height, 0, 0, width, height, GL_DEPTH_BUFFER_BIT, GL_NEAREST); glDisable(GL_DEPTH_TEST);
        setCommon(ao); glBindFramebuffer(GL_FRAMEBUFFER, aoA.fbo); bindTexture(1, before.depth); ao.set("uDepth", 1); ao.set("uLens", lens); ao.set("uPart", part); fullscreen(); setCommon(aoBlur); aoBlur.set("uDepth", 1); aoBlur.set("uAO", 2); aoBlur.set("uLens", lens);
        for (int i = 0; i < 2; i++) { glBindFramebuffer(GL_FRAMEBUFFER, (i ? aoA : aoB).fbo); bindTexture(2, (i ? aoB : aoA).color); aoBlur.set("uAxis", i ? vec2{0, 1} : vec2{1, 0}); fullscreen(); } glEnable(GL_DEPTH_TEST);
    }
    glBindFramebuffer(GL_FRAMEBUFFER, msFbo); drawBatches(Main, viewProj); setCommon(sky); glDepthMask(GL_FALSE); fullscreen(); glDepthMask(GL_TRUE);
    auto resolve = [&](Target& t) { glBindFramebuffer(GL_READ_FRAMEBUFFER, msFbo); glBindFramebuffer(GL_DRAW_FRAMEBUFFER, t.fbo); glBlitFramebuffer(0, 0, width, height, 0, 0, width, height, GL_COLOR_BUFFER_BIT, GL_NEAREST); glBlitFramebuffer(0, 0, width, height, 0, 0, width, height, GL_DEPTH_BUFFER_BIT, GL_NEAREST); };
    // the river sees the solid picture behind it
    resolve(opaque); glBindFramebuffer(GL_FRAMEBUFFER, msFbo); setCommon(water); bindTexture(1, opaque.color); water.set("uBehind", 1); bindTexture(2, opaque.depth); water.set("uBehindDepth", 2); bindTexture(3, step >= 11 ? mirrorFog.color : mirror.color); water.set("uMirror", 3); glBindVertexArray(empty); glDrawArrays(GL_TRIANGLES, 0, 6); resolve(combined);
    // finishing
    if (step >= 11) drawFog(combined, fogged);
    const Target& picture = step >= 11 ? fogged : combined; glDisable(GL_DEPTH_TEST); if (step >= 7) drawBloom(picture);
    glBindFramebuffer(GL_FRAMEBUFFER, last.fbo); setCommon(finish); bindTexture(2, bloom[0].color); finish.set("uBloom", 2); bindTexture(1, picture.color); finish.set("uPicture", 1); fullscreen(); glEnable(GL_DEPTH_TEST);
}

void Renderer::show(GLuint fbo, int w, int h) { glBindFramebuffer(GL_FRAMEBUFFER, fbo); glViewport(0, 0, w, h); glDisable(GL_DEPTH_TEST); copy.use(); bindTexture(0, finalTexture); copy.set("uPicture", 0); copy.set("uScale", 1.f); fullscreen(); glEnable(GL_DEPTH_TEST); }

void Renderer::read(uint8_t* rgba) { glBindFramebuffer(GL_FRAMEBUFFER, last.fbo); glReadPixels(0, 0, width, height, GL_RGBA, GL_UNSIGNED_BYTE, rgba); }
