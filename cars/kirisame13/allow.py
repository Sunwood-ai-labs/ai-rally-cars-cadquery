"""総当たりで残してよい接触の一覧（3巡目）。(部品A, 部品B, 接合の種類, 理由[, 固定の上限 mm3])。
名前は正規表現の全体一致。{0} は A の括弧に対応する。一覧にない組はすべて違反。
許してよいのは溶接・ボルト・はめ込み・軸受け・縫い付け（柔らかい物）の接触だけで、1組ずつ理由と上限を書く。

体積の上限は測った値に合わせない。両方とも管でできた部品は、管の半径 a≤b と中心線の交わる角度 θ から計算する（joint_cap）。
  両方とも通り抜ける（X 字）: V = (4/sinθ)∫[-a,a] √((a²−y²)(b²−y²)) dy      … a=b なら 16a³/(3 sinθ)
  片方が相手の軸で止まる（T 字・角）: その半分
  角度が10度より小さい（突き合わせ）: πa²(a+b)
  端どうしが集まる角（端の距離が太い方の半径未満）: 切り口が斜めに出るので、交差の半分まで
  折れ点の継ぎ目が相手に届くときは、外側のくさび (2/3)r³φ を足す（φ は折れ角）
部品に管が何本もあるときは、近い組の和。管でない部品（板・箱）との接触は式が無いので、理由と固定の上限を書く。
式の値と比べるときは、体積の数値誤差 0.5 % だけを見込む。ロールケージの管は中空（肉厚1.5 mm）なので、実際の重なりは式より小さい。"""
import re, math
W = "溶接"; B = "ボルト止め"; F = "はめ込み"; A_ = "軸受け"; S = "縫い付け"
NUM = 0.005      # 体積の数値誤差の分だけ
ALLOW = [
    # 固定の上限は、設計した寸度（半径・長さ・幅・厚さ）から「その接合で重なり得る最大の体積」を見積もって決めてある（測った値には合わせない）。
    # ---- ロールケージ: 管は節点とX筋交いの交点で溶接してつなぐ（上限は carint.cage_members の管から式で出す） ----
    (r"Cage_.*", r"Cage_.*", W, "ロールケージの管どうしは節点とX筋交いの交点で溶接してつなぐ"),
    (r"Cage_harness_bar", r"Harness[LR]_anchor_(in|out)", B, "ハーネスの留め具をハーネスバーにボルトで留める（留め具の幅 40 × 厚さ 10 × 管に入る 5 mm）", 2000.),
    # ---- 足回り: 支点・ボールジョイント・ばねの座（支点の結合だけ） ----
    (r"Lower_arm_F[LR]", r"Front_crossmember_rack", F, "ロアアームの支点のブッシュ（支点の軸の結合だけ）: ブッシュ半径16 × クロスメンバーの厚さ62 mm", 50000.),
    (r"(Lower_arm|Toe_link)_R[LR]", r"Rear_crossmember", F, "後ろのロアアーム・トーリンクの支点のブッシュ（支点の軸の結合だけ）: ブッシュ半径16 × クロスメンバーに入る 10 mm", 8000.),
    (r"(Lower_arm|Upper_arm|Tie_rod|Toe_link)_(F[LR]|R[LR])", r"Upright_{1}", F, "ボールジョイント: アームの端の球がアップライトの受け座に入る（支点の結合だけ）: 半径18 × アップライトの半分14 + 半径18 = 32 mm", 33000.),
    (r"Damper_(F[LR]|R[LR])", r"Shock_tower_{0}", B, "ダンパーの上端を塔の天板に通してナットで留める: 半径30 × 天板の厚さ42 mm", 119000.),
    (r"Damper_(F[LR]|R[LR])", r"Spring_seats_{0}", F, "ばねの座をダンパーの軸に圧入する: 半径22 × 40 mm", 61000.),
    (r"Damper_(F[LR]|R[LR])", r"Lower_arm_{0}", B, "ダンパーの下端をロアアームのばね座にボルトで留める: 半径28 × ばね座の厚さ14 mm", 34000.),
    (r"Steering_rack", r"Tie_rod_F[LR]", F, "タイロッドの内端のジョイントをラックの端にはめ込む: ジョイント半径16 × ラックの半径28 + ジョイント半径16 = 44 mm の半分より広い 34 mm", 28000.),
    (r"Steering_rack", r"Steering_pinion_shaft", F, "ピニオン軸をラックのハウジングに差し込む: 半径13 × ハウジングの中 25 mm", 13300.),
    # ---- 車輪・推進軸・駆動軸 ----
    (r"Tyre_(F[LR]|R[LR])", r"Rim_barrel_{0}", F, "タイヤのビードをリムのバレルの外周にはめ込む: ビードの平均半径290 × 幅22 mm × 食い込み3 mm の環", 120000.),
    (r"Spare_tyre", r"Spare_rim", F, "スペアタイヤのビードをリムの外周にはめ込む: 四隅と同じ環（平均半径290 × 幅22 × 食い込み3）", 120000.),
    (r"Rim_barrel_(F[LR]|R[LR])", r"Rim_spokes_{0}", W, "6本のスポークをバレルに溶接する: 先端の幅20 × 厚さ32 mm × バレルの壁に入る 10 mm × 6本", 38000.),
    (r"Propshaft_front", r"Transfer_output", F, "推進軸の前端（継手の筒）に分配装置の出力軸を差し込む: 軸の差し込み 半径28 × 35 mm と、歯車室の縁（半径36〜44）の 10 mm", 106000.),
    (r"Propshaft_rear", r"Rear_diff", F, "推進軸の後端のフランジをデフの入力軸のフランジに突き合わせてボルトで留める（当たり面の 4 mm）", 6000.),
    (r"Rear_diff", r"Driveshaft_RR", A_, "駆動軸の内端をデフの側面のハブ（幅12 mm）に差し込む: ジョイント半径38 × 15 mm", 68000.),
    (r"Front_diff_housing", r"Driveshaft_F[LR]", A_, "駆動軸の内端を前デフの側面に差し込む: 軸半径19 × 5 mm", 5500.),
    # ---- 機関: ベルト・ターボ・配管の差し込み口 ----
    (r"Engine_belt", r"Engine_(crank_pulley|alternator|ps_pump|waterpump)", F, "Vベルトは4つのプーリの外周に巻き付く: 最大のクランクプーリ（半径78）の半周 245 mm × 厚さ5 × 幅16 mm", 20000.),
    (r"Engine_turbo", r"Engine_exhaust_manifold|Engine_downpipe", B, "ターボをマニホールドのフランジにボルトで留め、ダウンパイプをボルトで継ぐ: ログの管（半径22）がタービンハウジングに入る 40 mm", 61000.),
    (r"Engine_exhaust_manifold", r"Engine_head", B, "マニホールドをヘッドの後ろ面のポートにボルトで留める: 4本のランナー（半径16）がヘッドに入る 3 mm", 9500.),
    (r"Charge_pipe_hot", r"Intercooler_tank_L", F, "パイプの端（半径32）をインタークーラーのタンクの口に10 mmまで差し込む", 32000.),
    (r"Charge_pipe_cold", r"Intercooler_tank_R|Engine_throttle", F, "パイプの端（半径32）をタンクとスロットルの口に10 mmまで差し込む", 32000.),
    (r"Engine_mount_[LR]", r"Engine_block|Front_rail_[LR]", B, "エンジンの支えの板をブロックの側面とフレームレールにボルトで留める: 足板 幅50 × 奥行34 × レールに入る 4 mm", 6800.),
    # ---- 操作系: ハブ・スポーク・継手・握り（差し込み・軸受け） ----
    (r"Steering_column", r"Steering_hub", F, "コラムの前端（半径21）をハブに20 mm差し込む", 28000.),
    (r"Steering_column", r"Steering_joint", A_, "コラムの端（半径21）が継手（球 半径30）の中で折れる: 球を貫く円柱の体積", 22000.),
    (r"Steering_joint", r"Steering_pinion_shaft", A_, "継手の中でピニオン軸の端（半径13）が回る: 15 mm", 8000.),
    (r"Steering_hub", r"Steering_spoke_[LRB]", F, "3本のスポーク（22 × 22）をハブ（長さ50）に差し込む", 24000.),
    (r"Steering_spoke_[LRB]", r"Steering_spoke_[LRB]", W, "3本のスポークはハブの中心で互いに溶接される（22 × 22 × 8 mm）", 3900.),
    (r"Steering_rim", r"Steering_marker|Steering_spoke_[LRB]", F, "スポークと頂点の印をリム（管 半径16）に差し込む: 18 × 22 × 20 mm", 9700.),
    (r"Handbrake_grip", r"Handbrake_lever", F, "握りをレバー（半径10）に80 mm差し込む", 25000.),
    (r"Handbrake_base", r"Handbrake_lever", A_, "台がレバー（半径10）の軸を16 mm受ける", 5000.),
    (r"Shifter_knob", r"Shifter_lever", F, "ノブ（球 半径27）をレバー（半径11）に20 mm差し込む", 7600.),
    (r"Shifter_base", r"Shifter_lever", A_, "台がレバー（半径11）の根元を8 mm受ける", 2700.),
    (r"Shift_linkage", r"Shifter_base", A_, "台がリンケージの2本の軸（半径6）を18mmずつ受ける", 4000.),
    (r"(Brake|Clutch)_pushrod", r"Pedal_.*|(Brake|Clutch)_master", A_, "ロッドの両端（半径7）をペダルとマスターシリンダのピンで10mmずつ受ける", 1500.),
    # ---- シートとハーネス（縫い付け。柔らかい物） ----
    (r"Harness[LR]_.*", r"Seat[LR]_.*", S, "ハーネスはシートの溝から通してカバーに縫い付ける。最大は肩のベルトが脇翼の中を通る所（X 50 × Y 44 × Z 120 mm）", 270000.),
    (r"Harness[LR]_.*", r"Harness[LR]_.*", S, "ベルトをバックル（高さ76）に通して縫い合わせる: 幅54 × 厚さ12 × 高さ76 mm", 50000.),
    (r"Seat[LR]_.*", r"Seat[LR]_.*", S, "クッション・背もたれ・張り出しは1枚のカバーに包まれて互いに押し合う。最大は背もたれの下部が座面の後ろに入る所（X 50 × Y 280 × Z 39 mm）。脚はレールにボルトで留める", 550000.),
    (r"Extinguisher_hose", r"Extinguisher_bottle", F, "ホース（半径8）を消火器の首に24 mm差し込む", 4800.),
    # ---- 外装: 牽引フック・ワイパー ----
    (r"Tow_hook_front", r"Bumper_front", W, "前の牽引フックの棒（半径15）をバンパーに12 mm溶接する", 8500.),
    (r"Tow_hook_rear_[LR]", r"Bumper_rear", W, "後ろの牽引フックの棒（半径9）をバンパーに20 mm溶接する", 5000.),
    (r"Wiper_rear_arm", r"Wiper_rear_pivot", A_, "後ろのワイパーの腕の根元を軸受けに入れる", 2500.),
]
def _v(p): return (float(p[0]), float(p[1]), float(p[2]))
def _sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def _dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def _len(a): return math.sqrt(_dot(a, a))
def _clamp(x, lo=0., hi=1.): return max(lo, min(hi, x))
def _volume(ra, rb, sin, lo, hi):
    """半径 ra の管のうち、軸方向の範囲 lo〜hi（相手の軸との交点が0）が、半径 rb の相手に入る体積"""
    m = min(ra, rb); n = 2000; h = 2 * m / n; out = 0.
    for i in range(n):
        y = -m + h * (i + .5); w = math.sqrt(max(0., rb * rb - y * y)) / sin
        out += 2 * math.sqrt(max(0., ra * ra - y * y)) * max(0., min(hi, w) - max(lo, -w)) * h
    return out
