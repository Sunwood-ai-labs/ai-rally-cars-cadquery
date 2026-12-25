"""carutil: KIRISAME 13 の部品作りで使う補助関数。座標は mm。+X=前、+Y=左、+Z=上、地面 Z=0"""
import numpy as np, cadquery as cq
from scipy.interpolate import PchipInterpolator as Pchip


def V(p):
    p = np.asarray(p, float).reshape(-1)
    return cq.Vector(float(p[0]), float(p[1]), float(p[2]))


def box(x0, x1, y0, y1, z0, z1):
    """最小角と最大角で指定する直方体"""
    return cq.Workplane("XY").box(abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)).translate(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def _cyl(p0, p1, r):
    p0 = np.asarray(p0, float); p1 = np.asarray(p1, float); d = p1 - p0; L = float(np.linalg.norm(d))
    return cq.Solid.makeCylinder(r, L, V(p0), V(d / L))


def rod(p0, p1, r):
    """2点を結ぶ丸棒"""
    return cq.Workplane(obj=_cyl(p0, p1, r))


def tube(p0, p1, r, wall=2.0):
    """2点を結ぶ中空のパイプ（ロールケージなど）"""
    return cq.Workplane(obj=_cyl(p0, p1, r).cut(_cyl(p0, p1, r - wall)))


def disc_y(x, y0, y1, z, r):
    """Y軸に平行な円柱（ホイールやブレーキ）"""
    return cq.Workplane(obj=_cyl((x, y0, z), (x, y1, z), r))


def bez(P, n=10):
    """3次ベジェ曲線上の点（両端を含む n 点。曲率の大きい両端ほど密に取る）"""
    t = (1. - np.cos(np.pi * np.linspace(0, 1, n))) / 2; t[0], t[-1] = 0., 1.; t = t[:, None]; P = np.asarray(P, float)   # 両端ほど密
    Q = (1 - t) ** 3 * P[0] + 3 * (1 - t) ** 2 * t * P[1] + 3 * (1 - t) * t ** 2 * P[2] + t ** 3 * P[3]
    return [tuple(q) for q in Q]


def mir(s):
    """左右対称の複製（Y=0の面で鏡映）"""
    return s.mirror("XZ")


def prism_xz(poly, y0, y1):
    """XZ平面の多角形をY方向へ押し出した角柱（y0 から y1 まで）"""
    pts = [V((x, 0, z)) for x, z in poly] + [V((poly[0][0], 0, poly[0][1]))]
    f = cq.Face.makeFromWires(cq.Wire.makePolygon(pts))
    return cq.Workplane(obj=cq.Solid.extrudeLinear(f, V((0, y1 - y0, 0))).translate(V((0, y0, 0))))


def prism_xy(poly, z0, z1):
    """XY平面の多角形をZ方向へ押し出した角柱"""
    pts = [V((x, y, 0)) for x, y in poly] + [V((poly[0][0], poly[0][1], 0))]
    f = cq.Face.makeFromWires(cq.Wire.makePolygon(pts))
    return cq.Workplane(obj=cq.Solid.extrudeLinear(f, V((0, 0, z1 - z0))).translate(V((0, 0, z0))))


def prism_yz(poly, x0, x1):
    """YZ平面の多角形をX方向へ押し出した角柱"""
    pts = [V((0, y, z)) for y, z in poly] + [V((0, poly[0][0], poly[0][1]))]
    f = cq.Face.makeFromWires(cq.Wire.makePolygon(pts))
    return cq.Workplane(obj=cq.Solid.extrudeLinear(f, V((x1 - x0, 0, 0))).translate(V((x0, 0, 0))))


def shrink(poly, d):
    """多角形の各辺を内側へ d だけ寄せる（d<0 で外側へ広げる）。凸多角形用"""
    P = np.asarray(poly, float); n = len(P); s = 1 if np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]) > 0 else -1
    out = []
    for i in range(n):
        a, b, c = P[i - 1], P[i], P[(i + 1) % n]
        e1 = b - a; e1 /= np.linalg.norm(e1); e2 = c - b; e2 /= np.linalg.norm(e2)
        n1 = s * np.array([-e1[1], e1[0]]); n2 = s * np.array([-e2[1], e2[0]])
        m = n1 + n2; m /= np.linalg.norm(m); m /= max(0.35, float(m @ n1))
        out.append(tuple(b + d * m))
    return out


