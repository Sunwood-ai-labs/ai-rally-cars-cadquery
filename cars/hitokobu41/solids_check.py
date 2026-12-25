"""結合の抜けと、宙に浮いた管の端を調べて solids_check.json に残す:  python solids_check.py

0) 掃引した管（主輪・下腕の脚・後ろの横管）: 立体1個で、体積が π r² × 中心線の長さ の ±2 % に入ること。主輪は左右の足と上の横棒がそろうこと。
1) 結合: .fuse() を呼ぶたびに、結果の体積を「入力の体積の合計 − 入力どうしの重なり」と比べる。
   5 % を超えて足りない、入力の立体が結果に 95 % 未満しか含まれない、接したまま別々の立体に残る、形が無効、のどれかで NG。
   切り欠き（cut / fit.py）の前の形を調べる。cut で欠けることは対象にしない。
2) 管の端: ケージ・骨格・足回りの管の中心線の端に、仕上がりの形で丸い切り口（平らな面）が出ていれば、
   その面から別の部品まで 2 mm 以内かを測る。切り口が無い端は、同じ部品の材料の中にあるか、端の周り（半径の1.2倍の球の中。切り欠かれて空なら4倍まで広げる）に残る材料から別の部品まで 2 mm 以内かを測る。"""
import sys,json,math,pathlib,re,time
import tubeinfo
tubeinfo.install()
import cadquery as cq
import car,geom

ROOT=pathlib.Path(__file__).resolve().parent
GAP=2.0
GROUPS=("cage","chassis","suspension")
# 管の端ではないもの（名前の正規表現, 理由）
EXCLUDE=[
 (r"Susp_.*_(pivot\d|toe_pivot)","軸受の筒の端面（管ではない。胴が腕と付け根に接する）"),
 (r"Susp_.*_damper\d_reservoir","ダンパーの補助タンクの鏡板（密閉の容器。胴を締め金で留める）"),
 (r"Chassis_mid_bulkhead_hatch_bolts","ボルトの頭（管ではない）"),
 (r"Battery_terminal","蓄電池の端子（管ではない）"),
 (r"Tank_(fuel|water)_cap","給油口と給水口のふた（管ではない）"),
 (r"Tool_jack","工具のジャッキ（管ではない）"),
 (r"Cool_fan_[LR]","電動ファン（管ではない）"),
 (r"Rack_front","操舵の箱の胴と端のボス（管ではない）"),
]

def ends(P):
    """管の端を全部数える。内訳: 同じ部品の節点 / 切り口あり（面からの距離を測る）/ 同じ部品の材料の中 / 切り口なし（端の点で測る）/ 対象外の部品"""
    by={p["name"]:p for p in P}; bb={n:p["shape"].BoundingBox() for n,p in by.items()}
    n_=dict(total=0,welded_in_part=0,cap_face=0,covered_by_own_part=0,no_cap_local_material=0,excluded_part=0)
    bad=[]; skipped=[]
    def gap_to(shape,c,q):
        if any(s.isInside(c) for s in q.Solids()): return 0.
        return shape.distance(q)
    def welded(n,e,a,b,r):
        """同じ部品の別の管の中に端があるか（部品の中の節点）"""
        for a2,b2,r2 in tubeinfo.REG.get(n,[]):
            if {a2,b2}=={a,b}: continue
            p=cq.Vector(*a2); q=cq.Vector(*b2); u=q-p; t=max(0.,min(1.,(e-p).dot(u)/u.dot(u)))
            if (e-p-u*t).Length<=max(r,r2): return True
        return False
    def nearest(n,shape,c,box):
        """2 mm 以内の相手が見つかれば打ち切る。外接箱が 2 mm より離れた相手は測らない（見つからない時だけ 80 mm まで広げて相手と距離を記録する）"""
        best=None; seen=set()
        for margin in (GAP+.5,80):
            near=sorted((m for m in by if m!=n and m not in seen and tubeinfo._bbhit(box,bb[m],margin)),key=lambda m:bb[m].DiagonalLength)
            for m in near:
                seen.add(m); dist=gap_to(shape,c,by[m]["shape"])
                if best is None or dist<best[0]: best=(dist,m)
                if dist<=GAP: return best
        return best
    for n,p in by.items():
        if p["group"] not in GROUPS: continue
        why=next((w for pat,w in EXCLUDE if re.fullmatch(pat,n)),None)
        if why:
            n_["excluded_part"]+=2*len(tubeinfo.REG.get(n,[])); n_["total"]+=2*len(tubeinfo.REG.get(n,[]))
            gaps=[p["shape"].distance(q["shape"]) for m,q in by.items() if m!=n and tubeinfo._bbhit(bb[n],bb[m],50)]
            g=min(gaps) if gaps else None
            skipped.append(dict(part=n,reason=why,part_gap_mm=None if g is None else round(g,1)))
            if g is None or g>GAP: bad.append(dict(part=n,end="部品全体",radius=0,nearest=None,gap_mm=None if g is None else round(g,1)))
            continue
        faces=[f for f in p["shape"].Faces() if f.geomType()=="PLANE"]
        for a,b,r in tubeinfo.REG.get(n,[]):
            for e,o in ((a,b),(b,a)):
                n_["total"]+=1
                e=cq.Vector(*e); d=(e-cq.Vector(*o)).normalized()
                if welded(n,e,a,b,r): n_["welded_in_part"]+=1; continue
                cap=None
                for f in faces:
                    c=f.Center()
                    if (c-e).Length>1.:                 # 曲げた管の切り口は中心線の端に中心がある（向きは問わない）
                        if abs((c-e).dot(d))>.5 or (c-e-d*(c-e).dot(d)).Length>r*.9: continue
                        if abs(abs(f.normalAt().dot(d))-1)>1e-3: continue
                    if not(.5*math.pi*r*r<f.Area()<=1.02*math.pi*r*r): continue   # 半分より小さい面は切り口と見なさず、端の点で測る
                    cap=f; break
                if cap is not None:
                    n_["cap_face"]+=1; best=nearest(n,cap,cap.Center(),cap.BoundingBox()); limit=GAP
                elif any(s.isInside(e+d*1.0) for s in p["shape"].Solids()):
                    n_["covered_by_own_part"]+=1; continue
                else:                                    # 球の端・切り欠かれた端など。端の周り（半径の1.2倍の球の中。切り欠かれて空なら4倍まで広げる）に残る材料が別の部品から2 mm以内にあること
                    n_["no_cap_local_material"]+=1; limit=GAP; best=None
                    for k in (1.2,2,3,4):               # 端が相手の軸受などで切り欠かれていれば、残る材料に届くまで球を広げる
                        loc=p["shape"].intersect(geom.ball(e.toTuple(),r*k))
                        if loc.Volume()>1.: best=nearest(n,loc,loc.Center(),loc.BoundingBox()); break
                if best is None or best[0]>limit:
                    bad.append(dict(part=n,end=[round(x) for x in e.toTuple()],radius=r,nearest=None if best is None else best[1],gap_mm=None if best is None else round(best[0],1),method="切り口" if cap is not None else "端の周りの材料"))
    return n_,bad,skipped

