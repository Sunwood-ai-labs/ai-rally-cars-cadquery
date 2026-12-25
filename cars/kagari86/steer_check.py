"""前輪を実際の操舵軸（上下の球継手を結ぶ線）で回し、足回り・骨格・外板・動力との食い込みを調べる。
kit の車輪の逃げ検査は車輪の中心で回し、足回りを除いている。その抜けを埋める。
上下に動かした姿勢では、腕やばねも一緒に動くので、足回り以外の部品とだけ照合する。
python steer_check.py  → steer_check.json"""
import json,re,sys,car
from base import *
from concurrent.futures import ProcessPoolExecutor
AX={s:(V(XF,k*648,212),V(XF,k*634,452)) for s,k in (('L',1),('R',-1))}      # 上下の球継手
SKIP="^(Upright|Tie_rod|Brake_|Wheel_hub|Tyre|Rim|Center_nut)"      # 車輪と一緒に回る部品
CASES=[(a,0) for a in (-42,-20,0,20,42)]+[(-42,54),(42,54),(0,90),(-42,-90),(42,-90)]
def apart(a,b): return a.xmin>b.xmax or a.xmax<b.xmin or a.ymin>b.ymax or a.ymax<b.ymin or a.zmin>b.zmax or a.zmax<b.zmin
def pose(args):
    """1つの姿勢を調べる。姿勢ごとに独立なので別々のプロセスで同時に動かす"""
    t,(a,dz),mv,near=args; hits=[]; LB,UB=AX[t]; k=1 if t=='L' else -1
    for n,s0 in mv.items():
        q=s0.rotate(LB,UB,a).translate(V(0,0,dz)); bq=q.BoundingBox()
        for m,g,s in near:
            if (dz and g=="suspension") or apart(s.BoundingBox(),bq) or (n.startswith("Upright") and m in ("Upper_arm_front_"+t,"Lower_arm_front_"+t)): continue   # 球継手のつなぎ目
            v=q.intersect(s).Volume()
            if v>100: hits.append((t,a,dz,n,m,round(v)))
    arm=next(s for n,_,s in near if n=="Upper_arm_front_"+t); w=mv["Tyre_F"+t].rotate(LB,UB,a)
    gap=None if dz else round(w.distance(arm),1)
    ctrl=round(w.translate(V(0,-60*k,0)).intersect(arm).Volume()) if (a,dz)==(-42*k,0) else None      # 検査が食い込みを拾えるかの確認: わざと60mm内側へ
    return t,a,dz,hits,gap,ctrl
def main():
    P=car.build(); jobs=[]; names={}
    for t,k in (("L",1),("R",-1)):
        near=[]
        for p in P:
            b=p["shape"].BoundingBox()
            if not p["group"].startswith("wheel_") and not re.search(SKIP,p["name"]) and b.xmax>XF-420 and b.xmin<XF+420 and (b.ymax>350 if k>0 else b.ymin<-350) and b.zmin<860: near.append((p["name"],p["group"],p["shape"]))
        mv={p["name"]:p["shape"] for p in P if p["name"] in ("Tyre_F"+t,"Rim_F"+t,"Brake_caliper_front_"+t,"Upright_front_"+t)}; assert len(mv)==4,mv.keys()
        names[t]=[n[0] for n in near]; jobs+=[(t,c,mv,near) for c in CASES]
    hits=[]; gap={"L":{},"R":{}}; ctrl={}
    with ProcessPoolExecutor(4) as ex:
        for t,a,dz,h,g,c in ex.map(pose,jobs):
            print("F"+t,"切れ角",a,"上下",dz,h,flush=True); hits+=h
            if g is not None: gap[t][a]=g
            if c is not None: ctrl[t]=c
    json.dump(dict(axis={t:[v.toTuple() for v in AX[t]] for t in AX},cases=CASES,parts=names,hits=hits,tyre_to_upper_arm_mm=gap,control_mm3=ctrl),open(car.ROOT+"/steer_check.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
    print("タイヤと上の腕のすきま",gap,"わざと食い込ませた確認",ctrl); print("調べた部品",{t:len(n) for t,n in names.items()},"食い込み",len(hits)); return len(hits) or not all(ctrl.get(t) for t in "LR")
if __name__=="__main__": sys.exit(1 if main() else 0)
