"""liner_ray.py: 内張りの検査（3巡目の追加依頼）。最終保存（引数なしの car.py）の流れで clash_all.final から呼ぶ。
1. 運転席とコドライバー席の目の位置から、前・斜め下・向こうの席側へ光線を格子状に飛ばす（ヨー −110°〜110°・ピッチ −75°〜40°、3°刻み、両席で4470本）。
   内張り（Cabin_liner・Bulkhead_*・Rear_liner・Roof_headliner・Rear_headliner）に当たった点が
   車内の空間（X −387〜687、Y −560〜560、Z 350〜1250）にあったら不合格。前後の壁の面（X=−390 の仕切り壁、X=690 の防火壁）は空間の外として数えない。
   （Door_inner_* は2巡目で作らなくなったので無い）
2. Cabin_liner が Steering_*・Seat*・Shifter_*・Handbrake_*・Harness* と少しでも交わらないこと（上限 0）。薄い板は体積が小さく総当たりの上限 500 を下回るので別に調べる
最終保存では clash_all.sweep が(関数, 仕事) を受け取って、総当たりと同じプロセスプールで光線を飛ばす（測り方は同じ）"""
import math, re, os

LINERS = re.compile(r"^(Cabin_liner|Door_inner_.*|Bulkhead_.*|Rear_liner|Roof_headliner|Rear_headliner)$")
CONTROLS = re.compile(r"^(Steering_|Seat|Shifter_|Handbrake_|Harness)")
X0, X1, YL, Z0, Z1 = -387., 687., 560., 350., 1250.            # 車内の空間
YAWS, PITCHES = range(-110, 111, 3), range(-75, 41, 3)


def _bb_overlap(a, b):
    return not (a.xmax < b.xmin or b.xmax < a.xmin or a.ymax < b.ymin or b.ymax < a.ymin or a.zmax < b.zmin or b.zmax < a.zmin)


def _cast(liners, E, side, yaws):
    """1つの席の目 E (x, y, z) から、ヨーが yaws の光線を飛ばす。返す値は (不合格の点, 当たった点の数, 光線の数, 前後の壁の面に当たった点の数 {部品: 数})"""
    from OCP.BRepIntCurveSurface import BRepIntCurveSurface_Inter
    from OCP.gp import gp_Lin, gp_Pnt, gp_Dir
    bad = []; nhit = 0; nrays = 0; edge = {}
    P = gp_Pnt(*E)
    for yaw in yaws:                                         # +X 方向が 0。正は左(+Y)
        for pitch in PITCHES:
            d = gp_Dir(math.cos(math.radians(pitch)) * math.cos(math.radians(yaw)), math.cos(math.radians(pitch)) * math.sin(math.radians(yaw)), math.sin(math.radians(pitch)))
            if d.X() <= 0.05: continue                        # 前向きだけ
            nrays += 1
            for n, sh in liners:
                it = BRepIntCurveSurface_Inter(); it.Init(sh.wrapped, gp_Lin(P, d), 1e-6)
                while it.More():
                    q = it.Pnt(); it.Next()
                    t = (q.X() - P.X()) * d.X() + (q.Y() - P.Y()) * d.Y() + (q.Z() - P.Z()) * d.Z()
                    if t <= 1.: continue                      # 目より後ろ（直線を後ろへ延長した先）は数えない
                    nhit += 1
                    if -YL <= q.Y() <= YL and Z0 <= q.Z() <= Z1:
                        if X0 < q.X() < X1: bad.append((side, n, round(q.X()), round(q.Y()), round(q.Z()), yaw, pitch))
                        else: edge[n] = edge.get(n, 0) + 1
    return bad, nhit, nrays, edge


