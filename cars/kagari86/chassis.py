"""床・骨格・ロールケージ・動力系"""
from base import *
import functools
FL=236      # 室内の床の高さ
DECK=452    # 荷室の床の高さ
CM="#5b5a60"; SHEET="#6c6664"
@functools.lru_cache
def inner(): return lower(18.,None,NOSE-22)
def clip(s): return s.intersect(inner())
def pzr(half,z0,z1):
    """左右対称の輪郭 (x,半幅) を上下へ伸ばす"""
    return W("XY",origin=(0,0,z0)).polyline(half+[(x,-y) for x,y in half[::-1]]).close().extrude(z1-z0).val()
def floor(add):
    fl=box(-880,600,-758,758,227,FL).cut(pzr([(-890,105),(440,105),(610,146)],200,300)); add("Floor_pan","chassis",1,SHEET,fl,"metal")
    # トンネル: 軸と排気だけなので幅208 mm。前端の160 mmだけ、クラッチの覆いと排気の入口に合わせて284 mmまで開く
    tun=lambda h,o=0:[(-h+o,218),(-h+5+o,398),(-h+26+o*.7,428-o),(h-26-o*.7,428-o),(h-5-o,398),(h-o,218)]
    w=lambda p,a,b:W("YZ",origin=(a,0,0)).polyline(p).close().extrude(b-a).val()
    lf=lambda a,p,b,q:cq.Solid.makeLoft([cq.Wire.makePolygon([V(x,*k) for k in pp],close=True) for x,pp in ((a,p),(b,q))],True)
    t=w(tun(104),-890,440).fuse(lf(440,tun(104),600,tun(142))).cut(w(tun(104,5),-900,440)).cut(lf(439.9,tun(104,5),600.1,tun(142,5))).cut(box(-108,-62,-46,-14,405,440)); add("Center_tunnel","chassis",1,"#4c4746",t,"plastic")
    fw=clip(box(596,606,-810,810,225,815)); add("Firewall","chassis",1,SHEET,fw.cut(cyl((590,0,CZ),(610,0,CZ),96)).cut(cyl((590,106,256),(610,106,256),38)).cut(cyl((590,-290,468),(610,-290,468),20)),"metal")
    toe=prism_y([(596,235),(596,430),(590,430),(480,240),(480,235)],-700,-146); add("Toe_board_R","chassis",1,SHEET,toe,"metal"); add("Toe_board_L","chassis",1,SHEET,mir(toe),"metal")
    ar=[cyl((XR,s*540,AZ),(XR,s*1000,AZ),ARCH+18) for s in (1,-1)]
    dk=clip(box(-1870,-888,-800,800,DECK-10,DECK)); st=clip(box(-896,-888,-800,800,222,DECK))
    for a in ar: dk=dk.cut(a); st=st.cut(a)
    for s in (1,-1): dk=dk.cut(cyl((XR+75,s*478,460),(XR+75,s*478,490),62))     # ダンパーが通る穴
    add("Rear_deck","chassis",1,SHEET,dk,"metal"); add("Rear_step_wall","chassis",1,SHEET,st.cut(box(-900,-880,-120,120,200,420)),"metal")
    for s,t in ((1,"L"),(-1,"R")):
        add("Sill_box_"+t,"chassis",1,CM,clip(box(-850,850,s*700,s*800,FL,328)),"metal")
        for x,n in ((XF,"front"),(XR,"rear")):
            R1=ARCH+13; y0=446 if n=="front" else 598
            cc=lambda r,a,b:cyl((x,s*a,AZ),(x,s*b,AZ),r)
            tb=cc(R1+5,y0,1000).cut(cc(R1,y0-5,1010)).cut(box(x-500,x+500,s*300,s*1000,0,250))
            tb=tb.fuse(cc(R1+3,y0,y0+5).cut(box(x-500,x+500,s*300,s*1000,0,476 if n=="front" else DECK-14)))      # 内壁は腕より上だけ
            if n=="front": tb=tb.cut(box(x-150,x+150,s*300,s*(y0+8),300,712))      # ばねと上腕が通る窓
            tb=tb.intersect(inner()); v=[q for q in tb.Solids() if q.Volume()>2e4]; tb=v[0] if len(v)==1 else comp(*v)
            add(f"Wheel_tub_{n}_{t}","chassis",1,"#3c3a3d",tb,"plastic")
        add("Front_rail_"+t,"chassis",2,CM,fuse(box(606,1800,s*318,s*372,395,475),box(600,900,s*318,s*372,300,475)),"metal")
        add("Rear_rail_"+t,"chassis",2,CM,fuse(box(-1752,-896,s*400,s*458,372,440),*[box(XR+e*150-22,XR+e*150+22,s*450,s*492,396,438) for e in (1,-1)]),"metal")
        # 前には駆動軸がないので、ダンパーを車軸の真上に立てる
        tw=fuse(cone((XF,s*438,640),(XF,s*428,702),80,64),box(XF-70,XF+70,s*330,s*400,470,650),box(XF-135,XF+196,s*365,s*446,440,474)).cut(cyl((XF,s*520,300),(XF,s*430,690),56)); add("Damper_tower_front_"+t,"chassis",2,CM,tw,"metal")
        add("Damper_tower_rear_"+t,"chassis",2,CM,cone((XR+75,s*472,DECK+1),(XR+75,s*457,712),86,66).cut(cone((XR+75,s*470,DECK-1),(XR+75,s*457,704),80,60)),"metal")
    add("Front_crossmember","chassis",2,CM,fuse(box(1740,1800,-430,430,250,300),box(1740,1800,-430,-360,290,560),box(1740,1800,360,430,290,560),box(1740,1800,-430,430,545,565)),"metal")
    add("Front_subframe","chassis",2,CM,fuse(box(1130,1180,-311,311,196,234),box(1420,1470,-311,311,205,250),box(1130,1470,266,311,196,250),box(1130,1470,-311,-266,196,250)),"metal")
    add("Rear_subframe","chassis",2,CM,fuse(box(-1470,-1420,-311,311,190,232),box(-1180,-1130,-311,311,190,232),box(-1470,-1130,266,311,190,250),box(-1470,-1130,-311,-266,190,250)),"metal")
    # 機関の下の守り板。前の横骨の下から機関の後ろまで。枯れ枝や落石を受け、油の抜き口と風の抜け穴を残す
    a=prism_y([(1118,190),(1476,190),(1750,244),(1750,249.5),(1475,195.5),(1118,195.5)],-292,292); b=box(700,1119,-326,326,190,195.5,24,"|Z")
    hol=[box(x-9,x+9,s*70,s*230,150,260,8,"|Z") for x in (780,850,920,990,1060,1230,1290,1350) for s in (1,-1)]+[cyl((880,0,180),(880,0,200),34)]
    add("Skid_plate","chassis",2,"#a3a1a0",a.fuse(b).cut(*hol),"metal"); add("Skid_plate_hangers","chassis",2,CM,comp(*[fuse(box(712,748,s*320,s*325,195.5,299.5),box(712,748,s*320,s*350,294.5,299.5)) for s in (1,-1)]),"metal")
