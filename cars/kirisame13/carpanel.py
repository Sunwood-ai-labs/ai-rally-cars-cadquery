"""carpanel: 貝殻（carbody.shell）から切り出す外板のパネル（2巡目）。
ボディ、左右の脱着式フェンダー、左右のドアとドアガラス、クォーターガラス、ウインドシールド、ルーフ、ボンネット、
前後のバンパー、テールゲート、リアガラス、窓の枠。ゼッケン・帯・ボンネットの線も外板と同じ面から同じ厚みで切り出す。
パネルの境目は 3 mm ずつ内側に寄せて、暗い線が見えるようにする"""
import numpy as np, cadquery as cq
from carutil import V, box, rod as _rod, uni as _uni, disc_x as _dx, prism_xz, prism_xy, shrink, bop
pl = lambda poly, g=0.: prism_xy(shrink(poly, g), -1000., 2000.).val()                  # 平面形の角柱（g で内側に寄せる）
rod = lambda *a, **k: _rod(*a, **k).val()          # このファイルでは Shape だけを扱う（Workplane が混ざると演算で落ちるため）
uni = lambda *a, **k: _uni(*a, **k).val()
disc_x = lambda *a, **k: _dx(*a, **k).val()
import carlay as A
import carbody as B

ZWIN_TOP = 1253.                                   # 側窓の上端（ルーフふち 1337 より80 mm下）
ZDOOR0 = 340.                                      # ドアの下端
X_DOOR_F, X_DOOR_R = 740., -470.                   # ドアの前端（防火壁のすぐ後ろ）・後端                   # ドアの前端（下）・後端
X_BPL0 = -536.                                     # Bピラーの前縁
GAP = 3.
X_NOSE = 1953.                                     # ボンネットの前端。前面はここから上へ後ろへ下がる
NOSE = [(X_NOSE, 706.), (2010., 460.), (2300., 460.), (2300., 1000.), (X_NOSE, 1000.)]      # 前面の傾き（上ほど後ろ）
X_BUMP_F, Z_BUMP_F = 1900., 610.                   # 前バンパーの境目
X_BUMP_R, Z_BUMP_R = -1880., 625.                  # 後バンパーの境目
Y_TAIL = 690.                                      # テールゲートの半幅
WS_PLAN = [(690., -600.), (690., 600.), (352., 578.), (352., -578.)]                         # ウインドシールドの範囲（平面形）。後端はカウル、前端はヘッダー
RW_PLAN = [(-1483., -600.), (-1483., 600.), (-1162., 578.), (-1162., -578.)]                 # リアガラスの範囲（平面形）。後端はテールゲートの上の枠
TAILG = [(-1540., 625.), (-2200., 625.), (-2200., 1400.), (-1540., 1400.)]                # テールゲートの範囲
BUMPER_F = [(X_BUMP_F, 250.), (2300., 250.), (2300., Z_BUMP_F), (X_BUMP_F, Z_BUMP_F)]
BUMPER_R = [(X_BUMP_R, 250.), (-2300., 250.), (-2300., Z_BUMP_R), (X_BUMP_R, Z_BUMP_R)]
X_ROOF_F, X_ROOF_R = 245., -1110.                  # ルーフパネルの前後端

# ---- 前面の開口・窪み（外板を挖る。灯火類は carext が中に入れる）----
GRILLE_REC = [box(1958, 2010, -525, 525, 622, 692).val()]                                    # 上段のグリル（ラジエターへの吸気口）
LAMP_REC = [box(1960, 2010, 548, 812, 610, 698).val(), box(1960, 2010, -812, -548, 610, 698).val()]   # ヘッドランプ
INTAKE_REC = box(1942, 2010, -454, 454, 428, 602).val()                                     # 下段の開口（インタークーラー）
FOG_REC = [box(1980, 2010, 598, 702, 508, 598).val(), box(1980, 2010, -702, -598, 508, 598).val()]
FUEL_REC = cq.Solid.makeCylinder(44., 135., V((-850., -920., 850.)), V((0, 1, 0)))         # 給油口の窪み（右のクォーター）
PLATE_REC = box(-2012, -1988, -180, 180, 770, 900).val()
HOLE_SHIFT = [(36., 404.), (84., 404.)]                                            # シフトケーブルが防火壁を通る穴（半径10）
HOLE_STEER = [(406., 740.)]                                                       # ステアリングのコラムとピニオン軸の継手が防火壁を通る穴（半径68。継手は半径30、コラムの端は傾き、ピニオン軸は X=730 で Y 411・Z 714 まで下がる。3巡目で広げた。以前の半径38では軸が防火壁を貫いていた）
HOLE_PEDAL = [(A.Y_DRV, 576.), (470., 576.)]                                           # ブレーキ・クラッチのマスターシリンダのロッドが防火壁を通る穴（半径13）
HOLE_PROP_BULK = [(A.Y_PROP, 323.), (A.Y_EXH, 334.)]                                   # 仕切り壁（X=-390）を通る穴。後ろの推進軸は中央支承（Z=318）から後デフ（Z=350）へ向かって上がるので、壁の所では Z=323
HOLE_PROP = [(A.Y_PROP, 340.), (A.Y_EXH, 334.)]                                           # 推進軸と排気が壁を通る穴（半径52）


