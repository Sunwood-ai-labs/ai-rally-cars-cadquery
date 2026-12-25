"""carint: 内装（2巡目）。ロールケージ、バケットシートとハーネス、ダッシュボード、メーター（目盛り付き）、ステアリング、ペダル、
シフトレバー（リモートのリンケージ）、ハンドブレーキ、スイッチ類と制動配分のダイヤル、ドア内張り、消火器、コドライバー用品、ミラー、内張り。
運転席は左（+Y）。床の上面は Z=330、防火壁は X=690、燃料室との仕切り壁は X=−390。
駆動方式と関係のある所: 中央の高いトンネルがないので床の中央が低く平らで、座面が低い。変速レバーはリンケージで右前方の変速機へ繋がる"""
import numpy as np, cadquery as cq
from carutil import V, box, rod, tube, disc_y, disc_z, prism_xz, prism_xy, shrink, rb, loft_half
from carutil import disc_x as _dx
disc_x = lambda *a, **k: _dx(*a, **k).val()          # X方向の円柱は Shape として扱う（内張りに穴を開けるときに演算で落ちないように）
import carlay as A
import carbody as B
import carpanel as PL
from carrun import uni, axcyl

Y_DRV, Y_COD = A.Y_DRV, -A.Y_DRV        # 運転席・コドライバー席の中心
Z_FLOOR = A.Z_FLOOR
TILT = 14.                              # 背もたれの倒れ角（度）
PIVOT = (-70., 420.)                    # 背もたれの回転の中心（シートのH点に近い所）
LIFT = 54.                              # 床のトンネル（推進軸・排気）の上に座席を載せるため、シート全体を浮かす高さ
XH = A.X_HOOP
ZT_ = 1302.                             # メインフープの頂部（ヘッドライナーの下面 1328 の下、管の外径44 mm）
ZF = 341.                               # サル・フープの脚・前脚の下端の中心の高さ（床の内張りの上面 Z=319 に管の外径44 mm で載る）


def bent(points, r=22., wall=1.5):
    """折れ線に沿って中空パイプを並べ、曲がり角を中空の球殻でつないだ1つの形（ロールケージの部材）。
    筒は角の点まで通し、角には全球の中空の球殻を置く（重なる部分があるので1つの固体につながる）。
    以前は筒を角の手前で止めて上半分だけの球を当てていたので、角の下側がすきまになり、部品がつながっていなかった"""
    from carutil import _sphere
    pts = [np.asarray(p, float) for p in points]; s = None
    for a, b in zip(pts[:-1], pts[1:]):
        d = b - a; L = float(np.linalg.norm(d)); d /= L
        t = cq.Solid.makeCylinder(r, L, V(a), V(d)).cut(cq.Solid.makeCylinder(r - wall, L + 2., V(a - d), V(d)))
        s = t if s is None else s.fuse(t)
    for q in pts[1:-1]: s = s.fuse(_sphere(r, q, r - wall))
    return cq.Workplane(obj=s)


def tilted(shape, side=1.):
    """背もたれなど（倒す前に立てて作った形）を、H点のまわりに後ろへ倒す。side=-1 で左右反転してコドライバー席へ"""
    s = shape.mirror("XZ") if side < 0 else shape
    return s.rotate(V((PIVOT[0], 0, PIVOT[1])), V((PIVOT[0], 1, PIVOT[1])), -TILT)


