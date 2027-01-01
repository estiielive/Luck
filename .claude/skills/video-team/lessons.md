# What the reviews have taught us

The makers read this after `style.md`; the reviewers do not. After each review round the head supervisor adds what was new, in one line, and removes what a tool now does by itself.

## Film

- **Distance between people.** An adult and a child never have their faces close together or turned to each other at arm's length, unless it is a parent. Look at every two-person picture on its own: how would a stranger read it? (One second, 9:41, first version.)
- **Contact.** A hand that pulls, pushes or holds must really touch. Pin it (`pin`), then compare the place of the hand with the place of the thing: less than 3 cm apart.
- **Show the moment that matters.** Landing, touching, recognising: the picture is on it when it happens, not just before or after.
- **Faces in big moments.** Whoever feels most is seen from the front. In a hug, the camera goes behind the other one, on the side to which the head leans.
- **Frozen people still tell the story.** What a face shows must fit what the film knows at that time (joy, surprise, fright, fear, trust).
- **What was moved stays moved.** Keep a list of what the hero changed, and go through all later pictures with it.
- **The rule of the world holds from the first second.** What shows that time stands still (things hanging in the air) may not be seen before it stops, not even a ball waiting for its throw.
- **Look at the background at full size.** Trees that were made for the distance (plain cones) stood right behind the hero and looked like paper. When the camera goes to a new place, look there at 100 % first; trees near a place of the film are grown in `src/world.cpp` (`fir`, `crown`).
- **Small things that fly past the camera need a real shape.** Loose leaves were four-cornered scraps; now they have a stem, teeth and veins (`uFine` in `shaders/leaf.vert`). Check bursts, rain and litter at 100 %.
- **A clue must be readable on a phone.** If a real shadow is too soft to be seen, paint it.
- **Do not go behind the scenery.** Simple far-away trees are only for far away.
- **Living world, living sound.** Every place that is not frozen has its own quiet sound; what the voice says is gone must not be heard.
- Titles in the picture never lie on a face. Chapters and the description never give away the turn.
- **The biggest feeling needs the best picture.** For every hug, tear and held hand, draw the shot big and ask: do I see a face? Do I see both hands, and what they hold? A hug from behind is two backs.
- A raised finger must stand clear of the head, with sky or trees behind it. In the head it disappears, and the gesture is lost.
- Two people side by side need at least 60 cm between their middles: the heads are wider than the shoulders.
- A thing that matters later (a scratch, a promise, a broken stone) is shown once for 1 to 2 seconds when it happens, without a word about it.
- When a picture proves something, show the proof alone for a second, and only then bring in the hand.
- Count what comes back: three ducks that freeze are three ducks that fly.
- Words and pictures must agree on size. "A grain of sand a day" and "by one finger" do not fit together; "by one hair" does.

## Thumbnail

- **Light first, then retouching.** Draw each half with its own sun (gold from the front left, cool white from the front right). A hero lit from behind needs patches, and patches are seen at full size.
- Dark on dark disappears: beard, hoodie and hair each need their own brightness.
- The background is two or three large, clean, bright fields. Blur it until nothing in it can be read.
- Look at it at 1280 AND at 168 pixels, and in the row with the others, before the reviewers do.
- Two halves need two different FACES (lips pressed together against open mouth), not only two different beards.
- Age is more than a beard: the outline must change too, for example long hair below the headband.
- Golden rim light on a beard looks like carved wood; red light through fingers looks like a second hand. For a thumbnail both go down (`thumbs.sh` does it).
- A hard light outline (`outline`) and one clear field of colour on each side (`fade`) do more in the row than any detail in the background.
- Never cut the hero with straight edges. If a part of him disturbs, draw it again in the right colour.
- A falling person without the place they fall from reads as flying. Show the edge, the gap and a few stones in the air.
- The largest words must not be in the title. "10 YEARS LATER" under a title with "10 years" was said twice; "1 SECOND LATER" makes a question of it.
- Two heads of the same size compete. One leads (about 1.7 times as large), the other one is what he looks at.
- Blue sky is what everybody has. Gold behind the dark hair, violet behind the letters and the light figure: every outline is clear, and nobody in the row looks like it.
- Turn a girl with side hair so far to the front that no bare temple shows, and keep fingers behind the phone: single finger tips on the glass look like balls.
- What joins two people is a hand: one hand on the phone, one holding the girl in the air says the whole film. The grip must be seen closed (the hand comes from behind, fingers and thumb towards us), not two open palms.
- A wall behind people is tinted like the sky behind it and darkened by a third (`middle` with `tint`), and the gap is really open: only the front wall stays (`between`), the rest is sky.
- Switch the camera's blur off for a thumbnail (`blur=0`), cut with `"edge": "depth"`, and blur the background afterwards: everything that is cut out is sharp.
- Zoom into every join at 250% before a review: hands, collar, hem, the holes between arm and body. Critics find exactly these.
- "Then and now" without words: the young face on the phone (`screens` in the recipe), the old face beside it. The title is not needed any more to understand the picture.
- Numbers are the strongest word: one giant figure, the other words small beside it in two lines.
- A hand that holds somebody: fist around the WRIST, her own hand seen behind it, both hands 1.3 times larger than life, thumb laid along the fingers (`thumb_in`, `big_hand` in thumbs.py).
- Never retouch a 3D picture by hand (dark boxes, copied patches): critics find every one. Repair it in the scene or in the thumbnail's own shader and draw again, it takes two minutes.
- An open mouth in a dark beard needs a broad row of teeth and a red tongue, or it looks like a dog's nose.
- A thing that hangs in the air beside an open hand says "time stands still" at once. Keep it free of hair and hands.
- The giant figure must not touch his hair: 30 pixels of air.
- Foreground blur on somebody seen from above made a second, flickering outline (5:46 in "One second"): look at six pictures in a row of every blurred close thing, a single picture does not show it.
- The same small mistakes are found again by every new critic: what one names twice goes to the top of the list (floating treetop, hands between two sleeves, mum's folded sleeve).
- A landing must be seen: dark, white flash and then faces is not enough for the biggest moment of a film.
- The sound mix needs 4 GB of memory: never beside four drawing programs.
