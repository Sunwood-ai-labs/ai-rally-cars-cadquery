"""外板: 客室＋後ろのコブ（1本のロフト）、細い鼻（別のロフト）、独立した前の泥よけ、後ろの泥よけ"""
from geom import *
from functools import lru_cache

#      x      床z  下端幅 肩幅 肩z  帯幅 帯z   屋根幅 屋根端z 天井z
REAR=[(-2230,520,700,800,780,780,1035,520,1095,1132),(-1700,420,800,878,780,862,1148,556,1262,1312),
      (-1000,420,806,885,780,868,1172,592,1455,1522),(-330,420,810,885,780,868,1175,630,1590,1655)]
CABS=[(-330,420,810,885,780,868,1175,630,1590,1655),(100,420,810,885,780,868,1170,640,1605,1668),
      (440,420,810,885,780,866,1170,625,1565,1628),(700,420,800,875,780,855,1172,690,1360,1402),
      (900,420,780,860,780,835,1152,720,1188,1210),(1040,420,720,800,780,785,1085,685,1128,1152)]
NOSE=[(1040,520,440,495,800,495,1085,455,1138,1150),(1400,520,440,495,785,495,1012,458,1062,1074),
      (1750,530,440,495,770,495,945,455,992,1003),(2050,560,440,495,765,490,892,445,938,950),
      (2200,620,370,430,750,430,815,375,862,876)]
T=22     # 外板の厚み

def section(x,zb,wb,ws,zs,wl,zl,wr,zr,zt,t=0):
    zb+=t; wb-=t; ws-=t; wl-=t; wr-=t; zr-=t; zt-=t
    def half(s):
        a=V(x,0,zb); b=V(x,s*wb,zb); c=V(x,s*ws,zs); d=V(x,s*wl,zl); e=V(x,s*wr,zr); f=V(x,0,zt)
        u=lambda y,z: V(0,s*y,z)
        return [cq.Edge.makeLine(a,b),
            cq.Edge.makeSpline([b,c],tangents=[u(1,.55),u(0,1)]),
            cq.Edge.makeSpline([c,d],tangents=[u(.08,1),u(-.1,1)]),
            cq.Edge.makeSpline([d,e],tangents=[u(-.3,1),u(-.8,.6)]),
            cq.Edge.makeSpline([e,f],tangents=[u(-1,.28),u(-1,0)])]
    return cq.Wire.assembleEdges(half(1)+half(-1)[::-1])

@lru_cache(None)
def main_loft(t=0.0):
    """後ろ（コブ）と客室を別々にロフトして合わせる。継ぎ目はドア後端の分割線"""
    R=[list(s) for s in REAR]; C=[list(s) for s in CABS]
    if t>0: R[0][0]+=T+3; C[-1][0]-=T
    a=cq.Solid.makeLoft([section(*s,t=t) for s in R],False)
    b=cq.Solid.makeLoft([section(*s,t=t) for s in C],False)
    o=a.fuse(b).Solids()
    assert len(o)==1
    return o[0]
@lru_cache(None)
def nose_loft(t=0.0):
    S=[list(s) for s in NOSE]
    if t>0: S[0][0]-=2; S[-1][0]-=T
    return cq.Solid.makeLoft([section(*s,t=t) for s in S],False)

# ---- 開口の形（側面 x,z） ----
DOOR=[(-262,505),(968,505),(985,1135),(872,1192),(515,1570),(-240,1590),(-272,1150)]
DOOR_WIN=[(-185,1200),(792,1200),(490,1528),(-172,1548)]
WIND=(490,852,-545,545)          # 風防 x0,x1,y0,y1（上から）
COWL=[(-336,1222),(-1000,1215),(-2300,1068),(-2300,1900),(-336,1900)]   # 後ろのカウル（帯より上）

def grow(pts,d):
    cx=sum(p[0] for p in pts)/len(pts); cz=sum(p[1] for p in pts)/len(pts)
    return [(x+(x-cx)/math.hypot(x-cx,z-cz)*d,z+(z-cz)/math.hypot(x-cx,z-cz)*d) for x,z in pts]

