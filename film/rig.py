"""rig.py : 可動部。設計の軸（steer_check.json のキングピン、susp.py の腕の付け根、cabin.py のコラム）で動かす。位置はm、角度はrad
ang(t) が返す値: wf,wr=前後輪 / eng=エンジン / sd=前輪の切れ角 / pitch=車体の前後傾き / rock=エンジンの揺れ / nd=計器の針 / x=車の前進"""
import bpy,re,math,numpy as np; from mathutils import Matrix,Vector
SPLIT=("Radiator_fans","Engine_pulleys")
def pieces(name,V):
    """1部品の中の、別々に回る塊ごとの三角形の印"""
    c=V.mean(1)
    if name=="Radiator_fans": return [c[:,1]>0,c[:,1]<=0]
    v,inv=np.unique(np.round(V.reshape(-1,3),5),axis=0,return_inverse=True); T=inv.reshape(-1,3); lab=np.arange(len(v))
    for _ in range(400):
        m=lab[T].min(1); n=lab.copy()
        for k in range(3): np.minimum.at(n,T[:,k],m)
        n=n[n]
        if (n==lab).all(): break
        lab=n
    L=lab[T[:,0]]; G=[]                                  # 同じ軸の塊（輪と軸など）はまとめる
    for u in np.unique(L): k=L==u; q=V[k].reshape(-1,3); mid=(q.min(0)+q.max(0))/2; h=[g for g in G if np.hypot(*(g[0]-mid)[1:])<.012]; (h[0][1].__ior__(k) if h else G.append([mid,k.copy()]))
    return [g[1] for g in G]
