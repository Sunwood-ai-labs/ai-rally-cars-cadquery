"""review: 見た目の定点撮影と、駆動系・重さ・車輪の逃げの実測（2巡目用）。最新の checkpoint の形（mesh.npz）だけを見る。
  python review.py look ROOT 番号     ROOT/review/pNN/ に決まった15枚と一覧 sheet.png を描く
  python review.py eng ROOT           ROOT/engineering.json の宣言を実物の形と突き合わせ、engineering_check.json を書く"""
import sys,json,re,pathlib,numpy as np; sys.path.insert(0,str(pathlib.Path(__file__).parent)); import rallykit as K
from PIL import Image,ImageDraw,ImageFont
def last(root):
    d=[x for x in sorted((pathlib.Path(root)/"checkpoints").iterdir()) if (x/"parts.json").is_file()][-1]; z=np.load(d/"mesh.npz"); return d,json.load(open(d/"parts.json",encoding="utf-8")),(z["P"],z["N"].astype(np.float32),z["I"])
class NoFloor:
    def render(s,*a,**k): pass
def look(root,n):
    d,j,m=last(root); P=j["parts"]; eye=j["eye"]; O=pathlib.Path(root)/"review"/f"p{int(n):02d}"; assert not O.exists(),f"{O} は既にある。番号を進める"; O.mkdir(parents=True)
    names=[]; SZ=(1600,900); s=K.Studio(P,m,size=SZ)
    def save(st,k,**a): st.draw(**a).save(O/f"{k}.png"); names.append(k)
    save(s,"01_hero",cam=((6900,4300,2100),(0,0,560),21)); save(s,"02_front",cam=((10500,0,1100),(0,0,680),15)); save(s,"03_rear",cam=((-10500,0,1400),(0,0,700),15)); save(s,"04_left",cam=((0,11500,900),(0,0,640),19)); save(s,"05_right",cam=((0,-11500,900),(0,0,640),19)); save(s,"06_rear34",cam=((-6900,-4300,2300),(0,0,600),21)); save(s,"07_top",cam=((0,.1,12500),(0,0,0),20))
    save(s,"08_nose_close",cam=((4700,1500,1000),(1500,150,560),26)); save(s,"09_tail_close",cam=((-4900,1500,1200),(-1500,100,650),26))
    CUT=r"^(roof|glass|door_|body|hood|trunk|aero|livery|lights|fender)"; save(s,"10_cabin_open",hide=CUT,cam=((2300,2700,2700),(-150,0,600),30))
    if eye:
        for k,y in(("11_driver_eye",eye[1]),("12_codriver_eye",-eye[1])): save(s,k,cam=((eye[0],y,eye[2]),(eye[0]+900,y*.55,eye[2]-260),78))
    g=[dict(p,mat=p["mat"] if re.match("drive|suspension|wheel",p["group"]) else "ghost") for p in P]; K.MAT["ghost"]=(.1,.1,.07); x=K.Studio(g,m,size=SZ); save(x,"13_xray34",cam=((5600,4300,3300),(0,0,480),25)); save(x,"14_xray_side",cam=((0,11500,900),(0,0,640),19))
    s.fl=NoFloor(); keep={p["name"] for p in P if re.match("drive|suspension|wheel|chassis",p["group"])}; s.draw(only=keep,cam=((900,700,-7500),(0,0,300),30)).save(O/"15_under.png"); names.append("15_under")
    f=ImageFont.truetype("C:/Windows/Fonts/BIZ-UDGothicB.ttc",22); S=Image.new("RGB",(5*480,3*300),(30,30,33)); q=ImageDraw.Draw(S)
    for i,k in enumerate(names): a,b=i%5*480,i//5*300; S.paste(Image.open(O/f"{k}.png").resize((476,268)),(a,b+30)); q.text((a+6,b+4),k,font=f,fill="white")
    S.save(O/"sheet.png"); json.dump(dict(t=K.now(),checkpoint=d.name,images=names),open(O/"info.json","w",encoding="utf-8")); K.log(root,"review",f"見た目の確認 {int(n)} 回目を撮影",checkpoint=int(d.name),folder=f"review/{O.name}"); print("checkpoint",d.name,"->",O,len(names),"枚")
