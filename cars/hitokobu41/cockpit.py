"""ダッシュボード、メーター、画面、換気口、ステアリング、ペダル"""
import re
from geom import *
import body,cage
WHEEL_C=(450,420,990); WHEEL_R=170
AXIS=V(-0.93,0,0.37).normalized()      # ハンドル面の向き（運転者側）
def disc(x,y,z,r,t): return cyl((x,y,z),(x+t,y,z),r)

def build():
    P=[]
    def add(n,col,shape,group="dash",mat="plastic",stage=5): P.append(P_(n,group,stage,col,shape,mat))
    inner=body.main_loft(body.T+3.0)
    tubes=[p["shape"] for p in cage.build() if re.match("Cage_(a_pillar|door_bar|dash)",p["name"])]
    dash=xzprism([(782,950),(985,930),(985,1112),(880,1128),(782,1098)],-818,818).intersect(inner).cut(cyl((960,-900,890),(960,900,890),24))
    add("Dash_body",INK,keep(dash.cut(*tubes),"dash",5000),mat="fabric")
    pad=xzprism([(790,1100),(880,1130),(975,1114),(975,1132),(878,1148),(786,1116)],-800,800).intersect(inner)
    visor=fuse(xzprism([(752,1142),(800,1140),(808,1130),(818,1144),(800,1156),(752,1150)],315,525),xzprism([(790,1100),(808,1100),(808,1142),(798,1142)],325,515))
    slots=[(k*250 if k>0 else k*610) for k in (1,-1)]     # 風防の曇り取りの吹き出し口（左右）
    roll=cyl((806,-800,1112),(806,800,1112),16).intersect(inner).cut(dash)
    top=fuse(pad,roll).cut(visor,*tubes,*[rbox(920,962,y0,y0+360,1100,1160,8) for y0 in slots])
    add("Dash_top_pad",DGRY,keep(top,"pad",5000),mat="fabric")
    for y0,n in zip(slots,"LR"):
        fr=rbox(920,962,y0,y0+360,1114,1138,8).cut(box(930,952,y0+12,y0+348,1090,1160))
        for i in range(8): fr=fr.fuse(box(928,954,y0+30+i*42,y0+38+i*42,1114,1135))
        add(f"Vent_defrost_{n}",MGRY,keep(fr.cut(dash,*tubes),"defrost",500),mat="metal")
    add("Dash_hood_visor",INK,visor)
    add("Dash_center_panel",DGRY,xzprism([(718,772),(766,752),(832,955),(792,955)],-150,150))
    add("Dash_accent_line",YEL,xzprism([(776,1066),(786,1066),(786,1080),(776,1080)],-760,240).fuse(xzprism([(776,1066),(786,1066),(786,1080),(776,1080)],600,760)))
    add("Dash_glovebox",SKY,rbox(770,786,-640,-570,975,1050,6))
    for n,y,needle in(("rev",355,40),("temp",485,-35)):
        add(f"Meter_{n}_bezel",ALU,disc(764,y,1070,60,20).cut(disc(764,y,1070,50,20)),mat="metal")
        add(f"Meter_{n}_face","#e9e6da",disc(771,y,1070,50,12),mat="light")
        add(f"Meter_{n}_needle",RED,rot(box(767,771,y-3,y+3,1070,1115),(770,y,1070),(1,0,0),needle))
        add(f"Meter_{n}_ticks",BLK,fuse(*[rot(box(768,771,y-2,y+2,1104,1116),(770,y,1070),(1,0,0),-120+i*30) for i in range(9)]))
    add("Meter_shift_lamp",RED,disc(766,420,1106,11,18),mat="light")
    add("Display_map_frame",BLK,rbox(750,786,-560,-260,970,1110,10))
    add("Display_map_screen","#2f9fd8",box(744,752,-544,-276,984,1096),mat="light")
    add("Display_map_route","#f4d93a",tube([(742,-520,1000),(742,-465,1055),(742,-400,1038),(742,-345,1080),(742,-295,1084)],5),mat="light")
    for i,y in enumerate((-520,-440,-360)):
        add(f"Display_map_button{i+1}",ALU,disc(742,y,975,9,10),mat="metal")
    for n,y in(("left",690),("center",60),("right",-690)):
        ring=disc(762,y,1035,48,24).cut(disc(762,y,1035,37,24))
        for dz in(-20,0,20): ring=ring.fuse(box(772,784,y-39,y+39,1035+dz-4,1035+dz+4))
        add(f"Vent_{n}",SKY,ring.clean(),mat="metal")
    # ステアリング（中が抜けて計器が見える細い3本スポーク）
    c=V(*WHEEL_C); up=V(0.37,0,0.93).normalized(); side=V(0,1,0)
    add("Steering_rim",INK,cq.Solid.makeTorus(WHEEL_R,17,c,AXIS),"controls","fabric")
    add("Steering_hub",ALU,cyl((c-AXIS*30).toTuple(),(c+AXIS*8).toTuple(),38),"controls","metal")
    add("Steering_horn_pad",RED,cyl((c+AXIS*8).toTuple(),(c+AXIS*18).toTuple(),24),"controls","plastic")
    for n,d in(("left",side),("right",-side),("lower",-up)):
        add(f"Steering_spoke_{n}",ALU,cyl((c+d*30).toTuple(),(c+d*(WHEEL_R-6)).toTuple(),9),"controls","metal")
    add("Steering_center_mark",YEL,cyl((c+up*(WHEEL_R-24)).toTuple(),(c+up*(WHEEL_R+24)).toTuple(),22).intersect(cq.Solid.makeTorus(WHEEL_R,19,c,AXIS)),"controls")
    for n,s in(("up",1),("down",-1)):     # 変速のパドル（細い曲がり板）
        pts=[(c.x+44,420+s*40,c.z+8),(c.x+58,420+s*96,c.z+16),(c.x+62,420+s*120,c.z+58)]
        add(f"Steering_paddle_{n}",INK,tube(pts,9),"controls","metal")
        add(f"Steering_paddle_{n}_tip",RED,ball(pts[-1],14),"controls","metal")
    a=(c-AXIS*26).toTuple()
    add("Steering_column",MGRY,tube([a,(1080,420,739),(1290,320,650),(1450,290,560),(1790,270,515)],16),"controls","metal")
    add("Steering_column_cover",INK,cyl((c-AXIS*36).toTuple(),(c-AXIS*250).toTuple(),38),"controls","plastic")
    add("Steering_column_bracket",DGRY,tube([(c-AXIS*230).toTuple(),(930,420,884)],14),"controls","metal")
    for n,y in(("clutch",520),("brake",420),("throttle",310)):
        add(f"Pedal_{n}_pad",ALU,xzprism([(898,565),(920,560),(958,690),(936,696)],y-36,y+36).cut(*[cyl((880,y+dy,612+dz),(980,y+dy,612+dz),8) for dy in (-16,16) for dz in (-22,26)]),"controls","metal")
        add(f"Pedal_{n}_arm",MGRY,tube([(932,y,622),(975,y,565),(988,y,460)],11),"controls","metal")
    add("Pedal_base_plate",INK,box(950,1001,265,570,446,462),"controls","metal")
    for i,y in enumerate((520,420)):
        add(f"Pedal_master_cylinder{i+1}",ALU,fuse(cyl((964,y,682),(1008,y,682),22),cyl((984,y,700),(984,y,734),19),tube([(964,y,682),(944,y,645)],8)),"controls","metal")
    add("Dash_fusebox",INK,rbox(984,1008,-560,-390,955,1065,6),"electronics")
    for i in range(4):
        add(f"Dash_fuse{i+1}",[RED,SKY,YEL,ALU][i],box(979,985,-540+i*38,-520+i*38,980,1040),"electronics")
    add("Dash_wiper_motor",MGRY,fuse(cyl((996,-250,1090),(996,-150,1090),12),cyl((996,-190,1090),(996,-150,1090),22)),"electronics","metal")
    return P
