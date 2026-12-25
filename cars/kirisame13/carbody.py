"""carbody: キリサメの外板の元になる貝殻（2巡目）。断面をX方向にロフトして面を作り、そこから部品を切り出す。
断面は「下の中心 → 底 → 肩 → 上の中心」へ向かう右半分の点列で定義し、左半分は鏡映して作る。
各関数は点列のリスト（1要素=1本の辺）を返す。隣り合う辺は端点を共有する。
駆動方式が形に効いている所: 機関室は前車軸の上まで短く、タイヤハウスの内壁はタイヤを切ったときの届く範囲より内側に置く"""
import numpy as np, cadquery as cq
from scipy.interpolate import PchipInterpolator as Pchip
from carutil import V, box, bez, prism_xz, prism_xy, prism_yz, loft_half, uni
import carlay as A

# ---- 主寸法（mm）----
XF, XR, AF, AR = A.XF, A.XR, A.AF, A.AR
ZROOF = A.ZROOF                       # ルーフ面の高さ
X_COWL, X_RF, X_RR, X_GT = A.X_COWL, A.X_RF, A.X_RR, A.X_GT   # ウインドシールド下端・ルーフ前後端・リアガラスの下端
X_FW, X_BULK, X_WS = A.X_FW, A.X_BULK, 760.       # 防火壁・燃料室との仕切り壁・カウル（上部の前端）
H_TAIL = 70.                          # テールゲートの上端がウエスト線から立ち上がる高さ
ARCH_R = A.ARCH_R
T_SKIN = 22.                          # 外板の厚み
X_BAND = 380.                         # タイヤハウスの内壁が車軸から後ろ（前輪）へ伸びる長さ

W = Pchip([XR, -1700, -1250, -600, 0, 600, 1250, 1700, 1950, XF], [780, 840, 852, 862, 862, 860, 848, 836, 770, 650])
ZT = Pchip([XR, -1560, -900, -390, 300, 620, 760, 1100, 1400, 1650, 1800, 1900, XF], [1020, 1020, 990, 965, 945, 915, 896, 890, 888, 870, 835, 760, 722])     # ウエストラインはAピラーから後ろへ35 mm高くし、窓の高さを屋根の3割弱に収める
ZB = Pchip([XR, -1780, -1500, 1500, 1900, XF], [312, 300, 294, 294, 302, 315])
SW = Pchip([XR, -1300, 0, 1300, XF], [135, 150, 150, 150, 110])     # 最広部から肩までの寄り


def dish(x):
    """ボンネットの中央がフェンダーの肩よりどれだけ低いか。カウルの手前で 4 mm、機関の上で 29 mm、鼻先で 12 mm"""
    up = min(1., max(0., (x - A.X_HOOD_R) / 140.)); dn = min(1., max(0., (1955. - x) / 130.))
    return 4. + 25. * up * dn


def g_sweep(s):
    """0→1 のなめらかな上昇曲線。始まりは角度があり（ガラスの付け根）、終わりは傾き0（ルーフに接続）"""
    return s + np.sin(np.pi * s) / np.pi


def ztg(x):
    """上部（ガラス・ルーフ）の中心高さ。ウインドシールドとリアガラスはルーフに滑らかにつながる"""
    if x >= X_RF:
        s = min(1., max(0., (X_COWL - x) / (X_COWL - X_RF))); return float(ZT(x)) + (ZROOF - float(ZT(x))) * g_sweep(s)
    if x <= X_RR:
        s = min(1., max(0., (X_RR - x) / (X_RR - X_GT))); return ZROOF - (ZROOF - float(ZT(XR)) - H_TAIL) * s ** 2
    return ZROOF


def par(x):
    """断面xの主要点。hw:最広半幅 / zb:下端 / zt:ウエスト・ボンネット線 / yh:肩（ボンネットの端）の半幅"""
    hw = float(W(x)); zb = float(ZB(x)); zt = float(ZT(x))
    return dict(hw=hw, zb=zb, zt=zt, rb=min(45., hw * .2, (zt - zb) * .3), yh=hw - float(SW(x)), yg=hw - float(SW(x)) - 20.)