# ---- ロールケージ。目の前は黒、背中側は金 ----
HX=-835
def cage(add):
    F="#3a383c"; G="#c9ab70"; r=20
    add("Cage_main_hoop","cage",3,G,tube([(HX,650,FL),(HX,650,860),(HX,545,Zc(1222)),(HX,-545,Zc(1222)),(HX,-650,860),(HX,-650,FL)],22,80),"metal")
    for s,t in ((1,"L"),(-1,"R")):
        add("Cage_side_hoop_"+t,"cage",3,F,tube([(300,s*712,334),(283,s*679,812),(-60,s*545,Zc(1196)),(HX,s*545,Zc(1222))],r,90),"metal")
        add("Cage_door_bar_up_"+t,"cage",3,F,tube([(HX,s*650,330),(-260,s*690,555),(286,s*692,755)],17,300),"metal")
        add("Cage_door_bar_down_"+t,"cage",3,F,tube([(HX,s*650,760),(-260,s*690,545),(292,s*700,372)],17,300),"metal")
        add("Cage_rear_stay_"+t,"cage",3,G,tube([(HX,s*535,Zc(1205)),(-1560,s*480,DECK+4)],r).cut(box(-1700,-1450,-600,600,DECK-60,DECK+7)),"metal")
        add("Cage_roof_diagonal_"+t,"cage",3,F,tube([(-75,s*520,Zc(1205)),(HX,-s*510,Zc(1226))],15),"metal")
        add("Cage_rear_diagonal_"+t,"cage",3,G,tube([(HX,s*640,300+(s<0)*0),(HX,0,735)],17),"metal")
        q=[V(-80,s*547,Zc(1172)),V(-200,s*545,Zc(1200)),V(14,s*577,Zc(1110))]; nn=(q[1]-q[0]).cross(q[2]-q[0]).normalized()*6; g=cq.Solid.extrudeLinear(cq.Wire.makePolygon(q,close=True),[],nn); g=g if g.Volume()>0 else cq.Solid(g.wrapped.Reversed()); add("Cage_gusset_A_"+t,"cage",3,F,g,"metal")
        add("Cage_foot_front_"+t,"cage",3,F,box(245,355,*sorted((s*701,s*775)),328,334),"metal")       # 前の足は側梁の上に立てる
        add("Cage_foot_main_"+t,"cage",3,F,box(HX-52,HX+55,s*650-45,s*650+45,FL,FL+6),"metal")
        add("Cage_foot_rear_"+t,"cage",3,G,box(-1625,-1505,s*480-50,s*480+50,DECK,DECK+7),"metal")
    add("Cage_front_header","cage",3,F,tube([(-60,-545,Zc(1196)),(-60,545,Zc(1196))],r),"metal")
    add("Cage_dash_bar","cage",3,F,tube([(286,-692,690),(286,692,690)],17),"metal")
    add("Cage_harness_bar","cage",3,G,tube([(HX,-650,735),(HX,650,735)],r),"metal")
    add("Cage_hoop_diagonal","cage",3,G,tube([(HX,-636,788),(HX,480,Zc(1215))],17),"metal")
