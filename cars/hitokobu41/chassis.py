"""骨格・床・トンネル・隔壁・タンク・冷却・保護板・操舵装置"""
from geom import *
import body

def rails_front(k): return [(960,k*700,465),(1062,k*440,570),(1350,k*420,615),(1800,k*420,575),(2085,k*360,590)]
def rails_rear(k):  return [(-340,k*700,465),(-920,k*700,465),(-1130,k*450,700),(-1900,k*450,700),(-2150,k*420,760)]

def build():
    P=[]
    def add(n,col,shape,mat="metal",stage=1,group="chassis",env=True):
        if env: shape=clear(shape,n)
        P.append(P_(n,group,stage,col,shape,mat))
    # ---- 床と中央 ----
    floor=xyprism([(-334,-790),(700,-790),(900,-745),(1012,-690),(1012,690),(900,745),(700,790),(-334,790)],420,446).cut(box(-400,1100,-186,186,400,480))
    add("Chassis_mid_floor",MGRY,floor)
    prof=[(-334,424),(-334,678),(-225,678),(-150,578),(1040,562),(1040,424)]
    inner=[(-345,400),(-345,662),(-232,662),(-157,562),(1050,546),(1050,400)]
    assert prof==TUNNEL
    tun=xzprism(prof,-202,202).cut(xzprism(inner,-184,184))
    add("Chassis_mid_tunnel",DGRY,tun,"plastic")
    add("Chassis_mid_tunnel_hatch",MGRY,rbox(470,760,-120,120,560,576,6).cut(*[cyl((x,y,540),(x,y,600),10) for x in (495,735) for y in (-95,95)]))
    add("Chassis_mid_tunnel_hatch_beads",ALU,fuse(*[cyl((500,y,575),(730,y,575),7) for y in (-55,0,55)]).cut(box(470,760,-120,120,560,576)),"metal")
    bh=body.main_loft(body.T).intersect(box(BULK_X,-334,-1100,1100,424,1900)).cut(box(-400,-300,-188,188,300,680),*[cyl((-400,k*515,1501),(-300,k*515,1501),34) for k in (1,-1)])
    add("Chassis_mid_bulkhead",DGRY,bh,"plastic",2)
    inner=body.main_loft(body.T)
    fw=box(1008,1017,-690,690,446,960).intersect(inner).cut(box(990,1030,-206,206,400,644),cyl((990,420,775),(1030,420,759),30))
    add("Chassis_mid_firewall",DGRY,keep(fw,"fw",5000),"plastic",2)
    for i,z in enumerate((720,930)):
        add(f"Chassis_mid_firewall_rib{i+1}",INK,keep(box(1001,1008,-660,660,z,z+18).cut(box(990,1030,-206,206,400,900) if z<700 else box(990,1030,378,462,818,902)),"rib",100),"metal",2)
    add("Chassis_mid_bulkhead_hatch",MGRY,rbox(-332,-322,-180,180,740,1010,4).cut(box(-340,-310,-60,60,700,830)),"metal",2)
    add("Chassis_mid_bulkhead_hatch_bolts",INK,fuse(*[cyl((-324,y,z),(-316,y,z),12) for y in (-150,150) for z in (770,980)]),"metal",2)
    for i,z in enumerate((1250,1350)):
        add(f"Chassis_mid_bulkhead_rib{i+1}",INK,box(-334,-326,-560,560,z,z+24),"metal",2)
    for k,n in((1,"L"),(-1,"R")):
        add("Chassis_mid_rail_"+n,INK,tube([(-340,k*700,465),(960,k*700,465)],30))
        add("Chassis_mid_sill_"+n,INK,tube([(-960,k*766,468),(900,k*766,468)],22))
        for i,x in enumerate((-300,330,900)):
            # 後ろの1本は主輪の足がレールと敷居の間を通るので、足の途中からレールの前寄りへ下ろす斜めの補強にする
            add(f"Chassis_mid_outrigger{i+1}_{n}",INK,cyl((-120,k*700,465),(-300,k*740,590),20) if i==0 else cyl((x,k*700,465),(x,k*766,468),20))
    for i,x in enumerate((-300,330,940)):
        for k,n in((1,"L"),(-1,"R")):
            add(f"Chassis_mid_cross{i+1}_{n}",INK,cyl((x,k*196,436),(x,k*700,452),18))
    # ---- 前後の骨格 ----
    for k,n in((1,"L"),(-1,"R")):
        side=(lambda q:q) if k>0 else mir
        add("Chassis_front_rail_"+n,INK,side(tube(rails_front(1),30)))
        add("Chassis_rear_rail_"+n,INK,side(tube(rails_rear(1),30)))
    add("Chassis_front_crossmember_nose",INK,tube([(2085,-360,600),(2085,360,600)],24))
    add("Chassis_rear_crossmember_tail",INK,tube([(-2150,-420,760),(-2150,420,760)],28))
    # 中央は機関の油受け・ベルハウジング・推進軸の下をくぐる1本（以前は左右に分かれて端が浮いていた）
    add("Chassis_rear_crossmember_mid",INK,sweep_tube([(-920,-700,465),(-920,-225,452),(-920,-180,384),(-920,240,384),(-920,285,452),(-920,700,465)],24))
    for X,tag in((XF,"front"),(XR,"rear")):
        for k,n in((1,"L"),(-1,"R")):
            z=610 if X>0 else 700; y=420 if X>0 else 450
            # 腕の付け根へ下ろす支柱
            top=lambda dx: X+90 if X>0 and dx>0 else X+dx      # 前の前側の支柱は、操舵の箱を避けて後ろ上へ
            # 下の支柱は上腕の付け根の軸（X±208、|y| 385）を避ける。前の前側だけは内側へ、ほかは前後へ 28 mm 張り出す
            knee=lambda dx: (X+140,k*315,510) if X>0 and dx>0 else (X+dx*238/210,k*(345+(y-345)*120/(z-385)),505)
            lower=fuse(*[tube([(top(dx),k*y,z),knee(dx),(X+dx,k*345,385)],24) for dx in (-210,210)])
            upper=fuse(*[tube([(top(dx),k*y,z),(X+dx,k*385,505)],22) for dx in (-170,170)])
            add(f"Chassis_{tag}_pickup_{n}",INK,fuse(lower,upper))
            # ダンパー塔
            # 左側を直接結合すると柱が1本抜けるので、右側を作って鏡写しにする
            tw=fuse(*[tube([(X+e*130,-y,z),(X+e*190,-540,z+40),(X+e*190,-540,900),(X+e*190,-502,1000)],22) for e in (-1,1)],  # 柱はばねと内壁の外
                    tube([(X-190,-502,1000),(X+190,-502,1000)],22),
                    tube([(X-190,-540,885),(X-155,-502,885),(X+155,-502,885),(X+190,-540,885)],16),tube([(X-155,-502,885),(X+190,-502,1000)],16),  # 筋交いはばねより上
                    *[cyl((X+dx*1.2,-500,1000),(X+dx*1.2,-568,1000),18) for dx in (-100,100)])
            if k>0: tw=mir(tw)
            add(f"Chassis_{tag}_tower_{n}",SKY,tw)
        # 差動装置の受け: 左右に渡す棒2本と耳
        d=-1 if X>0 else 1
        bars=fuse(*[tube([(X+dx,-345,380),(X+dx,345,380)],20) for dx in (-150,150)],
                  *[box(X+min(dx,dx*.45),X+max(dx,dx*.45),k*90-14,k*90+14,362,400) for dx in (-150,150) for k in (-1,1)])
        add(f"Chassis_{tag}_diffmount",INK,bars)
    add("Chassis_front_crossmember_cab",INK,tube([(1062,-440,570),(1062,440,570)],24))
    # ---- 保護板（腹下 330 mm 以上）----
    slot=lambda x,y,z0,z1: fuse(box(x,x+110,y-26,y+26,z0,z1),cyl((x,y,z0),(x,y,z1),26),cyl((x+110,y,z0),(x+110,y,z1),26))
    skid=fuse(box(-920,1040,-300,300,344,356),*[box(-920,1040,*sorted((k*288,k*300)),350,420) for k in (1,-1)])
    skid=skid.cut(*[slot(-830+i*205,y,320,380) for i in range(9) for y in (-190,-60,70,190)])
    add("Chassis_skid_mid",ALU,skid)
    prof=[(1040,344),(1760,338),(2112,556),(2112,570),(1756,352),(1040,358)]
    add("Chassis_skid_front",ALU,fuse(xzprism(prof,-285,285),*[box(1040,1330,*sorted((k*273,k*285)),352,372) for k in (1,-1)]).cut(*[slot(x,y,300,520) for x in (1110,1320,1530) for y in (-170,0,170)]))
    prof=[(-920,344),(-1760,338),(-2190,620),(-2190,634),(-1756,352),(-920,358)]
    add("Chassis_skid_rear",ALU,xzprism(prof,-285,285).cut(*[slot(x,y,300,520) for x in (-1140,-1350,-1560) for y in (-170,0,170)]))
    for i,y in enumerate((-640,-440,440,640)):
        add(f"Chassis_mid_floor_rib{i+1}",INK,box(-320,900,y-20,y+20,408,420))
    for k,n in((1,"L"),(-1,"R")):     # 保護板を吊る金具
        add(f"Chassis_skid_hanger_f_{n}",INK,tube([(2085,k*260,590),(2085,k*260,548)],14))
        add(f"Chassis_skid_hanger_r_{n}",INK,tube([(-2150,k*260,760),(-2162,k*260,608)],14))
    # ---- 操舵 ----
    add("Rack_front",DGRY,fuse(cyl((1790,-430,515),(1790,430,515),30),cyl((1790,230,515),(1790,320,515),44),
        *[cone((1790,k*430,515),(1790,k*455,515),30,18) for k in (-1,1)],
        *[cyl((1790,k*420,515),(1790,k*420,572),18) for k in (-1,1)]),stage=3)      # レールの下に締め金で吊る
    # ---- 燃料と水と道具 ----
    tank=rbox(-852,-356,-640,640,446,975,60).cut(box(-900,-300,-202,202,300,690),cyl((-356,0,900),(-300,0,900),1))
    add("Tank_fuel",ALU,tank,"metal",2)
    for i,x in enumerate((-760,-470)):
        st=box(x,x+50,-654,654,690,989).cut(box(x-1,x+51,-640,640,600,975))
        add(f"Tank_fuel_strap{i+1}",RED,st,"fabric",2,env=False)
    add("Tank_fuel_filler",INK,bent([(-600,590,940),(-600,690,1040),(-600,790,1128),(-600,878,1140)],30),"rubber",2,env=False)
    add("Tank_fuel_flange",INK,cyl((-600,872,1140),(-600,892,1140),62).cut(cyl((-600,860,1140),(-600,900,1140),34)),"plastic",2,env=False)
    add("Tank_fuel_cap",RED,fuse(cyl((-600,876,1140),(-600,896,1140),36),box(-632,-568,894,902,1132,1148)),"metal",2,env=False)
    rail_gap=tube(rails_rear(1)[:4],34)      # 後ろの骨格レール（半径30）が通る切り欠き
    add("Tank_water",SKY,keep(rbox(-985,-520,-812,-662,500,800,45).cut(mir(rail_gap)),"water",5000),"plastic",2)
    add("Tank_water_cap",INK,cyl((-600,-737,800),(-600,-737,824),32),"plastic",2)
    add("Tool_box",DGRY,keep(rbox(-990,-380,662,812,500,770,20).cut(rail_gap),"toolbox",5000),"metal",2)
    add("Tool_box_lid",SKY,box(-978,-392,672,814,770,790).fuse(box(-720,-650,810,824,700,776)).clean(),"metal",2)
    add("Tool_jack",RED,fuse(cyl((-480,-740,560),(-390,-740,560),42),box(-505,-365,-790,-690,500,522),cyl((-435,-740,560),(-435,-740,740),20)),"metal",2)
    add("Battery",INK,rbox(1842,1958,-150,150,494,556,10),"plastic",2)
    add("Battery_terminal",RED,fuse(*[cyl((1900,y,554),(1900,y,570),14) for y in (-100,100)]),"metal",2)
    add("Chassis_front_battery_tray",MGRY,fuse(box(1836,1964,-168,168,482,494),tube([(1900,-415,575),(1900,-168,488)],12),tube([(1900,415,575),(1900,168,488)],12)))
    for k,n in((1,"L"),(-1,"R")):     # 側面の荷台
        add(f"Chassis_mid_bay_{n}",MGRY,box(-995,-370,*sorted((k*655,k*812)),484,500),stage=1)
    # ---- 冷却（後ろに寝かせた水冷器、吸った空気は後ろへ抜く）----
    tilt=lambda s: rot(s,(-1930,0,940),(0,1,0),-18)
    core=box(-1960,-1905,-390,390,790,1090)
    add("Cool_radiator_core","#5b626c",tilt(core.cut(*[box(-1975,-1890,y,y+7,806,1074) for y in range(-372,373,31)])),stage=2)
    # 熱水の管はタンクの前面から出る差し口につなぐ（以前は管の端がタンクの手前 7 mm で浮いていた）
    add("Cool_radiator_tanks",ALU,fuse(tilt(fuse(rbox(-1970,-1895,-440,-388,780,1100,14),rbox(-1970,-1895,388,440,780,1100,14))),cyl((-1930,412,1040),(-1893,412,1040),22)),stage=2)
    for k,n in((1,"L"),(-1,"R")):
        f=cyl((-2000,k*195,940),(-1962,k*195,940),148).cut(cyl((-2010,k*195,940),(-1950,k*195,940),132))
        f=f.fuse(cyl((-1996,k*195,940),(-1962,k*195,940),34),*[rot(box(-1984,-1976,k*195-18,k*195+18,940,1078),(0,k*195,940),(1,0,0),a*72) for a in range(5)])
        add("Cool_fan_"+n,INK,tilt(f.clean()),"plastic",2)
        add("Cool_radiator_stay_"+n,INK,tube([(-1880,k*450,700),(-1900,k*412,790)],18),stage=2)
        # 吸気ダクトは水冷器の芯の前面まで届かせ、面に沿って切る（以前は手前 79 mm で終わっていた）
        add("Cool_duct_"+n,DGRY,bent([(-640,k*775,1190),(-960,k*735,1200),(-1270,k*640,1195),(-1630,k*370,1165),(-1960,k*285,1025)],55).cut(tilt(box(-2200,-1905,*sorted((k*150,k*420)),700,1300))),"plastic",9)
    add("Cool_pipe_hot",RED,bent([(-1336,170,780),(-1420,180,852),(-1520,192,930),(-1650,280,955),(-1780,390,1000),(-1900,412,1040)],30),"rubber",2)
    add("Cool_pipe_cold",SKY,bent([(-1322,-45,582),(-1390,-120,575),(-1482,-238,615),(-1620,-320,720),(-1770,-400,790),(-1870,-412,830)],30),"rubber",2)
    return P
