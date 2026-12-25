"""rallykit: 3台共通の記録・描画・検査キット（CadQuery 2.8）。cadquery、moderngl、trimesh、pillow を使う
座標: mm、+X=前、+Y=左、+Z=上、地面 Z=0、原点=ホイールベース中央の真下（車体中心線 Y=0）"""
import json,sys,time,re,hashlib,shutil,datetime,pathlib,numpy as np
MAT={"paint":(.55,.35,1.),"gloss":(.6,.2,1.),"metal":(.9,.5,1.),"rubber":(.08,.0,1.),"fabric":(.03,.0,1.),"plastic":(.2,.05,1.),"carbon":(.45,.1,1.),"glass":(.9,.4,.28),"lens":(.9,.4,.55),"light":(.2,1.,1.)}
def part(name,group,stage,color,shape,mat="paint"):
    """name=一意の英数字名 / group=body,door_L,door_R,hood,trunk,roof,glass,chassis,suspension,wheel_FL..RR,aero,lights,cage,seat,dash,controls,electronics,safety,trim,livery など / stage=組み立て順の整数 1.. / color='#RRGGBB' / shape=cq.Workplane か cq.Shape / mat=MATのキー"""
    assert re.fullmatch(r"[A-Za-z0-9_\-]+",name),name; assert re.fullmatch(r"#[0-9a-fA-F]{6}",color),(name,color); assert mat in MAT,(name,mat)
    if hasattr(shape,"vals"):
        import cadquery as cq; v=[x for x in shape.vals() if isinstance(x,cq.Shape)]; assert v,name+": 形状が空"; shape=v[0] if len(v)==1 else cq.Compound.makeCompound(v)
    return dict(name=name,group=group,stage=int(stage),color=color.lower(),mat=mat,shape=shape)
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="milliseconds")
def log(root,kind,text,**k):
    """kind: concept / plan / decision / build / problem / fix / check / done"""
    root=pathlib.Path(root); root.mkdir(exist_ok=True,parents=True); x=dict(t=now(),kind=kind,text=text,**k)
    with open(root/"worklog.jsonl","a",encoding="utf-8") as f: f.write(json.dumps(x,ensure_ascii=False)+"\n")
def mesh(parts,tol=.8,ang=.22):
    P=[];N=[];I=[]
    for i,p in enumerate(parts):
        v,f=p["shape"].tessellate(tol,ang); v=np.array([(q.x,q.y,q.z) for q in v],np.float32).reshape(-1,3); f=np.array(f,np.int64).reshape(-1,3)
        if not len(f): raise ValueError(p["name"]+": 面がない")
        a,b,c=v[f[:,0]],v[f[:,1]],v[f[:,2]]; fn=np.cross(b-a,c-a); n=np.stack([sum(np.bincount(f[:,j],fn[:,k],len(v)) for j in range(3)) for k in range(3)],1).astype(np.float32)
        n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9); P.append(v[f].reshape(-1,3)); N.append(n[f].reshape(-1,3)); I.append(np.full(len(f)*3,i,np.int32))
    return np.concatenate(P),np.concatenate(N),np.concatenate(I)
