"""carrun: タイヤ・ホイール・ブレーキとサスペンション（2巡目）。
ホイールは「中心が原点、軸がY、外側が+Y」の座標で1個作り、四隅へ移動（右側は鏡映）して使う。
足回りは前後ともダブルウィッシュボーン。背の高いアップライトの上端に上のボールジョイントを置き、上のアームはタイヤの上を通す。
コイルオーバーは下アームの後ろ（後輪は前）に付けた低いスプリング座から、車輪のすぐ後ろ（前）の塔へ倒して立てる。
タイヤを切って上下させても、アームもコイルオーバーもタイヤの動く範囲に入らない（ENGINEERING.md の A-5-8）"""
import numpy as np, cadquery as cq
from carutil import V, box, rod, uni, prism_xz
import carlay as A

R_TYRE, W_TYRE, Y_TYRE = A.TYRE_R, A.TYRE_HW, A.YW     # タイヤ半径・半幅・輪心の |Y|
R_RIM = A.R_RIM
PITCH = 32                                           # タイヤの溝のピッチ数（1周）
B_Z = A.TYRE_R


def _ring(r0, r1, y0, y1):
    return cq.Solid.makeCylinder(r1, y1 - y0, V((0, y0, 0)), V((0, 1, 0))).cut(cq.Solid.makeCylinder(r0, y1 - y0, V((0, y0, 0)), V((0, 1, 0))))


def _hex(r, y0, y1, x=0., z=0.):
    w = cq.Wire.makePolygon([V((x + r * np.cos(a), 0, z + r * np.sin(a))) for a in np.radians(np.linspace(0, 330, 6))] + [V((x + r, 0, z))])
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(w), V((0, y1 - y0, 0))).translate(V((0, y0, 0)))


def tyre(r=R_TYRE, w=W_TYRE):
    """溝付きタイヤ。外径660・幅200。4本の周溝と、肩まで切れ込む斜めの横溝で泥を落とす"""
    s = cq.Workplane(obj=cq.Solid.makeCylinder(r, w * 2, V((0, -w, 0)), V((0, 1, 0))))
    s = s.faces("|Y").edges("%CIRCLE").fillet(26.)
    t = s.val().cut(cq.Solid.makeCylinder(R_RIM + 6., w * 2 + 4, V((0, -w - 2, 0)), V((0, 1, 0))))
    tools = [_ring(r - 11., r + 2., y - 5.5, y + 5.5) for y in (-71., -25., 25., 71.)]        # 周溝
    ribs = ((0., 36.), (-48., 32.), (48., 32.))                                               # 横溝: (リブの中心Y, リブの幅)
    for i in range(PITCH):
        for j, (yc, wd) in enumerate(ribs):
            b = box(r - 11., r + 6., yc - wd / 2 - 26., yc + wd / 2 + 26., -3.5, 3.5).val()
            b = b.rotate(V((0, 0, 0)), V((1, 0, 0)), 20. if (i + j) % 2 == 0 else -20.)     # 斜めに倒す
            tools.append(b.rotate(V((0, 0, 0)), V((0, 1, 0)), 360. * (i + 0.37 * j) / PITCH))
    t = t.cut(*tools)                                                                         # 溝は一度に引く（1本ずつ引くと5倍時間がかかる）
    so = t.Solids()
    if len(so) > 1:                                                  # 溝の演算で残る数 mm3 のかす（32個）を除く
        keep = [s_ for s_ in so if s_.Volume() > 1.e3]; assert len(keep) == 1, (len(so), len(keep)); t = cq.Compound.makeCompound(keep)
    return t


