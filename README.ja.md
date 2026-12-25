<div align="center">

<img src="assets/readme/header.ja.png" alt="AIが設計したラリーカー3台。赤のKAGARI 86、黄色のHITOKOBU DR41、紫のKIRISAME 13。CadQueryで1,577部品" width="100%">

# AI Rally Cars in CadQuery

3つのAIモデルが設計した、架空のラリーカー3台です。最初の塊から車内のスイッチまで、CADのコード、設計の記録、それをメイキング動画にしたBlenderのコードをまとめて公開しています。

[![CI status](https://github.com/Sunwood-ai-labs/ai-rally-cars-cadquery/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Sunwood-ai-labs/ai-rally-cars-cadquery/actions/workflows/ci.yml) [![Latest release](https://img.shields.io/github/v/release/Sunwood-ai-labs/ai-rally-cars-cadquery)](https://github.com/Sunwood-ai-labs/ai-rally-cars-cadquery/releases/latest) [![MIT license](https://img.shields.io/github/license/Sunwood-ai-labs/ai-rally-cars-cadquery)](https://github.com/Sunwood-ai-labs/ai-rally-cars-cadquery/blob/main/LICENSE)

[![English README](https://img.shields.io/badge/README-English-c02338)](README.md) [![日本語 README](https://img.shields.io/badge/README-日本語-c02338)](README.ja.md) [![3Dデモ](https://img.shields.io/badge/Live-3Dデモ-e0a24a)](https://sunwood-ai-labs.github.io/ai-rally-cars-cadquery/?lang=ja)

</div>

## 🚗 3台の車

| 車 | 設計したAI | 走る場所 | 駆動方式 | 部品数 | コード |
|---|---|---|---|---:|---|
| **KAGARI 86** | Opus 5.6 | 夜の山道 | 前エンジン、後輪駆動 | 480 | [cars/kagari86](cars/kagari86) |
| **HITOKOBU DR41** | Sonnet 5.6 | 何日も走る砂漠 | 座席の後ろにエンジン、四輪駆動 | 606 | [cars/hitokobu41](cars/hitokobu41) |
| **KIRISAME 13** | GLM 5.4 | 雨の林道 | 前輪の真上に横置きエンジン、四輪駆動 | 491 | [cars/kirisame13](cars/kirisame13) |

1巡目は3台とも「縦置き直4ターボ＋四輪駆動」で、理由も書かれていませんでした。2巡目は、走る場所の困りごとを書き、必要な性能を数字にし、4案以上を比べてから形を作る順番に変えました。すると、3台とも違う車になりました。

判断の中身は各フォルダで読めます。`CONCEPT.md`（困りごと→形）、`ENGINEERING.md`（駆動方式の比較）、`REVIEW.md`（画像の確認で見つけたこと）、`worklog.jsonl`（保存・失敗・直しの時刻つき記録）です。

## 🎮 3Dデモ

[ブラウザで3Dデモを開く](https://sunwood-ai-labs.github.io/ai-rally-cars-cadquery/?lang=ja)。つまみを動かして車を組み立てたり、駆動系を透かしたり、分解したり、運転席に座ったりできます。途中の版も全部めくれます。

<img src="assets/readme/demo-desktop.ja.png" alt="パソコンで開いた3Dデモ。KAGARI 86を分解表示にしたところ" width="100%">

<img src="assets/readme/demo-mobile.ja.png" alt="スマホで開いた3Dデモ。KIRISAME 13の駆動系を車体ごしに見たところ" width="320">

## 🎬 メイキング動画

1本約2分、曲と効果音つきです。

| KAGARI 86 | HITOKOBU DR41 | KIRISAME 13 |
|---|---|---|
| [![KAGARI 86の動画を見る](docs/media/kagari86-poster.jpg)](https://sunwood-ai-labs.github.io/ai-rally-cars-cadquery/media/kagari86-making.mp4) | [![HITOKOBU DR41の動画を見る](docs/media/hitokobu41-poster.jpg)](https://sunwood-ai-labs.github.io/ai-rally-cars-cadquery/media/hitokobu41-making.mp4) | [![KIRISAME 13の動画を見る](docs/media/kirisame13-poster.jpg)](https://sunwood-ai-labs.github.io/ai-rally-cars-cadquery/media/kirisame13-making.mp4) |

車ができていく場面は、設計中に保存された形をそのまま描き直したものです。軸を流れる光と滑車の回転は映像の演出です。

KAGARI 86の動画と制作の裏側は、[Xにも投稿しました](https://x.com/hAru_mAki_ch/status/2136358123023806469)。

**この動画の作り方**は、[Dark Studio X-ray Making Film](https://github.com/Sunwood-ai-labs/dark-studio-xray-making-film/blob/main/README.ja.md) というAIエージェント用スキルにしました。見た目の決まり、場面の順番、カメラ、音、確かめ方が入っています。

[![暗闇スタジオ・透視のメイキング動画スキル](https://raw.githubusercontent.com/Sunwood-ai-labs/dark-studio-xray-making-film/main/assets/readme/header.ja.png)](https://github.com/Sunwood-ai-labs/dark-studio-xray-making-film/blob/main/README.ja.md)

## 🛠️ 車を作り直す

[uv](https://docs.astral.sh/uv/) が必要です。Windows 11 と Python 3.12 で動かしました。ゼッケンや確認画像の文字に Windows の書体を使っています。

```bash
git clone https://github.com/Sunwood-ai-labs/ai-rally-cars-cadquery
cd ai-rally-cars-cadquery
uv sync
cd cars/kagari86
uv run python car.py
```

全部品を作り直して、`model.step`、`model.glb`、確認用の画像を書き出します。32スレッドのPCで、KAGARIは約2分、HITOKOBUは約4分でした。KIRISAMEは部品どうしの重なりも調べるので、6〜7分かかりました。

完成品のSTEPとGLBだけ欲しいときは、[最新のリリース](https://github.com/Sunwood-ai-labs/ai-rally-cars-cadquery/releases/latest)から落とせます。

## 🎞️ 動画を作り直す

Blender 4.5、NVIDIA RTXのGPU、ffmpegが必要です。リリースにある車の `*-checkpoints.zip` をリポジトリの一番上で展開してから、次を実行します。

```bash
cd film
BLENDER=/path/to/blender PY=../.venv/Scripts/python.exe bash render.sh opus 2
PY=../.venv/Scripts/python.exe bash build.sh opus ../kagari.mp4 your-music.wav
```

`opus` がKAGARI、`sonnet` がHITOKOBU、`glm` がKIRISAMEの動画です。ファイルごとの役割と曲の作り方は [film/README.md](film/README.md) にあります。

## 🔁 作り方を使う

- [prompts/](prompts)：AIに渡した仕様書9本を、渡した順に置いています。
- [skills/cad-making-film](skills/cad-making-film/SKILL.md)：CADで設計しながら、あとで動画にできる記録を残すためのエージェント用スキルです。

## 📁 フォルダの中身

```text
cars/      車ごとのCadQueryコードと設計の記録
kit/       共通の道具。版の保存、画像の書き出し、見た目と数字の検査
film/      3本の動画のBlender場面、文字、音、組み立て
prompts/   AIに渡した仕様書
skills/    作り方をまとめたエージェント用スキル
docs/      GitHub Pagesで公開している3Dデモ
scripts/   リポジトリの検査
```

## 📐 確かめたこと

- 3台とも、このリポジトリのコードだけを空のフォルダに置いて作り直しました。部品の名前と外形の寸法は、元のデータと完全に同じでした。
- KAGARIの動画は、描画済みのコマからこのコードで組み直しました。映像は公開した動画と1ビットも違いませんでした。
- 車は架空です。重さや性能は仮定を置いた設計計算で、実車での検証はしていません。

## 📄 ライセンス

コード、CADデータ、文書は [MIT](LICENSE) です。同梱の書体とライブラリはそれぞれのライセンスに従います。[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) を見てください。