VIEWS=dict(hero=((7600,4700,2500),(60,0,600),20),rear=((-7600,-4700,2700),(-60,0,620),20),side=((0,11500,900),(0,0,640),21),top=((0,0.1,12500),(0,0,0),23),cutaway=((4300,3900,4300),(-150,0,560),27),cockpit=None)
HIDE=dict(cutaway=r"^(body|roof|glass|door_|hood|trunk|aero|livery|lights|fender)")
VS="#version 330\nuniform mat4 M;uniform mat4 S;in vec3 p;in vec3 n;in vec4 c;in vec2 m;out vec3 P;out vec3 N;out vec4 C;out vec2 Q;out vec4 L;void main(){P=p;N=n;C=c;Q=m;L=S*vec4(p,1);gl_Position=M*vec4(p,1);}"
FS="""#version 330
uniform vec3 eye;uniform sampler2DShadow sh;uniform int floor_;uniform vec3 bg;in vec3 P;in vec3 N;in vec4 C;in vec2 Q;in vec4 L;out vec4 o;
float shade(){vec3 q=L.xyz/L.w*.5+.5;if(q.z>1.||q.x<0.||q.x>1.||q.y<0.||q.y>1.)return 1.;float s=0.;for(int i=-3;i<=3;i++)for(int j=-3;j<=3;j++)s+=texture(sh,vec3(q.xy+vec2(i,j)*(floor_==1?.0016:.0006),q.z-.0012));return s/49.;}
void main(){vec3 V=normalize(eye-P),n=normalize(N);if(floor_==0&&dot(n,V)<0.)n=-n;float s=shade();
if(floor_==1){float r=length(P.xy)/9500.;vec3 g=mix(vec3(.80,.81,.82),bg,smoothstep(.25,1.,r));o=vec4(g*(.62+.38*s),1);return;}
vec3 K=normalize(vec3(.45,.55,1.)),F=normalize(vec3(.6,-.8,.35));vec3 a=pow(C.rgb,vec3(2.2));float d=max(dot(n,K),0.)*mix(.25,1.,s);float h=.5+.5*n.z;vec3 col=a*(d*1.05+.42*h+.16+.22*max(dot(n,F),0.));
vec3 R=reflect(-V,n);float fr=pow(1.-max(dot(n,V),0.),4.);float box=smoothstep(.55,.75,R.z)*smoothstep(.95,.85,abs(R.y))+.35*smoothstep(.0,.5,R.z);float sp=pow(max(dot(n,normalize(K+V)),0.),90.);
if(Q.y>.9)col=a*1.5+.15;else{vec3 t=mix(vec3(1),a*1.6,Q.y>.4?1.:0.);col+=t*Q.x*(box*(.06+.5*fr)+sp*.8*mix(.3,1.,s));}
o=vec4(pow(clamp(col,0.,1.),vec3(1./2.2)),clamp(C.a+fr*.35*step(C.a,.99),0.,1.));}"""
def persp(f,a,n,z): t=1/np.tan(np.radians(f)/2); return np.array([[t/a,0,0,0],[0,t,0,0],[0,0,(z+n)/(n-z),2*z*n/(n-z)],[0,0,-1,0]])
def look(e,t,up=(0,0,1)):
    e=np.array(e,float); f=np.array(t,float)-e; f/=np.linalg.norm(f); u=np.array(up,float)
    if abs(f@u)>.999: u=np.array([1.,0,0])
    s=np.cross(f,u); s/=np.linalg.norm(s); u=np.cross(s,f); M=np.eye(4); M[0,:3]=s; M[1,:3]=u; M[2,:3]=-f; M[:3,3]=-M[:3,:3]@e; return M
