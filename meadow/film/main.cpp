// Plays shot files (written by film/director.py) and turns them into film.
//   meadow_film --movie out.mp4 shot.bin                  one shot as a film without sound
//   meadow_film --stills folder shot.bin:0,40,80 ...       single frames as pictures, for checking
//   meadow_film --jobs list.txt                            lines like the two above, without the program's name: the world is built only once
//   meadow_film --heights file                             the height of the ground on a grid, so the director knows where feet go
// Also: --size 1920x1080 (picture), --inner 960x540 (what is really drawn per frame), --warm 8, --crf 16, --fps 24
//       --fine    3840x2160 from drawings of 1920x1080, 60 pictures per second (half or more of them are worked out from their neighbours), slight motion blur
#define GLFW_INCLUDE_NONE
#include <GLFW/glfw3.h>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <memory>
#include <sstream>
#include "stage.h"
#define STB_IMAGE_WRITE_IMPLEMENTATION
#include "stb_image_write.h"
#ifdef _WIN32
#define popen _popen
#define pclose _pclose
#endif

struct Options { int w = 1920, h = 1080, iw = 960, ih = 540, warm = 8, crf = 16, fps = 24; bool fine = false; };
static double seconds() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
static void job(Stage& stage, const std::vector<std::string>& a, const Options& o) {
    if (a.size() < 3) { std::fprintf(stderr, "A job needs --movie or --stills, a place to write to, and a shot\n"); return; } std::vector<uint8_t> px(size_t(o.w) * o.h * 4); glfwPollEvents();
    if (a[0] == "--stills") for (size_t k = 2; k < a.size(); k++) {
        size_t c = a[k].rfind(':'); std::string file = a[k].substr(0, c), name = file.substr(file.find_last_of('/') + 1); name = name.substr(0, name.find('.')); Shot s = Shot::load(file, stage.toys()); stage.begin(s); std::stringstream list(c == std::string::npos ? "0" : a[k].substr(c + 1)); std::string n;
        while (std::getline(list, n, ',')) { int f = std::min(std::max(0, std::atoi(n.c_str())), s.frames - 1); double t = seconds(); if (o.fine) { int g = f & 1 ? std::min(f + 1, s.frames - 1) : f, from = std::max(g & 1, g - 8); auto then = [&](int q) { return std::min(q + 2, s.frames - 1); }; stage.draw(from, true, then(from)); stage.warm(from, o.warm); for (int q = from + 2; q <= g; q += 2) stage.draw(q, false, then(q)); stage.develop(f, g != f ? .5f : 0.f).rgba(px.data()); } else { stage.draw(f, true); stage.warm(f, o.warm); stage.read(px.data()); } char out[600]; std::snprintf(out, sizeof out, "%s/%s_%04d.jpg", a[1].c_str(), name.c_str(), f); stbi_flip_vertically_on_write(1); stbi_write_jpg(out, o.w, o.h, 4, px.data(), 90);
            if (o.fine && std::getenv("MEADOW_LAYERS")) {   // for thumbnails: the picture without loss, and how far away every point is in metres (float, top row first)
                std::string base(out); base.resize(base.size() - 4); stbi_write_png((base + ".png").c_str(), o.w, o.h, 4, px.data(), o.w * 4); const auto& z = stage.depth(); std::vector<float> far(size_t(o.iw) * o.ih); const float n = .05f, m = 900;
                for (int y = 0; y < o.ih; y++) for (int x = 0; x < o.iw; x++) far[size_t(y) * o.iw + x] = n * m / (m - z[size_t(o.ih - 1 - y) * o.iw + x] * (m - n));
                std::ofstream(base + ".depth", std::ios::binary).write(reinterpret_cast<const char*>(far.data()), std::streamsize(far.size() * 4));
            }
            std::printf("%s  %.1f s\n", out, seconds() - t); std::fflush(stdout); }
    } else if (a[0] == "--plan") {   // how much is there to draw?
        for (size_t k = 2; k < a.size(); k++) { Shot s = Shot::load(a[k], stage.toys()); stage.begin(s); int drawn = 1, fresh = 1, steps[8] = {}; for (int f = 0; f + 1 < s.frames;) { int g = stage.next(f); steps[std::min(g - f, 7)]++; fresh += stage.jumps(f + 1); drawn++; f = g; } std::printf("plan %s %d frames %d drawn %d fresh  steps", a[k].c_str(), s.frames, drawn, fresh); for (int q = 1; q < 8; q++) std::printf(" %d", steps[q]); std::printf("\n"); }
    } else {
        // 4K: every picture is stored equally well (no B pictures), otherwise the fine texture would pulse; the short look ahead saves memory
        Shot s = Shot::load(a[2], stage.toys()); stage.begin(s); int drawn = 1; double t = seconds(); std::string part = a[1] + ".part.mp4"; char cmd[900]; std::snprintf(cmd, sizeof cmd, "ffmpeg -v error -y -f rawvideo -pix_fmt %s -s %dx%d -r %d -i - %s -c:v libx264 -preset veryfast -crf %d %s -threads 1 -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 \"%s\"", o.fine ? "yuv420p" : "rgba", o.w, o.h, o.fps, o.fine ? "" : "-vf vflip,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", o.crf, o.fine ? "-x264-params sync-lookahead=0:rc-lookahead=5:bframes=0" : "", part.c_str());
        FILE* p = popen(cmd, "w"); if (!p) { std::fprintf(stderr, "ffmpeg is missing\n"); std::exit(1); } auto put = [&](const std::vector<uint8_t>& q) { if (std::fwrite(q.data(), 1, q.size(), p) != q.size()) { std::fprintf(stderr, "ffmpeg stopped\n"); std::exit(1); } };
        if (o.fine) {   // draw every second or third picture, and work out those in between. Where the camera or the place changes within a shot, start afresh
            stage.draw(0, true); stage.warm(0, o.warm); put(stage.develop(0).film());
            for (int f = 0; f + 1 < s.frames;) {
                const bool fresh = stage.jumps(f + 1); const int g = stage.next(f);
                stage.draw(g, fresh); drawn++; if (fresh) stage.warm(g, o.warm); for (int k = f + 1; k < g; k++) put(stage.develop(k, float(k - f) / float(g - f)).film()); put(stage.develop(g).film()); f = g;
            }
        } else for (int f = 0; f < s.frames; f++) { stage.draw(f, f == 0); if (f == 0) stage.warm(0, o.warm); stage.read(px.data()); put(px); }
        if (pclose(p) != 0 || std::rename(part.c_str(), a[1].c_str()) != 0) { std::fprintf(stderr, "could not write %s\n", a[1].c_str()); std::exit(1); } std::printf("%s  %d frames  %.2f s each  %d drawn\n", a[1].c_str(), s.frames, (seconds() - t) / s.frames, o.fine ? drawn : s.frames); std::fflush(stdout);
    }
}
int main(int argc, char** argv) {
    Options o; std::vector<std::string> one; std::string jobs, heights;
    for (int i = 1; i < argc; i++) { std::string k = argv[i]; auto next = [&] { return std::string(i + 1 < argc ? argv[++i] : ""); }; if (k == "--size") std::sscanf(next().c_str(), "%dx%d", &o.w, &o.h); else if (k == "--inner") std::sscanf(next().c_str(), "%dx%d", &o.iw, &o.ih); else if (k == "--fps") o.fps = std::atoi(next().c_str()); else if (k == "--fine") { o.fine = true; o.w = 3840; o.h = 2160; o.iw = 1920; o.ih = 1080; o.fps = 60; } else if (k == "--warm") o.warm = std::atoi(next().c_str()); else if (k == "--crf") o.crf = std::atoi(next().c_str()); else if (k == "--jobs") jobs = next(); else if (k == "--heights") heights = next(); else one.push_back(k); }
    if (!heights.empty()) { std::ofstream f(heights, std::ios::binary); float head[4] = {-20, -80, .1f, 0}; int n[2] = {500, 960}; f.write(reinterpret_cast<char*>(head), 16); f.write(reinterpret_cast<char*>(n), 8); for (int z = 0; z < n[1]; z++) for (int x = 0; x < n[0]; x++) { float h = groundHeight(head[0] + x * head[2], head[1] + z * head[2]); f.write(reinterpret_cast<char*>(&h), 4); } if (one.empty() && jobs.empty()) return 0; }
    if (o.fine && !Develop::works()) { std::fprintf(stderr, "--fine needs a processor and a compiler with AVX2\n"); return 1; }
    if (!glfwInit()) { std::fprintf(stderr, "No display\n"); return 1; } glfwWindowHint(GLFW_CONTEXT_VERSION_MAJOR, 3); glfwWindowHint(GLFW_CONTEXT_VERSION_MINOR, 3); glfwWindowHint(GLFW_OPENGL_PROFILE, GLFW_OPENGL_CORE_PROFILE); glfwWindowHint(GLFW_OPENGL_FORWARD_COMPAT, GLFW_TRUE); glfwWindowHint(GLFW_VISIBLE, GLFW_FALSE);
    GLFWwindow* win = glfwCreateWindow(64, 64, "film", nullptr, nullptr); if (!win) { std::fprintf(stderr, "OpenGL 3.3 is needed\n"); return 1; } glfwMakeContextCurrent(win); loadGL([](const char* n) { return reinterpret_cast<void*>(glfwGetProcAddress(n)); });
    double t = seconds(); World world = makeWorld(true); auto stage = std::make_unique<Stage>(world, o.w, o.h, o.iw, o.ih, o.fine); world = World{}; std::printf("ready after %.1f s\n", seconds() - t); std::fflush(stdout);
    if (!jobs.empty()) { std::ifstream f(jobs); std::string line; while (std::getline(f, line)) { std::istringstream in(line); std::vector<std::string> a; std::string w; while (in >> w) a.push_back(w); if (!a.empty()) job(*stage, a, o); } } else job(*stage, one, o);
    stage.reset(); glfwDestroyWindow(win); glfwTerminate(); return 0;
}
