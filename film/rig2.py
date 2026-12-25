"""rig2.py : HITOKOBU（と、以後の車）の可動部。軸は suspension.py / cockpit.py の寸法と、部品の形の向きから取る"""
import math,re,numpy as np,rig; from rig import ez,spun,rad
G=dict(sonnet=(.47,.78,.118),glm=(.33,.61,-.06))   # 車輪半径、腕の先のy、操舵腕の長さ
def verts(o): v=np.empty(len(o.data.vertices)*3,"f4"); o.data.vertices.foreach_get("co",v); return v.reshape(-1,3)
def thin(o):
    """円盤や輪の、いちばん薄い向き＝回転軸"""
    v=verts(o); v=np.unique(np.round(v,4),axis=0); w,e=np.linalg.eigh(np.cov((v-v.mean(0)).T)); a=e[:,0]; return a*(1 if a[0]>0 else -1)
def box(o): v=verts(o); return (v.min(0)+v.max(0))/2
def long(o): v=verts(o); w,e=np.linalg.eigh(np.cov((v-v.mean(0)).T)); a=e[:,2]; return a*(1 if a[np.argmax(abs(a))]>0 else -1)
def glm(s,O):
    D=dict(O); h=1.25; rim=D.get("Steering_rim"); ax=-thin(rim) if rim else None; hc=box(rim) if rim else None
    for w in("FL","FR","RL","RR"):
        k=1 if w[1]=="L" else -1; t=D.get("Tyre_"+w)
        if t is None: continue
        c=box(t); h=abs(c[0]); st=s.piv("ST_"+w,(c[0],k*.61,.33),(0,0,1),s.car) if w[0]=="F" else s.car; sp=s.piv("SP_"+w,(c[0],0,c[2]),(0,1,0),st)
        for n,o in O:
            if re.fullmatch(f"(Tyre|Tyre_stripe|Rim_[a-z]+|Brake_disc)_{w}",n): s.put(o,sp)
            elif re.fullmatch(f"(Upright|Brake_caliper|Caliper_bracket)_{w}",n): s.put(o,st)
        for a,y,z,rx in(("Lower",.43,.27,"Lower_arm|Damper|Spring|Spring_seats"),("Upper",.478,.74,"Upper_arm"),("Toe",.43,.30,"Toe_link")):
            e=s.piv(f"ARM_{a}_{w}",(c[0],k*y,z),(1,0,0),s.body); [s.put(o,e) for n,o in O if re.fullmatch(f"({rx})_{w}",n)]
    s.rack=s.piv("RACK",(0,0,0),(1,0,0),s.body); s.eng=s.piv("ENG",(1.42,0,.435),(0,1,0),s.body); ND=dict(tach=(.448,.852),speed=(.292,.852),oiltemp=(.196,.8),boost=(.196,.872))
    for n,o in O:
        if o.parent: continue
        c=box(o)
        if re.fullmatch("Tie_rod_F.",n): s.put(o,s.rack)
        elif re.fullmatch("Fan_[LR]",n): s.put(o,s.piv("EN_"+n,c,(1,0,0),s.body))
        elif re.fullmatch("Engine_(crank_pulley|waterpump)",n): s.put(o,s.piv("EN_"+n,c,(0,1,0),s.eng))
        elif re.fullmatch("Propshaft(_front|_rear)?",n): s.put(o,s.piv("PR_"+n,c,long(o),s.body))
        elif n.startswith("Driveshaft_"): s.put(o,s.piv(("DF_" if n[11]=="F" else "DR_")+n,c,long(o),s.body))
        elif re.match("Engine_(?!mount)",n): s.put(o,s.eng)
        elif re.match("Steering_(rim|hub|spoke|marker)",n): s.put(o,s.piv("SW_"+n,hc,ax,s.body))
        elif re.fullmatch("Meter_[a-z]+_needle",n): k=n.split("_")[1]; q=math.radians(19); s.put(o,s.piv("ND_"+k,(c[0],*ND[k]),(math.cos(q),0,-math.sin(q)),s.body))
        elif s.body: s.put(o,s.body)
    return h
