"""部品を相手の形で切り欠く一覧（3巡目）。(切り欠く側の部品名, 相手の部品名, 理由)。
名前は正規表現の全体一致。{0} は切り欠く側の括弧に対応する（左右・四隅をそろえる）。
切り欠くのは、ケース・覆い・内張り・外板・ダッシュのように「相手が中に入る」「相手が通る」方だけに限る。
動く部品（軸・アーム・タイロッド・ペダル・レバー）とロールケージは切り欠かない。
埋まっていた部品の形で外板やダッシュを挖ると、掘った部分はその部品がふさぐので外からは変わって見えない。
build() の最後（全部分品ができたあと）に apply() で1回だけ適用する"""
import re

BODY_EMBED = r"Door_glass_trim_[LR]|Taillamp_[LR]|Taillamp_trim_[LR]|Brakelight|Vent_cowl|Windshield_sunstrip|Windshield_sunstrip_inner|Pod_roof|Bulkhead_upper_liner|Aperture_seal_[LR]"
FIT = [
    # ---- 駆動系: ケースを中空にする・覆いや支えを通す部分を挖る ----
    ("Transfer_housing", r"Viscous_coupling|Center_diff|Transfer_output|Front_diff_housing|Clutch_housing|Gearbox_housing|Propshaft_front",
     "分配装置のケースの中空（中に入る部品の形で挖る）"),
    ("Gearbox_housing", r"Engine_mount_R", "エンジンの右の支えの板がハウジングの側面に当たる部分"),
    ("Front_rail_R", r"Front_diff_housing", "前デフが右のフレームレールにかかる部分"),
    ("Front_rail_([LR])", r"Lower_arm_F{0}", "ロアアームの支点の通る切り欠き"),
    ("Skid_plate_front", r"Front_diff_housing", "前デフの下端の通る切り欠き"),
    ("Engine_timing_cover", r"Engine_alternator", "オルタネーターの本体がカバーの厚みの中にある（ベルト面の外側には置く場所がない）"),
    ("Engine_block", r"Engine_turbo", "ターボがブロックの後ろ面の切り欠けに入る部分"),
    ("Charge_pipe_hot", r"Engine_turbo", "圧縮機の上面への取り付け口"),
    ("Engine_downpipe", r"Engine_turbo", "ターボへの取り付け口"),
    ("Hose_top", r"Engine_thermostat|Radiator", "水温器の容器とラジエターの後ろ面への差し込み口"),
    ("Hose_bottom", r"Engine_waterpump|Radiator", "水ポンプのプーリの面とラジエターの後ろ面への差し込み口"),
    ("Intake_hose", r"Airbox|Engine_turbo", "エアボックスの前面と圧縮機の後ろ面への差し込み口"),
    ("Intake_duct", r"Airbox", "エアボックスの左側の面への差し込み口"),
    ("Fan_shroud", r"Hose_top|Hose_bottom", "上・下のホースの通る切り欠き"),
    # 機首の中はバンパーが中の詰まった塊としてモデリングされているので、インタークーラーのタンクまでの管の通路を挖る
    ("Bumper_front", r"Splitter_fence_[LR]|Charge_pipe_(hot|cold)", "スプリッターの仕切りの後端と、インタークーラーのタンクへ渡すチャージパイプの通路"),
    ("Intake_frame", r"Charge_pipe_(hot|cold)", "チャージパイプの通路"),
    ("Grille_frame", r"Charge_pipe_(hot|cold)|Body_lower", "チャージパイプの通路と、外板に隠れる部分"),
    ("Radiator_tank_L", r"Charge_pipe_hot", "チャージパイプがタンクの前外側の角をかすめる部分"),
    ("Radiator_tank_R", r"Charge_pipe_cold", "チャージパイプがタンクの前外側の角をかすめる部分"),
    ("Battery_box", r"Battery", "バッテリーの入る窪み"),
    ("Spare_well", r"Rear_diff_extension", "貫通軸の筒がスペアのくぼみの壁を通る穴"),
    ("Load_floor", r"Damper_R[LR]|Upright_R[LR]|Spring_R[LR]|Rear_diff|Shock_tower_R[LR]", "後輪の足回りが下から床を突き上げる部分と、後ろの塔の脚が載る部分の切り欠き"),
    ("Upright_(F[LR]|R[LR])", r"Driveshaft_{0}", "アップライトのハブを貫く駆動軸の穴"),
    ("Brake_disc_(F[LR]|R[LR])", r"Driveshaft_{0}", "ブレーキディスクのハブを貫く駆動軸の穴"),
    # ---- 外板・内張り: 埋まっていた部品の形で挖る（掘った部分はその部品がふさぐ） ----
    ("Body_upper", BODY_EMBED + r"|Harness_engine|Cage_rear_brace_[LR]|Charge_pipe_(hot|cold)|Wing_rear",
     "外板に埋まっていた部品の形で外板を挖る。後ろの斜めブレースは仕切り壁（X -420〜-390）を、リアウイングの脚はルーフを貫くのでその穴を開ける"),
    ("Body_lower", r"Aperture_seal_[LR]|Charge_pipe_(hot|cold)", "ドア開口のふちの黒いゴムが外板に2.5 mm重なる分の溝と、機首の中のチャージパイプの通路"),
    ("Arch_trim_([FR][LR])", r"Fender_[LR]|Body_lower|Body_upper", "アーチのふちの黒い縁の、外板とフェンダーの中に入る部分（見えている14 mmの盛りは残る）"),
    ("Bpillar_trim_([LR])", r"Body_upper|Roof_panel|Door_{0}|Aperture_seal_{0}", "Bピラーの黒い帯の、外板とルーフパネルとドアとゴムに隠れる部分"),
    ("Door_glass_trim_([LR])", r"Body_upper|Snorkel_head|Bpillar_trim_{0}", "窓のわくの黒い縁の、AピラーとルーフレールとスノーケルのヘッドとBピラーの帯に隠れる部分"),
    ("Livery_sill_([LR])", r"Arch_trim_[FR]{0}", "ロッカーのライバリーの帯の、アーチのふちの黒い縁の下に入る端"),
    ("Door_([LR])", r"Roof_panel|Body_upper|Body_lower", "ドアの外板の、ルーフパネルとピラーに隠れる縁"),
    ("Door_glass_([LR])", r"Body_upper|Snorkel_head", "ドアのガラスの、ピラーとルーフレールとスノーケルのヘッドに隠れる縁"),
    ("Door_frame_([LR])", r"Roof_panel|Body_upper|Snorkel_head", "ドアの窓のわくの、ルーフパネルとピラーに隠れる上端"),
    ("Door_frame_trim_([LR])", r"Roof_panel|Body_upper", "窓のわくの内張りの、ルーフパネルと外板に隠れる上端"),
    ("Door_belt_trim_([LR])", r"Body_upper", "ウエストラインの内張りの、外板に隠れる部分"),
    ("Aperture_seal_([LR])", r"Roof_panel|Livery_sill_{0}|Door_trim_{0}", "ドア開口のふちのゴムの、ルーフパネルとロッカーのライバリーとドアの内張りに隠れる部分"),
    ("Quarter_glass_([LR])", r"Quarter_glass_trim_{0}", "クォーターガラスの、縁に隠れる部分"),
    ("Roof_panel", r"Wing_rear|Pod_roof|Pod_lamp_house", "ルーフパネルを貫くリアウイングの脚と、ルーフ前縁のライトバーの下端"),
    ("Pod_roof", r"Pod_lamp_house|Pod_lamp\d", "ライトバーの中のライトハウスとライトの形で挖る"),
    ("Pod_lamp_house", r"Pod_lamp\d", "ライトハウスの、4つのライトが入る部分"),
    ("Bumper_rear", r"Diffuser", "ディフューザーの後端の立上がりがバンパーに入る部分"),
    ("Tailgate", r"Reverse_lamp_[LR]|Tailgate_handle|Plate_light_[LR]", "テールゲートに埋まるランプとハンドルの形で挖る"),
    ("Headlight_([LR])", r"Headlight_lens_{0}\d", "ヘッドランプの本体にレンズの取り付け口を挖る"),
    ("Fender_([LR])", r"Fender_latch_{0}\d", "フェンダーの蝶ナットが付く部分"),
    ("Hood", r"Snorkel|Hood_pin_[LR]", "ボンネットの後端をスノーケルが通る穴と、ボンネットのピンの穴"),
    ("Fender_louver_slat_([LR])1", r"Fender_louver_slat_{0}2", "ルーバーの羽根どうしの重なり（隣の羽根に隠れる端）"),
    ("Fender_louver_slat_([LR])2", r"Fender_louver_slat_{0}3", "ルーバーの羽根どうしの重なり（隣の羽根に隠れる端）"),
    ("Rear_liner", r"Tailgate_trim|Taillamp_trim_[LR]|Cage_rear_brace_[LR]|Bulkhead_rear_upper_liner|Bulkhead_rear_liner|Arch_trim_R[LR]",
     "荷室の側面の内張りの、テールゲートの内張り・テールランプ・仕切り壁の内張り・アーチの縁に隠れる部分と、ケージの斜めブレースが通る穴"),
    ("Door_trim_([LR])", r"Body_upper|Body_lower|Firewall_liner|Bulkhead_liner|Bulkhead_rear_liner|Bulkhead_upper_liner|Rear_liner|Door_trim_armrest_{0}|Door_trim_pull_{0}",
     "ドアの内張りの、外板と防火壁・仕切り壁の内張りに隠れる前後の端と、肘掛け・引き手の根元が通る穴"),
    ("Door_trim_armrest_([LR])", r"Door_{0}|Door_number_{0}|Door_trim_pull_{0}", "肘掛けの根元の、ドアの外板とゼッケンの札の中に入る部分（内張りには穴を開けて通す）と、引き手の脚が通る穴"),
    ("Door_trim_pull_([LR])", r"Door_{0}|Door_number_{0}", "引き手の脚の、ドアの外板とゼッケンの札の中に入る部分（内張りには穴を開けて通す）"),
    ("Bulkhead_upper_liner", r"Roof_panel|Cage_rear_brace_[LR]", "仕切り壁の上部の内張りの、ルーフパネルに隠れる上端と、ケージの斜めブレースが通る穴"),
    ("Bulkhead_rear_upper_liner", r"Bulkhead_rear_liner|Cage_rear_brace_[LR]", "仕切り壁の荷室側の内張りどうしの重なり（上部を下部に合わせて切り揃える）と、ケージの斜めブレースが通る穴"),
    ("Rear_headliner", r"Bulkhead_rear_upper_liner|Rear_liner", "荷室の天井の内張りの、仕切り壁と側面の内張りに隠れる端"),
    ("Vent_cowl", r"Snorkel", "カウルの通風パネルをスノーケルが通る穴"),
    ("Snorkel", r"Snorkel_head", "スノーケルの管の、ヘッドに入る上端"),
    ("Body_upper", r"expr:rod((776,588,884),(708,668,951),40)", "スノーケルの下端がカウルを通る穴（管そのものや切り取った共通部分で引くと演算が壊れるので、下端の軸に沿った半径40の円柱で穴を開ける）"),
    ("Snorkel_head", r"Snorkel_grille", "ヘッドの前面のグリルの取り付け口"),
    ("Snorkel_bracket_\\d", r"Snorkel|Body_upper", "スノーケルの支えの、管が通る部分と外板に隠れる部分"),
    ("Electronics_tray", r"Body_upper|Fusebox", "機器の棚の、防火壁に入る部分とヒューズボックスが載る部分"),
    ("Display_route", "Display_route_screen", "ルート表示画面の、表示器の前面に埋まる1 mm"),
    ("Mirror_door_([LR])", r"Mirror_door_glass_{0}", "ドアミラーの台にガラスの取り付け口を挖る"),
    ("Mirror_room", "Mirror_room_glass", "ルームミラーの本体にガラスの取り付け口を挖る"),
    # ---- 内装: ダッシュを相手の形で切り欠く ----
    ("Dash_main", r"Dash_stack|Pedal_box|Meter_(tach|speed|oiltemp|boost)$|Cage_dash_bar|Firewall_liner|Dash_glovebox|Vent_defrost_[LR]|Dash_seal|Dash_brow"
                  r"|Dash_switchpanel|Steering_column|Display_route|Codriver_note_tray|Dial_.*", "ダッシュ本体を、スタック・ペダルボックス・メーター・ケージの棒・内張りの形で切り欠く"),
    ("Dash_stack", r"Pedal_box|Cage_dash_bar|Firewall_liner|Dash_seal|Codriver_intercom|Dial_.*", "センタースタックをペダルボックスとケージの棒の形で切り欠く"),
    ("Meter_(tach|speed|oiltemp|boost)$", r"Cage_dash_bar", "メーター4個の後ろをケージのダッシュバーの形で切り欠く"),
    ("Vent_side_[LR]", r"Cage_dash_bar", "ダッシュの端の通風口をケージのダッシュバーの形で切り欠く"),
    ("Pedal_box", r"Meter_oiltemp|Steering_joint|Pedal_.*", "ペダルボックスの、メーターの後ろとステアリングの継手が入る部分と、ペダルの腕の軸を受ける穴"),
    ("Dash_brow", r"Meter_(tach|speed|oiltemp|boost)$", "ひさしをメーターの形で切り欠く"),
    ("Dash_switchpanel", r"Switch_.*|Dial_.*", "スイッチとダイヤルの軸を受ける穴"),
    ("Codriver_note_tray", "Codriver_notes", "ノートを載せる台の、ノートが載る部分"),
    ("Codriver_notes", "Codriver_penlight", "ノートの、ペンライトのクリップが当たる部分"),
    ("Firewall_liner", r"Pedal_box|Dash_seal|Codriver_footrest", "防火壁の内張りの、ペダルボックスとダッシュのすき間を塞ぐ板と足置きの棒が当たる部分（ドアの内張りとは、ドアの内張りの方を切り欠く）"),
]
def _overlap(a, b):
    return a.xmin < b.xmax and a.xmax > b.xmin and a.ymin < b.ymax and a.ymax > b.ymin and a.zmin < b.zmax and a.zmax > b.zmin