def _lines(p, u, q, v):
    """2直線の最も近い点の、始点からの距離（u, v は単位ベクトル）"""
    w = _sub(p, q); c = _dot(u, v); d = _dot(u, w); e = _dot(v, w); den = 1 - c * c
    return (c * e - d) / den, (e - c * d) / den
def _point_segment(x, p, q):
    u = _sub(q, p); t = _clamp(_dot(_sub(x, p), u) / _dot(u, u)); return _len(_sub(x, (p[0] + u[0] * t, p[1] + u[1] * t, p[2] + u[2] * t)))
def _segment_gap(p, u, L, q, v, M):
    """線分どうしの最短距離"""
    pe = (p[0] + u[0] * L, p[1] + u[1] * L, p[2] + u[2] * L); qe = (q[0] + v[0] * M, q[1] + v[1] * M, q[2] + v[2] * M)
    d = min(_point_segment(p, q, qe), _point_segment(pe, q, qe), _point_segment(q, p, pe), _point_segment(qe, p, pe))
    if 1 - _dot(u, v) ** 2 > 1e-6:
        s, t = _lines(p, u, q, v)
        if 0 <= s <= L and 0 <= t <= M: d = min(d, _len(_sub((p[0] + u[0] * s, p[1] + u[1] * s, p[2] + u[2] * s), (q[0] + v[0] * t, q[1] + v[1] * t, q[2] + v[2] * t))))
    return d
