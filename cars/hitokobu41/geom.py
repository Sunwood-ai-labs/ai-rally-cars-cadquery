"""寸法と共通の形状ヘルパー（mm。+X=前 +Y=左 +Z=上）。数字の根拠は ENGINEERING.md"""
import math
import cadquery as cq
import rallykit as K
from engineering import L,MOTION
V=cq.Vector
# ---- 主要寸法 ----
XF,XR=L/2,-L/2                  # 前後の車軸 X=±1550
TIRE_R=470; TIRE_W=320          # 940×320
TRACK_Y=870
STEER=MOTION["steer_deg_front"]; BUMP=MOTION["bump_mm"]; DROOP=MOTION["droop_mm"]
EYE=(120,420,1430)              # 運転者（左席）の目
SEAT_Y=420
FLOOR_Z=420                     # 床下面
BULK_X=-350                     # 客室の後ろの隔壁（X=-350〜-332）
CAB_X=1040                      # 客室の前面
PROP_Y=-110                     # 推進軸の線
ENG_Y=100                       # 機関の中心
# ---- 配色 ----
YEL="#dfca1c"; INK="#2a2d33"; SKY="#69b4de"
DGRY="#41464f"; MGRY="#8b9098"; BLK="#17181b"; ALU="#c3c7cc"; RED="#c8342b"
COP="#8a5a3a"; CREAM="#f4efdc"

TUNNEL=[(-334,424),(-334,678),(-225,678),(-150,578),(1040,562),(1040,424)]      # 中央トンネルの外形（x,z）、|y|<=202
def P_(name,group,stage,color,shape,mat="paint"): return K.part(name,group,stage,color,shape,mat)

def box(x0,x1,y0,y1,z0,z1):
    return cq.Solid.makeBox(x1-x0,y1-y0,z1-z0,V(x0,y0,z0))
def rbox(x0,x1,y0,y1,z0,z1,r):
    w=cq.Workplane().add(box(x0,x1,y0,y1,z0,z1))
    return w.edges().fillet(min(r,.45*min(x1-x0,y1-y0,z1-z0))).val()
def cyl(p0,p1,r):
    p0=V(*p0); d=V(*p1)-p0
    return cq.Solid.makeCylinder(r,d.Length,p0,d.normalized())
def cone(p0,p1,r0,r1):
    p0=V(*p0); d=V(*p1)-p0
    return cq.Solid.makeCone(r0,r1,d.Length,p0,d.normalized())
def ball(p,r): return cq.Solid.makeSphere(r,V(*p),angleDegrees1=-90,angleDegrees2=90,angleDegrees3=360)
def fuse(*s):
    o=s[0]
    if len(s)>1: o=o.fuse(*s[1:]).clean()
    return o
def tube(pts,r):
    """折れ線パイプ。節は球でつなぐ"""
    return fuse(*[cyl(a,b,r) for a,b in zip(pts,pts[1:])],*[ball(p,r) for p in pts[1:-1]])
def sweep_tube(pts,r):
    """折れ線パイプを1回の掃引で作る（節は丸める）。球でつなぐと結合が部材を落とす所に使う"""
    w=cq.Wire.makePolygon([V(*p) for p in pts])
    c=cq.Wire.makeCircle(r,V(*pts[0]),(V(*pts[1])-V(*pts[0])).normalized())
    return cq.Solid.sweep(cq.Face.makeFromWires(c),w,isFrenet=False,transitionMode="round")
def bent(pts,r):
    """なめらかに曲がるパイプ（点を通るスプライン）"""
    path=cq.Edge.makeSpline([V(*p) for p in pts])
    c=cq.Wire.makeCircle(r,path.startPoint(),path.tangentAt(0))
    return cq.Solid.sweep(cq.Face.makeFromWires(c),path,isFrenet=False)
def poly(pts): return cq.Wire.makePolygon([V(*p) for p in pts],close=True)
def xzprism(pts,y0,y1):
    """側面形 (x,z) を Y 方向に押し出す"""
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(poly([(x,y0,z) for x,z in pts])),V(0,y1-y0,0))
def yzprism(pts,x0,x1):
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(poly([(x0,y,z) for y,z in pts])),V(x1-x0,0,0))
def xyprism(pts,z0,z1):
    return cq.Solid.extrudeLinear(cq.Face.makeFromWires(poly([(x,y,z0) for x,y in pts])),V(0,0,z1-z0))
def mir(s): return s.mirror("XZ")
def rot(s,axis_pt,axis,deg):
    a=V(*axis_pt); return s.rotate(a,a+V(*axis),deg)
def keep(s,name,minv=500):
    """切り抜き後の小さな削りかすを捨てる"""
    v=[x for x in s.Solids() if x.Volume()>minv]
    assert v,name+": 空になった"
    return v[0] if len(v)==1 else cq.Compound.makeCompound(v)

def envelope(x,side,margin=14,steer=True):
    """検査と同じ格子（切れ角と上下）でのタイヤの通り道。外板はここを空ける"""
    c=V(x,side*TRACK_Y,TIRE_R); R=TIRE_R-3+margin; hw=TIRE_W/2-3+margin
    st=STEER if steer else 0
    out=[]
    for a in sorted({-st,-st/2,0,st/2,st}):
        t=math.radians(a); ax=V(-math.sin(t),math.cos(t),0)
        zs=[BUMP*.6 if (st and abs(a)==st) else BUMP,0,-DROOP]
        for z in zs: out.append(cq.Solid.makeCylinder(R,2*hw,c+V(0,0,z)-ax*hw,ax))
    return out
def envelopes():
    out=[]
    for x in (XF,XR):
        for s in (1,-1): out+=envelope(x,s,steer=x>0)
    return out
_ENV=None
def clear(shape,name="?"):
    """タイヤの通り道を削る（重なる時だけ演算する）"""
    global _ENV
    if _ENV is None: _ENV=[(e,e.BoundingBox()) for e in envelopes()]
    bb=shape.BoundingBox()
    hit=[e for e,b in _ENV if not(b.xmax<bb.xmin or bb.xmax<b.xmin or b.ymax<bb.ymin or bb.ymax<b.ymin or b.zmax<bb.zmin or bb.zmax<b.zmin)]
    if not hit: return shape
    return keep(shape.cut(*hit),name)
