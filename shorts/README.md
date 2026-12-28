# Shorts maker

Turns a script plus a 3D scene into a finished 1080x1920 YouTube Short: cartoon animation, narration,
word-timed captions, sound effects and a music bed. It runs offline, with no paid services.

    bash setup.sh                                  # once: JS packages, voice and word-timing models
    bash make.sh episodes/door-lock                # voice -> render -> mix -> episodes/door-lock/door-lock.mp4
    bash contact.sh episodes/door-lock 0.5,2,4.1   # up to 24 stills on one sheet: build/sheet.jpg
    .cache/venv/bin/python engine/check.py episodes/door-lock   # length, loudness, frozen/black frames, clear narration

## The two looks
- **Flat doodle in a detailed set** (`engine/flat.js`, the house look, used by every episode): paper-doll characters drawn on
  a card, placed in textured, physically lit cutaway sets. Put `doodle()` at the top of `scene.js` and the normal kit functions
  (`person`, `room`, `mat`, ...) switch to it. `person({ wear, backWear })` draws clothing or a backpack. `episodes/elevator`
  is built by hand from the lower-level parts instead (return `look`, call `studio(renderer, scenes)`).
- **3D cartoon** (`engine/kit.js`): round bold-outlined people, saturated sets. This is what a scene gets without `doodle()`.

## New episode
1. `episodes/<name>/script.json`: 14-17 short lines, about 200 words (around 60 s at speed 0.98), with a new visual for every line. Open with something going wrong for a character, give one idea
   per line, end on a joke. `voice` picks the narrator (11, "Adam", is the house voice). `say` overrides how a line is pronounced.
   Check every factual claim before rendering.
2. `episodes/<name>/scene.js`: default export `(timing, renderer) => ({ sfx, look?, update(t, camera) -> { scene, ui } })`.
   Time every action off the spoken words with `w('line', 'word')`, so the episode survives a change of voice.
   `shoot()` handles cuts, push-ins and shakes; `ui` draws stamps, tags, ticks and flashes (`engine/ui.js`).
3. `episodes/<name>/sound.txt`: the sound cues (format at the top of `engine/sound.py`, rules in `CLAUDE.md`). They use real public-domain
   recordings from `engine/recordings.json`, or sounds made by earshot. Episodes without this file get the older built-in sounds.
4. Run `voice.py` first (it writes `build/timing.json`), check stills for every line, then do the full render.
   Keep the action above the captions, which sit 70% down the frame.
