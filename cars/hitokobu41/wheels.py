"""車輪: 940×320 の砂用タイヤ（矢はず溝）、ビードロック付き6本スポーク、ハブ、ブレーキ円盤"""
from geom import *

def ring(profile):
    """(半径, y) の断面を Y 軸まわりに回す"""
    return cq.Solid.revolve(cq.Face.makeFromWires(poly([(r,y,0) for r,y in profile])),360,V(0,0,0),V(0,1,0))
def yr(s,deg): return s.rotate(V(0,0,0),V(0,1,0),deg)

def one_wheel():
    """原点中心・外側が+Y の車輪。(部品名, 色, 材質, 形)"""
    h=TIRE_W/2; R=TIRE_R
    tyre=ring([(232,-h+24),(280,-h+6),(350,-h-0),(425,-h+10),(R-12,-h+30),(R,-h+56),(R,h-56),(R-12,h-30),(425,h-10),(350,h),(280,h-6),(232,h-24)])
    cuts=[]
    for i in range(26):                      # 左右で半分ずれた矢はず溝と肩の切れ込み
        a=i*360/26
        for s,off in((1,0),(-1,360/52)):
            g=box(442,500,6,h+8,-14,14).rotate(V(470,6,0),V(471,6,0),20)
            if s<0: g=g.mirror("XZ")
            cuts.append(yr(g,a+off))
    cuts.append(ring([(455,-8),(500,-8),(500,8),(455,8)]))
    cuts+=[ring([(r,h-3),(r+7,h-3),(r+7,h+9),(r,h+9)]) for r in (300,392)]     # 側面の飾り溝
    tyre=tyre.cut(*cuts)
    rim=ring([(204,-h+24),(232,-h+24),(232,h-24),(204,h-24),(204,h-46),(214,h-56),(214,-h+44),(204,-h+34)])
    lock=ring([(206,h-24),(256,h-24),(256,h-10),(206,h-10)])
    for i in range(16):
        a=math.radians(i*22.5); lock=lock.fuse(cyl((235*math.cos(a),h-11,235*math.sin(a)),(235*math.cos(a),h-1,235*math.sin(a)),8))
    hub=cyl((0,h-104,0),(0,h-34,0),76)
    sp=None
    for i in range(6):
        one=xzprism([(50,-32),(212,-18),(212,18),(50,32)],h-66,h-40)
        one=one.cut(xzprism([(96,-7),(188,-4),(188,4),(96,7)],h-74,h-34))
        one=yr(one,i*60+30); sp=one if sp is None else sp.fuse(one)
    sp=sp.fuse(hub,ring([(198,h-66),(214,h-66),(214,h-40),(198,h-40)])).clean()
    cap=cyl((0,h-34,0),(0,h-6,0),38)
    for i in range(6):
        a=math.radians(i*60); cap=cap.fuse(cyl((54*math.cos(a),h-38,54*math.sin(a)),(54*math.cos(a),h-20,54*math.sin(a)),11))
    disc=ring([(80,-48),(170,-48),(170,-18),(80,-18)])
    for i in range(12):
        a=math.radians(i*30); disc=disc.cut(cyl((134*math.cos(a),-60,134*math.sin(a)),(134*math.cos(a),0,134*math.sin(a)),12))
    bell=cyl((0,-30,0),(0,h-104,0),80)
    tyre=tyre.cut(lock); rim=rim.cut(sp); sp=sp.cut(cap)      # はまり合う所の重なりを取る
    return [("Tyre",BLK,"rubber",tyre),("Rim_barrel",MGRY,"metal",rim),("Beadlock",SKY,"metal",lock),("Spokes",ALU,"metal",sp),("Center_cap",INK,"metal",cap),("Brake_disc","#6d6a66","metal",disc),("Hub_bell",DGRY,"metal",bell)]

_BASE=None
def base():
    global _BASE
    if _BASE is None: _BASE=one_wheel()
    return _BASE

def build():
    P=[]
    for n,x,s in(("FL",XF,1),("FR",XF,-1),("RL",XR,1),("RR",XR,-1)):
        for name,col,mat,shape in base():
            q=shape if s>0 else mir(shape)
            P.append(P_(f"Wheel_{n}_{name}","wheel_"+n,4,col,q.translate(V(x,s*TRACK_Y,TIRE_R)),mat))
    return P
