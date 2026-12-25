"""シフト、油圧サイドブレーキ、スイッチ、助手の装備、消火器、ミラー、ドア内張り、飲み水"""
from geom import *
import body

def build():
    P=[]
    def add(n,col,shape,group="controls",mat="plastic",stage=5): P.append(P_(n,group,stage,col,shape,mat))
    # シフト（トンネル上の長いレバー。下の棒が変速機の切替軸へつながる）
    top=xzprism(TUNNEL,-202,202)      # トンネルの上に載る物は、外形で座を切る
    on=lambda s: keep(s.cut(top),"tunnel_mount",500)
    add("Shifter_base",INK,on(rbox(215,315,95,185,560,600,8)))
    add("Shifter_lever",ALU,tube([(265,138,590),(225,195,890)],15),mat="metal")
    add("Shifter_knob",SKY,ball((222,199,908),34),mat="metal")
    add("Shifter_linkage",MGRY,tube([(262,138,565),(262,150,535),(-190,152,548),(-300,142,640),(-562,88,673)],11),mat="metal")
    add("Handbrake_base",INK,on(box(330,450,-10,90,560,580)))
    add("Handbrake_cylinder",MGRY,cyl((340,40,602),(445,40,602),25),mat="metal")
    add("Handbrake_lever",YEL,tube([(380,40,610),(318,105,985)],15),mat="metal")
    add("Handbrake_grip",INK,cyl((328,95,925),(314,110,1012),23),mat="fabric")
    cols=[RED,SKY,YEL,ALU,SKY,SKY,YEL,ALU]
    for i,col in enumerate(cols):
        r,c=divmod(i,4); y=87-c*58; z=905-r*68; xf=718+(z-772)*0.36
        add(f"Switch_{i+1}_plate",BLK,box(xf-6,xf+8,y-23,y+23,z-27,z+27),group="electronics")
        add(f"Switch_{i+1}_toggle",col,cyl((xf-4,y,z),(xf-32,y,z+10),8),group="electronics",mat="metal")
    add("Switch_master_cover",RED,fuse(box(706,740,92,128,850,864),box(706,726,92,128,862,890)),group="electronics")
    # 助手
    add("Codriver_footrest",ALU,xzprism([(880,470),(900,458),(985,575),(970,590)],-580,-290).cut(*[cyl((840,y,515),(1040,y,515),14) for y in (-520,-435,-350)]),mat="metal")
    ribs=fuse(*[cyl((x,-570,y),(x,-300,y),9) for x,y in((894,498),(921,534),(948,570))])
    add("Codriver_footrest_ribs",INK,ribs.cut(xzprism([(880,470),(900,458),(985,575),(970,590)],-580,-290)),mat="fabric")
    add("Codriver_footrest_stay",MGRY,box(958,1006,-560,-310,446,580).cut(box(940,992,-540,-330,470,620)),mat="metal")
    add("Codriver_roadbook_board",SKY,xzprism([(380,850),(392,838),(520,915),(508,927)],-505,-320),group="electronics")
    add("Codriver_roadbook_paper","#f3efe0",xzprism([(396,861),(399,857),(507,921),(504,925)],-488,-337),group="electronics",mat="fabric")
    add("Codriver_roadbook_roller",BLK,cyl((510,-505,926),(510,-320,926),14),group="electronics")
    add("Codriver_roadbook_stay",MGRY,tube([(450,-505,882),(450,-600,780),(450,-762,720),(450,-790,720)],13),mat="metal")
    add("Codriver_intercom_box",INK,on(rbox(20,150,-185,-85,562,650,12)),group="electronics")
    add("Codriver_intercom_knob",YEL,cyl((65,-135,648),(65,-135,668),18),group="electronics")
    add("Codriver_intercom_cable",BLK,bent([(30,-150,625),(-130,-170,705),(-236,-215,880),(-252,-222,1060),(-271,-222,1150)],7),group="electronics",mat="rubber")
    add("Armrest_center",INK,on(rbox(-40,190,-70,80,572,628,16)),group="seat",mat="fabric")
    add("Drink_hose",SKY,bent([(-313,-90,960),(-262,40,1090),(-262,200,1260),(-262,232,1315)],9),mat="rubber")
    add("Drink_valve",RED,cyl((-262,232,1315),(-262,262,1312),12))
    # 消火器（座席の間の後ろ、どちらからも抜ける）
    add("Extinguisher_bottle",RED,fuse(cyl((-270,0,742),(-10,0,742),60),ball((-270,0,742),60)),group="safety",mat="gloss")
    add("Extinguisher_valve",INK,cyl((-12,0,742),(32,0,742),26),group="safety")
    add("Extinguisher_handle",ALU,box(8,56,-9,9,760,786),group="safety",mat="metal")
    for i,(x,z) in enumerate(((-248,676),(-76,574))):
        add(f"Extinguisher_clamp_{i+1}",MGRY,on(cyl((x,0,742),(x+24,0,742),68).cut(cyl((x,0,742),(x+24,0,742),60)).fuse(box(x,x+24,-30,30,z-2,680 if z<600 else 684)).clean()),group="safety",mat="metal")
    add("Mirror_room_stem",INK,tube([(470,0,1503),(530,0,1470)],11),group="trim")
    add("Mirror_room_housing",INK,rbox(520,558,-125,125,1418,1478,14),group="trim")
    add("Mirror_room_glass","#cfe6f2",box(516,520,-112,112,1428,1468),group="trim",mat="metal")
    inner=body.main_loft(body.T+3.0)
    for k,n in((1,"L"),(-1,"R")):
        g="door_"+n
        def yr(a,b): return tuple(sorted((k*a,k*b)))
        add("Mirror_door_stalk_"+n,INK,tube([(830,k*868,1180),(815,k*935,1215),(810,k*985,1240)],20),group=g,stage=10)
        add("Mirror_door_shell_"+n,YEL,rbox(770,865,*yr(955,1066),1195,1305,34).cut(box(760,780,*yr(968,1054),1208,1292)),group=g,stage=10,mat="paint")
        add("Mirror_door_glass_"+n,"#cfe6f2",box(774,781,*yr(969,1053),1209,1291),group=g,stage=10,mat="metal")
        panel=xzprism([(-225,520),(935,520),(950,1125),(-235,1140)],*yr(822,900)).intersect(inner)
        add("Door_trim_"+n+"_panel",DGRY,keep(panel,"panel"),group=g,mat="fabric",stage=7)
        add("Door_trim_"+n+"_armrest",SKY,xzprism([(60,790),(560,790),(580,845),(40,845)],*yr(800,826)),group=g,mat="fabric",stage=7)
        add("Door_trim_"+n+"_pocket",INK,xzprism([(150,585),(760,585),(790,725),(130,725)],*yr(798,824)).cut(box(165,750,*yr(808,818),640,740)),group=g,stage=7)
        add("Door_trim_"+n+"_pull",RED,tube([(640,k*824,900),(660,k*800,905),(770,k*800,910),(790,k*824,915)],9),group=g,mat="fabric",stage=7)
        add("Door_trim_"+n+"_latch",ALU,rbox(-200,-140,*yr(806,826),880,940,8),group=g,mat="metal",stage=7)
    return P
