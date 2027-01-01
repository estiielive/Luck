// The meadow: a window you can walk through, or pictures written to disk.
//   meadow                                  opens the window. Left/right arrows: previous/next step. Up/down: the same for the hero alone. W A S D and the mouse: move and look
//   meadow --shot file.png [--step 12] [--hero 12] [--cam main] [--size 1920x1080] [--samples 16] [--time 2]
//   meadow --test-shadows                 measures how still the shadows stay while the camera moves
//   meadow --list jobs.txt [...]            one picture per line:  file.png step camera [time] [heroStep] [at=x,z,turn]
// --step: effects on everything. --hero: effects on the hero alone (without it he follows --step)
#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <map>
#include <sstream>
#include "renderer.h"
#define STB_IMAGE_WRITE_IMPLEMENTATION
#include "stb_image_write.h"

static std::map<std::string, Camera> cameras = {
    {"main", {{-.35f, 2.35f, 9.3f}, {.55f, .95f, -6.f}, 40}},
    {"close0", {{-2.6f, 1.45f, 5.6f}, {.3f, 1.05f, -3.f}, 44}},
    {"close1", {{-.2f, 2.5f, 6.3f}, {-.62f, .72f, 2.75f}, 36}},
    {"close2", {{-2.0f, 1.15f, -4.6f}, {-3.9f, .72f, -7.6f}, 44}},
    {"close3", {{-.7f, 1.75f, 6.7f}, {-2.35f, .5f, 3.7f}, 42}},
    {"close4", {{2.2f, 1.5f, 1.2f}, {2.35f, .55f, -7}, 50}},
    {"close5", {{.15f, 1.55f, 5.7f}, {-2.1f, .52f, 2.9f}, 48}},
    {"close6", {{.35f, 1.45f, 6.1f}, {-1.85f, .72f, 3.8f}, 49}},
    {"close7", {{-1.9f, 1.9f, 1.9f}, {-3.35f, 2.45f, -2.6f}, 44}},
    {"close8", {{3.5f, 1.8f, 3.3f}, {4.75f, -.3f, .8f}, 46}},
    {"close9", {{-3.3f, 1.25f, 4.3f}, {-6.3f, 2.35f, .9f}, 48}},
    {"close10", {{-.62f, 1.75f, 4.35f}, {-1.33f, 1.55f, 2.3f}, 36}},
    {"close11", {{.9f, 2.7f, 1.5f}, {.6f, 2.95f, -14}, 40}},
    // for the hero's own steps
    {"hero", {{-2.90f, 1.95f, 3.95f}, {-1.44f, 1.55f, 2.22f}, 32}},
    {"heroclose1", {{-4.05f, 1.74f, 3.92f}, {-2.62f, 1.46f, 3.15f}, 37}},
    {"heroclose2", {{-1.55f, 1.42f, 3.55f}, {-1.36f, 1.33f, 2.30f}, 38}},
    {"heroclose3", {{-2.42f, 1.80f, 2.92f}, {-1.40f, 1.70f, 2.33f}, 30}},
    {"heroclose4", {{-2.02f, 1.82f, 2.70f}, {-1.45f, 1.765f, 2.38f}, 27}},
    {"heroclose5", {{-2.35f, .98f, 2.95f}, {-1.36f, .74f, 2.32f}, 32}},
    {"heroclose6", {{-2.42f, 1.50f, 2.95f}, {-1.38f, 1.36f, 2.32f}, 32}},
    {"heroclose7", {{-2.05f, 1.76f, 2.95f}, {-1.42f, 1.68f, 2.38f}, 34}},
    {"heroclose12", {{-2.52f, 1.80f, 3.05f}, {-1.38f, 1.66f, 2.30f}, 34}},
    {"hero8", {{1.9f, 1.55f, 4.3f}, {5.2f, .55f, 2.3f}, 36}},
    {"heroclose8", {{3.6f, .95f, 3.3f}, {5.45f, .42f, 2.4f}, 36}},
    {"heroclose10", {{-.62f, 1.78f, 4.15f}, {-1.36f, 1.58f, 2.3f}, 34}},
    {"heroclose9", {{-.80f, 1.86f, 3.85f}, {-1.42f, 1.78f, 2.3f}, 27}},
    {"hero10", {{-.55f, 1.80f, 4.35f}, {-1.10f, 1.52f, 2.3f}, 34}},
    {"hero9", {{-.55f, 1.80f, 4.35f}, {-1.10f, 1.52f, 2.3f}, 34}},
    {"hero11", {{5.2f, 2.0f, -17.6f}, {9.1f, 2.15f, -62}, 9}},
    {"heroclose11", {{5.2f, 2.0f, -17.6f}, {9.1f, 2.05f, -62}, 4.2f}},
    {"close12", {{-.1f, 1.7f, 4.9f}, {-2.75f, 1.55f, 1.5f}, 46}},
};

