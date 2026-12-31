#include <string_view>
#include <unordered_map>
#include <type_traits>
#include "stage.h"
#include <algorithm>
#include <cstddef>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <ctime>
#include <fstream>
#include <sstream>
#include "person.h"

namespace {
enum { Ground, Paving, Masonry, Stone, Bark, Iron, Glass, Grass, LeafMat, FarTreeMat };   // must match shaders/scene.frag
const bool timing = std::getenv("MEADOW_TIMES") != nullptr; double clockAt = 0;
double cpu() { timespec t; clock_gettime(CLOCK_PROCESS_CPUTIME_ID, &t); return double(t.tv_sec) * 1e3 + double(t.tv_nsec) * 1e-6; }
// The software renderer stores up drawing jobs faster than it finishes them, more than a gigabyte of them. After every so many triangles this waits until the batch before is done
PFNGLFENCESYNCPROC fence = nullptr; PFNGLCLIENTWAITSYNCPROC await = nullptr; PFNGLDELETESYNCPROC forget = nullptr; PFNGLFLUSHPROC send = nullptr;
long batch = std::getenv("MEADOW_BATCH") ? std::atol(std::getenv("MEADOW_BATCH")) : 400000, waiting = 0; GLsync earlier = nullptr;
void pace(long triangles) {
    if (batch <= 0 || (waiting += triangles) < batch) return; waiting = 0; GLsync here = fence(GL_SYNC_GPU_COMMANDS_COMPLETE, 0);
    if (earlier) { await(earlier, GL_SYNC_FLUSH_COMMANDS_BIT, GLuint64(60) * 1000000000); forget(earlier); } else send(); earlier = here;
}
void lap(const char* name) { pace(batch / 4); if (!timing) return; glFinish(); double n = cpu(); if (name) std::printf("%s %.0f  ", name, n - clockAt); clockAt = cpu(); }
PFNGLCOPYIMAGESUBDATAPROC copyImage = nullptr;
constexpr int momentSize = sizeof(Moment) / 4, personSize = 1 + BoneCount * 12 + 24;
int thingSize(int bones) { return 1 + bones * 12 + 8; }
float halton(int i, int b) { float f = 1, r = 0; while (i > 0) { f /= b; r += f * (i % b); i /= b; } return r; }
Planes planesOf(const mat4& m) { Planes r; for (int k = 0; k < 6; k++) { int a = k / 2; float s = k & 1 ? -1.f : 1.f; vec4 v{m.at(3, 0) + s * m.at(a, 0), m.at(3, 1) + s * m.at(a, 1), m.at(3, 2) + s * m.at(a, 2), m.at(3, 3) + s * m.at(a, 3)}; float l = length(vec3{v.x, v.y, v.z}); r.p[k] = {v.x / l, v.y / l, v.z / l, v.w / l}; } return r; }
mat4 crop(vec4 b) { mat4 m{}; m.at(0, 0) = 1 / (b.z - b.x); m.at(0, 3) = (1 - b.x - b.z) / (b.z - b.x); m.at(1, 1) = 1 / (b.w - b.y); m.at(1, 3) = (1 - b.y - b.w) / (b.w - b.y); m.at(2, 2) = m.at(3, 3) = 1; return m; }   // makes a part of the picture the whole picture
bool sees(const Planes& f, vec3 c, float r, int count = 6) { for (int k = 0; k < count; k++) if (f.p[k].x * c.x + f.p[k].y * c.y + f.p[k].z * c.z + f.p[k].w < -r) return false; return true; }
constexpr int fineLeaf = 144;   // corners of a flying leaf (fineCorner in shaders/leaf.vert)
const char* const vertexOf[] = {"mesh.vert", "grass.vert", "leaf.vert", "far.vert", "hero.vert", "film/toy.vert"}; const char* const fragmentOf[] = {"scene.frag", "scene.frag", "scene.frag", "scene.frag", "hero.frag", "film/toy.frag"};
const float solidCell[6] = {0, .010f, .022f, .045f, .09f, .18f};
// Joins all points inside a small cube to one and leaves out the triangles that vanish. key(i): what must not be joined, like the two sides of a thin wall
template <class P, class K> void joinPoints(size_t points, const std::vector<uint32_t>& in, size_t from, size_t to, float cell, P pos, K key, std::vector<uint32_t>& out) {
    static std::unordered_map<uint64_t, uint32_t> seen; seen.clear(); (void)points; auto one = [&](uint32_t i) { vec3 p = pos(i); auto q = [&](float x) { return uint64_t(int64_t(std::floor(x / cell)) + 65536) & 0x1ffff; }; return seen.emplace(q(p.x) | q(p.y) << 17 | q(p.z) << 34 | uint64_t(key(i)) << 51, i).first->second; };
    for (size_t i = from; i + 2 < to; i += 3) { uint32_t x = one(in[i]), y = one(in[i + 1]), z = one(in[i + 2]); if (x != y && y != z && z != x) { out.push_back(x); out.push_back(y); out.push_back(z); } }
}
uint32_t sideOf(vec3 n) { return uint32_t(n.x > 0) | uint32_t(n.y > 0) << 1 | uint32_t(n.z > 0) << 2; }
const float levelCell[4] = {0, .0035f, .008f, .02f};   // Body: size of the cubes whose points are joined, in metres
const char* FILM = "#define FILM\n"; enum { Wet = 1, Path = 2, Hill = 4 };
// Building the bodies takes twenty seconds, so they are kept in a file next to the program
void figuresAndToys(std::vector<HeroMesh>& people, std::vector<ToyMesh>& toys) {
    const char* file = "figures.cache"; const std::string stamp = std::string(figureStamp()) + toyStamp(); auto save = [](std::ofstream& f, const auto& v) { uint64_t n = v.size(); f.write(reinterpret_cast<const char*>(&n), 8); f.write(reinterpret_cast<const char*>(v.data()), std::streamsize(n * sizeof v[0])); }; auto load = [](std::ifstream& f, auto& v) { uint64_t n = 0; f.read(reinterpret_cast<char*>(&n), 8); if (!f || n > (1u << 28)) return; v.resize(n); f.read(reinterpret_cast<char*>(v.data()), std::streamsize(n * sizeof v[0])); };
    if (std::ifstream f(file, std::ios::binary); f) { std::string s; load(f, s); if (s == stamp) { for (auto& p : people) { load(f, p.v); load(f, p.i); } uint64_t n = 0; f.read(reinterpret_cast<char*>(&n), 8); toys.resize(n); for (auto& t : toys) { load(f, t.name); f.read(reinterpret_cast<char*>(&t.bones), 4); load(f, t.v); load(f, t.i); } if (f) return; } }
    for (int k = 1; k < int(Figure::Count); k++) people[size_t(k)] = makeFigure(Figure(k)); toys = makeToys(); std::string part = std::string(file) + std::to_string(std::clock()); { std::ofstream f(part, std::ios::binary); save(f, stamp); for (auto& p : people) { save(f, p.v); save(f, p.i); } uint64_t n = toys.size(); f.write(reinterpret_cast<char*>(&n), 8); for (auto& t : toys) { save(f, t.name); f.write(reinterpret_cast<char*>(&t.bones), 4); save(f, t.v); save(f, t.i); } } std::rename(part.c_str(), file);
}
}  // namespace

Shot Shot::load(const std::string& file, const std::vector<ToyMesh>& toys) {
    std::ifstream f(file, std::ios::binary); if (!f) { std::fprintf(stderr, "Cannot open %s\n", file.c_str()); std::exit(1); } Shot s; std::string line; std::vector<std::pair<char, int>> stills;
    auto need = [&](bool ok, const char* what) { if (!ok) { std::fprintf(stderr, "%s: %s (%s)\n", file.c_str(), what, line.c_str()); std::exit(1); } };
    while (std::getline(f, line) && line != "DATA") {
        std::istringstream in(line); std::string k; in >> k;
        if (k == "SHOT") { int m = 0; in >> s.frames >> m; need(m == momentSize, "the settings of a frame do not match this program"); }
        else if (k == "person") { int q; in >> q; s.people.push_back(q); }
        else if (k == "thing") { std::string n; int b; in >> n >> b; int q = -1; for (size_t i = 0; i < toys.size(); i++) if (toys[i].name == n) q = int(i); need(q >= 0 && toys[size_t(q)].bones == b, "unknown thing, or a wrong number of bones"); s.things.push_back({q, b}); }
        else if (k == "rope") { Rope r{}; int mv; in >> r.points >> r.radius >> r.color.x >> r.color.y >> r.color.z >> mv; r.moves = mv; s.ropes.push_back(r); if (!r.moves) stills.push_back({'r', int(s.ropes.size()) - 1}); }
        else if (k == "leaves") { Leaves l{}; int mv; in >> l.count >> mv; l.moves = mv; s.leaves.push_back(l); if (!l.moves) stills.push_back({'l', int(s.leaves.size()) - 1}); }
        else if (k == "sign") { Sign g{}; int gr; in >> g.w >> g.h >> gr; g.ground = gr; for (float& c : g.corner) in >> c; s.signs.push_back(g); stills.push_back({'s', int(s.signs.size()) - 1}); }
        else if (k == "card") { Card c{}; in >> c.w >> c.h; s.cards.push_back(c); stills.push_back({'c', int(s.cards.size()) - 1}); } else need(false, "unknown line");
    }
    for (auto [k, i] : stills) {
        if (k == 'r' || k == 'l') { auto& to = k == 'r' ? s.ropes[size_t(i)].still : s.leaves[size_t(i)].still; to.resize(size_t(k == 'r' ? s.ropes[size_t(i)].points * 3 : s.leaves[size_t(i)].count * 12)); f.read(reinterpret_cast<char*>(to.data()), std::streamsize(to.size() * 4)); }
        else { auto& to = k == 's' ? s.signs[size_t(i)].px : s.cards[size_t(i)].px; int w = k == 's' ? s.signs[size_t(i)].w : s.cards[size_t(i)].w, h = k == 's' ? s.signs[size_t(i)].h : s.cards[size_t(i)].h; to.resize(size_t(w) * h * 4); f.read(reinterpret_cast<char*>(to.data()), std::streamsize(to.size())); }
    }
    s.stride = momentSize + int(s.people.size()) * personSize; for (auto& t : s.things) s.stride += thingSize(t.bones); for (auto& r : s.ropes) if (r.moves) s.stride += r.points * 3; for (auto& l : s.leaves) if (l.moves) s.stride += l.count * 12; s.stride += int(s.signs.size()) * 2 + int(s.cards.size()) * 4;
    s.data.resize(size_t(s.stride) * s.frames); f.read(reinterpret_cast<char*>(s.data.data()), std::streamsize(s.data.size() * 4)); line = std::to_string(f.gcount()); need(size_t(f.gcount()) == s.data.size() * 4, "the file is too short"); return s;
}

