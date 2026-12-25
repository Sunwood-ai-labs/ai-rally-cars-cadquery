"""KAGARI 86 共通の道具: 車体の断面関数と、管・帯などの作り方"""
import cadquery as cq, math, functools, numpy as np
from scipy.interpolate import PchipInterpolator as PC
V=cq.Vector; W=cq.Workplane
# ---- 主要寸法 (mm) ----
WB=2600; XF=WB/2; XR=-WB/2          # ホイールベース
TR=320; TW=205; TWR=225; YT=748     # タイヤ半径・前後の幅・中心のY。後輪だけで押すので後ろを太くする
ARCH=382; AZ=TR+35                  # ホイールアーチの半径と中心の高さ（縮み90mmが収まる）
from targets import MOTION
STEER,BUMP,DROOP=MOTION["steer_deg_front"],MOTION["bump_mm"],MOTION["droop_mm"]
CZ=310                              # クランク軸・推進軸の高さ
NOSE=1930; TAIL=-1890; XT=-1990     # 車体の前端・後端（峰の高さ）・切り落とす前の後端
RED="#7d0a1b"; BLK="#17161a"; GOLD="#d9bd84"; GREY="#4a474b"; IRON="#77757a"
# ---- 車体の断面 (xごとの値) ----
def _c(*p): 
    p=sorted(p); f=PC([a for a,_ in p],[b for _,b in p]); return lambda x:float(f(x))
def _cs(*p,s=42):
    """前後にならして波打ちを消した値の曲線"""
    from scipy.interpolate import CubicSpline
    f=_c(*p); lo,hi=min(a for a,_ in p),max(a for a,_ in p); g=np.arange(lo-200,hi+201,5.); e0,e1=(f(lo+20)-f(lo))/20,(f(hi)-f(hi-20))/20
    y=np.array([f(x) if lo<=x<=hi else (f(lo)+e0*(x-lo) if x<lo else f(hi)+e1*(x-hi)) for x in g]); k=np.exp(-.5*(np.arange(-160,161,5)/s)**2); k/=k.sum(); q=np.convolve(np.pad(y,32,mode="edge"),k,"valid"); c=CubicSpline(g,q); return lambda x:float(c(x))
HW =_cs((XT,752),(-1890,792),(-1650,858),(XR,897),(-1000,880),(-760,846),(-200,828),(400,836),(850,862),(XF,882),(1600,844),(1800,770),(1890,690),(NOSE,610))   # 半幅
ZB =_cs((XT,430),(-1650,300),(-900,192),(0,178),(850,184),(1600,218),(1850,262),(NOSE,296))                      # 下端
ZS =_cs((XT,850),(-1890,856),(-1650,866),(XR,872),(-700,838),(0,818),(450,802),(900,768),(XF,752),(1600,684),(1800,622),(1890,580),(NOSE,545)) # 肩の線
ZP =_cs((XT,896),(-1890,906),(-1650,922),(XR,934),(-900,900),(-700,876),(0,860),(450,860),(900,864),(XF,848),(1550,772),(1800,664),(1890,612),(NOSE,568)) # フェンダーの峰
ZC =_cs((XT,898),(-1890,908),(-1650,918),(XR,925),(-700,890),(0,880),(450,862),(900,796),(XF,738),(1600,682),(1800,634),(1890,600),(NOSE,566)) # 中央
def half(x):
    """右回りの上半分: 側面の点列と上面の点列 (y>0側)"""
    w,zb,zs,zp,zc=HW(x),ZB(x),ZS(x),ZP(x),ZC(x); h=zs-zb
    side=[(w-48,zb),(w-16,zb+.16*h),(w-3,zb+.40*h),(w,zb+.62*h),(w-9,zb+.84*h),(w-26,zs)]
    top=[(w-26,zs),(w-62,zs+.62*(zp-zs)),(w-135,zp),(w-245,zp-.30*max(zp-zc,0)),(w*.5,zc+.36*(zp-zc)),(w*.22,zc+.03*(zp-zc)),(0,zc)]
    return side,top
