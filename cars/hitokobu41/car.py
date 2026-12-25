"""HITOKOBU DR41 — 使い方:  python car.py "メモ" "理由"  /  引数なしは最終保存"""
import sys,pathlib,time,importlib,re
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepTools import BRepTools
ROOT=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT)); sys.path.insert(0,str(__import__("pathlib").Path(__file__).resolve().parents[2]/"kit"))
import rallykit as K
from geom import EYE
NAMES="body chassis drive wheels suspension cage seats cockpit gear exterior livery".split()

def build(verbose=False):
    P=[]
    for m in NAMES:
        if not (ROOT/f"{m}.py").exists(): continue
        t=time.time(); got=importlib.import_module(m).build(); P+=got
        if verbose: print(f"  {m}: {len(got)}部品 {time.time()-t:.1f}s",flush=True)
    import fit; fit.apply(P,verbose)      # 組み付けの切り欠き（fit.py）
    for p in P:     # 大きな曲面は標準の分割だと最大 14 mm ずれ、面がまだらになり帯を突き破る。先に細かく分割しておく
        if re.match("body|door_|hood|trunk|roof|glass|livery|aero",p["group"]):
            BRepTools.Clean_s(p["shape"].wrapped); BRepMesh_IncrementalMesh(p["shape"].wrapped,.5,False,.09,True)
    bad=[p["name"] for p in P if not p["shape"].isValid()]
    assert not bad,("無効な形状",bad)
    return P

if __name__=="__main__":
    a=sys.argv[1:]
    note=a[0] if a else "最終保存"; why=a[1] if len(a)>1 else ("完成形を全視点・STEP・GLBで保存する" if not a else "")
    P=build(True)
    lo=[min(getattr(p["shape"].BoundingBox(),k) for p in P) for k in ("xmin","ymin","zmin")]
    hi=[max(getattr(p["shape"].BoundingBox(),k) for p in P) for k in ("xmax","ymax","zmax")]
    print("全長・全幅・全高:",[round(h-l) for l,h in zip(lo,hi)],"接地z:",round(lo[2],1))
    K.checkpoint(ROOT,P,note,eye=EYE,why=why,final=not a)