// ---- setting up
Stage::Target Stage::makeTarget(int tw, int th, GLenum format, bool depth, bool smooth) {
    Target t; t.w = tw; t.h = th; glGenFramebuffers(1, &t.fbo); glBindFramebuffer(GL_FRAMEBUFFER, t.fbo); auto params = [](bool linear) { for (GLenum q : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D, q, linear ? GL_LINEAR : GL_NEAREST); for (GLenum q : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, q, GL_CLAMP_TO_EDGE); };
    glGenTextures(1, &t.color); glBindTexture(GL_TEXTURE_2D, t.color); glTexImage2D(GL_TEXTURE_2D, 0, GLint(format), tw, th, 0, GL_RGBA, GL_FLOAT, nullptr); params(smooth); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, t.color, 0);
    if (depth) { glGenTextures(1, &t.depth); glBindTexture(GL_TEXTURE_2D, t.depth); glTexImage2D(GL_TEXTURE_2D, 0, GL_DEPTH_COMPONENT32F, tw, th, 0, GL_DEPTH_COMPONENT, GL_FLOAT, nullptr); params(false); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, t.depth, 0); }
    if (glCheckFramebufferStatus(GL_FRAMEBUFFER) != GL_FRAMEBUFFER_COMPLETE) { std::fprintf(stderr, "Could not create a %dx%d picture buffer\n", tw, th); std::exit(1); } return t;
}
void Stage::full() { glBindVertexArray(empty); glDrawArrays(GL_TRIANGLES, 0, 3); }
// Many meshes store the same corner once per triangle. Shared corners are worked out only once
Mesh share(const Mesh& m) {
    Mesh r; r.i.reserve(m.i.size()); std::unordered_map<std::string_view, uint32_t> seen; seen.reserve(m.v.size()); std::vector<uint32_t> to(m.v.size());
    for (size_t k = 0; k < m.v.size(); k++) { auto [at, fresh] = seen.emplace(std::string_view(reinterpret_cast<const char*>(&m.v[k]), sizeof(Vertex)), uint32_t(r.v.size())); if (fresh) r.v.push_back(m.v[k]); to[k] = at->second; }
    for (uint32_t k : m.i) r.i.push_back(to[k]); return r;
}
// Sorts the triangles of every level by part, so that each part can be drawn with a program of its own
template <class F> void Stage::sortParts(std::vector<uint32_t>& all, Body& b, F key) {
    for (int l = 0; l < Levels; l++) {
        std::map<int, std::vector<uint32_t>> by; for (int i = b.first[l]; i < b.first[l] + b.size[l]; i += 3) { auto& to = by[key(&all[size_t(i)])]; to.insert(to.end(), all.begin() + i, all.begin() + i + 3); }
        int at = b.first[l]; for (auto& [k, t] : by) { std::copy(t.begin(), t.end(), all.begin() + at); b.groups[l].push_back({k, at, int(t.size())}); at += int(t.size()); }
    }
}
// The program for exactly this: made when it is first needed
const Program& Stage::special(Kind k, int part, int outfit, int needs) {
    const int id = 1000 + (((needs * 8 + outfit) * 32 + part + 1) * Kinds + k); auto f = programs.find(id); if (f != programs.end()) return f->second;
    std::string d = FILM; if (part >= 0) d += k == PersonKind ? "#define PART " + std::to_string(part == 8 ? 0 : part) + (part == 8 ? "\n#define NOFACE\n" : "\n") : "#define MAT " + std::to_string(part) + "\n"; if (k == PersonKind) d += "#define OUTFIT " + std::to_string(outfit) + "\n"; if (!(needs & Wet)) d += "#define DRY\n"; if (!(needs & Path)) d += "#define NOPATH\n"; if (!(needs & Hill)) d += "#define NOHILL\n";
    Program& p = programs[id]; p.load(vertexOf[k], fragmentOf[k], d); return p;
}
void Stage::addSolid(const Mesh& whole, int material) {
    const Mesh mesh = share(whole);
    // sort the triangles by place (their order inside a patch stays), so patches out of sight can be left out
    Body b; size_t n = mesh.i.size() / 3; struct Key { int64_t cell; uint32_t i; }; std::vector<Key> key(n); auto q = [](float x) { return int64_t(std::floor(x / 7.f)) + 4096; };
    for (size_t i = 0; i < n; i++) { vec3 p = (mesh.v[mesh.i[i * 3]].pos + mesh.v[mesh.i[i * 3 + 1]].pos + mesh.v[mesh.i[i * 3 + 2]].pos) * (1 / 3.f); key[i] = {(q(p.x) << 20) | q(p.z), uint32_t(i)}; }
    std::stable_sort(key.begin(), key.end(), [](const Key& x, const Key& y) { return x.cell < y.cell; }); std::vector<uint32_t> order(n * 3); for (size_t i = 0; i < n; i++) for (size_t k = 0; k < 3; k++) order[i * 3 + k] = mesh.i[size_t(key[i].i) * 3 + k];
    for (size_t x = 0; x < n;) { size_t y = x; int needs = 0; vec3 lo{1e9f, 1e9f, 1e9f}, hi = -lo; for (; y < n && key[y].cell == key[x].cell; y++) for (size_t k = 0; k < 3; k++) { vec3 p = mesh.v[order[y * 3 + k]].pos; lo = {std::min(lo.x, p.x), std::min(lo.y, p.y), std::min(lo.z, p.z)}; hi = {std::max(hi.x, p.x), std::max(hi.y, p.y), std::max(hi.z, p.z)}; if (std::hypot(p.x, p.z) > 89) needs |= Hill; }
        if (lo.y < .02f) needs |= Wet; for (size_t t = x; t < y && material == Ground; t++) { const Vertex &q0 = mesh.v[order[t * 3]], &q1 = mesh.v[order[t * 3 + 1]], &q2 = mesh.v[order[t * 3 + 2]]; float l = std::min(q0.uv.x, std::min(q1.uv.x, q2.uv.x)), r = std::max(q0.uv.x, std::max(q1.uv.x, q2.uv.x)); if (l < 1.7f && r > -1.7f && std::max(q0.extra.x, std::max(q1.extra.x, q2.extra.x)) > .4f) { needs |= Path; break; } }
        b.chunks.push_back({(lo + hi) * .5f, length(hi - lo) * .5f + .15f, int(x * 3), int((y - x) * 3), needs}); x = y; }
    std::vector<uint32_t> more; b.simple[0] = b.chunks; if (material == Bark || material == Stone || material == Iron) for (int l = 1; l < SolidLevels; l++) for (const Chunk& k : b.chunks) { size_t was = more.size(); joinPoints(mesh.v.size(), order, size_t(k.first), size_t(k.first + k.count), solidCell[l], [&](uint32_t i) { return mesh.v[i].pos; }, [&](uint32_t i) { return sideOf(mesh.v[i].normal); }, more); b.simple[l].push_back({k.mid, k.r, int(order.size() + was), int(more.size() - was)}); }
    order.insert(order.end(), more.begin(), more.end());
    GLuint v[2]; glGenVertexArrays(1, &b.vao); glBindVertexArray(b.vao); glGenBuffers(2, v); glBindBuffer(GL_ARRAY_BUFFER, v[0]); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(mesh.v.size() * sizeof(Vertex)), mesh.v.data(), GL_STATIC_DRAW); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, v[1]); glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(order.size() * 4), order.data(), GL_STATIC_DRAW);
    auto attr = [](GLuint i, int c, GLenum type, size_t off) { glEnableVertexAttribArray(i); glVertexAttribPointer(i, c, type, type == GL_UNSIGNED_BYTE, sizeof(Vertex), (void*)off); }; attr(0, 3, GL_FLOAT, offsetof(Vertex, pos)); attr(1, 3, GL_FLOAT, offsetof(Vertex, normal)); attr(2, 2, GL_FLOAT, offsetof(Vertex, uv)); attr(3, 4, GL_UNSIGNED_BYTE, offsetof(Vertex, color)); attr(4, 2, GL_FLOAT, offsetof(Vertex, extra));
    b.count = int(order.size()); if (timing) std::printf("solid %d: %zu triangles, %zu patches, corners %zu of %zu\n", material, n, b.chunks.size(), mesh.v.size(), whole.v.size()); solids.push_back(std::move(b)); solidMaterial.push_back(material);
}
void Stage::instance(const Flock& f, int first) { glBindBuffer(GL_ARRAY_BUFFER, f.vbo); size_t off = size_t(first) * f.stride; int s = f.slot; for (int n : f.sizes) { glVertexAttribPointer(GLuint(s++), n, GL_FLOAT, GL_FALSE, f.stride, (void*)off); off += size_t(n) * 4; } }
void Stage::addFlock(Kind k, int material, const float* data, size_t n, std::vector<int> sizes, int vertices, int rows, float cell, const Mesh* given) {
    Mesh shared; const Mesh* shape = given; if (given) { shared = share(*given); shape = &shared; if (timing) std::printf("tree: corners %zu of %zu\n", shared.v.size(), given->v.size()); }
    if (!n) return; Flock f{}; f.kind = k; f.material = material; f.sizes = sizes; f.vertices = vertices; f.rows = rows; int floats = 0; for (int s : sizes) floats += s; f.stride = floats * 4;
    // sort by place, so whole patches can be left out; inside a patch the order is random, so any first part of it is an even selection
    struct Key { int64_t cell; uint32_t mix, i; }; std::vector<Key> key(n); for (size_t i = 0; i < n; i++) { const float* p = data + i * floats; auto q = [&](float x) { return int64_t(std::floor(x / cell)) + 4096; }; key[i] = {(q(p[0]) << 40) | (q(p[2]) << 20) | (k == LeafKind ? q(p[1]) : 0), uint32_t(i * 2654435761u), uint32_t(i)}; }
    std::sort(key.begin(), key.end(), [](const Key& a, const Key& b) { return a.cell != b.cell ? a.cell < b.cell : a.mix < b.mix; }); std::vector<float> sorted(n * size_t(floats)); for (size_t i = 0; i < n; i++) std::memcpy(&sorted[i * floats], data + size_t(key[i].i) * floats, size_t(floats) * 4);
    for (size_t a = 0; a < n;) { size_t b = a; vec3 lo{1e9f, 1e9f, 1e9f}, hi = -lo; float big = 0; for (; b < n && key[b].cell == key[a].cell; b++) { const float* p = &sorted[b * floats]; lo = {std::min(lo.x, p[0]), std::min(lo.y, p[1]), std::min(lo.z, p[2])}; hi = {std::max(hi.x, p[0]), std::max(hi.y, p[1]), std::max(hi.z, p[2])}; big = std::max(big, p[3]); } f.chunks.push_back({(lo + hi) * .5f, length(hi - lo) * .5f + big, int(a), int(b - a)}); a = b; }
    GLuint b[2]; glGenVertexArrays(1, &f.vao); glBindVertexArray(f.vao); glGenBuffers(1, &f.vbo);
    if (shape) { glGenBuffers(2, b); glBindBuffer(GL_ARRAY_BUFFER, b[0]); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(shape->v.size() * sizeof(Vertex)), shape->v.data(), GL_STATIC_DRAW); for (size_t off : {offsetof(Vertex, pos), offsetof(Vertex, normal)}) { glEnableVertexAttribArray(GLuint(f.slot)); glVertexAttribPointer(GLuint(f.slot++), 3, GL_FLOAT, GL_FALSE, sizeof(Vertex), (void*)off); } glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, b[1]); glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(shape->i.size() * 4), shape->i.data(), GL_STATIC_DRAW); f.vertices = int(shape->i.size()); }
    glBindBuffer(GL_ARRAY_BUFFER, f.vbo); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(sorted.size() * 4), sorted.data(), GL_STATIC_DRAW); for (size_t s = 0; s < sizes.size(); s++) { glEnableVertexAttribArray(GLuint(f.slot + int(s))); glVertexAttribDivisor(GLuint(f.slot + int(s)), 1); } instance(f, 0); flocks.push_back(std::move(f));
}

