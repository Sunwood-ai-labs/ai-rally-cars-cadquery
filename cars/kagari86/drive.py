"""動力系: 前軸より後ろの機関 → 2分割の推進軸 → 後軸の前の変速機と差動 → 後ろの車輪だけ"""
from base import *
A="#a3a1a0"; D="#55545a"; HOT="#8a6f52"; DK="#2a292c"
def joint(x0,x1,z=CZ,r=34):
    """十字継手: 両側の二又と十字軸"""
    m=(x0+x1)/2; h=(x1-x0)/2; ears=[]
    for s,ax in ((-1,"y"),(1,"z")):
        for e in (1,-1):
            a,b=sorted((m+s*h,m-s*8)); ears.append(box(a,b,e*20,e*r,z-14,z+14) if ax=="y" else box(a,b,-14,14,z+e*20,z+e*r))
        a,b=sorted((m+s*h,m+s*(h-7))); ears.append(cyl((a,0,z),(b,0,z),r+4))
    return fuse(*ears,cyl((m,-r-1,z),(m,r+1,z),8),cyl((m,0,z-r-1),(m,0,z+r+1),8))
def bolts(x0,x1,r,n,z=CZ,d=4): return [cyl((x0,r*math.cos(k*2*math.pi/n+.3),z+r*math.sin(k*2*math.pi/n+.3)),(x1,r*math.cos(k*2*math.pi/n+.3),z+r*math.sin(k*2*math.pi/n+.3)),d) for k in range(n)]
def engine(add):
    g=lambda n,c,s,m="metal":add(n,"drive",4,c,s,m)
    XC=[762+i*117 for i in range(4)]      # 気筒の中心
    blk=box(690,1190,-112,112,300,520); blk=blk.fuse(*[box(698+i*117,710+i*117,-122,122,306,512) for i in range(5)],*[cyl((720+i*110,-112,380),(720+i*110,-120,380),18) for i in range(5)]); g("Engine_block",D,blk)
    g("Engine_oil_pan",A,fuse(box(706,1174,-104,104,250,299.5,14,"|X"),*[box(730+i*52,736+i*52,-108,108,240,292) for i in range(9)]))
    g("Engine_head",A,box(692,1188,-122,122,521,598,10,"|X"))
    cv=fuse(box(700,1180,-112,-22,598.5,650,18,"|X and >Z"),box(700,1180,22,112,598.5,650,18,"|X and >Z"),box(700,1180,-24,24,598.5,628))
    cv=cv.cut(*[box(730,1150,e*(44+i*15)-3,e*(44+i*15)+3,646,660) for e in (1,-1) for i in range(4)]); g("Engine_cam_cover",GOLD,cv)
    g("Engine_coil_packs",DK,comp(*[box(x-20,x+20,-17,17,628.5,656,5,"|Z") for x in XC]),"plastic")
    g("Engine_timing_cover",A,W("YZ",origin=(1190.5,0,0)).polyline([(-70,262),(70,262),(112,420),(118,640),(-118,640),(-112,420)]).close().extrude(20).edges("|X").fillet(20).val())
    pu=lambda y,z,r:rev([(0,12),(0,r),(6,r-4),(14,r-4),(20,r),(20,12)],(1212,y,z),(1,0,0)).fuse(cyl((1211,y,z),(1236,y,z),13))
    P=[(0,CZ,62),(150,470,36),(-86,400,30),(10,505,42)]
    g("Engine_pulleys",DK,comp(*[pu(*p) for p in P]))
    hull=[(-60,296),(-114,392),(-30,528),(20,546),(166,502),(184,458),(58,286)]; g("Engine_belt","#151416",W("YZ",origin=(1218,0,0)).polyline(hull).close().offset2D(4).polyline(hull).close().extrude(8).val(),"rubber")
    alt=fuse(cyl((1090,152,470),(1206,152,470),52),box(1110,1190,108,150,452,488),*[box(1086,1092,152-44,152+44,470+k*16-3,470+k*16+3) for k in (-2,-1,0,1,2)]); g("Engine_alternator",A,alt)
    g("Engine_starter",DK,fuse(cyl((700,-146,330),(850,-146,330),34),cyl((720,-146,378),(810,-146,378),20),box(690,712,-150,-110,300,360)))
    g("Engine_scavenge_pump",A,fuse(cyl((940,-150,300),(1130,-150,300),30),*[cyl((950+i*56,-150,300),(958+i*56,-150,300),36) for i in range(4)],box(960,1110,-128,-108,280,320)))
    g("Engine_oil_filter",GOLD,fuse(cyl((900,122,380),(900,196,370),40),cyl((900,110,381),(900,124,380),24)))
    # 吸気: 運転者側。1気筒に1つの絞り弁
    th=[]; tr=[]; fr=[]
    for x in XC:
        th.append(tube([(x,-120,572),(x,-158,580),(x,-186,580)],23)); tr.append(cyl((x,-186.5,580),(x,-226,580),30).cut(cyl((x,-226.5,580),(x,-190,580),24))); fr.append(cyl((x,-170,548),(x,-170,558),10))
    g("Engine_intake_runners",A,comp(*th)); g("Engine_throttle_bodies",D,comp(*tr)); g("Engine_injectors",RED,comp(*[fuse(cyl((x,-150,606),(x,-138,634),8)) for x in XC]),"gloss"); g("Engine_fuel_rail",GOLD,cyl((728,-137,640),(1146,-137,640),9))
    sec=lambda x,a:cq.Wire.assembleEdges([cq.Edge.makeSpline([V(x,-226.5-a[0]*u,a[1]+a[2]*v) for u,v in ((0,-1),(.55,-1),(1,-.45),(1,.5),(.5,1),(0,1))]),cq.Edge.makeLine(V(x,-226.5,a[1]+a[2]),V(x,-226.5,a[1]-a[2]))])
    ab=cq.Solid.makeLoft([sec(x,a) for x,a in ((700,(84,578,44)),(860,(104,574,52)),(1080,(108,574,54)),(1180,(80,580,42)))],False); ab=ab if ab.Volume()>0 else cq.Solid(ab.wrapped.Reversed()); g("Engine_airbox",RED,ab,"carbon")
    g("Engine_airbox_band",GOLD,comp(*[ab.intersect(box(x-6,x+6,-400,-200,480,680)).translate(V(0,-1.6,.8)) for x in (820,1000)]))
    sn=cq.Solid.makeLoft([cq.Wire.makeEllipse(a,b,V(x,y,z),V(1,0,0),V(0,1,0)) for x,y,z,a,b in ((1180.5,-266,582,36,34),(1300,-262,600,40,30),(1480,-236,606,58,26),(1690,-215,592,88,22))],False); sn=sn if sn.Volume()>0 else cq.Solid(sn.wrapped.Reversed()); g("Engine_intake_snorkel",DK,sn,"carbon")
    # 排気: コドライバー側。4本を2本、1本へまとめ、軸の横を通って後ろへ
    ex=[tube([(x,121,560),(x,176,556),(x-14-6*i,206+8*(i%2),500),(800+18*i,212+(i%2)*26,420)],18,34) for i,x in enumerate(XC)]
    g("Exhaust_headers",HOT,comp(*ex)); g("Exhaust_header_flange",D,comp(*[box(x-34,x+34,122,130,532,588,8,"|Y").cut(cyl((x,120,560),(x,132,560),18.2)) for x in XC]))
    g("Exhaust_collector",HOT,fuse(*[tube([(800+18*i,212+(i%2)*26,421),(788+9*i,218+(i%2)*10,370),(764,214,322)],18,40) for i in range(4)]))
    g("Exhaust_pipe","#8d8782",tube([(764,214,322),(738,206,268),(612,112,256),(500,64,256),(-925,64,258),(-1000,205,304),(-1080,238,400),(-1430,238,404),(-1575,226,372),(-1660,190,356)],27,70))
    g("Exhaust_muffler","#9a948d",fuse(cyl((-1700,-250,355),(-1700,250,355),58),*[cyl((-1700,y,355),(-1700,y+8,355),62) for y in (-250,-120,112,242)]))
    g("Exhaust_tips",GOLD,comp(*[tube([(-1752,y,355),(-1826,y,354)],36,ri=30) for y in (-58,58)]))
