# Shorts maker

Turns a script plus a 3D scene into a finished 1080x1920 YouTube Short: ink-and-watercolour
animation, narration, word-timed captions, sound effects and a looping music bed. It runs offline, with no paid services.

    bash setup.sh                      # once: downloads the voice and timing models (~600 MB)
    bash make.sh episodes/door-lock    # writes episodes/door-lock/door-lock.mp4
    node engine/render.mjs episodes/door-lock --at 1.5,8,20   # quick stills in build/ (needs build/timing.json)

## New episode
1. `episodes/<name>/script.json`: 8-10 short lines, about 110 words, 30-40 s. Open on a surprising claim about
   an everyday object, give one idea per line, and write the last line so it runs into the first (seamless loop).
   Check every factual claim before rendering.
2. `episodes/<name>/scene.js`: default export `(timing) => ({ sfx, update(t, camera) -> THREE.Scene })`.
   Use `mat()` for every surface (it carries the outlines and paint texture) and time actions off spoken words, as `w('line','word')`
   does in `door-lock/scene.js`. Cut objects open with three-bvh-csg.
3. Look at stills for every line before the full render. Keep the action above the captions (70% down the frame).
