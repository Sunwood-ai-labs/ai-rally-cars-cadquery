"""story.py CAR ID OUT a-b | CAR still ID:t ... ゼロから育つ場面・失敗と直しの場面（形は checkpoints の記録そのもの）"""
import sys,os; src=open(os.path.dirname(os.path.abspath(__file__))+"/scene.py",encoding="utf-8").read(); exec(src[:src.index("def shot(")]); from importlib import import_module
ST=import_module("story_"+cn); BEAT={b[0]:b for b in ST.B}; CP=lambda i:f"{ROOT}cars/{DIR[cn]}/checkpoints/{i:03d}"; AMB=K["acc"]
def fresh(white):
    global S; bpy.ops.wm.read_factory_settings(use_empty=True); import studio; studio.sc=bpy.context.scene; studio.MATS.clear(); globals()["sc"]=studio.sc; S=dict(L=light() if white else dark()); S["c"]=camera(); engine("C",int(os.environ.get("SPP","24"))); dev=os.environ.get("GPU","")
    for d in bpy.context.preferences.addons["cycles"].preferences.devices: d.use=dev in d.name and d.type==os.environ.get("DEVICE","OPTIX")
    if "CAB" in S["L"]: S["L"]["CAB"].visible_glossy=False
    if not white:
        for k in ("SIDE_L","SIDE_R","BACK","NOSE"): C_=bpy.data.collections.new("X_"+k); C_.objects.link(bpy.data.objects["FLOOR"]); S["L"][k].light_linking.receiver_collection=C_; C_.collection_objects[0].light_linking.link_state="EXCLUDE"
def load_cp(i,want,outer=None):
    """want(p) の部品だけを、1部品=1物体で置く"""
    j,V,N,I=load(CP(i)); O={}
    for q,p in enumerate(j["parts"]):
        if want(p):
            k=I==q; W=rig.pieces(p["name"],V[k]) if p["name"] in rig.SPLIT else [slice(None)]
            for i,m in enumerate(W): n=p["name"]+(f"#{i}" if i else ""); O[n]=(obj(n,V[k][m],N[k][m],[mat(p["mat"],p["color"],bool(outer and outer(p)))]),p)
    for o,_ in list(O.values()): x=bpy.data.objects.new("I_"+o.name,o.data); x.location=(0,0,-400); sc.collection.objects.link(x)
    return j,O
def tint(o,name,col,base=None):
    """部品の素材を複製し、光らせる量を後から動かせるようにする"""
    k=(o.data.materials[0].name,name)
    if k not in S.setdefault("T",{}):
        m=o.data.materials[0].copy(); m.name=name+"_"+m.name; b=[n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"]
        if b: b[0].inputs["Emission Color"].default_value=(*col,1); b[0].inputs["Emission Strength"].default_value=0
        if b and base: b[0].inputs["Base Color"].default_value=(*base,1)
        S["T"][k]=(m,b[0] if b else None)
    o.data.materials[0]=S["T"][k][0]
def glow(name,v):
    for (a,n),(m,b) in S.get("T",{}).items():
        if n==name and b: b.inputs["Emission Strength"].default_value=v
def line(pts,r=.0035,col=None,e=4.,cyc=False):
    c=bpy.data.curves.new("L","CURVE"); c.dimensions="3D"; c.bevel_depth=r; c.bevel_resolution=2; s=c.splines.new("POLY"); s.points.add(len(pts)-1); s.points.foreach_set("co",np.c_[pts,np.ones(len(pts))].ravel()); s.use_cyclic_u=cyc; o=bpy.data.objects.new("L",c); sc.collection.objects.link(o); m=bpy.data.materials.new("LINE"); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); q=nt.nodes.new("ShaderNodeEmission"); q.inputs[0].default_value=(*(col or AMB),1); q.inputs[1].default_value=e; w=nt.nodes.new("ShaderNodeOutputMaterial"); nt.links.new(q.outputs[0],w.inputs[0]); c.materials.append(m); return o,q