def floor_tools():
    """床の下を開ける道具: 機関室と荷室の底の外板（駆動系と排気は床面より下まで下がっているので、スキッドプレートが底になる）、
    客室の床のうち推進軸と排気のトンネルの場所"""
    def slab(a, b, y, top):
        """X が a..b、|y| ≤ y の範囲で、外板の底の面から 60 mm までの層。空洞の面（22 mm）と面が重ならないように厚く取り、下は箱で足す"""
        return uni(box(a, b, -y, y, 200, 322).val(), B.loft_lower(a, b).cut(B.loft_lower(a, b, 60.)).intersect(box(a, b, -y, y, 250, top).val()))
    return [slab(A.X_FW + 40., 1955., 700, 420.), slab(-1966., A.X_BULK - 30., 620, 400.),
            box(A.X_BULK - 2., A.X_FW + 2., A.Y_PROP - 78, A.Y_PROP + 78, 250, 400.).val(), box(A.X_BULK - 2., A.X_FW + 2., A.Y_EXH - 78, A.Y_EXH + 78, 250, 400.).val()]


FLOOR_OPEN = floor_tools()
R_HOLE = 64.                                                                                   # 推進軸・排気が壁を通る穴の半径（触媒の半径58より大きく）
R_HOLE_STEER = 68.                                                                             # ステアリングの軸が防火壁を通る穴の半径


def fender_slots():
    """脱着フェンダーのルーバー（斜めの穴3つ）。左側の形"""
    return [box(x - 19, x + 19, 700, 1000, 700, 1000).rotate(V((x, 900, 825)), V((x, 901, 825)), 34.).val() for x in (884, 946, 1008)]


def hood_slots():
    """ボンネットの後端の熱逃がしの穴（4つ）"""
    return [box(843, 893, y - 32, y + 32, 700, 1000).val() for y in (-325, -215, 215, 325)]


def x_ws(z):
    """ウインドシールド開口の側辺の X（高さ z）"""
    return 693. - (z - 905.) * .893


def rail(x, m=0.):
    """側面のガラス面の上端（ルーフふち）の高さから m を引いた高さ。前の方（Aピラーの付け根）では屋根が低いので、
    ドアや窓の上の辺は水平にせずこの線より下に収める"""
    g = B.gpar(x); return g["zt"] - g["crown"] - m


RAIL_XS = (737, 715, 690, 665, 640, 620, 600, 574, 550, 530, 500, 470, 440, 409, 380, 350, 325, 300, 270, 235, 190, 130, 60, 0)


