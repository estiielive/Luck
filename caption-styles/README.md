# Caption styles

`captions.py` picks the style from the video's shape: wide and square videos get
Horizontal, tall ones get Vertical.

| | Horizontal | Vertical |
|---|---|---|
| Example | [horizontal.mp4](horizontal.mp4) | [vertical.mp4](vertical.mp4) |
| Frame these numbers are for | 1920x1080 | 1080x1920 |
| Font | Coolvetica Regular, normal spacing | same |
| Color | white, solid black outline | same |
| Text size | 134 px | 134 px |
| Outline | 9 px | 9 px |
| Text baseline | 960 px from the top (89%) | 1382 px from the top (72%) |
| Words at a time | up to 4, usually on one line | up to 4, on two lines when needed |
| Pop | 60% at 0 s, 108% at 0.08 s, 100% at 0.17 s, ease out | same |

Lowercase, with key words in CAPITALS.

## Use it

Needs ffmpeg and Pillow (`pip install pillow`). Download the free Coolvetica font from
typodermicfonts.com and save it as `fonts/coolvetica.otf` (it is not included here
because its license does not cover sharing the file).

    python3 captions.py clip.mp4 --srt clip.srt

Options: `--caps "secret,heavy"`, `--words 2`, `--no-pop`, `-o output.mp4`.