Stage::Stage(const World& wo, int ow, int oh, int iw, int ih, bool fine) : outW(ow), outH(oh), w(iw), h(ih), lamps(wo.lamps) {
    if (fine) dark = std::make_unique<Develop>(ow, oh, iw, ih); const int tw = fine ? 16 : outW, th = fine ? 16 : outH;   // then the big pictures are not kept here
    glEnable(GL_DEPTH_TEST); glDepthFunc(GL_LEQUAL); glGenVertexArrays(1, &empty); tex = makeTextures();
    if (fine) { const char* e = std::getenv("MEADOW_BIAS"); bias = e ? float(std::atof(e)) : -.8f; for (const Surface* q : {&tex.paving, &tex.masonry, &tex.rock, &tex.bark, &tex.knit, &tex.twill, &tex.skin, &tex.strands}) for (GLuint t : {q->map, q->normal}) { glBindTexture(GL_TEXTURE_2D, t); glTexParameterf(GL_TEXTURE_2D, GL_TEXTURE_LOD_BIAS, q == &tex.knit || q == &tex.twill ? bias * .35f : bias); } }   // the finished picture is twice as fine as a drawing, so its textures must be too
    const uint8_t one[4] = {255, 255, 255, 255}; glGenTextures(1, &white); glBindTexture(GL_TEXTURE_2D, white); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, 1, 1, 0, GL_RGBA, GL_UNSIGNED_BYTE, one); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_NEAREST);
    addSolid(wo.ground, Ground); addSolid(wo.paving, Paving); addSolid(wo.masonry, Masonry); addSolid(wo.stone, Stone); addSolid(wo.bark, Bark); addSolid(wo.iron, Iron); addSolid(wo.glass, Glass);
    addFlock(GrassKind, Grass, &wo.grassNear[0].root.x, wo.grassNear.size(), {4, 4}, 11, 5, 3); addFlock(GrassKind, Grass, &wo.grassFar[0].root.x, wo.grassFar.size(), {4, 4}, 5, 2, 9); addFlock(GrassKind, Grass, &wo.grassOverPath[0].root.x, wo.grassOverPath.size(), {4, 4}, 9, 4, 3);
    addFlock(LeafKind, LeafMat, &wo.leaves[0].pos.x, wo.leaves.size(), {4, 4, 4}, 12, 0, 4); addFlock(FarKind, FarTreeMat, &wo.roundTrees[0].pos.x, wo.roundTrees.size(), {4, 1}, 0, 0, 50, &wo.roundTree); addFlock(FarKind, FarTreeMat, &wo.pineTrees[0].pos.x, wo.pineTrees.size(), {4, 1}, 0, 1, 50, &wo.pineTree);
    std::vector<HeroMesh> made(size_t(Figure::Count)); figuresAndToys(made, toyMeshes);
    for (int k = 1; k < int(Figure::Count); k++) {
        // the same figure four times: complete, then with all points inside a small cube joined to one
        const HeroMesh& g = made[size_t(k)]; Body& b = figures[k]; std::vector<uint32_t> all = g.i; b.size[0] = int(g.i.size());
        for (int l = 1; l < Levels; l++) { b.first[l] = int(all.size()); joinPoints(g.v.size(), g.i, 0, g.i.size(), levelCell[l], [&](uint32_t q) { return g.v[q].pos; }, [&](uint32_t q) { return sideOf(g.v[q].normal) | uint32_t(g.v[q].bone[0]) << 3; }, all); b.size[l] = int(all.size()) - b.first[l]; }
        // which part of the body is a triangle? Close to a border it stays "mixed" (-1). 8: skin away from the face
        sortParts(all, b, [&](const uint32_t* t) {
            int part = -1; bool face = false; for (int c = 0; c < 3; c++) { const HeroVertex& q = g.v[t[c]]; int a = 0; for (int i = 1; i < 8; i++) if (q.parts[i] < q.parts[a]) a = i; for (int i = 0; i < 8; i++) if (i != a && q.parts[i] < q.parts[a] + .014f) return -1; if (c && a != part) return -1; part = a; }
            const vec3 &x = g.v[t[0]].pos, &y = g.v[t[1]].pos, &z = g.v[t[2]].pos; face = std::max(x.z, std::max(y.z, z.z)) > .11f && std::max(x.y, std::max(y.y, z.y)) > .87f && std::min(x.y, std::min(y.y, z.y)) < 1.26f; return part == 0 && !face ? 8 : part; });
        GLuint v[2]; glGenVertexArrays(1, &b.vao); glBindVertexArray(b.vao); glGenBuffers(2, v); glBindBuffer(GL_ARRAY_BUFFER, v[0]); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(g.v.size() * sizeof(HeroVertex)), g.v.data(), GL_STATIC_DRAW); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, v[1]); glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(all.size() * 4), all.data(), GL_STATIC_DRAW); heroAttributes(); b.count = int(g.i.size());
        if (timing) std::printf("figure %d: %zu points, triangles %d %d %d %d\n", k, g.v.size(), b.size[0] / 3, b.size[1] / 3, b.size[2] / 3, b.size[3] / 3);
    }
    auto toyLayout = [] { auto attr = [](GLuint i, int n, GLenum type, size_t off) { glEnableVertexAttribArray(i); glVertexAttribPointer(i, n, type, GL_FALSE, sizeof(ToyVertex), (void*)off); }; attr(0, 3, GL_FLOAT, offsetof(ToyVertex, pos)); attr(1, 3, GL_FLOAT, offsetof(ToyVertex, normal)); attr(2, 3, GL_FLOAT, offsetof(ToyVertex, color)); attr(3, 3, GL_FLOAT, offsetof(ToyVertex, material)); attr(4, 4, GL_UNSIGNED_BYTE, offsetof(ToyVertex, bone)); attr(5, 4, GL_UNSIGNED_BYTE, offsetof(ToyVertex, weight)); };
    for (auto& t : toyMeshes) {
        Body b; vec3 lo{1e9f, 1e9f, 1e9f}, hi = -lo; for (auto& p : t.v) { lo = {std::min(lo.x, p.pos.x), std::min(lo.y, p.pos.y), std::min(lo.z, p.pos.z)}; hi = {std::max(hi.x, p.pos.x), std::max(hi.y, p.pos.y), std::max(hi.z, p.pos.z)}; } b.mid = (lo + hi) * .5f; b.r = length(hi - lo) * .5f * (t.bones > 1 ? 1.7f : 1.02f); std::vector<uint32_t> all = t.i; b.size[0] = int(t.i.size());
        for (int l = 1; l < Levels; l++) { b.first[l] = int(all.size()); joinPoints(t.v.size(), t.i, 0, t.i.size(), levelCell[l], [&](uint32_t q) { return t.v[q].pos; }, [&](uint32_t q) { return sideOf(t.v[q].normal) | uint32_t(t.v[q].bone[0]) << 3; }, all); b.size[l] = int(all.size()) - b.first[l]; }
        sortParts(all, b, [&](const uint32_t* q) { int a = int(t.v[q[0]].material + .5f); return int(t.v[q[1]].material + .5f) == a && int(t.v[q[2]].material + .5f) == a ? a : -1; });
        GLuint v[2]; glGenVertexArrays(1, &b.vao); glBindVertexArray(b.vao); glGenBuffers(2, v); glBindBuffer(GL_ARRAY_BUFFER, v[0]); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(t.v.size() * sizeof(ToyVertex)), t.v.data(), GL_STATIC_DRAW); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, v[1]); glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(all.size() * 4), all.data(), GL_STATIC_DRAW); toyLayout(); b.count = int(t.i.size()); if (timing) std::printf("%s %d %d %d %d, ", t.name.c_str(), b.size[0] / 3, b.size[1] / 3, b.size[2] / 3, b.size[3] / 3); toyBody.push_back(std::move(b));
    }
    glGenVertexArrays(1, &ropeVao); glBindVertexArray(ropeVao); glGenBuffers(2, ropeVbo); glBindBuffer(GL_ARRAY_BUFFER, ropeVbo[0]); glBindBuffer(GL_ELEMENT_ARRAY_BUFFER, ropeVbo[1]); toyLayout();
    glGenVertexArrays(1, &looseVao); glBindVertexArray(looseVao); glGenBuffers(3, looseVbo); for (GLuint s = 0; s < 9; s++) { glBindBuffer(GL_ARRAY_BUFFER, looseVbo[s / 3]); glEnableVertexAttribArray(s); glVertexAttribDivisor(s, 1); glVertexAttribPointer(s, 4, GL_FLOAT, GL_FALSE, 48, (void*)(size_t(s % 3) * 16)); }   // now, one drawing ago, and in the next one
    glGenVertexArrays(1, &signVao); glBindVertexArray(signVao); glGenBuffers(1, &signVbo); glBindBuffer(GL_ARRAY_BUFFER, signVbo); glEnableVertexAttribArray(0); glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 20, nullptr); glEnableVertexAttribArray(1); glVertexAttribPointer(1, 2, GL_FLOAT, GL_FALSE, 20, (void*)12);

    for (int k = 0; k < Kinds; k++) programs[DepthOnly * Kinds + k].load(vertexOf[k], "depth.frag", FILM); for (int k : {GrassKind, LeafKind}) programs[Moving * Kinds + k].load(vertexOf[k], "film/motion.frag", std::string(FILM) + "#define MOTION\n#define FORWARD\n"); const std::string moves = std::string(FILM) + (fine ? "#define FORWARD\n" : ""); motion[0].load("film/motion_person.vert", "film/motion.frag", moves); motion[1].load("film/motion_toy.vert", "film/motion.frag", moves);
    fog.load("full.vert", "fog.frag", FILM); fogHalf.load("full.vert", "fog.frag", std::string(FILM) + "#define HALF\n"); haze.load("full.vert", "film/haze.frag", FILM); down.load("full.vert", "bloom_down.frag", FILM); up.load("full.vert", "bloom_up.frag", FILM); ao.load("full.vert", "ao.frag", FILM); aoBlur.load("full.vert", "ao_blur.frag", FILM); sky.load("full.vert", "sky.frag", FILM); water.load("water.vert", "water.frag", FILM); blurP.load("full.vert", "film/blur.frag", FILM); widest.load("full.vert", "film/widest.frag", FILM); grow.load("full.vert", "film/grow.frag", FILM); finishP.load("full.vert", "film/finish.frag", FILM); sign.load("film/sign.vert", "film/sign.frag", FILM); card.load("film/card.vert", "film/card.frag", FILM);
    fence = reinterpret_cast<PFNGLFENCESYNCPROC>(extraGL("glFenceSync")); await = reinterpret_cast<PFNGLCLIENTWAITSYNCPROC>(extraGL("glClientWaitSync")); forget = reinterpret_cast<PFNGLDELETESYNCPROC>(extraGL("glDeleteSync")); send = reinterpret_cast<PFNGLFLUSHPROC>(extraGL("glFlush")); if (!fence || !await || !forget || !send) batch = 0;
    copyImage = reinterpret_cast<PFNGLCOPYIMAGESUBDATAPROC>(extraGL("glCopyImageSubData"));
    for (GLuint* t : {&shadowStill, &shadowTex}) {
        glGenTextures(1, t); glBindTexture(GL_TEXTURE_2D_ARRAY, *t); glTexImage3D(GL_TEXTURE_2D_ARRAY, 0, GL_DEPTH_COMPONENT32F, shadowSize, shadowSize, layers, 0, GL_DEPTH_COMPONENT, GL_FLOAT, nullptr); for (GLenum q : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glTexParameteri(GL_TEXTURE_2D_ARRAY, q, GL_LINEAR); for (GLenum q : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D_ARRAY, q, GL_CLAMP_TO_EDGE); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_COMPARE_MODE, GL_COMPARE_REF_TO_TEXTURE); glTexParameteri(GL_TEXTURE_2D_ARRAY, GL_TEXTURE_COMPARE_FUNC, GL_LEQUAL);
        GLuint* fb = t == &shadowStill ? fboStill : fboShadow; glGenFramebuffers(layers, fb); for (int i = 0; i < layers; i++) { glBindFramebuffer(GL_FRAMEBUFFER, fb[i]); glFramebufferTextureLayer(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, *t, 0, i); glDrawBuffer(GL_NONE); glReadBuffer(GL_NONE); }
    }
    glGenSamplers(1, &rawSampler); for (GLenum q : {GL_TEXTURE_MIN_FILTER, GL_TEXTURE_MAG_FILTER}) glSamplerParameteri(rawSampler, q, GL_NEAREST); for (GLenum q : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glSamplerParameteri(rawSampler, q, GL_CLAMP_TO_EDGE);
    sceneT = makeTarget(w, h, GL_RGBA16F, true); behind = makeTarget(w, h, GL_RGBA16F, true); mirror = makeTarget(w / 2, h / 2, GL_RGBA16F, true); mirrorFog = makeTarget(w / 2, h / 2, GL_RGBA16F, false); fogged = makeTarget(w, h, GL_RGBA16F, false); half = makeTarget(w / 2, h / 2, GL_RGBA16F, false, false); blurred = makeTarget(w, h, GL_RGBA16F, false); wideA = makeTarget((w + 7) / 8, (h + 7) / 8, GL_R16F, false, false); wideB = makeTarget((w + 7) / 8, (h + 7) / 8, GL_R16F, false, false); aoA = makeTarget(w, h, GL_R8, false); aoB = makeTarget(w, h, GL_R8, false);
    move = makeTarget(w, h, GL_RGBA16F, false, false); glFramebufferTexture2D(GL_FRAMEBUFFER, GL_DEPTH_ATTACHMENT, GL_TEXTURE_2D, behind.depth, 0); for (auto& p : past) p = makeTarget(tw, th, GL_RGBA16F, false); for (int i = 0; i < 6; i++) bloom[i] = makeTarget(std::max(2, tw >> (i + 1)), std::max(2, th >> (i + 1)), GL_RGBA16F, false); last = makeTarget(tw, th, GL_RGBA8, false);
    eyes = makeTarget(512, 512, GL_RGBA16F, true); glBindTexture(GL_TEXTURE_2D, eyes.color); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR_MIPMAP_LINEAR); glGenerateMipmap(GL_TEXTURE_2D);
}