def setup2(b):
    _,kind,D,k=BEAT[b]; fresh(kind in("grow","fail")); S["b"]=b
    if kind=="grow":
        j,O=load_cp(k["cp"],lambda p:not(k.get("open") and re.match(ST.OPEN,p["group"]))); base=k.get("base",k["cp"]-1); old={p["name"] for p in json.load(open(CP(base)+"/parts.json",encoding="utf8"))["parts"]} if base else set(); S["O"]=O; S["new"]=[n for n in O if n not in old]
        S["new"].sort(key=lambda n:O[n][1]["min"][0]*-1); [tint(O[n][0],"NEW",AMB) for n in S["new"]]
    elif kind=="fail":
        gh=(lambda p:bool(re.search(k["ghost"],p["name"]))) if k.get("ghost") else None; w=lambda p:bool(re.search(k["show"],p["name"]) and re.search(k["grp"],p["group"])) and not(k.get("hide") and re.search(k["hide"],p["name"])); _,S["A"]=load_cp(k["a"],w,gh); S["Bp"]=load_cp(k["b"],w,gh)[1]
        for n,(o,p) in S["A"].items():
            if re.search(k["red"],n): tint(o,"RED",(1.,.03,.01),(.55,.02,.015))
        a={p["name"] for p in json.load(open(CP(k["a"])+"/parts.json",encoding="utf8"))["parts"]}
        for n,(o,p) in S["Bp"].items():
            if re.search(k["red"],n) or n not in a: tint(o,"FIX",AMB)
    elif kind=="code":
        L=np.load(ROOT+f"film/src/{cn}_curves.npz"); x=L["x"]/1000; g=lambda y,z:np.c_[x,np.broadcast_to(y,x.shape)/1000,np.broadcast_to(z,x.shape)/1000]; hw=L["HW"]; S["ln"]={"HW":[line(g(hw,L["ZS"]*0+4)),line(g(-hw,L["ZS"]*0+4))],"ZS":[line(g(hw-26,L["ZS"])),line(g(26-hw,L["ZS"]))],"ZP":[line(g(hw-135,L["ZP"])),line(g(135-hw,L["ZP"]))],"ZC":[line(g(0*hw,L["ZC"]))],"ZB":[line(g(hw-48,L["ZB"])),line(g(48-hw,L["ZB"]))]}; S["ring"]=[line(r/1000,.0028,(.85,.9,1.),2.6,True) for r in L["R"][::-1]]
        S["O"]=load_cp(1,lambda p:True,lambda p:True)[1]
    elif kind=="rethink":
        kp=lambda p:bool(re.search(k["keep"],p["name"])) or p["group"].startswith("wheel"); shell=lambda p:p["group"] in("body","door_L","door_R","hood","trunk","roof","glass") and "nner" not in p["name"] and max(np.subtract(p["max"],p["min"]))>350
        S["O"]=load_cp(k["cp"],lambda p:kp(p) or shell(p),shell)[1]; f=flow(None,K["eng_x"],AMB); S["flow"]=f; S["fr"]=[]
        for n,(o,p) in S["O"].items():
            if re.search(k["flow"],n): o.data.materials[0]=f
            if re.search(k["front"],n): o.data.materials[0]=f.copy(); S["fr"].append(o)
        S["redm"]=[o.data.materials[0] for o in S["fr"]]; S["rig"]=rig.Rig(sc,[(n,o) for n,(o,p) in S["O"].items()],D,rig.MO["rethink"])
G0={}; _t=0
for b in ST.B:
    if b[1]=="grow": G0[b[0]]=_t; _t+=b[2]