def _pair(a0, a1, ra, b0, b1, rb):
    u = _sub(a1, a0); v = _sub(b1, b0); L = _len(u); M = _len(v)
    if L < 1e-9 or M < 1e-9: return 0.
    u = (u[0] / L, u[1] / L, u[2] / L); v = (v[0] / M, v[1] / M, v[2] / M)
    if _segment_gap(a0, u, L, b0, v, M) >= ra + rb: return 0.
    sin = math.sqrt(max(0., 1 - _dot(u, v) ** 2)); small = min(ra, rb)
    if sin < math.sin(math.radians(10)): return math.pi * small * small * (ra + rb)
    s, t = _lines(a0, u, b0, v)
    cap = min(_volume(ra, rb, sin, -s, L - s), _volume(rb, ra, sin, -t, M - t))      # それぞれの管の端で切れる分
    ends = ((a0, a1), (b0, b1))
    if any(_len(_sub(p, q)) < max(ra, rb) for p in ends[0] for q in ends[1]):      # 端どうしが集まる角: 斜めの切り口が出る分、交差の半分まで
        cap = max(cap, _volume(ra, rb, sin, -1e9, 1e9) / 2)
    return cap
def _wedges(Aq, Bq):
    out = 0.
    for i, (a0, a1, r) in enumerate(Aq):
        for b0, b1, r2 in Aq[i + 1:]:
            for n, o in ((a0, a1), (a1, a0)):
                for m, o2 in ((b0, b1), (b1, b0)):
                    if _len(_sub(n, m)) > .5: continue
                    x = _sub(n, o); y = _sub(o2, n); phi = math.acos(_clamp(_dot(x, y) / _len(x) / _len(y), -1, 1))
                    if any(_point_segment(n, p, q) < r + rr for p, q, rr in Bq): out += 2 / 3 * r ** 3 * phi
    return out
