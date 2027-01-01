#include "gl.h"
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <fstream>
#include <map>
#include <sstream>
#include <vector>

#define X(T, N) PFNGL##T##PROC gl##N = nullptr;
GL_FUNCTIONS(X)
#undef X

static void* (*lookUp)(const char*) = nullptr;
void* extraGL(const char* name) { return lookUp ? lookUp(name) : nullptr; }
void loadGL(void* (*getProc)(const char*)) {
    lookUp = getProc;
#define X(T, N) gl##N = reinterpret_cast<PFNGL##T##PROC>(getProc("gl" #N)); if (!gl##N) { std::fprintf(stderr, "This computer's graphics driver has no gl" #N " (OpenGL 3.3 is needed)\n"); std::exit(1); }
    GL_FUNCTIONS(X)
#undef X
}

std::string shaderFolder() {
    for (const char* d : {"shaders", SHADER_DIR}) if (std::ifstream(std::string(d) + "/scene.frag")) return d;
    return SHADER_DIR;
}

// Reads a shader and replaces every line  #include "file"  by that file.
static std::string readShader(const std::string& name) {
    std::ifstream f(shaderFolder() + "/" + name); if (!f) { std::fprintf(stderr, "Cannot open shader %s\n", name.c_str()); std::exit(1); }
    std::string out, line;
    while (std::getline(f, line)) {
        size_t a = line.find("#include \"");
        if (a == 0) { size_t b = line.find('"', 10); out += readShader(line.substr(10, b - 10)); } else out += line + "\n";
    }
    return out;
}

static GLuint compile(GLenum type, const std::string& name, const std::string& defines) {
    std::string src = "#version 330 core\n" + defines + readShader(name); const char* p = src.c_str(); GLuint s = glCreateShader(type); glShaderSource(s, 1, &p, nullptr); glCompileShader(s);
    GLint ok; glGetShaderiv(s, GL_COMPILE_STATUS, &ok);
    if (!ok) {
        char log[4096]; glGetShaderInfoLog(s, sizeof log, nullptr, log); std::fprintf(stderr, "Shader %s:\n%s\n", name.c_str(), log);
        std::istringstream in(src); std::string l; int n = 0, want = 0; if (const char* c = std::strchr(log, ':')) want = std::atoi(c + 1);  // show the line the driver complains about
        while (std::getline(in, l)) if (++n >= want - 1 && n <= want + 1) std::fprintf(stderr, "%5d  %s\n", n, l.c_str());
        std::exit(1);
    }
    return s;
}

void Program::load(const std::string& vert, const std::string& frag, const std::string& defines) {
    if (id) glDeleteProgram(id);
    GLuint v = compile(GL_VERTEX_SHADER, vert, defines), f = compile(GL_FRAGMENT_SHADER, frag, defines); id = glCreateProgram(); glAttachShader(id, v); glAttachShader(id, f); glLinkProgram(id); glDeleteShader(v); glDeleteShader(f);
    GLint ok; glGetProgramiv(id, GL_LINK_STATUS, &ok); if (!ok) { char log[4096]; glGetProgramInfoLog(id, sizeof log, nullptr, log); std::fprintf(stderr, "Linking %s + %s:\n%s\n", vert.c_str(), frag.c_str(), log); std::exit(1); }
}

void bindTexture(int unit, GLuint tex, GLenum target) { glActiveTexture(GL_TEXTURE0 + unit); glBindTexture(target, tex); }
