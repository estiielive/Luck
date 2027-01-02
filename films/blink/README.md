# Stop Time

"What If You Could STOP TIME... But Only Until You BLINK?" In progress: the whole script is recorded and timed (11 min 13 s, 192 shots). The first 30 seconds are drawn.
The places are real 3D. The characters are flat drawings standing in them.
Videos and voice recordings are not stored here.

| File | What it is |
|---|---|
| `script.txt` | The whole script, one shot per line. Notes in (parentheses) set the tone of a line. |
| `acts/a.js` | What each shot shows. `b.js`, `c.js` and `d.js` are still empty. |
| `acts/lib.js` | The camera flights, the frozen bus, and other short ways to stage a shot. |
| `motion.js`, `rig.js` | How the characters move, and how they are drawn. |
| `cast.js` | The Sandman, the giant eye, eyelids, hanging rain, the stopped world. |
| `places2.js`, `places.js`, `paint.js`, `world.js` | The 3D places and the engine that lights and draws them. |
| `voice.py`, `timeline.json` | Records the lines and sets the timing of every shot. |
| `clip.py` | The sound of the opening 30 seconds. `mix.py` holds the instruments and effects it uses. |

Render a part with the library's renderer, for example the opening:
`node core/render/video.mjs <this folder> --fps 24 --q "from=0&to=30" --out clip.mp4`
