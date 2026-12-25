"""engineering.json を書く。部品名と重さの対応。  python engjson.py"""
import json; from targets import *
P=lambda t:["Engine_block","Clutch_housing","Prop_joint_front","Prop_shaft_front","Prop_center_bearing","Prop_joint_center","Prop_shaft_rear","Prop_joint_rear","Transaxle_gearbox","Transaxle_final_drive","Halfshaft_inner_joint_"+t,"Halfshaft_"+t,"Halfshaft_outer_joint_"+t,"Wheel_hub_R"+t]
m=lambda item,parts,kg,basis:dict(item=item,parts=parts,kg=kg,basis=basis); p=lambda item,pos,kg,basis:dict(item=item,pos=pos,kg=kg,basis=basis)
M=[m("機関の本体","Engine_(block|oil_pan|head|cam_cover|timing_cover|coil_packs|pulleys|belt)",92,"2.4 L 直4、アルミ鋳物、乾式油だめ"),
 m("機関の補機と吸気","Engine_(alternator|starter|scavenge_pump|oil_filter|intake_runners|throttle_bodies|injectors|fuel_rail|airbox|airbox_band|intake_snorkel)",24,"発電機5、始動機4、油ポンプ4、絞り弁と吸気箱7、ほか4"),
 m("油だめと油","Engine_dry_sump_tank|Oil_lines",9,"油7 L と薄板の容器"),m("クラッチと覆い","Clutch_housing",13,"小径の多板とはずみ車を含む"),
 m("推進軸","Prop_.*",13,"60×54 mm の鋼管2本、継手3個、中央軸受け"),m("変速機と差動","Transaxle_(gearbox|shift_tower|final_drive|rear_cover)",68,"5段、摩擦板式の差動制限、油を含む"),
 m("後ろの駆動軸","Halfshaft_.*",12,"中実軸28 mmと等速継手"),m("排気","Exhaust_.*",20,"薄肉の鋼管と消音器"),m("冷却","Radiator_.*|Coolant_hoses|Loom_engine",18,"水6 Lを含む"),m("蓄電池","Battery.*",14,"競技用の小型"),
 m("外板 前","Hood_side|Hood_night_band|Hood_heat_.*|Hood_pins|Fender_front_.*|Body_nose|Cowl|Body_skirt_front|Grille_.*|Fender_vent_.*|Fender_sight_line_.*",38,"樹脂複合材の外板、厚さは強度部を除き約2 mm"),
 m("外板 後ろ","Body_quarter_.*|Body_tail_panel|Body_skirt_rear|Gate_lower|Gate_frame|Gate_glass|Tail_recess_.*|Tail_lower_.*|Tail_vent_louvres|Flare_rear_.*",34,"同上、後ろの扉とガラスを含む"),
 m("屋根・柱・ガラス","Roof_skin|Pillars|Windshield|Quarter_glass_.*|Headliner|Vent_roof_.*|Aero_roof_tail",38,"合わせガラス0.95 m2で12、炭素繊維の屋根8、柱と窓枠11、樹脂窓3、内張りと換気口4"),
 m("ドア左","Door_(skin|trim|handle).*_L.*",17,"外板と骨、内張り、蝶番"),m("ドア窓L","Door_(frame|glass)_L|Mirror_door_L_.*",5,"樹脂窓、窓枠、鏡"),m("ドア右","Door_(skin|trim|handle).*_R.*",17,"外板と骨、内張り、蝶番"),m("ドア窓R","Door_(frame|glass)_R|Mirror_door_R_.*",5,"樹脂窓、窓枠、鏡"),
 m("床・隔壁・側梁","Floor_.*|Center_tunnel|Toe_board_.*|Sill_box_.*",53,"鋼板1.0〜1.2 mm"),m("隔壁","Firewall.*|Rear_step_wall|Brake_reservoir.*",9,"鋼板0.8 mm、約1.2 m2"),
 m("前の骨格","Front_(rail|crossmember|subframe).*|Damper_tower_front_.*|Damper_tower_brace",37,"鋼管と鋼板"),m("機関の守り板","Skid_plate.*",8,"アルミ5.5 mm、約0.55 m2と吊り金具"),m("前の車輪の部屋","Wheel_tub_front_.*",5,"樹脂の薄板"),m("後ろの骨格・荷室床","Rear_(rail|subframe).*|Damper_tower_rear_.*",25,"鋼管と鋼板"),m("荷室の床","Rear_deck",10,"鋼板0.8 mm、約1.6 m2"),m("後ろの車輪の部屋","Wheel_tub_rear_.*",5,"樹脂の薄板"),
 m("ロールケージ","Cage_.*",44,"形から測った管の長さ27 mで41 kg（太い管40×2.5、細い管1.5 mm厚）、板3 kg"),m("座席2","Seat_.*",24,"1脚12 kg"),m("ダッシュ・計器・電装","Dash_.*|Meter_.*|Display_.*|Switch_.*|Vent_(defrost|round)_.*|Codriver_(intercom|map_light).*",17,"配線を含む"),m("制御箱・配電箱","Ecu_box|Fuse_box",7,"座席の後ろの床。蓄電池の隣"),
 m("操作系","Steering_(rim|top_mark|spokes|hub|hub_ring|column|column_shroud|wheel_.*|stalk_dip|intermediate_shaft)|Pedal_.*|Shifter_.*|Handbrake_.*",15,"主な金具"),m("安全装備・足置き","Extinguisher_.*|Harness_.*|Codriver_(footrest|map_board|board_arm|notebook).*",13,"消火器6、ベルト4、ほか"),
 m("スペア・工具・ジャッキ","Spare_.*|Tool_roll.*|Jack",26,"車輪19、工具とジャッキ7"),m("燃料タンク","Fuel_cell.*|Fuel_lines",9,"安全タンクと容器"),m("燃料","Fuel_cell",30,"40 L×0.74 kg/L") ,
 m("灯り籠・灯火","Lamp_(main|basket|brow|corner).*",11,"前の大型灯4つを含む"),m("尾灯","Lamp_tail_.*",2,"4灯"),m("空力","Aero_(front|splitter|side|diffuser|tail).*|Body_skirt_floor|Flare_front_.*",14,"薄い樹脂板と床下の板"),m("操舵ラック","Steering_rack",8,"助力なし、油圧なし")]
