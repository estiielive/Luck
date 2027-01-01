// Animals and things of the film. Each is a list of soft shapes, melted together and turned into triangles.
#pragma once
#include <string>
#include <vector>
#include "world.h"

// what a spot is made of; must match film/toy.frag
enum ToyMaterial { Plain, Fur, Feather, Wood, Cloth, Metal, Eye, Screen, Rock, Bread, Rubber, Water, Litter, Paper, Leafy };
struct ToyVertex { vec3 pos, normal, color; float material, open, thick; uint8_t bone[4], weight[4]; };
struct ToyMesh { std::string name; int bones = 1; std::vector<ToyVertex> v; std::vector<uint32_t> i; };
std::vector<ToyMesh> makeToys(); const char* toyStamp();