def seat(K, C, P, side, tag):
    """バケットシート1脚。脚部・座面・座面の溝・ももの張り出し・左右の脇の張り出し・背もたれ・背中のパッド・腰の張り出し・
    左右の脇翼・肩翼・ヘッドレストとそのパッド。張り出しは蛍光ライム、座面と背もたれは濃灰、当たる面は墨。
    背もたれはH点（X=-70, Z=420）のまわりに後ろへ14°倒す"""
    def put(n, shape, col, mat="fabric"):
        P.append(K.part("Seat" + tag + "_" + n, "seat", 3, C[col], shape.translate((0, 0, LIFT)), mat))
    m = (lambda q: q) if side > 0 else (lambda q: q.mirror("XZ"))
    yc = Y_DRV
    put("base", m(box(-60, 310, yc - 200, yc + 200, Z_FLOOR, Z_FLOOR + 18)), "DARK", "metal")
    for n, y0 in (("in", -240.), ("out", 200.)):                                   # 床の上の前後のレール2本（脚の下。床にねじで留める）
        P.append(K.part(f"Seat{tag}_rail_{n}", "seat", 3, C["STEEL"], m(box(-80, 340, yc + y0, yc + y0 + 40, Z_FLOOR, Z_FLOOR + 14)), "metal"))
    for i, (x, y) in enumerate(((-40, -220), (-40, 220), (290, -220), (290, 220))):        # 脚: 床から台まで（トンネルの側面の上に立つ）
        P.append(K.part(f"Seat{tag}_post{i + 1}", "seat", 3, C["DARK"], m(box(x - 20, x + 20, yc + y - 20, yc + y + 20, Z_FLOOR, Z_FLOOR + LIFT + 4)), "metal"))
    put("cushion", m(rb(-50, 350, yc - 214, yc + 214, 370, 424, 24, "|X")), "GRAPH")
    put("cushion_pad", m(rb(0, 330, yc - 56, yc + 56, 420, 438, 7, "|X")), "DARK")               # 座面の中央の、体が当たる部分
    put("thigh", m(rb(230, 356, yc - 208, yc + 208, 420, 452, 14, "|X")), "GRAPH")
    put("bolster_in", m(rb(-40, 320, yc - 240, yc - 180, 414, 512, 26, "|X")), "LIME")
    put("bolster_out", m(rb(-40, 320, yc + 180, yc + 240, 414, 512, 26, "|X")), "LIME")
    put("backrest", tilted(rb(-84, 0, yc - 140, yc + 140, 385, 1040, 26, "|Z"), side), "GRAPH")
    put("back_pad", tilted(rb(0, 36, yc - 52, yc + 52, 470, 960, 16, "|Z"), side), "DARK")        # 背中が当たる中央のパッド
    put("lumbar", tilted(rb(30, 56, yc - 52, yc + 52, 560, 700, 12, "|Z"), side), "LIME")         # 腰の張り出し
    put("wing_in", tilted(rb(-20, 54, yc - 194, yc - 126, 560, 1000, 24, "|Z"), side), "LIME")
    put("wing_out", tilted(rb(-20, 54, yc + 126, yc + 194, 560, 1000, 24, "|Z"), side), "LIME")
    put("shoulder_in", tilted(rb(-30, 30, yc - 194, yc - 150, 880, 1010, 15, "|Z"), side), "LIME")
    put("shoulder_out", tilted(rb(-30, 30, yc + 150, yc + 194, 880, 1010, 15, "|Z"), side), "LIME")
    put("headrest", tilted(uni(rb(-90, 24, yc - 66, yc + 66, 1040, 1150, 12, "|Z"), box(-78, 10, yc - 52, yc + 52, 1150, 1240).edges("|Z").fillet(22)), side), "GRAPH")      # 幅は ±66。肩のベルト（中心 ±96、幅54）と重ならない
    put("headrest_pad", tilted(rb(18, 34, yc - 44, yc + 44, 1060, 1150, 7, "|Z"), side), "LIME")


def harness(K, C, P, side, tag):
    """4点ハーネス（肩2本・腰2本・股1本）とバックル、ケージのハーネスバーへの取り付け帯。左席の位置で作り、右席は鏡映"""
    def put(n, shape, col, mat="fabric"):
        P.append(K.part("Harness" + tag + "_" + n, "seat", 3, C[col], shape.translate((0, 0, LIFT)) if not n.startswith("anchor") else shape, mat))
    m = (lambda q: q) if side > 0 else (lambda q: q.mirror("XZ"))
    yc = Y_DRV
    for n, dy in (("shoulder_in", -96.), ("shoulder_out", 96.)):
        put(n, tilted(box(-2, 4, yc + dy - 27, yc + dy + 27, 430, 1040), side), "LIME")       # 背もたれの前面に沿い、背もたれの上端で終わる
        put("anchor_" + n.split("_")[1], m(box(-100, 100, yc + dy - 27, yc + dy + 27, -4, 4).rotate(V((0, 0, 0)), V((0, 1, 0)), -14).translate((-237, 0, 1071))), "LIME")   # 肩ベルトの上端から背もたれの上端に沿って後ろへ下り、ハーネスバー（X=-320, Z=1050）を貫いて止まる
    lap = [[(-90, yc - 222), (-30, yc - 222), (62, yc + 15), (2, yc + 15)], [(-90, yc + 222), (-30, yc + 222), (62, yc - 15), (2, yc - 15)]]
    for n, poly in zip(("lap_in", "lap_out"), lap):
        put(n, m(prism_xy(poly, 420., 426.)), "LIME")
    put("crotch", m(box(40, 330, yc - 27, yc + 27, 418, 424)), "LIME")
    put("buckle", m(uni(box(-10, 56, yc - 125, yc + 125, 420, 496), box(0, 46, yc - 40, yc + 40, 496, 508))), "SILVER", "metal")


