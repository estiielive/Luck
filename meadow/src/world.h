// The place: ground, river, path, bridge, wall, rocks, lamps, trees, grass, flowers and the hero. All of it is built in code.
#pragma once
#include <vector>
#include "math3d.h"

struct Vertex { vec3 pos, normal; vec2 uv; uint8_t color[4]; vec2 extra; };  // extra: ground only. x = metres from the middle of the river, y = metres from the middle of the path (minus on the left)
struct Mesh { std::vector<Vertex> v; std::vector<uint32_t> i; };
struct Blade { vec3 root; float height, turn, bend, hue, width; };
struct Leaf { vec3 pos; float size; vec3 dir; float hue; vec3 normal; float phase; };  // hue 0..1 = leaf green to yellow, 2 = white petal, 3 = red petal, 4 = yellow heart. phase: 0..1 for the wind, plus 0..8 for how open the leaf sits in the tree
struct FarTree { vec3 pos; float size, hue; };

struct World {
    Mesh ground, paving, masonry, stone, bark, iron, glass, hero, roundTree, pineTree;
    std::vector<Blade> grassNear, grassFar, grassOverPath;  // grassOverPath: the tufts that break up the edge of the path (step 3)
    std::vector<Leaf> leaves; std::vector<FarTree> roundTrees, pineTrees; std::vector<vec3> lamps;
    vec3 heroPos; float heroTurn = 0;
};
World makeWorld();
Mesh makeHero();
float groundHeight(float x, float z);