def _off(pts,d,closed_y0=False):
    p=np.array(pts,float); t=np.gradient(p,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; n=np.stack([-t[:,1],t[:,0]],1); q=p+n*d   # nは内向き
    if closed_y0: q[-1,0]=0
    return q
def section(x,d=0.):
    s,t=half(x); s2=_off(s,d); t2=_off(t,d,True)
    # 肩の角は二つの面のオフセットの平均で合わせる
    m=(s2[-1]+t2[0])/2; e=(s2[-1]-np.array(s[-1])+t2[0]-np.array(t[0]))/2; k=d*d/max(e@e,1e-9) if d else 0; m=np.array(s[-1])+e*k if d else m; s2[-1]=m; t2[0]=m
    s2[0]=s2[0]+np.array([0,d if d>0 else d])
    v=lambda q:[V(x,float(a),float(b)) for a,b in q]; L=v(s2); T=v(t2); mir=lambda q:[V(p.x,-p.y,p.z) for p in q]
    top=T+mir(T)[::-1][1:]
    E=[cq.Edge.makeLine(mir(L)[0],L[0]),cq.Edge.makeSpline(L),cq.Edge.makeSpline(top),cq.Edge.makeSpline(mir(L)[::-1])]
    return cq.Wire.assembleEdges(E)
XS=[XT,-1890,-1780,-1650,-1450,XR,-1120,-960,-800,-500,-200,100,400,650,850,1050,XF,1450,1600,1710,1800,1860,1900,NOSE]
def tailsolid(d=0.,z0=0,z1=1300):
    """尾の面より前の塊。面は上端がいちばん後ろで、下へ行くほど前へ逃げ、左右へ丸く回り込む。d>0で前へ引っ込める"""
    f=lambda y,z:TAIL+d+72*(y/800)**2+.17*(890-z)
    w=cq.Wire.assembleEdges([cq.Edge.makeThreePointArc(V(f(-1000,z0),-1000,z0),V(f(0,z0),0,z0),V(f(1000,z0),1000,z0)),cq.Edge.makeLine(V(f(1000,z0),1000,z0),V(2400,1000,z0)),cq.Edge.makeLine(V(2400,1000,z0),V(2400,-1000,z0)),cq.Edge.makeLine(V(2400,-1000,z0),V(f(-1000,z0),-1000,z0))])
    return cq.Solid.extrudeLinear(w,[],V(-.17*(z1-z0),0,z1-z0))
def tailx(y,z,d=0.): return TAIL+d+72*(y/800)**2+.17*(890-z)
@functools.lru_cache(None)
def lower(d=0.,x0=None,x1=None):
    """車体下半分のロフト。d>0で内側へ痩せる。尾は tailsolid で切り落とす"""
    xs=list(XS)
    if x1 is not None: xs=[x for x in xs if x<x1-20]+[x1]
    s=cq.Solid.makeLoft([section(x,d) for x in xs],False).intersect(tailsolid(d)); return s.Solids()[0]
# ---- キャビン (zごとの水平断面) ----
Zc=lambda z: z if z<860 else 860+(z-860)*.913      # 屋根を約40mm下げる。目線より上だけを縮める
_un=lambda z: z if z<860 else 860+(z-860)/.913
GZ0,GZ1=800,Zc(1400)
_GF=_c((800,505),(860,450),(1000,322),(1150,182),(1290,36),(1400,-80))      # 前ガラス中央の x
_GR=_c((800,-1858),(860,-1838),(1000,-1752),(1150,-1636),(1290,-1500),(1400,-1380)) # 後ろガラス中央の x
_GW=_c((800,770),(860,756),(1000,716),(1150,664),(1290,604),(1400,548))     # 半幅
GF,GR,GW=(lambda z:_GF(_un(z))),(lambda z:_GR(_un(z))),(lambda z:_GW(_un(z)))
def plan(z,d=0.):
    f,r,w=GF(z)-d*1.35,GR(z)+d*1.1,GW(z)-d*1.05; a=[(f-105,w-34),((f-105)*.55+r*.45,w+4),(r+70,w-112)]
    E=[cq.Edge.makeThreePointArc(V(f-105,-(w-34),z),V(f,0,z),V(f-105,w-34,z)),cq.Edge.makeThreePointArc(*[V(x,y,z) for x,y in a]),
       cq.Edge.makeThreePointArc(V(r+70,w-112,z),V(r,0,z),V(r+70,-(w-112),z)),cq.Edge.makeThreePointArc(*[V(x,-y,z) for x,y in a[::-1]])]
    return cq.Wire.assembleEdges(E)
ROOF=[(700,1180),(200,1262),(-100,1300),(-500,1322),(-900,1312),(-1300,1276),(-1700,1212),(-2000,1150)]
ROOF=[(x,Zc(z)) for x,z in ROOF]
_rz=_c(*ROOF)
roofz=lambda x,y=0:_rz(x)-95*(y/900)**2
def cabin(d=0.,z0=GZ0,fil=48):
    g=cq.Solid.makeLoft([plan(z,d) for z in np.linspace(z0,GZ1,7)],False)
    dome=[]
    for x,z in ROOF[::-1]:
        z-=d; dome.append(cq.Wire.assembleEdges([cq.Edge.makeThreePointArc(V(x,-900,z-95),V(x,0,z),V(x,900,z-95)),cq.Edge.makeLine(V(x,900,z-95),V(x,900,500)),cq.Edge.makeLine(V(x,900,500),V(x,-900,500)),cq.Edge.makeLine(V(x,-900,500),V(x,-900,z-95))]))
    s=g.intersect(cq.Solid.makeLoft(dome,False)); s=s.Solids()[0] if s.Solids() else s
    if fil:
        top=[e for e in s.Edges() if e.BoundingBox().zmin>1092]
        s=s.fillet(max(8,fil-d*.6),top)
    return s
# ---- 部品作りの道具 ----
def poly(pts,plane="XZ"): return W(plane).polyline(pts).close()
def prism_y(pts,y0,y1,fil=0):
    """XZの輪郭を y0..y1 に押し出す"""
    y0,y1=min(y0,y1),max(y0,y1); s=W("XZ",origin=(0,y1,0)).polyline(pts).close().extrude(y1-y0)
    return (s.edges("|Y").fillet(fil) if fil else s).val()
def box(x0,x1,y0,y1,z0,z1,fil=0,sel=None):
    s=W().box(abs(x1-x0),abs(y1-y0),abs(z1-z0)).translate(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2)); 
    if fil: s=s.edges(sel).fillet(fil)
    return s.val()