def cage_members():
    """ロールケージの部材の一覧 (名前, 作り方, 左側の点列, 側)。作り方: 'bent' は折れ線（曲がり角は球殻）、'tube' は真っ直ぐな1本。
    側が -1 の部材は右側で、Y を反転して作る。点の単位は mm。部材の端は、つなぐ相手の部材の軸の上（または外径の内側）に置く"""
    # 3巡目: 側面の部材はすべて内張り（側窓のガラスの内面・ヘッドライナー・ドアの内張り）より内側に収めた。
    # 側壁の内面（外板から22 mm内側）は X=430・Z=1050 で Y=656、X=-320・Z=1150 で Y=645、ルーフのヘッドライナーの下面は X=-320・Y=470 で Z=1328、
    # X=335・Y=565 で Z=1271。管の中心はそれらから外径の半径22 mmと余裕3〜5 mmだけ内側にある。
    # ウエストラインの直ぐ下（Z 892〜942）にはドアの内張りの天板（肩の下の棚。内側の端は Y=600 に切り揃えてある）があるので、メインフープ・Aピラー・X筋交いはそこより内側か上を通る。Aピラーはダッシュバーの端から一度内側（Y=570）へ折れてから上へ昇る
    return [("main_hoop", "bent", [(XH, 790, ZF), (XH, 735, 640), (XH, 574, 955), (XH, 614, 1140), (XH, 548, 1290), (XH, 470, ZT_), (XH, -470, ZT_), (XH, -548, 1290), (XH, -614, 1140), (XH, -574, 955), (XH, -735, 640), (XH, -790, ZF)], 0),
            ("harness_bar", "tube", [(XH, -594.5, 1050), (XH, 594.5, 1050)], 0), ("dash_bar", "tube", [(560, -668, 800), (560, 668, 800)], 0),
            ("windshield_bar", "tube", [(335, -565, 1244), (335, 565, 1244)], 0), ("rear_bar", "tube", [(-885, -560, 870), (-885, 560, 870)], 0)] + \
           [(n + t, k, pts, s) for s, t in ((1, "L"), (-1, "R")) for n, k, pts in (
               ("roof_", "tube", [(XH, 470, ZT_), (335, 565, 1244)]),
               ("a_pillar_", "bent", [(560, 656, 800), (535, 650, 832), (520, 570, 860), (505, 574, 935), (430, 600, 1050), (335, 565, 1244)]),
               ("door_", "tube", [(520, 570, 860), (XH, 614.4, 860)]),                   # ドアの横棒は窓の下（内張りの棚 Z 889〜900 の下）
               ("door_x_up_", "tube", [(505, 574, 935), (XH, 614, 1140)]),
               ("door_x_lo_", "tube", [(381., 582., 1150), (XH, 592.4, 1040)]),
               ("rear_brace_", "tube", [(XH, 548, 1290), (-885, 560, 870)]),               # 後ろの横棒は後ろの塔の天板（Z=832）の上
               ("sill_", "tube", [(686.5, 790, ZF), (-342, 790, ZF)]),                  # 床の内張りの上。メインフープの脚（X=-320）の下を通る
               ("front_leg_", "tube", [(560, 668, 800), (664, 790, ZF)]))]            # ダッシュバーの端から前下へ下りてサイルに届く前脚（Aピラーの付け根の荷重を床へ逃がす）


def _dist_pt_seg(p, a, b):
    ab = b - a; t = float(np.clip((p - a) @ ab / max(ab @ ab, 1e-9), 0., 1.)); return float(np.linalg.norm(p - (a + t * ab)))


def _cage_geometry():
    """部材の一覧を (名前, 作り方, 点列の配列) にする。右側の部材は Y を反転してある"""
    M = []
    for n, k, pts, s in cage_members():
        q = np.array(pts, float)
        if s < 0: q[:, 1] = -q[:, 1]                                  # 右側の部材は Y を反転
        M.append((n, k, q))
    return M


def cage_end_check(R=22., slack=5.):
    """ロールケージの部材のつながりを、形を作る前に点列で調べる。返す値は (端の不合格リスト, つながっていない部材のリスト, 全体の長さ m)。
    端の検査: すべての部材の両端について、端の中心からほかの部材の軸までの最短距離が 管の外径2本分 − slack 以下（5 mm 以上重なっている）。
    全体の検査: 部材を軸に沿って 10 mm ごとに区切った点で見て、どの部材も少なくとも1本のほかの部材と重なっていて、全部で1つにつながっていること"""
    M = _cage_geometry(); names = [n for n, _, _ in M]; bad = []; L = 0.; adj = {n: set() for n in names}
    for n, k, q in M:
        L += float(np.linalg.norm(np.diff(q, axis=0), axis=1).sum())
        for e in (q[0], q[-1]):
            d = min(_dist_pt_seg(e, a, b) for m, _, r in M if m != n for a, b in zip(r[:-1], r[1:]))
            if d > 2 * R - slack: bad.append((n, [round(float(x), 1) for x in e], round(d, 1)))
        for m, _, r in M:
            if m == n: continue
            pts = np.vstack([a[None, :] + (b - a)[None, :] * tt[:, None] for a, b in zip(q[:-1], q[1:]) for tt in (np.linspace(0., 1., max(2, int(np.linalg.norm(b - a) / 10.) + 2)),)])
            if any(_dist_pt_seg(p, a, b) <= 2 * R - slack for p in pts for a, b in zip(r[:-1], r[1:])): adj[n].add(m)
    lone = [n for n in names if not adj[n]]
    seen = set(); stack = [names[0]]
    while stack:
        n = stack.pop()
        if n in seen: continue
        seen.add(n); stack += list(adj[n])
    return bad, lone + ([sorted(set(names) - seen)] if len(seen) != len(names) else []), L / 1000.


def cage(K, C, P):
    """ロールケージ（外径44 mm・肉厚1.5 mmのパイプ）。メインフープ、ハーネスバー、ルーフの縦棒、Aピラー沿いの棒・ダッシュバー・
    ウインドシールド上部の横棒、ドア開口の横棒とX筋交い、後ろの塔への斜めブレースとその間の横棒、ロッカーの縦棒、ダッシュバーからサイルへの前脚。
    部材の定義は cage_members にまとめてあり、作る前に端が全部つながっているかを調べる"""
    def put(n, shape): P.append(K.part("Cage_" + n, "cage", 3, C["SILVER"], shape, "metal"))
    R = 22.
    bad, lone, L = cage_end_check(R)
    assert not bad and not lone, ("ケージの部材がつながっていない", bad, lone)
    for n, k, q in _cage_geometry():
        sh = bent([tuple(p) for p in q], R, 1.5) if k == "bent" else tube(tuple(q[0]), tuple(q[1]), R, 1.5)
        put(n, sh)
    return L