def offset(pts,d):
    """多角形の各辺を外へ d だけ平行移動した形（grow は中心からの放射で、辺の移動量がそろわない）"""
    n=len(pts); area=sum(pts[i][0]*pts[(i+1)%n][1]-pts[(i+1)%n][0]*pts[i][1] for i in range(n)); s=1 if area>0 else -1
    L=[]
    for i in range(n):
        (x0,z0),(x1,z1)=pts[i],pts[(i+1)%n]; l=math.hypot(x1-x0,z1-z0); ux,uz=(x1-x0)/l,(z1-z0)/l
        L.append((x0+s*uz*d,z0-s*ux*d,ux,uz))
    out=[]
    for i in range(n):
        ax,az,ux,uz=L[i-1]; bx,bz,vx,vz=L[i]; t=((bx-ax)*vz-(bz-az)*vx)/(ux*vz-uz*vx); out.append((ax+ux*t,az+uz*t))
    return out

def arch_cyl(x,r,y0,y1):
    return cyl((x,y0,620),(x,y1,620),r)

def fender_ring(x,side,profile,a0,a1):
    """(半径, |y|) の断面を車軸の 150 mm 上の軸まわりに a0→a1 度まで回す"""
    pts=[V(x+r,side*y,620) for r,y in profile]
    face=cq.Face.makeFromWires(cq.Wire.assembleEdges([cq.Edge.makeLine(a,b) for a,b in zip(pts,pts[1:]+pts[:1])]))
    face=face.rotate(V(x,0,620),V(x,-1,620),a0)
    return cq.Solid.revolve(face,a1-a0,V(x,0,620),V(x,-1,620))

