"""scene.py CAR SEG OUT GPU a-b | CAR still SEG:t ...  場面ごとの描画。文字は入れない（titles.py で重ねる）"""
import sys,time,os,glob,re; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); A=sys.argv[sys.argv.index("--")+1:]
import bpy; bpy.ops.wm.read_factory_settings(use_empty=True); from studio import *; from cars import C as CARS,SEG,DIR
import datetime,rig
cn=A[0]; rig.use(cn); K=CARS[cn]; SZ=K.get("sz",1.); aimz=lambda c,e,q,l:aim(c,np.array(e,float)*SZ,np.array(q,float)*SZ,l)
DUR=dict(SEG); DUR["eng"]=5.6; cps=[d for d in sorted(glob.glob(ROOT+"cars/"+DIR[cn]+"/checkpoints/*")) if os.path.isfile(d+"/parts.json")]; FIN=cps[-1]
ez=lambda x:(lambda y:y*y*y*(y*(6*y-15)+10))(min(1.,max(0.,x))); mix=lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t; orb=lambda a,r,z:np.array([r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),z])
S={}
def flow(p,x0,acc):
    """エンジンから車輪へ流れる光。x0=エンジンの前後位置"""
    M=mat("metal","#8d9299").copy(); nt=M.node_tree; b=[n for n in nt.nodes if n.type=="BSDF_PRINCIPLED"][0]; L=nt.links; g=nt.nodes.new("ShaderNodeNewGeometry"); sx=nt.nodes.new("ShaderNodeSeparateXYZ"); L.new(g.outputs["Position"],sx.inputs[0])
    def m(op,a,b_=None,c=None):
        n=nt.nodes.new("ShaderNodeMath"); n.operation=op
        for i,v in enumerate((a,b_,c)):
            if v is None: continue
            if isinstance(v,(int,float)): n.inputs[i].default_value=v
            else: L.new(v,n.inputs[i])
        return n.outputs[0]
    v=nt.nodes.new("ShaderNodeValue"); v.name="FLOW"; dist=m("ABSOLUTE",m("SUBTRACT",sx.outputs[0],x0)); w=m("FRACT",m("SUBTRACT",m("MULTIPLY",dist,.62),v.outputs[0])); pulse=m("POWER",w,5.); on=nt.nodes.new("ShaderNodeValue"); on.name="ON"; b.inputs["Emission Color"].default_value=(*acc,1); L.new(m("MULTIPLY",m("ADD",m("MULTIPLY",pulse,4.2),.10),on.outputs[0]),b.inputs["Emission Strength"]); return M