def gpar(x):
    """上部の主要点。yr:ルーフふち（A・Dピラーの上）の半幅 / crown:ルーフの中央の膨らみ"""
    p = par(x); zt = float(ztg(x)); h = zt - p["zt"]; t = min(1., h / 434.)
    wk = (37 + 28 * t) if x >= X_RF - 1 else ((40 + 25 * t) if x <= X_RR + 1 else 65.)
    return dict(p, zt=zt, h=h, yr=p["yg"] - wk, crown=28 * t ** .7)


def d_lower(x):
    """下側（ボンネット〜ロッカー〜テール）の外周。右半分の点列4本（底の直線・隅の丸み・側面・上面）"""
    p = par(x); hw, zb, zt, rb, yh = p["hw"], p["zb"], p["zt"], p["rb"], p["yh"]; ds = dish(x)
    a = np.radians(np.linspace(-90, 0, 5))
    return ([(0., zb), (hw - rb, zb)],
            [(hw - rb + rb * np.cos(q), zb + rb + rb * np.sin(q)) for q in a],
            bez([(hw, zb + rb), (hw + 4, zb + .55 * (zt - zb)), (hw - 12, zt + 5), (yh, zt)], 18),
            bez([(yh, zt), (yh * .62, zt - 5 - .6 * ds), (yh * .26, zt - 5 - ds), (0., zt - 5 - ds)], 10))


def d_glass(x, drop=0.):
    """上部（側面のガラス面・ルーフ面）の外周。右半分の点列3本。drop: 下端をさらに下へ（下側との重なり）"""
    g = gpar(x); yg, zb, zt, yr, h, c = g["yg"], g["zt"] - g["h"] - drop, g["zt"], g["yr"], g["h"] + drop, g["crown"]
    return ([(0., zb), (yg, zb)],
            bez([(yg, zb), (yg + 8, zb + .4 * h), (yr + 2, zt - c - .3 * h), (yr, zt - c)], 14),
            bez([(yr, zt - c), (yr - 150, zt - 2), (yr * .4, zt), (0., zt)], 11))


def end_tangent(P, at_start):
    """点列 P の端での接線の向き（曲線の進む向き）。at_start なら始点、そうでなければ終点。隣の3点から放物線で見積もる"""
    P = np.asarray(P, float)
    if len(P) < 3: t = P[-1] - P[0]; return t / np.linalg.norm(t)
    if not at_start: return -end_tangent(P[::-1], True)
    a, b, c = P[0], P[1], P[2]; h1 = np.linalg.norm(b - a); h2 = np.linalg.norm(c - b)
    t = -((2 * h1 + h2) / ((h1 + h2) * h1)) * a + ((h1 + h2) / (h1 * h2)) * b - (h1 / ((h1 + h2) * h2)) * c
    return t / np.linalg.norm(t)


