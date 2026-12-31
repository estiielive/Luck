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