def line_x(poly, k):
    """閉じた多角形の k 番目の辺（始点→終点, 単位ベクトル）"""
    P = np.asarray(poly, float); a = P[k]; b = P[(k + 1) % len(P)]; e = b - a
    return a, b, e / np.linalg.norm(e)


def cross(p, e, q, f):
    """直線 p+t e と 直線 q+s f の交点"""
    A = np.array([e, -f]).T; t = np.linalg.solve(A, np.asarray(q) - np.asarray(p))
    return tuple(np.asarray(p) + t[0] * np.asarray(e))


def loft_half(stations, segfn, ruled=False, maxn=30):
    """左右対称の断面をロフトする。stations: X座標の列。segfn(x) -> 右半分の辺のリスト
    （下の中心から上の中心へ向かう向き）。各辺は (点列, 始点の向き, 終点の向き)。点列が2点なら直線、
    それ以上なら向きを指定したスプライン。隣り合う辺は端点を共有し、最初と最後の点は中心線 Y=0 にある。
    すべての断面で点の数・パラメータを同じにするので、できる面は軽くなる。
    断面の数が maxn を超えるときは、境目を固定の位置（X = ±1000, 0 に近い断面）で数区間に分けてロフトし、繋ぐ。
    （断面が80前後になると、1回のロフトで面が遠くへ飛んで壊れることがあったため）"""
    wires = []
    for x in stations:
        segs = segfn(x); E = []
        for i, s in enumerate(segs):
            pts, t0, t1 = s
            pts = [tuple(p) for p in pts]
            if i:
                assert abs(pts[0][0] - prev[0]) < 1e-6 and abs(pts[0][1] - prev[1]) < 1e-6, ("端点が繋がっていない", x, i)
                pts = [prev] + pts[1:]
            prev = pts[-1]
            if len(pts) == 2: E.append(cq.Edge.makeLine(V((x, pts[0][0], pts[0][1])), V((x, pts[1][0], pts[1][1]))))
            else: E.append(cq.Edge.makeSpline([V((x, y, z)) for y, z in pts], tangents=[V((0., t0[0], t0[1])), V((0., t1[0], t1[1]))],
                                              parameters=[float(q) for q in np.linspace(0., 1., len(pts))]))
        E += [e.mirror("XZ") for e in reversed(E)]
        wires.append(cq.Wire.assembleEdges(E))
    if ruled or len(wires) <= maxn: return cq.Workplane(obj=cq.Solid.makeLoft(wires, ruled))
    bounds = [0]
    for sm in (-1000., 0., 1000.):
        k = min(range(len(stations)), key=lambda i: abs(stations[i] - sm))
        if 0 < k < len(stations) - 1: bounds.append(k)
    bounds.append(len(stations) - 1); bounds = sorted(set(bounds))
    pieces = []
    for a, b in zip(bounds[:-1], bounds[1:]):
        n = b - a + 1; m = -(-n // maxn)
        pieces += [a + (b - a) * q // m for q in range(1, m)]
    cuts = sorted(set(bounds[:-1] + pieces)); acc = None
    for a, b in zip(cuts, cuts[1:] + [len(stations) - 1]):
        s = cq.Solid.makeLoft(wires[a:b + 1], ruled); acc = s if acc is None else acc.fuse(s)
    return cq.Workplane(obj=acc)


# ---------------- 2巡目で追加した補助 ----------------
def disc_x(y, z, x0, x1, r):
    """X軸に平行な円柱（推進軸・リングギアなど）"""
    return cq.Workplane(obj=_cyl((x0, y, z), (x1, y, z), r))


def disc_z(x, y, z0, z1, r):
    """Z軸に平行な円柱"""
    return cq.Workplane(obj=_cyl((x, y, z0), (x, y, z1), r))


def uni(*shapes):
    """複数の形を1つに合わす（Workplane と Shape を混ぜてよい）。空の引数は無視する"""
    out = None
    for s in shapes:
        if s is None: continue
        v = s.val() if isinstance(s, cq.Workplane) else s
        out = v if out is None else out.fuse(v)
    return cq.Workplane(obj=out)


def _sphere(r, p, r_in=0.):
    """球（r_in>0 で中空の球殻）。makeSphere の既定値は上半分だけなので、上下 −90°〜90° を指定して全球にする"""
    q = cq.Solid.makeSphere(r, V(p), angleDegrees1=-90, angleDegrees2=90)
    return q if not r_in else q.cut(cq.Solid.makeSphere(r_in, V(p), angleDegrees1=-90, angleDegrees2=90))
def pipe(points, r):
    """折れ線に沿って丸棒を並べ、曲がり角を球でつないだ1つの形（管・ホース・ケーブル）。
    棒は角の点まで通し（重なる部分ができるので1つの固体につながる）、角には全球を置く"""
    s = None
    for a, b in zip(points[:-1], points[1:]):
        t = _cyl(a, b, r); s = t if s is None else s.fuse(t)
    for q in points[1:-1]:
        s = s.fuse(_sphere(r, q))
    return cq.Workplane(obj=s)


def tubep(points, r, wall=2.):
    """中空のパイプ（ロールケージやスノーケル）。曲がり角は中空の球殻でつなぐ。
    筒は角の点まで通す。以前は角の手前で止めて上半分だけの球を当てていたので、曲がり角の下側にすきまが開き、
    部品が1つの固体につながっていなかった（2巡目の検査で見つかった）"""
    s = None
    for a, b in zip(points[:-1], points[1:]):
        d = np.asarray(b, float) - np.asarray(a, float); d /= np.linalg.norm(d)
        t = _cyl(a, b, r).cut(_cyl(np.asarray(a, float) - d, np.asarray(b, float) + d, r - wall)); s = t if s is None else s.fuse(t)
    for q in points[1:-1]:
        s = s.fuse(_sphere(r, q, r - wall))
    return cq.Workplane(obj=s)


def gear_poly(rt, rr, n, phase=0.):
    """歯車の平面形（XZ 平面または XY 平面の点列）。rt: 歯先半径, rr: 歯元半径, n: 歯数"""
    out = []
    for k in range(n):
        a = 2 * np.pi * k / n
        for f, q in ((rr, 0.), (rt, .22), (rt, .50), (rr, .72)):
            t = a + 2 * np.pi / n * q; out.append((f * np.cos(t + phase), f * np.sin(t + phase)))
    return out


def gear_y(x, z, y0, y1, rt, n=40, rr=None, bore=0.):
    """軸が Y の平歯車"""
    rr = rr if rr else rt - 14.; s = prism_xz([(x + a, z + b) for a, b in gear_poly(rt, rr, n)], y0, y1).val()
    return s.cut(_cyl((x, y0 - 1, z), (x, y1 + 1, z), bore)) if bore else s


def gear_x(y, z, x0, x1, rt, n=40, rr=None, bore=0.):
    """軸が X の平歯車"""
    rr = rr if rr else rt - 14.
    pts = [V((x0, y + a, z + b)) for a, b in gear_poly(rt, rr, n)]
    s = cq.Solid.extrudeLinear(cq.Face.makeFromWires(cq.Wire.makePolygon(pts + [pts[0]])), V((x1 - x0, 0, 0)))
    return s.cut(_cyl((x0 - 1, y, z), (x1 + 1, y, z), bore)) if bore else s


def _hull2d(P):
    from scipy.spatial import ConvexHull
    return [tuple(P[i]) for i in ConvexHull(np.asarray(P, float)).vertices]


def band(circles, w0, w1, t=5.):
    """複数のプーリー（(x, z, r)。軸は Y）の外側を一周する帯（ファンベルト）。Y は w0..w1、厚さ t"""
    ring = lambda d: [(x + (r + d) * np.cos(a), z + (r + d) * np.sin(a)) for x, z, r in circles for a in np.linspace(0, 2 * np.pi, 90, endpoint=False)]
    return prism_xz(_hull2d(ring(0.)), w0, w1).val().cut(prism_xz(_hull2d(ring(-t)), w0 - 1, w1 + 1).val())


def rb(x0, x1, y0, y1, z0, z1, r, axis="|Y"):
    """角を丸めた直方体。axis に平行な稜線を半径 r で丸める"""
    b = box(x0, x1, y0, y1, z0, z1)
    return b.edges(axis).fillet(r) if r > 0 else b


def bop(a, op, *tools):
    """形 a に対して演算（cut / intersect / fuse）を行う。失敗したとき（例外か、無効な形）は、あいまい距離を付けて1回ずつやり直す。
    引数が空なら a をそのまま返す。結果は Shape で返す"""
    if not tools: return a
    try:
        r = getattr(a, op)(*tools)
        if r is None or not r.isValid(): raise ValueError("演算の結果が無効")
        return r
    except Exception:
        r = getattr(a, op)(*tools, tol=1e-5)
        if not r.isValid(): r = getattr(a, op)(*tools, tol=1e-3)
        if not r.isValid(): raise ValueError(f"演算に失敗した: {op}")
        return r