FAILED = []                                                   # 切り欠きに失敗した (切り欠く側, 相手)。総当たりに残るので分かる
DROPPED = []                                                  # 切り欠いたときに切り離された、相手の中に完全に隠れる断片 (部品, 体積)


def val(q):
    import cadquery as cq
    return q.val() if isinstance(q, cq.Workplane) else q


def _offcuts(a, r, q, name):
    """1つの固体 a を引いて r が複数の固体に分かれたとき、最大の固体と、相手 q の外に出ている断片を残し、
    相手 q の中に完全に入っている断片（見えない切りくず）を取り除く。返す値は (残す固体のリスト, 取り除いた体積)"""
    so = sorted(r.Solids(), key=lambda s: -s.Volume())
    if len(a.Solids()) != 1 or len(so) < 2: return so, 0.
    keep = [so[0]]; lost = 0.                                   # 最大の固体は必ず残す
    for s in so[1:]:
        v = s.Volume()
        if v < 0.01 * so[0].Volume():                           # 最大の固体の1%未満の薄い断片は、どこにあっても切りくずとして取り除く
            lost += v; DROPPED.append((name, round(v))); continue
        try:
            inside = s.cut(q).Volume() < 1. and s.Volume() > 1.
        except Exception:
            inside = False
        if inside: lost += v; DROPPED.append((name, round(v)))
        else: keep.append(s)
    return keep, lost


