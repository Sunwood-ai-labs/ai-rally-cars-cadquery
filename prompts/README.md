# Prompts / 渡した仕様書

The specifications given to the three models, in order. They are in Japanese. Local paths were replaced with this repository's paths, and quotes from private conversation were rewritten; the design requirements are unchanged.

3つのAIに渡した仕様書を、渡した順に置いています。手元のパスはこのリポジトリのパスに置き換え、会話の引用は書き直しました。設計の条件は変えていません。

| File | Used for | 用途 |
|---|---|---|
| [01](01_shared-spec-round1.md) | Rules shared by all cars, round 1 | 1巡目の共通仕様 |
| [02](02_kagari86-round1.md) / [03](03_hitokobu41-round1.md) / [04](04_kirisame13-round1.md) | One brief per car, round 1 | 1巡目の車ごとの仕様 |
| [05](05_shared-spec-round2.md) | Start again from the car's purpose; review images in a loop | 走る場所から設計し直し、見た目を確かめて直す |
| [06](06_kagari86-round2.md) / [07](07_hitokobu41-round2.md) / [08](08_kirisame13-round2.md) | One brief per car, round 2 | 2巡目の車ごとの仕様 |
| [09](09_kirisame13-collision-pass.md) | Fix parts that cut into each other | 部品どうしの食い込みを直す |

Inside the files, `docs/00_shared-spec.md` is file 01 and `docs/10_round2-shared.md` is file 05.

文中の `docs/00_shared-spec.md` は01、`docs/10_round2-shared.md` は05のことです。
