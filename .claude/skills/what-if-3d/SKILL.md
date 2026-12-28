---
name: what-if-3d
description: Make long-form (16:9) or vertical "What if...?" explainer videos in a cel-shaded 3D cartoon style, with a customizable host character, voiceover, word-synced action, captions, sound effects and music, all rendered from code. Use when the user asks for a what-if video, a 3D explainer in this style, a new episode, or to change their host character.
---

# What-if 3D

A 3D cartoon edit style: flat cel shading, thick ink outlines, big cumulus clouds, a round-headed host the disaster keeps happening to, and lettered blocks that slam into the ground to mark each level. An episode is one JavaScript file. Paths below are relative to this folder.

## 1. Ask about the host first

Before writing a new episode, **ask the user how their man should look**, unless `host.json` exists here (then say you are using it and offer to change him). Offer:

1. The live creator, `studio/creator.html` (the user may already have it as a page): they build him, press Copy settings and paste the result.
2. Or just describe him. Ask in one go: head (round stickman or human), build, skin, hair and facial hair, clothes and colours, any gear.

Save the answer as `host.json`; `whatif new` copies it into each episode as `character.json`. Fields and allowed values are `OPTIONS` and `DEFAULT` in `engine/character.js`. Show a still of him before going further.

Also ask, if not said: the question, the length, and whether they will record their own voice.

## 2. Setup (once)

`bash setup.sh`. The first voice run downloads about 500 MB of free voice and word-timing models.

## 3. Write the script

Write every line before any animation, and get the user's OK on it.

| Part | Share | What it does |
|---|---|---|
| Normal | 5-8 s | Host in the normal world, one number that will change |
| Turn | 5 s | "But what if..." with a push-in, then the title block |
| Levels | ~85% | 5-9 levels, each worse than the last, each opened by `levelCard` |
| Peak | 20-30 s | The worst level, then one surprising true fact that flips it |
| Tease | 6-10 s | The opposite question, unresolved: the next episode |

- Talk to "you"; the host is "you". Short spoken sentences, 6-14 words. One idea per shot.
- Every level: the number, what your body feels, what the world does, one real fact, a small joke in the picture rather than the words.
- Re-hook every 60-90 seconds: a question, a false ending, or "and that's not even the bad part".
- About 150 spoken words per minute: 8 minutes is about 1,200 words and 130-160 shots.
- Check every number with a source and list the sources for the user. Say "about" where experts differ. No gore: show harm by the pose, the face, dust and craters.

## 4. Build it

```
node bin/whatif.mjs new     episodes/<name>
node bin/whatif.mjs voice   episodes/<name>     # voice + time every word (cached per line)
node bin/whatif.mjs check   episodes/<name>     # runs every shot, prints length and pace
node bin/whatif.mjs sheet   episodes/<name>     # contact sheet: LOOK at it, fix, repeat
node bin/whatif.mjs still   episodes/<name> --shot id --t 1.2
node bin/whatif.mjs preview episodes/<name>     # scrub it live in a browser
node bin/whatif.mjs render  episodes/<name>     # out.mp4; only changed shots re-render
```

Always read the contact sheet before a full render: is the subject clear at thumbnail size, is anything cut off, is something moving in every shot? For long episodes, build and approve one level at a time. If the machine has a GPU, set `WHATIF_GPU=metal` (Mac), `d3d11` (Windows) or `gl` (Linux).

`episodes/gravity/episode.js` is the reference: copy its patterns.

### A shot

```js
{ id: 'jump', say: 'You try to jump.', spoken: '(optional) respelling for the AI voice',
  world: 'meadow', cut: 'cut', mood: 'tense', pad: .3, sfx: [['jump', 'thud', 1]],
  setup(s) { s.d = s.add(s.dust(), 0, 0, 0); },            // once
  play(s, t, p) { s.act(s.host, [[0,'idle','neutral'], ['jump','jump','scream']]); s.d.at(t - s.at('jump')); },  // every frame
  cam: move({ from: [0,1.2,5], to: [0,1.3,4], look: [0,1.1,0], fov: 36 }) }
```

- **Sync to words.** Any time can be a word from the line: `s.at('jump')`, `s.at('the', 2)`. Hits land on the word, never near it.
- `s.act(rig, [[time, pose, face, overrides, blendSeconds], ...], overridesForAll)`. Poses and faces: `engine/poses.js`. `s.cast(config)` adds other characters.
- Close shots of the host: add `fit: 1` to the camera so it follows his height (0-1 for partly). `s.H` is his height.
- `play` must depend only on `t`: no `Math.random()`, no counters, no physics state. Shots render out of order.
- Worlds: `meadow sunset desert snow dead night city space void`, or `{ kind:'void', color:'#7a4fd0' }`. Let the sky get worse as levels rise.
- Props: `block scale bird car weight screen cutout makeTree makeRock makePlanet makeBuilding`. `cutout('/ep/img/x.png', 2)` stands the user's own image in the world.
- Effects (call `.at(secondsSince)`): `dust debris shockwave rim crack`; craters: `s.world.dent(x, z, radius, depth, slot)`.
- Screen: `s.hit(time, power)` shake + flash, `s.meter(label, value, max, {unit})`, `s.label(text, [x,y,z], time)`, `s.pop(TEXT, time)`, `s.ov.speed`, `s.ov.tunnel`, `s.ov.tint`. Captions are automatic; `captions: false` turns them off.
- Cuts: `cut wipe iris flash`. Moods for the score: `light tense dread awe none`.
- Sounds: `boom thud debris crack heart whoosh swish fall drop pop riser rumble ding jump step creak wind tick sting`.
- Vertical version: `size: [1080, 1920]`. Captions and level blocks adapt; pull your own cameras back (`s.portrait` is true).

### The user's own media

- Voice: `vo/<shot id>.wav|mp3|m4a` replaces the AI voice for that shot; words are re-timed.
- Music: `music.mp3` in the episode folder. Effects: `sfx/<name>.wav`.

## Rules of the look

- Average shot 3-4 s, none over 7 s. Cut on the action.
- The camera is always moving a little, low and wide for power, close for faces.
- Everything heavy gets: a fall sound, a hit on the word, shake, dust, debris, and a reaction on his face within 0.2 s.
- One number on screen all episode long (`meter`), climbing.
- His face carries the joke. Change expression at least once per shot.
- Three strong colours per frame at most: sky, ground, and the accent.