def rim():
    """リム。銀のバレルと6本のスポーク、ライムのセンターキャップ、5個のナット"""
    barrel = _ring(R_RIM - 12., R_RIM, -70., 88.).fuse(_ring(R_RIM, R_RIM + 12., 82., 90.)).fuse(_ring(R_RIM, R_RIM + 8., -72., -66.))
    spokes = cq.Solid.makeCylinder(58., 24., V((0, 28., 0)), V((0, 1, 0)))
    for k in range(6):
        w1 = cq.Wire.makePolygon([V((44., 28., -21.)), V((44., 52., -21.)), V((44., 52., 21.)), V((44., 28., 21.)), V((44., 28., -21.))])
        w2 = cq.Wire.makePolygon([V((R_RIM - 4., 68., -15.)), V((R_RIM - 4., 84., -15.)), V((R_RIM - 4., 84., 15.)), V((R_RIM - 4., 68., 15.)), V((R_RIM - 4., 68., -15.))])
        spokes = spokes.fuse(cq.Solid.makeLoft([w1, w2], True).rotate(V((0, 0, 0)), V((0, 1, 0)), 360. * k / 6))
    cap = cq.Solid.makeCylinder(30., 8., V((0, 52., 0)), V((0, 1, 0)))
    nuts = None
    for k in range(5):
        n = _hex(7.5, 52., 62., 42. * np.cos(np.radians(72 * k + 18)), 42. * np.sin(np.radians(72 * k + 18))); nuts = n if nuts is None else nuts.fuse(n)
    return barrel, spokes, cap, nuts


def brake():
    """ブレーキディスク（径344）とライム色のキャリパー。ハブの筒（半径70）は駆動軸の先端を受ける"""
    # 摩擦環（半径78〜172）・ハブの板（半径52〜80）・ハブの筒（半径70）は重なって1つの固体につながる（以前は摩擦環と筒の間に8 mmの隙間があった）。
    # ハブの筒はタイヤの内側の面と同じ高さから始まり、駆動軸の先端が中に入る
    disc = _ring(78., 172., -92., -64.).fuse(_ring(52., 80., -92., -76.)).fuse(cq.Solid.makeCylinder(70., 36., V((0, -100, 0)), V((0, 1, 0))))
    # キャリパー: 摩擦環の後ろ上の縁を挟む。外側は半径202まで（リムのバレルの内半径206に届かない）。ディスクの通る溝（摩擦環の形）を掘る（3巡目。以前は摩擦環に4割埋まっていた）
    cal = box(-180., -118., -98., -56., 54., 92.).val().cut(disc)
    return disc, cal


_LOCAL = {}                                                   # 1輪分の形を作り置き（四隅へは複製して移動）


def local():
    """中心が原点・外側が+Y の1輪分の形 {名: (形, 色, 質感)} を作る（2回目以降は作り置きを使う）"""
    if not _LOCAL:
        barrel, spokes, cap, nuts = rim(); disc, cal = brake()
        for k, v in (("Tyre", (tyre(), "BLACK", "rubber")), ("Tyre_stripe", (_ring(292., 300., W_TYRE, W_TYRE + 1.2), "LIME", "plastic")),     # 側面の面（Y=W_TYRE）から外側へ1.2 mm。内側へ入れていたらタイヤに半分埋まった（3巡目）
                     ("Rim_barrel", (barrel, "SILVER", "metal")), ("Rim_spokes", (spokes, "SILVER", "metal")), ("Rim_cap", (cap, "LIME", "plastic")),
                     ("Rim_nuts", (nuts, "STEEL", "metal")), ("Brake_disc", (disc, "STEEL", "metal")), ("Brake_caliper", (cal, "LIME", "paint"))):
            _LOCAL[k] = (cq.Workplane(obj=v[0]), v[1], v[2])
    return _LOCAL


def wheel_parts(K, C, P, xa, side, tag):
    """1輪分の部品を部品リスト P に加える。side=+1 で左、-1 で右"""
    for k, (shape, col, mat) in local().items():
        s = shape.mirror("XZ") if side < 0 else shape
        P.append(K.part(k + "_" + tag, "wheel_" + tag, 2, C[col], s.translate((xa, side * Y_TYRE, B_Z)), mat))


# ---------------- サスペンション ----------------
def lerp(a, b, t):
    return tuple(np.asarray(a, float) + (np.asarray(b, float) - np.asarray(a, float)) * t)