def _exact(a, r, q, cv):
    """引いた結果 r が正しいかどうかを、体積の差ではなく「どこに入っているか」で調べる。
    a − r（取り除いた部分）の体積が共通部分 cv に等しく、なおかつ取り除いた部分が相手 q の外に出ていないこと。
    （大きい薄板の体積は計算の誤差が大きいので、a と r の体積の差では判定できない。cut が共通部分より多く引くことがあった。スノーケルで発見）"""
    removed = a.cut(r); rv = removed.Volume()
    if abs(rv - cv) <= 0.05 * cv + 20.: return True
    return removed.cut(q).Volume() <= 0.02 * cv + 10.


def _one(a, q, name=""):
    """a から相手の固体 q を引く。返す値は (結果, 成功か)。
    まず共通部分を測る（重なっていなければ引かない）。引いた結果は _exact を通ったときだけ採用する。
    通らなかったら (引く前のまま, 失敗) を返す（総当たりに重なりが残るので分かる）。
    引いて複数の固体に分かれたときは、相手の中に完全に隠れる断片は取り除く"""
    from carutil import bop
    try:
        cv = a.intersect(q).Volume()
        if cv < 1.: return a, True
        r = bop(a, "cut", q)
        if not (r.isValid() and r.Volume() > 1. and _exact(a, r, q, cv)): return a, False
        keep, lost = _offcuts(a, r, q, name)
        if len(keep) != len(r.Solids()):
            r = keep[0] if len(keep) == 1 else cq_compound(keep)
            if not r.isValid() or r.Volume() < 1.: return a, False
        return r, True
    except Exception:
        return a, False


