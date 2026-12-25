"""灯り籠・灯火・空力・模様"""
from base import *
from body import pr,px,pz,solids,DOOR,GAP,sym,symy,GATE,BANDT,VENTF,HVENT,TVENT
from functools import lru_cache
WARM="#ffe9b8"; LZ=450                      # 主灯の中心の高さ
def film(d,cut):
    """外板の上に厚さdで貼る薄皮のうち、cutの範囲"""
    return solids(_film(d).intersect(cut),keep=20)
@lru_cache(None)
def _film(d): return lower(-float(d)).cut(lower(0))
CP=np.array([1862.,716.,458.]); CD=np.array([math.cos(math.radians(35)),math.sin(math.radians(35)),0])   # 曲がり灯
def corner_cut(r): return cyl(tuple(CP-CD*110),tuple(CP+CD*120),r)
NOSE_CUT=lambda g=0:px([(-480-g,342-g),(480+g,342-g),(480+g,538+g),(-480-g,538+g)],1880,1990,fil=20)
def lights(add):
    # 灯り籠: 車体の外に吊る
    ys=(-345,-120,120,345); X0,X1=1972,2052
    for i,y in enumerate(ys):
        add(f"Lamp_main_{i}_can","lights",18,BLK,fuse(cone((X0-22,y,LZ),(X0+20,y,LZ),46,86),cyl((X0+20,y,LZ),(X1-14,y,LZ),86)).cut(cyl((X1-34,y,LZ),(X1,y,LZ),80)).cut(cone((X1-66,y,LZ),(X1-34,y,LZ),24,80)),"plastic")
        add(f"Lamp_main_{i}_hanger","lights",18,GOLD,fuse(tube([(1962,y,560),(1992,y,560),(2012,y,532)],8,14),tube([(1962,y,340),(1992,y,340),(2012,y,368)],8,14)),"metal")     # 籠の上下の横棒から吊る
        bowl=W("XY").polyline([(X1-56,0),(X1-56,16),(X1-47,46),(X1-20,78),(X1-24,79),(X1-52,48),(X1-61,16),(X1-61,0)]).close().revolve(360,(0,0,0),(1,0,0)).val().translate(V(0,y,LZ)); add(f"Lamp_main_{i}_reflector","lights",18,"#d8c48e",bowl,"metal"); add(f"Lamp_main_{i}_bulb","lights",18,"#fff8e6",fuse(cyl((X1-56,y,LZ),(X1-32,y,LZ),13),cyl((X1-32,y,LZ),(X1-28,y,LZ),21)),"light")
        add(f"Lamp_main_{i}_bezel","lights",18,GOLD,cyl((X1-14,y,LZ),(X1+4,y,LZ),93).cut(cyl((X1-20,y,LZ),(X1+9,y,LZ),80)),"metal")
        add(f"Lamp_main_{i}_glass","lights",18,"#fff3d0",cyl((X1-6,y,LZ),(X1-2,y,LZ),79.5),"glass")
    rib=lambda y:tube([(1922,y,560),(2050,y,560),(2092,y,500),(2092,y,400),(2050,y,340),(1922,y,334)],7,40)
    add("Lamp_basket_ribs","lights",18,GOLD,comp(*[rib(y) for y in (-452,-232.5,0,232.5,452)]),"metal")
    add("Lamp_basket_bars","lights",18,BLK,comp(*[cyl((x,-456,z),(x,456,z),9) for x,z in ((1962,560),(2093,450),(1962,340))]),"metal")
    add("Lamp_basket_arms","lights",18,BLK,comp(*[tube([(1802,y,z),(1962,y,z2)],13) for y in (-400,400) for z,z2 in ((520,560),(300,340))]),"metal")
    br=cq.Solid.makeLoft([cq.Wire.makePolygon([V(x0,y,z0),V(x1,y,z1),V(x1,y,z1-4),V(x0,y,z0-4)],close=True) for y,x0,x1,z0,z1 in ((-500,1925,2010,574,572),(-300,1936,2086,580,574),(0,1940,2104,582,575),(300,1936,2086,580,574),(500,1925,2010,574,572))],False)
    add("Lamp_brow","lights",18,BLK,br if br.Volume()>0 else cq.Solid(br.wrapped.Reversed()),"rubber")
    # 曲がり灯: 外へ35度
    c=lambda a,b,r:cyl(tuple(CP+CD*a),tuple(CP+CD*b),r)
    ring=corner_cut(62).cut(corner_cut(53)); bez=_film(5).intersect(ring); gl=lower(3.).cut(lower(8.)).intersect(corner_cut(53))
    for t,m in (("L",lambda q:q),("R",mir)):
        add("Lamp_corner_"+t+"_bezel","lights",18,GOLD,m(solids(bez,20)),"metal"); add("Lamp_corner_"+t+"_glass","lights",18,"#fff3d0",m(solids(gl,20)),"glass")
        add("Lamp_corner_"+t+"_can","lights",18,BLK,m(c(-100,-22,58).cut(c(-88,-10,53))),"plastic"); add("Lamp_corner_"+t+"_reflector","lights",18,WARM,m(c(-88,-78,52)),"light"); add("Lamp_corner_"+t+"_bulb","lights",18,"#fff8e6",m(c(-78,-60,16)),"light")
    # 尾: くぼみの奥に、前の灯り籠と同じ丸い灯りを左右2つずつ置く（残り火）
    band=lambda d0,d1,g:px(BANDT,-2100,-1500,g=-g,fil=30).intersect(tailsolid(d0)).cut(tailsolid(d1)).intersect(lower(2.))
    gc=px(GATE,-2100,-1540,fil=30); gg=px(GATE,-2100,-1540,g=GAP,fil=30); rim=band(1,40,1).cut(px(BANDT,-2100,-1500,g=-7,fil=26)); back=band(40,46,1); pan=rim.fuse(back)
    add("Tail_recess_gate","trunk",18,"#1f1d21",solids(pan.intersect(gc)),"plastic"); add("Tail_recess_sides","body",18,"#1f1d21",solids(pan.cut(gg)),"plastic")
    ZL=681
    for t,s in (("L",1),("R",-1)):
        for n,y,r,cc,ci in (("in",528,41,"#ff2a22",AMB),("out",648,41,"#ff2a22","#f4efe4")):
            x=tailx(y,ZL,40); gr="trunk" if n=="in" else "lights"; c=lambda a,b,q:cyl((x-a,s*y,ZL),(x-b,s*y,ZL),q)
            add(f"Lamp_tail_{t}_{n}_can",gr,18,BLK,c(-1,14,r+5),"plastic"); add(f"Lamp_tail_{t}_{n}_ring",gr,18,cc,c(14,20,r).cut(c(10,30,20)),"light"); add(f"Lamp_tail_{t}_{n}_core",gr,18,ci,c(14,18,17),"light"); add(f"Lamp_tail_{t}_{n}_bezel",gr,18,GOLD,c(6,26,r+8).cut(c(0,40,r+.5)),"metal")
    tp=px(TVENT,-2100,-1690,g=-1.5,fil=11); tr=tp.cut(px(TVENT,-2100,-1690,g=-6,fil=8)).intersect(tailsolid(-1)).cut(tailsolid(30)); tf=px(TVENT,-2100,-1690,g=-6,fil=8).intersect(tailsolid(8)).cut(tailsolid(22)).intersect(comp(*[box(-2000,-1700,200,600,z,z+4) for z in (404,416,428,440)]))
    for t,m in (("L",lambda q:q),("R",mir)): add("Tail_lower_vent_"+t,"body",18,CHX,m(solids(tr,20)),"plastic"); add("Tail_lower_vent_fins_"+t,"body",18,GOLD,m(solids(tf,20)),"metal")
    # 変速機の熱を抜く網
    L=[box(-2000,-1700,-395,395,z-3.5,z+3.5) for z in (612,632,652,672,692,712,732,752)]; sl=band(30,40.5,10); add("Tail_vent_louvres","trunk",18,"#4a474d",solids(comp(*[sl.intersect(q) for q in L]),5),"metal")
    # 吸気口と開閉羽根
    add("Grille_frame","body",16,CHX,px([(-479,343),(479,343),(479,537),(-479,537)],1884,1914,fil=19).cut(px([(-464,358),(464,358),(464,522),(-464,522)],1870,1930,fil=12)),"plastic")
    add("Grille_shutter_blades","body",16,"#5d5b61",comp(*[rot(box(1893,1897,-463,463,z-19,z+19),(1895,0,z),(0,1,0),-32) for z in (376,408,440,472,504)]),"metal")
