# Ink & Ember

Made from a blank page; techniques from Stick-figure Explainer (stick-explainer) in Lemo-Opuscar.

For "WHAT IF" stories about powers, magic and fights. Long-form 16:9 first; the same scenes re-frame to a 9:16 teaser.

## 1. Essence, and what it's not

A round-headed hero with a fat ink outline stands in a warm painted dusk, and a power with **one clear rule** changes the world around them. When the power is used, **the world changes material**: painted colour drains to ink on paper, and only what is still alive keeps its colour. You can see who has the power with the sound off.

- The tone is a dare, told to "you", in the present tense. The hero is calm when they should not be; the joke is how little they panic.
- Every episode is one question, one rule, one cost, one twist.
- It is **not** a plain stick figure on white, **not** anime with detailed anatomy, **not** a slideshow of pictures with zooms. Nothing on screen is a still: cloth, sparks, leaves or light always move, and when they stop, that is the story.
- The cast is original. Never borrow another channel's mascot, costume or logo.

## 2. Materials and rendering

- **Characters**: flat cel colour in two tones, no gradients. Outer contour 11 px and inner lines 5 px at 1080p for a full figure; the outline scales with the figure, never thinner than 5 px. All parts of a figure are inked together first, so the contour reads as one shape.
- **The light is a direction.** The lit tone is the part's own shape shifted toward the key light; the shadow tone is a cool violet, never grey or black. Magic adds a second, magenta rim from wherever it is.
- **Places**: painted flat shapes with dry brush strokes, thin broken ink lines, lit windows, strips of ground that slide at different speeds. Close shots use a blurred copy of the place so the figure stands clear.
- **The stopped world**: the same picture redrawn by the shader: cream paper, ink contours, hatching in the shadows, cross-hatching in the darkest third. No colour at all except in the "alive" layer.
- **Magic**: hard flat shapes (three tones of magenta, a white core), jagged lightning with an ink edge, and a soft glow only on the glow layer.
- **Smoke and debris**: overlapping inked balls and faceted stones. Never soft particles.
- Flat fields stay clean; the paper grain belongs to the stopped world.

## 3. Colour logic

| role | colour | rule |
|---|---|---|
| ink | `#1B1630` | every contour; never pure black |
| paper | `#F3E8D3` | the stopped world, and the edge round lettering |
| dusk | violet `#3A2358` to rose to amber | the normal world, darker when a threat is close |
| **hero's power** | saffron `#F7B03C` / `#FFC23D` | tuft, scarf, countdown numbers, anything you win |
| **the enemy's magic** | magenta `#FF4FB4`, white core | bolts, rim light, the mask's slit: danger |
| hero's clothes | teal `#2F8583` | nobody else wears teal |
| the villain | plum `#4A3A6B`, bone `#F2E6D0`, old gold `#E4C98E` | |
| the twist | violet `#B04BE8` | kept for the moment the power changes hands |

Saffron and magenta are never decoration: each tells you whose power it is. A new villain can take a new magic colour, but only one per episode, and never teal or saffron.

## 4. Type and subtitles

- **Caveat Brush** is the world's own hand: titles, rules, numbers. Ink on a paper edge in the stopped world; saffron on an ink edge for numbers.
- Numbers are **objects in the scene**, 40–60% of the frame height, standing behind the figure with the figure in front.
- The title card is the question, in three short lines, written letter by letter; the catch comes last and in orange: "for 3 seconds?"
- **Long form has no burned-in captions**; ship the `.srt`.
- **The vertical teaser has captions**: Bangers, one to three words at a time, 74–90 px on the 1080-high grid, ink edge, key words in saffron. They sit at 73% of the height, clear of the Shorts title and buttons. All letter edges are drawn before any letter fill, and the glow is cut away under them.

## 5. Motion

- **24 fps. Figures, leaves and smoke move on twos (12 poses a second); camera, light, the bolt and the power's edge move on ones.** That difference is the hand-drawn feel.
- Poses snap: a small move the other way, a fast arrival that overshoots, then settle. A pose change takes 0.15–0.4 s, then holds with cloth still moving.
- The walk is a strut: one step per half second, on the beat, hands in the pocket. Feet don't slide.
- Faces do the acting with very little: eye size, lids, brows, a 20-pixel mouth. Calm is half-closed lids and a one-sided smirk; fear is small pupils in big eyes.
- A hit is 5–7 frames of ink impact (white on ink, ink on white, one in magenta), one frame of flash, then smoke. At most three flashes in any second, and one such hit per minute.

## 6. Camera grammar

- **Cut every 1.6–2.5 s on average; a shot over 4 s must change inside itself.** The demo averages 3.8 s because its walk and its title are single moves.
- Set sizes against each other: wide, then a face, then a hand. Two shots of the same size never touch.
- **Over the shoulder** for the threat coming at you; **side-on tracking** for the walk; **low two-shot** for hiding behind the enemy; **close on the mask** for the reveal.
- A threat pushes the camera in, and everything that hits shakes it once. In the stopped world the camera glides and never shakes.
- Leave one wide, quiet shot before each big hit.
- For 9:16 the scenes are re-framed, not cropped: pairs stand closer, doodles go above the head, numbers go over the shoulder.

## 7. Sound palette