def meter(K, C, P, n, y, z, r, x, tilt=19., ntick=12):
    """メーター1個。軸はX方向で、面部は運転者側へ傾ける。面部に目盛り（12本の短い線）を付ける"""
    rot = lambda q: q.rotate(V((0, 0, 0)), V((0, 1, 0)), tilt).translate((x, y, z))
    P.append(K.part("Meter_" + n, "dash", 3, C["DARK"], rot(uni(rod((-34, 0, 0), (62, 0, 0), r + 6), rod((-8, 0, 0), (62, 0, 0), r))), "plastic"))
    P.append(K.part("Meter_" + n + "_face", "dash", 3, C["WHITE"], rot(rod((-37.5, 0, 0), (-34, 0, 0), r - 5)), "light"))
    ticks = [box(-43, -37.5, r - 24, r - 9, -1.6, 1.6).rotate(V((0, 0, 0)), V((1, 0, 0)), -120. + 240. * k / (ntick - 1)) for k in range(ntick)]
    P.append(K.part("Meter_" + n + "_ticks", "dash", 3, C["DARK"], rot(uni(*ticks)), "plastic"))
    P.append(K.part("Meter_" + n + "_needle", "dash", 3, C["LIME"], rot(box(-45.5, -37.5, -3.5, 3.5, -6, r - 14)), "light"))


def dash(K, C, P):
    """ダッシュボード本体・ひさし・センタースタック、ペダルボックス、メーター3個（目盛り付き）、ルート表示画面、通風口"""
    def put(n, shape, col, mat="plastic", grp="dash"): P.append(K.part(n, grp, 3, C[col], shape, mat))
    main = prism_xz([(540, 762), (688, 762), (688, 880), (600, 916), (552, 894)], -600, 600)     # 前上端はウインドシールドの付け根（X=686 で内面 Z=895）より下
    put("Dash_main", main.cut(box(500, 700, 236, 506, 700, 838)), "DARK")            # 運転席の前はステアリングのコラムのために欠く
    put("Dash_seal", box(684, 689, -600, 600, 862, 880), "DARK")                  # ダッシュの上端とカウルの隙間を塞ぐ板（雨もりが車内へ落ちないようにする）
    put("Dash_brow", prism_xz([(546, 896), (600, 904), (600, 922), (548, 912)], 196, 544), "DARK")
    put("Dash_stack", prism_xz([(504, 556), (688, 556), (688, 880), (566, 880), (504, 862)], -150, 150), "DARK")
    put("Dash_switchpanel", prism_xz([(504, 862), (566, 880), (561, 886), (499, 868)], -140, 140), "GRAPH")
    put("Pedal_box", box(560, 688, -525, 525, 700, 764), "DARK")
    put("Dash_glovebox", box(548, 572, -560, -220, 826, 880), "DARK")     # 3巡目で Z 770〜850 → 826〜880 へ（ケージのダッシュバー Z 778〜822 を通さないように）
    for n, y, z, r, x in (("tach", 472, 852, 54, 528), ("speed", 292, 852, 54, 528), ("oiltemp", 196, 800, 32, 520), ("boost", 196, 884, 32, 520)):     # タコメーターは外側へ（ステアリングのコラムの外）。ブースト計は水温計の上
        meter(K, C, P, n, y, z, r, x)
    put("Display_route", uni(box(550, 596, -96, 96, 906, 984), box(592, 640, -30, 30, 898, 926)), "DARK")     # 上端はウインドシールドの内面（X=596 で Z=1010）より下
    put("Display_route_screen", box(544, 551, -86, 86, 916, 974), "LIME", "light")
    vent = uni(disc_y(600, -4, 14, 0, 40), disc_y(592, -4, 10, 0, 30)).translate((0, 604, 840))     # 3巡目で X を 528→600 へ（Aピラーのケージの管が来たため）。Z=840 のまま（下端はダッシュバーの形で切り欠く）      # ダッシュの左端の通風口（車体の外側を向く）。右は鏡映
    put("Vent_side_L", vent, "GRAPH"); put("Vent_side_R", vent.mirror("XZ"), "GRAPH")
    for n, y0, y1 in (("L", 150, 470), ("R", -470, -150)):
        put("Vent_defrost_" + n, prism_xz([(604, 903), (672, 879), (672, 885), (604, 911)], y0, y1).cut(uni(*[box(596, 680, y, y + 14, 880, 930) for y in np.arange(y0 + 18, y1 - 10, 36.)])), "DARK")


SW_ORDER = ["ignition", "fuelpump", "light", "wiper", "intercom", "fan", "map", "wash", "horn", "reserve"]


