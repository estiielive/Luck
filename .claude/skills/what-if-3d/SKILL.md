---
name: what-if-3d
description: Make long-form (16:9) or vertical "What if...?" explainer videos in a cel-shaded 3D cartoon style, with a customizable host character, voiceover, word-synced action, captions, sound effects and music, all rendered from code. Use when the user asks for a what-if video, a 3D explainer in this style, a new episode, or to change their host character. Also has a `saga` preset for dramatic story videos with anime-style fights (hit-freeze, impact frames): use it for any what-if that has a story, a villain, a twist or a fight. And a `cutout` preset: funny, eerie storytelling with flat 2D inked puppets in painted sets, fast cutting and a moving camera. Can also measure an existing video or transcript (cuts, camera, pacing, voice, sound) and hold an episode to those numbers.
---

# What-if 3D

A 3D cartoon edit style: flat cel shading, thick ink outlines, big cumulus clouds, a round-headed host the disaster keeps happening to, and lettered blocks that slam into the ground to mark each level. An episode is one JavaScript file. Paths below are relative to this folder.

## 1. Ask about the host first

Before writing a new episode, **ask the user how their man should look**, unless `host.json` exists here (then say you are using it and offer to change him). Offer:

1. The live creator, `studio/creator.html` (the user may already have it as a page): they build him, press Copy settings and paste the result.
2. Or just describe him. Ask in one go: head (round stickman or human), build, skin, hair and facial hair, clothes and colours, any gear.

Save the answer as `host.json`; `whatif new` copies it into each episode as `character.json`. Fields and allowed values are `OPTIONS` and `DEFAULT` in `engine/character.js`. Show a still of him before going further.

Also ask, if not said: the question, the length, and whether they will record their own voice.

## Pick a preset

| Preset | For | Start with |
|---|---|---|
| (none) | Bright explainer: "what if gravity doubled?" Levels, meters, jokes | `whatif new episodes/<name>` |
| `saga` | Story, villains, fights, a twist. Letterbox, film grade, glow, dark orchestral score, several voices | `whatif new episodes/<name> --preset saga` |

| `cutout` | A funny story that turns strange: flat inked puppets in painted streets, a cut or camera move every 2 seconds, real recorded effects, a dry storyteller. **Read `docs/cutout.md` first** | `whatif new episodes/<name> --preset cutout` |

**Default to `saga` for this user's story videos**: they asked for every next project to follow its rules. Reference: `episodes/born-stolen` (112 shots, 10 minutes, 11 fight scenes). When the story is funny, odd or eerie rather than a fight, or they ask for the style of the "keep you calm" video, use `cutout`. Reference: `episodes/one-day-ahead` (@@LINES@@ shots, @@LEN@@; the ten-minute plan is in `docs/cutout.md`).

## 2. Setup (once)

`bash setup.sh`. The first voice run downloads about 500 MB of free voice and word-timing models.

For `saga` and `cutout`, also run `bash setup.sh voices`: the acting voices (Qwen3-TTS, free). Needs about 15 GB of disk and 10 GB of memory, and about 10 seconds of computer time per spoken sentence without a GPU. Run it in the background. Without it the simple voice is used and the emotions show only in the animation.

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
node bin/whatif.mjs sheet   episodes/<name> --cuts   # cutout: one frame of every camera setup
node bin/whatif.mjs still   episodes/<name> --shot id --t 1.2
node bin/whatif.mjs preview episodes/<name>     # scrub it live in a browser
node bin/whatif.mjs render  episodes/<name>     # out.mp4; only changed shots re-render
```

`node bin/whatif.mjs analyze <video or transcript.txt>` measures how a finished video is made and writes a report, a shot list and `style.json`; put that file in an episode folder and `check` holds the episode to it. Offer it when the user points at a video they like and can give the file or paste its transcript.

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

## Saga preset: acting rules

The user asked for these on every project:

1. **Every line carries two different emotions that fit the moment**, usually a turn: hope then fear, rage then grief. `check` refuses a line with only one. Write them in `script.js`, one line per shot id:

   `kai1: 'kai: {joy} There you are! {plead} You're coming with me.'`

   From that one line come the recording (each part acted in its own emotion, best of several takes), the face, the hands, the breathing, the lips and the captions.
2. **Nobody is ever a statue.** In `saga` each character breathes, blinks, glances around, shifts weight, and hair and headband tails swing. Characters who only listen need feelings too: `feel: [[0, 'hope'], ['gone', 'grief']]` on the shot for the host, `s.feel(rig, [0, 'hope'], ['gone', 'grief'])` for others. Times can be words of the line.
3. **Backstory before the fights.** Show the childhood, the training in steps that get bigger, one friend, one loss. Give each a place of its own.
4. **Long form is 10 to 11 minutes**: about 100 lines, 1,100 words, 110 shots. A silent shot (`dur: 4`) after every heavy moment.
5. **Deep backgrounds.** Something near, something in the middle, something far, and at least one thing that moves.

