"""carext: 灯火・空力・仕上げ（2巡目）。ヘッドランプ・フォグランプ・テールランプ、ルーフ前縁の低いライトバー、リアのスポイラー、
スプリッター、ディフューザー、マッドフラップ、スノーケル、カウルの通風パネルとワイパー、
ナンバープレート、フック類、給油口、ドアハンドル、ボンネットのピン、フェンダーの蝶ナット。
駆動方式と関係のある所: スノーケルは左の A ピラーを登ってカウルの通風パネルの下のダクトに繋がる（機関の吸気）。
テールランプはバンパーより高い位置のクォーターに、排気の出口は左の後ろ角、給油口はその反対の右"""
import numpy as np, cadquery as cq
from carutil import V, box, rod as _rod, disc_y, uni, tubep, prism_xz as _pxz, prism_xy as _pxy
rod = lambda *a, **k: _rod(*a, **k).val()            # 棒と角柱は Shape として扱う（Workplane が混ざると演算で落ちるため）
prism_xz = lambda *a, **k: _pxz(*a, **k).val()
prism_xy = lambda *a, **k: _pxy(*a, **k).val()
import carlay as A
import carbody as B
import carpanel as PL

XF, XR = A.XF, A.XR
XNOSE, ZB_F = PL.X_NOSE, PL.Z_BUMP_F
GROUPS = {}


def group(name):
    def deco(fn): GROUPS[name] = fn; return fn
    return deco


@group("lights")
def lights(K, C, P):
    """灯火類。ヘッドランプはバンパーより上の傾いた前面に、テールランプは後ろのクォーターの高い所に縦の帯で置く"""
    def put(n, shape, col, mat="lens", grp="lights", st=5):
        v = shape.val() if isinstance(shape, cq.Workplane) else shape
        P.append(K.part(n, grp, st, C[col], cq.Workplane(obj=v), mat))
    for s, tag in ((1, "L"), (-1, "R")):
        f = (lambda q: q) if s > 0 else (lambda q: q.mirror("XZ"))
        put("Headlight_" + tag, f(uni(rb_(1962, 1978, 556, 806, 616, 692), box(1962, 1976, 548, 812, 610, 698))), "DARK", "plastic")
        for i, y in enumerate((636, 748)):
            put(f"Headlight_lens_{tag}{i + 1}", f(uni(rod((1976, y, 654), (1990, y, 654), 27), rod((1972, y, 654), (1980, y, 654), 32))), "LAMPC")
        put("Headlight_drl_" + tag, f(box(1979, 1985, 566, 796, 678, 684)), "LIME", "light")
        put("Fog_" + tag, f(rod((1988, 650, 553), (2008, 650, 553), 32)), "LAMPC")
        put("Fog_ring_" + tag, f(rod((1998, 650, 553), (2010, 650, 553), 43).cut(rod((1990, 650, 553), (2020, 650, 553), 32))), "LIME", "paint")
        # テールランプ: 後ろのクォーターの端に縦の帯（バンパーの上からウエストラインの上まで）
        put("Taillamp_" + tag, f(uni(box(-2006, -1996, 700, 772, 660, 1040), box(-1998, -1950, 762, 776, 700, 1000))), "RED")            # 後ろ向きの縦の帯。クォーターの端に少し回り込む
        put("Taillamp_trim_" + tag, f(uni(box(-2004, -1994, 688, 784, 646, 1054), box(-1996, -1946, 760, 784, 690, 1010)).cut(uni(box(-2008, -1995, 698, 774, 658, 1042), box(-1999, -1949, 761, 778, 699, 1001)))), "DARK", "plastic")
        put("Reverse_lamp_" + tag, f(box(-2004, -1996, 500, 630, 700, 740)), "WHITE")
        put("Plate_light_" + tag, f(box(-2004, -1998, 130, 190, 900, 910)), "LAMPC", "light")
    # ルーフ前縁の低いライトバー（枝切りを兼ねる。全高 1400 mm 以内に収める）
    P.append(K.part("Pod_roof", "aero", 5, C["SILVER"], cq.Workplane(obj=B.arch(60., 300., -32., 2.).intersect(box(60, 300, -560, 560, 1300, 1500).val()).cut(prism_xz([(160, 1500), (160, 1384), (300, 1341), (320, 1341), (320, 1500)], -700, 700))), "metal"))     # 下面はルーフの面に2 mm入り込んで載る
    P.append(K.part("Pod_lamp_house", "lights", 5, C["DARK"], uni(box(104, 164, -560, 560, 1366, 1392), box(104, 112, -560, 560, 1362, 1396)), "plastic"))
    for i, y in enumerate((-420, -140, 140, 420)):
        P.append(K.part(f"Pod_lamp{i + 1}", "lights", 5, C["LAMPC"], box(98, 106, y - 96, y + 96, 1370, 1388), "lens"))
    P.append(K.part("Brakelight", "lights", 5, C["RED"], box(-1122, -1108, -200, 200, 1324, 1334), "light"))