def line(add):
    g=lambda n,c,s,m="metal":add(n,"drive",4,c,s,m)
    ch=cone((689.5,0,CZ),(590,0,CZ),110,84).fuse(cyl((590,0,CZ),(560,0,CZ),58),*[box(613,688,-4,4,CZ+60,CZ+104).rotate(V(0,0,CZ),V(1,0,CZ),k*45) for k in range(8)]); g("Clutch_housing",A,ch)
    g("Prop_joint_front",D,joint(496,559.5)); tb=lambda a,b:fuse(cyl((a,0,CZ),(b,0,CZ),30),cyl((a,0,CZ),(a+16,0,CZ),36),cyl((b-16,0,CZ),(b,0,CZ),36))
    g("Prop_shaft_front",A,tb(-216,495.5)); g("Prop_center_bearing",D,fuse(cyl((-262,0,CZ),(-216.5,0,CZ),24),cyl((-256,0,CZ),(-224,0,CZ),44),box(-256,-224,-90,28,CZ-52,CZ-40),box(-256,-224,-90,-68,CZ-50,CZ+20)))
    g("Prop_joint_center",D,joint(-324,-262.5)); g("Prop_shaft_rear",A,tb(-968,-324.5)); g("Prop_joint_rear",D,joint(-1030,-968.5))
    ribs=[box(-1226+i*36,-1220+i*36,-106,106,232,434) for i in range(4)]
    g("Transaxle_gearbox",A,fuse(cone((-1078,0,CZ+6),(-1030.5,0,CZ),84,46),box(-1232,-1076,-100,100,238,428,22,"|X"),cyl((-1085,0,386),(-1034.5,0,386),10),*ribs))
    g("Transaxle_shift_tower",D,fuse(box(-1150,-1090,-34,34,428.5,440,8,"|Z")))
    fd=fuse(cyl((XR,-86,316),(XR,86,316),94),cyl((XR,-116,316),(XR,116,316),62),box(XR-20,-1232.5,-92,92,246,410,16,"|Y"),*[box(XR-3,XR+3,e*84,e*108,316+60,316+92).rotate(V(XR,0,316),V(XR,1,316),k*45) for k in range(8) for e in (1,-1)]); g("Transaxle_final_drive",A,fd)
    g("Transaxle_rear_cover",GOLD,fuse(cyl((XR-88,0,316),(XR-100,0,316),62),*[cyl((XR-99,48*math.cos(k*math.pi/4),316+48*math.sin(k*math.pi/4)),(XR-106,48*math.cos(k*math.pi/4),316+48*math.sin(k*math.pi/4)),6) for k in range(8)]))
    for s,t in ((1,"L"),(-1,"R")):
        m=(lambda q:q) if s>0 else mir
        g("Halfshaft_inner_joint_"+t,D,m(fuse(cyl((XR,116.5,316),(XR,172,316),50),*[cyl((XR,128,316),(XR,140,316),56)],*[cone((XR,172+i*12,316),(XR,184+i*12,316),44-i*7,34-i*7) for i in range(3)])))
        g("Halfshaft_"+t,"#c4c1bb",m(cyl((XR,208,316),(XR,556,320),14)))
        g("Halfshaft_outer_joint_"+t,D,m(fuse(*[cone((XR,592-(i+1)*12,320),(XR,592-i*12,320),34-i*7,42-i*7) for i in range(3)],cyl((XR,591,320),(XR,635.5,320),42))))
