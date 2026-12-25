"""全部品の総当たり干渉調べ: python clash_all.py [並列数] [名前の正規表現]
正規表現を付けると、その名前の部品を含む組だけを調べて表示する（直した所の下見。clash_all.json は書き換えない）。
外接箱が重なる組だけを OCC の積で測り、500 mm3 を超える組を clash_all.json に書く。
意図した接触（溶接・ボルト・はめ込み）は allow.py の理由つきの一覧に当たるものだけを allowed に分ける。"""
import sys,json,re,time,tempfile,pathlib,multiprocessing as mp
import cadquery as cq
ROOT=pathlib.Path(__file__).resolve().parent
LIMIT=500.
_D=None; _C={}
def _init(d):
    global _D; _D=pathlib.Path(d)
def _load(i):
    if i not in _C: _C[i]=cq.Shape.importBrep(str(_D/f"{i}.brep"))
    return _C[i]
def _run(chunk):
    t=time.time(); out=[]
    for i,j in chunk:
        try:
            x=_load(i).intersect(_load(j)); v=x.Volume()
            if v>LIMIT: out.append((i,j,v))
        except Exception as e:
            out.append((i,j,-1.))
    return out,time.time()-t

def pairs_of(P):
    bb=[p["shape"].BoundingBox() for p in P]
    order=sorted(range(len(P)),key=lambda i:bb[i].xmin); out=[]
    for a,i in enumerate(order):
        x=bb[i]
        for j in order[a+1:]:
            y=bb[j]
            if y.xmin>=x.xmax: break
            if min(x.ymax,y.ymax)<max(x.ymin,y.ymin) or min(x.zmax,y.zmax)<max(x.zmin,y.zmin): continue
            out.append((i,j))
    return out

def sweep(P,n=8,only=None):
    d=tempfile.mkdtemp(prefix="clash_")
    for i,p in enumerate(P): p["shape"].exportBrep(f"{d}/{i}.brep")
    pr=pairs_of(P)
    if only: pr=[(i,j) for i,j in pr if only.search(P[i]["name"]) or only.search(P[j]["name"])]
    chunks=[pr[k::n*24] for k in range(n*24)]
    hit=[]; cpu=0; done=0; t=time.time()
    with mp.Pool(n,_init,(d,)) as pool:
        for out,sec in pool.imap_unordered(_run,chunks):
            hit+=out; cpu+=sec; done+=1
            if done%24==0: print(f"  {done}/{len(chunks)} 束  経過 {time.time()-t:.0f}s",flush=True)
    for i in range(len(P)): pathlib.Path(f"{d}/{i}.brep").unlink()
    pathlib.Path(d).rmdir()
    return pr,hit,dict(workers=n,wall_s=round(time.time()-t),busy_s_per_worker=round(cpu/n))

def main():
    import tubeinfo; tubeinfo.install()      # 部品ごとの管の中心線を集める（許可の上限の計算に使う）
    import car
    from allow import classify
    n=int(sys.argv[1]) if len(sys.argv)>1 else 8
    only=re.compile(sys.argv[2]) if len(sys.argv)>2 else None
    t=time.time(); P=car.build(); print(f"  build {time.time()-t:.0f}s",flush=True); pr,hit,timing=sweep(P,n,only)
    A=[]; V=[]; E=[]
    for i,j,v in sorted(hit,key=lambda h:-h[2]):
        a,b=sorted((P[i]["name"],P[j]["name"]))
        if v<0: E.append(dict(a=a,b=b)); continue
        ok,why,cap=classify(a,b,v,tubeinfo.REG)
        frac=v/max(1.,min(P[i]["shape"].Volume(),P[j]["shape"].Volume()))      # 小さい方の部品に占める割合。大きいほど埋まっている
        (A if ok else V).append(dict(a=a,b=b,mm3=round(v),frac=round(frac,3),**({"reason":why,"cap":cap} if why else {})))
    last=sorted(d.name for d in (ROOT/"checkpoints").iterdir())[-1]
    if only:
        for v in V: print("  NG",v["mm3"],v["frac"],v["a"],"|",v["b"],"上限",v.get("cap"))
        print(f"focus {only.pattern}: pairs {len(pr)} allowed {len(A)} violations {len(V)} errors {len(E)}  {timing}"); return
    json.dump(dict(limit_mm3=LIMIT,latest_checkpoint=last,parts=len(P),pairs_checked=len(pr),timing=timing,violations=V,errors=E,allowed=A),
              open(ROOT/"clash_all.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
    print(f"parts {len(P)} pairs {len(pr)} allowed {len(A)} violations {len(V)} errors {len(E)}  {timing}")
    for v in V: print("  NG",v["mm3"],v["frac"],v["a"],"|",v["b"],"上限",v.get("cap"))
    print("RESULT","PASS" if not V and not E else "FAIL")

if __name__=="__main__": main()