def rb_(x0, x1, y0, y1, z0, z1, r=6.):
    from carutil import rb
    return rb(x0, x1, y0, y1, z0, z1, r, "|Y")


@group("aero")
def aero(K, C, P):
    """空力と泥よけ: スプリッター、ディフューザー、ルーフ後端の風除け、マッドフラップ、スノーケル、カウルの通風パネル（スキッドプレートは cardrv.chassis）"""
    def put(n, shape, col, mat="metal", grp="aero"): P.append(K.part(n, grp, 5, C[col], cq.Workplane(obj=shape.val() if isinstance(shape, cq.Workplane) else shape), mat))
    put("Splitter", prism_xy([(1890, -700), (2090, -560), (2090, 560), (1890, 700)], 252, 268), "SILVER")
    for s, tag in ((1, "L"), (-1, "R")):
        f = (lambda q: q) if s > 0 else (lambda q: q.mirror("XZ"))
        put("Splitter_fence_" + tag, f(box(1930, 2016, 590, 600, 268, 380)), "DARK", "plastic")
        for c, xb in (("F", A.AF + 438.), ("R", A.AR - 450.)):
            # 上端はアーチのふちの黒い縁（外板の底から14 mm盛る）の下 Z=281 で止める。以前は Z=440 まであって外板と縁に食い込んでいた（見えない部分）
            put("Mudflap_" + c + tag, f(box(xb, xb + 12, 650, 880, 110, 281.)), "LIME", "rubber")        # タイヤの幅の中に収める（前後から見える出っ張りにしない）
            put("Mudflap_bracket_" + c + tag, f(box(xb - 18, xb - 0.5, 662, 868, 270, 281.) if c == "F" else box(xb + 12.5, xb + 30, 662, 868, 270, 281.)), "SILVER")     # 車軸側の面に沿った薄い板（縁の下）
        put("Wing_endplate_" + tag, f(box(-1178, -1048, 596, 608, 1330, 1366)), "DARK", "plastic")     # 風除けと同じ長さ・高さの端板
        put("Tow_hook_rear_" + tag, f(uni(rod((-1962, 700, 318), (-1962, 700, 283), 9), cq.Workplane(obj=cq.Solid.makeTorus(24, 9, V((-1962, 700, 283)), V((0, 1, 0)))))), "STEEL", "metal", "body")   # バンパーの下端から下へ出た、下向きに立てた鋼の輪（軸は棒と重なってつながる。輪の下端は Z=250）
    put("Wing_rear", prism_xz([(-1050, 1334), (-1175, 1334), (-1175, 1368), (-1120, 1362), (-1060, 1340)], -596, 596), "SILVER")
    # 床下の護り: 前（機関室の下）・中（客室の下）・後ろ（燃料室の下）
    put("Diffuser", uni(box(-2000, -1870, -620, 620, 262, 300), box(-2000, -1966, -620, 620, 262, 314), *[box(-2000, -1870, y - 6, y + 6, 300, 346) for y in (-540, -270, 0, 270, 540)]), "DARK", "plastic")     # 後端の X=−2000〜−1966 は外板の底の皮まで立ち上げて、外板に受ける
    # スノーケル: 左の A ピラーの外側を登り、カウルの左端の通風パネルの下へ入る（機関室内の Intake_duct に続く）
    put("Snorkel", tubep([(772, 592, 890), (712, 664, 945), (560, 704, 1085), (420, 692, 1195), (340, 678, 1240)], 36.), "SILVER")
    put("Snorkel_head", uni(box(236, 352, 634, 718, 1200, 1280), box(340, 362, 644, 708, 1210, 1250)), "DARK", "plastic")
    put("Snorkel_grille", box(226, 238, 646, 706, 1212, 1258), "LIME", "plastic")
    for i, p in enumerate(((660, 668, 1000), (470, 700, 1130))):
        put(f"Snorkel_bracket_{i + 1}", box(p[0] - 30, p[0] + 30, p[1] - 26, p[1] + 26, p[2] - 14, p[2] + 14), "DARK", "plastic")
    # カウルの通風パネル: ボンネットの後端とウインドシールドの付け根の間に置く板に、スロットを2列開ける
    cowl = box(704, 760, -670, 670, 893, 903)
    slots = [box(x, x + 9, y0, y1, 885, 915) for x in (710, 724, 738) for (y0, y1) in ((-620, -40), (40, 620))]
    P.append(K.part("Vent_cowl", "body", 5, C["DARK"], cowl.cut(uni(*slots)), "plastic"))


