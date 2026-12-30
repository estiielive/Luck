// Surface maps drawn by the program itself when it starts. Nothing is loaded from disk.
#pragma once
#include "gl.h"

// Every surface has two pictures:
//   map:    r = colour variation, g = height, b = 1 on the stone and 0 in the gap, a = roughness
//   normal: rg = normal, b = how open the spot is (cracks and gaps are dark)
struct Surface { GLuint map = 0, normal = 0; float size = 1; };  // size: metres covered by one tile
struct Textures { Surface paving, masonry, rock, bark, knit, twill, skin, strands; GLuint noise = 0; };   // the last four dress the hero
Textures makeTextures();
bool inPavingGap(float across, float along);   // metres on the path: is there earth between the stones here?
