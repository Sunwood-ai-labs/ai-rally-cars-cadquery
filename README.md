<div align="center">

<img src="assets/readme/header.png" alt="Three AI-designed rally cars, red KAGARI 86, yellow HITOKOBU DR41 and purple KIRISAME 13: 1,577 parts in CadQuery" width="100%">

# AI Rally Cars in CadQuery

Three fictional rally cars designed by three AI models, from the first lump to the switches in the cabin. This repository has the CAD code, the design records and the Blender pipeline that turned them into making films.

[![CI status](https://github.com/Sunwood-ai-labs/ai-rally-cars-cadquery/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Sunwood-ai-labs/ai-rally-cars-cadquery/actions/workflows/ci.yml) [![Latest release](https://img.shields.io/github/v/release/Sunwood-ai-labs/ai-rally-cars-cadquery)](https://github.com/Sunwood-ai-labs/ai-rally-cars-cadquery/releases/latest) [![MIT license](https://img.shields.io/github/license/Sunwood-ai-labs/ai-rally-cars-cadquery)](https://github.com/Sunwood-ai-labs/ai-rally-cars-cadquery/blob/main/LICENSE)

[![English README](https://img.shields.io/badge/README-English-c02338)](README.md) [![日本語 README](https://img.shields.io/badge/README-日本語-c02338)](README.ja.md) [![Live 3D demo](https://img.shields.io/badge/Live-3D%20demo-e0a24a)](https://sunwood-ai-labs.github.io/ai-rally-cars-cadquery/?lang=en)

</div>

## 🚗 The three cars

| Car | Designed by | Built for | Layout | Parts | Code |
|---|---|---|---|---:|---|
| **KAGARI 86** | Opus 5.6 | Mountain roads at night | Front engine, rear drive | 480 | [cars/kagari86](cars/kagari86) |
| **HITOKOBU DR41** | Sonnet 5.6 | Days across the desert | Engine behind the seats, four-wheel drive | 606 | [cars/hitokobu41](cars/hitokobu41) |
| **KIRISAME 13** | GLM 5.4 | Forest tracks in the rain | Sideways engine above the front wheels, four-wheel drive | 491 | [cars/kirisame13](cars/kirisame13) |

In the first round, all three models chose the same layout: a lengthwise four-cylinder turbo with four-wheel drive, and no reasons given. In the second round they had to describe the car's problems, set target numbers and compare at least four layouts before touching the shape. The cars then went three different ways.

Read the decisions in each folder: `CONCEPT.md` (problem → shape), `ENGINEERING.md` (layouts compared), `REVIEW.md` (what each visual check found) and `worklog.jsonl` (every save, failure and fix, with times). These records are in Japanese.

## 🎮 Live demo

[Open the 3D demo](https://sunwood-ai-labs.github.io/ai-rally-cars-cadquery/?lang=en). Drag the slider to assemble a car, see its drivetrain, take it apart, sit in the driver's seat, or flip through every saved revision.

<img src="assets/readme/demo-desktop.png" alt="3D demo on a desktop: KAGARI 86 in exploded view with the assembly slider" width="100%">

<img src="assets/readme/demo-mobile.png" alt="3D demo on a phone: the KIRISAME 13 drivetrain shown through the body" width="320">

## 🎬 Making films

Each film is about two minutes, with music and sound. Captions are in Japanese.

| KAGARI 86 | HITOKOBU DR41 | KIRISAME 13 |
|---|---|---|
| [![Watch the KAGARI 86 film](docs/media/kagari86-poster.jpg)](https://sunwood-ai-labs.github.io/ai-rally-cars-cadquery/media/kagari86-making.mp4) | [![Watch the HITOKOBU DR41 film](docs/media/hitokobu41-poster.jpg)](https://sunwood-ai-labs.github.io/ai-rally-cars-cadquery/media/hitokobu41-making.mp4) | [![Watch the KIRISAME 13 film](docs/media/kirisame13-poster.jpg)](https://sunwood-ai-labs.github.io/ai-rally-cars-cadquery/media/kirisame13-making.mp4) |

Nothing in the build-up is staged from imagination: the films re-render the shapes saved during design. Light running along the shafts and spinning pulleys are visual effects.

The KAGARI 86 film and the story behind it were also [posted on X](https://x.com/hAru_mAki_ch/status/2136358123023806469) in Japanese.

**How were these films made?** [Dark Studio X-ray Making Film](https://github.com/Sunwood-ai-labs/dark-studio-xray-making-film) is the agent skill for this style. It covers the look, scene order, camera, sound and checks.

[![Dark Studio X-ray Making Film: an agent skill for films from saved design versions](https://raw.githubusercontent.com/Sunwood-ai-labs/dark-studio-xray-making-film/main/assets/readme/header.png)](https://github.com/Sunwood-ai-labs/dark-studio-xray-making-film)

## 🛠️ Build a car

You need [uv](https://docs.astral.sh/uv/). The code was run on Windows 11 with Python 3.12; the race numbers and preview labels use Windows fonts.

```bash
git clone https://github.com/Sunwood-ai-labs/ai-rally-cars-cadquery
cd ai-rally-cars-cadquery
uv sync
cd cars/kagari86
uv run python car.py
```

This rebuilds every part and writes `model.step`, `model.glb` and preview images. On a 32-thread PC, KAGARI took about 2 minutes and HITOKOBU 4 minutes. KIRISAME took between 6 and 7 minutes because it also checks parts for collisions.

To skip the build, download the finished STEP and GLB files from the [latest release](https://github.com/Sunwood-ai-labs/ai-rally-cars-cadquery/releases/latest).

## 🎞️ Render a film

The films need Blender 4.5, an NVIDIA RTX GPU and ffmpeg. Put the car's `*-checkpoints.zip` from the release at the repository root, unpack it there, then:

```bash
cd film
BLENDER=/path/to/blender PY=../.venv/Scripts/python.exe bash render.sh opus 2
PY=../.venv/Scripts/python.exe bash build.sh opus ../kagari.mp4 your-music.wav
```

`opus`, `sonnet` and `glm` select the KAGARI, HITOKOBU and KIRISAME films. [film/README.md](film/README.md) explains each file and how the music was made.

## 🔁 Use the method

- [prompts/](prompts) has the nine specifications the models received, in order.
- [skills/cad-making-film](skills/cad-making-film/SKILL.md) is an agent skill for designing something in CAD while recording it well enough to film afterwards.

## 📁 Repository layout

```text
cars/      one folder per car: CadQuery code and design records
kit/       shared tools: checkpoints, previews, visual review, number checks
film/      Blender scenes, captions, sound and assembly for the three films
prompts/   the specifications given to the models
skills/    the method as an agent skill
docs/      the 3D demo published on GitHub Pages
scripts/   repository checks
```

## 📐 What was checked

- All three cars were rebuilt from this repository's code in an empty folder. Part names and bounding boxes matched the originals exactly.
- The KAGARI film was assembled again from its rendered frames with this code. The picture matched the published film bit for bit.
- The cars are fictional. Weights and performance are design calculations based on assumptions, not tests of a real vehicle.

## 📄 License

Code, CAD data and documents are [MIT](LICENSE). Bundled fonts and libraries keep their own licenses: see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