def setup(seg):
    global S; bpy.ops.wm.read_factory_settings(use_empty=True); import studio; studio.sc=bpy.context.scene; studio.MATS.clear(); globals()["sc"]=studio.sc; S=dict(seg=seg)
    if seg=="evo": S["cache"]={}; S["L"]=light(); S["cps"]=[d for i,d in enumerate(cps) if i==len(cps)-1 or (lambda j:j["added"] or j["changed"] or j["removed"])(json.load(open(d+"/parts.json",encoding="utf8")))]
    else:
        PT=re.compile("(?i)^(engine_(block|head|cam|oil_pan|sump|bell|timing)|clutch|gearbox|transfer|transaxle|prop|diff|halfshaft)"+K.get("pt","")); keep=lambda p:p["group"] in("drive","suspension") or p["group"].startswith("wheel"); S["j"],S["O"]=car(FIN,True,(lambda p:not keep(p)) if seg in("drive","eng") else None); S["L"]=light() if seg=="asm" else dark(); P=S["j"]["parts"]; S["lo"]=np.array([p["min"] for p in P])/1000; S["hi"]=np.array([p["max"] for p in P])/1000; S["cen"]=(S["lo"]+S["hi"])/2
        if seg in("drive","eng"):
            S["hid"]=[i for i,p in enumerate(P) if not keep(p) and not (p["group"] in("body","door_L","door_R","hood","trunk","roof","glass") and "nner" not in p["name"] and max(S["hi"][i]-S["lo"][i])>.35)]
            f=flow(None,K["eng_x"],K["acc"]); S["flow"]=f
            for o,p in zip(S["O"],P):
                if p["group"]=="drive" and PT.match(p["name"]): o.data.materials[0]=f
    if seg!="evo" and os.environ.get("INST","1")=="1":   # 同じ形を床下遠くにもう1つ置くと、動かしても下準備(BVH)が作り直されない
        for o in S["O"]: q=bpy.data.objects.new("I_"+o.name,o.data); q.location=(0,0,-400); sc.collection.objects.link(q)
    for k in ("SIDE_L","SIDE_R","BACK","NOSE"):   # 横の灯りは車にだけ当て、床の隅を光らせない
        if seg in("evo","asm"): break
        o=S["L"][k]; C_=bpy.data.collections.new("X_"+k); C_.objects.link(bpy.data.objects["FLOOR"]); o.light_linking.receiver_collection=C_; C_.collection_objects[0].light_linking.link_state="EXCLUDE"
    if seg in("drive","eng"):
        for o,p in zip(S["O"],S["j"]["parts"]):
            if re.match("Engine_pulleys|Engine_pulley_",p["name"]): rig.mark(o,K["acc"],3,0,.028,5.,.012)
            elif re.fullmatch("Engine_(crank_pulley|waterpump)",p["name"]): rig.mark(o,K["acc"],3,0,.028,5.,.012,1)
            elif re.match("Propshaft_(front|rear)$",p["name"]): rig.mark(o,K["acc"],2,3.2,.05,4.,0.,0,-.0375 if p["name"][10]=="r" else .037)
            elif re.match("Prop_(shaft|front_|rear)",p["name"]) and seg=="eng": rig.mark(o,K["acc"],2,3.2,.05,4.)
            elif p["name"] in("Halfshaft_L","Halfshaft_R"): pass
    if seg in rig.MO: S["rig"]=rig.Rig(sc,[(p["name"],o) for o,p in zip(S["O"],S["j"]["parts"])],DUR[seg],rig.MO[seg],seg in("drive","end","eng"),seg=="end")
    S["L"]["CAB"].visible_glossy=False; S["L"]["CAB"].location=K.get("cab",S["L"]["CAB"].location); S["c"]=camera(); engine("C",int(os.environ.get("SPP","48"))); dev=os.environ.get("GPU","")
    for d in bpy.context.preferences.addons["cycles"].preferences.devices: d.use=dev in d.name and d.type==os.environ.get("DEVICE","OPTIX")
def bb(rx):
    k=[i for i,p in enumerate(S["j"]["parts"]) if re.search(rx,p["group"])]; return S["lo"][k].min(0),S["hi"][k].max(0)
def lamps(v):
    for m in bpy.data.materials:
        for n in m.node_tree.nodes if m.node_tree else ():
            if n.name.startswith("LAMP"): q=n.inputs["Base Color"].default_value; n.inputs["Emission Strength"].default_value=v*(.22 if max(q[:3])>3*min(q[:3])+.02 else 1.)
def scan(x,edge=9.,ghost=.32,col=None):
    if "SCAN" in bpy.data.node_groups:
        N=bpy.data.node_groups["SCAN"].nodes; N["SCAN_X"].outputs[0].default_value=x; N["EDGE"].inputs[1].default_value=edge; N["GHOSTK"].inputs[1].default_value=ghost
        if col: N["EDGE"].inputs[0].default_value=(*col,1)
def E(**k):
    for a,v in k.items(): S["L"][a].data.energy=v*(K.get("lit",{}).get(S.get("seg"),1.))