def main():
    T0=time.time(); P=car.build()
    names={p["name"] for p in P}; parts={}
    for m in tubeinfo.FUSES:
        for part in m.get("parts",["(部品に残らない形)"]):
            x=parts.setdefault(part,dict(fuses=0,worst_ratio=9.,worst_contain=1.,loose=0,invalid=0,final=None))
            ratio=m["actual"]/m["expected"] if m["expected"] else 1.
            x["fuses"]+=1; x["worst_ratio"]=round(min(x["worst_ratio"],ratio),4); x["worst_contain"]=min(x["worst_contain"],m["contain"]); x["loose"]+=m["loose"]; x["invalid"]+=not m["valid"]
            x["final"]={k:v for k,v in m.items() if k!="parts"}
    ng=sorted(n for n,x in parts.items() if x["worst_ratio"]<.95 or x["worst_contain"]<.95 or x["loose"] or x["invalid"])
    print(f'形と結合の記録 {time.time()-T0:.0f}s',flush=True); counts,bad,skipped=ends(P); print(f'管の端 {time.time()-T0:.0f}s',flush=True); checked=counts["cap_face"]
    cleans=[dict(before=c["before"],after=c["after"],parts=sorted({x for m in c["_recs"] for x in m.get("parts",[])})) for c in tubeinfo.CLEANS]
    sweeps=list({json.dumps(s["pts"]):s for s in tubeinfo.SWEEPS}.values())
    sweep_ng=[s for s in sweeps if abs(s["ratio"]-1)>.02 or s["solids"]!=1 or not s["valid"]]
    hoop=next(p["shape"] for p in P if p["name"]=="Cage_main_hoop"); h=hoop.BoundingBox()
    main_hoop=dict(volume=round(hoop.Volume()),solids=len(hoop.Solids()),y=[round(h.ymin),round(h.ymax)],z=[round(h.zmin),round(h.zmax)],
                   expected=next(s["expected"] for s in sweeps if s["radius"]==25))
    out=dict(rule=f"actual >= 0.95*(sum-pairwise overlap), every input >=95% contained, no touching loose solids, valid; tube end faces within {GAP} mm of another part",
             main_hoop=main_hoop,sweeps=sweeps,sweep_ng=len(sweep_ng),parts_total=len(names),parts_with_fuse=len(parts),fuse_calls=len(tubeinfo.FUSES),fuse_ng=ng,
             tube_ends=counts,clean_volume_loss=cleans,operator_unions=len(tubeinfo.OPERATOR_UNIONS),tube_end_faces_checked=checked,free_ends=bad,excluded=skipped,parts=parts)
    json.dump(out,open(ROOT/"solids_check.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
    print(f"parts {len(names)} 結合のある部品 {len(parts)} 結合 {len(tubeinfo.FUSES)} 回  NG {len(ng)}")
    for n in ng: x=parts[n]; print("  NG",n,{k:x[k] for k in ("worst_ratio","worst_contain","loose","invalid")})
    print("主輪",main_hoop); print(f"掃引した管 {len(sweeps)} 本  NG {len(sweep_ng)}  体積比 {min(s['ratio'] for s in sweeps)}〜{max(s['ratio'] for s in sweeps)}")
    print(f"管の端の内訳 {counts}")
    print(f"浮いた端 {len(bad)}  clean() で体積が減った記録 {len(cleans)}  演算子の結合 {len(tubeinfo.OPERATOR_UNIONS)} 回")
    for c in cleans: print("  clean",c)
    for e in bad: print("  浮き",e["part"],e["end"],"r",e["radius"],"->",e["nearest"],e["gap_mm"])
    print("RESULT","PASS" if not ng and not bad and not sweep_ng and not cleans and not tubeinfo.OPERATOR_UNIONS else "FAIL")

if __name__=="__main__": main()
