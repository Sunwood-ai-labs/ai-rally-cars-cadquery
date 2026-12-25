"""cardrv: 駆動系（group=drive）と床・骨格（group=chassis）。横置き直4ターボ＋4WD。
機関は前車軸の上（クランク軸 X=1420, Z=435、軸は Y 方向）。変速機は機関の右端（−Y）、その後ろに分配装置。
推進軸は右寄り（Y=−350）に床の下を通って右寄りの後デフへ。排気は反対の左（Y=330）を通る。値は carlay.py"""
import numpy as np, cadquery as cq
from carutil import V, box, rod, disc_y, disc_x, disc_z, uni, pipe, gear_x, band, rb, prism_xy
import carlay as A
from carrun import axcyl


def drive(K, C, P):
    """機関・変速機・分配装置・推進軸・差動装置・駆動軸・燃料・吸排気・冷却を部品リストに加える"""
    def put(n, shape, col, mat="metal"):
        v = shape.val() if isinstance(shape, cq.Workplane) else shape
        assert v.Volume() > 1., n + " の体積が空"
        P.append(K.part(n, "drive", 1, C[col], cq.Workplane(obj=v), mat))
    xc, zc, yb0, yb1 = A.XC, A.ZC, A.Y_BLK0, A.Y_BLK1          # クランク軸とブロックの両端
    yc = A.CYL_Y[-1]                                          # 左端の気筒
    # ---- 機関本体: ブロック・油底壳・ヘッド・カムカバー・点火コイル ----
    put("Engine_block", rb(A.X_BLK0, A.X_BLK1, yb0, yb1, A.Z_BLK0, A.Z_BLK1, 10, "|Y").cut(box(1180, 1300, yb0 - 10, yb1 + 11, 390, A.Z_NOTCH)), "GRAPH")
    put("Engine_sump", rb(1310, 1630, yb0 + 30, yb1 - 30, 345, A.Z_BLK0 - 0.5, 12, "|Y"), "DARK")     # 上面はブロックの下面（Z=400）の手前で止める（以前は2 mm入り込んでいた）
    put("Engine_head", rb(A.X_HEAD0, A.X_HEAD1, yb0 + 10, yb1 - 9, A.Z_BLK1, A.Z_HEAD1, 8, "|Y"), "SILVER")
    put("Engine_camcover", rb(1215, 1625, yb0 + 20, yb1 - 19, A.Z_HEAD1, A.Z_COVER1, 14, "|Y"), "LIME", "paint")
    for i, y in enumerate(A.CYL_Y):
        put(f"Engine_coil_{i + 1}", rb(1350, 1440, y - 30, y + 30, A.Z_COVER1 + 0.5, A.Z_COVER1 + 30, 8, "|Y"), "DARK", "plastic")
    # ---- 補機（左端のベルト面。外端はタイヤハウスの内壁の手前 Y=424 まで）----
    put("Engine_timing_cover", rb(1230, 1470, yb1, yb1 + 43, 405, 750, 70, "|Y"), "DARK")
    put("Engine_crank_pulley", disc_y(xc, yb1 + 43, yb1 + 63, zc, 78), "STEEL")
    put("Engine_waterpump", uni(disc_y(1545, yb1 + 0.5, yb1 + 43, 498, 52), disc_y(1545, yb1 + 43, yb1 + 61, 498, 56)), "SILVER")
    put("Engine_ps_pump", uni(disc_y(1557, yb1 + 0.5, yb1 + 43, 612, 50), disc_y(1557, yb1 + 43, yb1 + 61, 612, 46)), "STEEL")
    put("Engine_alternator", uni(disc_y(1282, yb1 + 0.5, yb1 + 41, 580, 60), disc_y(1282, yb1 + 41, yb1 + 59, 580, 54)), "STEEL")   # 本体はタイミングカバーの厚みの中にある（ベルト面の外側に置く場所がない）。カバーはこの形で切り欠く（fit.py）
    put("Engine_belt", band([(xc, zc, 78), (1545, 498, 56), (1557, 612, 46), (1282, 580, 54)], yb1 + 45, yb1 + 61), "BLACK", "rubber")
    put("Engine_ps_reservoir", rb(1560, 1640, yb1 + 11, yb1 + 97, 661.5, 720, 10, "|Y"), "WHITE", "plastic")     # ポンプの上端（Z=662）に少し食い込んで載る（重なりはごく小さい）
    # ---- 吸気: プレナム・スロットル・燃料レール・水温器の容器 ----
    put("Engine_plenum", rb(1650, 1745, -310, yb1 + 6, 590, 700, 20, "|Y"), "SILVER")
    put("Engine_throttle", disc_y(1700, -360, -310.5, 645, 44), "STEEL")
    put("Engine_fuelrail", rod((1650.5, yb0 + 16, 740), (1650.5, yb1 - 69, 740), 10), "STEEL")     # ヘッドの前面（X=1640）の前
    put("Engine_thermostat", rb(1640, 1680, yb1 - 59, yb1 + 6, 712, 758, 10, "|Y"), "STEEL")
    # ---- 排気: ログマニホールド・ターボ（後ろ面の左端）・ダウンパイプ・触媒・マフラー（床下は左）----
    put("Engine_exhaust_manifold", uni(rod((1150, yb0 + 16, 690), (1150, yc, 690), 22), *[rod((1200, y, 715), (1150, y, 692), 16) for y in A.CYL_Y]), "STEEL")
    put("Engine_turbo", uni(disc_y(1130, yc - 31, yc + 54, 640, 72), box(1098, 1162, yc + 54, yc + 66, 605, 675), disc_y(1130, yc + 66, yc + 134, 640, 64), disc_y(1130, yc + 134, yc + 162, 640, 38)), "SILVER")
    put("Engine_downpipe", pipe([(1115, yc - 22, 572), (1075, yc, 462), (1040, A.Y_EXH, 462), (1040, A.Y_EXH, 334), (899.5, A.Y_EXH, 334)], 26), "STEEL")   # 下りてからラックのクロスメンバーの窓を通って、触媒の前面（X=899.5）で止まる
    # 触媒は機関室の床の上（X 730〜900）に移した。床下の管は直線部と、左の駆動軸（X=-1250）の下で10 mm以上あけるための沈み込み（Z=280、下端252）からなる（3巡目）
    put("Exhaust_pipe", pipe([(730.5, A.Y_EXH, 334), (-1170, A.Y_EXH, 334), (-1215, A.Y_EXH, 280), (-1285, A.Y_EXH, 280), (-1330, A.Y_EXH, 334), (-1480.5, A.Y_EXH, 334)], 28), "STEEL")     # 触媒の後ろ面（X=730.5）からマフラーの前面（X=-1480.5）までの1本の管
    put("Exhaust_catalyst", disc_x(A.Y_EXH, 334, 730.5, 899.5, 58), "SILVER")     # 防火壁の機関室側の面からラックのクロスメンバーの手前まで
    put("Exhaust_muffler", rb(-1800, -1480, 350, 610, 270, 410, 22, "|Y"), "SILVER")
    put("Exhaust_tailpipe", pipe([(-1800.5, 470, 330), (-1900, 470, 330), (-1965, 470, 336)], 28), "STEEL")
    for i, x in enumerate((-600., -1080.)):                                   # 荷室の床から排気管を吊る2本のハンガー（これがないと排気系はターボにぶら下がるだけになる）
        put(f"Exhaust_hanger_{i + 1}", box(x, x + 20, 316, 344, 362, 470), "STEEL")     # 管の上面（Z=362）から荷室の床の下面（Z=470）まで
    # ---- 吸気の道: カウルの下のダクト → エアボックス → ホース → ターボの圧縮機 ----
    # ダクトはカウルから下りて、クラッチの容器より低い所を通ってエアボックスの左側の面（Y=385）から入る（以前は前塔の天板を貫いていた）
    put("Intake_duct", pipe([(766, 600, 830), (766, 600, 762), (776, 500, 730), (812, 440, 710), (834, 392, 694)], 34), "DARK", "plastic")
    put("Airbox", rb(760, 910, 270, 385, 620, 780, 12, "|Y"), "DARK", "plastic")
    put("Airbox_latch", box(910, 920, 300, 350, 700, 740), "LIME", "plastic")
    put("Airbox_bracket", box(730.5, 759.5, 290, 365, 640, 700), "STEEL")          # エアボックスを防火壁に受ける腕
    put("Intake_hose", pipe([(910.5, 310, 662), (990, 292, 662), (1057.5, yc + 16, 640)], 38), "BLACK", "rubber")     # エアボックスの前面（X=910）からターボの圧縮機の後ろ面（X=1058）まで
    # ---- 冷却: ラジエター・ファン・インタークーラー・ホース・アキュムレータ ----
    put("Radiator", box(1870, 1925, -420, 420, 400, 680).cut(uni(*[box(1860, 1935, y - 4, y + 4, 380, 700) for y in np.arange(-400, 401, 25.)])), "DARK")
    for n, y in (("L", 1), ("R", -1)):
        put("Radiator_tank_" + n, rb(1862, 1932, y * 420, y * 465, 400.5, 690, 8, "|Y"), "BLACK", "plastic")
    put("Fan_shroud", box(1806, 1868, -400, 400, 405.5, 704).cut(uni(disc_x(200, 540, 1800, 1875, 150), disc_x(-200, 540, 1800, 1875, 150))), "DARK", "plastic")
    for n, y in (("L", 200), ("R", -200)):
        put("Fan_" + n, uni(disc_x(y, 540, 1822, 1852, 20), *[box(1826, 1848, y - 6, y + 6, 540, 540 + 124).rotate(V((0, y, 540)), V((1, y, 540)), 180. * k / 7) for k in range(7)]), "GRAPH", "plastic")
        put("Fan_motor_" + n, disc_x(y, 540, 1852.5, 1869.5, 30), "STEEL")        # ファンのモーター（ハブからラジエターまで）。ファンはこれで支えられる
    put("Hose_top", pipe([(1869.5, 60, 660), (1800, 140, 716), (1690, 300, 738), (1680.5, yb1 - 24, 740)], 20), "BLACK", "rubber")     # ラジエターの後ろ面（X=1870）の上の口から水温器の容器の後ろ面（X=1680）まで。ファンの覆いはホースの形で切り欠く
    put("Hose_bottom", pipe([(1869.5, 385, 426), (1760, 448, 436), (1600, 452, 470), (1560, 450, 498), (1552, 422.5, 500)], 20), "BLACK", "rubber")     # ラジエターの後ろ面（X=1870）から水ポンプのプーリの面まで
    put("Coolant_overflow", rb(730, 790, -350, -280, 600, 712, 10, "|Y"), "WHITE", "plastic")     # 防火壁の機関室側の面に付けた小さなタンク（ECUの下）。以前は右の前塔と右前のばねの中にあった
    put("Intercooler", box(1940, 1992, -374, 374, 452, 576).cut(uni(*[box(1930, 2002, y - 5, y + 5, 400, 640) for y in np.arange(-360, 361, 40.)])), "STEEL")
    for n, y in (("L", 1), ("R", -1)):
        put("Intercooler_tank_" + n, rb(1932, 1998, y * 380, y * 424, 452, 580, 8, "|Y"), "SILVER")
    # 圧縮機の上面から機関の左外側を通って、ラジエターのタンクの外側（|Y|=505）を回り、インタークーラーのタンクの外側の面から6 mm入って止まる（3巡目。以前はラジエターとタンクを貫いていた）
    put("Charge_pipe_hot", pipe([(1130, yc + 32, 711.5), (1130, 360, 792), (1200, 450, 792), (1400, 468, 784), (1570, 500, 686), (1720, 505, 700), (1850, 505, 690), (1940, 505, 620), (1945, 505, 560), (1958, 470, 505), (1958, 418, 500)], 32), "SILVER")
    put("Charge_pipe_cold", pipe([(1958, -418, 500), (1958, -470, 505), (1945, -505, 560), (1940, -505, 620), (1850, -505, 690), (1740, -505, 700), (1690, -470, 684), (1700, -354, 645)], 32), "SILVER")     # インタークーラーの右のタンクからスロットルの外側の面（Y=-360）まで
    # ---- 変速機（機関の右端）: クラッチハウジング・ギアボックス・前デフ ----
    yg0, yg1 = A.Y_GEAR0, A.Y_GEAR1; za = A.Z_AXLE
    chan = lambda y0, y1: disc_y(A.AF, y0, y1, za, 40)                 # 駆動軸が通る穴（軸の継手は半径38）
    gb = box(A.X_GEAR0, A.X_GEAR1, yg0 - 1, yg1, A.Z_GEAR0, A.Z_GEAR1)
    diffc = disc_y(A.AF, yg0, -118, za, A.R_DIFF); bell = disc_y(xc, yg1, yb0, zc, 172)
    put("Clutch_housing", bell.cut(chan(-188, -28)).cut(diffc), "GRAPH")
    put("Gearbox_housing", rb(A.X_GEAR0, A.X_GEAR1, yg0, yg1, A.Z_GEAR0, A.Z_GEAR1, 16, "|Y").cut(chan(yg0 - 80, yg0 + 10)), "GRAPH")
    put("Front_diff_housing", diffc.cut(gb).cut(bell), "SILVER")
    put("Gearbox_shift_tower", rb(1280, 1340, -308, -248, A.Z_GEAR1 + 0.5, 656, 8, "|Y"), "STEEL")      # シフトケーブルはこの塔の中で終わる
    put("Shift_cable_1", pipe([(724, 36, 404), (770, 30, 450), (880, 0, 480), (1000, -150, 570), (1100, -260, 640), (1279.5, -290, 645)], 7), "STEEL")     # シフトケーブル2本（押し引き）: 防火壁の穴から出て、補機類の上を通って変速機のシフトタワーまで
    put("Shift_cable_2", pipe([(724, 84, 404), (770, 84, 460), (880, 60, 490), (1000, -90, 590), (1100, -230, 655), (1279.5, -255, 650)], 7), "STEEL")
    # ---- 分配装置（変速機の後ろ）: 中央デフ＋ビスカス、後ろへ推進軸を出す ----
    put("Transfer_housing", rb(1010, A.X_TR1, A.Y_TR0, A.Y_TR1, A.Z_TR0, A.Z_TR1, 12, "|Y"), "GRAPH")
    put("Transfer_cover", disc_y(1070, A.Y_TR0 - 10, A.Y_TR0, 462, 72), "SILVER")
    put("Center_diff", disc_y(1070, -382, -310, 462, 56), "RED", "paint")
    put("Viscous_coupling", uni(disc_y(1070, -310, -242, 462, 64), *[disc_y(1070, y, y + 5, 462, 68) for y in np.arange(-308, -242, 13.)]), "RED", "paint")
    put("Transfer_output", uni(gear_x(A.Y_PROP, A.Z_PROP_F, 1020, 1095, 52, 36), disc_x(A.Y_PROP, A.Z_PROP_F, 985, 1020, 28), disc_x(A.Y_PROP, A.Z_PROP_F, 975, 990, 62)), "STEEL")
    # ---- 推進軸（2本、中央支承付き）----
    def shaft(p, q, r=30., R=44.):
        p, q = np.asarray(p, float), np.asarray(q, float)
        return uni(rod(p, q, r), axcyl(p, q, R, R, 0., .11), axcyl(p, q, R, R, .89, 1.))
    yp = A.Y_PROP
    put("Propshaft_front", shaft((990, yp, A.Z_PROP_F), (A.X_PROP_M + 18, yp, A.Z_PROP_M)), "SILVER")
    put("Propshaft_rear", shaft((A.X_PROP_M - 18, yp, A.Z_PROP_M), (A.X_PROP_R, yp, A.Z_PROP_R)), "SILVER")
    put("Propshaft_bearing", uni(disc_x(yp, A.Z_PROP_M, A.X_PROP_M - 14, A.X_PROP_M + 14, 52).cut(disc_x(yp, A.Z_PROP_M, A.X_PROP_M - 22, A.X_PROP_M + 22, 44)), box(A.X_PROP_M - 14, A.X_PROP_M + 14, yp - 30, yp + 30, 260., A.Z_PROP_M - 51)), "DARK")   # 中央支承: 両側の軸の継手（半径44）に挟まれた環（半径44〜52）と、下のスキッドプレート（上面 Z=260）に載る台。トンネルの覆い（内半径55）には触れない
    # ---- 後デフ（右寄り）と貫通軸の筒 ----
    put("Rear_diff", uni(disc_y(A.AR, -458, -242, A.Z_RDIFF, A.R_RDIFF), disc_y(A.AR, -470, -458, A.Z_RDIFF, 86), disc_x(yp, A.Z_PROP_R, -1180, A.X_PROP_R, 46)), "SILVER")
    put("Rear_diff_extension", disc_y(A.AR, -242, 250, A.Z_RDIFF - 1, 50).cut(disc_y(A.AR, -250, 260, A.Z_RDIFF - 3, 39)), "STEEL")   # 左の駆動軸が中を通る筒
    # ---- 駆動軸（4本。1部品=1本のまっすぐな軸。外端はブレーキディスクのハブの筒に入る）----
    def half(p, q):
        p, q = np.asarray(p, float), np.asarray(q, float)
        return uni(rod(p, q, 19), axcyl(p, q, 38, 38, 0., .1), axcyl(p, q, 34, 38, .9, 1.))
    af, ar, yw = A.AF, A.AR, A.YW - 95
    put("Driveshaft_FL", half((af, -118, za), (af, yw, 332)), "STEEL")
    put("Driveshaft_FR", half((af, yg0, za), (af, -yw, 332)), "STEEL")
    put("Driveshaft_RL", half((ar, 250, A.Z_RDIFF - 2), (ar, yw, 332)), "STEEL")
    put("Driveshaft_RR", half((ar, -458, A.Z_RDIFF - 2), (ar, -yw, 332)), "STEEL")
    # ---- 燃料: メインフープの後ろの燃料セル、給油口までの首、ポンプ、配管 ----
    put("Fuel_cell", rb(A.X_CELL0, A.X_CELL1, -250, 250, A.Z_LOAD, 760, 24, "|Y"), "SILVER")
    put("Fuel_cap_plate", disc_z(-520, 80, 760.5, 774, 62), "STEEL")
    put("Fuel_pump", disc_z(-700, -90, 760.5, 822, 40), "DARK")
    put("Fuel_filler_neck", pipe([(-484, -250.5, 708), (-484, -330, 708), (-560, -400, 740), (-740, -600, 800), (-845, -800, 850), (-847, -835.5, 850)], 22), "STEEL")
    put("Fuel_line", pipe([(-520, -250.5, 540), (-520, -300, 540), (-470, -300, 540), (-426.6, -300, 540)], 8), "STEEL")      # セルの側面から出て、荷室の床の上を通って仕切り壁の荷室側の内張りの面（X=-426）まで


