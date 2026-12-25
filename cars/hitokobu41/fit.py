"""組み付けの切り欠き。(削られる部品, 相手) の順に、実物なら穴・座ぐり・くぼみ・切り欠き・管端の突き合わせで作る所を削る。
溶接した管の節点とボルト止めは削らず、allow.py に理由つきで残す。名前は正規表現の全体一致で、{0}{1} は左側の括弧に対応する。"""
import re

FIT=[
# ---- 床・隔壁・荷台・腹の板を、通る管に合わせる ----
(r"Chassis_mid_floor", r"Chassis_(mid_rail|front_rail)_[LR]|Chassis_mid_cross\d_[LR]|Chassis_mid_tunnel|Cage_a_pillar_[LR]|Cage_main_hoop"),
(r"Chassis_mid_cross\d_[LR]", r"Chassis_mid_tunnel"),
(r"Chassis_mid_tunnel", r"Chassis_mid_tunnel_hatch|Shifter_linkage"),
(r"Chassis_mid_bay_[LR]", r"Chassis_(mid_sill_[LR]|rear_rail_[LR]|rear_crossmember_mid)"),
(r"Chassis_mid_bulkhead", r"Chassis_(mid_rail|mid_sill|rear_rail)_[LR]"),
(r"Chassis_mid_firewall", r"Chassis_front_rail_[LR]"),
(r"Chassis_mid_bulkhead_hatch", r"Chassis_mid_bulkhead_hatch_bolts"),
(r"Chassis_skid_hanger_[fr]_[LR]", r"Chassis_skid_(front|rear)"),
(r"Battery", r"Battery_terminal"),
(r"Pedal_base_plate", r"Chassis_mid_cross3_L"),
(r"Codriver_footrest_stay", r"Codriver_footrest|Chassis_front_rail_R"),
(r"Rack_front", r"Chassis_front_rail_[LR]|Steering_column|Susp_F[LR]_tie_rod"),
(r"Body_cab_shell", r"Chassis_(mid_sill_[LR]|front_rail_[LR]|front_crossmember_cab|skid_mid)|Trim_ladder_bracket\d_[LR]|Fender_F_rearstay_[LR]"),
(r"Body_nose_tub", r"Chassis_front_(rail|tower|pickup)_[LR]"),
(r"Body_inner_lining", r"Chassis_.*|Cage_.*|Body_windscreen_seal|Door_frame_seal_[LR]|Dash_.*"),
(r"Door_lining_([LR])", r"Cage_.*|Door_frame_seal_{0}|Door_window_seal_{0}|Door_trim_{0}_.*"),
(r"Body_windscreen_seal|Door_window_seal_[LR]|Door_frame_seal_[LR]", r"Cage_.*|Chassis_.*"),
# ---- 客室の計器と操作具（くぼみに入れる） ----
(r"Dash_accent_line", r"Display_map_frame|Vent_(left|right|center)"),
(r"Dash_body", r"Dash_(center_panel|fuse\d|fusebox|glovebox|hood_visor|top_pad|wiper_motor|accent_line)|Display_map_frame|Meter_(rev|temp)_(bezel|face)|Vent_(left|right|center)|Body_inner_lining"),
(r"Dash_center_panel", r"Switch_\d_plate"),
(r"Dash_fusebox", r"Dash_fuse\d"),
(r"Display_map_frame", r"Display_map_screen"),
(r"Display_map_screen", r"Display_map_route"),
(r"Switch_\d_plate", r"Switch_master_cover"),
(r"Steering_column_cover", r"Steering_column"),
(r"Steering_column_bracket", r"Steering_column|Steering_column_cover|Cage_dash_bar"),
(r"Steering_hub", r"Steering_column"),
(r"Steering_spoke_(left|right|lower)", r"Steering_hub|Steering_rim"),
(r"Steering_rim", r"Steering_center_mark"),
(r"Steering_paddle_(up|down)", r"Steering_paddle_{0}_tip"),
(r"Pedal_(clutch|brake|throttle)_arm", r"Pedal_base_plate"),
(r"Pedal_(clutch|brake|throttle)_pad", r"Pedal_{0}_arm|Pedal_master_cylinder\d"),
(r"Handbrake_cylinder", r"Handbrake_base"),
(r"Handbrake_lever", r"Handbrake_cylinder"),
(r"Handbrake_grip", r"Handbrake_lever"),
(r"Shifter_lever", r"Shifter_base|Shifter_knob"),
(r"Shifter_linkage", r"Shifter_base|Gearbox_selector_tower"),
(r"Codriver_intercom_cable", r"Codriver_intercom_box|Cage_harness_bar"),
(r"Codriver_intercom_box", r"Codriver_intercom_knob"),
(r"Codriver_roadbook_board", r"Codriver_roadbook_(paper|roller|stay)"),
(r"Codriver_roadbook_paper", r"Codriver_roadbook_roller"),
(r"Extinguisher_valve", r"Extinguisher_bottle"),
(r"Extinguisher_handle", r"Extinguisher_valve"),
(r"Extinguisher_clamp_\d", r"Extinguisher_bottle"),
(r"Drink_hose", r"Drink_valve"),
(r"Mirror_door_shell_([LR])", r"Mirror_door_(glass|stalk)_{0}"),
(r"Mirror_room_stem", r"Cage_front_crossbar"),
(r"Mirror_room_housing", r"Mirror_room_stem"),
(r"Door_trim_([LR])_panel", r"Door_trim_{0}_(armrest|latch|pocket|pull)"),
(r"Harness_(driver|codriver)_(shoulder|lap|crotch)_(left|right)", r"Harness_{0}_buckle|Cage_harness_bar"),
(r"Harness_(driver|codriver)_lap_(left|right)", r"Harness_{0}_shoulder_{1}"),
(r"Seat_(driver|codriver)_cushion_pad", r"Harness_{0}_crotch_(left|right)"),
# ---- 機関と駆動系（合わせ面、軸の穴、配管の口） ----
(r"Engine_block", r"Engine_head"),
(r"Engine_sump", r"Engine_block"),
(r"Engine_oil_filter", r"Engine_block"),
(r"Engine_cam_cover", r"Engine_head"),
(r"Engine_oil_cap", r"Engine_cam_cover"),
(r"Engine_(exhaust|intake)_runner_\d", r"Engine_head"),
(r"Engine_exhaust_collector", r"Engine_exhaust_runner_\d|Engine_turbo"),
(r"Engine_intake_plenum", r"Engine_intake_runner_\d"),
(r"Engine_exhaust_pipe", r"Engine_turbo"),
(r"Engine_muffler", r"Engine_exhaust_pipe"),
(r"Engine_tailpipe", r"Engine_muffler"),
(r"Engine_duct_boost", r"Engine_turbo|Engine_intake_plenum"),
(r"Engine_air_filter", r"Engine_duct_(intake|snorkel)"),
(r"Engine_alternator", r"Engine_block"),
(r"Engine_belt", r"Engine_(pulley_crank|pulley_water|alternator)"),
(r"Gearbox_case", r"Engine_bellhousing"),
(r"Gearbox_selector_tower", r"Gearbox_case"),
(r"Transfer_case", r"Gearbox_case|Prop_joint_rear_0"),
(r"Prop_joint_(front|rear)_\d", r"Prop_(front_\d|rear)"),
(r"Prop_bearing_center", r"Prop_front_\d"),
(r"Diff_front", r"Diff_front_cover|Halfshaft_F[LR]"),
(r"Diff_rear", r"Diff_rear_cover|Halfshaft_R[LR]|Prop_joint_rear_1"),
(r"Wheel_(FL|FR|RL|RR)_Hub_bell", r"Halfshaft_{0}"),
# ---- 冷却と燃料 ----
(r"Cool_radiator_tanks", r"Cool_pipe_(hot|cold)"),
(r"Cool_radiator_core", r"Cool_radiator_tanks|Cool_pipe_cold"),
(r"Cool_radiator_stay_[LR]", r"Cool_radiator_tanks"),
(r"Cool_pipe_cold", r"Engine_block"),
(r"Tank_fuel_filler", r"Tank_fuel|Tank_fuel_cap"),
(r"Tank_fuel_flange", r"Tank_fuel_cap"),
(r"Tool_box", r"Tool_box_lid"),
# ---- 足回り（軸受の穴、ばねの座、取り付けの溝） ----
(r"Susp_(FL|FR|RL|RR)_lower_arm", r"Susp_{0}_pivot\d|Susp_{0}_damper\d_rod"),
(r"Susp_(FL|FR|RL|RR)_upper_arm", r"Susp_{0}_pivot\d"),
(r"Susp_(FL|FR|RL|RR)_upright", r"Susp_{0}_(lower_arm|upper_arm|tie_rod|toe_link)"),
(r"Susp_(FL|FR|RL|RR)_caliper_bracket", r"Susp_{0}_upright"),
(r"Susp_(FL|FR|RL|RR)_damper(1|2)_body", r"Susp_{0}_damper{1}_rod"),
(r"Susp_(FL|FR|RL|RR)_damper(1|2)_spring", r"Susp_{0}_damper{1}_(body|rod)"),
(r"Susp_(FL|FR|RL|RR)_toe_link", r"Susp_{0}_toe_pivot"),
(r"Chassis_(front|rear)_pickup_[LR]", r"Susp_.*_(pivot\d|lower_arm|upper_arm|toe_pivot|toe_link)"),
(r"Chassis_(front|rear)_tower_[LR]", r"Susp_.*_damper\d_body"),
# ---- 予備タイヤの押さえ、飾り、空力 ----
(r"Spare_(nose|hump)_(Spokes|Center_cap)", r"Trim_spare_{0}_rod"),
(r"Trim_spare_(nose|hump)_knob", r"Trim_spare_{0}_rod"),
(r"Trim_spare_hump_spine", r"Trim_spare_hump_rod"),
(r"Trim_spare_nose_cradle", r"Trim_spare_nose_rod"),
(r"Trim_ladder_bracket\d_[LR]", r"Trim_sand_ladder_[LR]"),
(r"Trim_nose_panel", r"Trim_nose_bar\d"),
(r"Trunk_hump_hatch", r"Aero_deck_louvre\d"),
(r"Aero_roof_scoop", r"Aero_roof_scoop_mouth|Engine_duct_snorkel"),
(r"Aero_side_scoop_([LR])", r"Aero_side_scoop_{0}_(back|vane\d)"),
(r"Aero_side_scoop_[LR]_vane\d", r"Trunk_rear_cowl"),
(r"Aero_tail_grille_frame", r"Aero_tail_grille_slat\d"),
(r"Aero_mudflap_[FR]_[LR]", r"Aero_mudflap_([FR]_stay|stripe)_[LR]"),
(r"Fender_F_(rearstay|stay)_[LR]", r"Fender_F_[LR]|Fender_F_liner_[LR]"),
# ---- 灯火（縁と反射鏡の重なり） ----
(r"Light_headlamp_([LR])_bezel2", r"Light_headlamp_{0}_bezel1"),
(r"Light_headlamp_([LR])_housing", r"Light_headlamp_{0}_bezel\d"),
(r"Light_headlamp_([LR])_reflector(1|2)", r"Light_headlamp_{0}_bulb{1}"),
(r"Light_tail_([LR])_housing", r"Light_tail_{0}_(lens|turn)"),
(r"Light_dust_base", r"Light_dust_lens"),
(r"Light_aux_\d_shell", r"Light_roof_bar"),
(r"Door_window_seal_[LR]", r"Body_windscreen_seal"),
]