AMB="#ff9d2e"; CHX="#232125"
def aero(add):
    # 屋根の後ろ端の小さな庇
    sp=[]
    for y in np.linspace(-520,520,9):
        k=abs(y)/520; x0,x1=-1395-20*k,-1618+46*k*k; z=lambda x,o:roofz(x,y)+o; E=[V(x0,y,z(x0,5)),V((x0+x1)/2,y,z((x0+x1)/2,13)),V(x1,y,z(x1,34-14*k))]
        lo=[V(x1+3,y,z(x1,16-14*k)),V((x0+x1)/2,y,z((x0+x1)/2,-10)),V(x0,y,z(x0,-12))]; sp.append(cq.Wire.assembleEdges([cq.Edge.makeSpline(E),cq.Edge.makeLine(E[-1],lo[0]),cq.Edge.makeSpline(lo),cq.Edge.makeLine(lo[-1],E[0])]))
    s=cq.Solid.makeLoft(sp,False); s=s if s.Volume()>0 else cq.Solid(s.wrapped.Reversed()); add("Aero_roof_tail","aero",19,BLK,solids(s.cut(cabin(-1))),"gloss")
    # 尾の上端の反り返り
    lp=[]
    for y in np.linspace(-700,700,13):
        k=abs(y)/700; zt=float(min(ZP(TAIL),ZC(TAIL)))-3-30*k**6; x=tailx(y,zt); lp.append(cq.Wire.makePolygon([V(x+74,y,zt+1),V(x-4,y,zt+17-6*k),V(x-14,y,zt+16-6*k),V(x-1,y,zt-8),V(x+20,y,zt-8)],close=True))
    s=cq.Solid.makeLoft(lp,False); s=s if s.Volume()>0 else cq.Solid(s.wrapped.Reversed()); add("Aero_tail_lip","aero",19,BLK,solids(s.cut(lower(0)).cut(cabin(-2))),"gloss")
    pl=sym([(1700,790),(1800,772),(1890,700),(1955,590),(1990,400),(2000,200)]); a=pz(pl,246,254); add("Aero_front_splitter","aero",19,BLK,a.cut(box(1000,1760,-1000,1000,0,900)),"carbon")
    add("Aero_splitter_edge","aero",19,GOLD,comp(*[tube([(1935,y,252),(1905,y*.97,330)],5) for y in (-540,-430,430,540)]),"metal")
    add("Aero_diffuser_plane","aero",19,BLK,prism_y([(-1756,300),(-1800,342),(-1800,348),(-1756,306)],-600,600).cut(box(-2000,-1700,-120,120,290,420)),"carbon")
    add("Aero_diffuser_fins","aero",19,BLK,comp(*[prism_y([(-1700,292),(-1756,299),(-1800,341),(-1806,300),(-1792,252),(-1720,236)],y-3,y+3) for y in (-560,-420,-280,-150,150,280,420,560)]),"carbon")
    for x,n in ((XF,"front"),(XR,"rear")):
        for s,t in ((1,"L"),(-1,"R")):
            xb=x-ARCH-1; add(f"Aero_mudflap_{n}_{t}","aero",19,"#6d0c19",box(xb-6,xb,s*648,s*(838 if n=="front" else 846),72,300),"rubber")
    for s,t in ((1,"L"),(-1,"R")): add("Aero_side_blade_"+t,"aero",19,BLK,pz([(860,s*770),(860,s*858),(400,s*862),(-400,s*856),(-860,s*852),(-860,s*770)],162,172),"carbon")
    # 屋根の換気口とアンテナ
    sc=cq.Solid.makeLoft([cq.Wire.makePolygon([V(x,-w,z-14),V(x,-w*.86,z+h),V(x,w*.86,z+h),V(x,w,z-14)],close=True) for x,w,z,h in ((-150,150,Zc(1302),44),(-260,152,Zc(1312),46),(-400,135,Zc(1320),30),(-520,95,Zc(1322),4))],False); sc=sc if sc.Volume()>0 else cq.Solid(sc.wrapped.Reversed())
    sc=sc.cut(box(-230,-140,-122,122,Zc(1311),Zc(1311)+27)).cut(cabin(0)); add("Vent_roof_scoop","aero",19,BLK,solids(sc),"gloss"); add("Vent_roof_scoop_fins","aero",19,GOLD,comp(*[box(-222,-160,y-2,y+2,Zc(1306),Zc(1306)+31) for y in (-61,0,61)]),"metal")
    add("Antenna","aero",19,BLK,fuse(cyl((-1290,0,roofz(-1290,0)-6),(-1290,0,roofz(-1290,0)+20),14),cone((-1290,0,roofz(-1290,0)+18),(-1365,0,1440),4,1.5)),"rubber")
    # 拭き取り
    for i,(y0,y1) in enumerate(((-420,-60),(120,480))):
        g=lambda z,y:(GF(z)-105*(y/(GW(z)-34))**2+16,y,z); a,b,c=g(868,y0),g(925,(y0+y1)/2-60),g(1010,(y0+y1)/2)
        bl=[g(893+26*t,y0+40+(y1-y0+60)*t) for t in np.linspace(0,1,7)]; mid=bl[3]
        add(f"Wiper_{i}","body",20,BLK,fuse(tube([a,g(880,y0+90),mid],6,40),cyl((a[0]+4,a[1],a[2]-20),(a[0]+4,a[1],a[2]+8),13),ribbon([(q[0]-4,q[1],q[2]) for q in bl],(0,0,1),14,7)),"plastic")