def axcyl(p, q, r0, r1, f0=0., f1=1.):
    """軸 p→q の f0..f1 の区間に置いた円柱（r0≠r1 で円錐）"""
    d = np.asarray(q, float) - np.asarray(p, float); L = float(np.linalg.norm(d))
    h, p, v = L * (f1 - f0), V(lerp(p, q, f0)), V(d / L)
    return cq.Workplane(obj=cq.Solid.makeCylinder(r0, h, p, v) if abs(r0 - r1) < 1e-9 else cq.Solid.makeCone(r0, r1, h, p, v))


def spring(p, q, R=66., r=6.5, n=8, f0=.2, f1=.9):
    """コイルスプリング。軸 p→q に沿って n 個の輪を並べる"""
    d = np.asarray(q, float) - np.asarray(p, float); d /= np.linalg.norm(d); s = None
    for k in range(n):
        t = cq.Solid.makeTorus(R, r, V(lerp(p, q, f0 + (f1 - f0) * (k + .5) / n)), V(d)); s = t if s is None else s.fuse(t)
    return cq.Workplane(obj=s)


def corner(xa, front):
    """左側の1輪分のサスペンション。{名: (形, 色, 質感)} を返す。front=True で前輪。
    x は前車軸基準で考える（後輪は前後を反転する）: k は車軸から後ろ向きの距離"""
    m = 1. if front else -1.
    X = lambda k: xa - m * k
    yi, zb0, zb1, yb = A.Y_ARM_IN, A.Z_BJ_LO, A.Z_BJ_UP, A.Y_BJ
    pivot_in, pivot_out = X(175.), X(350.)                 # 近い支点・遠い支点（遠い方は補助フレームの上）
    xs, xt = X(A.X_SEAT), X(A.X_TOWER)                     # スプリング座・塔
    lower = uni(rod((pivot_in, yi, A.Z_ARM_LO), (xa, yb, zb0), 17), rod((pivot_out, yi, A.Z_ARM_LO), (xa, yb, zb0), 17), rod((pivot_in, yi, A.Z_ARM_LO), (pivot_out, yi, A.Z_ARM_LO), 14),
                rod((xs, yi + 10, A.Z_ARM_LO - 4), (xs, A.Y_SEAT + 30, A.Z_SEAT + 3), 14), box(xs - 25, xs + 25, A.Y_SEAT - 35, A.Y_SEAT + 35, A.Z_SEAT - 7, A.Z_SEAT + 7))
    upper = uni(rod((X(125.), 478., zb1), (xa, yb, zb1), 13), rod((X(-125.), 478., zb1), (xa, yb, zb1), 13), rod((X(125.), 478., zb1), (X(-125.), 478., zb1), 11))
    arm_x = xa - m * 60                                  # ステアリング・トー調整のアーム（車輪の中心から、コイルオーバーと同じ側へ）
    upright = uni(box(xa - 42, xa + 42, yb - 14, yb + 14, 232, 762), disc_y_(xa, yb - 14, yb - 4, A.TYRE_R, 56), box(min(xa, arm_x) - 34, max(xa, arm_x) + 34, yb - 4, yb + 26, 382, 414))
    a = (xs, A.Y_SEAT, A.Z_SEAT + 7); b = (xt, A.Y_SEAT - 50, 810.)
    out = dict(Upright=(upright, "STEEL", "metal"), Lower_arm=(lower, "STEEL", "metal"), Upper_arm=(upper, "SILVER", "metal"),
               Damper=(uni(axcyl(a, b, 28, 28, 0., .42), axcyl(a, b, 11, 11, .08, 1.), axcyl(a, b, 58, 58, .985, 1.)), "SILVER", "metal"),
               Spring=(spring(a, b), "LIME", "paint"), Spring_seats=(uni(axcyl(a, b, 74, 74, .17, .2), axcyl(a, b, 74, 74, .9, .93)), "DARK", "metal"))
    if front:
        p0, p1 = (A.X_RACK, 440., 470.), (arm_x, yb + 14, 398.)
        out["Tie_rod"] = (uni(rod(p0, p1, 9), axcyl(p0, p1, 16, 16, 0., .1), axcyl(p0, p1, 16, 16, .9, 1.)), "STEEL", "metal")
    else:
        p0, p1 = (X(350.), 430., 300.), (arm_x, yb + 14, 398.)
        out["Toe_link"] = (uni(rod(p0, p1, 9), axcyl(p0, p1, 16, 16, 0., .1), axcyl(p0, p1, 16, 16, .9, 1.)), "STEEL", "metal")
    return out