def joint_cap(Aq, Bq):
    """Aq, Bq = 部品を作る管の一覧 [(始点, 終点, 半径)]"""
    return sum(_pair(_v(a0), _v(a1), ra, _v(b0), _v(b1), rb) for a0, a1, ra in Aq for b0, b1, rb in Bq) + _wedges(Aq, Bq) + _wedges(Bq, Aq)

def registry():
    """部品名 → その部品を作る管の一覧 [(始点, 端点, 半径)]（上限の計算に使う）。ロールケージは carint.cage_members から """
    import carint
    reg = {}
    for n, k, q in carint._cage_geometry(): reg["Cage_" + n] = [(tuple(a), tuple(b), 22.) for a, b in zip(q[:-1], q[1:])]
    return reg

def classify(a, b, v, reg):
    """(許可できるか, 理由, 上限)。一覧に無い組は (False, None, None)"""
    for x, y in ((a, b), (b, a)):
        for pa, pb, joint, reason, *fixed in ALLOW:
            m = re.fullmatch(pa, x)
            if not m or not re.fullmatch(pb.format(*m.groups()) if m.groups() else pb, y): continue
            if fixed and isinstance(fixed[0], (int, float)): cap = fixed[0]; how = "固定"
            else: cap = joint_cap(reg.get(a, []), reg.get(b, [])); how = "管の式"
            return v <= cap * (1 + NUM), f"{joint}: {reason}（上限 {cap:.0f}、{how}）", round(cap)
    return False, None, None