def flares(add):
    for x,n in ((XF,"front"),(XR,"rear")):
        f=_film(13 if n=="front" else 18); c=lambda r:cyl((x,745,AZ),(x,1000,AZ),r); q=solids(f.intersect(c(ARCH+30)).cut(c(ARCH)).cut(box(-3000,3000,0,1000,0,268)),20)
        add(f"Flare_{n}_L","body",19,BLK,q,"plastic"); add(f"Flare_{n}_R","body",19,BLK,mir(q),"plastic")
    pts=[(x,HW(x)-137,ZP(x)+3) for x in np.linspace(640,1660,15)]
    for t,m in (("L",lambda q:q),("R",mir)):
        add("Fender_sight_line_"+t,"body",19,GOLD,m(ribbon(pts,(0,1,0),15,14)),"metal")
        add("Door_handle_"+t,"door_"+t,19,GOLD,m(tube([(-690,HW(-690)-14,770),(-684,HW(-690)+16,770),(-580,HW(-580)+16,770),(-574,HW(-580)-14,770)],7,14)),"metal")
    # 熱の出口: ボンネットと前フェンダー後ろ
    vo=pz(HVENT,g=-1.5,fil=13).cut(pz(HVENT,g=-8,fil=8)); add("Hood_heat_frame","hood",19,CHX,solids(vo.intersect(lower(-3.)).cut(lower(46.)),20),"plastic")
    add("Hood_heat_slots","hood",19,"#2f2d32",comp(*[rot(box(x-19,x+19,-160,160,ZC(x)-19,ZC(x)-15.5),(x,0,ZC(x)-17),(0,1,0),38) for x in (1396,1430,1464,1498,1532,1558)]),"metal")
    ps=pr(VENTF,g=-1.5,fil=11); tray=ps.cut(pr(VENTF,g=-6,fil=8)).intersect(lower(-2.)).cut(lower(34.)).fuse(ps.intersect(lower(30.)).cut(lower(34.)))
    fn=pr(VENTF,g=-6,fil=8).intersect(lower(3.)).cut(lower(26.)).intersect(comp(*[pr([(740,z),(900,z+20),(900,z+25),(740,z+5)]) for z in (482,510,538,566,594)]))
    for t,m in (("L",lambda q:q),("R",mir)): add("Fender_vent_"+t+"_tray","body",19,CHX,m(solids(tray,20)),"plastic"); add("Fender_vent_"+t+"_fins","body",19,GOLD,m(solids(fn,20)),"metal")
    add("Hood_pins","hood",19,GOLD,comp(*[cyl((x,y,ZC(x)-10),(x,y,ZC(x)+12),13) for x,y in ((1690,320),(1690,-320))]),"metal")
    add("Tow_hook_front","body",20,GOLD,rev([(-7,20),(-7,36),(7,36),(7,20)],(2010,-520,330)).fuse(tube([(1801,-405,330),(1880,-500,330),(1930,-520,330),(1978,-520,330)],9,40)),"metal"); add("Tow_hook_rear","body",20,GOLD,rev([(-7,20),(-7,36),(7,36),(7,20)],(-1905,429,406)).fuse(cyl((-1873,429,406),(-1753,429,406),9)),"metal")