FPS=30; OFF=10; CN="opus"; RW=.32; YW=.65; TA=.112   # 車輪半径、車輪側の腕の先のy、操舵腕の長さ
class Rig:
    def __init__(s,sc,items,dur,ang,body=False,car=False):
        """items=[(名前,物体)]。同じ部品の片割れは 名前#1 など"""
        s.sc=sc; s.E={}; s.top={}; sc.render.use_motion_blur=True; sc.render.motion_blur_shutter=.5; O=[(n,o) for n,o in items]; s.car=s.piv("CAR",(0,0,0),(0,0,1)) if car else None; s.body=s.piv("BODY",(0,0,RW),(0,1,0),s.car) if body else s.car
        if CN!="opus": import rig2; h=rig2.attach(s,O)
        else: h=s.kagari(O)
        s.drive(dur,ang,h)
    def kagari(s,O):
        W=dict(FL=(1.3,1),FR=(1.3,-1),RL=(-1.3,1),RR=(-1.3,-1)); wb=2.5 if not any(n=="Upright_front_L" and abs(np.array(o.bound_box)[:,0].mean()-1.333)<.02 for n,o in O) else 2.6; h=wb/2
        for w,(x,k) in W.items():
            x=math.copysign(h,x); f="front" if w[0]=="F" else "rear"; S=w[1]; st=s.piv("ST_"+w,(x,k*.648,.212),(0,-k*.014,.24),s.car) if w[0]=="F" else s.car; sp=s.piv("SP_"+w,(x,0,.32),(0,1,0),st)
            for n,o in O:
                b=n.split("#")[0]
                if re.fullmatch(f"(Tyre|Rim|Rim_lip|Center_nut|Wheel_hub)_{w}|Brake_(disc|hat)_{f}_{S}",b): s.put(o,sp)
                elif re.fullmatch(f"(Upright|Brake_caliper)_{f}_{S}",b): s.put(o,st)
            for a,y,z in (("Lower_arm",.330,.232),("Upper_arm",.44 if f=="front" else .505,.457 if f=="front" else .44),("Toe_link",.316,.246)):
                e=s.piv(f"ARM_{a}_{w}",(x,k*y,z),(1,0,0),s.body); [s.put(o,e) for n,o in O if n==f"{a}_{f}_{S}"]
        s.rack=s.piv("RACK",(0,0,0),(1,0,0),s.body); s.eng=s.piv("ENG",(.94,0,.33),(1,0,0),s.body)
        for n,o in O:
            b=n.split("#")[0]
            if o.parent: continue
            q=np.array(o.bound_box); c=(q.min(0)+q.max(0))/2
            if re.match("(Steering_rack|Tie_rod)",b): s.put(o,s.rack)
            elif b in SPLIT: s.put(o,s.piv("EN_"+n,c,(1,0,0),s.eng if b[0]=="E" else s.body))
            elif re.match("Prop_(joint|shaft)",b): s.put(o,s.piv("PR_"+n,(0,0,c[2]),(1,0,0),s.body))
            elif re.match("(Halfshaft|Drive_shaft)",b): s.put(o,s.piv(("DF_" if "front" in b else "DR_")+n,(c[0],0,c[2]),(0,1,0),s.body))
            elif re.match("Engine_(?!intake_snorkel)",b): s.put(o,s.eng)
            elif re.match("Steering_(rim|top_mark|spokes|hub|hub_ring|column|wheel_Switch)",b) and "shroud" not in b: s.put(o,s.piv("SW_"+n,(-.165,-.36,.724),(-math.cos(math.radians(20)),0,math.sin(math.radians(20))),s.body))
            elif re.fullmatch("Meter_(rpm|water|oil)_needle",b): y={"rpm":-.36,"water":-.248,"oil":-.472}[b.split("_")[1]]; s.put(o,s.piv("ND_"+b.split("_")[1],(c[0],y,.858),(1,0,0),s.body))
            elif s.body: s.put(o,s.body)
        return h
    def drive(s,dur,ang,h):
        N=int(round(dur*FPS)); R=[ang(i/FPS) for i in range(-1,N+2)]
        for n,e in s.E.items():
            k=n[:3]; g=lambda f:[f(r) for r in R]; v=None
            if n in("SP_FL","SP_FR"): v=g(lambda r:r.get("wf",0))
            elif k=="SP_": v=g(lambda r:r.get("wr",0))
            elif k=="ST_": v=g(lambda r:r.get("sd",0))
            elif k=="EN_": v=g(lambda r:r.get("eng",0))
            elif k=="PR_": v=g(lambda r:r.get("wr",0)*2.5)
            elif k=="DF_": v=g(lambda r:r.get("wf",0))
            elif k=="DR_": v=g(lambda r:r.get("wr",0))
            elif k=="SW_": v=g(lambda r:r.get("sd",0)*5)
            elif n=="ENG": v=g(lambda r:r.get("rock",0))
            elif n=="BODY": v=g(lambda r:r.get("pitch",0))
            elif k=="ND_": v=g(lambda r:r.get("nd",{}).get(n[3:],0))
            elif k=="ARM": F=n[-2]=="F"; kk=1 if n[-1]=="L" else -1; L=(YW-abs(e.location[1]))*kk; v=g(lambda r:(r.get("pitch",0)*(h if F else -h))/L)   # 車体が沈んだ分だけ腕が振れる
            if v and max(v)-min(v)>1e-7 or (v and abs(v[0])>1e-7): s.key(e,"rotation_axis_angle",0,v)
            if n=="RACK": y=g(lambda r:TA*math.sin(r.get("sd",0))); s.key(e,"location",1,y)
            if n=="CAR": s.key(e,"location",0,g(lambda r:r.get("x",0)))
    def piv(s,n,p,ax,parent=None):
        e=bpy.data.objects.new("PIV_"+n,None); s.sc.collection.objects.link(e); ax=Vector(ax).normalized(); e.rotation_mode="AXIS_ANGLE"; e.rotation_axis_angle=(0,*ax); e.location=[float(v) for v in p]; s.E[n]=e; e["w"]=[float(v) for v in p]
        if parent: e.parent=parent; e.matrix_parent_inverse=Matrix.Translation(-Vector(parent["w"]))
        return e
    def put(s,o,e):
        if e: o.parent=e; o.matrix_parent_inverse=Matrix.Translation(-Vector(e["w"])); s.top[o.name]=e
    def key(s,e,path,i,v):
        a=e.animation_data_create(); a.action=a.action or bpy.data.actions.new(e.name); c=a.action.fcurves.new(path,index=i); c.keyframe_points.add(len(v)); c.keyframe_points.foreach_set("co",np.c_[np.arange(len(v))-1+OFF,v].astype("f4").ravel()); [setattr(k,"interpolation","LINEAR") for k in c.keyframe_points]; c.update()
        if hasattr(a,"action_slot") and a.action_slot is None and a.action.slots: a.action_slot=a.action.slots[0]
    def at(s,t): s.sc.frame_set(int(round(t*FPS))+OFF)