// ---- a new shot: what does not change is handed over once
void Stage::begin(const Shot& s) {
    shot = &s; eyesAge = 0; for (bool& k : kept) k = false; if (!signTex.empty()) glDeleteTextures(int(signTex.size()), signTex.data()); if (!cardTex.empty()) glDeleteTextures(int(cardTex.size()), cardTex.data()); signTex.clear(); cardTex.clear();
    auto picture = [](int pw, int ph, const uint8_t* px, bool mip) { GLuint t; glGenTextures(1, &t); glBindTexture(GL_TEXTURE_2D, t); glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, pw, ph, 0, GL_RGBA, GL_UNSIGNED_BYTE, px); if (mip) glGenerateMipmap(GL_TEXTURE_2D); glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, mip ? GL_LINEAR_MIPMAP_LINEAR : GL_LINEAR); for (GLenum q : {GL_TEXTURE_WRAP_S, GL_TEXTURE_WRAP_T}) glTexParameteri(GL_TEXTURE_2D, q, GL_CLAMP_TO_EDGE); return t; };
    for (auto& c : s.cards) cardTex.push_back(picture(c.w, c.h, c.px.data(), false)); std::vector<float> v; signFirst.clear();
    for (auto& g : s.signs) {
        signTex.push_back(picture(g.w, g.h, g.px.data(), true)); signFirst.push_back(int(v.size() / 5)); constexpr int n = 24; const float* c = g.corner;   // corners: top left, top right, bottom left, bottom right
        auto at = [&](int i, int j) { float a = float(i) / n, b = float(j) / n; vec3 p{}; for (int k = 0; k < 4; k++) p += vec3{c[k * 3], c[k * 3 + 1], c[k * 3 + 2]} * ((k & 1 ? a : 1 - a) * (k & 2 ? b : 1 - b)); if (g.ground) p.y = std::max(groundHeight(p.x, p.z), p.y) + .012f; for (float q : {p.x, p.y, p.z, a, b}) v.push_back(q); };
        for (int j = 0; j < n; j++) for (int i = 0; i < n; i++) { at(i, j); at(i + 1, j); at(i + 1, j + 1); at(i, j); at(i + 1, j + 1); at(i, j + 1); }
    }
    if (!v.empty()) { glBindBuffer(GL_ARRAY_BUFFER, signVbo); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(v.size() * 4), v.data(), GL_STATIC_DRAW); } signCount = int(v.size() / 5 / std::max<size_t>(s.signs.size(), 1));
}
const float* Stage::person(int f, int i) const { return &shot->data[size_t(f) * shot->stride + size_t(momentSize + i * personSize)]; }
const float* Stage::thing(int f, int i) const { size_t o = size_t(f) * shot->stride + size_t(momentSize) + shot->people.size() * personSize; for (int k = 0; k < i; k++) o += size_t(thingSize(shot->things[size_t(k)].bones)); return &shot->data[o]; }
const float* Stage::loose(int f) const { return thing(f, int(shot->things.size())); }

void Stage::common(const Program& p) {
    p.use(); p.set("uStep", 12); p.set("uTime", m.time); p.set("uSun", m.sun); p.set("uSunColor", m.sunColor); p.set("uSkyTint", m.skyTint); p.set("uCalm", m.calm); p.set("uWind", m.wind); p.set("uEye", m.eye); p.set("uViewProj", viewProj); p.set("uInvViewProj", invViewProj); p.set("uSize", vec2{float(w), float(h)}); p.set("uFrame", drawn); p.set("uLampPower", m.lamp); p.set("uFill", m.spare);
    float l[32 * 3] = {}; int n = 0; const Planes f = planesOf(viewProj); for (vec3 q : lamps) if (n < 32 && sees(f, inMirror ? vec3{q.x, q.y, q.z} : q, 8.2f)) { l[n * 3] = q.x; l[n * 3 + 1] = q.y; l[n * 3 + 2] = q.z; n++; } if (n) glUniform3fv(p.loc("uLamps"), n, l); p.set("uLampCount", n); p.set("uNoise", 0); bindTexture(0, tex.noise);
    if (p.loc("uCascade") >= 0) { glUniformMatrix4fv(p.loc("uCascade"), layers, GL_FALSE, &cascade[0].at(0, 0)); glUniform3fv(p.loc("uCascadeInfo"), layers, &cascadeInfo[0].x); p.set("uSunX", sideways(m.sun)); p.set("uSunY", cross(m.sun, sideways(m.sun))); p.set("uSpin", float(drawn % 64) * 2.4f); }
    if (p.loc("uShadow") >= 0) { bindTexture(14, shadowTex, GL_TEXTURE_2D_ARRAY); bindTexture(15, shadowTex, GL_TEXTURE_2D_ARRAY); glBindSampler(15, rawSampler); p.set("uShadow", 14); p.set("uShadowRaw", 15); }
}
void Stage::surfaces(const Program& p, bool person_) {
    const Surface* s[] = {&tex.paving, &tex.masonry, &tex.rock, &tex.bark, &tex.knit, &tex.twill, &tex.skin, &tex.strands}; const char* names[] = {"uPaving", "uMasonry", "uRock", "uBark", "uKnit", "uTwill", "uSkin", "uStrands"}; const char* normals[] = {"uPavingN", "uMasonryN", "uRockN", "uBarkN", "uKnitN", "uTwillN", "uSkinN", "uStrandsN"};
    for (int i = 0; i < 4; i++) { int q = person_ ? i + 4 : i; bindTexture(1 + i, s[q]->map); p.set(names[q], 1 + i); bindTexture(5 + i, s[q]->normal); p.set(normals[q], 5 + i); } bindTexture(9, inMirror || inEyes ? white : aoA.color); p.set("uAO", 9);
}