def cq_compound(L):
    import cadquery as cq
    return cq.Compound.makeCompound(L)


def plan(P):
    """切り欠きの計画。返す値は (仕事 [(切り欠く側の番号, 固体の番号か None, 相手の番号たち)], 名前, 形)。
    名前・形は部品に続いて「補助の形」が並ぶ（切り欠きにだけ使う型。部品にはならない）。
    外接箱が重ならない相手は入れない。同じ部品を切り欠く規則が複数あっても、仕事は部品（固体）1つに1件にまとめる。
    複数の固体からできる部品は固体ごとに分ける（仕事を均すため）"""
    import carutil as U, cadquery as cq
    shapes = [val(p["shape"]) for p in P]; names = [p["name"] for p in P]; bb = [s.BoundingBox() for s in shapes]; agg = {}
    for host, cut, why in FIT:
        for k, p in enumerate(P):
            m = re.fullmatch(host, p["name"])
            if not m: continue
            spec = cut.format(*m.groups()) if m.groups() else cut
            if spec.startswith("expr:"):                       # expr:式 … carutil の関数で作る型（部品どうしの切り欠きでは演算が不安定な所に使う）
                sh = eval(spec[5:], {n: getattr(U, n) for n in dir(U) if not n.startswith("_")})
                shapes.append(sh.val() if isinstance(sh, cq.Workplane) else sh); names.append("(補助の型) " + spec[5:]); bb.append(shapes[-1].BoundingBox()); ids = [len(shapes) - 1]
            else:
                ids = [i for i in range(len(P)) if i != k and re.fullmatch(spec, P[i]["name"])]
            ids = [i for i in ids if any(_overlap(t.BoundingBox(), bb[k]) for t in shapes[i].Solids())]
            if ids: agg.setdefault(k, []); agg[k] += [i for i in ids if i not in agg[k]]
    out = []
    for k, js in sorted(agg.items()):
        so = shapes[k].Solids()
        if len(so) == 1: out.append((k, None, js))
        else:
            for si, q in enumerate(so):
                c = q.BoundingBox(); j2 = [i for i in js if any(_overlap(t.BoundingBox(), c) for t in shapes[i].Solids())]
                if j2: out.append((k, si, j2))
    return out, names, shapes