def door_polys():
    """左ドアの外形と窓の外形（XZ平面の多角形）。ドアの前端は鉛直（X=740）。上の辺は屋根のふち（レール）より30 mm下をたどり、
    後ろでは水平になる。窓の前縁と上の辺は同じレールより80 mm下（ドアのわくの幅50 mm）"""
    top = [(x, rail(x, 30.)) for x in RAIL_XS]
    door = [(X_DOOR_F, ZDOOR0), (X_DOOR_F, top[0][1] + (X_DOOR_F - top[0][0]) * .1)] + top[1:] + [(X_DOOR_R, top[-1][1]), (X_DOOR_R, ZDOOR0)]
    win_top = min(rail(x, 80.) for x in (0, 60, 130, 190)) - 2.
    cross = lambda f, a, b: [a := (a + b) / 2 if (f(a) + f(b)) / 2 > 0 else (b := (a + b) / 2) for _ in range(40)][-1] if False else None
    def root(f, a, b):                                           # f(a) と f(b) が異符号のとき、f=0 の x を二分法（40回）で求める
        fa = f(a)
        for _ in range(40):
            m = (a + b) / 2; fm = f(m)
            if (fm > 0) == (fa > 0): a, fa = m, fm
            else: b = m
        return (a + b) / 2
    g = lambda x: rail(x, 80.) - (B.belt(x) + 12.)
    x0 = root(g, 737., 300.)                                     # 窓の下前端: レール−80 がウエストライン+12 と交わる所
    xt = root(lambda x: rail(x, 80.) - win_top, 60., 400.)       # 窓の上前端: レール−80 が窓の上端と交わる所
    front = [(x0, B.belt(x0) + 12.)] + [(x, rail(x, 80.)) for x in RAIL_XS if xt + 20. < x < x0 - 20.] + [(xt, win_top)]
    win = front + [(X_DOOR_R + 56., win_top), (X_DOOR_R + 56., B.belt(X_DOOR_R + 56.) + 12.)]
    return door, win


def quarter_poly():
    """後ろ側のクォーターウィンドウの外形（Dピラーに沿って傾く）"""
    top = min(rail(x, 80.) for x in (0, 60, 130, 190)) - 2.
    return [(X_BPL0 - 14., B.belt(X_BPL0 - 14.) + 12.), (X_BPL0 - 14., top), (-1105., top), (-1300., B.belt(-1300.) + 12.)]


def livery_regions():
    """外板に施すライバリーの範囲（XZ・XY平面のかたまり）。左側（+Y）の形だけ作り、右側は鏡映して使う"""
    sill = box(-795, 795, 780, 1000, 292, 338).val()                                       # ロッカーから下の銀の帯
    streak = prism_xz([(-620, 392), (-470, 392), (-1160, 985), (-1310, 985)], 700., 1000.).val()   # リアクォーターの斜めのライムの帯
    num = prism_xz(B.circle_poly(-40, 660, 190), 700., 1000.).val()
    text = cq.Workplane("XZ").text("13", 300, 500, fontPath="C:/Windows/Fonts/arialbd.ttf").translate((0, 900, 0)).val().translate(V((-45.5, 0, 653)))
    stripe = uni(box(800, 1950, 70, 175, 600, 1000).val(), box(800, 1950, -175, -70, 600, 1000).val())
    tail = box(-2010, -1970, -640, 640, 975, 1000).val()                                     # テールゲートの横のライムの線
    return dict(sill=sill, streak=streak, number=num.cut(text), hood_stripe=stripe, tail_stripe=tail)


def bx(p, g):
    """XZ多角形の角柱を g だけ外側へ広げる（または g<0 で内側へ）"""
    return prism_xz(shrink(p, -g), -1500., 1500.).val()


def fender_region(g, depth):
    """脱着フェンダーの領域: ボンネットの端より外側で、外板の表面から depth mm までの層。g>0 で境目の内側に寄せる。
    外板と同じ面を使わず、外側へ十分に出した領域から内側の形を引いて作る（面が重なると演算が壊れるため）"""
    x0, x1 = X_DOOR_F + 2. + g, X_BUMP_F - g
    reg = prism_xy(B.plan_edge(-g), -1000., 1000.).val().intersect(box(x0, x1, -1000, 1000, 200, 1400).val())
    return reg.cut(B.loft_lower(x0 - 12., x1 + 12., depth))


def cut_all(src, steps):
    """外板 src から複数の道具を切り落とす。一度に引いてから、どの道具も残った外板と共通部分がないか（全部切り落とされたか）を確かめる。
    まとめて引くと失敗した道具が黙って無視されることがあったので、確認は必須。1個でも残っていたら、1個ずつ引いて1個ごとに体積が減ったか確かめる"""
    try:
        body = bop(src, "cut", *[t for _, t in steps])
        bad = [name for name, t in steps if bop(t, "intersect", body).Volume() > 1.]
        if not bad and body.isValid(): return body
    except Exception as e: bad = [f"演算に失敗: {type(e).__name__} {e}"]
    print("外板からの一括の切り落としで確認が通らなかったので、1個ずつ切り直す:", bad[:6], flush=True)
    body = src
    for name, t in steps:
        v0 = body.Volume(); body = bop(body, "cut", t)
        assert body.Volume() < v0 - 1., f"外板から {name} を切り落とせなかった"
    return body