// ---- drawing
void Stage::world(Pass pass, const View& v) {
    Planes f = planesOf(v.part ? crop(waterBox) * v.vp : v.vp); const int faces = v.cascade >= 0 ? 4 : 6; const float pixel = 2 * lens.y / h;   // metres per pixel at one metre
    for (int kind = 0; kind <= FarKind; kind++) {
        if ((kind == FarKind && v.cascade >= 0 && v.cascade != 3) || (pass == Moving && kind != GrassKind && kind != LeafKind)) continue;
        auto ready = [&](const Program& p) { common(p); p.set("uViewProj", v.vp); p.set("uAboveOnly", inMirror ? 1.f : 0.f); p.set("uBare", m.bare); surfaces(p, false); };
        if (kind == Solid) {
            const Program& plain = programs[DepthOnly * Kinds + Solid]; if (pass == DepthOnly) ready(plain);
            for (size_t i = 0; i < solids.size(); i++) {
                if (v.cascade >= 0 && solidMaterial[i] == Glass) continue; const auto& ch = solids[i].chunks; const bool lod = !solids[i].simple[1].empty(); std::vector<std::pair<int, int>> list; int all = 0;   // the patches in sight, and how detailed they must be
                for (size_t a = 0; a < ch.size(); a++) { if (!sees(f, ch[a].mid, ch[a].r, faces) || length(ch[a].mid - v.eye) - ch[a].r > v.reach) continue; int l = 0; if (lod) { float s = finest(ch[a].mid, ch[a].r, v); while (l + 1 < SolidLevels && solidCell[l + 1] <= s) l++; } list.push_back({int(a), l}); all |= 1 << ch[a].needs; }
                if (list.empty()) continue; glBindVertexArray(solids[i].vao);
                for (int needs = 0; needs < 8; needs++) {
                    if (pass == DepthOnly ? needs > 0 : !(all >> needs & 1)) continue; if (pass == Main) ready(special(Solid, solidMaterial[i], 0, needs));
                    int from = 0, n = 0; auto flush = [&] { if (n) glDrawElements(GL_TRIANGLES, n, GL_UNSIGNED_INT, (void*)(size_t(from) * 4)), pace(n / 3); n = 0; };
                    for (auto [a, l] : list) { if (pass == Main && ch[size_t(a)].needs != needs) continue; const Chunk& k = solids[i].simple[l][size_t(a)]; if (n && from + n == k.first) n += k.count; else { flush(); from = k.first; n = k.count; } } flush();
                }
            }
            continue;
        }
        const Program& p = pass == Main ? special(Kind(kind), kind == GrassKind ? int(Grass) : kind == LeafKind ? int(LeafMat) : int(FarTreeMat), 0, 0) : programs[pass * Kinds + kind]; ready(p); if (pass == Moving) aim(p);
        for (auto& k : flocks) {
            if (int(k.kind) != kind || (kind == LeafKind && !v.leaves)) continue; glBindVertexArray(k.vao); p.set("uRows", k.rows);
            for (auto& c : k.chunks) {
                if (!sees(f, c.mid, c.r, faces)) continue; float d = std::max(length(c.mid - v.eye) - c.r, .3f); int n = c.count, verts = k.vertices, rows = k.rows; if (d > v.reach) continue;
                if (kind == GrassKind) {
                    float share = v.grass, blade = k.rows > 2 ? .012f : .030f; if (v.cascade >= 0) { if (v.cascade > 2) continue; share = v.cascade < 2 ? .75f : .35f; } else share *= clamp(blade * 1.15f / (pixel * d), .10f, 1); n = std::max(1, int(c.count * share)); if (rows > 3 && d > 5) rows = 3; if (rows > 2 && d > 11) rows = 2; verts = rows * 2 + 1; p.set("uRows", rows); p.set("uWide", std::pow(1 / share, .62f));
                    instance(k, c.first); glDrawArraysInstanced(GL_TRIANGLE_STRIP, 0, verts, n); pace(long(n) * (verts - 2));
                } else if (kind == LeafKind) { float share = v.cascade >= 0 ? 1 : clamp(.16f * v.grass / (pixel * d) * .5f, .3f, 1); n = std::max(1, int(c.count * share)); p.set("uWide", std::pow(1 / share, .5f)); instance(k, c.first); glDrawArraysInstanced(GL_TRIANGLES, 0, verts, n); pace(long(n) * verts / 3); }
                else { instance(k, c.first); glDrawElementsInstanced(GL_TRIANGLES, k.vertices, GL_UNSIGNED_INT, nullptr, n); pace(long(n) * k.vertices / 3); }
            }
        }
    }
}
vec3 personMid(const float* b) { return {b[1] * .85f + b[3], b[5] * .85f + b[7], b[9] * .85f + b[11]}; }
// The smallest detail this picture can show there: half a pixel, a bit more than one in the river, half a point of the shadow map
float Stage::finest(vec3 mid, float r, const View& v) const {
    if (v.cascade >= 0) return cascadeInfo[v.texel].x * .6f;
    float d = std::max(length(mid - v.eye) - r, .1f); return inEyes ? d * .012f : 2 * lens.y / float(h) * d * (inMirror ? 1.1f : .55f);
}
// each: is told the part before its triangles are drawn, or nothing if one program does for all
template <class F> void Stage::drawFigure(int figure, const float* bones, const View& v, F each) {
    const Body& b = figures[figure]; float s = finest(personMid(bones), .9f, v); int l = 0; while (l + 1 < Levels && levelCell[l + 1] <= s) l++;
    if constexpr (std::is_same_v<F, std::nullptr_t>) { glBindVertexArray(b.vao); glDrawElements(GL_TRIANGLES, b.size[l], GL_UNSIGNED_INT, (void*)(size_t(b.first[l]) * 4)); pace(b.size[l] / 3); }
    else for (auto& g : b.groups[l]) { each(g.key); glBindVertexArray(b.vao); glDrawElements(GL_TRIANGLES, g.count, GL_UNSIGNED_INT, (void*)(size_t(g.first) * 4)); pace(g.count / 3); }
}
template <class F> void Stage::drawToy(int mesh, const float* d, const View& v, const Planes& seen, F each) {
    const Body& b = toyBody[size_t(mesh)]; vec3 c = b.mid, at{d[0] * c.x + d[1] * c.y + d[2] * c.z + d[3], d[4] * c.x + d[5] * c.y + d[6] * c.z + d[7], d[8] * c.x + d[9] * c.y + d[10] * c.z + d[11]}; auto len = [&](int k) { return length(vec3{d[k], d[k + 4], d[k + 8]}); }; float big = std::max(len(0), std::max(len(1), len(2))); if (!sees(seen, at, b.r * big, v.cascade >= 0 ? 4 : 6)) return;
    float s = finest(at, b.r * big, v) / std::max(big, 1e-4f); int l = 0; while (l + 1 < Levels && levelCell[l + 1] <= s) l++; if (b.size[l] < 60) l = 0;
    if constexpr (std::is_same_v<F, std::nullptr_t>) { glBindVertexArray(b.vao); glDrawElements(GL_TRIANGLES, b.size[l], GL_UNSIGNED_INT, (void*)(size_t(b.first[l]) * 4)); pace(b.size[l] / 3); }
    else for (auto& g : b.groups[l]) { each(g.key); glBindVertexArray(b.vao); glDrawElements(GL_TRIANGLES, g.count, GL_UNSIGNED_INT, (void*)(size_t(g.first) * 4)); pace(g.count / 3); }
}
// Could light from the river reach this body? The shaders for dry places leave that out
bool Stage::nearWater(vec3 p) const {
    for (float up : {0.f, 1.2f, 2.4f}) { vec2 q{p.x + m.sun.x * up / m.sun.y, p.z + m.sun.z * up / m.sun.y}; RiverSpot r = riverNear(q.x, q.y); vec2 d{q.x - r.mid.x, q.y - r.mid.y}; if (std::fabs(r.dir.x * d.y - r.dir.y * d.x) < r.half + .8f || p.y < .4f - 1.f) return true; } return false;
}
void Stage::actors(Pass pass, const View& v) {
    Planes seen = planesOf(v.part ? crop(waterBox) * v.vp : v.vp); const int faces = v.cascade >= 0 ? 4 : 6;
    if (!shot->people.empty()) {
        auto ready = [&](const Program& p, int i) {
            const float* d = person(frame, i); common(p); p.set("uViewProj", v.vp); p.set("uAboveOnly", inMirror ? 1.f : 0.f); surfaces(p, true); p.set("uEyesView", eyesView); bindTexture(10, eyes.color); p.set("uEyes", 10);
            RiverSpot r = riverNear(d[1 + 3], d[1 + 11]); p.set("uRiver", vec4{r.mid.x, r.mid.y, r.dir.x, r.dir.y}); p.set("uRiverHalf", r.half); setBones(p, d + 1); dressPerson(p, Figure(shot->people[size_t(i)]), d + 1 + BoneCount * 12); };
        for (int i = 0; i < int(shot->people.size()); i++) {
            const float* d = person(frame, i); if (d[0] < .5f || (inEyes && i == 0) || !sees(seen, personMid(d + 1), 1.5f, faces)) continue; const int who = shot->people[size_t(i)];
            if (pass == DepthOnly) { ready(programs[DepthOnly * Kinds + PersonKind], i); drawFigure(who, d + 1, v, nullptr); } else { const int outfit = who == int(Figure::Mila) ? 1 : who == int(Figure::Abel) ? 2 : who == int(Figure::Mum) ? 3 : 0, wet = nearWater(personMid(d + 1)) ? Wet : 0; drawFigure(who, d + 1, v, [&](int part) { ready(special(PersonKind, part, outfit, wet), i); }); }
        }
    }
    auto toys = [&](const Program& t) { common(t); t.set("uViewProj", v.vp); t.set("uAboveOnly", inMirror ? 1.f : 0.f); surfaces(t, true); bindTexture(3, tex.rock.map); t.set("uRock", 3); bindTexture(4, tex.bark.map); t.set("uBark", 4); };
    const Program& t = pass == Main ? special(ToyKind, -1, 0, Wet) : programs[DepthOnly * Kinds + ToyKind]; toys(t);
    for (int i = 0; i < int(shot->things.size()); i++) {
        const float* d = thing(frame, i); if (d[0] < .5f) continue; auto& th = shot->things[size_t(i)]; auto place = [&](const Program& q) { glUniform4fv(q.loc("uBones"), th.bones * 3, d + 1); glUniform4fv(q.loc("uTint"), 2, d + 1 + th.bones * 12); };
        if (pass == DepthOnly) { place(t); drawToy(th.mesh, d + 1, v, seen, nullptr); } else { const int wet = nearWater({d[1 + 3], d[1 + 7], d[1 + 11]}) ? Wet : 0; drawToy(th.mesh, d + 1, v, seen, [&](int mat) { const Program& q = special(ToyKind, mat, 0, wet); toys(q); place(q); }); }
    }
    t.use();
    if (ropeCount) { const float still[12] = {1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0}, plain[8] = {1, 1, 1, 0, 0, 0, 0, 0}; glUniform4fv(t.loc("uBones"), 3, still); glUniform4fv(t.loc("uTint"), 2, plain); glBindVertexArray(ropeVao); glDrawElements(GL_TRIANGLES, ropeCount, GL_UNSIGNED_INT, nullptr); }
    int leaves = 0; for (auto& l : shot->leaves) leaves += l.count; if (leaves) { const Program& p = pass == Main ? special(LeafKind, int(LeafMat), 0, 0) : programs[pass * Kinds + LeafKind]; common(p); p.set("uViewProj", v.vp); p.set("uAboveOnly", inMirror ? 1.f : 0.f); p.set("uBare", 0.f); p.set("uWide", 1.f); p.set("uWind", 0.f); p.set("uMat", int(LeafMat)); surfaces(p, false); p.set("uFine", 1); glBindVertexArray(looseVao); glDrawArraysInstanced(GL_TRIANGLES, 0, fineLeaf, leaves); p.set("uFine", 0); }
}