M=[x for x in M if x["item"]!="燃料"]+[p("燃料",[-1017,0,542],30,"40 L×0.74 kg/L。位置は Fuel_cell の中央、油面の重心"),p("運転者",[-520,-360,555],80,"装備込み。座面の沈み込みから約245 mm上"),p("コドライバー",[-520,360,535],80,"装備込み。前を見る必要がないので座席を20 mm低くした")]
for w,n in (("FL","前左"),("FR","前右"),("RL","後左"),("RR","後右")):
    f="front" if w[0]=="F" else "rear"; M.append(m(n+"輪",f"(Tyre|Rim|Rim_lip|Center_nut|Wheel_hub)_{w}",19,"16インチ鍛造輪8.5、タイヤ9、ハブ1.5")); M.append(m(n+"の足回り・制動",f"(Lower_arm|Upper_arm|Upright|Damper|Coil_spring|Tie_rod|Toe_link|Brake_disc|Brake_hat|Brake_caliper)_{f}_{w[1]}",28,"腕6、軸受け部7、ばね・ダンパー6、制動9"))
json.dump(dict(driven_wheels=["RL","RR"],power_paths=[P("L"),P("R")],half_shafts=["Halfshaft_L","Halfshaft_R"],prop_shafts=["Prop_shaft_front","Prop_shaft_rear"],max_half_shaft_deg=12,max_prop_shaft_deg=5,mass=M,targets=TARGETS,wheel_motion=MOTION),open("engineering.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