def cyl(a,b,r):
    a,b=V(*a),V(*b); d=b-a; return cq.Solid.makeCylinder(r,d.Length,a,d)
def cone(a,b,r1,r2):
    a,b=V(*a),V(*b); d=b-a; return cq.Solid.makeCone(r1,r2,d.Length,a,d)
def tube(pts,r,bend=60,ri=0):
    """折れ線を曲げ半径bendの管にする"""
    p=[V(*q) for q in pts]; E=[]; cur=p[0]
    for i in range(1,len(p)-1):
        a=(p[i-1]-p[i]).normalized(); b=(p[i+1]-p[i]).normalized(); ang=math.acos(max(-1,min(1,a.dot(b))))
        if ang>math.pi-.02: continue
        t=min(bend/math.tan(ang/2),.48*(p[i-1]-p[i]).Length,.48*(p[i+1]-p[i]).Length); R=t*math.tan(ang/2); m=(a+b).normalized(); A=p[i]+a*t; B=p[i]+b*t; M=p[i]+m*(R/math.sin(ang/2)-R)
        if (A-cur).Length>.01: E.append(cq.Edge.makeLine(cur,A))
        E.append(cq.Edge.makeThreePointArc(A,M,B)); cur=B
    E.append(cq.Edge.makeLine(cur,p[-1])); w=cq.Wire.assembleEdges(E); d=(p[1]-p[0]).normalized()
    c=cq.Wire.makeCircle(r,p[0],d); inn=[cq.Wire.makeCircle(ri,p[0],d)] if ri else []
    return cq.Solid.sweep(c,inn,w,True,False)
def ribbon(pts,wdir,w,t=4):
    """帯。wdir=幅の向き（1本または点ごと）"""
    p=[V(*q) for q in pts]; ws=[]
    for i,q in enumerate(p):
        tan=(p[min(i+1,len(p)-1)]-p[max(i-1,0)]).normalized(); d=V(*(wdir[i] if isinstance(wdir[0],(tuple,list)) else wdir)); d=(d-tan*d.dot(tan)).normalized(); n=tan.cross(d).normalized()
        ws.append(cq.Wire.makePolygon([q+d*(w/2)+n*(t/2),q-d*(w/2)+n*(t/2),q-d*(w/2)-n*(t/2),q+d*(w/2)-n*(t/2)],close=True))
    s=cq.Solid.makeLoft(ws,True); return s if s.Volume()>0 else cq.Solid(s.wrapped.Reversed())
def rev(pts,c,axis=(0,1,0)):
    """(軸方向a, 半径r)の輪郭を中心cのY軸まわりに回す"""
    s=W("XY").polyline([(r,a) for a,r in pts]).close().revolve(360,(0,0,0),(0,1,0)).val()
    ax=V(*axis).normalized(); z=V(0,1,0); k=z.cross(ax)
    if k.Length>1e-6: s=s.rotate(V(0,0,0),k,math.degrees(math.acos(max(-1,min(1,z.dot(ax))))))
    elif z.dot(ax)<0: s=s.rotate(V(0,0,0),V(1,0,0),180)
    return s.translate(V(*c))
def fuse(*s):
    s=[q for q in s]; r=s[0].fuse(*s[1:]) if len(s)>1 else s[0]; return r
def comp(*s): return cq.Compound.makeCompound(list(s))
def mir(s): return s.mirror("XZ")
def rot(s,c,ax,deg): c=V(*c); return s.rotate(c,c+V(*ax),deg)

def wheel_well(x,y0):
    """外板と床を切る形。円筒と、伸びきったときの下の箱"""
    return [cyl((x,y0,AZ),(x,1100,AZ),ARCH),box(x-352,x+352,y0,1100,60,AZ)]