// a name from the list above, or your own: x,y,z,lookX,lookY,lookZ,angle
static Camera findCamera(const std::string& n) {
    auto c = cameras.find(n); if (c != cameras.end()) return c->second; Camera k; if (std::sscanf(n.c_str(), "%f,%f,%f,%f,%f,%f,%f", &k.eye.x, &k.eye.y, &k.eye.z, &k.target.x, &k.target.y, &k.target.z, &k.fovY) == 7) return k; std::fprintf(stderr, "No camera called %s\n", n.c_str()); std::exit(1);
}
static float halton(int i, int base) { float f = 1, r = 0; while (i) { f /= base; r += f * (i % base); i /= base; } return r; }

struct Shot { std::string file, cam = "main", at; int step = 12, hero = -1; float time = 2; };   // hero -1: as many effects as the meadow

// Some cameras come with a place for the hero: x, z, turn
static std::map<std::string, vec3> heroPlaces = {
    {"hero8", {5.55f, 2.3f, -1.25f}}, {"heroclose8", {5.55f, 2.3f, -1.25f}}, {"hero11", {9.2f, -62, .1f}}, {"heroclose11", {9.2f, -62, .1f}},
    {"hero", {-1.35f, 2.3f, -1.12f}}, {"heroclose1", {-2.62f, 3.15f, -1.30f}}, {"heroclose2", {-1.35f, 2.3f, -1.12f}}, {"heroclose3", {-1.35f, 2.3f, -1.12f}}, {"heroclose4", {-1.35f, 2.3f, -1.12f}}, {"heroclose5", {-1.35f, 2.3f, -1.12f}}, {"heroclose6", {-1.35f, 2.3f, -1.12f}}, {"heroclose7", {-1.35f, 2.3f, -1.12f}}, {"heroclose12", {-1.35f, 2.3f, -1.12f}},
};
static void setHeroPlace(Renderer& r, const World& w, const std::string& cam) { auto k = heroPlaces.find(cam); if (k == heroPlaces.end()) r.placeHero(w.heroPos, w.heroTurn); else r.placeHero({k->second.x, groundHeight(k->second.x, k->second.y), k->second.y}, k->second.z); }

// Draws the frame `samples` times, each shifted by a fraction of a pixel, and keeps the average: very smooth edges.
static void takeShot(Renderer& r, const World& world, const Shot& s, int samples) {
    static GLuint fbo = 0, tex = 0; static Program add; static int fw = 0, fh = 0;
    if (!add.id) add.load("full.vert", "copy.frag");
    if (fw != r.width || fh != r.height) { fw = r.width; fh = r.height; if (!fbo) { glGenFramebuffers(1, &fbo); glGenTextures(1, &tex); } glBindTexture(GL_TEXTURE_2D, tex); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA32F, fw, fh, 0, GL_RGBA, GL_FLOAT, nullptr); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST); glBindFramebuffer(GL_FRAMEBUFFER, fbo); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, tex, 0); }
    glBindFramebuffer(GL_FRAMEBUFFER, fbo); glClearColor(0, 0, 0, 0); glClear(GL_COLOR_BUFFER_BIT); Camera cam = findCamera(s.cam); setHeroPlace(r, world, s.cam); if (vec3 k; !s.at.empty() && std::sscanf(s.at.c_str(), "%f,%f,%f", &k.x, &k.y, &k.z) == 3) r.placeHero({k.x, groundHeight(k.x, k.y), k.y}, k.z);
    for (int i = 0; i < samples; i++) {
        r.draw(cam, s.step, s.hero < 0 ? s.step : s.hero, s.time, {halton(i + 1, 2) - .5f, halton(i + 1, 3) - .5f}, i);
        glBindFramebuffer(GL_FRAMEBUFFER, fbo); glViewport(0, 0, fw, fh); glDisable(GL_DEPTH_TEST); glEnable(GL_BLEND); glBlendFunc(GL_ONE, GL_ONE); add.use(); bindTexture(0, r.finalTexture); add.set("uPicture", 0); add.set("uScale", 1.f / samples); glDrawArrays(GL_TRIANGLES, 0, 3); glDisable(GL_BLEND); glEnable(GL_DEPTH_TEST);
    }
    std::vector<float> f(size_t(fw) * fh * 4); std::vector<uint8_t> px(size_t(fw) * fh * 3); glReadPixels(0, 0, fw, fh, GL_RGBA, GL_FLOAT, f.data());
    for (int y = 0; y < fh; y++) for (int x = 0; x < fw; x++) for (int c = 0; c < 3; c++) px[(size_t(fh - 1 - y) * fw + x) * 3 + c] = uint8_t(clamp(f[(size_t(y) * fw + x) * 4 + c] * 255 + .5f + (hash(x, y, c) - .5f) * .8f, 0, 255));
    if (!stbi_write_png(s.file.c_str(), fw, fh, 3, px.data(), fw * 3)) { std::fprintf(stderr, "Could not write %s\n", s.file.c_str()); std::exit(1); }
}

