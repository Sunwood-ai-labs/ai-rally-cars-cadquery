"""engineering: KIRISAME 13 の駆動方式を「どんな車にしたいか」から決めるための計算（2巡目）。
実行すると ENGINEERING.md の表と同じ数字を出す:
    python engineering.py
単位は kg・m・N・rad。x はホイールベース中央から前へ +、z は地面から上へ +。6案とも同じ式で計算する"""
import math
G = 9.81

# ---------------- 走る場所の条件（仮定。ENGINEERING.md の A-1・A-2） ----------------
MU_DRY, MU_MUD, MU_LO = 0.70, 0.30, 0.15     # 踏み固めた乾いた林道 / 泥 / 片側だけの濡れた粘土・根・苔
MU_SIDE = 0.35                                # 片側だけ滑る試験の、よく効く側のμ
CR_DRY, CR_MUD = 0.03, 0.08                  # 転がり抵抗係数（泥のわだちは沈み込みが大きい）
GRADE = 0.12                                  # 登坂できる必要のある勾配 (tanθ)
L, B, R_TYRE = 2.50, 1.57, 0.33               # ホイールベース・トレッド・タイヤ半径
LSD = 0.30                                    # 前後デフの差動制限のロック率 |Tr−Tl|/(Tr+Tl)
MARGIN = 1.15                                 # 登坂発進で必要な駆動力に対する余裕
H = 0.55                                      # 重心の高さの設計値 (m)
SSF = 1.35                                    # 横転安定の目安 B/(2h) の下限
T_YAW = 0.55                                  # ヘアピンで定常のヨーレートまで到達する時間の上限 (s)
R_HAIR, LOSS_YAW = 4.5, 0.96                  # ヘアピンの中心半径 (m) / 旋回入りのヨーモーメントが理論最大に対して保つ割合

# ---------------- 候補（機関の位置 × 駆動する車輪 × 変速機・差動装置の置き場） ----------------
def C(crew, cab, tank, batt, ecu, steer, cool, spare, exh, intake, nose=1.60, **drive):
    """共通の部品表 (名前, kg, x, z) に、候補ごとに位置が変わる値と駆動系の部品を足す。drive は {名: (kg, x, z)}"""
    m = [("乗員2名", 160, crew, .74), ("車体 前（ノーズ・前フェンダー・バンパー）", 90, nose, .58),
         ("車体 中（床・サイル・ドア・ピラー・ルーフ）", 210, .05, .60), ("車体 後（クォーター・ハッチ・バンパー）", 100, -1.50, .58),
         ("ロールケージ", 45, cab, .72), ("内装（シート・ダッシュ・計器・ハーネス）", 95, cab, .62),
         ("燃料44Lとタンク", 45, tank, .55), ("スペアタイヤ・ジャッキ・工具・補修部品", 55, spare, .52),
         ("サスペンション（前）", 60, 1.25, .48), ("サスペンション（後）", 60, -1.25, .48),
         ("ブレーキ（前）", 20, 1.25, .38), ("ブレーキ（後）", 20, -1.25, .38),
         ("タイヤ・ホイール（前）", 40, 1.25, .33), ("タイヤ・ホイール（後）", 40, -1.25, .33),
         ("ステアリング", 15, steer, .52), ("バッテリー", 15, batt, .55), ("電装（ECU・ヒューズ）", 12, ecu, .70),
         ("ラジエター・ファン・冷却液", 30, cool, .55), ("排気（タービン・触媒・マフラー）", 28, exh, .35),
         ("吸気・インタークーラー", 12, intake, .62), ("油類（エンジン油・ブレーキ油・ウォッシャー液）", 14, 1.30, .45),
         ("補助フレーム・マウント・スキッドプレート", 40, .70, .30), ("灯火・ワイパー・ミラー", 14, 1.75, .65),
         ("配線・結束", 14, 1.00, .60)]
    return m + [(k,) + v for k, v in drive.items()]