def build():
    import cage,re
    P=[]
    def add(n,group,col,shape,mat="paint",stage=8,cut=True):
        if cut: shape=clear(shape,n)
        P.append(P_(n,group,stage,col,keep(shape,n,800),mat))
    outer,inner=main_loft(),main_loft(T)
    s=outer.cut(inner)
    # 床は骨格側の床板。後ろの下側は足回りと駆動系を見せる
    s=s.cut(box(-336,1014,-900,900,300,448))
    s=s.cut(box(-2400,-1025,-1000,1000,0,662))
    s=s.cut(box(-1030,-336,-738,738,300,452))       # 燃料タンクと機関の下は骨格の保護板が受け持つ
    for k in (1,-1): s=s.cut(arch_cyl(XR,525,k*694,k*1100))
    # 前面の穴: 推進軸のトンネル、操舵軸、骨格
    s=s.cut(box(990,1080,-204,204,400,642),cyl((985,420,777),(1085,420,737),30))
    for k in (1,-1): s=s.cut(tube([(940,k*700,465),(1062,k*440,570),(1140,k*430,585)],40))
    # 後端の格子と排気の穴
    s=s.cut(rbox(-2300,-2150,-430,430,740,1000,40),cyl((-2300,500,1000),(-2150,500,1000),54))
    s=s.cut(cyl((-600,800,1140),(-600,940,1140),36))                 # 給油口
    for k in (1,-1): s=s.cut(tube([(-2150,k*420,760),(-2285,k*440,600)],28))   # 後ろバンパーの支柱の穴
    for k in (1,-1): s=s.cut(rbox(-2262,-2214,*sorted((k*558,k*702)),848,977,12))   # 尾灯のくぼみ
    # 屋根の吸気の穴
    s=s.cut(cyl((-545,-240,1540),(-545,-240,1700),60))
    # --- 窓とドア ---
    wind=box(WIND[0],WIND[1],WIND[2],WIND[3],1188,1800)
    glassskin=outer.cut(main_loft(8.0))
    add("Glass_windscreen","glass",SKY,glassskin.intersect(wind),"glass",9,False)
    # 開口の切り口（板厚22 mm）は縁ゴムで覆う
    edge=outer.cut(main_loft(T+3.0))
    wind_g=box(WIND[0]-4,WIND[1]+4,WIND[2]-4,WIND[3]+4,1188,1800)
    add("Body_windscreen_seal","body",BLK,edge.intersect(wind_g).cut(wind),"rubber",9,False)
    s=s.cut(wind_g)
    for k,n in((1,"L"),(-1,"R")):
        y0,y1=(560,1000) if k>0 else (-1000,-560)
        win=xzprism(DOOR_WIN,*((500,1000) if k>0 else (-1000,-500)))
        win_g=xzprism(offset(DOOR_WIN,4),*((500,1000) if k>0 else (-1000,-500)))
        add("Door_window_seal_"+n,"door_"+n,BLK,edge.intersect(win_g).cut(win),"rubber",9,False)
        gap=main_loft(16.0).cut(main_loft(T+3.0)).intersect(xzprism(grow(DOOR,9),y0,y1)).cut(xzprism(DOOR,y0,y1))
        add("Door_frame_seal_"+n,"body",BLK,gap,"rubber",9,False)      # ドアと車体の 9 mm の隙間を外面から 16 mm 奥でふさぐ（浅いと分割線が黒い傷に見える）
        door=s.intersect(xzprism(DOOR,y0,y1)).cut(win_g)
        add("Door_panel_"+n,"door_"+n,YEL,door)
        add("Glass_door_"+n,"door_"+n,SKY,glassskin.intersect(win),"glass",9,False)
        s=s.cut(xzprism(grow(DOOR,9),y0,y1),win_g)
    # --- 内張り: 客室側の外板の裏。ピラー・屋根・足元の黄色い裏面を墨色にする（反射を抑える）---
    skin_in=main_loft(T).cut(main_loft(T+3.0))
    lin=skin_in.intersect(box(-334,1045,-900,900,448,1760)).cut(wind_g)
    # 前の壁はロフトの端面なので skin_in に入らない。板を足し、前の開口と操舵軸の穴は残す
    front=main_loft(T).intersect(box(1015,1018,-900,900,448,1760)).cut(wind_g,box(990,1080,-204,204,400,642),cyl((985,420,777),(1085,420,737),30))
    lin=lin.fuse(front)
    lin=lin.cut(*[p["shape"] for p in cage.build() if re.match("Cage_(roof|a_pillar|main|front)",p["name"])])
    for k,n in((1,"L"),(-1,"R")):
        yr=(560,1000) if k>0 else (-1000,-560)
        lin=lin.cut(xzprism(grow(DOOR,9),*yr),xzprism(offset(DOOR_WIN,4),*((500,1000) if k>0 else (-1000,-500))))
        add("Door_lining_"+n,"door_"+n,INK,skin_in.intersect(xzprism(DOOR,*yr)).cut(xzprism(offset(DOOR_WIN,4),*yr)),"fabric",9,False)
    add("Body_inner_lining","body",INK,lin,"fabric",9,False)
    # --- 屋根とカウル ---
    roof=box(-300,452,-585,585,1548,1800)
    add("Body_roof","roof",YEL,s.intersect(roof))
    s=s.cut(box(-308,460,-593,593,1540,1800))
    cowl=s.intersect(xzprism(COWL,-1000,1000))
    hatch=[(-760,-432),(-1860,-402),(-1860,402),(-760,432)]
    lid=cowl.intersect(xyprism(hatch,1150,1800))
    cowl=cowl.cut(xyprism([(-751,-441),(-1869,-411),(-1869,411),(-751,441)],1150,1800))
    for i in range(5):      # 機関の上の放熱口
        x0=-1500+i*82
        lid=lid.cut(box(x0-44,x0,-285,285,1150,1800))
        slat=main_loft(-9.0).cut(main_loft(9.0)).intersect(box(x0-8,x0+14,-292,292,1200,1800))
        add(f"Aero_deck_louvre{i+1}","trunk",INK,slat,"plastic")
    add("Trunk_hump_hatch","trunk",YEL,lid)
    add("Trunk_rear_cowl","trunk",YEL,cowl)
    s=s.cut(xzprism([(x+(5 if i in(0,4) else 0),z-(5 if i<3 else 0)) for i,(x,z) in enumerate(COWL)],-1000,1000))
    for k,n in((1,"L"),(-1,"R")):     # 側面の道具箱のふた
        yy=(600,1000) if k>0 else (-1000,-600)
        bay=[(-392,768),(-930,768),(-950,998),(-392,998)]
        add(f"Body_cab_bayhatch_{n}","body",YEL,s.intersect(xzprism(bay,*yy)))
        s=s.cut(xzprism(grow(bay,10),*yy))
        for i,x in enumerate((-470,-850)):
            add(f"Trim_bay_latch{i+1}_{n}","body",RED,rbox(x-34,x+34,*sorted((k*850,k*896)),940,972,8).cut(outer),"metal",8,False)
    add("Body_cab_shell","body",YEL,s)
    # 後ろのホイールハウス（内壁）
    for k,n in((1,"L"),(-1,"R")):
        w=main_loft(T).intersect(arch_cyl(XR,537,k*682,k*696)).cut(box(-2400,-900,-1000,1000,0,662))
        add(f"Body_rear_wheelhouse_{n}","body",INK,w,"plastic",7)
    # --- 鼻 ---
    nose=nose_loft().cut(nose_loft(T))
    # 腕とタイロッドと骨格が通る開口、ダンパー塔の切り欠き
    nose=nose.cut(box(XF-250,XF+250,300,700,300,688),box(XF-250,XF+250,-700,-300,300,688))
    nose=nose.cut(box(XF-205,2115,-385,385,300,606))        # 前の差動装置の上は床を抜く
    for e in (-1,1):          # ダンパーと塔の逃げ、操舵の箱が抜ける穴
        for k in (1,-1): nose=nose.cut(box(*sorted((XF+e*46,XF+e*226)),*sorted((k*468,k*700)),600,1045))
    nose=nose.cut(cyl((1790,-470,515),(1790,470,515),36))
    for k in (1,-1): nose=nose.cut(box(XF-50,XF+50,*sorted((k*482,k*700)),865,1045))           # 塔の横棒と筋交い
    for e in (-1,1):
        for k in (1,-1): nose=nose.cut(tube([(XF+e*130,k*420,610),(XF+e*190,k*540,650)],24))     # 塔の下の足の穴
    ax=V(math.sin(math.radians(13)),0,math.cos(math.radians(13))); c=V(1590,0,815)      # 予備タイヤの逃げ（内壁のくぼみ）
    nose=nose.cut(cyl((c-ax*165).toTuple(),(c+ax*165).toTuple(),473))
    for k in (1,-1):
        nose=nose.cut(tube([(1000,k*440,560),(1350,k*420,615),(1800,k*420,575),(2090,k*360,590)],38))
        nose=nose.cut(rbox(2130,2230,*sorted((k*170,k*410)),692,800,22))        # 前照灯と車幅灯の箱のくぼみ
        nose=nose.cut(tube([(2085,k*360,590),(2262,k*300,540)],27),tube([(2085,k*360,590),(2085,k*540,522)],25))   # バンパーの支柱の逃げ
    lid=xyprism([(1085,-412),(2120,-398),(2120,398),(1085,412)],800,1300)
    add("Hood_nose_lid","hood",YEL,nose.intersect(lid))
    nose=nose.cut(xyprism([(1076,-421),(2129,-407),(2129,407),(1076,421)],800,1300))
    add("Body_nose_tub","body",YEL,keep(nose,"nose",20000))
    # --- 泥よけ ---
    for k,n in((1,"L"),(-1,"R")):
        top=[(525,668),(525,1032),(540,1046),(552,1040),(560,960),(564,850),(558,720),(540,668)]
        add(f"Fender_F_{n}","body",INK,fender_ring(XF,k,top,30,155),"plastic")
        add(f"Fender_F_liner_{n}","body",INK,fender_ring(XF,k,[(519,668),(525,668),(525,1030),(519,1030)],30,155),"plastic")
        add(f"Fender_F_lip_{n}","body",YEL,fender_ring(XF,k,[(519,1030),(519,1052),(550,1056),(554,1044),(540,1046),(525,1032)],30,155))
        add(f"Fender_F_stay_{n}","body",INK,tube([(XF,k*504,1004),(XF,k*690,1143)],20),"metal",7)
        add(f"Fender_F_rearstay_{n}","body",INK,tube([(1030,k*740,830),(1092,k*740,884)],20),"metal",7,False)
        flare=fender_ring(XR,k,[(525,868),(525,1040),(540,1054),(566,1036),(582,960),(578,868)],4,176).cut(box(-2400,-900,-1100,1100,0,662)).cut(outer)
        add(f"Fender_R_flare_{n}","body",INK,flare,"plastic")
    return P