def chassis(K, C, P):
    """床・トンネル・補助フレーム・スキッドプレート・塔・荷室の床を部品リストに加える"""
    def put(n, shape, col, mat="metal"):
        v = shape.val() if isinstance(shape, cq.Workplane) else shape
        assert v.Volume() > 1., n + " の体積が空"
        P.append(K.part(n, "chassis", 1, C[col], cq.Workplane(obj=v), mat))
    yp, ye = A.Y_PROP, A.Y_EXH
    zs = lambda x: A.Z_PROP_M + (A.Z_PROP_F - A.Z_PROP_M) * (x - A.X_PROP_M) / (A.X_PROP_F - A.X_PROP_M)        # 推進軸（前）の中心の高さ（中央支承で少し下がる）
    zr = lambda x: A.Z_PROP_M + (A.Z_PROP_R - A.Z_PROP_M) * (x - A.X_PROP_M) / (A.X_PROP_R - A.X_PROP_M)        # 推進軸（後）の中心の高さ（後デフへ向かって上がる）
    def cover(p, q, r, w):
        """中空の覆い（両端が開いた管）。中心線 p→q、外半径 r、壁の厚さ w"""
        d = np.array(q, float) - np.array(p, float); d /= np.linalg.norm(d)
        e = lambda a_, b_: tuple(float(v) for v in (np.array(a_, float) + b_ * d))
        return rod(tuple(p), tuple(q), r).cut(rod(e(p, -2.), e(q, 2.), r - w))
    x0, x1 = A.X_BULK + 2., A.X_FW - 2.                     # 両端は仕切り壁・防火壁の内側の面のすぐ内側
    # 推進軸のトンネルは中空の覆いにした（継手の所は内半径55 = 継手の半径44 + 11、外半径58、壁3）。前後2本の軸に沿った管、その両側の床のへり（Z 331〜335）、
    # 下のスキッドプレートに載る2つの台からなる。中央支承（X=-250±14）の所は開いている（3巡目。以前は中が詰まった塊で、軸が7割埋まっていた）
    # 継手（半径44）のある所（X=-90 より後ろ）は外半径58・内半径55、それより前（軸は半径30だけ）は外半径46・内半径40。
    # 前側を細くしたのは、コドライバー席の台の板（下端 Z=384）に届かないようにするため（X=310 で上端 381.9）
    tp = uni(cover((A.X_PROP_M + 15, yp, zs(A.X_PROP_M + 15) + .5), (-90, yp, zs(-90) + .5), 58, 3),
             cover((-90, yp, zs(-90) + .5), (x1, yp, zs(x1) + .5), 46, 6),
             cover((x0, yp, zr(x0) + .5), (A.X_PROP_M - 15, yp, zr(A.X_PROP_M - 15) + .5), 58, 3),
             *[box(x0, -90, yp + sg * 54, yp + sg * 76, 331, 335) for sg in (-1, 1)], *[box(-90, x1, yp + sg * 42, yp + sg * 76, 331, 335) for sg in (-1, 1)],
             *[box(x - 15, x + 15, yp - 20, yp + 20, 260, zs(x) + .5 - 44) for x in (500.,)], *[box(x - 15, x + 15, yp - 20, yp + 20, 260, zr(x) + .5 - 56) for x in (-330.,)])
    te = uni(cover((x0, ye, 334.5), (x1, ye, 334.5), 46, 6), *[box(x0, x1, ye + sg * 42, ye + sg * 76, 331, 335) for sg in (-1, 1)],
             *[box(x - 15, x + 15, ye - 20, ye + 20, 260, 290) for x in (500., -330.)])     # 排気のトンネル: 内半径40（管は半径28）、外半径46、壁6
    put("Floor_pan", box(A.X_BULK + 3, A.X_FW - 3, -620, 620, 320, A.Z_FLOOR).cut(uni(box(A.X_BULK - 5, A.X_FW + 5, yp - 76, yp + 76, 299, 500), box(A.X_BULK - 5, A.X_FW + 5, ye - 76, ye + 76, 299, 500))), "DARK", "plastic")
    put("Tunnel_prop", tp, "GRAPH", "fabric"); put("Tunnel_exh", te, "GRAPH", "fabric")
    put("Heat_shield_exh", rod((-90, ye, 334.5), (340, ye, 334.5), 40).cut(rod((-95, ye, 334.5), (345, ye, 334.5), 36)).intersect(box(-90, 340, ye - 36, ye + 36, 350, 400)).val(), "SILVER")     # 排気のトンネルの内側の天井に沿った4 mm厚の遮熱板（左の座席の下）
    # スキッドプレート3枚（機関室・客室・荷室の下）。泥が流れ落ちる縦の溝と、沈み穴（締め具の頭が出ないように沈めた穴）を掘る。底は Z=252 のまま
    def skid(x0, x1, y0, plan=()):
        g = uni(*[box(x0 - 5, x1 + 5, y - 6, y + 6, 247, 256) for y in plan])                        # 幅12・深さ4の縦の溝
        d = uni(*[disc_z(x, y, 248, 255, 11) for x in np.arange(x0 + 45., x1 - 20., 170.) for y in (-(y0 - 28.), y0 - 28.)])   # 両端の列の沈み穴（深さ3）
        return g, d
    # 前端はスプリッター（X 1890〜2090）の手前で止める。前隅にはロアアームの支点の横棒（Y 416〜444）の切り欠きを開ける
    gr, dm = skid(950, 1890, 545, (-250., 0., 250.))
    put("Skid_plate_front", prism_xy([(950, -432), (1560, -432), (1610, -545), (1890, -545), (1890, 545), (1610, 545), (1560, 432), (950, 432)], 252, 260).cut(uni(gr, dm, *[box(940, 1090, sg * 400, sg * 450, 240, 270) for sg in (-1, 1)])), "SILVER")
    for n, x0, x1 in (("mid", -380., 900.), ("rear", -870., -380.)):
        gr, dm = skid(x0, x1, 500., (-380., -170., 170., 380.))
        put("Skid_plate_" + n, box(x0, x1, -500, 500, 252, 260).cut(uni(gr, dm, *([box(870, 901, sg * 395, sg * 501, 240, 270) for sg in (-1, 1)] if n == "mid" else []))), "SILVER")
    # ---- 制動・クラッチ: 倍力装置なしのマスターシリンダ2個を防火壁の機関室側に、ペダルの真後ろに付ける（ペダルからはロッドで押す）。
    # 油の容器は小さくしてシリンダの上に載せる。ブレーキ側は上方がエアボックス（Z=620〜）、外側がステアリングの軸なので、内側の上に低く置く ----
    for n, y, r in (("Brake", A.Y_DRV, 22.), ("Clutch", 470., 20.)):
        put(n + "_master", uni(disc_x(y, 572., 730., 856. if n == "Brake" else 846., r), disc_x(y, 572., 730., 746., r + 5)), "STEEL")     # 後端は防火壁の機関室側の面（X=730）に触れて付く
        put(n + "_pushrod", rod((612., y, 584.), (734., y, 572.), 7), "SILVER")
    put("Brake_reservoir", rb(770., 820., 322., 360., 592.5, 612., 8, "|Z"), "WHITE", "plastic")
        # ECUの上面から防火壁に沿って渡り、補機類の上を通ってターボの下くぐり、機関の後ろ面のタイミングカバーの面（X=1230）の手前で止まる
    put("Harness_engine", pipe([(760, -456, 812.5), (760, -456, 846), (785, -300, 848), (748, -120, 846), (748, 420, 840), (790, 412, 770), (900, 410, 745), (990, 415, 690), (1040, 430, 600), (1050, 420, 540), (1180, 405, 535), (1223, 392, 480)], 11), "STEEL", "metal")   # ECU から防火壁の機関室側を横切って、補機類の上を通って機関の前まで渡る配線の束
    put("Clutch_reservoir", rb(770., 820., 448., 492., 592.5, 636., 8, "|Z"), "WHITE", "plastic")
    for n, s in (("L", 1), ("R", -1)):
        put("Front_rail_" + n, box(962, 1860, s * 385, s * 430, 260, 300), "DARK")
        put("Arm_bracket_rear_" + n, box(-1445, -1405, s * 395, s * 440, 250, 470), "DARK")
    put("Engine_mount_L", uni(box(1395, 1445, A.Y_BLK1, A.Y_BLK1 + 16, 300, 404.5), box(1395, 1445, A.Y_BLK1 + 16, 428, 298, 312)), "STEEL")     # 立てた板はタイミングカバーの下面（Z=405）の手前で止まる
    put("Engine_mount_R", box(1500, 1560, -430, A.Y_GEAR0 + 4, 300, 340), "STEEL")     # 下端は右のフレームレールの上面（Z=300）に載る
    # 下端はスキッドプレートの上面（Z=260）から。推進軸の覆い（半径58）・触媒（半径58）・ブーツの通る窓を開ける
    put("Front_crossmember_rack", box(900, 962, -470, 470, 260, 430).cut(uni(box(899, 963, yp - 66, yp + 66, zs(931) - 66, zs(931) + 66), box(899, 963, ye - 64, ye + 64, 270, 398), *[box(899, 963, sg * 410, sg * 471, 420, 431) for sg in (-1, 1)])), "DARK")
    put("Front_crossmember_rad", box(1845, 1875, -470, 470, 300, 400), "DARK")
    put("Rear_crossmember", box(-905, -845, -470, 470, 260, 430).cut(uni(box(-906, -844, yp - 66, yp + 66, zr(-875) - 66, zr(-875) + 66), box(-906, -844, ye - 36, ye + 36, 298, 370))), "DARK")     # 推進軸の覆いと排気管（半径28）の通る窓
    for n, xa, m in (("FL", A.AF, 1.), ("FR", A.AF, 1.), ("RL", A.AR, -1.), ("RR", A.AR, -1.)):
        """コイルオーバーの塔。上面の円板と2本の脚（補助フレームの上・荷室の床の上）。脚はコイルばねの外側（軸から88.5 mm以上）で、前塔はラック・ブーツ・タイロッドより前（X≥952）、天板の下には前側にも小さな受け板がある。下端は前塔がフレームレールの上面（Z=300）で Y=428 と 417（分配装置の出力軸の歯車 Y ±402 の外側）、後塔が荷室の床。脚はブーツ（X 884〜976）より前（3巡目）"""
        s = 1 if n.endswith("L") else -1; x = xa - m * A.X_TOWER; za_ = 300 if m > 0 else A.Z_LOAD
        xa_, xb_ = sorted((x + m * 70, x + m * 135))
        put("Shock_tower_" + n, uni(disc_z(x, s * 505, 790, 832, 105), box(x - 50, x + 50, s * 455, s * 555, 780, 792), box(xa_, xb_, s * 415, s * 520, 780, 792),
                                   rod((x + m * 102, s * 445, 790), (x + m * 128, s * 428, za_), 13), rod((x + m * 95, s * 505, 790), (x + m * 165, s * 417, za_), 13)), "STEEL")
    # 後デフの支え: デフの前面の形に切り欠いた2枚の板で、デフを後ろのクロスメンバー（X=-905..-845）に受ける（外側は Y -440..-410、内側は Y -270..-245。推進軸の両側）
    dif = disc_y(A.AR, -458, -242, A.Z_RDIFF, A.R_RDIFF)
    put("Rear_diff_mount_out", box(-1175, -905, -440, -410, 350, 430).cut(dif), "DARK"); put("Rear_diff_mount_in", box(-1250, -905, -270, -245, 312, 412).cut(uni(dif, disc_y(A.AR, -242, 250, A.Z_RDIFF - 1, 50))), "DARK")     # 外側の板の下端は Z=350（右のトーリンク・ロアアームの上）
    # ---- 荷室: 床・スペアのくぼみ・バッテリー箱・工具箱・ジャッキ ----
    put("Load_floor", box(-1966, A.X_BULK - 36, -640, 640, 470, A.Z_LOAD).cut(disc_z(A.X_SPARE, A.Y_SPARE, 460, 495, 345)), "DARK", "plastic")
    put("Spare_well", uni(disc_z(A.X_SPARE, A.Y_SPARE, 348, 356, 344), disc_z(A.X_SPARE, A.Y_SPARE, 356, 470, 344).cut(disc_z(A.X_SPARE, A.Y_SPARE, 355, 471, 338))), "DARK", "plastic")
    put("Battery_box", rb(-810, -660, -630, -470, 485, 660, 8, "|Y").cut(box(-802, -668, -622, -478, 560, 670)), "DARK")
    put("Tool_box", rb(-800, -650, 480, 620, A.Z_LOAD, 660, 8, "|Y"), "DARK")
    P.append(K.part("Battery", "electronics", 1, C["DARK"], box(-795, -675, -610, -490, 486, 640), "plastic"))     # 箱の底（Z=485）の上に載る


def spare(K, C, P):
    """荷室のくぼみに寝かせたスペアタイヤとリム（四隅と同じ大きさ。どこでも替えられる）"""
    from carrun import local
    lo = local(); t, barrel, spokes, cap = lo["Tyre"][0], lo["Rim_barrel"][0], lo["Rim_spokes"][0], lo["Rim_cap"][0]     # 四隅と同じ作り置きの形（もう一度タイヤを作らない）
    for n, sh, col, mat in (("Spare_tyre", t, "BLACK", "rubber"), ("Spare_rim", uni(barrel, spokes), "SILVER", "metal"), ("Spare_cap", cap, "LIME", "plastic")):
        s = sh.val() if isinstance(sh, cq.Workplane) else sh
        P.append(K.part(n, "trunk", 1, C[col], cq.Workplane(obj=s.rotate(V((0, 0, 0)), V((1, 0, 0)), 90).translate((A.X_SPARE, A.Y_SPARE, 456))), mat))
