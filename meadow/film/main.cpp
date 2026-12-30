// Plays shot files (written by film/director.py) and turns them into film.
//   meadow_film --movie out.mp4 shot.bin                  one shot as a film without sound
//   meadow_film --stills folder shot.bin:0,40,80 ...       single frames as pictures, for checking
//   meadow_film --jobs list.txt                            lines like the two above, without the program's name: the world is built only once
//   meadow_film --heights file                             the height of the ground on a grid, so the director knows where feet go
// Also: --size 1920x1080 (picture), --inner 960x540 (what is really drawn per frame), --warm 8, --crf 16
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

struct Options { int w = 1920, h = 1080, iw = 960, ih = 540, warm = 8, crf = 16; };
static double seconds() { return std::chrono::duration<double>(std::chrono::steady_clock::now().time_since_epoch()).count(); }
static void job(Stage& stage, const std::vector<std::string>& a, const Options& o) {
    if (a.size() < 3) { std::fprintf(stderr, "A job needs --movie or --stills, a place to write to, and a shot\n"); return; } std::vector<uint8_t> px(size_t(o.w) * o.h * 4); glfwPollEvents();
    if (a[0] == "--stills") for (size_t k = 2; k < a.size(); k++) {
        size_t c = a[k].rfind(':'); std::string file = a[k].substr(0, c), name = file.substr(file.find_last_of('/') + 1); name = name.substr(0, name.find('.')); Shot s = Shot::load(file, stage.toys()); stage.begin(s); std::stringstream list(c == std::string::npos ? "0" : a[k].substr(c + 1)); std::string n;
        while (std::getline(list, n, ',')) { int f = std::min(std::max(0, std::atoi(n.c_str())), s.frames - 1); double t = seconds(); stage.draw(f, true); stage.warm(f, o.warm); stage.read(px.data()); char out[600]; std::snprintf(out, sizeof out, "%s/%s_%04d.jpg", a[1].c_str(), name.c_str(), f); stbi_flip_vertically_on_write(1); stbi_write_jpg(out, o.w, o.h, 4, px.data(), 90); std::printf("%s  %.1f s\n", out, seconds() - t); std::fflush(stdout); }
    } else {
        Shot s = Shot::load(a[2], stage.toys()); stage.begin(s); double t = seconds(); std::string part = a[1] + ".part.mp4"; char cmd[900]; std::snprintf(cmd, sizeof cmd, "ffmpeg -v error -y -f rawvideo -pix_fmt rgba -s %dx%d -r 24 -i - -vf vflip,format=yuv420p -c:v libx264 -preset veryfast -crf %d -threads 1 -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 \"%s\"", o.w, o.h, o.crf, part.c_str());
        FILE* p = popen(cmd, "w"); if (!p) { std::fprintf(stderr, "ffmpeg is missing\n"); std::exit(1); }
        for (int f = 0; f < s.frames; f++) { stage.draw(f, f == 0); if (f == 0) stage.warm(0, o.warm); stage.read(px.data()); if (std::fwrite(px.data(), 1, px.size(), p) != px.size()) { std::fprintf(stderr, "ffmpeg stopped\n"); std::exit(1); } }
        if (pclose(p) != 0 || std::rename(part.c_str(), a[1].c_str()) != 0) { std::fprintf(stderr, "could not write %s\n", a[1].c_str()); std::exit(1); } std::printf("%s  %d frames  %.2f s each\n", a[1].c_str(), s.frames, (seconds() - t) / s.frames); std::fflush(stdout);
    }
}
int main(int argc, char** argv) {
    Options o; std::vector<std::string> one; std::string jobs, heights;
    for (int i = 1; i < argc; i++) { std::string k = argv[i]; auto next = [&] { return std::string(i + 1 < argc ? argv[++i] : ""); }; if (k == "--size") std::sscanf(next().c_str(), "%dx%d", &o.w, &o.h); else if (k == "--inner") std::sscanf(next().c_str(), "%dx%d", &o.iw, &o.ih); else if (k == "--warm") o.warm = std::atoi(next().c_str()); else if (k == "--crf") o.crf = std::atoi(next().c_str()); else if (k == "--jobs") jobs = next(); else if (k == "--heights") heights = next(); else one.push_back(k); }
    if (!heights.empty()) { std::ofstream f(heights, std::ios::binary); float head[4] = {-20, -80, .1f, 0}; int n[2] = {500, 960}; f.write(reinterpret_cast<char*>(head), 16); f.write(reinterpret_cast<char*>(n), 8); for (int z = 0; z < n[1]; z++) for (int x = 0; x < n[0]; x++) { float h = groundHeight(head[0] + x * head[2], head[1] + z * head[2]); f.write(reinterpret_cast<char*>(&h), 4); } if (one.empty() && jobs.empty()) return 0; }
    if (!glfwInit()) { std::fprintf(stderr, "No display\n"); return 1; } glfwWindowHint(GLFW_CONTEXT_VERSION_MAJOR, 3); glfwWindowHint(GLFW_CONTEXT_VERSION_MINOR, 3); glfwWindowHint(GLFW_OPENGL_PROFILE, GLFW_OPENGL_CORE_PROFILE); glfwWindowHint(GLFW_OPENGL_FORWARD_COMPAT, GLFW_TRUE); glfwWindowHint(GLFW_VISIBLE, GLFW_FALSE);
    GLFWwindow* win = glfwCreateWindow(64, 64, "film", nullptr, nullptr); if (!win) { std::fprintf(stderr, "OpenGL 3.3 is needed\n"); return 1; } glfwMakeContextCurrent(win); loadGL([](const char* n) { return reinterpret_cast<void*>(glfwGetProcAddress(n)); });
    double t = seconds(); World world = makeWorld(true); auto stage = std::make_unique<Stage>(world, o.w, o.h, o.iw, o.ih); world = World{}; std::printf("ready after %.1f s\n", seconds() - t); std::fflush(stdout);
    if (!jobs.empty()) { std::ifstream f(jobs); std::string line; while (std::getline(f, line)) { std::istringstream in(line); std::vector<std::string> a; std::string w; while (in >> w) a.push_back(w); if (!a.empty()) job(*stage, a, o); } } else job(*stage, one, o);
    stage.reset(); glfwDestroyWindow(win); glfwTerminate(); return 0;
}