// Does the shadow of a still world stay still while the camera walks and turns? The picture is always taken from the same place;
// only the camera that the shadow maps follow moves. Every pixel that changes is a shadow that crawls.
static void testShadows(Renderer& r) {
    std::vector<uint8_t> a(size_t(r.width) * r.height * 4), b = a; Camera cam = findCamera("main"); cam.target = {0, .6f, 1}; auto grab = [&](std::vector<uint8_t>& to, const Camera& follow, bool snap) { r.snapShadows = snap; r.shadowCamera = &follow; r.draw(cam, 1, 1, 0); r.shadowCamera = nullptr; r.read(to.data()); };
    for (bool snap : {true, false}) {
        double sum = 0, changed = 0; int n = 6; Camera c = cam; grab(a, c, snap);
        for (int i = 0; i < n; i++) { vec3 step{.0137f, .0041f, -.0219f}; c.eye += step; c.target += step; vec3 d = rotate(c.target - c.eye, {0, 1, 0}, .004f); c.target = c.eye + d; grab(b, c, snap); size_t hit = 0; for (size_t k = 0; k < a.size(); k += 4) { int e = std::abs(int(a[k]) - int(b[k])); sum += e; hit += e > 8; } changed += double(hit) / (a.size() / 4); std::swap(a, b); }
        std::printf("%s: average change %.3f of 255, pixels that visibly change %.2f %%\n", snap ? "Locked to the world" : "Not locked (for comparison)", sum / n / (a.size() / 4), changed / n * 100);
    }
}

