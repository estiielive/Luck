# Shorts: rules for every new video

- Look: the 3D storybook style in `STYLE.md`. Build scenes from `engine/sets.js`; `episodes/ejection-seat` and `episodes/titanic` are good examples.
- Length about one minute, never rushed, a strong hook in the first 4 seconds. Voice 11 in `script.json`.
- Check every fact before writing the script.

## Sound (owner's standing request: use earshot, real-sound and Openverse for all new Shorts)
1. Write `episodes/<name>/sound.txt` (format: top of `engine/sound.py`). Rules from the real-sound skill: every sound has a visible cause,
   about 5 effects per 10 seconds, plain cuts stay silent, backgrounds sit far under the voice, the voice is always clear.
2. Prefer a real recording. Add the sound to `engine/recordings.txt`, then `.cache/ear/bin/python engine/pick.py <sound>`: it searches
   FSD50K (public domain only), trims, lets earshot listen, and writes the best takes with title, author and page to `engine/recordings.json`.
3. Openverse: `python3 engine/openverse.py out.json "words"` for anything FSD50K lacks, music above all. Without an account its daily limit is
   shared and often used up: on "429" stop, do not retry around it. Allowed: CC0, public domain, CC BY (put the credit in the video description).
   Never NC, ND, SA. Freesound asks AI tools not to fetch its pages: do not.
4. No good recording: any design from `.cache/ear/bin/earshot sounds` works by its name, earshot makes it.
5. `python engine/sound.py episodes/<name>` mixes; pictures need no new render. Then `engine/check.py` (speech must stay recognisable, -14 LUFS).
- Never commit raw recordings; `.cache/rec` is rebuilt from `engine/recordings.json`.