def cloud(v,sp,rng=np.random.default_rng(0)):
    t=v.reshape(-1,3,3).astype(float); a=np.linalg.norm(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),axis=1)/2; n=np.minimum(np.ceil(a/sp**2).astype(int),20000); i=np.repeat(np.arange(len(t)),n); r=rng.random((len(i),2)); f=r.sum(1)>1; r[f]=1-r[f]; q=t[i]; return np.vstack([q[:,0]+(q[:,1]-q[:,0])*r[:,:1]+(q[:,2]-q[:,0])*r[:,1:],t.reshape(-1,3)])
def eng(root):
    from scipy.spatial import cKDTree; root=pathlib.Path(root); d,j,(P,_,I)=last(root); parts=j["parts"]; ix={p["name"]:i for i,p in enumerate(parts)}; E=json.load(open(root/"engineering.json",encoding="utf-8")); V={}; R=[]; val={}
    vert=lambda n:P[I==ix[n]]
    def cl(n):
        if n not in V: V[n]=cloud(vert(n),4.)
        return V[n]
    def ck(k,ok,t): R.append(dict(check=k,ok=bool(ok),text=t)); print("OK " if ok else "NG ",k,"|",t)
    # 1 動力の道
    used=set(); reach=set()
    for q in E["power_paths"]:
        bad=[n for n in q if n not in ix]
        if bad: ck("動力の道",0,f"部品がない {bad}"); continue
        used|=set(q); w=parts[ix[q[-1]]]["group"]; g=[]
        for a,b in zip(q,q[1:]): g.append(float(cKDTree(cl(a)).query(cl(b))[0].min()))
        ok=max(g)<=6 and w.startswith("wheel_"); reach|={w} if ok else set(); ck("動力の道",ok," → ".join(q)+f"（つなぎ目の最大のすき間 {max(g):.1f} mm、終点 {w}）")
    ck("駆動輪",reach==set("wheel_"+w for w in E["driven_wheels"]),f"宣言 {E['driven_wheels']} / 実際に届いた {sorted(reach)}")
    dr={p["name"] for p in parts if p["group"]=="drive"}; ck("動力部品の分類",used-{q[-1] for q in E["power_paths"] if q}<=dr,f"道の途中の部品は group を drive にする。違うもの: {sorted(n for q in E['power_paths'] for n in q[:-1] if n in ix and n not in dr)}")
    # 2 軸の角度（形から主軸を測る）
    A=[]
    for n,ax in [(n,1) for n in E["half_shafts"]]+[(n,0) for n in E["prop_shafts"]]:
        if n not in ix: ck("軸",0,f"部品がない {n}"); continue
        v=np.unique(vert(n).round(1),axis=0).astype(float); u=np.linalg.svd(v-v.mean(0),full_matrices=False)[2][0]; a=float(np.degrees(np.arccos(min(1,abs(u[ax]))))); A.append(a); lim=E.get("max_half_shaft_deg",12) if ax else E.get("max_prop_shaft_deg",5); ck("軸の角度",a<=lim,f"{n} {a:.1f}度（上限 {lim}）")
    # 3 重さ
    M=[]; seen=set()
    for r in E["mass"]:
        if "pos" in r: M.append((r["kg"],*r["pos"],r["item"])); continue
        ns=[n for n in ix if re.fullmatch(r["parts"],n)]
        if not ns: ck("重さの表",0,f"{r['item']}: 部品がない {r['parts']}"); continue
        dup=seen&set(ns); seen|=set(ns)
        if dup: ck("重さの表",0,f"{r['item']}: 二重に数えた {sorted(dup)[:4]}")
        c=np.vstack([cl(n) for n in ns]).mean(0); M.append((r["kg"],*c,r["item"]))
    W=np.array([m[:4] for m in M],float); T=W[:,0].sum(); cg=(W[:,:1]*W[:,1:]).sum(0)/T; wc={w:(lambda v:(v.min(0)+v.max(0))/2)(np.vstack([vert(p["name"]) for p in parts if p["group"]=="wheel_"+w])) for w in("FL","FR","RL","RR")}; xf,xr=wc["FL"][0],wc["RL"][0]
    val.update(total_kg=T,front_pct=100*(cg[0]-xr)/(xf-xr),cg_x=cg[0],cg_y=cg[1],cg_z=cg[2],yaw_inertia_kgm2=float((W[:,0]*((W[:,1]-cg[0])**2+(W[:,2]-cg[1])**2)).sum()/1e6),wheelbase=xf-xr,track_front=wc["FL"][1]-wc["FR"][1],track_rear=wc["RL"][1]-wc["RR"][1],drive_min_z=min(vert(n)[:,2].min() for n in dr) if dr else 0)
    under=[p for p in parts if not re.match("wheel_|suspension",p["group"]) and "flap" not in p["name"].lower()]; b=min(under,key=lambda p:p["min"][2]); val["belly_z"]=b["min"][2]; val["belly_part"]=b["name"]
    v=np.array([p["max"] for p in parts]).max(0)-np.array([p["min"] for p in parts]).min(0); val.update(length=v[0],width=v[1],height=v[2])
    for t in E["targets"]:
        x=val.get(t["key"]); lo,hi=t.get("min",-1e9),t.get("max",1e9); ck("目標",x is not None and lo<=x<=hi,f"{t['name']}: {t['key']}={x if x is None else round(float(x),1)}（目標 {t.get('min','')}〜{t.get('max','')}）")
    # 4 車輪を切って上下させたときの当たり
    s=E["wheel_motion"]; near=[p for p in parts if not re.match("wheel_|suspension",p["group"]) and p["name"] not in E["half_shafts"]]; C=[(p["name"],cloud(vert(p["name"]),9.)) for p in near if abs(np.array([p["min"][1],p["max"][1]])).max()>350]
    for w in("FL","FR","RL","RR"):
        ty=[p for p in parts if p["group"]=="wheel_"+w and re.search("tyre|tire",p["name"],re.I)]; v=np.vstack([vert(p["name"]) for p in ty]); c=(v.min(0)+v.max(0))/2; rad=(v[:,2].max()-v[:,2].min())/2-3; hw=(v[:,1].max()-v[:,1].min())/2-3; st=s["steer_deg_front"] if w[0]=="F" else s.get("steer_deg_rear",0); hit={}
        for a in sorted({-st,-st/2,0,st/2,st}):
            for z in(s["bump_mm"],0,-s["droop_mm"]):
                if abs(a)==st and st and z==s["bump_mm"]: z=z*.6   # 全切りと全縮みは同時に見込まない
                t=np.radians(a); ax=np.array([-np.sin(t),np.cos(t),0]); ce=c+[0,0,z]
                for n,q in C:
                    r=q-ce; u=r@ax; h=np.linalg.norm(r-u[:,None]*ax,axis=1); k=(abs(u)<hw)&(h<rad)
                    if k.sum()>2: dp=float(np.minimum(rad-h[k],hw-abs(u[k])).max()); hit[n]=max(hit.get(n,(0,)),(round(dp,1),f"切れ角{a:.0f}度 上下{z:+.0f}mm"))
        ck("車輪の逃げ",not hit,f"{w} 当たる部品 {len(hit)}: "+(", ".join(f"{n} {h[0]}mm({h[1]})" for n,h in sorted(hit.items(),key=lambda x:-x[1][0])[:6]) or "なし"))
    # 5 写し間違い
    key={}; [key.setdefault((tuple(p["min"]),tuple(p["max"])),[]).append(p["name"]) for p in parts]; du=[v for v in key.values() if len(v)>1]; ck("同じ場所の重複",not du,str(du[:6]) if du else "なし")
    ok=all(r["ok"] for r in R); json.dump(dict(t=K.now(),checkpoint=d.name,ok=ok,values={k:(v if isinstance(v,str) else round(float(v),1)) for k,v in val.items()},masses=[dict(item=m[4],kg=m[0],x=round(float(m[1])),y=round(float(m[2])),z=round(float(m[3]))) for m in M],checks=R),open(root/"engineering_check.json","w",encoding="utf-8"),ensure_ascii=False,indent=1); print({k:(v if isinstance(v,str) else round(float(v),1)) for k,v in val.items()}); print("RESULT","PASS" if ok else "FAIL","checkpoint",d.name); return ok
if __name__=="__main__":
    if sys.argv[1]=="look": look(sys.argv[2],sys.argv[3])
    else: sys.exit(0 if eng(sys.argv[2]) else 1)