Emotions: `tender joy hope grief sad fear horror shock anger rage cold menace silky proud command doubt curious awe pain weary resolve plead playful mock guilt relief hollow suspense epic ache`.

Speaking parts and their voices are in `engine/preset.js`: `narr you kid nine niner boss kai sis mum dad`. `s.cast(config, 'kai')` ties a body to a voice so that its lips move. For a new person add `cast: { name: { voice, color, role, design, line } }` to the episode: `design` describes the voice, and is made once into `voices/<name>.flac`, so they sound the same in every episode. After `voice`, read the "beats to check" list it prints. `mute: true` on a shot keeps a line silent.

Big sets (all in `engine/sets2.js`, most have `.at(t)`): `nursery({open}) lab({tanks, scientists, sign}) cell({num, tally, sun, side}) shaft arena({sign}) post gravityRoom corridor({alarm, open}) bridge hospital dining control({text}) campfire drone smoke flame`. Worlds: `citynight canyon blizzard ash home dawn`. Reuse `episodes/born-stolen/kit.js` for the family, their dark versions, and `near()`, a portrait camera.

## Saga preset: the fight rules

These live in `RULES` at the top of `engine/fight.js`. An episode that breaks one fails to load, and the message names the shot.

| Rule | Value |
|---|---|
| Strike, from full wind-up to contact | 1 to 3 frames (24 fps) |
| Hit reaction | snaps on the very next frame |
| Freeze on impact, by `power` 1 / 2 / 3 / 4 | 1 / 4 / 12 / 20 frames. Fighters, dust, rain and camera all stop; music cuts out |
| Manga impact frames | 1 at power 2, 3 at power 3, 4 at power 4 |
| Two big hits (power 3+) | at least 1 second apart, so the flashing stays at a safe rate |

Feel, which the code cannot check:
- **Never stop between moves.** Each move starts 3 frames after the last contact. Use `wait()` only after a big hit or a launch.
- **Mix outcomes**: about a third blocked, a third dodged, a third landed. Build to one power 4 per fight, two at most.
- **The other fighter must be good.** Let them land something that matters to the story.
- **Cut on action**: a new camera every 1 to 2 seconds, changed a few frames before a contact, never during one.
- After a big hit, use `track` to follow the body to the crater, then hold for about 20 frames.

```js
fightShot({ id: 'fight1', world: 'citynight', amb: 'rain', foe: dark(RIVAL), start: { a: { x: -2.4 }, b: { x: 1.2 } },
  fight(f) {                       // 'a' is the host, 'b' the foe. Everything counts in frames
    f.go('a', { x: .2 }, 7)        // dash. `arc` makes it a jump, z moves in depth
     .hit('a', 'cross', { power: 2, to: 'gut', name: 'first' })   // name = a mark for cameras
     .hit('b', 'hook', { outcome: 'miss', dodge: 'duck' })        // or 'sway'; outcome 'block' also works
     .flurry('a', 6)
     .hit('a', 'spin', { power: 4, name: 'big', launch: { d: 4.5, h: .9, n: 15, end: 'down', crater: true } }).wait(20); },
  cams: [[0, 'low', { a: -.4 }], ['first+-6', 'side', { a: .25 }], ['big+3', 'track', { w: 'b' }]],
  during(s, t, f) { ... } })       // extras: s.streaks(), rain, embers
```

Moves: `jab cross hook upper kick spin slam drop`. Cameras: `side low over face top track`. Keep about 9 m clear in the direction of the last launch. `freeze` and `impact` on a hit override the table when the story needs a longer hold.

## Saga preset: story tools

- `dark(person)`: the same character as a red-eyed, red-rimmed shadow. Use the normal config for the reveal.
- `grade`: `memory lab lens dusk storm evil truth villain warm`. Worlds: `citynight canyon blizzard ash home dawn inside`.
- Sets: `s.nursery s.lab s.steelDoor s.fortress s.house s.crib s.baby s.tank s.monitor s.photo`. Effects: `s.aura s.clash s.streaks s.rain s.embers s.bolt s.shards s.beamLight`.
- `mood` (score): `mystery dread lab chase fight final hero hollow memory cradle truth none`. One lullaby runs through `cradle`, `memory`, `truth` and the `hum` sound, so a tune planted early pays off at the end.
- `amb`: `rain wind lab fire night`. `voice`: a name from the episode's `cast`. `fx`: `monster radio far` treats that line only.
- `s.fx.glitch`, `s.fx.sat`, `s.fx.fade`, `s.ov.cracks`, `s.ov.slam = { text, sub, t, life, size, y, color }`, `s.ov.huds`.

Twist recipe that worked: show every clue in plain sight, give the "villains" lines that mean two things, then replay the same recording, framing and pose with the lie removed.