E4 = dict(機関=(160, 0, 0), 変速機=(50, 0, 0))
CANDS = {
 "A": dict(title="横置き4WD（機関は前車軸の上、変速機は機関の端、その後ろに分配装置）", driven="4",
    items=C(.10, .02, -.60, -.88, .72, 1.00, 1.87, -1.55, -.25, 1.55,
      機関=(160, 1.42, .52), 変速機=(50, 1.40, .46), 分配装置=(28, 1.07, .42), 駆動軸_前=(10, 1.25, .36), 推進軸=(13, -.08, .38), 後デフ=(25, -1.25, .36), 駆動軸_後=(8, -1.25, .34)),
    eff=dict(前=.985**3 * .99, 後=.985**3 * .99 * .985 * .99 * .985 * .995**2 * .965),
    fix="4", notes="床は左右2本の低いトンネル（推進軸と排気、高さ85 mm以下）。荷室はタンクの後ろに0.35 m3。冷却は鼻先の420 mm。分配装置は変速機の後ろに付く"),
 "B": dict(title="縦置き4WD（機関は前車軸の少し前、変速機は車軸上、車軸上に前デフ）", driven="4",
    items=C(-.05, -.08, -.65, .60, .55, 1.50, 1.90, -1.55, -.30, 1.60, nose=1.63,
      機関=(160, 1.53, .55), 変速機=(45, 1.10, .50), 分配装置=(28, 1.00, .45), 前デフ=(20, 1.25, .38), 駆動軸_前=(10, 1.25, .36), 推進軸=(13, -.45, .40), 後デフ=(25, -1.25, .36), 駆動軸_後=(8, -1.25, .34)),
    eff=dict(前=.985**2 * .99 * .975 * .995**2 * .965, 後=.985**2 * .99 * .99**3 * .965),
    fix="4", notes="床の中央に低いトンネル（推進軸）。荷室はタンクの後ろに0.30 m3。冷却は鼻先の450 mm。変速機と分配装置は別個に降ろせる"),
 "C": dict(title="縦置き4WD（機関は前車軸より全部前。1巡目と同じ置き方）", driven="4",
    items=C(-.15, -.18, -.70, .45, .45, 1.55, 1.95, -1.55, -.35, 1.70, nose=1.70,
      機関=(160, 1.83, .55), 変速機=(45, 1.25, .50), 分配装置=(28, 1.02, .45), 前デフ=(20, 1.25, .38), 駆動軸_前=(10, 1.25, .36), 推進軸=(13, -.45, .40), 後デフ=(25, -1.25, .36), 駆動軸_後=(8, -1.25, .34)),
    eff=dict(前=.985**2 * .99 * .975 * .995**2 * .965, 後=.985**2 * .99 * .99**3 * .965),
    fix="3", notes="客室が後ろへ下がる。床の中央に低いトンネル。鼻が長い（前オーバーハング0.90 m）。機関の下の前デフと前推進軸が点検しにくい"),
 "D": dict(title="横置き前輪駆動（差動制限付き）", driven="F",
    items=C(.10, .02, -.70, .72, .72, 1.00, 1.87, -1.55, -.25, 1.55, 機関=(160, 1.42, .52), 変速機=(50, 1.40, .46), 駆動軸_前=(10, 1.25, .36)),
    eff=dict(前=.985**3 * .99), fix="5", notes="床は平ら。荷室は広い。冷却は鼻先の420 mm"),
 "E": dict(title="縦置き後輪駆動（機関は前車軸の後ろ、差動制限付き）", driven="R",
    items=C(.05, .00, -.65, .60, .55, 1.55, 1.88, -1.55, -.30, 1.55, 機関=(160, 1.15, .55), 変速機=(45, .60, .50), 後デフ=(25, -1.25, .36), 駆動軸_後=(8, -1.25, .34)),
    eff=dict(後=.985**2 * .99 * .965), fix="4", notes="床の中央にトンネル。荷室は広い。冷却は鼻先の450 mm"),
 "F": dict(title="ミッドシップ後輪駆動（機関は客室の後ろ、差動制限付き）", driven="R",
    items=C(.55, .45, .95, 1.55, .75, 1.45, 1.88, 1.60, -1.25, 1.55, 機関=(160, -.75, .50), 変速機=(45, -1.15, .50), 後デフ=(25, -1.25, .36), 駆動軸_後=(8, -1.25, .34)),
    eff=dict(後=.985**2 * .995 * .965), fix="2", notes="荷室はほぼない。タンクは客室の前。機関は上と下からしか見えない"),
}

# ---------------- 共通の式 ----------------
def loads(m, p, h, th, ax):
    """前後の軸荷重 (N)。th は登りが正、ax は前向き加速度（荷重移動）。前の割合 p = (重心から後車軸まで)/L"""
    N = m * G; Wf = N * (p * math.cos(th) - (h / L) * math.sin(th)) - m * ax * (h / L)
    return Wf, N * math.cos(th) - Wf

def axle_cap(W, mu_hi, mu_lo=None):
    """1軸の駆動力の上限 (N)。片側だけ滑りやすい (mu_lo) 場合は、差動制限（ロック率 LSD）で低μ側の 1/(1−LSD) 倍まで出せる"""
    if mu_lo is None: return mu_hi * W
    return min(mu_lo * W / (1 - LSD), (mu_lo + mu_hi) * W / 2)

