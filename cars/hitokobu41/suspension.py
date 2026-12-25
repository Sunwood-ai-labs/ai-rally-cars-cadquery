"""足回り: 4隅とも同じ部品（後ろは鏡写し）。上下2本腕、ハブ支え、1輪2本のコイルダンパー"""
from geom import *

CORNERS=(("FL",XF,1),("FR",XF,-1),("RL",XR,1),("RR",XR,-1))
def spring(p0,p1,r,wire):
    p0=V(*p0); d=V(*p1)-p0; Ln=d.Length
    helix=cq.Wire.makeHelix(Ln/7,Ln,r,center=p0,dir=d.normalized())
    c=cq.Wire.makeCircle(wire,helix.startPoint(),helix.tangentAt(0))
    return cq.Solid.sweep(cq.Face.makeFromWires(c),helix,isFrenet=True)

def build():
    P=[]
    for n,X,s in CORNERS:
        pt=lambda dx,y,z: (X+dx,s*y,z)
        def add(name,col,shape,mat="metal",stage=3): P.append(P_(f"Susp_{n}_{name}","suspension",stage,col,shape,mat))
        add("lower_arm",SKY,fuse(sweep_tube([pt(210,330,370),pt(0,780,345),pt(-210,330,370)],30),tube([pt(112,575,356),pt(-112,575,356)],24),ball(pt(0,780,345),38)))
        add("upper_arm",SKY,fuse(      # Y字。2本のダンパーの間は1本の柄で通す
            tube([pt(170,385,505),pt(0,470,540)],24),tube([pt(-170,385,505),pt(0,470,540)],24),tube([pt(0,470,540),pt(0,772,618)],30),ball(pt(0,772,618),32)))
        for k,dx,y,z,r in((1,210,330,370,36),(2,-210,330,370,36),(3,170,385,505,28),(4,-170,385,505,28)):
            add(f"pivot{k}",INK,cyl(pt(dx-38,y,z),pt(dx+38,y,z),r))
        ring=cyl(pt(0,764,470),pt(0,818,470),92).cut(cyl(pt(0,750,470),pt(0,830,470),56))
        legs=[box(X-42,X+42,*sorted((s*764,s*806)),340,392),box(X-38,X+38,*sorted((s*758,s*806)),550,630)]
        arm=tube([pt(0,788,556),pt(118,772,556)],18)
        add("upright",DGRY,fuse(ring,*legs,arm,ball(pt(118,772,556),24)))
        # キャリパー: 円盤（|y| 822〜852、外径170）をまたぐ溝。外側の橋は円盤の外周から 3 mm 離す
        slot=box(X-173,X-100,*sorted((s*811.7,s*862.3)),400,540)
        add("caliper",RED,keep(rbox(X-188,X-118,*sorted((s*796,s*876)),418,526,8).cut(slot),"caliper",5000))
        for tag,y0,y1 in(("in",811.7,821.7),("out",852.3,862.3)):      # パッドと円盤のすき間 0.3 mm
            add(f"pad_{tag}","#3a3533",box(X-160,X-122,*sorted((s*y0,s*y1)),424,520),"plastic")
        add("caliper_bracket",DGRY,box(X-118,X-70,*sorted((s*792,s*818)),448,495))
        if X>0: add("tie_rod",ALU,tube([(1790,s*452,515),pt(118,772,556)],14))
        else:
            add("toe_link",ALU,tube([pt(250,398,565),pt(118,772,556)],16))
            add("toe_pivot",INK,cyl(pt(212,398,565),pt(288,398,565),30))
        for k,dx in((1,100),(2,-100)):
            a=V(*pt(dx,575,372)); b=V(*pt(dx*1.2,556,1000)); d=b-a
            at=lambda t: (a+d*t).toTuple()
            add(f"damper{k}_body",ALU,fuse(cyl(at(.55),at(1.0),32),ball(at(1.0),34)))
            add(f"damper{k}_rod",MGRY,fuse(cyl(at(0),at(.56),17),ball(at(0),28)))
            add(f"damper{k}_spring",YEL,fuse(spring(at(.1),at(.68),44,9),
                cyl(at(.09),at(.115),54),cyl(at(.665),at(.69),54)))
            r0,r1=(V(*at(t))+V(-dx*.76,0,0) for t in (.66,.97))   # 塔の骨組みとばねを避けて、2本の間へ
            add(f"damper{k}_reservoir",SKY,fuse(cyl(r0.toTuple(),r1.toTuple(),22),      # 締め金2本で本体に留める
                *[cyl((V(*at(t))+V(-dx*.31,0,0)).toTuple(),(V(*at(t))+V(-dx*.62,0,0)).toTuple(),11) for t in (.74,.9)]))
    return P
