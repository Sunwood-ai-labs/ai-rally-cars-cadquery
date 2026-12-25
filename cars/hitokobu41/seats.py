"""バケットシート2脚と6点ハーネス。左(+Y)が運転者、右が助手"""
from geom import *

def strap(pts,y0,y1,t=9):
    """(x,z) の折れ線に沿う帯"""
    s=None
    for (ax,az),(bx,bz) in zip(pts,pts[1:]):
        dx,dz=bx-ax,bz-az; l=math.hypot(dx,dz); nx,nz=-dz/l*t/2,dx/l*t/2; ex,ez=dx/l*4,dz/l*4
        q=xzprism([(ax-ex+nx,az-ez+nz),(bx+ex+nx,bz+ez+nz),(bx+ex-nx,bz+ez-nz),(ax-ex-nx,az-ez-nz)],y0,y1)
        s=q if s is None else s.fuse(q)
    return s.clean()

def rprism(pts,y0,y1,r=16):
    """角を丸めた側面形の押し出し"""
    s=xzprism(pts,y0,y1); w=cq.Workplane().add(s)
    try: return w.edges("|Y").fillet(r).val()
    except Exception: return s

SHOULDER=[(-278,1152),(-272,1168),(-175,1166),(-96,910),(-48,722),(14,692)]
def build():
    P=[]
    for who,k in(("driver",1),("codriver",-1)):
        yc=k*SEAT_Y
        def add(n,col,shape,mat="fabric",group="seat",stage=6): P.append(P_(n,group,stage,col,shape,mat))
        def yb(a,b): return (yc+a,yc+b)
        add(f"Seat_{who}_rails",MGRY,fuse(box(-120,260,yc-190,yc-150,446,545),box(-120,260,yc+150,yc+190,446,545),box(-90,-40,yc-190,yc+190,520,545),box(180,230,yc-190,yc+190,520,545)),"metal")
        add(f"Seat_{who}_cushion",INK,rprism([(-170,545),(290,545),(315,615),(280,660),(-70,632),(-170,640)],*yb(-175,175)))
        shell=rprism([(-170,645),(-82,645),(-188,1225),(-285,1238)],*yb(-175,175),22)
        shell=shell.cut(*[strap(SHOULDER,yc+s*70-27,yc+s*70+27,14) for s in (1,-1)])
        add(f"Seat_{who}_back_shell",INK,keep(shell,"back"))
        pad=rprism([(-80,662),(-62,668),(-150,1150),(-168,1145)],*yb(-108,108),6).cut(*[strap(SHOULDER,yc+s*70-26,yc+s*70+26,10) for s in (1,-1)])
        add(f"Seat_{who}_back_pad",YEL,keep(pad,"pad",100))
        add(f"Seat_{who}_cushion_pad",YEL,xzprism([(-40,636),(265,660),(262,675),(-40,650)],*yb(-108,108)))
        for s,n in((1,"left"),(-1,"right")):
            y0,y1=sorted((yc+s*175,yc+s*217))      # 太ももの支えはトンネル（|y| 202）の外に収める
            add(f"Seat_{who}_thigh_support_{n}",SKY,rprism([(-170,560),(285,560),(305,640),(265,712),(-170,720)],y0,y1,20))
            y0,y1=sorted((yc+s*177,yc+s*232))
            add(f"Seat_{who}_side_support_{n}",SKY,rprism([(-165,720),(-30,720),(-75,985),(-180,1062),(-232,1062)],y0,y1,30))
            add(f"Seat_{who}_head_wing_{n}",INK,rprism([(-222,1240),(-140,1230),(-160,1420),(-262,1430)],*sorted((yc+s*140,yc+s*200))))
        add(f"Seat_{who}_headrest",INK,rprism([(-271,1238),(-184,1228),(-202,1430),(-286,1440)],*yb(-140,140),30))
        h=lambda n,shape,col="#2f86bd": add(f"Harness_{who}_{n}",col,shape,"fabric")
        for s,n in((1,"left"),(-1,"right")):
            h("shoulder_"+n,strap(SHOULDER,yc+s*70-25,yc+s*70+25))
            h("lap_"+n,strap([(-40,678),(20,686)],*sorted((yc+s*30,yc+s*172))),RED)
            h("crotch_"+n,strap([(20,688),(140,676),(180,668)],yc+s*22-14,yc+s*22+14))
        h("buckle",cyl((15,yc,684),(15,yc,712),38),"#d8dbe0")
    return P
