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
| 10 | Warm rim light on the hero | `shaders/hero.frag` |
| 11 | Volumetric fog in the distance | `shaders/fog.frag` |
| 12 | ACES filmic tone mapping | `shaders/finish.frag` |

The folder `frames/` has a picture of every step, with a close-up before and after.

## The same 12 steps on the hero

The hero has their own shader (`shaders/hero.frag`) and the same 12 steps, one by one: own soft shadows, dark folds, cloth and skin noise, the meadow mirrored in the eyes, roughness, stitches and pores, glints that bloom, moving water light, sun through ears and hair, warm rim, fog, ACES. `--hero 0` to `--hero 12` shows each step; pictures are in `frames/hero_*`.

## Build and run

You need CMake 3.16 or newer and a C++17 compiler. CMake downloads GLFW by itself if it is not installed.

    cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
    cmake --build build --config Release

Then start `build/meadow` (on Windows with Visual Studio: `build\Release\meadow.exe`).

| Key | What it does |
|---|---|
| Left / right arrow | previous / next step, for the place and the hero together |
| Up / down arrow | next / previous step of the hero alone |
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
- **Hero:** shape and colours in `src/hero.cpp`, skin, cloth, hair and face in `shaders/hero.frag`.
- **Places:** river, path, trees and lamps are short lists at the top of each part of `src/world.cpp`.
- Shaders are read when the program starts, so a change there needs no new build.

## Films

`meadow_film` draws whole films with the same shaders. A film is a folder with a script, voices and shots written in Python; every shot says who stands where, how they move, what they feel, and what the camera does.

    python3 film/make.py film/one-second                      # everything: write the shots, draw, mix, join
    python3 film/make.py film/one-second --only end4* mila5   # only some shots
    python3 film/make.py film/one-second --minutes 60         # stop after an hour, the next run goes on from there
    python3 film/make.py film/one-second --fine               # the same film in 4K at 60 pictures per second

The result is `film/one-second/build/one-second.mp4`. Only shots that changed are drawn again. On four processor cores without a graphics card one minute of film takes about 15 minutes.

### 4K at 60 pictures per second (`--fine`)

The files of this version lie in `film/one-second/build60`, next to those of the first one. It needs a processor with AVX2.

* **Sharpness.** Every drawing is 1920x1080, each time shifted by a part of a pixel. `film/develop.cpp` puts them together over time into a picture of 3840x2160 with real detail, not a stretched one. Letters and chalk are drawn at twice the size.
* **60 pictures.** Half or more of the pictures are not drawn but worked out: the program knows exactly how far every point moves, so it can place it anywhere between two drawings. It looks ahead first. Fast or curved movement, a talking mouth and flying leaves are drawn more often than a calm picture.
* **Motion blur.** Only what moves is smeared, along its own way, as if the shutter were open for 80 % of one picture (1/75 s).

| File | What is in it |
|---|---|
| `film/one-second/script.py`, `gaps.py` | all lines, who says them, the pause before each line |
| `film/one-second/act1.py` … `act5.py` | the shots |
| `film/one-second/place.py` | the frozen world: who hangs where in the air |
| `film/one-second/voices/` | the recorded voices and the time of every word |
| `film/director.py` | shots, camera, people, dog, duck, things, sounds |
| `film/rig.py` | poses, walking, hands that reach a point |
| `film/toys.cpp` | dog, duck, bench, kite, phone, leaf and the other things |
| `film/stage.cpp` | the film renderer: small picture grown to 1920x1080 over time, focus blur, less detail far away |
| `film/develop.cpp` | the last steps for 4K at 60: growing, in-between pictures, motion blur, glow, colours, letters |

To make a new film, copy the folder `film/one-second`, write a new `script.py`, record the voices with the what-if kit in `.claude/skills/what-if-3d`, and write new shots.

Made with GLFW (window), the Khronos OpenGL headers and stb_image_write (PNG). The tone mapping curve is Stephen Hill's fit of ACES.