def switches(K, C, P):
    """ダッシュ中央の傾いたパネルに並べるトグルスイッチ10個と、制動配分・ファンのダイヤル2個。
    運転席側から順に（点火・ポンプ・灯光・ワイパー・インターカム）、2段目は補機類。最初に触る3個は蛍光ライム"""
    pa, pb = np.array((504., 862.)), np.array((566., 880.)); nrm = np.array((-18., 62.)) / 64.6        # パネルの下端・上端・乗員側へ向く法線（XZ）
    tilt = np.degrees(np.arctan2(62., 18.))
    for i, name in enumerate(SW_ORDER):
        row, col = divmod(i, 5); c = pa + (0.21 + 0.51 * row) * (pb - pa) + 7.5 * nrm; y = 108 - 54 * col      # 2段の間隔は 33 mm（互いへ傾いたトグルの先端が触れない）
        sw = uni(rod((0, 0, 0), (8, 0, 0), 13.5), rod((-1, 0, 0), (-18, 0, 11 if i in (0, 1, 4) else -11), 4.5)).rotate(V((0, 0, 0)), V((0, 1, 0)), tilt).translate((c[0], y, c[1]))
        P.append(K.part("Switch_" + name, "controls", 3, C["LIME"] if i in (0, 1, 4) else C["SILVER"], sw, "metal"))
    for n, y in (("brakebias", 136), ("intercom_vol", -136)):          # ダイヤル2個はパネルの上の両端（互いに触れないように3巡目で外側へ）
        c = pa + 0.94 * (pb - pa) + 9. * nrm
        sw = uni(rod((0, 0, 0), (14, 0, 0), 16), box(10, 17, -2, 2, 4, 16)).rotate(V((0, 0, 0)), V((0, 1, 0)), tilt).translate((c[0], y, c[1]))
        P.append(K.part("Dial_" + n, "controls", 3, C["LIME"] if n == "brakebias" else C["SILVER"], sw, "metal"))


def steering(K, C, P):
    """ステアリング（リム・ハブ・3本スポーク・頂点の印）とコラム。ホイールはコラムの軸に垂直に取り付ける"""
    c = np.array((330., Y_DRV, 975.)); tilt = 29.1                # ホイールの上端がウインドシールドの内面に届かない位置
    rz = -7.
    rim = cq.Workplane(obj=cq.Solid.makeTorus(170., 16., V((0, 0, 0)), V((1, 0, 0)))).rotate(V((0, 0, 0)), V((0, 1, 0)), tilt).rotate(V((0, 0, 0)), V((0, 0, 1)), rz).translate(V(c))
    P.append(K.part("Steering_rim", "controls", 3, C["DARK"], rim, "fabric"))
    P.append(K.part("Steering_marker", "controls", 3, C["LIME"], box(-8, 8, -9, 9, 156, 190).rotate(V((0, 0, 0)), V((0, 1, 0)), tilt).rotate(V((0, 0, 0)), V((0, 0, 1)), rz).translate(V(c)), "plastic"))
    hub = disc_y(0, -20, 30, 0, 40).rotate(V((0, 0, 0)), V((0, 1, 0)), tilt).rotate(V((0, 0, 0)), V((0, 0, 1)), rz).translate(V(c))
    P.append(K.part("Steering_hub", "controls", 3, C["DARK"], hub, "plastic"))
    for n, sp in (("R", box(-11, 11, 0, 168, -11, 11)), ("L", box(-11, 11, -168, 0, -11, 11)), ("B", box(-11, 11, -12, 12, -168, 0))):
        P.append(K.part("Steering_spoke_" + n, "controls", 3, C["SILVER"], sp.rotate(V((0, 0, 0)), V((0, 1, 0)), tilt).rotate(V((0, 0, 0)), V((0, 0, 1)), rz).translate(V(c)), "metal"))
    P.append(K.part("Steering_column", "controls", 3, C["STEEL"], rod((348, Y_DRV - 6, 961), (686, Y_DRV + 25.6, 777), 21), "metal"))   # 防火壁の手前で終わり、継手を通ってピニオン軸（carrun）に続く
    P.append(K.part("Steering_joint", "controls", 3, C["STEEL"], cq.Workplane(obj=cq.Solid.makeSphere(30., V((692., 401., 764.)), angleDegrees1=-90, angleDegrees2=90)), "metal"))   # コラムとピニオン軸の間の継手。防火壁の穴（半径38）の中にある
    # コラムの支え: 防火壁の内側の面に付けた板。コラム（半径21）と継手（半径30）が通る穴を開けてある（3巡目。以前はコラムと同じ線の棒で、コラムに98%埋まっていた）
    P.append(K.part("Steering_column_bracket", "controls", 3, C["STEEL"], box(684.5, 687, Y_DRV - 40, Y_DRV + 90, 765., 838).cut(uni(rod((348, Y_DRV - 6, 961), (686, Y_DRV + 25.6, 777), 22), disc_x(Y_DRV + 31, 764, 660, 700, 30.5))), "metal"))


def pedals(K, C, P):
    """ペダル3枚（クラッチ・ブレーキ・アクセル）。かごから吊り下げ、25°傾けたアルミの板"""
    for n, y, x, w in (("clutch", 470., 588., 38), ("brake", 370., 588., 38), ("throttle", 262., 600., 26)):
        pad = box(-4, 4, -w, w, -36, 36).rotate(V((0, 0, 0)), V((0, 1, 0)), 25).translate((x, y, 520))
        P.append(K.part("Pedal_" + n, "controls", 3, C["SILVER"], uni(pad, rod((x + 16, y, 545), (x + 48, y, 706), 9)), "metal"))


