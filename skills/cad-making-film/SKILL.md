---
name: cad-making-film
description: Design a car, machine or product in CadQuery with one or more AI models while recording every version, then turn those records into a making film. Use when asked to design something in CAD and show how it was made, or to film an existing CadQuery design history.
---

# CAD making film

The film can only show what was saved. Set up the recording before the first shape.

## 1. Write the brief

Start from [the round-2 shared spec](../../prompts/05_shared-spec-round2.md), not round 1. Round 1 listed parts to build, and all three models returned the same layout without reasons.

Require this order, in writing, before any modelling:

1. Where it is used, and the problems that place causes.
2. Target numbers for each problem.
3. At least four layouts, compared with calculated numbers.
4. The choice, and which visible shapes follow from it.

Give each model a different place of use and its own folder. State the units, axes and origin. Do not suggest a layout.

## 2. Record while designing

Use [kit/rallykit.py](../../kit/rallykit.py). Each checkpoint keeps the mesh, part list with colours and groups, previews and a copy of the source. Each line in `worklog.jsonl` has a time and says what was done, what failed and what changed.

- Save after each stage: main volume, frame, drivetrain, body, cabin, details.
- Save failures as well. A rejected version is the best scene in the film.
- Never delete or overwrite a checkpoint.
- Name parts consistently (`Engine_`, `SeatR_`, `door_`), because the film selects parts by name.

## 3. Look, measure, fix

Repeat until a pass finds nothing important:

1. `python kit/review.py look ROOT N` draws 15 fixed views and a contact sheet. Open the images.
2. Write down what looks wrong, with the view it was seen in.
3. `python kit/review.py eng ROOT` compares declared numbers with the finished shape.
4. Check parts for collisions, wheels through full steering and suspension travel, and the view from the driver's eye.
5. Fix the cause, then save a new checkpoint.

Rebuild from the source in an empty folder before calling the design finished.

## 4. Build the film

For the look, story, camera, sound and checks, use the `dark-studio-xray-making-film` skill in [dark-studio-xray-making-film](https://github.com/Sunwood-ai-labs/dark-studio-xray-making-film/tree/main/skills/dark-studio-xray-making-film).

Read [film/README.md](../../film/README.md) and reuse the closest `one_<car>.py`.

- Order: a line becomes a volume, the first version grows, the failure is shown, the design is reconsidered, the second version grows, the finished car moves.
- Draw every version from its checkpoint. Do not model an invented "early version".
- Move parts around their designed axes: wheels, steering, suspension, engine, needles.
- One short sentence on screen at a time. Take numbers from the records.
- Render one still per shot and view them all before rendering frames.
- Generate several music takes, then place sound effects at the times of visible events.

## 5. Check the result

- Watch the whole film, then run `check_one.py` for jumps inside shots.
- Compare every on-screen number with the records.
- Say which movements are effects and which come from the design. Call calculated performance calculated.
