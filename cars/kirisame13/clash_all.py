"""全部品の総当たり干渉調べ（3巡目）: python clash_all.py [並列数] [名前の正規表現]
最終保存（引数なしの car.py）の流れでは final() を呼ぶ（従来の3種類と内張りの光線・上限0 の検査も一緒にやり、不合格なら保存しない）。
正規表現を付けると、その名前の部品を含む組だけを調べて表示する（直した所の下見。clash_all.json は書き換えない）。
外接箱が重なる組だけを OCC の積で測り、500 mm3 を超える組を取り上げる。測り方は検収側（film/chk/sweep.py）と同じ。
意図した接触（溶接・ボルト・はめ込み・軸受け・縫い付け）は allow.py の理由と上限つきの一覧に当たるものだけを allowed に分ける。
parallel は8まで (PC は共有)。"""
import sys, json, re, time, tempfile, pathlib, multiprocessing as mp
import cadquery as cq
ROOT = pathlib.Path(__file__).resolve().parent
LIMIT = 500.
_D = None; _C = {}
def _init(d):
    """各プロセスの初期化: BREP のフォルダを覚え、OCC のブール演算をその中で並列にしない（8プロセス×多重スレッドになると遅くなる）"""
    global _D; _D = pathlib.Path(d)
    from OCP.BOPAlgo import BOPAlgo_Options; BOPAlgo_Options.SetParallelMode_s(False)
def _load(i):
    if i not in _C: _C[i] = cq.Shape.importBrep(str(_D / f"{i}.brep"))
    return _C[i]
def _ov(a, b):
    return a.xmin < b.xmax and a.xmax > b.xmin and a.ymin < b.ymax and a.ymax > b.ymin and a.zmin < b.zmax and a.zmax > b.zmin
def _parts(i):
    """部品 i を (固体, 外接箱) の列にする。固体が1つならそのまま"""
    if i not in _S:
        _S[i] = [(q, q.BoundingBox()) for q in _load(i).Solids()]
    return _S[i]
_S = {}
def common(i, j):
    """部品 i と j の共通部分の体積。複数の固体からできる部品は、外接箱が重なる固体どうしだけ測って足す（測り方は同じで、関係ない固体を省くだけ）"""
    A, B = _parts(i), _parts(j); v = 0.
    if len(A) > 1 and len(B) > 1:
        A = [t for t in A if any(_ov(t[1], u[1]) for u in B)]; B = [t for t in B if any(_ov(t[1], u[1]) for u in A)]
    out = 0.
    for qa, bqa in A:
        for qb, bqb in B:
            if _ov(bqa, bqb): out += qa.intersect(qb).Volume()
    return out
def _run(chunk):
    t = time.time(); out = []
    for i, j in chunk:
        try:
            v = common(i, j)
            if v > LIMIT: out.append((i, j, v))
        except Exception:
            out.append((i, j, -1.))
    return out, time.time() - t

def pairs_of(P):
    bb = [p["shape"].BoundingBox() for p in P]
    order = sorted(range(len(P)), key=lambda i: bb[i].xmin); out = []
    for a, i in enumerate(order):
        x = bb[i]
        for j in order[a + 1:]:
            y = bb[j]
            if y.xmin >= x.xmax: break
            if min(x.ymax, y.ymax) < max(x.ymin, y.ymin) or min(x.zmax, y.zmax) < max(x.zmin, y.zmin): continue
            out.append((i, j))
    return out

def sweep(P, n=8, only=None, brep_dir=None, export=True, extra=None):
    """全部品の総当たり。返す値は (調べた組, 500 mm3 を超えた組 [(i, j, 体積)] とエラー (体積 -1), 所要時間)。
    extra=(関数, 仕事のリスト) を渡すと、同じプロセスプールでその仕事も同時にやり、結果のリストを返す（内張りの光線の検査）"""
    d = brep_dir or tempfile.mkdtemp(prefix="clash_")
    if export:
        for i, p in enumerate(P): p["shape"].exportBrep(f"{d}/{i}.brep")
    pr = pairs_of(P)
    if only: pr = [(i, j) for i, j in pr if only.search(P[i]["name"]) or only.search(P[j]["name"])]
    n = max(1, min(8, n)); chunks = [pr[k::n * 24] for k in range(n * 24)]
    hit = []; cpu = 0; done = 0; t = time.time()
    with mp.Pool(n, _init, (d,)) as pool:
        other = pool.map_async(*extra) if extra else None
        for out, sec in pool.imap_unordered(_run, chunks):
            hit += out; cpu += sec; done += 1
        xres = other.get() if other else None
    if not brep_dir:
        for i in range(len(P)): pathlib.Path(f"{d}/{i}.brep").unlink()
        pathlib.Path(d).rmdir()
    return pr, hit, dict(workers=n, wall_s=round(time.time() - t), busy_s_per_worker=round(cpu / n)), xres