def notch_task(t):
    """切り欠き1件（プロセスに分けるときに呼ぶ）。部品は BREP ファイルで渡し、結果もファイルに書く。
    返す値は (部品の番号, 固体の番号か None, 減った体積, 引けなかった相手の番号, 取り除いた切りくず [(部品名, 体積)])"""
    import cadquery as cq, pathlib, json
    k, si, js = t; d = pathlib.Path(_DIR); rd = lambda i: cq.Shape.importBrep(str(d / f"{i}.brep"))
    global DROPPED; DROPPED = []
    nm = json.load(open(d / "names.json", encoding="utf-8"))[k]
    a = rd(k).Solids()[si] if si is not None else rd(k); v0 = a.Volume(); failed = []
    for i in js:
        for q in rd(i).Solids():
            r, ok = _one(a, q, nm)
            if ok: a = r
            else: failed.append(i)
    a.exportBrep(str(d / (f"n{k}.brep" if si is None else f"n{k}_{si}.brep")))
    return k, si, v0 - a.Volume(), failed, DROPPED


_DIR = None


def _set_dir(d):
    global _DIR; _DIR = d


def verify_files(P, brep_dir):
    """フォルダに保存した BREP が、いまの部品リストの形と同じか（体積で比べる）。違ったら例外"""
    import cadquery as cq, pathlib
    d = pathlib.Path(brep_dir); bad = []
    for i, p in enumerate(P):
        f = d / f"{i}.brep"
        if not f.is_file(): bad.append((p["name"], "ファイルが無い")); continue
        a, b = val(p["shape"]).Volume(), cq.Shape.importBrep(str(f)).Volume()
        if abs(a - b) > 1e-3 * max(1., a) + 1.: bad.append((p["name"], round(a), round(b)))
    assert not bad, ("保存した BREP が部品と違う", bad[:5])