def cooling(add):
    A="#a3a1a0"
    core=box(1755,1785,-312,312,300,545)
    for i in range(17): core=core.cut(box(1782,1790,-302,302,306+i*14,312+i*14))
    add("Radiator_core","chassis",4,"#3b3b40",core,"metal"); add("Radiator_fan_shroud","chassis",4,"#232226",box(1715,1738,-308,308,310,540).cut(cyl((1700,0,510),(1745,0,510),23)).cut(cyl((1700,-280,337),(1745,-280,337),27)).cut(cyl((1700,-155,425),(1740,-155,425),100)).cut(cyl((1700,155,425),(1740,155,425),100)),"plastic")
    fans=[]
    for y in (-155,155):
        fans.append(cyl((1718,y,425),(1736,y,425),30)); fans+=[rot(box(1724,1730,y-14,y+14,450,520),(1727,y,425),(1,0,0),a*60) for a in range(6)]
    add("Radiator_fans","chassis",4,A,comp(*fans),"plastic")
    add("Coolant_hoses","chassis",4,"#262529",comp(tube([(1754,0,510),(1520,20,520),(1300,64,566),(1211,64,566)],18,70),tube([(1754,-280,335),(1500,-250,400),(1290,-92,452),(1211,-92,452)],18,60)),"rubber")
    add("Damper_tower_brace","chassis",4,GOLD,tube([(XF,-428,702),(XF,-330,690),(XF,330,690),(XF,428,702)],12,60),"metal")
    add("Battery","chassis",4,"#2b2a2e",fuse(box(-874,-730,232,452,FL+6,FL+146,8,"|Z"),box(-840,-822,250,268,FL+146,FL+160),box(-780,-762,416,434,FL+146,FL+160)),"plastic"); add("Battery_clamp","chassis",4,GOLD,fuse(box(-812,-792,224,460,FL+146.5,FL+152),box(-812,-792,224,230,FL,FL+150),box(-812,-792,454,460,FL,FL+150)),"metal")
    add("Brake_reservoirs","chassis",4,"#e8dfc4",comp(*[fuse(cyl((650,y,640),(650,y,700),24),cyl((650,y,700),(650,y,712),17)) for y in (-250,-185)]),"plastic"); add("Brake_reservoir_bracket","chassis",4,CM,fuse(box(606,690,-285,-150,632,639.5),box(606,612,-285,-150,600,639)),"metal")
    add("Engine_dry_sump_tank","chassis",4,A,fuse(cyl((700,-440,262),(700,-440,442),56),cyl((700,-440,442),(700,-440,460),30),box(606,660,-470,-410,290,305),box(606,660,-470,-410,395,410)),"metal")
    add("Oil_lines","chassis",4,"#262529",comp(tube([(745,-410,290),(860,-300,280),(1000,-220,290),(1080,-187.5,300)],10,40),tube([(720,-430,455),(740,-400,500),(800,-296,500),(850,-240,420),(850,-160,420)],10,40)),"rubber")
    # 検収での手直し（親）: 燃料タンクに食い込み、スペアの下で使えない点検口を外した。変速機は車の下から降ろす
    #    add("Transaxle_hatch","chassis",4,GOLD,fuse(box(-1236,-1064,-150,150,DECK+.5,DECK+4,14,"|Z"),*[cyl((x,y,DECK+4),(x,y,DECK+9),9) for x in (-1220,-1080) for y in (-134,0,134)]),"metal")
    sh=box(609,613,-250,250,470,700,40,"|X").cut(cyl((600,-290,468),(620,-290,468),24)); add("Firewall_heat_shield","chassis",4,GOLD,fuse(sh.cut(*[box(611.5,616,-215+i*54,-207+i*54,490,680) for i in range(9)]),*[cyl((606,y,z),(609,y,z),8) for y in (-220,220) for z in (500,670)]),"metal")
    add("Firewall_grommets","chassis",4,"#151416",comp(*[cyl((606,y,z),(613,y,z),r) for y,z,r in ((330,600,24),(395,600,16),(-430,620,18),(-500,560,18))]),"rubber")
    add("Loom_engine","chassis",4,"#151416",comp(tube([(613,330,600),(660,330,610),(690,250,640),(715,60,664),(1150,8,664)],8,40),tube([(613,395,600),(680,395,596),(900,392,500),(1560,394,500),(1740,300,560)],7,50)),"rubber")
    pl8=lambda x0,x1,y0,y1:fuse(box(x0,x1,y0,y1,FL+.3,FL+4,10,"|Z"),*[box(x0+12+i*22,x0+18+i*22,y0+14,y1-14,FL+4,FL+7) for i in range(int((x1-x0-20)/22))])
    add("Floor_heel_plate","chassis",4,"#8f8b86",pl8(150,420,-520,-230),"metal"); add("Floor_mat_R","chassis",4,"#262428",pl8(-160,140,-600,-180),"rubber"); add("Floor_mat_L","chassis",4,"#262428",pl8(60,400,190,600),"rubber")
