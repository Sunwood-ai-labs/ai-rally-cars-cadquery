"""one.py CAR ID OUT [RG=a-b] | CAR still ID:t ...   v5 の新しい場面。暗いスタジオで、部品が育ち、失敗が光り、作り直される"""
import sys,os; s0=open(os.path.dirname(os.path.abspath(__file__))+"/story.py",encoding="utf-8").read(); exec(s0[:s0.index("def setup2(")])
def PC(x,Y):
    """行き過ぎない3次補間（PCHIP）"""
    h=np.diff(x)[:,None]; d=np.diff(Y,axis=0)/h; m=np.zeros_like(Y); w1=2*h[1:]+h[:-1]; w2=h[1:]+2*h[:-1]; g=d[:-1]*d[1:]>0
    with np.errstate(all="ignore"): v=(w1+w2)/(w1/d[:-1]+w2/d[1:])
    m[1:-1]=np.where(g,v,0)
    def f(t):
        i=int(np.clip(np.searchsorted(x,t,"right")-1,0,len(x)-2)); H=x[i+1]-x[i]; u=(t-x[i])/H; return (1+2*u)*(1-u)**2*Y[i]+u*(1-u)**2*H*m[i]+u*u*(3-2*u)*Y[i+1]+u*u*(u-1)*H*m[i+1]
    return f
O1=import_module("one_"+cn); BEAT={b[0]:b for b in O1.B}; T0={}; _t=0
for b in O1.B: T0[b[0]]=_t; _t+=b[2]
_c=np.array(O1.CAM,float); _c[:,3:]*=SZ; PATH=PC(_c[:,0],_c[:,1:])
def camera_at(T):
    a,el,d,x,y,z=PATH(min(T,_c[-1,0])); a,el=math.radians(a),math.radians(el); q=np.array([x,y,z]); aim(S["c"],q+d*np.array([math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)]),q,50)
if hasattr(O1,"BT"): import rig2; rig2.BT=O1.BT
names=lambda i:{p["name"]:p for p in json.load(open(CP(i)+"/parts.json",encoding="utf8"))["parts"]}
isopen=lambda p:bool(re.match(O1.OPEN,p["group"])); big=lambda p:max(np.subtract(p["max"],p["min"]))>350
out3=lambda t,a,d:1-(1-min(1,max(0,(t-a)/d)))**3
def setup5(b):
    _,kind,D,k=BEAT[b]; fresh(False); S["b"]=b; sc.cycles.transparent_max_bounces=64
    if kind=="code":
        L=np.load(ROOT+f"film/src/{cn}_curves.npz"); S["ring"]=[line(r/1000,.0028,(.85,.9,1.),2.6,True) for r in L["R"][::-1]]; S["O"]=load_cp(1,lambda p:True,lambda p:True)[1]
        if "x" not in L: S["ln"]={n:[line(L[k]/1000) for k in L.files if k.startswith(n+"_")] for n in("HW","ZB","ZS","ZP","ZC")}; return
        x=L["x"]/1000; g=lambda y,z:np.c_[x,np.broadcast_to(y,x.shape)/1000,np.broadcast_to(z,x.shape)/1000]; hw=L["HW"]; S["ln"]={"HW":[line(g(hw,L["ZS"]*0+4)),line(g(-hw,L["ZS"]*0+4))],"ZS":[line(g(hw-26,L["ZS"])),line(g(26-hw,L["ZS"]))],"ZP":[line(g(hw-135,L["ZP"])),line(g(135-hw,L["ZP"]))],"ZC":[line(g(0*hw,L["ZC"]))],"ZB":[line(g(hw-48,L["ZB"])),line(g(48-hw,L["ZB"]))]}
    elif kind=="b":
        sh=k.get("shell"); O=load_cp(k["cp"],lambda p:(sh or k["cp"]<3) or not isopen(p))[1]; q=k.get("base",k["cp"]-1); old=names(q) if q else {}; S["O"]=O; S["new"]=[n for n in O if (n.split("#")[0] not in old) and not(sh in("up","down") and isopen(O[n][1])) and not(k.get("skip") and re.search(k["skip"],n))]; S["new"].sort(key=lambda n:-O[n][1]["max"][0]); [tint(O[n][0],"NEW",AMB) for n in S["new"]]; S["sh"]=[n for n in O if isopen(O[n][1])]
        if b in getattr(O1,"MOVE",("b05","b06","b07","b08","b10")): S["rig"]=rig.Rig(sc,[(n,o) for n,(o,p) in O.items()],D,lambda t:rig.build(T0[b]+t))
        if k.get("block"): S["bl"]=load_cp(1,lambda p:True,lambda p:True)[1]
    elif kind=="f":
        op=k.get("shell")=="on"; red=lambda p:bool(re.search(k["red"],p["name"])); sol=lambda p:bool(re.search(k["only"],p["name"]) or (k.get("keep") and re.search(k["keep"],p["name"]))); w=lambda p:(op or not isopen(p)) and not(k.get("gone") and re.search(k["gone"],p["name"])); S["A"]=load_cp(k["a"],w,lambda p:not sol(p))[1]; an=names(k["a"]); wb=lambda p:w(p) and (p["name"] in an or sol(p)); S["Bp"]=load_cp(k["b"],wb,lambda p:not sol(p))[1]; S["red"]=[n for n,(o,p) in S["A"].items() if red(p)]; S["fix"]=[n for n,(o,p) in S["Bp"].items() if red(p) or n not in an]; [tint(S["A"][n][0],"RED",(1.,.02,.008),(.35,.012,.01)) for n in S["red"]]; [tint(S["Bp"][n][0],"FIX",AMB) for n in S["fix"]]
        S["in"]=[(o,p) for q in("A","Bp") for n,(o,p) in S[q].items() if op and not sol(p) and not(isopen(p) and big(p)) and not p["group"].startswith("wheel")]