int main(int argc, char** argv) {
    int w = 1920, h = 1080, samples = 16; Shot one; std::string list; bool window = true, sized = false, test = false;
    for (int i = 1; i < argc; i++) {
        if (!std::strcmp(argv[i], "--test-shadows")) { test = true; window = false; continue; }
        auto is = [&](const char* n) { return !std::strcmp(argv[i], n) && i + 1 < argc; };
        if (is("--shot")) { one.file = argv[++i]; window = false; } else if (is("--list")) { list = argv[++i]; window = false; } else if (is("--step")) one.step = std::atoi(argv[++i]); else if (is("--hero")) one.hero = std::atoi(argv[++i]); else if (is("--cam")) one.cam = argv[++i]; else if (is("--time")) one.time = float(std::atof(argv[++i]));
        else if (is("--samples")) samples = std::max(1, std::atoi(argv[++i])); else if (is("--size")) { if (std::sscanf(argv[++i], "%dx%d", &w, &h) != 2) { std::fprintf(stderr, "Use --size 1920x1080\n"); return 1; } sized = true; } else { std::fprintf(stderr, "Unknown option %s\n", argv[i]); return 1; }
    }
    if (window && !sized) { w = 1280; h = 720; }
    glfwSetErrorCallback([](int, const char* m) { std::fprintf(stderr, "Window: %s\n", m); }); if (!glfwInit()) return 1;
    glfwWindowHint(GLFW_CONTEXT_VERSION_MAJOR, 3); glfwWindowHint(GLFW_CONTEXT_VERSION_MINOR, 3); glfwWindowHint(GLFW_OPENGL_PROFILE, GLFW_OPENGL_CORE_PROFILE); glfwWindowHint(GLFW_OPENGL_FORWARD_COMPAT, GLFW_TRUE); glfwWindowHint(GLFW_VISIBLE, window); GLFWwindow* win = glfwCreateWindow(window ? w : 64, window ? h : 64, "Meadow", nullptr, nullptr); if (!win) return 1;
    glfwMakeContextCurrent(win); loadGL([](const char* n) { return reinterpret_cast<void*>(glfwGetProcAddress(n)); }); auto now = [] { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }; double t0 = now();
    World world = makeWorld(); double t1 = now(); Renderer r(world, w, h, window ? 4 : 1); std::printf("World %.1f s, pictures and shaders %.1f s\n", t1 - t0, now() - t1); std::fflush(stdout);

    if (test) { testShadows(r); glfwTerminate(); return 0; }
    if (!window) {
        std::vector<Shot> shots; if (!one.file.empty()) shots.push_back(one); if (!list.empty()) { std::ifstream f(list); std::string l; while (std::getline(f, l)) { std::istringstream in(l); Shot s; s.time = one.time; if (in >> s.file >> s.step >> s.cam) { s.hero = one.hero; if (float q; in >> q) s.time = q; if (int q; in >> q) s.hero = q; in.clear(); if (std::string q; in >> q && q.rfind("at=", 0) == 0) s.at = q.substr(3); shots.push_back(s); } } }
        for (auto& s : shots) { double t = now(); takeShot(r, world, s, samples); GLenum e = glGetError(); std::printf("%s  step %d  %s  %.1f s%s\n", s.file.c_str(), s.step, s.cam.c_str(), now() - t, e ? "  OpenGL error" : ""); std::fflush(stdout); if (e) return 1; }
        glfwTerminate(); return 0;
    }

    Camera cam = findCamera(one.cam); vec3 look = normalize(cam.target - cam.eye); float yaw = std::atan2(look.x, -look.z), pitch = std::asin(look.y); double mx = 0, my = 0, last = now(), start = last;
    bool dragging = false; static int step, hero; step = one.step; hero = one.hero < 0 ? step : one.hero; setHeroPlace(r, world, one.cam);
    glfwSetKeyCallback(win, [](GLFWwindow*, int key, int, int action, int) { if (action != GLFW_PRESS) return; auto turn = [](int& s, int by) { s = std::min(12, std::max(0, s + by)); }; if (key == GLFW_KEY_LEFT || key == GLFW_KEY_RIGHT) { turn(step, key == GLFW_KEY_RIGHT ? 1 : -1); hero = step; } if (key == GLFW_KEY_DOWN || key == GLFW_KEY_UP) turn(hero, key == GLFW_KEY_UP ? 1 : -1); });   // called for every press, however slow the pictures come
    while (!glfwWindowShouldClose(win)) {
        glfwPollEvents(); double t = now(); double took = t - last; float dt = float(std::min(.1, took)); last = t; auto down = [&](int k) { return glfwGetKey(win, k) == GLFW_PRESS; }; if (down(GLFW_KEY_ESCAPE)) break;
        double x, y; glfwGetCursorPos(win, &x, &y); if (glfwGetMouseButton(win, GLFW_MOUSE_BUTTON_LEFT) == GLFW_PRESS) { if (dragging) { yaw += float(x - mx) * .003f; pitch = clamp(pitch - float(y - my) * .003f, -1.4f, 1.4f); } dragging = true; } else dragging = false; mx = x; my = y;
        look = {std::sin(yaw) * std::cos(pitch), std::sin(pitch), -std::cos(yaw) * std::cos(pitch)}; vec3 right{std::cos(yaw), 0, std::sin(yaw)}; float v = dt * (down(GLFW_KEY_LEFT_SHIFT) ? 8.f : 2.5f); cam.eye += look * (v * (down(GLFW_KEY_W) - down(GLFW_KEY_S))) + right * (v * (down(GLFW_KEY_D) - down(GLFW_KEY_A))); cam.eye.y = std::max(cam.eye.y, std::max(.12f, groundHeight(cam.eye.x, cam.eye.z)) + .35f); cam.target = cam.eye + look;
        int fw, fh; glfwGetFramebufferSize(win, &fw, &fh); if (fw < 1 || fh < 1) continue; r.resize(fw, fh); r.draw(cam, step, hero, float(t - start)); r.show(0, fw, fh); glfwSwapBuffers(win); char title[96]; std::snprintf(title, sizeof title, "Meadow - step %d of 12, hero %d - %.0f pictures a second", step, hero, 1 / std::max(took, .001)); glfwSetWindowTitle(win, title);
    }
    glfwTerminate(); return 0;
}