def levers(K, C, P):
    """シフトレバー（リンケージで変速機へ繋ぐ）と油圧サイドブレーキ。握りとノブは暗所で見える蛍光ライム"""
    P.append(K.part("Shifter_base", "controls", 3, C["DARK"], uni(box(440, 530, 14, 106, Z_FLOOR, 348), box(470, 506, 40, 80, 348, 430), box(452, 474, 40, 80, 420, 432)), "plastic"))   # 台と、レバーの横の逆抜け止めの板
    P.append(K.part("Shifter_lever", "controls", 3, C["SILVER"], rod((488, 60, 424), (436, 60, 628), 11), "metal"))
    P.append(K.part("Shifter_knob", "controls", 3, C["LIME"], cq.Workplane(obj=cq.Solid.makeSphere(27., V((434, 60, 636)), angleDegrees1=-90, angleDegrees2=90)), "plastic"))
    P.append(K.part("Shift_linkage", "controls", 3, C["STEEL"], uni(rod((470, 36, 404), (724, 36, 404), 6), rod((470, 84, 404), (724, 84, 404), 6), rod((470, 36, 404), (470, 36, 414), 6), rod((470, 84, 404), (470, 84, 414), 6), rod((470, 36, 414), (470, 84, 414), 6)), "metal"))   # 2本のロッドはシフターの下でつながり、防火壁の穴（半径10）を通って機関室側のシフトケーブル（cardrv の Shift_cable_*）に続く
    P.append(K.part("Handbrake_base", "controls", 3, C["DARK"], uni(box(0, 74, 70, 130, Z_FLOOR, 350), box(10, 60, 82, 118, 350, 512)), "plastic"))
    P.append(K.part("Handbrake_lever", "controls", 3, C["SILVER"], rod((44, 100, 502), (214, 100, 628), 10), "metal"))
    P.append(K.part("Handbrake_grip", "controls", 3, C["LIME"], rod((152, 100, 588), (232, 100, 644), 19), "plastic"))


def codriver(K, C, P):
    """コドライバー用: 足置き、ノートを載せる台とノート、インターカム、ペンライト。消火器は仕切り壁の右の足元に立てる"""
    P.append(K.part("Codriver_footrest", "controls", 3, C["SILVER"], uni(box(-4, 4, -60, 60, -70, 70).rotate(V((0, 0, 0)), V((0, 1, 0)), 22).translate((606, -470, 540)), rod((624, -470, 566), (686, -470, 696), 9)), "metal"))     # 足置きの棒は防火壁の内張りまで届く
    P.append(K.part("Codriver_note_tray", "dash", 3, C["DARK"], uni(box(462, 546, -430, -170, 888, 900).rotate(V((504, 0, 894)), V((504, 1, 894)), 12), box(540, 590, -300, -280, 892, 912))))   # 腕でダッシュの面に固定する
    P.append(K.part("Codriver_notes", "trim", 3, C["WHITE"], box(468, 540, -412, -188, 900, 914).rotate(V((504, 0, 894)), V((504, 1, 894)), 12), "plastic"))
    P.append(K.part("Codriver_penlight", "codriver", 3, C["LIME"], rod((474, -205, 922), (524, -205, 930), 9), "metal"))
    P.append(K.part("Codriver_intercom", "electronics", 3, C["DARK"], box(436, 502, -110, -44, 596, 694)))          # シフトレバー（Y 33〜87）とハンドブレーキの右。レバーが動く範囲に入らない
    P.append(K.part("Codriver_intercom_knob", "electronics", 3, C["LIME"], rod((436, -93, 650), (422, -93, 650), 15), "plastic"))     # 本体の左の面（X=436）から出る
    # 消火器はボトル（半径44）を2つの環（内半径44）ではさみ、板で仕切り壁の内張り（X=-387）に受ける。メインフープの右の脚（X=-320, Y -790..-735）から離して内側に置く（3巡目）
    bot = uni(disc_z(-326, -654, 396, 660, 44), disc_z(-326, -654, 660, 690, 20))
    P.append(K.part("Extinguisher_bottle", "safety", 3, C["LIME"], bot, "paint"))
    P.append(K.part("Extinguisher_bracket", "safety", 3, C["DARK"], uni(*[disc_z(-326, -654, z0, z1, 58).cut(disc_z(-326, -654, z0 - 1, z1 + 1, 44)) for z0, z1 in ((400, 430), (560, 590))], box(-357, -308, -620, -575, 400, 430), box(-357, -308, -620, -575, 560, 590), box(-387, -356, -600, -540, 400, 590)).cut(bot), "metal"))
    P.append(K.part("Extinguisher_hose", "safety", 3, C["BLACK"], uni(rod((-326, -654, 676), (-326, -620, 704), 8), rod((-326, -620, 704), (-326, -660, 752), 8)), "rubber"))


def mirrors(K, C, P):
    """ルームミラー（ウインドシールド上部のケージの棒に吊るす）と、ドアの前上に低く付けたドアミラー左右"""
    P.append(K.part("Mirror_room", "trim", 4, C["DARK"], box(300, 328, -132, 132, 1162, 1216).edges("|Y").fillet(10)))
    P.append(K.part("Mirror_room_glass", "trim", 4, C["SILVER"], box(294, 301, -122, 122, 1170, 1208), "metal"))
    P.append(K.part("Mirror_room_stalk", "trim", 4, C["DARK"], rod((314, 0, 1214), (326, 0, 1230), 7)))
    for s, tag, grp in ((1, "L", "door_L"), (-1, "R", "door_R")):
        f = (lambda q: q) if s > 0 else (lambda q: q.mirror("XZ"))
        head = uni(box(600, 720, 880, 970, 962, 1046).edges("|X").fillet(26), rod((630, 850, 940), (652, 900, 980), 13), box(606, 666, 826, 862, 914, 960))   # ドアの前上（窓の下）の台。台の下部はドアの外板に入り込む
        P.append(K.part("Mirror_door_" + tag, grp, 4, C["LIME"], f(head), "paint"))
        P.append(K.part("Mirror_door_glass_" + tag, grp, 4, C["SILVER"], f(box(594, 602, 890, 960, 970, 1038)), "metal"))


