# Thumbnails

Glossy comic thumbnails for the Bolt channel, drawn by code. `node make.mjs copy-power` writes `out/copy-power.jpg` (1920x1080, under YouTube's 2 MB limit) and a phone-size copy to check it still reads small.

## The style, as rules

1. **One crazy idea, understood in one second.** Bolt beaten up, a power in each hand, asking for more (`scenes/again.js`). Never two stories in one picture.
2. **Bolt is huge.** His head is about half the picture height, and his lightning-bolt hair is always fully visible: it is his trademark.
3. **One big feeling on his face.** Cocky, terrified, crying, furious. Nothing in between.
4. **Something oversized next to him.** A fist, a photo, a monster hand. It touches him or he holds it.
5. **One to three words, yellow or white, thick black edge, tilted up.** They add to the title, never repeat it. A small green tag ("+1 POWER") is allowed.
6. **Bright background, slightly blurred,** with light rays pointing at the action. Purple or blue behind Bolt's teal and orange.
7. **Two lights:** warm orange from the left, electric blue from the right, as a thin bright edge on everything.
8. **Keep the bottom right corner empty.** YouTube puts the video length there.

## Making a new one

Copy a file in `scenes/`, change the picture, run `make.mjs` with its name.

| File | What it gives you |
|---|---|
| `bolt.js` | Bolt's head, hair, scarf, hoodie, sleeves, open hand, fist, power ball. Eyes: `brand` `wide` `half` `wince` `shut`. Brows: `cocky` `angry` `scared` `sad`. Mouths: `grin` `scream` `grit` `sob` `smirk`. `dent` squashes the head. |
| `places.js` | Backgrounds: `arena`, `day`, `night`. |
| `kit.js` | The glossy shading (`form`), lettering (`words`, with `fit` for a maximum width), lightning, impact burst, light rays, rocks, drops, sparkles, final colour. |

Font: Kanit Black Italic, SIL Open Font License (`fonts/Kanit-OFL.txt`). No pictures from other channels are used; they only showed what style was wanted.