def offset(segs, d):
    """点列全体を車体の内側へ d だけ平行移動した点列を返す。
    辺のつなぎ目では、両側の曲線を d だけ寄せた線の交点を使い、交点を越える点（とがった余分）は落とす"""
    P = np.array([q for i, s in enumerate(segs) for q in (s if i == 0 else s[1:])], float)
    E = np.diff(P, axis=0); E /= np.linalg.norm(E, axis=1, keepdims=True); N = np.stack([-E[:, 1], E[:, 0]], 1)
    Q = P.copy(); Q[0] += d * N[0]; Q[-1] += d * N[-1]
    if abs(P[0][0]) < 1e-9: Q[0] = P[0] + d * np.array([0., 1.])
    if abs(P[-1][0]) < 1e-9: Q[-1] = P[-1] + d * np.array([0., -1.])
    for i in range(1, len(P) - 1):
        m = N[i - 1] + N[i]; Q[i] += d * m / float(1 + N[i - 1] @ N[i])
    drop = np.zeros(len(P), bool); corner = {}; k = 0
    for i, s in enumerate(segs):
        if i: corner[k - 1] = i
        k += len(s) if i == 0 else len(s) - 1
    for i, j in corner.items():
        Aq = np.asarray(segs[j - 1], float); Bq = np.asarray(segs[j], float)
        ta = end_tangent(Aq, False); tb = end_tangent(Bq, True)
        na = np.array([-ta[1], ta[0]]); nb = np.array([-tb[1], tb[0]])
        den = ta[0] * tb[1] - ta[1] * tb[0]
        if abs(den) < 0.03: m = na + nb; Q[i] = P[i] + d * m / float(1 + na @ nb); continue
        PA, PB = P[i] + d * na, P[i] + d * nb
        C = PA + ta * float(((PB - PA)[0] * tb[1] - (PB - PA)[1] * tb[0]) / den); Q[i] = C
        for k in range(i - 1, 0, -1):
            if k in corner or float((Q[k] - C) @ ta) <= 0.: break
            drop[k] = True
        for k in range(i + 1, len(P) - 1):
            if k in corner or float((Q[k] - C) @ tb) >= 0.: break
            drop[k] = True
    keep = ~drop; out = []; k = 0
    for i, n in enumerate(len(s) for s in segs):
        m = n if i == 0 else n - 1
        out.append([tuple(q) for q in ([Q[k - 1]] if i else []) + [Q[t] for t in range(k, k + m) if keep[t]]]); k += m
    return out