class Studio:
    """繰り返し描く場合はこれを再利用。draw(view,hide=正規表現(groupに一致),only=名前集合,cam=(eye,target,fov))"""
    def __init__(s,parts,data,size=(1280,720),bg=(.62,.70,.76)):
        import moderngl as g; s.g=g; s.bg=bg; s.parts=parts; s.size=size; s.x=x=g.create_standalone_context(require=330); P,N,I=data; col=np.array([[int(p["color"][k:k+2],16)/255 for k in(1,3,5)]+[MAT[p["mat"]][2]] for p in parts],np.float32); m=np.array([MAT[p["mat"]][:2] for p in parts],np.float32); s.I=I
        s.pr=x.program(vertex_shader=VS,fragment_shader=FS); s.sp=x.program(vertex_shader="#version 330\nuniform mat4 S;in vec3 p;void main(){gl_Position=S*vec4(p,1);}",fragment_shader="#version 330\nvoid main(){}")
        s.vb=x.buffer(np.hstack([P,N,col[I],m[I]]).astype("f4").tobytes()); s.ib=x.buffer(reserve=max(4,len(I)*4),dynamic=True); s.va=x.vertex_array(s.pr,[(s.vb,"3f 3f 4f 2f","p","n","c","m")],s.ib); s.vs=x.vertex_array(s.sp,[(s.vb,"3f 36x","p")],s.ib)
        q=np.array([[-1,-1],[1,-1],[1,1],[-1,-1],[1,1],[-1,1]],float)*30000; s.fl=x.vertex_array(s.pr,[(x.buffer(np.hstack([q,np.zeros((6,1)),np.tile([0,0,1,1,1,1,1,0,0],(6,1))]).astype("f4").tobytes()),"3f 3f 4f 2f","p","n","c","m")])
        s.dt=x.depth_texture((4096,4096)); s.dt.compare_func="<="; s.sf=x.framebuffer(depth_attachment=s.dt); W,H=size[0]*2,size[1]*2; s.fb=x.framebuffer([x.renderbuffer((W,H),4,samples=4)],x.depth_renderbuffer((W,H),samples=4)); s.rs=x.framebuffer([x.renderbuffer((W,H),4)])
        r=5200; o=np.diag([1/r,1/r,-1/9000,1.]); s.S=o@look(np.array([.45,.55,1.])*6000,(0,0,0)); s.gl=np.array([MAT[p["mat"]][2]<1 for p in parts])
    def draw(s,view="hero",hide=None,only=None,cam=None):
        from PIL import Image
        x=s.x; g=s.g; e,t,f=cam or VIEWS[view]; keep=np.array([(only is None or p["name"] in only) and not(hide and re.search(hide,p["group"])) for p in s.parts],bool); near=15 if np.linalg.norm(np.array(e))<2500 else 300
        M=persp(f,s.size[0]/s.size[1],near,60000)@look(e,t); so=np.flatnonzero((keep&~s.gl)[s.I]).astype("u4"); tr=np.flatnonzero((keep&s.gl)[s.I]).astype("u4"); s.pr["M"].write(M.T.astype("f4").tobytes()); s.pr["S"].write(s.S.T.astype("f4").tobytes()); s.sp["S"].write(s.S.T.astype("f4").tobytes()); s.pr["eye"]=tuple(map(float,e)); s.pr["bg"]=s.bg
        x.enable(g.DEPTH_TEST); x.disable(g.BLEND); s.sf.use(); s.sf.clear(depth=1.)
        if len(so): s.ib.write(so.tobytes()); s.vs.render(vertices=len(so))
        s.fb.use(); s.fb.clear(*s.bg,1.,depth=1.); s.dt.use(0); s.pr["floor_"]=1; s.fl.render(); s.pr["floor_"]=0
        if len(so): s.va.render(vertices=len(so))
        if len(tr): s.ib.write(tr.tobytes()); x.enable(g.BLEND); x.blend_func=g.SRC_ALPHA,g.ONE_MINUS_SRC_ALPHA; s.fb.depth_mask=False; s.va.render(vertices=len(tr)); s.fb.depth_mask=True
        x.copy_framebuffer(s.rs,s.fb); return Image.frombytes("RGB",s.rs.size,s.rs.read(components=3,alignment=1)).transpose(1).resize(s.size,3)
