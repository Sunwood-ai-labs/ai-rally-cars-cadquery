"""動力の部品（group=drive）: 直4ターボ → 前向きの変速機 → 中央差動 → 前後の推進軸 → 差動 → 駆動軸"""
from geom import *

def D(n,col,shape,mat="metal",stage=2): return P_(n,"drive",stage,col,shape,mat)

def disc_x(x0,x1,y,z,r): return cyl((x0,y,z),(x1,y,z),r)

def engine():
    P=[]; y=ENG_Y
    # 下から: 油受け、クランク室とシリンダー、頭部、カムカバー
    P.append(D("Engine_sump",DGRY,xzprism([(-1280,400),(-960,400),(-920,480),(-1320,480)],y-125,y+125)))
    blk=rbox(-1330,-920,y-150,y+150,478,720,28)
    for i in range(4):      # 側面のシリンダーのふくらみ
        x=-1275+i*102
        blk=blk.fuse(cyl((x,y,560),(x,y,716),48).fuse(box(x-30,x+30,y-168,y+168,500,540)))
    P.append(D("Engine_block",MGRY,blk.clean()))
    P.append(D("Engine_head",ALU,rbox(-1320,-930,y-135,y+135,718,832,16)))
    cam=rbox(-1315,-935,y-112,y+112,830,902,30)
    cam=cam.fuse(*[box(-1300,-950,y+k-9,y+k+9,895,912) for k in (-60,60)]).clean()
    P.append(D("Engine_cam_cover",RED,cam,"gloss"))
    P.append(D("Engine_oil_cap",INK,cyl((-990,y+65,900),(-990,y+65,934),28),"plastic"))
    for i in range(4):
        x=-1275+i*102
        P.append(D(f"Engine_coil_{i+1}",INK,rbox(x-22,x+22,y-24,y+24,906,942,8),"plastic"))
        # 吸気（右側）と排気（左側）の枝管
        P.append(D(f"Engine_intake_runner_{i+1}",SKY,bent([(x,y-130,775),(x,y-205,830),(x,y-285,835)],26)))
        P.append(D(f"Engine_exhaust_runner_{i+1}",COP,bent([(x,y+128,770),(x,y+205,752),(x-40,y+240,700)],23)))
    P.append(D("Engine_intake_plenum",SKY,rbox(-1325,-925,y-365,y-260,790,892,45)))
    P.append(D("Engine_exhaust_collector",COP,fuse(tube([(-965,y+240,700),(-1360,y+240,700),(-1400,y+240,760)],38))))
    # 後端（X 小の側）の補機: 滑車、発電機、ベルト
    P.append(D("Engine_pulley_crank",INK,disc_x(-1362,-1330,y,545,78)))
    P.append(D("Engine_pulley_water",ALU,disc_x(-1358,-1330,y-40,700,48)))
    P.append(D("Engine_alternator",ALU,disc_x(-1330,-1250,y+205,595,62).fuse(disc_x(-1360,-1330,y+205,595,34),box(-1310,-1270,y+145,y+200,575,615)).clean()))
    belt=fuse(tube([(-1356,y-72,545),(-1356,y-84,700),(-1356,y-40,746),(-1356,y+30,720),(-1356,y+205,633),(-1356,y+200,563),(-1356,y+40,478),(-1356,y-72,545)],9))
    P.append(D("Engine_belt",BLK,belt,"rubber"))
    P.append(D("Engine_oil_filter",BLK,cyl((-1010,y-148,564),(-1010,y-215,564),42),"plastic"))
    P.append(D("Engine_bellhousing",DGRY,cone((-920,y-8,560),(-862,y-8,560),148,118)))
    # 過給機（左後ろの上）と排気
    tx,ty,tz=-1425,y+240,790
    snail=cq.Solid.makeTorus(52,32,V(tx,ty,tz),V(1,0,0)).fuse(cyl((tx-40,ty,tz),(tx+42,ty,tz),50),cyl((tx-30,ty,tz),(tx+55,ty,tz),24)).clean()
    P.append(D("Engine_turbo",DGRY,snail))
    P.append(D("Engine_exhaust_pipe",COP,bent([(tx-20,ty,tz+55),(-1490,420,990),(-1570,500,1088),(-1690,535,1092),(-1808,500,1005)],34)))
    P.append(D("Engine_muffler",DGRY,fuse(cyl((-2010,500,1000),(-1830,500,1000),60),cone((-1830,500,1000),(-1798,500,1000),60,34),cone((-2040,500,1000),(-2010,500,1000),34,60))))
    P.append(D("Engine_tailpipe",ALU,cyl((-2292,500,1000),(-2030,500,1000),40).cut(cyl((-2300,500,1000),(-2250,500,1000),30))))
    # 吸気: 屋根の取入口 → 吸気箱（右の側面の上）→ 導管 → 過給機 → 吸気だまり
    P.append(D("Engine_air_filter",INK,fuse(rbox(-960,-720,-640,-515,1050,1190,40),cyl((-960,-578,1120),(-985,-578,1120),48)),"plastic"))
    P.append(D("Engine_duct_snorkel",INK,bent([(-545,-240,1628),(-546,-250,1548),(-562,-350,1496),(-582,-490,1494),(-600,-574,1466),(-622,-606,1420),(-700,-608,1338),(-790,-598,1268),(-840,-578,1192)],44),"rubber",9))
    P.append(D("Engine_duct_intake",INK,bent([(-962,-578,1112),(-1090,-600,1095),(-1235,-585,1088),(-1420,-300,1078),(-1545,-20,940),(-1600,240,842),(-1522,ty,tz+5),(-1478,ty,tz+5)],42),"rubber"))
    P.append(D("Engine_duct_boost",SKY,bent([(tx,ty-60,tz-45),(-1468,190,645),(-1470,-60,655),(-1412,-190,765),(-1325,-212,830)],34),"metal"))
    return P