def report(P, hit, timing, reg):
    """測った組を、許可一覧に当たる allowed と、違反 violations、エラー errors に分ける"""
    from allow import classify
    vol = [p["shape"].Volume() for p in P]
    A = []; V = []; E = []
    for i, j, v in sorted(hit, key=lambda h: -h[2]):
        a, b = sorted((P[i]["name"], P[j]["name"]))
        if v < 0: E.append(dict(a=a, b=b)); continue
        ok, why, cap = classify(a, b, v, reg)
        frac = v / max(1., min(vol[i], vol[j]))            # 小さい方の部品に占める割合。大きいほど埋まっている
        (A if ok else V).append(dict(a=a, b=b, mm3=round(v), frac=round(frac, 3), **({"reason": why, "cap": cap} if why else {})))
    return A, V, E

def check(P, n=8, only=None, write=True, quiet=False):
    """全部品を作ったあとに呼ぶ。clash_all.json に結果を書き、(allowed, violations, errors, 計測情報) を返す"""
    from allow import registry
    pr, hit, timing, _ = sweep(P, n, only)
    A, V, E = report(P, hit, timing, registry())
    last = max((d.name for d in (ROOT / "checkpoints").glob("[0-9]*")), default=None)    # 初回はまだ保存がない
    if only:
        if not quiet:
            for v in V: print("  NG", v["mm3"], v["frac"], v["a"], "|", v["b"], "上限", v.get("cap"))
            print(f"focus {only.pattern}: pairs {len(pr)} allowed {len(A)} violations {len(V)} errors {len(E)}  {timing}")
        return A, V, E, dict(pairs=len(pr), timing=timing)
    json.dump(dict(limit_mm3=LIMIT, latest_checkpoint=last, parts=len(P), pairs_checked=len(pr), timing=timing, violations=V, errors=E, allowed=A),
              open(ROOT / "clash_all.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"parts {len(P)} pairs {len(pr)} allowed {len(A)} violations {len(V)} errors {len(E)}  {timing}", flush=True)
    if not quiet:
        for v in V: print("  NG", v["mm3"], v["frac"], v["a"], "|", v["b"], "上限", v.get("cap"))
    return A, V, E, dict(pairs=len(pr), timing=timing)

KINDS = (("wheel_vs_body", "^wheel", "^(body|hood|door|aero|lights|chassis)"),
         ("interior_vs_shell", "^(seat|dash|controls|electronics)", "^(body|roof|door|glass)"),
         ("drive_vs_cabin", "^drive", "^(seat|dash|controls|electronics|safety|cage|glass|body|hood|door|trunk|trim)"))


def legacy(P, hit):
    """従来の3種類の食い込み検査（1・2巡目の car.py の clashes）と同じ組を、総当たりの結果から選び出す。
    許可した組も含める（この3種類に当たる組は許可の対象外で、空であることが要件）"""
    g = [p["group"] for p in P]; out = {k: set() for k, _, _ in KINDS}
    for i, j, v in hit:
        if v < 0: continue
        for k, ga, gb in KINDS:
            if (re.search(ga, g[i]) and re.search(gb, g[j])) or (re.search(ga, g[j]) and re.search(gb, g[i])):
                out[k].add((*sorted((P[i]["name"], P[j]["name"])), round(v)))
    return {k: sorted(v) for k, v in out.items()}


def final(P, n=8, quiet=False, brep_dir=None, notched=None):
    """最終保存（引数なしの car.py）の流れで呼ぶ。全部品の総当たり + 許可一覧 + 従来の3種類 + 内張りの光線・上限0 の検査。
    前の checkpoint の部品名と比べて、消えた部品・増えた部品があってもの不合格。clash_all.json と clash.json を書き、
    (合格か, allowed, violations, errors, 従来の3種類) を返す。brep_dir を渡すと、そこに保存してある BREP をそのまま測る"""
    from allow import registry
    import car, liner_ray, fit
    if notched is not None: car.FITTED = notched            # python car.py で動かしたときは __main__ と car モジュールが別なので、切り欠きの記録は引数で受け取る
    if brep_dir: fit.verify_files(P, brep_dir)                     # 切り欠きの後の形がフォルダに保存されていることを確かめてから測る
    ex = liner_ray.jobs(P, brep_dir) if brep_dir else None
    pr, hit, timing, xres = sweep(P, n, brep_dir=brep_dir, export=brep_dir is None, extra=ex)
    A, V, E = report(P, hit, timing, registry())
    c = legacy(P, hit)
    lr = liner_ray.collect(P, xres) if xres else liner_ray.ray_check(P)
    prev = max((ROOT / "checkpoints").glob("*/parts.json"), default=None); now = {p["name"] for p in P}    # 初回は比べる相手がない
    old = {q["name"] for q in json.load(open(prev, encoding="utf-8"))["parts"]} if prev else now
    gone, added = sorted(old - now), sorted(now - old)
    if gone or added:
        V.append(dict(a="(部品の一覧)", b=prev.parent.name, mm3=0, frac=0., reason=None, cap=0, missing=gone, added=added)); print(f"  NG 部品の一覧が前の保存と違う: 消えた {gone} 増えた {added}")
    lok, lr = liner_ray.finish(P, lr)
    for name, v in lr["cabin_liner_overlap"]:
        V.append(dict(a="Cabin_liner", b=name, mm3=v, frac=0., reason=None, cap=0))
    if lr["nbad"]: V.append(dict(a=lr["bad"][0][1], b="(内張りが車内の空間に出ている)", mm3=lr["nbad"], frac=0., reason=None, cap=0))
    last = max((d.name for d in (ROOT / "checkpoints").glob("[0-9]*")), default=None)    # 初回はまだ保存がない
    json.dump(dict(limit_mm3=LIMIT, latest_checkpoint=last, parts=len(P), parts_vs_previous=dict(missing=gone, added=added), pairs_checked=len(pr), timing=timing, violations=V, errors=E, allowed=A,
                   liner_rays=lr, notched=[dict(part=a, by=b, mm3=v) for a, b, v in car.FITTED], notch_failed=[list(f) for f in fit_failed()],
                   notch_dropped=[dict(part=a, mm3=b) for a, b in fit.DROPPED]),
              open(ROOT / "clash_all.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(c, open(ROOT / "clash.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ok = not V and not E and not any(c.values())
    print(f"parts {len(P)} pairs {len(pr)} allowed {len(A)} violations {len(V)} errors {len(E)} 従来の3種類 { {k: len(v) for k, v in c.items()} }  {timing}", flush=True)
    if not quiet:
        for v in sorted(V, key=lambda q: -q["mm3"]): print("  NG", v["mm3"], v["frac"], v["a"], "|", v["b"], "上限", v.get("cap"))
        for k, v in c.items():
            for a, b, mm in v: print("  NG(従来)", k, mm, a, "|", b)
    return ok, A, V, E, c


def fit_failed():
    import fit
    return sorted(fit.FAILED)


def stamp(checkpoint_name):
    """checkpoint を作ったあとで、clash_all.json の latest_checkpoint を新しい保存番号に書き換える"""
    f = ROOT / "clash_all.json"; d = json.load(open(f, encoding="utf-8")); d["latest_checkpoint"] = checkpoint_name
    json.dump(d, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 8
    only = re.compile(sys.argv[2]) if len(sys.argv) > 2 else None
    t = time.time(); import car; P = car.build()                              # 切り欠きも最終保存と同じ経路で行う
    print(f"  build（切り欠き {len(car.FITTED)} 件） {time.time() - t:.0f}s", flush=True)
    if only is None:
        ok = final(P, n)[0]; print("RESULT", "PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
    A, V, E, info = check(P, n, only, write=False)
    sys.exit(0 if not V and not E else 1)