def door_trims(K, C, P):
    """ドア内張り左右。外板の内側の面に沿った薄板と、肘掛けと引き手。ドアと一緒に動くのでグループは door_L / door_R"""
    door, win = PL.door_polys()
    # 側壁の内面は前端（Aピラーの付け根）ほど車体の内側へ寄る（Y≈670）ので、角柱は Y=600 から取る。Y=690 からにしていたら前端の内張りがなかった
    card = B.ring_lower(-446., 702., 22.5, 28.).intersect(prism_xz([(-440, 362), (700, 362)] + [(x, B.belt(x) - 9.) for x in np.linspace(700., -440., 12)], 600., 1000.).val())   # 側壁の部分だけ（ウエストの天板は含めない）
    for s, tag, grp in ((1, "L", "door_L"), (-1, "R", "door_R")):
        f = (lambda q: q) if s > 0 else (lambda q: q.mirror("XZ"))
        P.append(K.part("Door_trim_" + tag, grp, 3, C["DARK"], cq.Workplane(obj=f(card)), "fabric"))
        # 窓のわくの内面は carpanel の Door_frame_trim_*（わくの固体を厚みで分けた内側の5 mm）が覆う。ここで薄い層から作っていた Door_inner_* は演算が壊れて
        # ほとんど空だった（2巡目の検査で見つかった）ので作らない
        arm = box(-280, 80, 756, 840, 660, 700).edges("|X").fillet(12)           # 外端はドアの内張り（Y≈836〜841）に入り込む
        P.append(K.part("Door_trim_armrest_" + tag, grp, 3, C["GRAPH"], f(arm), "fabric"))
        pull = uni(rod((-30, 790, 760), (70, 790, 760), 9), rod((-30, 790, 760), (-44, 840, 690), 9), rod((70, 790, 760), (56, 840, 690), 9))
        P.append(K.part("Door_trim_pull_" + tag, grp, 3, C["LIME"], f(pull), "plastic"))


def layer(a, b, d=22., t=5.):
    """上部の外板（ガラス面・ルーフ）の内側に張る厚さ t の層。断面間を直線で結んだロフトで作る
    （なめらかなロフトで作ると、薄い層を窓の形で切り抜くときに演算が壊れることがあった）"""
    f = lambda x, dd: B.coarse(B.offset(B.d_glass(x, 60.), dd), (2, 8, 6))
    return loft_half(B.stations(a, b), lambda x: f(x, d), True).val().cut(loft_half(B.stations(a - 40., b + 40.), lambda x: f(x, d + t), True).val())


