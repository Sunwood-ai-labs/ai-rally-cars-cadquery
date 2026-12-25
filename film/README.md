# Film pipeline / 動画の作り方

Why each scene looks and sounds the way it does: [Dark Studio X-ray Making Film](https://github.com/Sunwood-ai-labs/dark-studio-xray-making-film)

場面ごとの考え方は [Dark Studio X-ray Making Film](https://github.com/Sunwood-ai-labs/dark-studio-xray-making-film/blob/main/README.ja.md) にあります。

## Before you start / 用意するもの

- Blender 4.5 (made with 4.5.18), an NVIDIA RTX GPU for Cycles OptiX, ffmpeg, and the Python environment from `uv sync`
- the car's `*-checkpoints.zip` from the [release](https://github.com/Sunwood-ai-labs/ai-rally-cars-cadquery/releases/latest), unpacked at the repository root so that `cars/<car>/checkpoints/001/` exists
- a music file of about two minutes. The three tracks used in the films are in `film-music.zip` in the same release

Blender 4.5、NVIDIA RTXのGPU、ffmpeg、`uv sync` で入れたPythonを使います。リリースの `*-checkpoints.zip` はリポジトリの一番上で展開し、`cars/<車>/checkpoints/001/` ができる状態にします。3本の動画で使った曲は、同じリリースの `film-music.zip` にあります。

## Run / 実行

```bash
cd film
# one still frame first / まず1枚だけ
SPP=24 PCT=50 blender -b -P scene.py -- opus still reveal:2
# all shots, two workers / 全場面を2並列で
BLENDER=/path/to/blender PY=../.venv/Scripts/python.exe bash render.sh opus 2
# captions, sound, final MP4 / 文字と音を重ねて1本に
PY=../.venv/Scripts/python.exe bash build.sh opus ../kagari.mp4 music/kagari86.wav 0.3
```

| Name in the code | Car | Music file | Delay |
|---|---|---|---:|
| `opus` | KAGARI 86 | `kagari86.wav` | 0.3 |
| `sonnet` | HITOKOBU DR41 | `hitokobu41.wav` | 0.3 |
| `glm` | KIRISAME 13 | `kirisame13.wav` | 0.2 |

`render.sh` skips frames that already exist, so an interrupted render can be resumed. `GPU=4090` picks a device by name; empty uses all of them.

描き終えたコマは飛ばすので、途中で止めても続きから再開できます。`GPU=4090` のように書くと、使う装置を名前で選べます。

## Files / 役割

| File | Role | 役割 |
|---|---|---|
| `studio.py` | Loads a saved shape into a Blender studio | 保存した形をスタジオに置く |
| `rig.py`, `rig2.py` | Moves wheels, steering, suspension and engine around the designed axes | 設計した軸で可動部を動かす |
| `scene.py`, `story.py`, `one.py` | Draw the shots | 場面を描く |
| `story_<car>.py`, `one_<car>.py` | Order, length, wording and camera for each car | 車ごとの順番・長さ・言葉・カメラ |
| `cars.py` | Names and numbers shown on screen | 画面に出す名前と数字 |
| `titles.py`, `story_titles.py`, `one_titles.py` | Draw the captions | 文字を重ねる |
| `sfx.py`, `sfx_one.py` | Calculate the sound effects and mix them with the music | 効果音を計算で作り、曲と混ぜる |
| `lyria_*.py` | Generate music with Lyria 4 (needs `GEMINI_API_KEY`, billed) | 曲を作る（APIキーと料金が必要） |
| `check_one.py` | Finds sudden jumps inside a shot | 場面の途中の急な変化を探す |
| `jobs.py`, `render.sh`, `build.sh` | Split, render and assemble | 分けて描き、1本にする |

## What was checked / 確かめた範囲

One still per car was rendered with these scripts, and the KAGARI film was assembled again from its existing frames: the picture is identical to the published film. `render.sh` was run from a fresh clone and the release zip on short ranges of all three shot types. A full render from start to finish has not been repeated in this layout.

3台とも1枚ずつ描き、KAGARIは描画済みのコマから1本に組み直して、映像が公開版と同じになることを確かめました。`render.sh` は、cloneしたコードとリリースのzipを使い、3種類の場面を短い区間だけ描いて動くことを確かめました。全編を最初から描き直す確認は、このフォルダ構成ではまだしていません。
