# Cars / 3台の車

| Folder | Car | Designed by | Part count |
|---|---|---|---:|
| [kagari86](kagari86) | KAGARI 86 | Opus 5.6 | 480 |
| [hitokobu41](hitokobu41) | HITOKOBU DR41 | Sonnet 5.6 | 606 |
| [kirisame13](kirisame13) | KIRISAME 13 | GLM 5.4 | 491 |

Run `uv run python car.py` inside a car folder to rebuild it. The run writes `model.step`, `model.glb`, `review/` and a new numbered folder in `checkpoints/`, and appends a line to `worklog.jsonl`.

各フォルダで `uv run python car.py` を実行すると、車を作り直します。`model.step`、`model.glb`、`review/` と、番号つきの `checkpoints/` ができ、`worklog.jsonl` に1行足されます。

## Records / 記録

| File | Contents | 中身 |
|---|---|---|
| `CONCEPT.md` | The problems, and the shape that answers each one | 困りごとと、それに答える形 |
| `ENGINEERING.md` | Target numbers, layouts compared, the choice | 必要な性能、駆動方式の比較、決定 |
| `REVIEW.md` | What each visual check found and what changed | 見た目の確認で見つけたことと直し |
| `engineering.json` | Declared design values | 設計で決めた値 |
| `engineering_check.json`, `verify.json`, `clash*.json` | Results measured from the finished shapes | 完成した形から測った結果 |
| `worklog.jsonl` | Every save, failure and fix, with times | 保存・失敗・直しの時刻つき記録 |

The records mention files that are not in Git: first-round code (`v1/`), review images (`review/`), trial scripts (`_try/`) and the models' reports (`docs/*_report*.md`). The saved shapes and the source at each save are in the `*-checkpoints.zip` files of the [release](https://github.com/Sunwood-ai-labs/ai-rally-cars-cadquery/releases/latest).

記録には、Gitに入れていないファイルの名前も出てきます。1巡目のコード（`v1/`）、確認画像（`review/`）、試し書き（`_try/`）、AIの報告書（`docs/*_report*.md`）です。各時点の形とコードは、[リリース](https://github.com/Sunwood-ai-labs/ai-rally-cars-cadquery/releases/latest)の `*-checkpoints.zip` に入っています。