def attach(s,O):
    if rig.CN=="glm": return glm(s,O)
    D=dict(O); h=1.55
    for w in("FL","FR","RL","RR"):
        k=1 if w[1]=="L" else -1; t=D.get(f"Wheel_{w}_Tyre") or D.get(f"Wheel_{w}_Tire") or D.get("Wheel_block_"+w)
        if t is None: continue
        c=box(t); h=abs(c[0]); r=c[2]; st=s.piv("ST_"+w,(c[0],k*.780,.345),(0,k*.008,.211),s.car) if w[0]=="F" else s.car; sp=s.piv("SP_"+w,(c[0],0,r),(0,1,0),st)
        for n,o in O:
            if n.startswith(f"Wheel_{w}_"): s.put(o,sp)
            elif re.match(f"Susp_{w}_(upright|caliper|pad)",n): s.put(o,st)
        for a,y,z,rx in(("Lower",.330,.370,"lower_arm|damper._(rod|spring)"),("Upper",.385,.505,"upper_arm"),("Toe",.398,.565,"toe_link")):
            e=s.piv(f"ARM_{a}_{w}",(c[0],k*y,z),(1,0,0),s.body); [s.put(o,e) for n,o in O if re.fullmatch(f"Susp_{w}_({rx})",n)]
    s.rack=s.piv("RACK",(0,0,0),(1,0,0),s.body); s.eng=s.piv("ENG",(-1.125,.1,.45),(1,0,0),s.body); rim=D.get("Steering_rim"); ax=-thin(rim) if rim else None; hc=box(rim) if rim else None
    for n,o in O:
        if o.parent: continue
        c=box(o)
        if re.fullmatch("Susp_F._tie_rod",n): s.put(o,s.rack)
        elif re.search("_fan_[LR]$",n): s.put(o,s.piv("EN_"+n,c,thin(o),s.body))
        elif re.match("Engine_pulley_",n): s.put(o,s.piv("EN_"+n,c,(1,0,0),s.eng))
        elif re.match("Prop_(joint|front|rear)",n): s.put(o,s.piv("PR_"+n,(c[0],c[1],c[2]),(1,0,0),s.body))
        elif n.startswith("Halfshaft_"): s.put(o,s.piv(("DF_" if n[10]=="F" else "DR_")+n,(c[0],0,.47),(0,1,0),s.body))
        elif re.match("Engine_(?!duct|exhaust_pipe|muffler|tailpipe|air_filter)",n): s.put(o,s.eng)
        elif re.match("Steering_(rim|hub|horn|spoke|center|paddle)",n): s.put(o,s.piv("SW_"+n,hc,ax,s.body))
        elif re.fullmatch("Meter_(rev|temp)_needle",n): k=n.split("_")[1]; s.put(o,s.piv("ND_"+k,(c[0],.355 if k=="rev" else .485,1.070),(1,0,0),s.body))
        elif s.body: s.put(o,s.body)
    return h
def _x(t): u=max(0,t-4.0); return 2.8*u*u
rk=rig._rock; both=lambda v,**k:dict(wf=v,wr=v,**k)
MO=dict(sonnet=dict(
 reveal=lambda t:dict(sd=rad(20)*ez((t-2.7)/2.6)),
 close=lambda t:dict(sd=rad(26)*ez((t-.25)/.85)-rad(44)*ez((t-1.15)/1.1) if t<2.4 else 0,wr=spun(t,2.5,1.1,6.)),
 rethink=lambda t:both(spun(t,.2,1.2,4.)),
 eng=lambda t:both(spun(t,.6,1.6,6.),eng=spun(t,-2.,.5,13.),rock=rk(t,.5,1.5)),
 drive=lambda t:both(spun(t,2.2,2.2,6.),eng=spun(t,.6,1.4,15.),rock=rk(t,1.,2.6,6.2),pitch=-rad(1.0)*(ez((t-2.4)/.7)-.45*ez((t-3.6)/1.2)+.45*ez((t-6.1)/.5)),sd=rad(15)*ez((t-5.9)/1.2)),
 asm=lambda t:both(spun(t,9.2,1.,5.),sd=rad(22)*ez((t-8.95)/.75)-rad(22)*ez((t-10.)/.8)),
 cabin=lambda t:dict(sd=rad(15)*ez((t-5.7)/.9)-rad(27)*ez((t-6.8)/1.1)+rad(12)*ez((t-8.1)/.8),nd={k:rad(z)+rad(m-z)*ez((t-4.3)/.6)-rad(m)*ez((t-5.05)/.8) for k,z,m in(("rev",-165,80),("temp",-95,150))}),
 end=lambda t:both(_x(t)/.47,x=_x(t),pitch=-rad(1.0)*ez((t-4.)/.45))))
MO["glm"]=dict(MO["sonnet"]); MO["glm"].update(
 cabin=lambda t:dict(sd=rad(15)*ez((t-5.7)/.9)-rad(27)*ez((t-6.8)/1.1)+rad(12)*ez((t-8.1)/.8),nd={k:rad(z)+rad(m-z)*ez((t-4.3)/.6)-rad(m-e)*ez((t-5.05)/.8) for k,z,m,e in(("tach",-120,105,-85),("speed",-120,100,-120),("oiltemp",-120,80,-20),("boost",-120,90,-95))}),
 end=lambda t:both(_x(t)/.33,x=_x(t),pitch=-rad(.9)*ez((t-4.)/.45)))
def build(T):
    """製作中: 足が付いた後、点検の前まで4輪とファンが回る。止まる位置はちょうど整数回転"""
    a,b,u,d=BT; w=2*math.pi*2/((b-a)-u/2+d/2); v=spun(T,a,u,w,b,d); return both(v,eng=v*2)
BT=(0,1,.5,.5)
