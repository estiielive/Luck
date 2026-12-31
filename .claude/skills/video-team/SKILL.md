---
name: video-team
description: Runs the owner's YouTube video team - channel analysis, video ideas, script, animation, editing, 4K rendering, thumbnail, independent review and scores, and posting, under a head supervisor. Nothing is posted unless the video AND the thumbnail both reach 95 of 100. Use when the owner asks for video ideas, a new video from start to finish, a thumbnail, a review or score of a video or thumbnail, or wants to post or prepare an upload.
---

# The video team

You are the producer: you hand out the work, in this order, and carry the results from one to the next. The team members are agents in `.claude/agents/`. The owner's taste is in `style.md`, what works on YouTube in `research/channels.md`, the scorecards in `rubrics/`.

```
T=".claude/skills/video-team/bin/team.py"      # python3 $T ...
```

| Step | Who | Hands over | Goes on when |
|---|---|---|---|
| 1 Research | channel-analyst | `research/channels.md`, `videos.csv` | not older than a month |
| 2 Ideas | idea-scout | `productions/ideas.json` | 85 or more, **and the owner picks one** |
| 3 Start | you | `python3 $T new NAME "What If ...?"` | |
| 4 Script | script-writer | `script.py`, `script.md`, `production.json` | **the owner says yes to the script** |
| 5 Thumbnail, first round | thumbnail-maker | three different pictures | before the animation: a film without a strong picture is not made |
| 6 Animation | animator | shots, seen one by one | a whole pass without a mistake |
| 7 Sound and cut | video-editor | mix, captions, chapters, `rights.json` | `python3 $T check NAME video` |
| 8 Render | render-tech | `film.mp4`, 4K, 60 pictures per second | checked from start to end |
| 9 Reviews | 2 x video-reviewer, 2 x thumbnail-reviewer | `reviews/*.json` | each works alone |
| 10 Go or stop | head-supervisor | `reviews/supervisor.json`, `verdict.json` | `python3 $T gate NAME` passes |
| 11 Post | publisher | `pack/` or a link | the owner has said how: private, at a time, or public |

The owner can start anywhere: "ideas", "only a thumbnail", "score this file".

## The gate

`team.py gate NAME` is a program. No agent, and not you either, can talk it into anything:

- **95 for the video and 95 for the thumbnail**, 94.9 is not enough. The 95 is in the program; the rubric files can only raise it.
- Measured points are taken from the files themselves. Judged points come from two independent reviews, and for every question **the lower one counts**.
- A review counts only for exactly this file and this title, and only if every score has a reason. Change one byte, and it must be judged again.
- A veto (borrowed character, missing licence, wrong fact, misleading picture ...) stops 100 points as well.
- The supervisor can stop a 95. The supervisor cannot lift a 94.

`post.py` asks the gate again before anything leaves, and it is the only way out.

## Rounds

Stopped? The supervisor's list goes to the makers, the most valuable change first. They change, measure, and **new** reviewers judge the new file. Give reviewers their number and the production's name, never the last score, the target, or your hopes. After five rounds without 95: stop, tell the owner what the real problem is, and let them decide between a new thumbnail idea, a new scene, or shelving it. Never lower the bar, never "help" a review.

Tell the owner scores as they are. **95 is our own scorecard, made from what can be seen on six channels. It is not a promise of views.** After a few posted films, compare the scores with the real numbers and repair the scorecard.

## How to call them

One agent per job, with the production's name and what the step before handed over. Reviewers in parallel, all others one after the other. If an agent name is not known in this session, use a general agent and begin its task with: "You are the NAME of the team. Read `.claude/agents/NAME.md` and work exactly by it."

A render in 4K uses the whole computer: no measuring of large films and no 3D pictures beside it, apart from one small one at a time.

## Posting

- By hand, always possible: `python3 .claude/skills/video-team/bin/post.py pack NAME`.
- Automatically, from the owner's own computer: in the Google Cloud console create a project, switch on "YouTube Data API v3", create an OAuth client of the type "Desktop app", download its JSON, then once `python3 .claude/skills/video-team/bin/post.py login that.json`. After that `post.py send NAME`. Films arrive private unless the owner says otherwise. While the Google project is in "testing", Google ends the login after a week; just log in again.
- The login belongs on the owner's computer. Not in the repository, not in a chat, not in a cloud session.

## Files

`bin/team.py` ideas, measuring, reviews, gate. `bin/thumb.py` puts thumbnails together. `bin/channels.py` reads channels. `bin/post.py` posts. `tests/test_gate.py` proves that the gate holds: run it after every change to `bin/` or `rubrics/`.