def jobs(P, brep_dir):
    """内張りを BREP ファイルに保存し、(プロセスで呼ぶ関数, 仕事のリスト) を返す。仕事は 席2つ × ヨー8等分 の16件"""
    import pathlib, cadquery as cq, carlay as A
    eye = A.EYE; liners = [(p["name"], p["shape"]) for p in P if LINERS.match(p["name"])]
    assert len(liners) == 8, [n for n, _ in liners]          # Door_inner_* は2巡目で作らなくなった（carint.door_trims の説明）
    d = pathlib.Path(brep_dir)
    for k, (n, sh) in enumerate(liners):
        f = d / f"liner_{k}.brep"
        if not f.is_file(): (sh.val() if isinstance(sh, cq.Workplane) else sh).exportBrep(str(f))
    return _cast_job, [(str(d), [n for n, _ in liners], side, (eye[0], ey, eye[2]), YAWS[i::8]) for side, ey in (("運転席", eye[1]), ("コドライバー席", -eye[1])) for i in range(8)]


def ray_check(P, workers=1, brep_dir=None):
    """両席の目から光線を飛ばす。返す値は dict(rays, hits, bad=[(席, 部品, x, y, z, ヨー, ピッチ)], edge={部品: 点の数})"""
    import carlay as A
    eye = A.EYE; liners = [(p["name"], p["shape"]) for p in P if LINERS.match(p["name"])]
    assert len(liners) == 8, [n for n, _ in liners]
    if workers > 1 and brep_dir:
        import multiprocessing as mp
        fun, jb = jobs(P, brep_dir)
        with mp.Pool(max(1, min(8, workers)), _set_parallel_off, ()) as pool: res = pool.map(fun, jb)
    else:
        res = [_cast(liners, (eye[0], ey, eye[2]), side, YAWS) for side, ey in (("運転席", eye[1]), ("コドライバー席", -eye[1]))]
    return collect(P, res)


def collect(P, res):
    """プロセスが返した結果をまとめる"""
    bad = sorted(b for r in res for b in r[0]); edge = {}
    for r in res:
        for n, c in r[3].items(): edge[n] = edge.get(n, 0) + c
    return dict(rays=sum(r[2] for r in res), hits=sum(r[1] for r in res), nbad=len(bad), bad=bad[:300], edge=edge)


def _cast_job(job):
    """光線の仕事1件（プロセスに分けるときに呼ぶ。子のプロセスはこのモジュールを新しく読み込むので、名前は仕事と一緒に渡す）"""
    import cadquery as cq
    d, names, side, E, yaws = job
    liners = [(n, cq.Shape.importBrep(os.path.join(d, f"liner_{i}.brep"))) for i, n in enumerate(names)]
    return _cast(liners, E, side, yaws)


def _set_parallel_off():
    from OCP.BOPAlgo import BOPAlgo_Options; BOPAlgo_Options.SetParallelMode_s(False)


def zero_check(P):
    """Cabin_liner が操作系・座席・ハーネスと交わるか（上限 0）。返す値は [(部品名, 体積 mm3)]"""
    cl = [p for p in P if p["name"] == "Cabin_liner"]; assert len(cl) == 1
    b1 = cl[0]["shape"].BoundingBox(); out = []
    for p in P:
        if not CONTROLS.match(p["name"]) or not _bb_overlap(b1, p["shape"].BoundingBox()): continue
        v = cl[0]["shape"].intersect(p["shape"]).Volume()
        if v > 1e-6: out.append((p["name"], round(v, 3)))
    return sorted(out)


def finish(P, r):
    """光線の結果に上限0 の検査を足して、(合格か, 結果の dict) を返す"""
    z = zero_check(P); ok = r["nbad"] == 0 and not z
    print(f"liner rays {r['rays']} hits {r['hits']} 車内の空間に出ている点 {r['nbad']}  前後の壁の面 {r['edge']}  Cabin_liner との交わり（上限 0） {z if z else 'なし'}", flush=True)
    return ok, dict(rays=r["rays"], hits=r["hits"], bad=r["bad"], nbad=r["nbad"], wall_faces=r["edge"], cabin_liner_overlap=z)


def run(P, brep_dir=None, workers=8):
    """(合格か, 結果の dict)。下見や検証で単独で呼ぶ"""
    return finish(P, ray_check(P, workers, brep_dir))