def coarse(segs, ns):
    """各点列を長さが等しい n 個の点に詰め直し、(点列, 始点の向き, 終点の向き) を返す。2点の辺は向きなし"""
    out = []
    for s, n in zip(segs, ns):
        if len(s) < 3 or n < 3: out.append(([tuple(q) for q in s], None, None)); continue
        P = np.asarray(s, float); L = np.concatenate([[0.], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); u = np.linspace(0., L[-1], n)
        Q = np.stack([np.interp(u, L, P[:, 0]), np.interp(u, L, P[:, 1])], 1); Q[0], Q[-1] = P[0], P[-1]
        t0 = P[1] - P[0]; t1 = P[-1] - P[-2]
        out.append(([tuple(q) for q in Q], tuple(t0 / np.linalg.norm(t0)), tuple(t1 / np.linalg.norm(t1))))
    return out


STEP_L, STEP_G = 35., 35.                                # 断面の間隔（mm）。下側はX方向、上部は面に沿った長さ。
# 70 mm だったときは、なめらかなロフトが断面の間でへこんだり盛り上がったりした（ボンネットの X 950〜1000 で 99 mm の凹み、鼻先で 24 mm の盛り上がり）。
# 35 mm にしたら設計の断面からのずれは 4 mm 以内に収まった（2巡目の検査で見つかった）
KEYS = [XR, X_GT, X_RR, X_RF, X_BULK - 30., X_BULK, X_FW, X_WS, X_COWL, AF, AR, XF]


def arc_stations(a, b, step):
    """中心線 (x, ztg(x)) に沿って長さ step ごとの断面位置（b から a へ。端を含む）"""
    xs = np.linspace(b, a, 4000); z = np.array([ztg(x) for x in xs])
    L = np.concatenate([[0.], np.cumsum(np.hypot(np.diff(xs), np.diff(z)))])
    return list(np.interp(np.arange(0., L[-1], step), L, xs)) + [a]


_cand = sorted(set(round(float(x), 3) for x in [XR, XF] + list(np.arange(XR + STEP_L, XF, STEP_L)) + KEYS + arc_stations(X_WS, X_GT, STEP_G)))
XS = []
for x in _cand:                                          # 20 mm 未満の近い断面は固定の断面を優先して除く
    if XS and x - XS[-1] < 20.:
        if x in KEYS and XS[-1] not in KEYS: XS[-1] = x
        continue
    XS.append(x)


def stations(a, b, xs=XS):
    """xs のうち a..b に入るものを取り、両端に a・b を加える（a から b へ並ぶ）"""
    lo, hi = min(a, b), max(a, b); out = [lo] + sorted(set(round(x, 3) for x in xs if lo + 1e-6 < x < hi - 1e-6)) + [hi]
    return out if a <= b else out[::-1]


def loft_lower(a, b, d=0.):
    """下側のロフト。d>0 で内側へ d 寄せた面（内板・板厚の計算用）"""
    f = (lambda x: coarse(d_lower(x), (2, 5, 9, 5))) if d == 0 else (lambda x: coarse(offset(d_lower(x), d), (2, 5, 9, 5)))
    return loft_half(stations(a, b), f).val()


def loft_glass(a, b, d=0., drop=0.):
    """上部のロフト。drop: 下端を下側のロフトの中へ沈める（両者を重ねて1つの形にするため）"""
    f = (lambda x: coarse(d_glass(x, drop), (2, 8, 6))) if d == 0 else (lambda x: coarse(offset(d_glass(x, drop), d), (2, 8, 6)))
    return loft_half(stations(a, b), f).val()


# ---------------- タヤハウスの内壁 ----------------
def off_open(pts, d):
    """開いた折れ線 pts [(y,z)] の各点を、進む方向の左へ d だけ動かす（内壁の厚みを作る）"""
    P = np.asarray(pts, float); E = np.diff(P, axis=0); E /= np.linalg.norm(E, axis=1, keepdims=True); N = np.stack([-E[:, 1], E[:, 0]], 1)
    out = [P[0] + d * N[0]]
    for i in range(1, len(P) - 1):
        m = N[i - 1] + N[i]; out.append(P[i] + d * m / float(1 + N[i - 1] @ N[i]))
    out.append(P[-1] + d * N[-1]); return [tuple(q) for q in out]


FRONT_PROF = [(y, z) for z, y in A.FRONT_WALL] + [(860., 900.)]   # 前輪の内壁: タイヤに面する面 (|y|, z)。carlay.FRONT_WALL は (z, |y|) で書いてある。上端はボンネットの裏まで
REAR_PROF = [(A.REAR_WALL_Y, 300.), (A.REAR_WALL_Y, 940.)]


def wall_band(xa, prof, x0, x1, t=6.):
    """内壁の帯（厚さ t、タイヤの側の面が prof）。X は x0..x1"""
    return prism_yz(prof + off_open(prof, t)[::-1], x0, x1).val()       # 帯は prof より内側（タイヤと反対側）に厚み t


def out_region(xa, prof, x0, x1):
    """内壁の外側（タイヤのある側）の領域。アーチを挖るときに使う"""
    return prism_yz(prof + [(1300., prof[-1][1]), (1300., 200.), (prof[0][0], 200.)], x0, x1).val()


def voids(d=T_SKIN, ruled=True):
    """外板の内側に入る空洞（車内・荷室・機関室・窓とルーフの内側）。返す値は、この順で1つずつ挖るためのソリッドのリスト。
    前後のタイヤハウスの内壁（帯）だけは空洞から除いて残す。
    空洞は断面間を直線で結んだロフト（ruled）で作る。なめらかなロフトだと、風防の付け根のように断面の形が急に変わるところで
    面が外へふくらみ、肩の外板に細い割れ目が入って、あとの演算が不安定になった（2巡目）"""
    drop = 60.
    L = lambda a, b, dd, r=True: loft_half(stations(a, b), lambda x: coarse(offset(d_lower(x), dd), (2, 5, 9, 5)), r).val()
    cab = L(X_BULK, X_FW, d, False)                                               # 下側の空洞はなめらかなロフトで問題ない
    inn = {AF: L(XR + 18., X_BULK - 30., d, False), AF - 1.: L(X_FW + 40., XF - 45., d, False)}     # 荷室・機関室
    for xa, prof, lo, hi in ((AF, FRONT_PROF, AF - X_BAND, AF + 440.), (AR, REAR_PROF, AR - 440., AR + 460.)):
        for sg in (1, -1):
            b = wall_band(xa, prof, lo, hi)
            if xa == AF: b = b.cut(cq.Solid.makeCylinder(48., 60., V((A.X_RACK, 410., A.Z_RACK)), V((0, 1, 0))))     # ステアリング・ラックとタイロッドが通り抜ける穴
            b = b if sg > 0 else b.mirror("XZ")
            q = inn[AF if xa == AF else AF - 1.].intersect(b); inn[AF if xa == AF else AF - 1.] = inn[AF if xa == AF else AF - 1.].cut(q)
    trk, bay = inn[AF], inn[AF - 1.]
    f = lambda x: coarse(offset(d_glass(x, drop), d), (2, 8, 6))
    top = [loft_half(stations(a, b), f, ruled).val() for a, b in ((X_GT + 24., X_BULK - 30.), (X_BULK, X_FW), (X_FW, X_WS - 24.))]
    return [cab, trk, bay] + top


def arches(r=ARCH_R):
    """4つのウィールアーチを挖る円筒（車軸を中心にY方向へ伸びる）。内壁の外側だけを挖る"""
    s = None
    for xa, prof, lo, hi in ((AF, FRONT_PROF, AF - X_BAND - 2., AF + 440.), (AR, REAR_PROF, AR - 442., AR + 440.)):
        for sg in (1, -1):
            reg = out_region(xa, prof, lo, hi); reg = reg if sg > 0 else reg.mirror("XZ")
            c = cq.Solid.makeCylinder(r, 1000, V((xa, 0, A.TYRE_R)), V((0, sg, 0))).intersect(reg)
            s = c if s is None else s.fuse(c)
    return s


def outer():
    """外板の全文形状（ボンネット〜テールの下側と、窓・ルーフの上部を重ねたもの）"""
    return loft_lower(XR, XF).fuse(loft_glass(X_GT, X_WS, drop=12.))


def shell(d=T_SKIN):
    """外板の全文形状から、車内・荷室・機関室・窓の内側の空洞とウィールアーチを挖った貝殻"""
    s = outer()
    for v in voids(d): s = s.cut(v)
    return s.cut(arches())


def skin(a, b, d=25.):
    """外板の表面から d mm までの薄い層（外板と同じ形）。脱着するフェンダーなど、外板だけを切り出すときに使う"""
    return loft_lower(a, b).cut(loft_lower(a - 10., b + 10., d))


# ---------------- 外板の薄板・枠など（部品の元になる形） ----------------
def belt(x):
    return float(ZT(x))


def d_arch(x, d0=12., d1=22., drop=0.):
    """上部の外板の外側から d0〜d1 mm の間にある薄いアーチ形の断面（中心→ルーフふち→側面の下端→内側へ戻る）"""
    g0, g1 = offset(d_glass(x, drop), d0), offset(d_glass(x, drop), d1)
    t0, s0, s1, t1 = g0[2], g0[1], g1[1], g1[2]
    return coarse([list(t0[::-1]), list(s0[::-1]), [s0[0], s1[0]], s1, t1], (6, 8, 2, 8, 6))


def ring_lower(a, b, d0, d1):
    """下側の外板の薄板（内張りやライバリーに使う）。X は a..b。外側から d0〜d1 mm の位置にある（d0<0 で外側へ盛る）。
    外側のソリッドから、わずかに内側で両端を長くしたソリッドを引いて作る（面が重ならないので安定する）"""
    f = lambda x, d: coarse(offset(d_lower(x), d), (2, 5, 9, 5))
    return loft_half(stations(a, b), lambda x: f(x, d0)).val().cut(loft_half(stations(a - 40., b + 40.), lambda x: f(x, d1)).val())


def arch(a, b, d0=12., d1=22., drop=0.):
    """上部の外板の薄板（ガラスや内張りの元）。X は a..b。外側から d0〜d1 mm の位置にある"""
    return loft_half(stations(a, b), lambda x: d_arch(x, d0, d1, drop)).val()


def inset_rect(r, m):
    return (r[0] + m, r[1] - m, r[2] + m, r[3] - m)


def rect_wire(x0, x1, y0, y1, z):
    return cq.Wire.makePolygon([V((x0, y0, z)), V((x1, y0, z)), V((x1, y1, z)), V((x0, y1, z)), V((x0, y0, z))])


def funnel(z0, r0, z1, r1):
    """高さ z0 の矩形 r0=(x0,x1,y0,y1) と高さ z1 の矩形 r1 を結んだ角柱（フロント/リアガラスの開口）"""
    return cq.Workplane(obj=cq.Solid.makeLoft([rect_wire(*r0, z0), rect_wire(*r1, z1)], True)).val()


def circle_poly(cx, cz, r, n=72):
    """XZ平面の円（多角形で近似）"""
    return [(cx + r * np.cos(a), cz + r * np.sin(a)) for a in np.linspace(0, 2 * np.pi, n, endpoint=False)]


def plan_edge(g=0.):
    """ボンネットの端（肩の内側12 mm）の平面線。g で外側へ広げる"""
    xs = np.linspace(A.X_HOOD_R, 1950., 40)
    return [(x, par(x)["yh"] - 12. + g) for x in xs] + [(1950., 1400.), (A.X_HOOD_R, 1400.)]


def hood_solid(g=0.):
    """ボンネットの範囲。フェンダーの肩の内側（上端の半幅より12 mm内側）で、ボンネット線より下80 mmより上"""
    xs = np.linspace(A.X_HOOD_R, 1950., 40)
    plan = [(x, par(x)["yh"] - 12. - g) for x in xs] + [(x, -(par(x)["yh"] - 12. - g)) for x in xs[::-1]]
    xz = [(x, float(ZT(x)) - 80. - g) for x in xs] + [(1950., 1500.), (A.X_HOOD_R, 1500.)]     # ボンネットの裏（中央は29 mm低い）より十分下から切り出す
    return prism_xy(plan, -1000., 1000.).intersect(prism_xz(xz, -1000., 1000.)).val()


def belt_clip(dz, above, xa=None, xb=None):
    """ウエストライン（ZT）に沿って dz だけずらした線より上（above=True）または下の領域を表す角柱。
    直線で切るとウエストラインが途中で盛り上がる分だけ隙間や出っ張りが出るため、線に沿って切る"""
    xa = X_BULK if xa is None else xa; xb = X_WS - 22. if xb is None else xb
    xs = np.linspace(xa, xb, 30); pts = [(x, belt(x) + dz) for x in xs]
    return prism_xz(pts + ([(xb, 1700.), (xa, 1700.)] if above else [(xb, -100.), (xa, -100.)]), -1000., 1000.).val()


def shell_between(lo_a, lo_b, lo_d, up_a, up_b, up_d, t=3.):
    """空洞の面の内側に張る厚さ t の薄板。空洞（d=lo_d / up_d で作ったソリッド）から、わずかに小さく両端を長くしたソリッドを引く。
    引く方の端面が外に出るので、面が重ならず安定する。返す値は (下側の薄板, 上側の薄板)"""
    fl = lambda x, d: coarse(offset(d_lower(x), d), (2, 5, 9, 5)); fg = lambda x, d: coarse(offset(d_glass(x, 60.), d), (2, 8, 6))
    low = loft_half(stations(lo_a, lo_b), lambda x: fl(x, lo_d)).val().cut(loft_half(stations(lo_a - 40., lo_b + 40.), lambda x: fl(x, lo_d + t)).val())
    up = loft_half(stations(up_a, up_b), lambda x: fg(x, up_d)).val().cut(loft_half(stations(up_a - 40., up_b + 40.), lambda x: fg(x, up_d + t + 2.)).val())
    return low, up


def cap_plate(x0, x1, d=T_SKIN):
    """空洞の断面形をした厚い板（X は x0..x1）。防火壁や仕切り壁の車内側の面に当てる内張りに使う。外板とは演算しない"""
    fl = lambda xx, dd: coarse(offset(d_lower(xx), dd), (2, 5, 9, 5))
    return loft_half(stations(x0, x1), lambda xx: fl(xx, d)).val()