@group("livery")
def livery(K, C, P):
    """フロントガラスの上部の帯（すみれ色の薄板。運転席からの日よけ）。ゼッケン・帯・ボンネットの線は外板と同じ面から切り出すので carpanel で作る"""
    strip = box(150, 470, -580, 580, 1296, 1500).val()
    P.append(K.part("Windshield_sunstrip", "glass", 6, C["VIOLET"], cq.Workplane(obj=B.arch(250., 318., 9.5, 10.9).intersect(strip)), "plastic"))
    P.append(K.part("Windshield_sunstrip_inner", "glass", 6, C["DARK"], cq.Workplane(obj=B.arch(250., 318., 10.9, 11.5).intersect(strip)), "plastic"))   # 車内から見た面は暗くする


@group("finish")
def finish(K, C, P):
    """ワイパー、ナンバープレート、給油口、フック、ボンネットのピン、フェンダーの蝶ナット、ドアハンドル"""
    def put(n, shape, col, mat="plastic", grp="trim", st=6): P.append(K.part(n, grp, st, C[col], cq.Workplane(obj=shape.val() if isinstance(shape, cq.Workplane) else shape), mat))
    for s, tag in ((1, "L"), (-1, "R")):
        f = (lambda q: q) if s > 0 else (lambda q: q.mirror("XZ"))
        # ワイパーの腕とブレードはガラスの外面（X=724・Y=230 で Z=898.6、X=640・Y=470 で Z=993）から7〜8 mm上に浮かせる（以前は先端がガラスに31 mm食い込んでいた）
        put("Wiper_" + tag, f(uni(rod((724, 230, 914), (640, 470, 1001.5), 6), rod((706, 322, 909), (636, 492, 1006.5), 5), rod((701, 342, 916), (701, 362, 947), 4))), "DARK", grp="body")
        put("Wiper_pivot_" + tag, f(disc_z_(724, 230, 903.5, 914., 14)), "DARK", grp="body")        # ワイパーの軸受け（カウルの通風パネルに付く）
        put("Hood_pin_" + tag, f(uni(rod((1900, 470, 730), (1900, 470, 770), 12), rod((1900, 470, 766), (1900, 470, 776), 18))), "LIME")      # 下端はボンネットの中
        for i, (x, z) in enumerate(((846, 372), (846, 846), (1012, 862), (1868, 760))):
            y = float(B.W(x)) - 3. if z < 700 else B.par(x)["yh"] + 60.
            put(f"Fender_latch_{tag}{i + 1}", f(disc_y(x, y - 14, y + 4, z, 13) if z < 700 else disc_z_(x, y, z - 14, z + 4, 13)), "LIME", "metal", "fender" if z > 700 else "body")
        put("Door_handle_" + tag, f(box(-410, -300, 838, 866, 838, 862).edges("|X").fillet(7)), "SILVER", "metal", "door_" + tag)
    # ---- リアワイパー: 後ろ窓の面（外板と同じロフトの面）に沿う薄板で作る。軸受けの座は窓の下端の左、アームは斜め上へ、ブレードは横に寝かせる ----
    def on_glass(x0, x1, d0, d1, poly):
        return B.arch(x0, x1, d0, d1).intersect(prism_xy(poly, -1000., 2000.)).intersect(PL.pl(PL.RW_PLAN, 18.))
    pc, mid = np.array((-1462., 230.)), np.array((-1330., 150.)); dv = (mid - pc) / np.linalg.norm(mid - pc); pp = np.array([-dv[1], dv[0]])
    put("Wiper_rear_pivot", on_glass(-1486., -1438., -6., 12., B.circle_poly(pc[0], pc[1], 21.)), "DARK", grp="trunk")
    put("Wiper_rear_arm", on_glass(-1470., -1322., 4., 9., [tuple(pc + pp * 9.), tuple(mid + pp * 9.), tuple(mid - pp * 9.), tuple(pc - pp * 9.)]), "SILVER", "metal", "trunk")
    put("Wiper_rear_blade", on_glass(-1340., -1320., 8., 11.5, [(mid[0] - 7., mid[1] - 220.), (mid[0] + 7., mid[1] - 220.), (mid[0] + 7., mid[1] + 220.), (mid[0] - 7., mid[1] + 220.)]), "BLACK", "rubber", "trunk")
    put("Tailgate_handle", box(-2006, -1993, -70, 70, 738, 758).edges("|Y").fillet(6), "SILVER", "metal", "trunk")      # テールゲートの中央、プレートの下
    put("Tow_hook_front", uni(rod((1990, 440, 330), (2050, 440, 330), 15), cq.Workplane(obj=cq.Solid.makeTorus(24, 9, V((2058, 440, 330)), V((0, 1, 0))))), "LIME", "paint", "body")
    put("Fuel_cap", rod((-850, -858, 850), (-850, -836, 850), 40), "LIME", "paint", "body")
    put("Plate_rear", box(-2004, -1996, -170, 170, 780, 890), "WHITE", grp="trunk")
    put("Grille", box(1966, 1974, -515, 515, 627, 687).cut(uni(*[box(1960, 1980, -515, 515, z, z + 9) for z in np.arange(632, 684, 13.)])), "DARK", grp="body")
    put("Grille_frame", box(1964, 1976, -524, 524, 621, 693).cut(box(1960, 1980, -515, 515, 627, 687)), "LIME", grp="body")
    put("Intake_frame", box(1950, 1992, -448, 448, 436, 594).cut(box(1940, 2010, -426, 426, 448, 582)), "DARK", grp="body")
    for i, y in enumerate((-325, -215, 215, 325)):
        put(f"Hood_vent_slat{i + 1}", box(843, 893, y - 32, y + 32, 863, 867).rotate(V((868, y, 865)), V((868, y + 1, 865)), 34.), "DARK", grp="hood")
    for s_, tag in ((1, "L"), (-1, "R")):
        f = (lambda q: q) if s_ > 0 else (lambda q: q.mirror("XZ"))
        for i, x in enumerate((884, 946, 1008)):
            put(f"Fender_louver_slat_{tag}{i + 1}", f(box(x - 30, x + 30, 812, 842, 795, 855).rotate(V((x, 827, 825)), V((x, 828, 825)), 56.)), "DARK", grp="fender")


def disc_z_(x, y, z0, z1, r):
    return cq.Workplane(obj=cq.Solid.makeCylinder(r, z1 - z0, V((x, y, z0)), V((0, 0, 1))))


def fender_slots():
    """脱着フェンダーのルーバー（斜めの穴3つ）。左側の形。carpanel がフェンダーを挖るときに使う"""
    return [box(x - 19, x + 19, 700, 1000, 700, 1000).rotate(V((x, 900, 825)), V((x, 901, 825)), 34.) for x in (884, 946, 1008)]


def hood_slots():
    """ボンネットの後端の熱逃がしの穴（4つ）"""
    return [box(843, 893, y - 32, y + 32, 700, 1000).val() for y in (-325, -215, 215, 325)]
