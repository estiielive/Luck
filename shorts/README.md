# Shorts maker

Turns a script plus a 3D scene into a finished 1080x1920 YouTube Short: cartoon animation, narration,
word-timed captions, sound effects and a music bed. It runs offline, with no paid services.

    bash setup.sh                                  # once: JS packages, voice and word-timing models
    bash make.sh episodes/door-lock                # voice -> render -> mix -> episodes/door-lock/door-lock.mp4
    bash contact.sh episodes/door-lock 0.5,2,4.1   # up to 24 stills on one sheet: build/sheet.jpg
    .cache/venv/bin/python engine/check.py episodes/door-lock   # length, loudness, frozen/black frames, clear narration

## The two looks
- **3D cartoon** (`engine/kit.js`): round bold-outlined people, saturated sets. Used by every episode except the elevator.
- **Flat doodle in a detailed set** (`engine/flat.js`): paper-doll characters drawn on a card, placed in textured, physically lit
  cutaway sets. Used by `episodes/elevator`. Return `look` from the scene and call `studio(renderer, scenes)` for reflections.

## New episode
1. `episodes/<name>/script.json`: 8-10 short lines, about 85 words (25-29 s). Open with something going wrong for a character, give one idea
   per line, end on a joke. `voice` picks the narrator (6 is the house voice). `say` overrides how a line is pronounced.
   Check every factual claim before rendering.
2. `episodes/<name>/scene.js`: default export `(timing, renderer) => ({ sfx, look?, update(t, camera) -> { scene, ui } })`.
   Time every action off the spoken words with `w('line', 'word')`, so the episode survives a change of voice.
   `shoot()` handles cuts, push-ins and shakes; `ui` draws stamps, tags, ticks and flashes (`engine/ui.js`).
3. Run `voice.py` first (it writes `build/timing.json`), check stills for every line, then do the full render.
   Keep the action above the captions, which sit 70% down the frame.