GT=_t
def pose2(b,t):
    if "rig" in S: S["rig"].at(t)
    _,kind,D,k=BEAT[b]; c=S["c"]
    if kind=="grow":
        T=(G0[b]+t)/GT; aim(c,orb(58-84*T,8.7,2.8-.5*T),(0,0,.50),50); n=max(1,len(S["new"])); lamps(2 if k["cp"]<15 else 3); big=[]
        for i,m in enumerate(S["new"]):
            o,p=S["O"][m]; u=1-(1-min(1,max(0,(t-.05-.45*i/n)/.55)))**3; o.hide_render=u<=0; o.location=(0,0,.55*(1-u))
        glow("NEW",1.5*max(0,1-max(0,t-.45)/1.0)**1.5)
    elif kind=="fail":
        h=D*.5; e,q,l=k["cam"]; e,q=np.array(e),np.array(q); a=math.radians(-7+14*t/D); d=e-q; e2=q+np.array([d[0]*math.cos(a)-d[1]*math.sin(a),d[0]*math.sin(a)+d[1]*math.cos(a),d[2]]); aim(c,e2,q,l); scan(-9,0,.5); on=t<h; lamps(2)
        for o,_ in S["A"].values(): o.hide_render=not on
        an=json.load(open(CP(k["a"])+"/parts.json",encoding="utf8")) if "an" not in S else S["an"]; S["an"]=an; have={p["name"] for p in an["parts"]}
        for n,(o,p) in S["Bp"].items():
            o.hide_render=on; u=1-(1-min(1,max(0,(t-h)/.6)))**3; new=n not in have; o.location=(0,0,(.30 if new else .12)*(1-u) if (new or re.search(k["red"],n)) else 0)
        glow("RED",.9*ez((t-.3)/.4)*(.72+.28*math.cos((t-.7)*5.))); glow("FIX",1.5*max(0,1-max(0,t-h-.5)/1.1)**1.5)
    elif kind=="code":
        st={"HW":(.6,1.9),"ZB":(2.1,1.0),"ZS":(3.1,.9),"ZP":(4.0,.8),"ZC":(4.8,.8)}; sh=ez((t-8.9)/1.3); off=1.5*(1-ez((t-8.2)/1.8)); a=52-22*t/D; e=orb(a,9.3-1.4*(1-off/1.5),2.9); rt=np.array([e[1],-e[0],0])/np.hypot(e[0],e[1]); q=np.array([0,0,.55]); aim(c,e-rt*off*-1,q-rt*off*-1,50)
        for n,(a0,d) in st.items():
            for o,m in S["ln"][n]: u=ez((t-a0)/d); o.data.bevel_factor_end=max(u,.0001); o.hide_render=u<=0; m.inputs[1].default_value=4.*(1-ez((t-9.4)/.9))+.0
        for i,(o,m) in enumerate(S["ring"]): u=ez((t-5.9-i*.085)/.5); o.data.bevel_factor_end=max(u,.0001); o.hide_render=u<=0 or t>10.4; m.inputs[1].default_value=2.6*(1-ez((t-9.4)/.9))
        X=-2.1+4.3*sh; scan(X,12 if 0<sh<1 else 0,0.,AMB); [setattr(o,"hide_render",sh<=0) for o,_ in S["O"].values()]; w=ez((t-8.6)/1.4); E(TOP=20+150*w,SIDE_L=15+90*w,SIDE_R=20+120*w,BACK=20+150*w,NOSE=50*w,CAB=0)
    elif kind=="rethink":
        scan(-9,0,.24); lamps(0); a=52-22*ez(t/D); aimz(c,orb(a,7.6,3.0),(0,0,.74),46); E(TOP=70,SIDE_L=60,SIDE_R=100,BACK=140,NOSE=35,CAB=0); r=ez((t-3.2)/.5); u=ez((t-5.2)/1.5)
        for m in [S["flow"]]+S["redm"]:
            N=m.node_tree.nodes; N["FLOW"].outputs[0].default_value=t*.62; N["ON"].outputs[0].default_value=1.
        for m in S["redm"]: x=[n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"][0]; x.inputs["Emission Color"].default_value=(*mix(AMB,(1,.03,.01),r),1); m.node_tree.nodes["ON"].outputs[0].default_value=1-.45*r
        for o in S["fr"]: e=S["rig"].top.get(o.name); g=e or o; g.location=Vector(e["w"] if e else (0,0,0))+Vector((.9*u,0,1.15*u)); o.hide_render=u>.985
def shot(path): sc.render.filepath=path; bpy.ops.render.render(write_still=True)
if A[1]=="still":
    cur=None
    for z in A[2:]:
        b,t=z.split(":")
        if b!=cur: setup2(b); cur=b
        pose2(b,float(t)); shot(f"{ROOT}film/test/{cn}_{b}_{t}.jpg"); print("SHOT",z,flush=True)
else:
    out=A[1]; os.makedirs(out,exist_ok=True)
    for b in A[2].split(","):
        N=int(round(BEAT[b][2]*30)); RG=[int(v) for v in os.environ.get("RG","0-99999").split("-")]; F=[f for f in range(N) if RG[0]<=f<=RG[1] and not(os.path.exists(f"{out}/{b}_{f:04d}.jpg") and os.path.getsize(f"{out}/{b}_{f:04d}.jpg")>5000)]
        if F: setup2(b)
        for f in F: pose2(b,f/30); shot(f"{out}/{b}_{f:04d}.jpg")
        print("ALLDONE",b,len(F),flush=True)
