"""予備タイヤ2本、灯火、吸気口、後端の格子、バンパー、脱出板、泥よけ"""
from geom import *
import body,wheels

NOSE_SPARE=((1590,0,815),13)      # 中心と傾き（正=前下がり）
HUMP_SPARE=((-900,0,1240),-14)

def placed(shape,spare):
    (c,t)=spare
    return shape.rotate(V(0,0,0),V(1,0,0),90).rotate(V(0,0,0),V(0,1,0),t).translate(V(*c))

def build():
    P=[]
    def add(n,group,col,shape,mat="paint",stage=9): P.append(P_(n,group,stage,col,shape,mat))
    # ---- 予備タイヤ（走っている車輪と同じ物）----
    for tag,sp in(("nose",NOSE_SPARE),("hump",HUMP_SPARE)):
        for name,col,mat,shape in wheels.base():
            if name in("Brake_disc","Hub_bell"): continue
            add(f"Spare_{tag}_{name}","trim",col,placed(shape,sp),mat)
        (cx,_,cz),t=sp; a=math.radians(t)
        axis=V(math.sin(a),0,math.cos(a))
        c=V(cx,0,cz); top=c+axis*172; bot=c-axis*185
        add(f"Trim_spare_{tag}_rod","trim",ALU,cyl(bot.toTuple(),top.toTuple(),13),"metal")
        add(f"Trim_spare_{tag}_knob","trim",RED,fuse(cyl((c+axis*154).toTuple(),top.toTuple(),34),cyl((top+V(0,-50,0)).toTuple(),(top+V(0,50,0)).toTuple(),9)),"gloss")
    # 鼻の受け: 骨格の前レールから立てた台
    add("Trim_spare_nose_cradle","trim",INK,fuse(tube([(1588,-420,596),(1588,-330,630),(1588,330,630),(1588,420,596)],16),
        tube([(1430,0,670),(1680,0,612)],16),tube([(1590,0,633),(1590,0,630)],16)),"metal")
    # コブの受け: 後ろの支柱（ケージ）の間に渡す
    for k,n in((1,"front"),(-1,"rear")):
        x=-900+k*250; z=1052+k*62
        zs=1520-(-300-x)*(370/850); yb=515-(-300-x)*(10/850)
        add(f"Trim_spare_hump_bar_{n}","trim",INK,tube([(x,-yb,zs),(x,-440,z),(x,440,z),(x,yb,zs)],17),"metal")
    add("Trim_spare_hump_spine","trim",INK,tube([(-1150,0,990),(-650,0,1114)],17),"metal")
    # ---- 灯火 ----
    for k,n in((1,"L"),(-1,"R")):
        yr=lambda a,b: tuple(sorted((k*a,k*b)))
        add(f"Light_headlamp_{n}_housing","lights",INK,rbox(2128,2196,*yr(172,408),694,798,14).cut(rbox(2150,2230,*yr(184,358),704,788,10),rbox(2176,2196,*yr(372,400),724,768,6)),"plastic")
        for i,y in enumerate((228,314)):
            add(f"Light_headlamp_{n}_reflector{i+1}","lights",ALU,cone((2150,k*y,746),(2180,k*y,746),18,40).cut(cone((2158,k*y,746),(2181,k*y,746),10,36)),"metal")
            add(f"Light_headlamp_{n}_bulb{i+1}","lights","#fff3c4",ball((2166,k*y,746),12),"light")
            add(f"Light_headlamp_{n}_lens{i+1}","lights","#dfe8ff",cyl((2180,k*y,746),(2185,k*y,746),40),"lens")
            add(f"Light_headlamp_{n}_bezel{i+1}","lights",ALU,cq.Solid.makeTorus(41,6,V(2194,k*y,746),V(1,0,0)),"metal")
        add(f"Light_marker_{n}","lights","#ffb020",rbox(2176,2196,*yr(372,400),724,768,6),"light")
        add(f"Light_tail_{n}_housing","lights",INK,rbox(-2242,-2214,*yr(560,700),850,975,14),"plastic")
        add(f"Light_tail_{n}_lens","lights",RED,rbox(-2252,-2240,*yr(575,685),915,962,4),"light")
        add(f"Light_tail_{n}_turn","lights","#ffb020",rbox(-2252,-2240,*yr(575,685),862,906,4),"light")
    plate=rbox(2178,2210,-148,148,704,786,12).cut(body.nose_loft())
    add("Trim_nose_panel","trim",INK,keep(plate,"plate",2000),"plastic")
    for i,z in enumerate((716,740,764)):
        add(f"Trim_nose_bar{i+1}","trim",SKY,box(2209,2216,-132,132,z,z+10),"metal")
    # 屋根の前の補助灯4つ。屋根面に座を置き、足で横棒を浮かせ、灯体は棒の前に付ける（屋根との間は 8 mm 以上）
    roof,pad=body.main_loft(),body.main_loft(-6.0)
    BX,BZ=405,1672
    feet=[]
    for y in (-430,-140,140,430):
        feet.append(keep(cyl((BX,y,1560),(BX,y,BZ),13).cut(pad),"foot",500))
        feet.append(keep(cyl((BX,y,1560),(BX,y,1700),26).intersect(pad).cut(roof),"footpad",500))
    add("Light_roof_bar","lights",INK,fuse(tube([(BX,-430,BZ),(BX,430,BZ)],12),*feet),"metal")
    for i,y in enumerate((-330,-110,110,330)):
        can=cyl((417,y,1696),(479,y,1696),48).cut(cyl((465,y,1696),(485,y,1696),40))
        add(f"Light_aux_{i+1}_shell","lights",INK,can.fuse(box(BX,420,y-9,y+9,1665,1681)).clean(),"plastic")
        add(f"Light_aux_{i+1}_lens","lights","#fff3c4",cyl((465,y,1696),(481,y,1696),40),"lens")
    outer=body.main_loft()
    add("Light_dust_base","lights",INK,keep(rbox(-1085,-1000,-80,80,1440,1556,12).cut(outer),"dust"),"plastic")
    add("Light_dust_lens","lights",RED,box(-1096,-1083,-62,62,1508,1546),"light")
    # ---- 屋根の取入口と側面の吸気口（前が開き、後ろへ細る）----
    def sect_side(k,x,yo,z0,z1):     # 側面の吸気口の断面（外側の角を丸める）
        r=min(30,(z1-z0)/2.6); P3=lambda y,z: V(x,k*y,z); c=r*.2929
        e=[cq.Edge.makeLine(P3(690,z0),P3(yo-r,z0)),cq.Edge.makeThreePointArc(P3(yo-r,z0),P3(yo-c,z0+c),P3(yo,z0+r)),
           cq.Edge.makeLine(P3(yo,z0+r),P3(yo,z1-r)),cq.Edge.makeThreePointArc(P3(yo,z1-r),P3(yo-c,z1-c),P3(yo-r,z1)),
           cq.Edge.makeLine(P3(yo-r,z1),P3(690,z1)),cq.Edge.makeLine(P3(690,z1),P3(690,z0))]
        return cq.Wire.assembleEdges(e)
    def sect_roof(x,hw,zt):          # 屋根の取入口の断面
        r=min(36,hw*.45); c=r*.2929; y=-220; z0=1500
        P3=lambda dy,z: V(x,y+dy,z)
        e=[cq.Edge.makeLine(P3(-hw,z0),P3(hw,z0)),cq.Edge.makeLine(P3(hw,z0),P3(hw,zt-r)),cq.Edge.makeThreePointArc(P3(hw,zt-r),P3(hw-c,zt-c),P3(hw-r,zt)),
           cq.Edge.makeLine(P3(hw-r,zt),P3(-hw+r,zt)),cq.Edge.makeThreePointArc(P3(-hw+r,zt),P3(-hw+c,zt-c),P3(-hw,zt-r)),cq.Edge.makeLine(P3(-hw,zt-r),P3(-hw,z0))]
        return cq.Wire.assembleEdges(e)
    sc=cq.Solid.makeLoft([sect_roof(*q) for q in((-800,52,1540),(-600,92,1668),(-460,112,1728),(-345,122,1740))],False).cut(outer)
    mouth=rbox(-430,-300,-318,-122,1662,1718,22)
    add("Aero_roof_scoop","aero",YEL,keep(sc.cut(mouth),"scoop",2000))
    add("Aero_roof_scoop_mouth","aero",INK,rbox(-430,-422,-318,-122,1662,1718,3),"plastic")
    add("Aero_roof_scoop_lip","aero",INK,keep(rbox(-345,-335,-342,-98,1644,1740,4).cut(rbox(-360,-300,-318,-122,1662,1718,22)).cut(outer),"rooflip",500),"plastic")
    for k,n in((1,"L"),(-1,"R")):
        sc=cq.Solid.makeLoft([sect_side(k,*q) for q in((-940,772,1250,1284),(-760,838,1240,1316),(-580,882,1228,1338),(-430,906,1220,1352))],False).cut(outer)
        hole=rbox(-500,-300,*sorted((k*770,k*884)),1242,1330,30)
        add(f"Aero_side_scoop_{n}","aero",YEL,keep(sc.cut(hole),"side",3000))
        rim=rbox(-430,-418,*sorted((k*748,k*912)),1216,1356,4).cut(rbox(-470,-380,*sorted((k*770,k*884)),1242,1330,30)).cut(outer)
        add(f"Aero_side_scoop_{n}_lip","aero",INK,keep(rim,"rim",500),"plastic")
        add(f"Aero_side_scoop_{n}_back","aero",BLK,box(-506,-498,*sorted((k*770,k*884)),1242,1330).cut(outer),"plastic")
        for i,z in enumerate((1270,1302)):
            add(f"Aero_side_scoop_{n}_vane{i+1}","aero",SKY,box(-474,-446,*sorted((k*792,k*886)),z,z+9),"metal")
    # ---- 後端の格子 ----
    add("Aero_tail_grille_frame","aero",INK,rbox(-2248,-2230,-434,434,716,1022,30).cut(rbox(-2262,-2200,-392,392,752,988,20)),"plastic")
    for i in range(6):
        z=762+i*42
        add(f"Aero_tail_grille_slat{i+1}","aero",ALU,rot(box(-2242,-2214,-397,397,z,z+9),(-2228,0,z+4),(0,1,0),24),"metal")
    # ---- バンパーとけん引フック ----
    add("Aero_front_bumper","aero",INK,fuse(tube([(2085,-540,522),(2262,-380,540),(2262,380,540),(2085,540,522)],30),
        *[tube([(2085,k*360,590),(2262,k*300,540)],22) for k in (1,-1)],*[tube([(2085,k*360,590),(2085,k*540,522)],20) for k in (1,-1)]),"metal")
    add("Aero_rear_bumper","aero",INK,fuse(tube([(-2140,-640,600),(-2285,-540,600),(-2285,540,600),(-2140,640,600)],30),
        *[tube([(-2150,k*420,760),(-2285,k*440,600)],22) for k in (1,-1)]),"metal")
    for n,x,y,z in(("front_L",2274,270,540),("front_R",2274,-270,540),("rear_L",-2296,230,600),("rear_R",-2296,-230,600)):
        add(f"Trim_tow_hook_{n}","trim",RED,cq.Solid.makeTorus(34,11,V(x+(12 if x>0 else -12),y,z),V(0,1,0)),"metal")
    add("Trim_tail_exhaust_shield","trim",INK,cyl((-2244,500,1000),(-2230,500,1000),58).cut(cyl((-2260,500,1000),(-2200,500,1000),43)),"metal")
    # ---- 脱出板（ドアの下。岩よけを兼ねる）----
    for k,n in((1,"L"),(-1,"R")):
        yr=tuple(sorted((k*892,k*916)))
        ldr=rbox(-285,965,*yr,452,548,10).cut(*[cyl((-205+i*125,k*870,500),(-205+i*125,k*940,500),31) for i in range(10)])
        add(f"Trim_sand_ladder_{n}","body",SKY,ldr,"metal")
        for i,x in enumerate((-220,890)):
            add(f"Trim_ladder_bracket{i+1}_{n}","body",INK,box(x-28,x+28,*sorted((k*812,k*894)),455,490),"metal")
            add(f"Trim_ladder_pin{i+1}_{n}","body",RED,cyl((x,k*916,520),(x,k*938,520),18),"metal")
    # ---- 泥よけ ----
    for k,n in((1,"L"),(-1,"R")):
        yr=lambda a,b: tuple(sorted((k*a,k*b)))
        add(f"Aero_mudflap_F_{n}","aero",INK,box(1012,1026,*yr(892,1042),320,690),"rubber")
        add(f"Aero_mudflap_F_stay_{n}","aero",MGRY,tube([(1019,k*905,670),(1030,k*818,690)],13),"metal")
        add(f"Aero_mudflap_R_{n}","aero",INK,box(-2098,-2084,*yr(800,1036),440,660),"rubber")
        add(f"Aero_mudflap_R_stay_{n}","aero",MGRY,tube([(-2091,k*815,645),(-2091,k*690,645),(-2104,k*560,712),(-2120,k*425,748)],14),"metal")
        add(f"Aero_mudflap_stripe_{n}","aero",SKY,box(-2104,-2097,*yr(815,1022),480,510),"rubber")
    return P