LIT=dict(TOP=210,SIDE_L=190,SIDE_R=230,BACK=250,NOSE=110,CAB=0)
def pose5(b,t):
    if "rig" in S: S["rig"].at(t)
    _,kind,D,k=BEAT[b]; c=S["c"]
    if kind!="shots": camera_at(T0[b]+t)
    if kind=="code":
        st={"HW":(2.5,1.5),"ZB":(3.3,1.0),"ZS":(3.9,.9),"ZP":(4.4,.9),"ZC":(4.9,.8)}; sh=ez((t-7.9)/1.3)
        for n,(a0,d) in st.items():
            for o,m in S["ln"][n]: u=ez((t-a0)/d); o.data.bevel_factor_end=max(u,.0001); o.hide_render=u<=0 or t>9.4; m.inputs[1].default_value=4.*(1-ez((t-8.4)/.9))
        for i,(o,m) in enumerate(S["ring"]): u=ez((t-5.6-i*.075)/.5); o.data.bevel_factor_end=max(u,.0001); o.hide_render=u<=0 or t>9.4; m.inputs[1].default_value=2.6*(1-ez((t-8.4)/.9))
        scan(-2.1+4.3*sh,12 if 0<sh<1 else 0,0.,AMB); [setattr(o,"hide_render",sh<=0) for o,_ in S["O"].values()]; w=ez((t-7.6)/1.6); E(**{n:v*w+(16 if n in("TOP","BACK") else 8)*(1-w)*ez(t/2) for n,v in LIT.items()})
    elif kind=="b":
        q=1. if k.get("shell")=="on" or cn=="opus" or k["cp"]<3 else 1.5; q=q if k.get("shell") is None else 1.; E(**{n:v*q for n,v in LIT.items()}); lamps(3); n=max(1,len(S["new"])); sh=k.get("shell"); d0=1.0 if sh=="down" else .55 if sh=="up" else .15 if k.get("block") else .02; sp=min(.75,D-d0-1.0)
        for i,m in enumerate(S["new"]): o,p=S["O"][m]; u=out3(t,d0+sp*i/n,.6); o.hide_render=u<=0; o.location=(0,0,.5*(1-u))
        glow("NEW",.5*max(0,1-max(0,t-d0-.35)/(D-d0-.45))**1.6)
        if sh in("up","down"):
            z=3.4*ez(t/1.35) if sh=="up" else 3.0*(1-out3(t,0,1.35))
            for m in S["sh"]: o=S["O"][m][0]; o.location=(0,0,z); o.hide_render=(z>3.35 if sh=="up" else z>2.99)
        if k.get("block"):
            u=ez(t/1.1); scan(2.2-4.6*u,12 if 0<u<1 else 0,0.,AMB); [setattr(o,"hide_render",u>=1) for o,_ in S["bl"].values()]
    elif kind=="f":
        h=D*.47; gi=ez((t-.1)/.8)*(1-ez((t-D+.95)/.85)); g0=2.4-4.9*gi; scan(g0,10 if .005<gi<.995 else 0,k.get("ghost",.17),AMB); lamps(3); E(**{n:v*(1-.45*gi) for n,v in LIT.items()}); on=t<h; up=ez((t-h+.55)/.75)
        for n,(o,p) in S["A"].items():
            r=n in S["red"]; o.hide_render=(not on) if not r else up>=.98; o.location=(0,0,1.5*up) if r else (0,0,0)
        for i,(n,(o,p)) in enumerate(S["Bp"].items()):
            if n in S["fix"]: u=out3(t,h+.05,.75); o.hide_render=u<=0; o.location=(0,0,.45*(1-u))
            else: o.hide_render=on
        for o,p in S["in"]:   # 中の部品は、走査の面が届いた所から順に現れる
            if p["min"][0]/1000>g0-.02: o.hide_render=True
        glow("RED",.85*ez((t-.5)/.5)*(.8+.2*math.cos((t-1.)*4.5))); glow("FIX",.6*max(0,1-max(0,t-h-.6)/1.3)**1.6)
    elif kind=="shots":
        u=D/len(k["cps"]); i=min(len(k["cps"])-1,int(t/u+1e-6)); v=t-i*u
        if S.get("i")!=i:
            for o in S.get("Os",[]): me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
            S["Os"]=car(CP(k["cps"][i]),False,lambda p:False)[1]; S["i"]=i
        a,el,d=O1.SHOT[i]; a+=3*v/u; d=(d-.12*v/u)*SZ; a,el=math.radians(a),math.radians(el); q=np.array([0,0,.62*SZ]); aim(c,q+d*np.array([math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)]),q,50); f=1+1.5*math.exp(-v/.07); lamps(8); E(TOP=190*f,SIDE_L=130*f,SIDE_R=170*f,BACK=190*f,NOSE=70*f,CAB=2)
def shot(path): sc.render.filepath=path; bpy.ops.render.render(write_still=True)
if A[1]=="still":
    cur=None
    for z in A[2:]:
        b,t=z.split(":")
        if b!=cur: setup5(b); cur=b
        pose5(b,float(t)); shot(f"{ROOT}film/test/o_{cn}_{b}_{t}.jpg"); print("SHOT",z,flush=True)
else:
    out=A[1]; os.makedirs(out,exist_ok=True); RG=[int(v) for v in os.environ.get("RG","0-99999").split("-")]
    for b in A[2].split(","):
        ok=lambda f:os.path.exists(f"{out}/{b}_{f:04d}.jpg") and os.path.getsize(f"{out}/{b}_{f:04d}.jpg")>5000; F=[f for f in range(int(round(BEAT[b][2]*30))) if RG[0]<=f<=RG[1] and not ok(f)]
        if F: setup5(b)
        for f in F: pose5(b,f/30); shot(f"{out}/{b}_{f:04d}.jpg")
        print("ALLDONE",b,len(F),flush=True)
