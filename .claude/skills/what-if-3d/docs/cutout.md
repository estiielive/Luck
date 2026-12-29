# The cutout preset

Flat, thick-outlined paper puppets standing in a painted 3D town, filmed by a real camera with depth of field. A dry storyteller talks to "you" about one impossible thing, and follows it until it hurts. Start with `whatif new episodes/<name> --preset cutout`. The finished example is `episodes/one-day-ahead` (28 lines, 75 pictures, 2:18).

**Where the rules come from.** The look was measured on ten public still frames from four videos of the reference channel, and the opening of one of them. Its motion, sound and full transcript could not be opened from here. The pacing, camera and sound numbers below are the working targets of this preset, not measurements of that channel. To replace them with real ones, see "Match a real video".

## Story

One line of `script.js` is one shot. Every line has two different emotions (`check` refuses one).

| Beat | Share | What happens |
|---|---|---|
| Hook | first 5 s | Something impossible, already happening, in the second person. Then the question. No music |
| Normal world | 10% | One named place, two or three named people, one joke. Whatever matters later is seen here |
| The rule | 15% | Taught by showing it twice: once it surprises, once it proves itself |
| The fun of it | 25% | What everybody would do with it. Fastest cutting, warmest colours |
| The turn | 5% | One small thing is wrong. The music leaves, the light changes |
| The cost | 25% | It becomes personal. Slower, closer, quieter |
| The reveal | 10% | The rule was true, but it meant something else. Told in three steps, each one wider |
| Last picture | 5% | Answers nothing. It opens a door |

- Sentences of 3 to 10 words. A joke is a short sentence after a long one: "Tuesday. So do you."
- The picture tells the joke before or after the voice, never the same thing at the same time.
- Specific beats general: "Morning, my love!" and a LOST CAT poster, not "a woman greets you".
- Someone small says the most frightening line.
- Nothing in the world breaks the rule, not even in the background: if shadows are a day ahead, every shadow in every shot is.

## Pacing

`check` prints these for your episode and names the shots that hold too long.

| | Target |
|---|---|
| Pictures (a cut or a new framing) | one every 1.6 to 3.2 s; about 35 in the first minute |
| Longest hold | 5.5 s, only for the saddest or scariest moment |
| Voice | 150 to 185 words a minute, talking about 70% of the time |
| Silence | 0.5 to 1.5 s after each joke and each shock (`pad`), so that it lands |

Cut on a word, 0.05 to 0.1 s early (`'falls-.1'`): the eye needs a moment to arrive. A line that names two things gets two pictures.

## Camera

`cam: [[when, size, who, { moves }], ...]`. `when` is a number, a word, `'word+.3'`, or `'word#2'` for its second time in the line (a plain `'you'` finds the first one). `who` is a name, `'host'`, or a point `[x, y, z, headSize]`.

| Size | Use it for |
|---|---|
| `ews` `ws` | Where we are; how alone someone is |
| `fs` `cow` | Physical jokes, two people, shadows |
| `ms` `mcu` | Talking |
| `cu` `ecu` | The moment a thought arrives |
| `insert` | One object that fills the frame |

| Move | Feels like | Value |
|---|---|---|
| `push` | Attention. On almost every shot | .05 to .16 of the distance |
| `truck` `crane` `arc` `orbit` | A living world: near things slide past far ones | .06 to .2 |
| `roll`, `rollTo` | Something is off | .02 to .07 |
| `move: 'snap'` | A thought hits. Fast zoom, small bounce | at most one per 10 s |
| `move: 'whip'` | "Meanwhile". Blurred swing | between two people or places |
| `move: 'ease'` | Follow a look or a gesture | .4 to 1 s (`time`) |
| `vertigo` | The floor goes away | once per film |

- `fx` moves the subject off centre: leave room on the side they look at. `az` turns around them, `el` above 0 looks down. Never film two shots in a row from the same `az` and size.
- `ap` is how blurry the background is; `focus` puts the sharpness on someone else. Put something out of focus in front of the lens (`s.branch()`, a shoulder) in every wide shot.
- `follow: 1` stays with a walking person.
- `freeze: [['so+.5', .75]]` stops picture and sound at the top of a disaster. Once or twice per film.
- `cut` between lines: nothing (hard cut), `whip`, `zoom`, `flash`, `iris`, `black`.

