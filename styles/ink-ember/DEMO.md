# Demo: "Three Seconds"

One example among many. Don't reuse its story, arc, shots, props or timings.

38.5 s, 16:9, 24 fps (`test.mp4`), and a 24 s vertical teaser cut from it (`short.mp4`). The copies here are compressed; `build.sh` makes the full-quality ones.

**Story.** A magic bolt is one second from your head. You stop time, but only for three seconds, and you can't move the bolt. His magic always follows you, so you walk behind him. It does. His mask breaks, and it's you, older. And he gets ten.

| time | shot | style rule it shows |
|---|---|---|
| 0–2.5 | over the shoulder, the bolt grows | magenta rim, dusk, threat push-in |
| 2.5–4.5 | his face: fear, then calm; the snap at 4.0 | faces, the world changes material |
| 4.5–10 | the question, written beside the frozen bolt | title lettering |
| 10–13.5 | he shoves the bolt; it won't move | the rule, comedy |
| 13.5–17.5 | the brush pen draws the plan | draw the rule |
| 17.5–22 | the walk, past 3 and 2 | the count in the world, colour leaks back |
| 22–24 | behind the mage, 1, snap | low two-shot, near silence |
| 24–28.5 | time resumes, the bolt turns, impact at 26.5 | on ones, ink impact, smoke |
| 28.5–33 | the mask cracks, splits at 30.5 | the reveal |
| 33–38 | he stops time; you are the drawing now; 10 | the colour changes sides |

**Teaser.** Film seconds 0–4.5 and 13.5–30.58, then a 2.6 s card. It stops as the mask splits.

**Score.** D minor, 120 bpm: charge (strings, timpani), cut at 4.0, sly plucked strings and bassoon, the walk with a step per beat, almost nothing at 22–24, full orchestra at 24, the hit at 26.5, thin high strings for the reveal, a low tick to black.

**Build.** `LIB=<the Lemo-Opuscar folder> sh demo/build.sh`. It needs Node, ffmpeg 7 or newer, and the library's `deps voice music`. Files:

| file | draws |
|---|---|
| `demo/rig.js` | the hero, the mage, hands, faces, walk |
| `demo/sets.js` | the plaza and the street |
| `demo/fx.js` | bolt, smoke, pen, lettering, leaves, pigeon |
| `demo/post.js` | the drained world, impact frames, grade |
| `demo/film.js` | the ten shots, captions, teaser |
| `demo/mix.py` | score, effects, voice mix |
| `demo/voice/` | the lines, their start times, captions, subtitle cues |
