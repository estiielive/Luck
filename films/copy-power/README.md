# Copy Power

"What If You Could COPY Any Superpower... But It Has To HIT You First?" 18 min 40 s, 16:9, plus a 47 s vertical teaser.
The places are real 3D. The characters are flat drawings standing in them.
The finished videos are not stored here (too big for git); `sh build.sh` makes them again.

| File | What it is |
|---|---|
| `script.txt` | The whole script, one shot per line. Edit this first. |
| `acts/a.js` … `d.js` | What each shot shows. The comment after `// ~` lists its sound effects. |
| `rig.js`, `fx.js`, `stage.js` | The cast, the powers, and how a shot is put together. |
| `places.js`, `paint.js`, `world.js` | The 3D places, their painted surfaces, and the engine that lights and draws them. |
| `camera.js` | The camera moves: push, truck, arc, orbit, pull, crane, rise, drop, whip, crash, hero, high, swoop. |
| `scout.mjs`, `moves.py` | Pick a move for every set-up and write `moves.json` (and `moves-short.json` for the teaser). |
| `moves_fix.json` | Your own choice of move for a shot. It wins over the automatic one. |
| `mix.py` | Music, effects, voices, loudness. |
| `tools.mjs`, `beats.py`, `env.py` | Script to timeline: when each line and each sentence starts, and mouth shapes. |
| `art.js` | The channel banner and logo, and the teaser's last card. |

See one shot: serve the page with `?id=l20`, or a stretch with `?from=720&to=764`.

The published film uses a recorded narrator. Put its lines in `voice/narrator/<line id>.flac`; `voice/narrator.json` says when each one starts, how long it runs and how loud it is. Without that folder the built-in narrator speaks instead.
