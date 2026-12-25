"""KAGARI 86: python car.py "メモ" "理由"（引数なしは最終保存）
部品は独立した4組に分け、別々のプロセスで同時に作る。順番と形は1つずつ作った場合と同じ"""
import sys,time; sys.path.insert(0,str(__import__("pathlib").Path(__file__).resolve().parents[2]/"kit")); import rallykit as K
from concurrent.futures import ProcessPoolExecutor
ROOT=str(__import__("pathlib").Path(__file__).resolve().parent); EYE=(-540,-360,1045)
def _run(*fs):
    parts=[]
    def add(name,group,stage,color,shape,mat="paint"):
        p=K.part(name,group,stage,color,shape,mat); s=p["shape"]
        if not s.isValid() or s.Volume()<=0: print("!! 不正な形状",name,s.isValid(),round(s.Volume()),flush=True)
        if any(group.startswith(g) for g in ("body","door","hood","trunk","roof","glass")): s.mesh(.12,.07)      # 外板は照り返しがなめらかに出るよう、三角形を細かくしておく
        parts.append(p)
    for f in fs: f(add)
    return parts
def inside():
    import chassis as ch,drive,susp,cabin as cb
    return _run(ch.floor,ch.cage,ch.cooling,drive.engine,drive.line,susp.corners,susp.wheels,cb.dash,cb.controls,cb.seat,cb.harness,cb.codriver,cb.safety,lambda a:cb.luggage(a,*susp.wheels.TR_),cb.vents)
def skin():
    import body; return _run(body.build)
def fittings():
    import ext,cabin as cb; return _run(cb.trims,ext.lights,ext.aero)
def marks():
    import ext; return _run(ext.flares,ext.livery)
def job(n): t=time.time(); r=globals()[n](); return r,n,round(time.time()-t,1)
def build():
    t=time.time(); out=[]
    with ProcessPoolExecutor(4) as ex:
        for r,n,s in ex.map(job,("inside","fittings","marks","skin")): out+=r; print(f"  {n} {len(r)}部品 {s}s",flush=True)
    print("build",round(time.time()-t,1),"s",len(out),flush=True); return out
if __name__=="__main__":
    a=sys.argv[1:]; K.checkpoint(ROOT,build(),a[0] if a else "最終保存",eye=EYE,why=a[1] if len(a)>1 else "",final=not a)