def capacity(c, m, p, h, th, ax, mu, cr, split=False):
    """駆動力の上限 (N)。4WD は中央デフが完全にロックできるので両軸の和。2WD は駆動軸だけ"""
    Wf, Wr = loads(m, p, h, th, ax); lo = MU_LO if split else None
    if c["driven"] == "4": return axle_cap(Wf, mu if not split else MU_SIDE, lo) + axle_cap(Wr, mu if not split else MU_SIDE, lo)
    return axle_cap(Wf if c["driven"] == "F" else Wr, mu if not split else MU_SIDE, lo)

def accel(c, grade=0., mu=MU_MUD, cr=CR_MUD, split=False):
    """登り勾配 grade (tanθ) での発進。駆動力と荷重移動が釣り合うまで反復する（上限80回）。(加速度 m/s2, 駆動力 N)"""
    th = math.atan(grade); ax = 0.
    for _ in range(80):
        F = capacity(c, c["m"], c["p"], c["z"], th, ax, mu, cr, split); ax2 = (F - c["m"] * G * (math.sin(th) + cr * math.cos(th))) / c["m"]
        if abs(ax2 - ax) < 1e-9: break
        ax = ax2
    return ax, capacity(c, c["m"], c["p"], c["z"], th, ax, mu, cr, split)

def climb(c, mu, cr):
    """低速で登り切れる最大勾配 (%)。二分法（60回）"""
    lo, hi = 0., 1.5
    for _ in range(60):
        g = (lo + hi) / 2; th = math.atan(g)
        if capacity(c, c["m"], c["p"], c["z"], th, 0., mu, cr) >= c["m"] * G * (math.sin(th) + cr * math.cos(th)): lo = g
        else: hi = g
    return 100 * lo

# ---------------- A-2 必要な性能（数字はここで出す） ----------------
th = math.atan(GRADE); ct, st = math.cos(th), math.sin(th)
A_LIM = G * (MU_MUD * ct - st - CR_MUD * ct)                 # 泥の12%登りを4WDの限界で登るときの加速度
P_LO = 0.50 + (H / L) * (GRADE + A_LIM / G)                  # そのとき前輪が荷重の50%を保つ
P_HI_YAW = (1 + math.sqrt(1 - LOSS_YAW)) / 2                 # 旋回入りのヨーモーメント ∝ p(1−p) を最大の96%以上で保つ上限
P_HI = P_HI_YAW                                             # 制動配分は運転席から調整できるので、制動は配分の上限には入れない（表3で後輪の割合を出す）
H_MAX = B / (2 * SSF)                                        # 重心の高さの上限
V_HAIR = math.sqrt(MU_MUD * G * R_HAIR); W_HAIR = V_HAIR / R_HAIR     # ヘアピンの限界速度とヨーレート
D_OUT = math.asin(L / 5.3); D_IN = math.degrees(math.atan(1 / (1 / math.tan(D_OUT) - 1.32 / L)))   # 後車軸中心の半径5.3 m
print("### A-2 で使った式と数字")
print(f"泥の12%登りを4WDの限界で登るときの加速度 a = g(μ cosθ − sinθ − Cr cosθ) = {A_LIM:.3f} m/s2")
print(f"前の割合の下限 p ≥ 50% + (h/L)(勾配 + a/g) = {P_LO:.3f} / 上限（旋回）p ≤ {P_HI:.3f}")
print(f"重心の高さの上限 h ≤ B/(2·SSF) = {H_MAX:.3f} m / ヘアピン v = {V_HAIR:.2f} m/s ({V_HAIR*3.6:.1f} km/h), ω = {W_HAIR:.3f} rad/s / 切れ角 内輪 {D_IN:.1f}°・外輪 {math.degrees(D_OUT):.1f}°")

for name, c in CANDS.items():
    m = sum(i[1] for i in c["items"]); x = sum(i[1] * i[2] for i in c["items"]) / m; z = sum(i[1] * i[3] for i in c["items"]) / m
    Iz = sum(i[1] * ((i[2] - x) ** 2 + (.37 ** 2 if "乗員" in i[0] else 0)) for i in c["items"])
    c.update(m=m, p=(x + L / 2) / L, x=x, z=z, Iz=Iz)
    N = m * G * MU_MUD * L * c["p"] * (1 - c["p"])              # 旋回入り: 前輪が限界の横力、後輪はまだ横力を出していない
    c["t_yaw"] = Iz * W_HAIR / N
a = CANDS["A"]; I_LIM = math.floor(a["m"] * G * MU_MUD * L * a["p"] * (1 - a["p"]) * T_YAW / W_HAIR / 50) * 50
print(f"ヨー慣性の上限 I_z ≤ m·g·μ·L·p(1−p)·{T_YAW}/ω = {I_LIM} kg·m2（A案の総重量と配分で計算。50刻みに切り捨て）")