def mark(o,col,n=3,twist=0.,width=.06,e=6.,rmin=0.,ax=0,dz=0.):
    """回転が見えるように、部品と一緒に回る光の筋を入れる（映像の演出。設計には無い）。twist=軸方向1mで何周ねじるか"""
    M=o.data.materials[0].copy(); nt=M.node_tree; L=nt.links; N=nt.nodes; q=np.array(o.bound_box); c=(q.min(0)+q.max(0))/2; out=[k for k in N if k.type=="OUTPUT_MATERIAL"][0]; src=out.inputs[0].links[0].from_socket; tc=N.new("ShaderNodeTexCoord"); sx=N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"],sx.inputs[0])
    def m(op,a,b=None):
        k=N.new("ShaderNodeMath"); k.operation=op
        for i,v in enumerate((a,b)):
            if v is None: continue
            if isinstance(v,(int,float)): k.inputs[i].default_value=v
            else: L.new(v,k.inputs[i])
        return k.outputs[0]
    y=m("SUBTRACT",sx.outputs[1-ax],float(c[1-ax])); z=m("SUBTRACT",m("SUBTRACT",sx.outputs[2],float(c[2])),m("MULTIPLY",m("SUBTRACT",sx.outputs[0],float(c[0])),dz)); a=m("DIVIDE",m("ARCTAN2",z,y),2*math.pi); f=m("FRACT",m("ADD",m("MULTIPLY",a,float(n)),m("MULTIPLY",sx.outputs[0],float(twist*n)))); on=m("LESS_THAN",f,width*n); r=m("SQRT",m("ADD",m("MULTIPLY",y,y),m("MULTIPLY",z,z))); on=m("MULTIPLY",on,m("GREATER_THAN",r,rmin))
    em=N.new("ShaderNodeEmission"); em.inputs[0].default_value=(*col,1); em.inputs[1].default_value=e; x=N.new("ShaderNodeMixShader"); L.new(on,x.inputs[0]); L.new(src,x.inputs[1]); L.new(em.outputs[0],x.inputs[2]); L.new(x.outputs[0],out.inputs[0]); o.data.materials[0]=M
def ez(x): y=min(1.,max(0.,x)); return y*y*y*(y*(6*y-15)+10)
def spun(t,a,up,w,b=1e9,dn=1.):
    """a秒から up秒かけて角速度wまで上がり、b秒から dn秒で止まるときの回転角"""
    f=lambda x,d:0 if x<=0 else x*x/(2*d) if x<d else x-d/2
    return w*(f(t-a,up)-f(t-b,dn))
rad=math.radians
def _rock(t,*T): return sum(rad(1.6)*math.exp(-(t-a)/.16)*math.sin((t-a)*26) for a in T if t>a)
def _x(t): u=max(0,t-4.0); return 2.6*u*u
MO=dict(
 reveal=lambda t:dict(sd=rad(17)*ez((t-2.7)/2.6)),
 close=lambda t:dict(sd=rad(24)*ez((t-.25)/.85)-rad(40)*ez((t-1.15)/1.1) if t<2.4 else 0,wr=spun(t,2.5,1.1,7.5)),
 rethink=lambda t:dict(wf=spun(t,.2,1.2,5.,4.7,.9),wr=spun(t,.2,1.2,5.),eng=spun(t,.0,.8,14.),rock=_rock(t,.3)),
 eng=lambda t:dict(eng=spun(t,-2.,.5,13.),wr=spun(t,.6,1.6,7.),rock=_rock(t,.5,1.5)),
 drive=lambda t:dict(wr=spun(t,2.2,2.2,7.5),eng=spun(t,.6,1.4,15.),rock=_rock(t,1.0,2.6,6.2),pitch=-rad(.85)*(ez((t-2.4)/.7)-.45*ez((t-3.6)/1.2)+.45*ez((t-6.1)/.5)),sd=rad(13)*ez((t-5.9)/1.2)),
 asm=lambda t:dict(sd=rad(20)*ez((t-8.95)/.75)-rad(20)*ez((t-10.0)/.8),wr=spun(t,9.2,1.,6.)),
 cabin=lambda t:dict(sd=rad(15)*ez((t-5.7)/.9)-rad(27)*ez((t-6.8)/1.1)+rad(12)*ez((t-8.1)/.8),nd={k:rad(z)+rad(m-z)*ez((t-4.3)/.6)-rad(m)*ez((t-5.05)/.8) for k,z,m in(("rpm",-165,100),("water",-140,125),("oil",-94,170))}),
 end=lambda t:dict(x=_x(t),wf=_x(t)/.32,wr=_x(t)/.32,pitch=-rad(.9)*ez((t-4.0)/.45)))
def build(T):
    """製作中（通しの時刻T）: エンジンが載ると滑車とファン、車輪が付くと4輪が回り、座席の点検の前に止まる"""
    if CN!="opus": import rig2; return rig2.build(T)
    return dict(eng=spun(T,24.3,.7,14.,30.9,1.1),rock=_rock(T,24.45,28.0),wf=spun(T,27.9,.9,6.,30.9,1.1),wr=spun(T,27.9,.9,6.,30.9,1.1))

def use(cn):
    """車を切り替える。MO（場面ごとの動き）と寸法が変わる"""
    global CN,RW,YW,TA
    CN=cn
    if cn!="opus": import rig2; RW,YW,TA=rig2.G[cn]; MO.clear(); MO.update(rig2.MO[cn])
