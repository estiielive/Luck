# What six what-if channels show (31 December 2026)

Channels: @mikoif, @ifnation-f4z, @nikoif, @raphexplores, @what-if-hero, @heyrealityglitch.
Data: `videos.csv` (313 videos, 187 million views).

## What was looked at, and what was not

| Looked at | How many |
|---|---|
| Titles, views, lengths, ages | 313 videos |
| Thumbnails, full size | 313 |
| Three pictures from inside each video | 313 videos |
| Description, chapters, likes | 44 videos (20 with chapters) |
| Replay curve (which moments are watched again) | 32 videos |

**Nobody here has watched or heard these videos.** YouTube answered with its bot check, and that is not worked around. So nothing in this file is about their cutting speed, voices, music or exact words. If you have a video as a file, or paste its transcript, `node .claude/skills/what-if-3d/bin/whatif.mjs analyze <file>` measures all of that.

"Times neighbours" compares a video with the 8 uploads before and 8 after it on the same channel. That takes out most of the channel's growth. 1.0x = normal for that channel at that moment. Only videos older than a day and a half count (144 videos). These are patterns, not causes, and groups under 15 videos are weak evidence.

## The six channels

| Channel | Subscribers | Middle video | Best video | Uploads per week |
|---|---|---|---|---|
| Miko | 222K | 270K views | 14.0M: 1,000-Pound Weights for 10 Years | 4 |
| IFNation | 121K | 515K | 3.5M: Understand Every Language | 14 |
| Raph Explores | 105K | 54K | 2.7M: Genetics of EVERY Animal | 7 |
| Reality Glitch | 82K | 206K | 2.4M: Swapped Bodies With An Abusive Father | 17 |
| Niko | 61K | 378K | 2.9M: the Villain Humanity DESERVED | 4 |
| What If Hero (3D) | 24K | 84K | 1.1M: Trained in Prison for 1,000 Years | 7 |

Miko posts the least, together with Niko, and has by far the biggest hits. More uploads did not mean more views per video.

## 1. The idea matters most

| Kind of idea | Videos | Middle video | Hits (over 2x) | Flops (under 0.5x) |
|---|---|---|---|---|
| Secret training, weights, gravity | 20 | **2.3x** | 50% | 20% |
| Born with ... / genetics | 15 | **1.5x** | 47% | 7% |
| Raised by / your family's secret | 10 | 1.2x | 20% | 20% |
| Gods, dragons, magic | 21 | 0.9x | 19% | 19% |
| Endless IQ, luck, aura | 13 | 0.8x | 23% | 38% |
| Money | 4 | 0.7x | 0% | 50% |
| Crush, romance | 10 | 0.5x | 20% | 50% |
| "Everyone knows / everyone but you" | 10 | 0.5x | 20% | 40% |

The hits have the same four parts: **a price** (years, weight, pain), **a secret** (nobody knows what you can do), **a number**, and **a moment when everyone finds out**.

- Titles with a number: 1.55x. Without: 0.80x.
- "Secretly trained ... for 10 years" also flops when it is copied again: Mariana Trench 0.13x, 100x Gravity for 1 Year 0.18x. The place has to be new, not only the number.
- Sleep compilations and "Part 3" do worse than the first film.

## 2. Length

13 to 17 minutes did best (2.6x, only 13 videos), 24 to 32 minutes next (1.3x), 20 to 24 is safe (1.2x, few flops). 10 to 13 minutes did worst here (0.4x), though most of those come from two channels. **Aim for 13 to 25 minutes when the story carries it. Never stretch.**

## 3. How the hits are built (chapters and replay curves)

- **They open inside the climax**, 25 to 65 seconds, then jump back ("Three weeks earlier"). "Don't move", "Live on Air", "One punch", "Nowhere to look".
- **A new chapter every 43 seconds** (middle value).
- **About 3 moments per 10 minutes get replayed**, 2 to 3 minutes apart; the first by minute 2:30, the strongest usually around the middle of the film (between 28% and 98%).
- What gets replayed is nearly always **the hidden strength coming out in front of people**: "One band off", "Thirty thousand watching", "Vesper", "One of us gets out of the way". Quiet proof works too: "Forty coconuts", "Two legs".
- Descriptions start with the scene in two sentences, in "you" form, and end on a question.

## 4. Thumbnails

Measured on all 313: brightness, contrast, colour strength, amount of detail, number of colours. **None of them explains the views** (strongest link 0.19 on a scale from 0 to 1). A louder picture is not a better one. What can be seen by eye in the 36 best next to the 36 weakest:

| The strong ones | The weak ones |
|---|---|
| One impossible thing, understood in a second: a dropped 1000 LB band breaks the floor | A label explains the idea: "REGRET COUNTER", "FRIENDS VISION" |
| The hero is calm while the world breaks | Hero and world are equally excited |
| Someone else reacts for us | Nobody reacts, or everybody poses |
| 0 to 4 words. The best put the number **on a thing in the scene**: a weight, a sign, a gauge | Words float over the picture and repeat the title |
| Always the same hero, same clothes, same shape of head | The hero changes or is half hidden |
| Head about a third to half of the height, at the side | Several heads of the same size |

Careful: many weak ones are also older, from when the channel was small.

## 5. What this means for our channel

1. Our hero is already easy to recognise: spiky hair, red headband, dark hoodie, red shoes. Keep them in every film and thumbnail.
2. All six draw flat or simple cartoons, one simple 3D. **Our film-quality 3D light is what nobody else here has.** Use it for the impossible picture, not only for scenery.
3. Borrow the building plan, never their characters, pictures, titles or scripts. YouTube does not pay for generic or repetitive series, and it judges the channel as a whole, so every film needs its own place, story and turn.
4. "One second" (time stops for everyone but you) belongs to a kind that runs at 0.5x under that title. The same film also has a price, a number and a secret: ten years for one second. **Sell that.**

## Does our thumbnail scorecard see what viewers see? (blind test)

12 thumbnails, one hit (more than 2x its neighbours) and one flop (less than half) from each of the six channels, all uploaded between 1.5 and 32 days before the data was read, shuffled, scored by a reviewer who did not know the numbers (`blind-test/`).

- **5 of 6 pairs the right way round**, the sixth a near miss (40 against 41 of 60). A random hit scored above a random flop in 76% of all comparisons; guessing would give 50%.
- The strongest single question was "does it raise a question at once" (74%), then "one clear focus" (69%) and "a strong feeling" (67%). "Craft" did not separate them at all (46%): polish alone does not make people click.
- 12 pictures are few: chance alone gets 5 or more of 6 pairs in about 1 of 9 tries. One of the flops is a 12-hour sleep compilation, which is an easy one. Treat it as a good sign, not as proof, and repeat it with our own films when there are some.