## Light and colour

Sets: `square`, `wall`, `empty`. Times: `day dusk night dawn rain match dark`, as `set: { kind: 'wall', time: 'dusk' }`. Several in one shot: `set: [[0, card], ['so', 'wall']]`. Your own places: add functions to `sets: {}` in the episode, copying `engine/cutout/sets.js`.

The colour carries the story: cream and red brick while it is fun, orange when it turns, blue for goodbye, pale pink for the reveal, one flame for the end. Dusk and night add a thin bright rim and long shadows by themselves. `light: { spot: { hand: [s.host, 'r'], r: .8 } }` is a match or a lamp.

## People

`s.cast('olive', 'granny')`: who you see, whose voice moves the lips. Looks are in `people.js`. The host keeps their round head and the thickest line; everybody else has a drawn face with a nose. One silhouette, one colour and one funny detail each.

`s.act(rig, [[when, pose, face, overrides, seconds], ...])`, `s.walk(rig, [[when, x, z], ...])`, `s.hold(rig, 'l', s.basket(4))`, `s.put(drawing, { x, y, z })`. Change pose on the word, with a blend of .12 to .25 s: fast into the pose, then hold it. The person who listens reacts 0.3 to 0.5 s after the word.

`s.ghost(rig, { wall: z })` is a shadow with a mind of its own.

Props: `loaf baguette basket pot umbrella cup ball paper matchstick notebook binoculars cat van calendar sandwich ladder branch`. Effects: `puff bits ticks mark lines`. Screen: `s.hit(when, power)`, `s.flash`, `s.black`.

## Sound

`render` mixes voice, score, room and effects to -14 LUFS. List effects as `sfx: [[when, name, loudness]]`.

- **Every gesture that matters has a sound, and it peaks on the same frame.** Whooshes start early by themselves so that their loudest moment is on the cut. Whip and snap moves bring their own sound.
- Three layers for a disaster: a slide up, a hit, a small thing that keeps rolling (`slideup`, `thud` + `clatter`, `meow2`).
- Jokes get one dry instrument after the line: `button plink plonk ta wah ding`.
- **Silence is an effect.** `hush: [['gone', 1.2]]` stops everything. Use it before the reveal and after the biggest hit.
- Rooms (`amb`): `town quiet crowd rain evening night dawn wind dead`.
- Score (`mood`): `town bounce sneak puzzle wonder tender dread reveal void end none`. All share one tune: cheerful at first, slow and alone at the end.

Effects: `whip swoosh swish snap pop pop2 bell meow meow2 gasp gasp2 umbrella match step step2 shutter scratch bite murmur cheer laugh dog pencil paper tear rooster thud bodyfall clatter smash dooropen townbell slide slideup powerdown flicker stinger button subdrop shimmer spook heart rise bonk potsmash plink plonk ding ta wah thunder applause boom boom2 buzz chimes cloth clunk cork doorclose flock glass matchstrike sadtrombone spring squeak tick tock whoosh zippo`.

Need another one? `bin/sfx.py find <words>` searches about 15,000 public domain recordings, `bin/sfx.py add <name> <id> [start] [seconds]` puts one in `kit/`. Credits are kept in `kit/CREDITS.md`.

## Match a real video

```
node bin/whatif.mjs analyze film.mp4          # every frame: cuts, camera, voice, sound, colours
node bin/whatif.mjs analyze transcript.txt    # only the story: a transcript pasted from the video page
```

It takes about a third of the length of the video and writes `film.analysis/`: `report.md`, `shots.csv` (each shot with its length, camera and words), contact sheets, `transcript.srt` and `style.json`. **Copy `style.json` into an episode folder** and `check` measures the episode against that video instead of the table above. Study a video for its rhythm and craft; write your own story, people and places.

## Order of work

1. Script, then `voice`. The voice decides the timing; never animate before it.
2. `check`: fix the pacing on paper first.
3. `sheet --cuts`: one frame of every picture. Is each one clear at thumbnail size? Is anything cut off? Are two in a row the same?
4. Look at every joke and every hit frame by frame (`still --t`).
5. `render`, then listen once with your eyes closed.