FONT="C:/Windows/Fonts/ariblk.ttf"
def txt(s,size,o,xd,n,d): return W(cq.Plane(origin=o,xDir=xd,normal=n)).text(s,size,d,fontPath=FONT).val()
def livery(add):
    f=_film(2.4)
    # 火の粉: 前から後ろへ小さく、まばらに
    em=[(790,640,150,46),(700,560,120,40),(660,700,110,34),(560,610,96,32),(-790,600,92,30),(-930,745,84,27),(-1010,800,60,22),(-1180,790,66,22),(-1390,800,52,19),(-1540,790,44,17),(-1655,830,32,12)]
    emd=[(300,720,104,32),(215,590,92,30),(-640,655,76,26),(-690,760,64,20)]
    def sl(L):
        q=[pr([(x,z),(x-w*.9,z+h),(x-w*1.75,z+h),(x-w*.85,z)]) for x,z,w,h in L]; return q[0].fuse(*q[1:])
    A,B=solids(f.intersect(sl(em)),20),solids(f.intersect(sl(emd)),20)
    fd=f.intersect(box(-470,10,500,1000,430,800)); fn=f.intersect(box(180,760,500,1000,380,480))
    for t,m,s in (("L",lambda q:q,1),("R",mir,-1)):
        add("Livery_embers_"+t,"livery",20,GOLD,m(A),"metal"); add("Livery_embers_door_"+t,"door_"+t,20,GOLD,m(B),"metal")
        x0=-230; pt=m(pr([(x0+206,452),(x0+170,762),(x0-206,762),(x0-170,452)],fil=24)); g=m(fd)
        o=(x0,s*1000,628); T=txt("86",285,(x0,s*700,607),(-s,0,0),(0,s,0),400)
        num=g.intersect(T); add("Livery_number_"+t,"door_"+t,20,BLK,solids(num,20),"paint"); add("Livery_number_plate_"+t,"door_"+t,20,"#efe2bd",solids(g.intersect(pt).cut(T),20),"paint")
        N=txt("KAGARI",74,(560,s*700,430),(-s,0,0),(0,s,0),400); add("Livery_name_"+t,"livery",20,GOLD,solids(m(fn).intersect(N),20),"metal")
    top=_film(2.4); E=[]
    for s in (1,-1): E.append(pz([(1755,s*217),(1755,s*231),(564,s*347),(564,s*331)],500,1000))
    add("Livery_hood_lines","hood",20,GOLD,solids(top.intersect(box(560,1760,-400,400,540,1000)).intersect(E[0].fuse(E[1])),20),"metal")
    add("Livery_gate_name","trunk",20,GOLD,solids(txt("KAGARI",74,(-1700,0,838),(0,-1,0),(-1,0,0),400).intersect(tailsolid(-3)).cut(tailsolid(0)),5),"metal")
    cf=cabin(-2.4).cut(cabin(0,z0=780)); cf=cf.intersect(box(-1250,-450,-560,560,1200,1400)); R=txt("86",430,(-900,0,1100),(0,-1,0),(0,0,1),500); add("Livery_roof_number","roof",20,GOLD,solids(cf.intersect(R),20),"paint")