def checkpoint(root,parts,note,eye=None,views=("hero","cutaway"),final=False,why=""):
    """保存と記録を同時に行う。eye=運転者の目の位置(x,y,z)。シート・ヘッドレストの内側に入れず、背もたれより前の空間に置く。形が前回と同じなら保存しない（final=Trueは除く）"""
    root=pathlib.Path(root); names=[p["name"] for p in parts]; dup={n for n in names if names.count(n)>1}; assert not dup,("名前の重複",dup); T=time.time(); C=root/"checkpoints"; C.mkdir(parents=True,exist_ok=True); k=1+max([int(d.name[:3]) for d in C.iterdir() if d.name[:3].isdigit()] or [0]); D=C/f"{k:03d}"
    data=mesh(parts); info=[]
    for i,p in enumerate(parts):
        q=data[0][data[2]==i]; h=hashlib.sha1(q.tobytes()+p["color"].encode()+p["mat"].encode()).hexdigest()[:12]; info.append(dict({a:p[a] for a in("name","group","stage","color","mat")},min=q.min(0).round(1).tolist(),max=q.max(0).round(1).tolist(),hash=h))
    old=C/f"{k-1:03d}"/"parts.json"; prev={x["name"]:x["hash"] for x in json.load(open(old,encoding="utf-8"))["parts"]} if old.exists() else {}
    added=[x["name"] for x in info if x["name"] not in prev]; changed=[x["name"] for x in info if prev.get(x["name"],x["hash"])!=x["hash"]]; removed=[n for n in prev if n not in names]
    if prev and not(added or changed or removed) and not final: print("前回の checkpoint と同じ形なので保存しません"); return C/f"{k-1:03d}"
    D.mkdir(); np.savez_compressed(D/"mesh.npz",P=data[0],N=data[1].astype(np.float16),I=data[2]); (D/"src").mkdir(); [shutil.copy2(f,D/"src"/f.name) for f in root.glob("*.py")]
    json.dump(dict(t=now(),note=note,why=why,eye=eye,final=final,parts=info,added=added,changed=changed,removed=removed),open(D/"parts.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
    st=Studio(parts,data); vs=list(VIEWS) if final else list(views)
    for v in vs:
        if v=="cockpit":
            if eye: st.draw(cam=(eye,(eye[0]+900,eye[1]*.55,eye[2]-260),78)).save(D/"cockpit.png")
        else: st.draw(v,hide=HIDE.get(v)).save(D/f"{v}.png")
    if eye and "cockpit" not in vs: st.draw(cam=(eye,(eye[0]+900,eye[1]*.55,eye[2]-260),78)).save(D/"cockpit.png")
    if final: export(root,parts,data)
    log(root,"checkpoint",note,why=why,checkpoint=k,parts=len(parts),added=len(added),changed=len(changed),removed=len(removed),sec=round(time.time()-T,1)); print(f"checkpoint {k:03d}: {len(parts)}部品 +{len(added)} ~{len(changed)} -{len(removed)}  {time.time()-T:.1f}s  -> {D}",flush=True); return D
def export(root,parts,data=None):
    import cadquery as cq,trimesh; root=pathlib.Path(root); a=cq.Assembly(name=root.name)
    for p in parts: a.add(p["shape"],name=p["name"],color=cq.Color(*[int(p["color"][k:k+2],16)/255 for k in(1,3,5)],MAT[p["mat"]][2]))
    a.export(str(root/"model.step")); P,N,I=data or mesh(parts); s=trimesh.Scene(); R=np.array([[0,.001,0],[0,0,.001],[.001,0,0]])   # GLB: m, Y上, 前=+Z
    for i,p in enumerate(parts):
        q=I==i; v=P[q]@R.T; n=N[q]@(R*1000).T; m=trimesh.Trimesh(v,np.arange(len(v)).reshape(-1,3),vertex_normals=n,process=False); r=MAT[p["mat"]]; c=[int(p["color"][k:k+2],16) for k in(1,3,5)]; m.visual=trimesh.visual.TextureVisuals(material=trimesh.visual.material.PBRMaterial(name=p["mat"]+p["color"],baseColorFactor=c+[int(r[2]*255)],metallicFactor=.9 if p["mat"]=="metal" else 0.,roughnessFactor=float(1-r[0]*.85),alphaMode="BLEND" if r[2]<1 else "OPAQUE")); s.add_geometry(m,node_name=p["name"],geom_name=p["name"])
    s.export(str(root/"model.glb"))
def clash(parts,ga,gb,min_mm3=1000.):
    """groupの正規表現 ga と gb の部品どうしの食い込み（体積 mm3）を返す"""
    out=[]; bb={p["name"]:p["shape"].BoundingBox() for p in parts}
    for a in parts:
        if not re.search(ga,a["group"]): continue
        for b in parts:
            if a is b or not re.search(gb,b["group"]): continue
            x,y=bb[a["name"]],bb[b["name"]]
            if x.xmax<y.xmin or y.xmax<x.xmin or x.ymax<y.ymin or y.ymax<x.ymin or x.zmax<y.zmin or y.zmax<x.zmin: continue
            try: v=a["shape"].intersect(b["shape"]).Volume()
            except Exception as e: v=-1
            if v<0 or v>min_mm3: out.append((a["name"],b["name"],round(v)))
    return out
NEED=dict(meter=2,display=1,steering=2,pedal=3,shifter=1,handbrake=1,switch=8,seat=6,harness=8,cage=12,dash=3,door_trim=2,extinguisher=1,codriver=2,mirror=3,vent=2)
def verify(root):
    """受け入れ検査。verify.json を書き、結果を表示する"""
    import cadquery as cq; root=pathlib.Path(root); C=[d for d in sorted((root/"checkpoints").iterdir()) if (d/"parts.json").is_file()]; J=[json.load(open(d/"parts.json",encoding="utf-8")) for d in C]; L=J[-1]; P=L["parts"]; n=[p["name"].lower() for p in P]; r={}
    for f in("CONCEPT.md","README.md","car.py","model.step","model.glb","worklog.jsonl"): r["file:"+f]=(root/f).is_file() and (root/f).stat().st_size>400
    g={p["group"] for p in P}; r["groups:"]=all(x in g for x in("door_L","door_R","wheel_FL","wheel_FR","wheel_RL","wheel_RR","glass","cage","seat","dash"))
    for k,v in NEED.items(): c=sum(k in x for x in n); r[f"interior:{k}>={v} ({c})"]=c>=v
    W=[json.loads(x) for x in open(root/"worklog.jsonl",encoding="utf-8")]; u=1+sum(bool(j["added"] or j["changed"] or j["removed"]) for j in J[1:]); r[f"distinct checkpoints>=12 ({u})"]=u>=12; r["last checkpoint is final"]=bool(L.get("final")); r["log:concept"]=any(x["kind"]=="concept" for x in W); pf=sum(x["kind"] in("problem","fix") for x in W); print("info problem/fix logs:",pf)
    lo=np.array([p["min"] for p in P]).min(0); hi=np.array([p["max"] for p in P]).max(0); s=hi-lo; r[f"size 3400-4900 x 1650-2150 x 1150-1750 {s.round().tolist()}"]=bool(3400<s[0]<4900 and 1650<s[1]<2150 and 1150<s[2]<1750); r[f"on ground z={lo[2]:.1f}"]=bool(abs(lo[2])<8)
    if r["file:model.step"]:
        q=cq.importers.importStep(str(root/"model.step")); S=q.solids().vals(); bad=sum(not x.isValid() for x in S); r[f"step solids {len(S)} invalid {bad}"]=len(S)>=len(P)*.9 and bad==0
    f=C[-1]/"cockpit.png"
    if f.is_file(): from PIL import Image; a=np.asarray(Image.open(f).convert("L").resize((64,36)),float); r[f"cockpit image has detail (std {a.std():.0f})"]=bool(a.std()>14 and np.abs(np.diff(a,axis=1)).mean()>2)
    else: r["cockpit image"]=False
    ok=all(r.values()); json.dump(dict(t=now(),ok=ok,parts=len(P),checks=r),open(root/"verify.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
    for k,v in r.items(): print("OK " if v else "NG ",k)
    print("RESULT","PASS" if ok else "FAIL",len(P),"parts"); return ok
if __name__=="__main__":
    if sys.argv[1]=="verify": sys.exit(0 if verify(sys.argv[2]) else 1)
    if sys.argv[1]=="log": log(sys.argv[2],sys.argv[3],sys.argv[4])