def disc_y_(x, y0, y1, z, r):
    return cq.Workplane(obj=cq.Solid.makeCylinder(r, y1 - y0, V((x, y0, z)), V((0, 1, 0))))


def suspension(K, C, P):
    """四隅のサスペンションとステアリング・ラックを部品リストに加える"""
    for xa, front, tl, tr in ((A.AF, True, "FL", "FR"), (A.AR, False, "RL", "RR")):
        for k, (shape, col, mat) in corner(xa, front).items():
            P.append(K.part(k + "_" + tl, "suspension", 2, C[col], shape, mat))
            P.append(K.part(k + "_" + tr, "suspension", 2, C[col], shape.mirror("XZ"), mat))
    rack = uni(rod((A.X_RACK, -A.Y_RACK - 18, A.Z_RACK), (A.X_RACK, A.Y_RACK + 18, A.Z_RACK), 28), box(A.X_RACK - 25, A.X_RACK + 25, 395, 423.5, A.Z_RACK, 512))     # 軸の両端は Y=±458（左前のばねの巻きの内端 461 の手前。ブーツの外端 452 から6 mm出る）
    P.append(K.part("Steering_rack", "suspension", 2, C["SILVER"], rack, "metal"))
    for s_, tag in ((1, "L"), (-1, "R")):                 # ラックをフロントクロスメンバー（上面 Z=430）に留める2個のクランプ（馬の背形。ラックの下半分を受ける）。ブーツより内側（Y 350〜376）
        P.append(K.part("Rack_clamp_" + tag, "suspension", 2, C["STEEL"], box(915, 945, s_ * 350, s_ * 376, 430., 470.).cut(rod((A.X_RACK, s_ * 340, A.Z_RACK), (A.X_RACK, s_ * 386, A.Z_RACK), 28)), "metal"))
    for xa, tl, tr in ((A.AF, "FL", "FR"), (A.AR, "RL", "RR")):
        br = box(xa - 172, xa - 126, 598, A.YW - 98, A.TYRE_R + 54, A.TYRE_R + 92)        # キャリパーをアップライトに固定するブラケット（車輪の室内側）
        P.append(K.part("Caliper_bracket_" + tl, "suspension", 2, C["STEEL"], br, "metal"))
        P.append(K.part("Caliper_bracket_" + tr, "suspension", 2, C["STEEL"], br.mirror("XZ"), "metal"))
    for s_, tag in ((1, "L"), (-1, "R")):                 # ラックがタイヤハウスの内壁を通る穴（半径48）を塞ぐ蛇腹のブーツ: 中空の管（外半径46・内半径42・Y 423.5〜452）。内端の環はラックのハウジングの端面に触れる。ラック（半径28）とタイロッドの内端は中を通る（3巡目。以前は半径36の棒でラックに6割埋まっていた）
        P.append(K.part("Steering_boot_" + tag, "suspension", 2, C["BLACK"], uni(rod((A.X_RACK, s_ * 423.5, A.Z_RACK), (A.X_RACK, s_ * 452., A.Z_RACK), 46).cut(rod((A.X_RACK, s_ * 421.5, A.Z_RACK), (A.X_RACK, s_ * 454., A.Z_RACK), 42)),
                                                                        rod((A.X_RACK, s_ * 423.5, A.Z_RACK), (A.X_RACK, s_ * 428., A.Z_RACK), 46).cut(rod((A.X_RACK, s_ * 422.5, A.Z_RACK), (A.X_RACK, s_ * 429., A.Z_RACK), 28))), "rubber"))     # 内端にはラック（半径28）に触れる口金（半径28〜46の板）がある
    P.append(K.part("Steering_pinion_shaft", "suspension", 2, C["STEEL"], rod((700, 408, 745), (A.X_RACK, 405, 495), 13), "metal"))   # 防火壁（X=690）の手前で止める。端はハウジング（Y 395〜423.5）の中で、ブーツ（Y 423.5〜452）には入らない