def panels(K, C, P):
    """貝殻から外板のパネルを切り出して部品リストに加える"""
    def add(n, g, c, sh, m="paint", st=4, optional=False):
        """部品を加える。形が空・無効のときは、optional でなければエラーにする（演算が黙って空を返して部品が消えていたことがあった。
        ドアの窓の枠 `Door_glass_trim_*` がそれで3回 checkpoint から消えていた）"""
        ok = sh is not None and sh.Volume() > 1. and sh.isValid()
        if not ok:
            assert optional, f"外板の部品 {n} が作れなかった（形が空か無効）"
            return
        P.append(K.part(n, g, st, C[c], cq.Workplane(obj=sh), m))
    S = B.shell()
    door, win = door_polys(); qp = quarter_poly()
    xr = lambda a, b: box(a, b, -1500, 1500, -500, 2500).val()
    part_x = ((-480., A.X_BULK - 33.), (A.X_BULK + 3., 683.), (X_DOOR_F - GAP, 760.))        # ドアの範囲。防火壁（690〜730）と仕切り壁（−420〜−390）を避けて3つに分ける
    open_x = ((-480., A.X_BULK - 36.), (A.X_BULK + 6., 686.), (734., 760.))
    Ds = [prism_xz(shrink(door, GAP), 300., 1000.).val().intersect(xr(*r)) for r in part_x]
    Dxs = [prism_xz(shrink(door, -GAP), 300., 1000.).val().intersect(xr(*r)) for r in open_x]
    Wf = prism_xz(win, -100., 1000.).val(); Wi = prism_xz(shrink(win, 24.), -100., 1000.).val()
    Qf = prism_xz(qp, -100., 1000.).val(); Qi = prism_xz(shrink(qp, 24.), -100., 1000.).val()
    # 前後のガラスの開口・ガラス・枠: 風防の面は上へ行くほど平坦になるので、直線の角柱では無理がある。面に沿った薄い層（arch）を平面形で切り出す
    wsX = B.arch(240., 698., -6., 30.).intersect(pl(WS_PLAN)); wsG = B.arch(240., 698., 12., 22.).intersect(pl(WS_PLAN, 12.))
    wsT = B.arch(240., 698., -0.9, 24.).intersect(pl(WS_PLAN).cut(pl(WS_PLAN, 12.)))
    rwX = B.arch(-1538., -1140., -6., 30.).intersect(pl(RW_PLAN)); rwG = B.arch(-1538., -1140., 12., 22.).intersect(pl(RW_PLAN, 12.))
    rwT = B.arch(-1538., -1140., -0.9, 24.).intersect(pl(RW_PLAN).cut(pl(RW_PLAN, 12.)))
    Tx = prism_xz(shrink(TAILG, -GAP), -Y_TAIL - GAP, Y_TAIL + GAP).val()
    roofX = box(X_ROOF_R - GAP, X_ROOF_F + GAP, -1000, 1000, 1290., 1700.).val()
    fenderX = fender_region(-GAP, 30.); hoodX = B.hood_solid(-GAP); nose = prism_xz(NOSE, -1500., 1500.).val()
    bumpF = bx(BUMPER_F, -GAP); bumpR = bx(BUMPER_R, -GAP)
    # 外板から一度に切り落とすもの: 傾いた鼻、ドアとクォーターウィンドウの開口、前後のガラスの開口、テールゲート、ルーフ、ボンネット、
    # バンパー、フェンダー、前面の開口、給油口、推進軸と排気が防火壁・仕切り壁を通る穴
    steps = [("nose", nose), ("quarter", Qf), ("quarter_R", Qf.mirror("XZ")), ("ws", wsX), ("rw", rwX), ("tailgate", Tx),
             ("roof", roofX), ("hood", hoodX), ("bumpF", bumpF), ("bumpR", bumpR), ("fender", fenderX), ("fender_R", fenderX.mirror("XZ")),
             ("grille", GRILLE_REC[0]), ("lampL", LAMP_REC[0]), ("lampR", LAMP_REC[1]), ("fuel", FUEL_REC)]
    steps += [("floor", t) for t in FLOOR_OPEN] + [("hole", disc_x(y, z, 668., 752., R_HOLE)) for y, z in HOLE_PROP] + [("hole", disc_x(y, z, 668., 752., 13.)) for y, z in HOLE_PEDAL] + [("hole", disc_x(y, z, 668., 752., 10.)) for y, z in HOLE_SHIFT] + [("hole", disc_x(y, z, 668., 752., R_HOLE_STEER)) for y, z in HOLE_STEER] + [("holeB", disc_x(y, z, -442., -368., R_HOLE)) for y, z in HOLE_PROP_BULK]
    steps += [("doorX%d" % i, t) for i, t in enumerate(Dxs)] + [("doorXR%d" % i, t.mirror("XZ")) for i, t in enumerate(Dxs)]
    body = S
    body = cut_all(S, steps)
    assert body.isValid() and body.Volume() > 1.0e8, "外板の切り出しに失敗した"
    # 前後のガラス開口の左右のふちの切口（外板の厚み22 mmの面）を暗い色にする: 開口の左右の辺に沿って外側へ2 mmの帯を外板から切り分ける。
    # 車内からAピラー・Dピラーの風防側の面がすみれ色の細い線に見えていた。帯は左右の辺だけ（|Y|≥570、Z≥900）にする。
    # 開口の一周全部にすると、カウルとヘッダーに2 mmの細い切れ目が入って、外板に細いかすができた
    edges = []
    for name, plan in (("ws", WS_PLAN), ("rw", RW_PLAN)):
        ring = bop(bop(pl(plan, -2.), "cut", pl(plan, .5)), "intersect", box(-3000, 3000, 570, 3000, 900, 2500).val(), box(-3000, 3000, -3000, -570, 900, 2500).val())
        e = bop(body, "intersect", ring); assert e.Volume() > 1., "ガラス開口のふちの帯 " + name
        body = bop(body, "cut", ring); edges.append((name, e))
    L = livery_regions()
    # ライバリーは外板に貼る薄板ではなく、外板と同じ面・同じ厚みの部品として切り出す（薄板だと、描画時に面を三角形に分ける誤差で外板に埋もれて途切れるため）
    base, liv = body, []
    for n, q in (("Livery_sill", L["sill"]), ("Livery_streak", L["streak"])):
        for s_, tag in zip((1, -1), ("L", "R")):
            liv.append((n + "_" + tag, base.intersect(q if s_ > 0 else q.mirror("XZ"))))
        base = base.cut(q, q.mirror("XZ"))
    low = box(-3000, 3000, -3000, 3000, -500, 640.).val()            # 外板は下（Z<640）と上に分ける。重さの表で重心の高さを正しく出すため
    add("Body_upper", "body", "VIOLET", base.cut(low)); add("Body_lower", "body", "VIOLET", base.intersect(low))
    for name, e in edges: add("Body_edge_" + name, "body", "DARK", e, "plastic")
    for n, q in liv: add(n, "livery", "SILVER" if "sill" in n else "LIME", q, "metal" if "sill" in n else "paint", 6)
    # ---- 脱着式の前フェンダー（蝶ナット4個。ルーバーの穴は carext の Slats が覆う）----
    fen = fender_region(GAP, 25.)
    fe = S.intersect(fen)
    for t in fender_slots(): fe = fe.cut(t)
    for tag in ("L", "R"): add("Fender_" + tag, "fender", "VIOLET", fe if tag == "L" else fe.mirror("XZ"))
    # ---- ドア（下の外板・すりの帯・窓のわく）、ドアガラスと枠、クォーターガラスと枠、Bピラー ----
    # 左側の形を一度だけ作って、右は鏡映にする（左右で同じ演算を2回やっていた）。ゼッケンの丸札だけは左右で数字の向きが違うので側ごとに切り出す
    # 窓のわくの内側の面（Aピラーの帯・窓の上の帯・窓の下のすり）を内張りで覆う。薄い層をドアの外形の角柱で切り出すと演算が空を返すことがあるので、
    # 代わりにわくの固体を厚みの方向で分ける: 客室側の内面（外板の内側の面から5 mm）を暗い色の部品 `Door_frame_trim_*` にする
    V17 = B.loft_half(B.stations(X_DOOR_R - 60., 698.), lambda x: B.coarse(B.offset(B.d_glass(x, 60.), 17.), (2, 8, 6))).val()
    V22 = B.loft_half(B.stations(-430., 640.), lambda x: B.coarse(B.offset(B.d_glass(x, 60.), 22.), (2, 8, 6))).val()      # 上部の外板の内側の空間（ドアの窓のX範囲）。これを引くと外板の厚みの部分だけが残る
    d0 = S.intersect(cq.Compound.makeCompound(Ds)).cut(Wf)
    # ドアはウエストラインに沿って3つに分ける（高さ一定の線で分けると、ウエストラインが低い前端ですみれ色の帯が残った）:
    # わく（ウエストラインより12 mm上。実車では外板と別の部品）・すりの帯（同 18〜12 mm下。暗い色のモール）・下の外板
    frs = bop(d0, "intersect", B.belt_clip(-12., True)); lowb = bop(frs, "cut", B.belt_clip(-8., True))
    # わくの外周（ドアの外形から14 mm以内）の帯も全厚みを暗くする。ルーフふちに沿うわくの上端の切口（外板の厚み22 mmの面）が、車内からすみれ色の細い線に見えていた
    topb = bop(frs, "cut", prism_xz(shrink(door, 17.), 300., 1000.).val())
    inner = bop(bop(bop(frs, "intersect", V17), "cut", lowb), "cut", topb)
    frame_trim = cq.Compound.makeCompound(inner.Solids() + lowb.Solids() + topb.Solids())        # 内側の面（5 mm）・下端の帯（4 mm）・外周の帯（14 mm）
    frame_outer = bop(bop(bop(frs, "cut", V17), "cut", lowb), "cut", topb)
    rest = bop(d0, "cut", B.belt_clip(-12., True))
    belt = bop(rest, "intersect", B.belt_clip(-18., True)); below = bop(rest, "cut", B.belt_clip(-18., True))
    # ドアガラスと窓の枠: 枠は外板の厚み全体（22 mm）で、窓の開口の外周20 mmを埋める。薄い層を開口の角柱で切り出すと演算が空を返したので、貝殻そのものを
    # 開口の外周の帯で切り出す。ガラスは開口の端から20 mm内側からにする（枠の中に少し入り込むが、枠の固体の中なので見えない）。
    # 枠の帯の角柱は側壁の部分だけ（Y=560 から）にする。Y の下限を −100 にすると、窓の後端の帯が仕切り壁（Y ±860 の板）をも切り取って枠に入った。
    # 窓の外形を24 mmちょうど内側に寄せると、前下の鋭い角で点が折り返して多角形が自己交差し、演算が空を返す。20 mmにした
    glass = B.arch(X_DOOR_R - 60., 698.).intersect(prism_xz(shrink(win, 20.), 0., 1000.).val())
    ringd = bop(prism_xz(win, 560., 1000.).val(), "cut", prism_xz(shrink(win, 20.), 560., 1000.).val())
    gtrim = bop(bop(S, "intersect", ringd), "cut", V22)            # 窓の後端の帯は仕切り壁とかさなるので、外板の内面より内側（V22）を引く
    qglass = B.arch(-1380., X_BPL0).intersect(prism_xz(shrink(qp, 20.), 0., 1000.).val())
    ringq = bop(prism_xz(qp, 560., 1000.).val(), "cut", prism_xz(shrink(qp, 24.), 560., 1000.).val())
    qtrim = S.intersect(ringq)
    bptrim = B.arch(X_BPL0, X_DOOR_R + 60., -1., 6.).intersect(beltband(X_BPL0, X_DOOR_R + 60.)).intersect(box(X_BPL0, X_DOOR_R + 60., 560., 1000., -100., 2000.).val())
    for s, tag, grp in ((1., "L", "door_L"), (-1., "R", "door_R")):
        f = (lambda q: q) if s > 0 else (lambda q: q.mirror("XZ"))
        num = L["number"] if s < 0 else L["number"].mirror("YZ", (-40., 0., 0.))                  # ゼッケンの丸札（数字の部分はドア色のまま）。左右で数字の向きをそろえる
        add("Door_frame_trim_" + tag, grp, "DARK", f(frame_trim), "plastic")
        add("Door_frame_" + tag, grp, "VIOLET", f(frame_outer))
        add("Door_belt_trim_" + tag, grp, "DARK", f(belt), "plastic")
        add("Door_" + tag, grp, "VIOLET", f(below.cut(num)))
        add("Door_number_" + tag, grp, "LIME", f(below.intersect(num)), "paint", 6)
        add("Door_glass_" + tag, grp, "GLASS", f(glass), "glass")
        add("Door_glass_trim_" + tag, grp, "DARK", f(gtrim), "plastic")
        add("Quarter_glass_" + tag, "glass", "GLASS", f(qglass), "glass")
        add("Quarter_glass_trim_" + tag, "glass", "DARK", f(qtrim), "plastic")
        add("Bpillar_trim_" + tag, "body", "DARK", f(bptrim), "plastic", 4)
    # ---- ウインドシールド、ルーフ、ボンネット ----
    add("Windshield", "glass", "GLASS", wsG, "glass")
    add("Windshield_trim", "glass", "DARK", wsT, "plastic")
    add("Roof_panel", "roof", "SILVER", S.intersect(box(X_ROOF_R + GAP, X_ROOF_F - GAP, -1000, 1000, 1290. + GAP, 1700.).val()), "metal")
    hood = S.intersect(B.hood_solid(GAP)).cut(*hood_slots())
    add("Hood", "hood", "VIOLET", hood.cut(L["hood_stripe"]))
    add("Livery_hood", "hood", "LIME", hood.intersect(L["hood_stripe"]), "paint", 6)
    # ---- テールゲートとリアガラス ----
    tg = S.intersect(prism_xz(shrink(TAILG, GAP), -Y_TAIL + GAP, Y_TAIL - GAP).val()).cut(PLATE_REC)
    add("Tailgate", "trunk", "VIOLET", tg.cut(L["tail_stripe"]))
    add("Livery_tail", "trunk", "LIME", tg.intersect(L["tail_stripe"]), "paint", 6)
    add("Rear_glass", "trunk", "GLASS", rwG, "glass")
    add("Rear_glass_trim", "trunk", "DARK", rwT, "plastic")
    # ---- 前後のバンパー ----
    add("Bumper_front", "body", "VIOLET", S.intersect(prism_xz(shrink(BUMPER_F, GAP), -1500., 1500.).val()).cut(nose, INTAKE_REC, *FOG_REC), st=5)
    add("Bumper_rear", "body", "VIOLET", S.intersect(prism_xz(shrink(BUMPER_R, GAP), -1500., 1500.).val()).cut(disc_x(470., 333., -2015., -1870., 38.)), st=5)
    # ---- ドア開口のふちの黒い縁: 外板の切口（厚み22 mmの面）とドアとのすきま（3 mm）を黒のゴムで塞ぐ。外板とドアの両方に2.5 mmずつ重なる ----
    zone = prism_xz(shrink(door, -2.5), 560., 1000.).val().cut(prism_xz(shrink(door, 2.5), 560., 1000.).val())   # 側壁の部分だけ（カウルの天板と床の中央まで切らない）
    seal = S.intersect(zone).cut(*Ds)
    add("Aperture_seal_L", "body", "BLACK", seal, "rubber", 5); add("Aperture_seal_R", "body", "BLACK", seal.mirror("XZ"), "rubber", 5)
    # ---- ウィールアーチのふちの黒い縁: アーチの半径436に対して内側424〜外側458 の帯。外板の厚み（22 mm）を覆う。外板・フェンダーに入り込む分は fit.py でこの縁の方を切り欠く（見えている部分は変わらない）。
    # 内側の半径は、バンプ90 mmでタイヤの上端が届く 330+90+330=750 より4 mm大きい ----
    for xa, c in ((A.AF, "F"), (A.AR, "R")):
        lay = B.ring_lower(xa - 490., xa + 490., -14., 24.)
        ann = cq.Solid.makeCylinder(458., 420., V((xa, 620., A.TYRE_R)), V((0, 1, 0))).cut(cq.Solid.makeCylinder(424., 500., V((xa, 600., A.TYRE_R)), V((0, 1, 0))))
        q = lay.intersect(ann)
        add("Arch_trim_" + c + "L", "aero", "BLACK", q, "plastic", 5); add("Arch_trim_" + c + "R", "aero", "BLACK", q.mirror("XZ"), "plastic", 5)
    return P


def beltband(x0, x1):
    """ピラーの帯: ウエストラインより上から側窓の上端まで"""
    return box(x0, x1, -1000, 1000, 880, rail(-800., 25.)).val()                     # Bピラーの帯は窓の上端（レール−80）からレールの下まで