def pose(seg,t):
    if "rig" in S: S["rig"].at(t)
    c=S["c"]; D=DUR[seg]
    if seg=="reveal":
        q=ez((t-2.5)/1.6); u=ez((t-.2)/2.6); S["L"]["SIDE_L"].location.x=-5.5+6.5*u; a=34-13*ez(t/D*.9+.05); aimz(c,orb(a,7.4-.5*t/D,.95),(0,0,.80),50)
        E(TOP=190*q,SIDE_L=200*min(1,u*3)*(1-.4*q),SIDE_R=170*q,BACK=25+175*q,NOSE=55*q,CAB=3*q); f=(t-2.2)/.5; lamps(0 if f<0 else 14*min(1,f)*(1 if f>1 or int(f*9)%2 else .3))
    elif seg=="close":
        i=min(2,int(t/2.4)); u=(t-i*2.4)/2.4; k=K["close"][i][0]; lamps(12)
        if k.startswith("wheel"):
            lo,hi=bb(k.replace("wheel_","wheel_")+"L$"); m=(lo+hi)/2; f=k.endswith("F"); e=m+SZ**1.6*np.array([1.55 if f else -1.75,1.35,.12])+np.array([-.35 if f else .35,.12,.05])*u; aim(c,e,m+np.array([-.12 if f else .15,-.1,.10]),50)
        else: lo,hi=S["lo"].min(0),S["hi"].max(0); lz=[i for i,p in enumerate(S["j"]["parts"]) if p["mat"]=="light" and S["cen"][i][0]>hi[0]-.75]; m=S["cen"][lz].mean(0); m[1]=0; aim(c,m+np.array([2.3,1.35-.9*u,.20]),m+np.array([0,.12-.1*u,.05]),50); E(TOP=70,SIDE_L=45,SIDE_R=60,BACK=120,NOSE=6,CAB=1)
        c.data.dof.use_dof=True; c.data.dof.focus_distance=float(np.linalg.norm(np.array(c.location)-(m+(np.array([.0,.1,0]) if k.startswith("wheel") else 0)))); c.data.dof.aperture_fstop=2.2
        if k.startswith("wheel"): E(TOP=190,SIDE_L=120,SIDE_R=170,BACK=200,NOSE=55,CAB=3)
    elif seg=="drive":
        lo,hi=S["lo"][:,0].min(),S["hi"][:,0].max(); u=ez((t-.5)/2.3); X=hi+.05-(hi-lo+.1)*u; scan(X,14 if 0<u<1 else 0,.26,K["acc"])
        for i in S["hid"]: S["O"][i].hide_render=bool(S["lo"][i][0]>X)
        a=38+62*ez(t/D*.92); aimz(c,orb(a,6.9-.6*ez((t-3)/6),1.5+1.6*ez((t-2)/6)),(0,0,.52),46); N=S["flow"].node_tree.nodes; N["FLOW"].outputs[0].default_value=(t-2)*.62; N["ON"].outputs[0].default_value=ez((t-1.6)/1.4); E(TOP=190-120*u,SIDE_L=120-60*u,SIDE_R=170-70*u,BACK=200-60*u,NOSE=55-20*u,CAB=3*(1-u)); lamps(12*(1-u))
    elif seg=="eng":   # 動く機関に寄り、軸を伝って後輪まで滑る
        for o,p in zip(S["O"],S["j"]["parts"]):
            if not(p["group"]=="drive" or p["group"]=="suspension" or p["group"].startswith("wheel")) or re.match(K.get("enghide","^$"),p["name"]): o.hide_render=True
        scan(-9,0,.2); u=ez((t-.5)/(D-.8)); W,Q=K.get("engcam",([(1.98,.60,.72),(1.0,.78,.98),(-.05,.72,.86),(-.42,.52,.74)],[(1.14,-.02,.44),(.62,0,.40),(-.55,0,.32),(-1.26,.05,.32)])); bz=lambda q:sum(np.array(v)*k for v,k in zip(q,((1-u)**3,3*u*(1-u)**2,3*u*u*(1-u),u**3))); e,q=bz(W),bz(Q); aim(c,e,q,36); c.data.dof.use_dof=True; c.data.dof.focus_distance=float(np.linalg.norm(e-q)); c.data.dof.aperture_fstop=3.2; N=S["flow"].node_tree.nodes; N["FLOW"].outputs[0].default_value=t*.62; N["ON"].outputs[0].default_value=.55*ez((t-1.2)/1.2)*K.get("glow",1.); E(TOP=170,SIDE_L=150,SIDE_R=170,BACK=190,NOSE=330,CAB=0); lamps(0)
    elif seg=="evo":
        n=len(S["cps"]); i=min(n-1,int(t/((D-1.8)/n))); lamps(2)
        if S.get("i")!=i:
            for o in S.get("O",[]): me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
            S["j"],S["O"]=car(S["cps"][i],False); S["i"]=i
        w=.5-.5*math.cos(2*math.pi*min(1.,t/(D-1.8))*2); x=2.5-3.1*w*(1 if t<D-1.8 else 0); scan(x,0 if x>2.3 else 1.6,0.,K["acc"]); aim(c,orb(52-30*t/D,8.1,2.35),(0,0,.60),50)
    elif seg=="asm":
        P=S["j"]["parts"]; st=sorted({p["stage"] for p in P}); cen=S["cen"]; lamps(2)
        for i,(o,p) in enumerate(zip(S["O"],P)):
            g=p["group"]; m=cen[i]; v=np.array([m[0]*.95,m[1]*1.5,(m[2]-.25)*1.7+.35]); sg=np.sign(m[1]) if abs(m[1])>.06 else 0
            if g.startswith("wheel"): v+=np.array([0,sg*(.35+1.5*max(0,abs(m[1])-.72)),-.45])
            elif g.startswith("door"): v+=np.array([0,sg*.75,0])
            elif g in("roof","glass","livery"): v+=np.array([0,0,.75])
            elif g in("hood",): v+=np.array([.5,0,.55])
            elif g=="body": v+=np.array([m[0]*.35,sg*.45,.25])
            elif g=="drive": v+=np.array([0,0,-.15])
            elif g=="suspension": v+=np.array([0,sg*.15,-.35])
            v[2]=max(v[2],-S["lo"][i][2]+.02)
            if v[2]>1.35: v[2]=1.35+(v[2]-1.35)*.45
            d=1.3+4.9*st.index(p["stage"])/len(st)+.35*((i*37)%17)/17; u=ez((t-d)/2.2); br=1+.015*math.sin(t*1.3+i); o.location=v*(1-u)*br*(.6+.4*ez(t/1.1))
        aimz(c,orb(30+36*t/D,mix([14.6],[7.8],ez((t-2.5)/6.5))[0],mix([2.9],[1.7],ez((t-2)/7))[0]),(0,0,mix([1.62],[.60],ez((t-2.6)/6))[0]),50)
    elif seg=="cabin":
        Ey=np.array(S["j"]["eye"],float)/1000; sg=np.sign(Ey[1]) or 1; a=66*ez(t/1.7); P=S["j"]["parts"]; lamps(5); E(TOP=150,SIDE_L=110,SIDE_R=90,BACK=60,NOSE=30,CAB=15)
        for S_,s2 in(("door_L",-1),("door_R",1)):
            G=[i for i,p in enumerate(P) if p["group"]==S_]; K_=[i for i in G if "irror" not in P[i]["name"]]; x=S["hi"][K_,0].max(); y=S["hi"][K_,1].max() if s2<0 else S["lo"][K_,1].min(); M=Matrix.Translation((x,y,0))@Matrix.Rotation(math.radians(s2*a),4,"Z")@Matrix.Translation((-x,-y,0))
            for i in G: S["O"][i].matrix_world=M
        u=ez((t-1.2)/3.6); p0=np.array([-.9,sg*4.0,1.45])*SZ; p1=np.array([Ey[0]+.03,sg*K.get("door",1.15),Ey[2]+.09]); e=(1-u)**2*p0+2*u*(1-u)*p1+u*u*Ey; y=ez((t-4.9)/3.9); t1=np.array([Ey[0]+.9,Ey[1]*(1-1.1*y),Ey[2]-K.get("look",.22)-.05*y]); q=ez((t-1.7)/2.6); aim(c,e,mix((-.25*SZ+K.get("cx",0),0,.7*SZ),t1,q),mix([40],[21],u)[0])
    elif seg=="end":
        lamps(14); E(TOP=150,SIDE_L=110,SIDE_R=150,BACK=150,NOSE=30,CAB=2); aimz(c,orb(148+16*ez(t/D*.9+.05),7.9,1.05),(0,0,.60),50)
def shot(path): sc.render.filepath=path; bpy.ops.render.render(write_still=True)
if A[1]=="still":
    cur=None
    for z in A[2:]:
        s_,t_=z.split(":"); 
        if s_!=cur: setup(s_); cur=s_
        t0=time.time(); pose(s_,float(t_)); shot(f"{ROOT}film/test/{cn}_{s_}_{t_}.jpg"); print("SHOT",z,round(time.time()-t0,1),flush=True)
else:
    seg,out=A[1],A[2]; a,b=map(int,A[3].split("-")); os.makedirs(out,exist_ok=True); setup(seg); n0=0
    for f in range(a,b+1):
        p=f"{out}/{seg}_{f:04d}.jpg"
        if os.path.exists(p) and os.path.getsize(p)>5000: continue
        pose(seg,f/30); shot(p); n0+=1
    print("ALLDONE",seg,a,b,n0,flush=True)