// Step 1. What stands still is drawn into its shadow maps once and kept while the view stays inside; people and things are added for every frame.
void Stage::shadows() {
    const float ends[5] = {.15f, 6.5f, 19, 60, 240}; vec3 look = normalize(m.target - m.eye), sx = sideways(m.sun), sy = cross(m.sun, sx); float t = std::tan(m.fov * PI / 360), a = float(outW) / outH, k = t * t * (1 + a * a); glEnable(GL_DEPTH_CLAMP); glViewport(0, 0, shadowSize, shadowSize);
    for (int i = 0; i < layers; i++) {
        float r, room, deepTo; vec3 mid; if (i == 4) { r = m.nearSize; mid = m.near_; room = r * 1.25f; deepTo = 60; } else { float n = ends[i], f = ends[i + 1], c = std::min(f, (n + f) * .5f * (1 + k)); r = std::sqrt((f - c) * (f - c) + f * f * k); mid = m.eye + look * c; room = r * 1.14f; deepTo = 90; }
        bool keep = kept[i] && length(mid - keptMid[i]) + r <= keptR[i] * 1.001f && keptR[i] <= room * 1.35f;
        if (!keep) {
            kept[i] = true; keptMid[i] = mid; keptR[i] = room; float px = 2 * room / (shadowSize - 2), wide = px * shadowSize, near_ = room + deepTo, deep = near_ + room + (i == 4 ? 5 : 40), x = std::floor(dot(mid, sx) / px) * px, y = std::floor(dot(mid, sy) / px) * px, z = dot(mid, m.sun);
            mat4 s{}; vec3 ax[3] = {sx * (1 / wide), sy * (1 / wide), m.sun * (-1 / deep)}; float off[3] = {-x / wide + .5f, -y / wide + .5f, (z + near_) / deep}; for (int q = 0; q < 3; q++) { s.at(q, 0) = ax[q].x; s.at(q, 1) = ax[q].y; s.at(q, 2) = ax[q].z; s.at(q, 3) = off[q]; } s.at(3, 3) = 1; cascade[i] = s; cascadeInfo[i] = {px, wide, deep};
        }
        mat4 clip{}; for (int q = 0; q < 3; q++) { clip.at(q, q) = 2; clip.at(q, 3) = -1; } clip.at(3, 3) = 1; View v{clip * cascade[i], keptMid[i]}; v.cascade = i == 4 ? 0 : i; v.texel = i;
        if (!keep) { glBindFramebuffer(GL_FRAMEBUFFER, fboStill[i]); glClear(GL_DEPTH_BUFFER_BIT); world(DepthOnly, v); }
        if (i == 3 && keep) continue;   // far away nobody sees the shadow of a person
        if (copyImage) copyImage(shadowStill, GL_TEXTURE_2D_ARRAY, 0, 0, 0, i, shadowTex, GL_TEXTURE_2D_ARRAY, 0, 0, 0, i, shadowSize, shadowSize, 1); else { glBindFramebuffer(GL_READ_FRAMEBUFFER, fboStill[i]); glBindFramebuffer(GL_DRAW_FRAMEBUFFER, fboShadow[i]); glBlitFramebuffer(0, 0, shadowSize, shadowSize, 0, 0, shadowSize, shadowSize, GL_DEPTH_BUFFER_BIT, GL_NEAREST); }
        if (i < 3 || i == 4) { glBindFramebuffer(GL_FRAMEBUFFER, fboShadow[i]); actors(DepthOnly, v); }
    }
    glDisable(GL_DEPTH_CLAMP);
}

// Step 4, for the river: the scene upside down at half size
bool Stage::findWater() {
    depths.resize(size_t(w * h)); glBindFramebuffer(GL_READ_FRAMEBUFFER, sceneT.fbo); glReadPixels(0, 0, w, h, GL_DEPTH_COMPONENT, GL_FLOAT, depths.data()); const mat4& q = invViewProj; int x0 = w, x1 = -1, y0 = h, y1 = -1;
    for (int y = 0; y < h; y += 2) for (int x = 0; x < w; x += 2) { float a = (x + .5f) * 2 / w - 1, b = (y + .5f) * 2 / h - 1, d = depths[size_t(y * w + x)] * 2 - 1; if ((q.at(1, 0) * a + q.at(1, 1) * b + q.at(1, 2) * d + q.at(1, 3)) < .02f * (q.at(3, 0) * a + q.at(3, 1) * b + q.at(3, 2) * d + q.at(3, 3))) { x0 = std::min(x0, x); x1 = std::max(x1, x); y0 = std::min(y0, y); y1 = std::max(y1, y); } }
    if (x1 < 0) return false; const float room = .06f, tall = .13f;   // the ripples look a little beyond the edge
    waterBox = {std::max(0.f, float(x0) / w - room), std::max(0.f, float(y0) / h - tall), std::min(1.f, float(x1) / w + room), std::min(1.f, float(y1) / h + tall)}; return true;
}
void Stage::mirrorPass() {
    int bx = int(waterBox.x * mirror.w), by = int(waterBox.y * mirror.h); glEnable(GL_SCISSOR_TEST); glScissor(bx, by, int(std::ceil(waterBox.z * mirror.w)) - bx, int(std::ceil(waterBox.w * mirror.h)) - by);
    mat4 keepVP = viewProj, keepInv = invViewProj, flip{}; vec3 keepEye = m.eye; for (int i = 0; i < 4; i++) flip.at(i, i) = i == 1 ? -1.f : 1.f; viewProj = viewProj * flip; invViewProj = inverse(viewProj); m.eye.y = -m.eye.y; inMirror = true;
    glBindFramebuffer(GL_FRAMEBUFFER, mirror.fbo); glViewport(0, 0, mirror.w, mirror.h); glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT); glEnable(GL_CLIP_DISTANCE0); View v{viewProj, m.eye}; v.grass = .40f; v.part = true; world(Main, v); actors(Main, v); glDisable(GL_CLIP_DISTANCE0); common(sky); glDepthMask(GL_FALSE); full(); glDepthMask(GL_TRUE); fogPass(mirror, mirrorFog); glDisable(GL_SCISSOR_TEST); inMirror = false; m.eye = keepEye; viewProj = keepVP; invViewProj = keepInv; glViewport(0, 0, w, h);
}
// Step 4, for the eyes of the first person: what they look at
void Stage::eyesPass() {
    if (shot->people.empty()) return; const float* head = person(frame, 0) + 1 + Head * 12; auto at = [&](vec3 q) { return vec3{head[0] * q.x + head[1] * q.y + head[2] * q.z + head[3], head[4] * q.x + head[5] * q.y + head[6] * q.z + head[7], head[8] * q.x + head[9] * q.y + head[10] * q.z + head[11]}; };
    mat4 keepVP = viewProj, keepInv = invViewProj; vec3 keepEye = m.eye, from = at({0, 1.10f, .36f}), ahead = normalize(at({0, 1.10f, 1.36f}) - from); if (std::fabs(ahead.y) > .9f) ahead = normalize({ahead.x, ahead.y * .5f, ahead.z + .3f}); m.eye = from; viewProj = perspective(2.45f, 1, .1f, 900) * lookAt(from, from + ahead, {0, 1, 0}); invViewProj = inverse(viewProj); eyesView = perspective(2.45f, 1, .1f, 900) * lookAt({}, ahead, {0, 1, 0}); inEyes = true;
    glBindFramebuffer(GL_FRAMEBUFFER, eyes.fbo); glViewport(0, 0, eyes.w, eyes.h); glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT); View v{viewProj, m.eye}; v.grass = .25f; world(Main, v); actors(Main, v); common(sky); glDepthMask(GL_FALSE); full(); glDepthMask(GL_TRUE); glActiveTexture(GL_TEXTURE0); glBindTexture(GL_TEXTURE_2D, eyes.color); glGenerateMipmap(GL_TEXTURE_2D); inEyes = false; m.eye = keepEye; viewProj = keepVP; invViewProj = keepInv; glViewport(0, 0, w, h);
}
void Stage::fogPass(const Target& from, const Target& to) {
    glDisable(GL_DEPTH_TEST); glBindFramebuffer(GL_FRAMEBUFFER, to.fbo); common(fog); fog.set("uHero", 12); fog.set("uFogAmount", m.fog); fog.set("uFogFrom", m.fogFrom); bindTexture(1, from.color); fog.set("uPicture", 1); bindTexture(2, from.depth); fog.set("uDepth", 2); fog.set("uPart", drawn % 32); full(); glEnable(GL_DEPTH_TEST);
}
void Stage::signsPass() {   // chalk, scratches, writing: laid over the ground or a wall, lit like it
    if (shot->signs.empty()) return; const float* d = loose(frame); for (auto& r : shot->ropes) if (r.moves) d += r.points * 3; for (auto& l : shot->leaves) if (l.moves) d += l.count * 12;
    common(sign); sign.set("uPicture", 1); glEnable(GL_BLEND); glBlendFuncSeparate(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA, GL_ZERO, GL_ONE); glDepthMask(GL_FALSE); glEnable(GL_POLYGON_OFFSET_FILL); glPolygonOffset(-2, -8); glBindVertexArray(signVao); for (size_t i = 0; i < shot->signs.size(); i++) { if (d[i * 2] < .004f) continue; bindTexture(1, signTex[i]); sign.set("uAlpha", d[i * 2]); sign.set("uReveal", d[i * 2 + 1]); glDrawArrays(GL_TRIANGLES, signFirst[i], signCount); } glDisable(GL_POLYGON_OFFSET_FILL); glDepthMask(GL_TRUE); glDisable(GL_BLEND);
}
void Stage::aim(const Program& p) { Moment old, next; std::memcpy(static_cast<void*>(&old), &shot->data[size_t(before) * shot->stride], sizeof old); std::memcpy(static_cast<void*>(&next), &shot->data[size_t(after) * shot->stride], sizeof next); p.set("uNext", nextViewProj); p.set("uTimeNext", next.time); p.set("uNow", plainViewProj); p.set("uPast", pastViewProj); p.set("uTimeBefore", old.time); p.set("uLoose", 0); p.set("uFar", .30f * float(std::max({gap, after - frame, 1}))); }
void Stage::motionPass() {   // how far people and things have moved on the picture since the last frame
    glBindFramebuffer(GL_FRAMEBUFFER, move.fbo); const float still = dark ? 100.f : 0.f; glClearColor(still, still, still, still); glClear(GL_COLOR_BUFFER_BIT); glDepthMask(GL_FALSE); glEnable(GL_POLYGON_OFFSET_FILL); glPolygonOffset(-1, -2); View v{viewProj, m.eye}; Planes seen = planesOf(viewProj);
    motion[0].use(); motion[0].set("uViewProj", viewProj); motion[0].set("uNow", plainViewProj); motion[0].set("uPast", pastViewProj); if (dark) motion[0].set("uNext", nextViewProj); for (int i = 0; i < int(shot->people.size()); i++) { const float *d = person(frame, i), *e = person(before, i); if (d[0] < .5f || !sees(seen, personMid(d + 1), 1.5f)) continue; glUniform4fv(motion[0].loc("uBones"), 63, d + 1); glUniform4fv(motion[0].loc("uBefore"), 63, (e[0] < .5f ? d : e) + 1); if (dark) { const float* c = person(after, i); glUniform4fv(motion[0].loc("uAfter"), 63, (c[0] < .5f ? d : c) + 1); } drawFigure(shot->people[size_t(i)], d + 1, v, nullptr); }
    motion[1].use(); motion[1].set("uViewProj", viewProj); motion[1].set("uNow", plainViewProj); motion[1].set("uPast", pastViewProj); if (dark) motion[1].set("uNext", nextViewProj); for (int i = 0; i < int(shot->things.size()); i++) { const float *d = thing(frame, i), *e = thing(before, i); if (d[0] < .5f) continue; auto& th = shot->things[size_t(i)]; glUniform4fv(motion[1].loc("uBones"), th.bones * 3, d + 1); glUniform4fv(motion[1].loc("uBefore"), th.bones * 3, (e[0] < .5f ? d : e) + 1); if (dark) { const float* c = thing(after, i); glUniform4fv(motion[1].loc("uAfter"), th.bones * 3, (c[0] < .5f ? d : c) + 1); } drawToy(th.mesh, d + 1, v, seen, nullptr); }
    if (dark) {   // grass and leaves in the wind, as far away as it can be seen, and leaves that fly
        Moment old, next; std::memcpy(static_cast<void*>(&old), &shot->data[size_t(before) * shot->stride], sizeof old); std::memcpy(static_cast<void*>(&next), &shot->data[size_t(after) * shot->stride], sizeof next); const float dt = std::max(std::fabs(m.time - old.time), std::fabs(next.time - m.time)) * m.wind; if (dt > 1e-5f) { View n = v; n.reach = clamp(dt * .10f * h / lens.y, 3, 30); world(Moving, n); }
        bool fly = false; int leaves = 0; for (auto& l : shot->leaves) { fly = fly || l.moves; leaves += l.count; } if (fly) { const Program& p = programs[Moving * Kinds + LeafKind]; common(p); p.set("uViewProj", viewProj); p.set("uAboveOnly", 0.f); p.set("uBare", 0.f); p.set("uWide", 1.f); aim(p); p.set("uWind", 0.f); p.set("uLoose", 1); p.set("uFine", 1); glBindVertexArray(looseVao); glDrawArraysInstanced(GL_TRIANGLES, 0, fineLeaf, leaves); p.set("uFine", 0); }
    }
    glDisable(GL_POLYGON_OFFSET_FILL); glDepthMask(GL_TRUE);
}