def liner(K, C, P):
    """車内の内張り。外板の内面がすみれ色に見えないように、床・壁・防火壁・後仕切り壁・カウルの壁・窓の下の壁・ピラー・
    ルーフの裏を厚さ3 mmの暗い色の薄板で覆う。ルーフの裏はルーフパネルと同じグループなので、外装を外した図では
    ルーフと一緒に消えて内装が見える"""
    def put(n, g, sh, st=3): P.append(K.part(n, g, st, C["DARK"], cq.Workplane(obj=sh), "fabric"))
    door, win = PL.door_polys(); qp = PL.quarter_poly()
    Dx = prism_xz(shrink(door, -3.), 300., 1000.).val()
    tools = [Dx, Dx.mirror("XZ"), prism_xz(qp, -1000., 1000.).val()]
    # 客室の内張りは床の部分だけにする（Z 345 以下）。側壁はドア開口なのでドアの内張りが覆い、ピラーと窓の下の壁は up（Roof_headliner）が覆う。
    # ウエストの天板の裏に水平な板ができて運転席の視界をふさいていた（3巡目の差し戻し）ので、Z 345 より上は箱で切り落とす。
    # 両端は仕切り壁・防火壁の内張り（3 mm）の手前で止めて、内張りどうしが重ならないようにする
    low, _ = B.shell_between(B.X_BULK + 3., B.X_FW - 3., 22., B.X_BULK, B.X_WS - 24., 22.)
    up = layer(B.X_BULK, B.X_WS - 24.)                                  # ルーフの裏・ピラー・窓の下の壁
    up = up.intersect(B.belt_clip(-30., True))
    low = low.intersect(box(-2000, 2000, -1000, 1000, -100, 345.).val())
    for t in tools:
        up = up.cut(t)
    for t in (PL.pl(PL.WS_PLAN), PL.pl(PL.RW_PLAN)):
        up = up.cut(t)
    for y in (A.Y_PROP, A.Y_EXH):                                               # トンネル（推進軸・排気）の場所は開ける
        low = low.cut(box(-2000, 2000, y - 76, y + 76, 299, 500).val())
    put("Cabin_liner", "trim", low)
    assert max(s.BoundingBox().zmax for s in low.Solids()) <= 345.5, "客室の内張りに床より上の部分が残っている"
    put("Roof_headliner", "roof", up)
    put("Firewall_liner", "trim", B.cap_plate(B.X_FW - 3., B.X_FW).cut(*[disc_x(y, z, B.X_FW - 20., B.X_FW + 20., PL.R_HOLE) for y, z in PL.HOLE_PROP], *[disc_x(y, z, B.X_FW - 20., B.X_FW + 20., 13.) for y, z in PL.HOLE_PEDAL], *[disc_x(y, z, B.X_FW - 20., B.X_FW + 20., 10.) for y, z in PL.HOLE_SHIFT], *[disc_x(y, z, B.X_FW - 20., B.X_FW + 20., PL.R_HOLE_STEER) for y, z in PL.HOLE_STEER]))
    put("Bulkhead_liner", "trim", B.cap_plate(B.X_BULK, B.X_BULK + 3.).cut(*[disc_x(y, z, B.X_BULK - 20., B.X_BULK + 23., PL.R_HOLE) for y, z in PL.HOLE_PROP_BULK]))
    put("Bulkhead_upper_liner", "trim", B.loft_glass(B.X_BULK - 3., B.X_BULK, 22., 60.))              # 仕切り壁の車内側の面のうち、ウエストラインより上（シートの頭の後ろ）。壁の固まりの中に埋まるので、外板の方をこの形で切り欠く（fit.py）
    # 荷室（燃料室・スペアタイヤの室）の内張り: 側壁とタイヤハウスの壁、リアガラスとDピラーの裏、テールゲートの内面、仕切り壁の荷室側の面
    rlo, _ = B.shell_between(-1975., B.X_BULK - 30., 22., B.X_GT + 24., B.X_BULK - 30., 22.)
    rlo = rlo.intersect(box(-2000, -410, -1000, 1000, 440, 2000).val()).intersect(B.belt_clip(-26., False, -1975., B.X_BULK - 30.))
    rlo = rlo.cut(box(-2000, -1538, -700, 700, 400, 2000).val())                              # テールゲートが占める所は開ける
    rup = layer(B.X_GT + 24., B.X_BULK - 30.).intersect(B.belt_clip(-30., True, B.X_GT + 24., B.X_BULK - 30.))
    for t in (prism_xz(qp, -1000., 1000.).val(), prism_xz(qp, -1000., 1000.).val().mirror("XZ"), PL.pl(PL.RW_PLAN)): rup = rup.cut(t)
    put("Rear_liner", "trim", rlo.cut(B.arches(), PL.FUEL_REC))      # 給油口の窪み（給油口とフィラーの首が入る）には穴を開ける
    put("Rear_headliner", "roof", rup)
    put("Bulkhead_rear_liner", "trim", B.cap_plate(B.X_BULK - 36., B.X_BULK - 33.).cut(*[disc_x(y, z, B.X_BULK - 60., B.X_BULK - 10., PL.R_HOLE) for y, z in PL.HOLE_PROP_BULK]))   # 推進軸と排気が通る穴（壁と同じ半径64）
    put("Bulkhead_rear_upper_liner", "trim", B.loft_glass(B.X_BULK - 36., B.X_BULK - 33., 22., 60.))
    tg = B.loft_lower(-1976., B.X_GT + 26., 22.).cut(B.loft_lower(-1986., B.X_GT + 36., 25.)).intersect(box(-2010, -1530, -682, 682, 640, 2000).val())
    P.append(K.part("Tailgate_trim", "trunk", 4, C["DARK"], cq.Workplane(obj=tg.cut(PL.PLATE_REC)), "fabric"))
    P.append(K.part("Codriver_grabhandle", "codriver", 3, C["SILVER"], uni(rod((590, -540, 930), (590, -400, 930), 13), rod((590, -540, 916), (590, -540, 930), 9), rod((590, -400, 916), (590, -400, 930), 9)), "metal"))   # コドライバーがつかむダッシュ右上の握り棒


def electronics(K, C, P):
    """ECU・ヒューズボックスを防火壁の右端の高い所（水がかからない所）に置く"""
    P.append(K.part("Electronics_tray", "chassis", 1, C["DARK"], box(728, 800, -492, -286, 712, 722), "plastic"))
    P.append(K.part("Ecu", "electronics", 1, C["DARK"], box(736, 792, -462, -300, 722, 812), "plastic"))     # 右端は Y=-462（右の前塔の天板の縁の手前）
    P.append(K.part("Fusebox", "electronics", 1, C["DARK"], box(736, 788, -476, -366, 626, 714), "plastic"))


GROUPS = dict(liner=liner, electronics=electronics,
             seats=lambda K, C, P: [seat(K, C, P, s, t) for s, t in ((1, "L"), (-1, "R"))],
             harness=lambda K, C, P: [harness(K, C, P, s, t) for s, t in ((1, "L"), (-1, "R"))],
             cage=cage, dash=dash, switches=switches, steering=steering, pedals=pedals, levers=levers,
             codriver=codriver, mirrors=mirrors, door_trims=door_trims)


def all_parts(K, C, P, on=None):
    """内装の全部品を部品リストに加える。on にグループ名のリストを渡すとそのグループだけを作る"""
    for name, fn in GROUPS.items():
        if on is None or name in on: fn(K, C, P)