# 相手の裏側に切れ端が残る部品は、付け根の側（一番大きい塊）だけを残す
LARGEST=r"Fender_F_(rearstay|stay)_[LR]|Aero_side_scoop_[LR]_vane\d|Door_window_seal_[LR]"

def apply(P,verbose=False):
    by={p["name"]:p for p in P}; used=set(); done=0
    for target,tool in FIT:
        for name,p in by.items():
            m=re.fullmatch(target,name)
            if not m: continue
            rx=re.compile(tool.format(*m.groups()) if m.groups() else tool)
            bb=p["shape"].BoundingBox(); hits=[]
            for n,q in by.items():
                if n==name or not rx.fullmatch(n): continue
                c=q["shape"].BoundingBox()
                if bb.xmax<c.xmin or c.xmax<bb.xmin or bb.ymax<c.ymin or c.ymax<bb.ymin or bb.zmax<c.zmin or c.zmax<bb.zmin: continue
                if p["shape"].intersect(q["shape"]).Volume()>1: hits.append(q["shape"])
            if not hits: continue
            before=p["shape"].Solids(); v0=sum(s.Volume() for s in before)
            solids=p["shape"].cut(*hits).Solids()
            limit=min(300,.02*v0); kept=[s for s in solids if s.Volume()>limit]
            if re.fullmatch(LARGEST,name): kept=[max(solids,key=lambda s:s.Volume())]
            assert kept,name+": 切り欠きで空になった"
            import cadquery as cq
            p["shape"]=kept[0] if len(kept)==1 else cq.Compound.makeCompound(kept); done+=1
            v1=sum(s.Volume() for s in kept)
            if verbose and (len(kept)>len(before) or v1<.6*v0):
                print(f"  fit 注意 {name}: 塊 {len(before)}→{len(kept)} 体積 {v0:.0f}→{v1:.0f}（相手 {len(hits)}）")
    if verbose: print(f"  fit: {done}部品を削った")
    return P