def apply(P, verbose=False, workers=1, brep_dir=None):
    """部品リスト P の切り欠きを適用する。返す値は (切り欠いた部品, 相手, 減った体積 mm3) のリスト。部品名は変えない。
    workers>1 のときは、部品をいったん BREP ファイルに保存して（brep_dir。なければ一時フォルダ）、切り欠きをプロセスに分けて同時に行う。
    保存した BREP はこのあとの総当たり（clash_all.sweep）でもそのまま使う"""
    import cadquery as cq
    T, names, shapes = plan(P); done = []; tools = {}
    for k, _, js in T: tools.setdefault(k, []); tools[k] += [i for i in js if i not in tools[k]]
    if workers > 1 and len(T) > 1:
        import multiprocessing as mp, tempfile, pathlib, json
        d = pathlib.Path(brep_dir or tempfile.mkdtemp(prefix="notch_")); d.mkdir(parents=True, exist_ok=True)
        json.dump(names, open(d / "names.json", "w", encoding="utf-8"), ensure_ascii=False)
        for i, sh in enumerate(shapes): sh.exportBrep(str(d / f"{i}.brep"))
        with mp.Pool(max(1, min(8, workers)), _set_dir, (str(d),)) as pool:
            res = pool.map(notch_task, T, chunksize=1)
        by = {}
        for k, si, dv, failed, dropped in res:
            by.setdefault(k, []).append((si, dv, failed)); DROPPED.extend(dropped)
        for k, L in sorted(by.items()):
            if all(dv <= 1. and not f for _, dv, f in L): continue
            if L[0][0] is None:
                new = cq.Shape.importBrep(str(d / f"n{k}.brep"))
            else:                                                   # 複数の固体: 切り欠いた固体だけ差し替えて、元の順に並べ直す
                so = [q for q in cq.Shape.importBrep(str(d / f"{k}.brep")).Solids()]
                for si, _, _ in L:
                    if (d / f"n{k}_{si}.brep").is_file(): so[si] = cq.Shape.importBrep(str(d / f"n{k}_{si}.brep"))
                new = cq.Compound.makeCompound(so)
            dv = sum(x[1] for x in L)
            assert dv <= 1. or (new.Volume() > 1. and len(new.Solids()) >= 1), (P[k]["name"], "切り欠いたら部品が消えた")
            P[k]["shape"] = cq.Workplane(obj=new) if isinstance(P[k]["shape"], cq.Workplane) else new
            new.exportBrep(str(d / f"{k}.brep"))                       # フォルダの BREP を切り欠いた後の形に置き換える（あとの総当たりはこれを測る）
            if dv > 1.: done.append((P[k]["name"], [names[i] for i in tools[k]], round(dv)))
            FAILED.extend((P[k]["name"], names[i]) for _, _, f in L for i in f)
    else:
        for k, si, js in T:
            p = P[k]
            if si is None: a = val(p["shape"])
            else:
                so = list(val(p["shape"]).Solids()); a = so[si]
            v0 = a.Volume()
            for i in js:
                for q in shapes[i].Solids():
                    r, ok = _one(a, q, p["name"])
                    if ok: a = r
                    else: FAILED.append((p["name"], names[i]))
            v1 = a.Volume(); assert v1 > 1., (p["name"], "切り欠いたら部品が消えた")
            if v0 - v1 > 1.:
                new = a if si is None else cq.Compound.makeCompound([a if t == si else q for t, q in enumerate(val(p["shape"]).Solids())])
                p["shape"] = cq.Workplane(obj=new) if isinstance(p["shape"], cq.Workplane) else new
                done.append((p["name"], [names[i] for i in js], round(v0 - v1)))
    if brep_dir is None and T and workers > 1:
        import shutil; shutil.rmtree(d, ignore_errors=True)             # 一時フォルダは片付ける（brep_dir を渡されたときは総当たりで使うので残す）
    if verbose:
        for n, c, v in done: print(f"fit {n} - {','.join(c)} : {v}", flush=True)
    return done
