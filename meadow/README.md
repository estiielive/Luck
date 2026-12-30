# Meadow

A small real-time renderer in C++17 and OpenGL 3.3: a meadow at sunset with a river, a stone bridge, lamps, trees and the host as the hero. Everything you see is made by code. There are no image or model files.

The picture is built up in 12 steps. You can switch them on one by one.

| Step | Effect | Where it lives |
|---|---|---|
| 1 | Soft sun shadows that stay still when the camera moves | `shaders/shadow.glsl`, `Renderer::drawShadows` |
| 2 | Ambient occlusion in grass, corners and gaps | `shaders/ao.frag`, `ao_blur.frag` |
| 3 | Ground noise in three sizes, broken path edges | `groundMaterial` in `shaders/scene.frag` |
| 4 | River reflection: flipped camera, half size, bent by ripples | `Renderer::drawMirror`, `shaders/water.frag`, `ripples.glsl` |
| 5 | Roughness map for every surface | `sunShine`, `skyShine` in `scene.frag`, `src/textures.cpp` |
| 6 | Normal maps for bumps and cracks | `bumped` in `scene.frag`, `src/textures.cpp` |
| 7 | Bloom on lamps and other very bright spots | `shaders/bloom_down.frag`, `bloom_up.frag` |
| 8 | Caustics on the river bed | `shaders/caustics.glsl` |
| 9 | Sunlight through leaves and grass | `sunThrough` in `scene.frag` |
| 10 | Warm rim light on the hero | end of `scene.frag` |
| 11 | Volumetric fog in the distance | `shaders/fog.frag` |
| 12 | ACES filmic tone mapping | `shaders/finish.frag` |

The folder `frames/` has a picture of every step, with a close-up before and after.

## Build and run

You need CMake 3.16 or newer and a C++17 compiler. CMake downloads GLFW by itself if it is not installed.

    cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
    cmake --build build --config Release

Then start `build/meadow` (on Windows with Visual Studio: `build\Release\meadow.exe`).

| Key | What it does |
|---|---|
| Left / right arrow | previous / next step |
| W A S D | walk |
| Mouse with the left button held | look around |
| Shift | walk faster |
| Esc | quit |

## Pictures without a window

    build/meadow --shot picture.png --step 12 --cam main --size 1920x1080 --samples 16
    build/meadow --test-shadows
    python3 tools/reference_frame.py 8        # the reference frame of step 8, needs Pillow

`--cam` takes a name (`main`, `close1` … `close12`) or your own camera: `x,y,z,lookX,lookY,lookZ,angle`.

## Change it

- **Sun:** `sunDir` in `src/renderer.cpp`, `SUN_COLOR` in `shaders/common.glsl`.
- **Hero:** shape and colours in `src/hero.cpp`, the face in `face()` in `scene.frag`.
- **Places:** river, path, trees and lamps are short lists at the top of each part of `src/world.cpp`.
- Shaders are read when the program starts, so a change there needs no new build.

Made with GLFW (window), the Khronos OpenGL headers and stb_image_write (PNG). The tone mapping curve is Stephen Hill's fit of ACES.