// One drawing at half size, then grown together with the pictures before it
void Stage::scene() {
    glViewport(0, 0, w, h); View v{viewProj, m.eye};
    glBindFramebuffer(GL_FRAMEBUFFER, sceneT.fbo); glClearColor(0, 0, 0, 1); glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT); glColorMask(GL_FALSE, GL_FALSE, GL_FALSE, GL_FALSE); world(DepthOnly, v); actors(DepthOnly, v); glColorMask(GL_TRUE, GL_TRUE, GL_TRUE, GL_TRUE); lap("depth"); const bool river = m.river > .5f && findWater(); if (river) mirrorPass(); lap("mirror");
    glDisable(GL_DEPTH_TEST); common(ao); glBindFramebuffer(GL_FRAMEBUFFER, aoA.fbo); bindTexture(1, sceneT.depth); ao.set("uDepth", 1); ao.set("uLens", lens); ao.set("uPart", drawn % 32); full(); common(aoBlur); aoBlur.set("uDepth", 1); aoBlur.set("uAO", 2); aoBlur.set("uLens", lens); for (int i = 0; i < 2; i++) { glBindFramebuffer(GL_FRAMEBUFFER, (i ? aoA : aoB).fbo); bindTexture(2, (i ? aoB : aoA).color); aoBlur.set("uAxis", i ? vec2{0, 1} : vec2{1, 0}); full(); } glEnable(GL_DEPTH_TEST); lap("ao");
    glBindFramebuffer(GL_FRAMEBUFFER, sceneT.fbo); world(Main, v); actors(Main, v); signsPass(); common(sky); glDepthMask(GL_FALSE); full(); glDepthMask(GL_TRUE); lap("scene");
    glBindFramebuffer(GL_READ_FRAMEBUFFER, sceneT.fbo); glBindFramebuffer(GL_DRAW_FRAMEBUFFER, behind.fbo); glBlitFramebuffer(0, 0, w, h, 0, 0, w, h, GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT, GL_NEAREST);
    if (river) { glBindFramebuffer(GL_FRAMEBUFFER, sceneT.fbo); common(water); bindTexture(1, behind.color); water.set("uBehind", 1); bindTexture(2, behind.depth); water.set("uBehindDepth", 2); bindTexture(3, mirrorFog.color); water.set("uMirror", 3); glBindVertexArray(empty); glDrawArrays(GL_TRIANGLES, 0, 6); } lap("water");
    motionPass(); lap("move"); glDisable(GL_DEPTH_TEST); glViewport(0, 0, half.w, half.h); glBindFramebuffer(GL_FRAMEBUFFER, half.fbo); common(fogHalf); fogHalf.set("uFogAmount", m.fog); fogHalf.set("uFogFrom", m.fogFrom); bindTexture(2, sceneT.depth); fogHalf.set("uDepth", 2); fogHalf.set("uPart", drawn % 32); full();
    glViewport(0, 0, w, h); glBindFramebuffer(GL_FRAMEBUFFER, fogged.fbo); haze.use(); bindTexture(1, sceneT.color); haze.set("uPicture", 1); haze.set("uDepth", 2); bindTexture(3, half.color); haze.set("uHaze", 3); haze.set("uPart", drawn % 32); haze.set("uLens", lens); full(); glEnable(GL_DEPTH_TEST); lap("fog"); glDisable(GL_DEPTH_TEST); const Target* pic = &fogged;
    if (m.blur > .02f) {
        const vec3 focus{m.focus, m.blur * .01f * h, m.focusWide}; glViewport(0, 0, wideA.w, wideA.h); widest.use(); bindTexture(2, sceneT.depth); widest.set("uDepth", 2); bindTexture(3, wideA.color); widest.set("uBlocks", 3); widest.set("uLens", lens); widest.set("uFocus", focus); for (int i = 0; i < 2; i++) { glBindFramebuffer(GL_FRAMEBUFFER, (i ? wideB : wideA).fbo); widest.set("uReach", i ? int(std::ceil(focus.y * 1.5f / 8)) : 0); if (!i) bindTexture(3, white); else bindTexture(3, wideA.color); full(); } glViewport(0, 0, w, h);
        glBindFramebuffer(GL_FRAMEBUFFER, blurred.fbo); common(blurP); bindTexture(3, wideB.color); blurP.set("uWidest", 3); bindTexture(1, fogged.color); blurP.set("uPicture", 1); bindTexture(2, sceneT.depth); blurP.set("uDepth", 2); blurP.set("uLens", lens); blurP.set("uFocus", vec3{m.focus, m.blur * .01f * h, m.focusWide}); full(); pic = &blurred; } lap("blur");
    if (dark) {
        glPixelStorei(GL_PACK_ALIGNMENT, 1); glBindFramebuffer(GL_READ_FRAMEBUFFER, pic->fbo); glReadPixels(0, 0, w, h, GL_RGBA, GL_HALF_FLOAT, dark->color.data()); glBindFramebuffer(GL_READ_FRAMEBUFFER, move.fbo); glReadPixels(0, 0, w, h, GL_RGBA, GL_HALF_FLOAT, dark->move.data()); glBindFramebuffer(GL_READ_FRAMEBUFFER, sceneT.fbo); glReadPixels(0, 0, w, h, GL_DEPTH_COMPONENT, GL_FLOAT, dark->depth.data()); lap("read");
        dark->grow(plainViewProj, pastViewProj, jitter, restart, .05f, 900); glEnable(GL_DEPTH_TEST); lap("grow"); return;
    }
    // half size to full size
    Target &to = past[now ^ 1], &from = past[now]; now ^= 1; glBindFramebuffer(GL_FRAMEBUFFER, to.fbo); glViewport(0, 0, outW, outH); grow.use(); bindTexture(1, pic->color); grow.set("uPicture", 1); bindTexture(2, sceneT.depth); grow.set("uDepth", 2); bindTexture(3, move.color); grow.set("uMove", 3); bindTexture(4, from.color); grow.set("uPast", 4); grow.set("uJitter", jitter); grow.set("uIn", vec2{float(w), float(h)}); grow.set("uOut", vec2{float(outW), float(outH)}); grow.set("uInvNow", invPlain); grow.set("uPastViewProj", pastViewProj); grow.set("uRestart", restart ? 1 : 0); grow.set("uBlur", m.blur); full(); glEnable(GL_DEPTH_TEST); lap("grow");
}
void Stage::finish() {
    const Target& pic = past[now]; glDisable(GL_DEPTH_TEST);
    down.use(); down.set("uPicture", 1); for (int i = 0; i < 6; i++) { const Target& from = i ? bloom[i - 1] : pic; glBindFramebuffer(GL_FRAMEBUFFER, bloom[i].fbo); glViewport(0, 0, bloom[i].w, bloom[i].h); bindTexture(1, from.color); down.set("uTexel", vec2{1.f / from.w, 1.f / from.h}); down.set("uFirst", i == 0 ? 1 : 0); full(); }
    glEnable(GL_BLEND); glBlendFunc(GL_ONE, GL_ONE); up.use(); up.set("uPicture", 1); up.set("uShare", .85f); for (int i = 5; i > 0; i--) { glBindFramebuffer(GL_FRAMEBUFFER, bloom[i - 1].fbo); glViewport(0, 0, bloom[i - 1].w, bloom[i - 1].h); bindTexture(1, bloom[i].color); up.set("uTexel", vec2{1.f / bloom[i].w, 1.f / bloom[i].h}); full(); } glDisable(GL_BLEND);
    glBindFramebuffer(GL_FRAMEBUFFER, last.fbo); glViewport(0, 0, outW, outH); finishP.use(); bindTexture(1, pic.color); finishP.set("uPicture", 1); bindTexture(2, bloom[0].color); finishP.set("uBloom", 2); finishP.set("uTexel", vec2{1.f / outW, 1.f / outH}); finishP.set("uGrade", vec4{m.exposure, m.colour, m.warmth, m.contrast}); finishP.set("uEdge", vec4{m.vignette, m.black, m.white, m.grain}); finishP.set("uFrame", drawn); full();
    if (!shot->cards.empty()) { const float* d = &shot->data[size_t(frame + 1) * shot->stride - shot->cards.size() * 4]; card.use(); card.set("uPicture", 1); glEnable(GL_BLEND); glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA); glBindVertexArray(empty); for (size_t i = 0; i < shot->cards.size(); i++) { const float* q = d + i * 4; if (q[3] < .004f) continue; float cw = shot->cards[i].w * q[2] / 1920, ch = shot->cards[i].h * q[2] / 1080; bindTexture(1, cardTex[i]); card.set("uPlace", vec4{q[0] / 1920, q[1] / 1080, cw, ch}); card.set("uAlpha", q[3]); glDrawArrays(GL_TRIANGLES, 0, 6); } glDisable(GL_BLEND); }   // places are given for a 1920 x 1080 frame
    glEnable(GL_DEPTH_TEST); lap("finish");
}
// where the camera looks at that moment
static mat4 sight(const Moment& m, float wide) { vec3 look = normalize(m.target - m.eye); return perspective(m.fov * PI / 180, wide, .05f, 900) * lookAt(m.eye, m.target, rotate(std::fabs(look.y) > .985f ? vec3{0, 0, -1} : vec3{0, 1, 0}, look, m.roll)); }
void Stage::draw(int f, bool first, int then) {
    lap(nullptr); before = first ? f : frame; gap = first ? 0 : f - frame; frame = f; restart = first; std::memcpy(static_cast<void*>(&m), &shot->data[size_t(f) * shot->stride], sizeof m); jitter = {halton(drawn % 32 + 1, 2) - .5f, halton(drawn % 32 + 1, 3) - .5f}; drawn++; vec3 look = normalize(m.target - m.eye), upv = rotate({0, 1, 0}, look, m.roll); mat4 view = lookAt(m.eye, m.target, upv), proj = perspective(m.fov * PI / 180, float(outW) / outH, .05f, 900); if (std::fabs(look.y) > .985f) view = lookAt(m.eye, m.target, rotate({0, 0, -1}, look, m.roll));
    plainViewProj = proj * view; invPlain = inverse(plainViewProj); if (first) pastViewProj = plainViewProj; proj.at(0, 2) += jitter.x * 2 / w; proj.at(1, 2) += jitter.y * 2 / h; viewProj = proj * view; invViewProj = inverse(viewProj); float tall = std::tan(m.fov * PI / 360); lens = {tall * outW / outH, tall, .05f, 900};
    if (dark) { after = then >= 0 ? then : f + 1 < shot->frames ? next(f) : f; if (after > f && jumps(f + 1)) after = f; Moment q; std::memcpy(static_cast<void*>(&q), &shot->data[size_t(after) * shot->stride], sizeof q); nextViewProj = sight(q, float(outW) / outH); }
    // ropes and flying leaves
    const float* d = loose(f); std::vector<ToyVertex> rv; std::vector<uint32_t> ri; for (auto& r : shot->ropes) { const float* q = r.moves ? d : r.still.data(); if (r.moves) d += r.points * 3; auto at = [&](int i) { return vec3{q[i * 3], q[i * 3 + 1], q[i * 3 + 2]}; }; uint32_t base = uint32_t(rv.size()); for (int i = 0; i < r.points; i++) { vec3 dir = normalize(at(std::min(i + 1, r.points - 1)) - at(std::max(i - 1, 0))), s = sideways(dir), u = cross(dir, s); for (int k = 0; k < 5; k++) { float an = k * 2 * PI / 5; ToyVertex v{}; v.normal = s * std::cos(an) + u * std::sin(an); v.pos = at(i) + v.normal * r.radius; v.color = r.color; v.open = 1; v.thick = r.radius; v.weight[0] = 255; rv.push_back(v); } } for (uint32_t i = 0; i + 1 < uint32_t(r.points); i++) for (uint32_t k = 0; k < 5; k++) { uint32_t a = base + i * 5 + k, b = base + i * 5 + (k + 1) % 5; for (uint32_t z : {a, b, b + 5, a, b + 5, a + 5}) ri.push_back(z); } }
    ropeCount = int(ri.size()); if (ropeCount) { glBindVertexArray(ropeVao); glBindBuffer(GL_ARRAY_BUFFER, ropeVbo[0]); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(rv.size() * sizeof(ToyVertex)), rv.data(), GL_DYNAMIC_DRAW); glBufferData(GL_ELEMENT_ARRAY_BUFFER, GLsizeiptr(ri.size() * 4), ri.data(), GL_DYNAMIC_DRAW); }
    bool moving = first; for (auto& l : shot->leaves) moving = moving || l.moves; if (moving && !shot->leaves.empty()) { auto gather = [&](int k) { const float* e = loose(k); for (auto& r : shot->ropes) if (r.moves) e += r.points * 3; std::vector<float> all; for (auto& l : shot->leaves) { const float* q = l.moves ? e : l.still.data(); all.insert(all.end(), q, q + l.count * 12); if (l.moves) e += l.count * 12; } return all; };
        const std::vector<float> all = gather(f); if (first || looseOld.size() != all.size()) looseOld = all; auto give = [&](int k, const std::vector<float>& q) { glBindBuffer(GL_ARRAY_BUFFER, looseVbo[k]); glBufferData(GL_ARRAY_BUFFER, GLsizeiptr(q.size() * 4), q.data(), GL_DYNAMIC_DRAW); }; give(0, all); give(1, looseOld); if (dark) give(2, gather(after)); looseOld = all; }
    shadows(); lap("shadows"); if (first || eyesAge++ >= 40) { eyesPass(); eyesAge = 0; } lap("eyes"); scene(); if (!dark) finish(); pastViewProj = plainViewProj; if (timing) std::puts("");
}
void Stage::warm(int f, int n) { for (int i = 0; i < n; i++) { frame = f; restart = false; jitter = {halton(drawn % 32 + 1, 2) - .5f, halton(drawn % 32 + 1, 3) - .5f}; drawn++; viewProj = plainViewProj; mat4 shift{}; for (int q = 0; q < 4; q++) shift.at(q, q) = 1; shift.at(0, 3) = -jitter.x * 2 / w; shift.at(1, 3) = -jitter.y * 2 / h; viewProj = shift * plainViewProj; invViewProj = inverse(viewProj); scene(); } if (n && !dark) finish(); }
int Stage::next(int f) const { if (jumps(f + 1)) return f + 1; int last = f + 1; while (last < shot->frames - 1 && last < f + Ahead && !jumps(last + 1)) last++; return reach(f, last); }
bool Stage::jumps(int f) const {
    if (f < 1) return true; Moment a, b; std::memcpy(static_cast<void*>(&a), &shot->data[size_t(f - 1) * shot->stride], sizeof a); std::memcpy(static_cast<void*>(&b), &shot->data[size_t(f) * shot->stride], sizeof b);
    float far = length(b.target - b.eye), cosine = dot(normalize(a.target - a.eye), normalize(b.target - b.eye)); if (length(b.eye - a.eye) > .10f + .12f * far || cosine < .985f || std::fabs(b.fov - a.fov) > 4) return true;
    if (!dark) return false;   // a person or a thing that is suddenly somewhere else: the pictures before are of no use there
    for (int i = 0; i < int(shot->people.size()); i++) {
        const float *p = person(f - 1, i) + 1, *q = person(f, i) + 1; if ((p[-1] < .5f) != (q[-1] < .5f)) return true; if (p[-1] < .5f) continue;
        for (auto& [bone, x] : {std::pair<int, vec3>{Head, {0, 1.2f, 0}}, {HandL, {.37f, .53f, 0}}, {HandR, {-.37f, .53f, 0}}, {FootL, {.09f, .03f, .08f}}, {FootR, {-.09f, .03f, .08f}}}) { auto at = [&, bone = bone, x = x](const float* r) { r += bone * 12; return vec3{r[0] * x.x + r[1] * x.y + r[2] * x.z + r[3], r[4] * x.x + r[5] * x.y + r[6] * x.z + r[7], r[8] * x.x + r[9] * x.y + r[10] * x.z + r[11]}; }; if (length(at(q) - at(p)) > .13f) return true; }
    }
    for (int i = 0; i < int(shot->things.size()); i++) { const float *p = thing(f - 1, i), *q = thing(f, i); if (p[0] > .5f && q[0] > .5f && length(vec3{q[4] - p[4], q[8] - p[8], q[12] - p[12]}) > .35f) return true; }
    return false;
}
// Between two drawings everything is taken to move in a straight line. So look ahead: how far off would that be, in pixels of the finished frame, and how much would change that cannot be moved, like a face?
int Stage::reach(int f, int last) const {
    struct Eye { Moment m; mat4 vp; }; auto eyeAt = [&](int k) { Eye e; std::memcpy(static_cast<void*>(&e.m), &shot->data[size_t(k) * shot->stride], sizeof e.m); e.vp = sight(e.m, float(outW) / outH); return e; };
    const Eye a = eyeAt(f); auto see = [&](const Eye& e, vec3 p, vec2& q) { vec4 c = e.vp * vec4{p.x, p.y, p.z, 1}; if (c.w < .05f) return false; q = {c.x / c.w * .5f * outW, c.y / c.w * .5f * outH}; return std::fabs(q.x) < outW * .6f && std::fabs(q.y) < outH * .6f; };
    auto calm = [&](int g, float off, float way, bool faces) {
        const Eye b = eyeAt(g); auto straight = [&](auto at) {   // at(k): where a point is at picture k
            vec2 p, q; if (!see(a, at(f), p) || !see(b, at(g), q)) return true; if (length(q - p) > way) return false;
            for (int k = f + 1; k < g; k++) { vec2 r, s = p + (q - p) * (float(k - f) / float(g - f)); if (see(eyeAt(k), at(k), r) && length(r - s) > off) return false; } return true; };
        vec3 ahead = a.m.target - a.m.eye; for (float d : {.35f, 1.f, 4.f}) if (!straight([&](int) { return a.m.eye + ahead * d; })) return false;
        for (int i = 0; i < int(shot->people.size()); i++) {
            const float *p = person(f, i), *q = person(g, i); if ((p[0] < .5f) != (q[0] < .5f)) return false; if (p[0] < .5f) continue; const std::pair<int, vec3> spots[] = {{Head, {0, 1.30f, 0}}, {Head, {0, 1.05f, .28f}}, {HandL, {.37f, .53f, 0}}, {HandR, {-.37f, .53f, 0}}, {FootL, {.09f, .03f, .08f}}, {FootR, {-.09f, .03f, .08f}}};
            for (auto& [bone, x] : spots) if (!straight([&, bone = bone, x = x](int k) { const float* r = person(k, i) + 1 + bone * 12; return vec3{r[0] * x.x + r[1] * x.y + r[2] * x.z + r[3], r[4] * x.x + r[5] * x.y + r[6] * x.z + r[7], r[8] * x.x + r[9] * x.y + r[10] * x.z + r[11]}; })) return false;
            if (faces) { static const float range[24] = {.004f, .004f, .006f, .006f, .008f, .10f, .006f, .8f, 1.2f, .004f, .006f, .05f, .3f, .3f, .3f, .4f, .01f, .01f, 1, 1, 1, 1, 1, .5f}; const float *x = p + 1 + BoneCount * 12, *y = q + 1 + BoneCount * 12; vec2 s; if (see(a, personMid(p + 1), s)) for (int k = 0; k < 24; k++) if (std::fabs(x[k] - y[k]) > range[k]) return false; }
        }
        for (int i = 0; i < int(shot->things.size()); i++) { const float *p = thing(f, i), *q = thing(g, i); if ((p[0] < .5f) != (q[0] < .5f)) return false; if (p[0] < .5f) continue; for (int bone = 0; bone < shot->things[size_t(i)].bones; bone++) if (!straight([&](int k) { const float* r = thing(k, i) + 1 + bone * 12; return vec3{r[3], r[7], r[11]}; })) return false; }
        return true; };
    bool flying = false; for (auto& l : shot->leaves) flying = flying || l.moves;
    if (!flying) for (int g = std::min(f + Ahead, last); g >= f + 3; g--) if (std::fabs(eyeAt(g).m.time - a.m.time) * a.m.wind < 1e-5f && calm(g, 1.2f, 60, true)) return g;
    return f + 2 <= last && calm(f + 2, 5, 600, false) ? f + 2 : f + 1;
}
const Develop& Stage::develop(int f, float between) {
    lap(nullptr); Moment q; std::memcpy(static_cast<void*>(&q), &shot->data[size_t(f) * shot->stride], sizeof q); if (between > 0) dark->between(between); lap("between"); std::vector<Overlay> over; const float* d = shot->data.data() + size_t(f + 1) * shot->stride - shot->cards.size() * 4; const float k = float(outH) / 1080;
    for (size_t i = 0; i < shot->cards.size(); i++) { const Shot::Card& c = shot->cards[i]; const float* p = d + i * 4; if (p[3] >= .004f) over.push_back({c.px.data(), c.w, c.h, p[0] * k, p[1] * k, c.w * p[2] * k, c.h * p[2] * k, p[3]}); }
    Look look; look.grade = {q.exposure, q.colour, q.warmth, q.contrast}; look.edge = {q.vignette, q.black, q.white, q.grain}; look.number = f; dark->finish(between > 0, float(gap), look, over); lap("finish"); if (timing) std::puts(""); return *dark;
}
void Stage::read(uint8_t* px) { glBindFramebuffer(GL_FRAMEBUFFER, last.fbo); glPixelStorei(GL_PACK_ALIGNMENT, 1); glReadPixels(0, 0, outW, outH, GL_RGBA, GL_UNSIGNED_BYTE, px); }