def yoke(n,x,z,ax=1,y=PROP_Y):
    """継手: 両側の二股と十字軸"""
    s=fuse(cyl((x-34,y,z),(x-16,y,z),40),cyl((x+16,y,z),(x+34,y,z),40),
           *[box(x-20,x+4,y+k-8,y+k+8,z-18,z+18) for k in (-30,30)],
           *[box(x-4,x+20,y-18,y+18,z+k-8,z+k+8) for k in (-30,30)],
           cyl((x,y-36,z),(x,y+36,z),9),cyl((x,y,z-36),(x,y,z+36),9))
    return D(n,RED,s)

def transmission():
    P=[]
    # 変速機: 機関の前（燃料タンクの下、トンネルの中）
    gb=fuse(cone((-864,85,560),(-700,70,545),112,100),cone((-700,70,545),(-470,45,525),100,82),
            *[cyl((x,72,550) if x<-600 else (x,55,536),(x+14,72,550) if x<-600 else (x+14,55,536),112 if x<-600 else 98) for x in (-820,-730,-620,-540)])
    P.append(D("Gearbox_case",ALU,gb))
    P.append(D("Gearbox_selector_tower",DGRY,rbox(-640,-520,35,105,600,662,10)))
    # 中央の差動装置と下ろし歯車（客室の後ろ端、座席の間）
    tc=fuse(rbox(-474,-276,-160,120,400,610,55),cyl((-462,45,525),(-500,45,525),84),
            cyl((-276,PROP_Y,460),(-258,PROP_Y,460),55),cyl((-492,PROP_Y,460),(-474,PROP_Y,460),55))
    P.append(D("Transfer_case",MGRY,tc))
    P.append(D("Transfer_diff_dome",DGRY,cone((-276,20,525),(-226,20,525),92,40)))
    # 推進軸（前は2本＋中間軸受、後ろは1本）
    P.append(yoke("Prop_joint_front_0",-224,460))
    P.append(D("Prop_front_1",ALU,cyl((-192,PROP_Y,460),(560,PROP_Y,463),30)))
    P.append(yoke("Prop_joint_front_1",593,463))
    brg=cyl((530,PROP_Y,463),(558,PROP_Y,463),56).cut(cyl((520,PROP_Y,463),(570,PROP_Y,463),31)).fuse(box(530,558,PROP_Y-70,PROP_Y+70,436,450)).clean()
    P.append(D("Prop_bearing_center",INK,brg))
    P.append(D("Prop_front_2",ALU,cyl((625,PROP_Y,463),(1362,PROP_Y,468),30)))
    P.append(yoke("Prop_joint_front_2",1395,469))
    P.append(yoke("Prop_joint_rear_0",-525,460))
    P.append(D("Prop_rear",ALU,cyl((-1388,PROP_Y,469),(-557,PROP_Y,461),31)))
    P.append(yoke("Prop_joint_rear_1",-1420,470))
    return P

def diffs():
    P=[]
    for n,x,d in (("front",XF,-1),("rear",XR,1)):      # d = 入力軸が向く X の向き
        h=fuse(ball((x,0,470),112),cyl((x,-170,470),(x,170,470),80),
               cyl((x,PROP_Y,470),(x+d*112,PROP_Y,470),52),box(min(x,x+d*60),max(x,x+d*60),PROP_Y-30,30,420,520),
               cyl((x+d*104,PROP_Y,470),(x+d*120,PROP_Y,470),58),
               cyl((x,-186,470),(x,-166,470),66),cyl((x,166,470),(x,186,470),66))
        P.append(D("Diff_"+n,DGRY,h))
        ribs=fuse(*[cyl((x-d*(100+i*4),0,470),(x-d*(108+i*4),0,470),88-i*24) for i in range(3)])
        P.append(D(f"Diff_{n}_cover",ALU,ribs))
    return P

def half_shafts():
    P=[]
    for n,x,s in (("FL",XF,1),("FR",XF,-1),("RL",XR,1),("RR",XR,-1)):
        pt=lambda y: (x,s*y,470)
        shaft=fuse(cyl(pt(228),pt(790),27),ball(pt(224),52),cyl(pt(180),pt(224),40),
                   ball(pt(786),50),cyl(pt(786),pt(854),34))
        P.append(D("Halfshaft_"+n,ALU,shaft,stage=3))
        boot=fuse(cone(pt(268),pt(286),50,36),cone(pt(286),pt(304),46,34),cone(pt(304),pt(322),42,30)).cut(cyl(pt(228),pt(340),27))
        P.append(D(f"Halfshaft_{n}_boot",BLK,boot,"rubber",stage=3))
    return P

def build(): return engine()+transmission()+diffs()+half_shafts()