- **Score**: D minor, 120 bpm, so half a second is a beat and a count of three can land on the music. Threat: short low strings, timpani, a low brass swell. The stopped world: plucked strings, bassoon, glass bells, and a dry clock tick. The walk: a jaunty plucked bass with a step on every beat.
- **The power cuts the music dead.** The snap, a falling tape-stop, then room tone. That gap is the signature; keep one in every episode.
- **Bring it all back at once** when time resumes, louder than it left.
- **Foley** stays small and close: shoe on stone, pen on paper, a cuff, a creak. Magic is a buzzing low drone with crackle, panned to where it is.
- **Voice**: one narrator, close and dry, amused, 2.5–3 words a second, sentences of 3–9 words. About 12–16 dB above the music while speaking, music ducked. Leave 0.5 s of nothing before the twist line.
- −14 LUFS, true peak at or under −1 dB.

## 8. Native moves

- **The world changes material** (the signature). A ragged ink edge runs out from the hand; inside it, colour becomes paper and ink, and only the one with the power stays painted. *Fits:* stopping time, freezing a fight to think, a memory, a rewind.
- **Colour leaks back.** Dusk bleeds in from the frame edges as the power runs out. It is the timer: no bar or clock is needed. *Fits:* any power with a limit.
- **The count in the world.** 3, 2, 1 as giant hand-painted objects the hero walks past. *Fits:* limits, costs, lives left, distance.
- **Draw the rule.** The hero points and a brush pen draws a tiny stick-figure version on the air: what goes wrong, then what works. *Fits:* explaining a power's rule in under four seconds.
- **Ink impact.** The picture becomes two flat tones for a handful of frames at the moment of contact. *Fits:* the decisive blow only.
- **The colour changes sides.** At the twist, the enemy uses the hero's own move and the *hero* is the one drained to paper. *Fits:* betrayal, a copied power, a future self.

Other powers need their own material, one per episode (not in the demo yet): invisibility as a white chalk outline on navy; super speed as the world stretched into brush strokes; mind reading as thoughts pinned on paper scraps; gravity as the picture hung from its top edge; shadow magic as cut black paper with lit eyes.

Our demo opens over the hero's shoulder with a bolt coming, and ends on the enemy stopping time. A new film opens and ends another way: on the cost already paid, on a rule being broken by someone else, on the hero choosing not to use the power.

### The shape of a long episode (8–12 min)

1. **0:00–0:05** the threat and the question. No greeting, no logo.
2. **0:05–0:45** the power appears, the rule is drawn, the first fun use.
3. Three to five rounds, each: a bigger problem, a cleverer use of the *same* rule, a cost that grows. A new place or a new enemy every 60–90 s.
4. **About 70%**: the rule is turned against the hero.
5. **The last minute**: the fight that only works because of something shown in round one; then the twist, and one line that opens the next question.

### The vertical teaser (18–30 s)

Cut it from the finished film: the threat (4–5 s), the rule (4 s), the walk or chase, the hit, and **stop on the frame before the answer**. Close with the question as a card and "full story on the channel". Never show the reveal. In the Short, set the long video as its *related video* so the viewer gets a tap-through link.

## 9. Pitfalls of the medium

- **The drained world is busy.** Hatching behind a figure fights with it. Anything the viewer must read stands in the alive layer with full colour, or against plain wall.
- **Blurred edges turn dark.** The blurred copy is transparent at the frame border; divide by alpha or the border fills with false hatching.
- **Angles have a seam.** Noise along the power's edge must use the direction vector, not the angle, or a straight cut shows on the left.
- **Lettering with fat edges eats its neighbours.** Draw all edges, then all fills. "TIME" read as "7/ME" before this.
- **Effects lines go behind faces**, never across them.
- **Glow washes out captions.** Cut the glow layer under the letters.
- **A tuft or hair on top of a hood** gives the twist away. Check every shot before a reveal for what should be hidden.
- **Things in front of the subject**: a lamp post that crosses the face at the key word. Scrub the walk frame by frame.
- **Smoke made of separate balls** looks like bubbles. Overlap them by half and fade the cloud as one.
- **Magenta on everything** kills the threat. If nothing is dangerous, there is no magenta on screen.

## 10. Engine

The style's own code is in `demo/` (MIT parts noted in `demo/CREDITS`). Copy these files into a new film's folder and write a new `film.js`; don't edit them in place.

- `rig.js`: ink and cel drawing, the hero (`HERO`, `drawHero`), the masked mage (`MAGE`, `drawMage`), hands, faces, the walk cycle. New characters reuse the hero's body with another kit (colours, hair shape, a coat): see `KITS` and how `old` is made.
- `sets.js`: the dusk plaza, side view and street view, with blurred copies. Paint a new place per episode the same way: sky, far, middle, ground strips, one foreground object.
- `post.js`: the finishing shader: `drain` (radius from `c`), `bleed`, `inv` (impact frames), `flash`, `dark`, `ca`.
- `fx.js`: bolts, smoke, debris, glow, the brush pen, lettering, the doodle stick figure, wind, leaves, the pigeon.
- `film.js`: the demo's shots, captions, the teaser cut (`CUT`) and its card. Read it for how layers are used: `w` the world that can be drained, `a` what stays alive, `e` glow.
- `mix.py`: score, effects and voice, all timed to the film.

Then the technique base: `$LIB/styles/stick-explainer/DEMO.md` and the library's `TECHNIQUE.md`.

## 11. Variation space

Change freely in every episode: the power and its rule, the place and hour (a school corridor, a rooftop, a train, snow), the villain's shape and magic colour, the structure, the key and tempo of the score, the title layout, the voice, how the film ends.

Keep: the ink contour, two-tone cel, figures on twos, the hero's round head, bolt tuft and scarf, saffron for the hero's power, the world changing material when a power is used, and the dead stop in the sound.

Recast the hero once, if you want your own mascot, and then leave them alone: a channel needs one face.
