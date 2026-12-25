# KIRISAME 13 検収の差し戻し（3巡目・食い込みだけを直す）

外観・内装・ケージの見た目は合格。駆動方式の検討も合格。残りは「部品どうしの食い込み」だけ。
検収側で最終保存（038、491部品）の**全部品の総当たり**を調べたところ、既存の clash.json（3種類の組だけ）では見えない食い込みがあった。
一覧: `docs/14_clash_glm.json`（[部品A, 部品B, 重なり mm3, 小さい方の部品に占める割合]、695組が1000 mm3超）。

## 必ず直すもの（実物なら組めない・動かない）
1. **回る軸が動かない部品を貫いている**: Propshaft_front×Tunnel_prop 3041cc、Propshaft_rear×Tunnel_prop 645cc、Propshaft_front×Front_crossmember_rack 377cc、Propshaft_rear×Rear_crossmember 170cc。トンネルが中の詰まった塊になっている（cardrv.py の tp / te）。中空の覆いにし、横桟は軸を避けて切り欠くか上下に通す。軸のまわりは半径で10 mm以上あける。
2. **排気**: Exhaust_pipe×Tunnel_exh 2340cc、Exhaust_catalyst×Tunnel_exh 813cc、Exhaust_pipe×Front/Rear_crossmember 153/148cc、Exhaust_pipe×Driveshaft_RL 34cc（回る軸に当たる）。
3. **足の動く部品**: Lower_arm_F*×Front_crossmember_rack 73cc、Lower_arm_F*×Front_rail 22cc、×Skid_plate_front 16cc、Load_floor×Damper_R* 37cc・Upright_R* 35cc・Spring_R* 26cc、Coolant_overflow×Spring_FR 14cc、Shock_tower_F*×Tie_rod_F* 12cc、Spring_F*×Steering_boot 3cc、Rear_crossmember×Lower_arm_R*/Toe_link_R*、Damper_R*×Cage_rear_bar。支点の結合だけは許す。
4. **ケージと窓・ドア・屋根**: Door_glass_*×Cage_door_x_*（30/15cc）・Cage_main_hoop・Cage_a_pillar、Door_*／Door_frame_*／Door_trim_*×Cage_door（ドアが開けられない）、Roof_panel×Cage_main_hoop/Cage_roof、Windshield_trim×Cage_windshield_bar、Dash_*×Cage_dash_bar（ダッシュを棒の形に切り欠く）。
5. **操作と補機**: Shifter_knob/lever×Codriver_intercom（28/7cc、レバーが動かない）、Engine_alternator×Engine_timing_cover（71%が埋まる）、Charge_pipe_*×Radiator・Radiator_tank、Hose_*×Fan_shroud、Intake_duct×Shock_tower_FL 232cc、Harness_engine×Charge_pipe_hot/Turbo、Dash_stack×Pedal_box 2458cc、Steering_column×Meter_tach、Meter_*×Cage_dash_bar、Spare_well×Rear_diff_extension。
6. **大きな二重の体積**: Body_lower×Floor_pan 16036cc、Cabin_liner×Floor_pan 2146cc、Dash_stack×Dash_main 5039cc、Transfer_housing×（Center_diff / Viscous_coupling / Transfer_output）、Pod_roof×Pod_lamp_house、Body_upper×Bulkhead_upper_liner、Dash_main×Dash_glovebox・Vent_defrost、Battery×Battery_box など。ケースは中空にする、または相手の形で切り欠く。

## 許してよいもの
溶接・ボルト・はめ込み・軸受け・縫い付け（ハーネスと座面など柔らかい物）の接触。**1組ずつ理由と上限 mm3 を書いた一覧**に当てはまるものだけを許す。「重なるのは組み立て上当然」という大きな括りの許可は不可。書き方の見本は `sonnet/clash_all.py` と `sonnet/allow.py`（見本として読むだけ。書き換えない）。

## やり方と合格条件
- `glm/clash_all.py` と `glm/allow.py` を作り、全部品の総当たりを最終保存の流れに入れる。並列は8まで。検収側の `film/chk/sweep.py` の sweep() を使うと約2分40秒で終わる（読むだけ）。
- 合格: 全部品の総当たりで違反0・エラー0。既存の3種類の clash、verify、engineering も合格のまま。ケージ21部材は1つずつの固体で、端がすべてつながったまま。消えた部品がないこと。
- 見た目は変えない。外から見える形が変わる直しは、直す前後を同じ画角で見比べ、review/p08 として REVIEW.md に続きを書く。
- 部品名は変えない（動画の可動部が名前で動く）。Tyre/Rim/Propshaft/Driveshaft/Engine_crank_pulley/Engine_waterpump/Fan/Steering/Meter_*_needle の回転軸の位置もなるべく保つ。
- checkpoint は 039 以降を足す。001〜038 は触らない。worklog.jsonl に problem / fix を時刻つきで書く。時刻は実際に作業した時刻にする（2巡目は後からまとめて書いたため、時刻がそろってしまっていた）。
- 重さ・重心・地上高が変わったら ENGINEERING.md と engineering.json を直す。
- `film/`、`opus/`、`sonnet/`、共用の道具は書き換えない。1コマンドは5分以内、無限の待ちや再試行はしない。
- 終わったら `docs/14_glm_report3.md` に、直した組の前後の数字、許した組の数、残ったもの（あれば正直に）、重さ・前後割合・重心・地上高の最終値を書いて報告する。