print("\n### 表1 重さ・配分・ヨー慣性")
print("| 案 | 総重量 kg | 前の割合 % | 重心の高さ m | 重心の位置 x m | ヨー慣性 kg·m2 |")
print("|---|---|---|---|---|---|")
for n, c in CANDS.items(): print(f"| {n} | {c['m']:.0f} | {100*c['p']:.1f} | {c['z']:.3f} | {c['x']:+.3f} | {c['Iz']:.0f} |")

print("\n### 表2 駆動力の上限（荷重移動を含む）と登坂")
print("| 案 | 発進・乾いた平地 kN (m/s2) | 発進・泥の平地 kN (m/s2) | 発進・泥の12%登り kN (m/s2) | 発進・片側だけ滑る泥 kN (m/s2) | 登り切れる勾配・乾燥 % | 登り切れる勾配・泥 % | 12%の泥の登りの余裕 |")
print("|---|---|---|---|---|---|---|---|")
for n, c in CANDS.items():
    r = [accel(c, 0, MU_DRY, CR_DRY), accel(c), accel(c, GRADE), accel(c, 0, MU_SIDE, CR_MUD, split=True)]
    need = c["m"] * G * (st + CR_MUD * ct)
    c["r"] = r; c["g"] = (climb(c, MU_DRY, CR_DRY), climb(c, MU_MUD, CR_MUD)); c["need"] = need
    print(f"| {n} | " + " | ".join(f"{F/1000:.1f} ({ax:.2f})" for ax, F in r) + f" | {c['g'][0]:.0f} | {c['g'][1]:.0f} | {100*(r[2][1]/need-1):+.0f}% |")

print("\n### 表3 制動・伝達・ヨー応答")
print("| 案 | 制動限界・乾いた平地 前/後 % | 制動限界・泥 前/後 % | 制動限界・乾いた12%下り 前/後 % | 伝達効率 前 % / 後 % | ヨーレート到達 s |")
print("|---|---|---|---|---|---|")
for n, c in CANDS.items():
    out = []
    for grade, mu in ((0, MU_DRY), (0, MU_MUD), (-GRADE, MU_DRY)):
        t = math.atan(abs(grade)); Wf, Wr = loads(c["m"], c["p"], c["z"], -t, -G * (mu * math.cos(t) + math.sin(t)))
        out.append(f"{100*Wf/(Wf+Wr):.0f}/{100*Wr/(Wf+Wr):.0f}")
    e = c["eff"]; fr = f"{100*e['前']:.1f}" if "前" in e else "−"; rr = f"{100*e['後']:.1f}" if "後" in e else "−"
    print(f"| {n} | {out[0]} | {out[1]} | {out[2]} | {fr} / {rr} | {c['t_yaw']:.2f} |")

print("\n### 表4 選の条件")
print("| 案 | 泥の12%登りを15%の余裕で発進できる | ヨー慣性 ≤ " + f"{I_LIM} | 前の割合 {100*P_LO:.0f}〜{100*P_HI:.0f}% | 重心 ≤ {H_MAX:.2f} m |")
print("|---|---|---|---|---|")
for n, c in CANDS.items():
    ok = lambda b: "可" if b else "**不可**"
    print(f"| {n} | {ok(c['r'][2][1] >= MARGIN*c['need'])} | {ok(c['Iz'] <= I_LIM)} | {ok(P_LO <= c['p'] <= P_HI)} | {ok(c['z'] <= H_MAX)} |")

print("\n### 表5 直しやすさと、客室・荷室・冷却への影響")
print("| 案 | 配置 | 直しやすさ（5が最も容易） | 客室・荷室・冷却への影響 |")
print("|---|---|---|---|")
for n, c in CANDS.items(): print(f"| {n} | {c['title']} | {c['fix']} | {c['notes']} |")

# ---------------- A-4 機関・変速機 ----------------
RATIOS = [3.42, 2.35, 1.78, 1.40, 1.13, 0.93]; FINAL = 4.71
print(f"\n### 各段の速度（タイヤ外径 {2*R_TYRE*1000:.0f} mm・最終減速比 {FINAL}）")
print("| 段 | 減速比 | 2500 rpm（最大トルク）km/h | 6000 rpm（最大出力）km/h | 7500 rpm（上限）km/h |")
print("|---|---|---|---|---|")
for i, g in enumerate(RATIOS, 1):
    v = lambda r: 2 * math.pi * R_TYRE * r / 60 / (g * FINAL) * 3.6
    print(f"| {i} | {g:.2f} | {v(2500):.0f} | {v(6000):.0f} | {v(7500):.0f} |")
F1 = 400 * RATIOS[0] * FINAL * 0.90 / R_TYRE
print(f"1速で最大トルク400 N·mのとき輪上の駆動力は {F1/1000:.1f} kN。泥で4輪が出せる上限は約 {a['r'][1][1]/1000:.1f} kNなので、低速はいつも路面が限界")
